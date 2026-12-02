"""n × n geometry: the 9 × 9 board matches the original constants, and the verifier's group layout
matches the matrix builder for every supported size."""

import unittest

from sudoku_lp import lp_experiment_9x9 as old
from sudoku_lp.board import BOARD9, Board
from verifier.verify_adaptive_certificate import groups_for


class BoardTest(unittest.TestCase):
    def test_board9_matches_original_constants(self):
        self.assertEqual([tuple(u) for u in BOARD9.units], [tuple(u) for u in old.UNITS])
        self.assertEqual([set(p) for p in BOARD9.peers], [set(p) for p in old.PEERS])
        candidates = [(cell, digit) for cell in BOARD9.cells for digit in BOARD9.digits]
        self.assertEqual([BOARD9.label(*c) for c in candidates], [old.candidate_label(*c) for c in candidates])
        new_matrix, _ = BOARD9.build_matrix(candidates)
        old_matrix, _ = old.build_matrix(candidates)
        self.assertEqual((new_matrix != old_matrix).nnz, 0)

    def test_verifier_groups_match_matrix_rows(self):
        for size in (4, 9, 16):
            board = Board(size)
            candidates = [(cell, digit) for cell in board.cells for digit in board.digits]
            matrix, _ = board.build_matrix(candidates)
            matrix = matrix.tocsc()
            for column, candidate in enumerate(candidates):
                rows = set(matrix.indices[matrix.indptr[column]:matrix.indptr[column + 1]].tolist())
                self.assertEqual(rows, groups_for(*candidate, size), (size, candidate))

    def test_codec_round_trip(self):
        board = Board(16)
        text = "".join(board.symbols) * 16
        self.assertEqual(board.encode(board.decode(text)), text)


if __name__ == "__main__":
    unittest.main()
