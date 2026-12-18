"""Calibration must apply before either sign-variation outcome."""
import unittest

from ktparallel2 import item_status


class CalibrationTest(unittest.TestCase):
    def test_insufficient_recovery_overrides_apparent_matches(self):
        for sign, counts in [('520', (24, 1, 12)), ('270', (18, 1, 11)), ('060', (23, 2, 13))]:
            with self.subTest(sign=sign):
                self.assertEqual(item_status(*counts), 'UNTESTABLE')

    def test_recovery_boundary_for_both_outcomes(self):
        for reach, expected in [(2, 'ATTESTED'), (3, 'NOT ATTESTED')]:
            with self.subTest(reach=reach):
                self.assertEqual(item_status(3, reach, 15), 'UNTESTABLE')
                self.assertEqual(item_status(3, reach, 16), expected)


if __name__ == '__main__':
    unittest.main()
