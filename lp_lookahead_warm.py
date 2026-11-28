"""Warm-started trial LPs for the blind one-step lookahead of step 14.

Per round the current model is loaded once into HiGHS and solved. Each trial appends one
anchor's product rows and its new pair columns, re-solves from the saved optimal basis
(dual simplex), and then removes the appended rows and columns and restores the basis.
The objective values are the same quantities as in ``lp_blind_lookahead_experiment.run``:
the minimal L1 move of the current point and, after discovery, the maximal wrong mass.
"""

from highspy import Highs, HighsModelStatus, HighsStatus
import numpy as np
from scipy.sparse import csr_matrix, hstack, identity, vstack


def _ok(status):
    if status == HighsStatus.kError:
        raise RuntimeError("HiGHS operation failed")


class _Warm:
    def __init__(self, rows, model, cost, time_limit):
        matrix, rhs, pairs = model
        self.rows, self.pairs = rows, pairs
        self.highs = Highs()
        for name, value in (("output_flag", False), ("solver", "simplex"), ("simplex_strategy", 1),
                            ("threads", 1), ("presolve", "off"), ("time_limit", float(time_limit))):
            _ok(self.highs.setOptionValue(name, value))
        columns = matrix.shape[1]
        infinity = self.highs.getInfinity()
        _ok(self.highs.addCols(columns, np.asarray(cost, dtype=float), np.zeros(columns), np.full(columns, infinity),
                               0, np.zeros(columns + 1, dtype=np.int32), np.array([], dtype=np.int32),
                               np.array([], dtype=float)))
        matrix = csr_matrix(matrix)
        _ok(self.highs.addRows(matrix.shape[0], np.asarray(rhs, dtype=float), np.asarray(rhs, dtype=float),
                               matrix.nnz, matrix.indptr.astype(np.int32), matrix.indices.astype(np.int32),
                               matrix.data.astype(float)))
        self.base_rows, self.base_cols = matrix.shape
        self.time_limit = float(time_limit)
        self.value = self._run()
        self.basis = self.highs.getBasis()

    def _run(self):
        # HiGHS measures time_limit against the instance's cumulative run time, so the
        # limit is moved forward before every solve to keep it per solve.
        _ok(self.highs.setOptionValue("time_limit", self.highs.getRunTime() + self.time_limit))
        _ok(self.highs.run())
        if self.highs.getModelStatus() != HighsModelStatus.kOptimal:
            raise RuntimeError(f"Warm LP not optimal: {self.highs.modelStatusToString(self.highs.getModelStatus())}")
        return self.highs.getObjectiveValue()

    def trial(self, anchor):
        new_pairs, starts, indices, values = {}, [0], [], []
        keys = list(self.rows.anchor_keys(anchor))
        for key in keys:
            terms = {}
            for column, coefficient in self.rows.terms(key):
                if isinstance(column, tuple):
                    column = self.pairs.get(column) or new_pairs.setdefault(column, self.base_cols + len(new_pairs))
                terms[column] = terms.get(column, 0) + coefficient
            for column in sorted(terms):
                indices.append(column)
                values.append(terms[column])
            starts.append(len(indices))
        count = len(new_pairs)
        if count:
            _ok(self.highs.addCols(count, np.zeros(count), np.zeros(count), np.full(count, self.highs.getInfinity()),
                                   0, np.zeros(count + 1, dtype=np.int32), np.array([], dtype=np.int32),
                                   np.array([], dtype=float)))
        zeros = np.zeros(len(keys))
        _ok(self.highs.addRows(len(keys), zeros, zeros, len(values), np.array(starts, dtype=np.int32),
                               np.array(indices, dtype=np.int32), np.array(values, dtype=float)))
        value = self._run()
        _ok(self.highs.deleteRows(len(keys), np.arange(self.base_rows, self.base_rows + len(keys), dtype=np.int32)))
        if count:
            _ok(self.highs.deleteCols(count, np.arange(self.base_cols, self.base_cols + count, dtype=np.int32)))
        _ok(self.highs.setBasis(self.basis))
        return value


class WarmMove(_Warm):
    """min sum(p + q) subject to the model and x - p + q = point."""

    def __init__(self, rows, model, point, time_limit):
        matrix, rhs, pairs = model
        size = len(point)
        columns = matrix.shape[1]
        eye = identity(size, format="csr")
        # Columns: x, current pairs, p, q. New trial pairs are appended after q.
        padded = hstack([matrix, csr_matrix((matrix.shape[0], 2 * size))], format="csr")
        link = hstack([eye, csr_matrix((size, columns - size)), -eye, eye], format="csr")
        stacked = vstack([padded, link], format="csr")
        cost = np.concatenate((np.zeros(columns), np.ones(2 * size)))
        super().__init__(rows, (stacked, np.concatenate((rhs, point)), pairs), cost, time_limit)


class WarmWrong(_Warm):
    """min cost . x over the model: the negated maximal wrong mass."""
