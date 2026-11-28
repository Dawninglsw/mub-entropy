"""Regression checks for the numerical accuracy gate."""
import math
import unittest

from verify_entropy import absolute_errors, check_tolerance


class AccuracyGateTests(unittest.TestCase):
    def test_finite_disagreement(self):
        errors = absolute_errors([0, 0], [0, 2e-8], 2)
        with self.assertRaises(ArithmeticError):
            check_tolerance(errors, 2e-9)

    def test_nonfinite_comparisons(self):
        for invalid in (math.nan, math.inf):
            for reference, observed in (([0, invalid], [0, 0]), ([0, 0], [0, invalid])):
                with self.subTest(reference=reference, observed=observed):
                    with self.assertRaises(ArithmeticError):
                        absolute_errors(reference, observed, 2)
        with self.assertRaises(ArithmeticError):
            check_tolerance([0, math.nan], 2e-9)

    def test_sequence_lengths(self):
        for reference, observed in (([0, 0], [0]), ([0], [0, 0]), ([], [])):
            with self.subTest(reference=reference, observed=observed):
                with self.assertRaises(ValueError):
                    absolute_errors(reference, observed, 2)
        with self.assertRaises(ValueError):
            check_tolerance([], 2e-9)


if __name__ == "__main__":
    unittest.main()
