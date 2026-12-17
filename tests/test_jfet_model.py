import unittest
from src.jfet_model import shockley_id, curve_points


class TestShockleyId(unittest.TestCase):
    def test_vgs_zero_equals_idss(self):
        self.assertAlmostEqual(shockley_id(8.0, -4.0, 0.0), 8.0, places=6)

    def test_vgs_at_pinch_off_is_zero(self):
        self.assertAlmostEqual(shockley_id(8.0, -4.0, -4.0), 0.0, places=6)

    def test_vgs_half_pinch_off_is_quarter_idss(self):
        # 8 * (1 - (-2/-4))**2 = 8 * 0.25 = 2.0  (คำนวณมือ)
        self.assertAlmostEqual(shockley_id(8.0, -4.0, -2.0), 2.0, places=6)

    def test_below_pinch_off_is_cutoff_not_error(self):
        self.assertEqual(shockley_id(8.0, -4.0, -6.0), 0.0)

    def test_positive_vgs_is_out_of_scope(self):
        with self.assertRaises(ValueError):
            shockley_id(8.0, -4.0, 1.0)


class TestCurvePoints(unittest.TestCase):
    def test_endpoints_and_count(self):
        pts = curve_points(8.0, -4.0, 81)
        self.assertEqual(len(pts), 81)
        self.assertAlmostEqual(pts[0][0], -4.0, places=6)
        self.assertAlmostEqual(pts[0][1], 0.0, places=6)
        self.assertAlmostEqual(pts[-1][0], 0.0, places=6)
        self.assertAlmostEqual(pts[-1][1], 8.0, places=6)
