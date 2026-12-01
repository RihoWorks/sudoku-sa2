"""Regression checks for the exact dual and the strict-slack fallback."""

from fractions import Fraction
import unittest

import numpy as np
from scipy.sparse import csr_matrix

from sudoku_lp.lp_strict_dual import zero_dual_certificate


class ZeroDualTests(unittest.TestCase):
    def test_rhs_multiplicities(self):
        matrix = csr_matrix([[1, 0], [0, 1]])
        proof, _ = zero_dual_certificate(np.array([1, -1]), matrix, [1, 2], [1, -1])
        self.assertIsNone(proof)

    def test_fractional_cost_is_not_truncated(self):
        matrix = csr_matrix([[1.0]])
        proof, _ = zero_dual_certificate(np.array([-0.25]), matrix, [1.0], [-0.5])
        self.assertIsNone(proof)

    def test_strict_slack_with_dependent_tight_columns(self):
        matrix = csr_matrix([[1, 1, 1], [0, 0, 1]])
        proof, method = zero_dual_certificate(np.zeros(2), matrix, [1, 0], [0, 0, -1])
        self.assertEqual(method, "strict_slack")
        dual = dict((row, Fraction(value)) for row, value in proof)
        self.assertEqual(dual.get(0, 0), 0)
        self.assertLessEqual(dual[1], -1)
