import unittest
from src.self_bias import solve_q_point, check_region


class TestSolveQPoint(unittest.TestCase):
    def test_nominal_case(self):
        # VDD=15, RD=2, RS=1, IDSS=8, VP=-4  (คำนวณมือ: VGSQ=-2 V, IDQ=2 mA, VDSQ=9 V)
        q = solve_q_point(15.0, 2.0, 1.0, 8.0, -4.0)
        self.assertAlmostEqual(q["vgsq_v"], -2.0, places=4)
        self.assertAlmostEqual(q["idq_ma"], 2.0, places=4)
        self.assertAlmostEqual(q["vdsq_v"], 9.0, places=4)

    def test_q_point_is_consistent_with_self_bias_equation(self):
        q = solve_q_point(15.0, 2.0, 1.0, 8.0, -4.0)
        self.assertAlmostEqual(q["vgsq_v"], -q["idq_ma"] * 1.0, places=4)

    def test_low_vdd_still_solves_but_fails_region(self):
        q = solve_q_point(6.0, 2.0, 1.0, 8.0, -4.0)
        self.assertAlmostEqual(q["idq_ma"], 2.0, places=4)
        self.assertEqual(check_region(q["vgsq_v"], q["vdsq_v"], -4.0), "Model not applicable")


class TestCheckRegion(unittest.TestCase):
    def test_saturation_when_vds_above_vgs_minus_vp(self):
        self.assertEqual(check_region(-2.0, 9.0, -4.0), "Saturation")

    def test_boundary_is_not_saturation(self):
        self.assertEqual(check_region(-2.0, 2.0, -4.0), "Model not applicable")

    def test_negative_vds_is_not_saturation(self):
        self.assertEqual(check_region(-2.0, -1.0, -4.0), "Model not applicable")
