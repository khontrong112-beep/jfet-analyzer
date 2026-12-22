import unittest

from src.fet_device import device_id, is_conducting, threshold_v, transfer_curve


class TestDeviceModel(unittest.TestCase):
    def test_jfet_shockley_points(self):
        p = {"idss_ma": 8.0, "vp_v": -4.0}
        self.assertAlmostEqual(device_id("jfet", p, 0.0), 8.0, places=9)
        self.assertAlmostEqual(device_id("jfet", p, -2.0), 2.0, places=9)
        self.assertAlmostEqual(device_id("jfet", p, -4.0), 0.0, places=9)
        self.assertEqual(device_id("jfet", p, -5.0), 0.0)

    def test_jfet_positive_vgs_raises(self):
        with self.assertRaises(ValueError):
            device_id("jfet", {"idss_ma": 8.0, "vp_v": -4.0}, 1.0)

    def test_dmos_allows_positive_vgs(self):
        p = {"idss_ma": 8.0, "vp_v": -4.0}
        self.assertAlmostEqual(device_id("dmos", p, 1.0), 12.5, places=9)
        self.assertAlmostEqual(device_id("dmos", p, -2.0), 2.0, places=9)
        self.assertEqual(device_id("dmos", p, -5.0), 0.0)

    def test_emos_square_law_and_cutoff(self):
        p = {"vt_v": 2.0, "k_ma_per_v2": 1.0}
        self.assertAlmostEqual(device_id("emos", p, 4.0), 4.0, places=9)
        self.assertEqual(device_id("emos", p, 2.0), 0.0)
        self.assertEqual(device_id("emos", p, 1.0), 0.0)

    def test_unknown_device_raises(self):
        with self.assertRaises(ValueError):
            device_id("bjt", {}, 1.0)

    def test_is_conducting_and_threshold(self):
        self.assertTrue(is_conducting("jfet", {"idss_ma": 8, "vp_v": -4}, -2))
        self.assertFalse(is_conducting("jfet", {"idss_ma": 8, "vp_v": -4}, 0.5))
        self.assertTrue(is_conducting("emos", {"vt_v": 2, "k_ma_per_v2": 1}, 3))
        self.assertEqual(threshold_v("jfet", {"vp_v": -4}), -4)
        self.assertEqual(threshold_v("dmos", {"vp_v": -4}), -4)
        self.assertEqual(threshold_v("emos", {"vt_v": 2}), 2)

    def test_transfer_curve_endpoints_and_count(self):
        pts = transfer_curve("jfet", {"idss_ma": 8, "vp_v": -4}, -4, 0, 121)
        self.assertEqual(len(pts), 121)
        self.assertAlmostEqual(pts[0][0], -4.0)
        self.assertAlmostEqual(pts[0][1], 0.0)
        self.assertAlmostEqual(pts[-1][0], 0.0)
        self.assertAlmostEqual(pts[-1][1], 8.0)

    def test_transfer_curve_requires_two_points(self):
        with self.assertRaises(ValueError):
            transfer_curve("jfet", {"idss_ma": 8, "vp_v": -4}, -4, 0, 1)


if __name__ == "__main__":
    unittest.main()
