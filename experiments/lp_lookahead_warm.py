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
        self.iterations = 0
        self.value = self._run()
        self.basis = self.highs.getBasis()

    def _run(self):
        # HiGHS measures time_limit against the instance's cumulative run time, so the
        # limit is moved forward before every solve to keep it per solve.
        _ok(self.highs.setOptionValue("time_limit", self.highs.getRunTime() + self.time_limit))
        _ok(self.highs.run())
        self.iterations += self.highs.getInfo().simplex_iteration_count
        if self.highs.getModelStatus() not in (HighsModelStatus.kOptimal, HighsModelStatus.kTimeLimit):
            # Numerical trouble in the warm start (status Unknown, step 24b): retry once from scratch.
            # The caller restores the saved basis after every trial, so this does not leak.
            self.cold_retries = getattr(self, "cold_retries", 0) + 1
            _ok(self.highs.clearSolver())
            _ok(self.highs.setOptionValue("time_limit", self.highs.getRunTime() + self.time_limit))
            _ok(self.highs.run())
            self.iterations += self.highs.getInfo().simplex_iteration_count
        if self.highs.getModelStatus() != HighsModelStatus.kOptimal:
            raise RuntimeError(f"Warm LP not optimal: {self.highs.modelStatusToString(self.highs.getModelStatus())}")
        return self.highs.getObjectiveValue()

    def _run_traced(self, checkpoints):
        trace, used = [], 0
        for limit in checkpoints:
            _ok(self.highs.setOptionValue("simplex_iteration_limit", int(limit - used)))
            _ok(self.highs.setOptionValue("time_limit", self.highs.getRunTime() + self.time_limit))
            _ok(self.highs.run())
            step = self.highs.getInfo().simplex_iteration_count
            used += step
            self.iterations += step
            status = self.highs.getModelStatus()
            if status == HighsModelStatus.kOptimal:
                break
            if status != HighsModelStatus.kIterationLimit:
                raise RuntimeError(f"Warm LP stopped: {self.highs.modelStatusToString(status)}")
            trace.append([int(used), float(self.highs.getInfo().objective_function_value)])
        _ok(self.highs.setOptionValue("simplex_iteration_limit", 2**31 - 1))
        if self.highs.getModelStatus() != HighsModelStatus.kOptimal:
            before = self.iterations
            value = self._run()
            used += self.iterations - before
        else:
            value = self.highs.getObjectiveValue()
        return value, trace, int(used)

    def trial(self, anchor, checkpoints=None, want_x=False):
        """Optimal value of the model plus this anchor; with checkpoints, also the dual simplex
        objective (a lower bound for these minimization LPs) after each cumulative iteration count."""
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
        if checkpoints:
            value, self.last_trace, self.last_iterations = self._run_traced(checkpoints)
        else:
            before = self.iterations
            value = self._run()
            self.last_trace, self.last_iterations = None, self.iterations - before
        if want_x:
            self.last_x = np.array(self.highs.getSolution().col_value[:len(self.rows.candidates)])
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


SCREEN_TOLERANCE = 1e-9


def screen_zero(rows, pairs, y_star, point, anchor):
    """Sound zero-gain screen: True if (x, y*) extends to the anchor's rows using new pair columns only.

    Then the current LP point stays feasible after adding the anchor, so its minimal move is zero
    and the maximal wrong mass does not drop. False means "unknown"; the trial LP decides.
    """
    from scipy.optimize import linprog
    from scipy.sparse import coo_matrix

    keys = list(rows.anchor_keys(anchor))
    new, ri, ci = {}, [], []
    rhs = np.full(len(keys), point[anchor])
    for r, key in enumerate(keys):
        for column, coefficient in rows.terms(key):
            if not isinstance(column, tuple):
                continue
            if column in pairs:
                rhs[r] -= y_star[pairs[column] - len(point)]
            else:
                ri.append(r)
                ci.append(new.setdefault(column, len(new)))
    if np.any(rhs < -SCREEN_TOLERANCE):
        return False
    covered = np.zeros(len(keys), dtype=bool)
    covered[ri] = True
    if np.any(np.abs(rhs[~covered]) > SCREEN_TOLERANCE):
        return False
    if not new:
        return True
    matrix = coo_matrix((np.ones(len(ri)), (ri, ci)), shape=(len(keys), len(new))).tocsr()
    return bool(linprog(np.zeros(len(new)), A_eq=matrix, b_eq=np.maximum(rhs, 0), method="highs").success)
