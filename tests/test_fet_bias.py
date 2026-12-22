import unittest

from src.fet_bias import solve_q_point


def _jfet_params(**extra):
    p = {"idss_ma": 8.0, "vp_v": -4.0}
    p.update(extra)
    return p


def _dmos_params(**extra):
    p = {"idss_ma": 8.0, "vp_v": -4.0}
    p.update(extra)
    return p


def _emos_params(**extra):
    p = {"vt_v": 2.0, "k_ma_per_v2": 1.0}
    p.update(extra)
    return p


class TestNineReferenceCases(unittest.TestCase):
    def assertQ(self, q, idq, vgsq, vdsq, vg, vs, vd, places=4):
        self.assertAlmostEqual(q["idq_ma"], idq, places=places)
        self.assertAlmostEqual(q["vgsq_v"], vgsq, places=places)
        self.assertAlmostEqual(q["vdsq_v"], vdsq, places=places)
        self.assertAlmostEqual(q["vg_v"], vg, places=places)
        self.assertAlmostEqual(q["vs_v"], vs, places=places)
        self.assertAlmostEqual(q["vd_v"], vd, places=places)
        self.assertEqual(q["status"], "Saturation")

    def test_ee01_jfet_fixed(self):
        p = _jfet_params(vdd_v=15.0, rd_kohm=2.0, vg_v=-2.0)
        q = solve_q_point("jfet", "fixed", p)
        self.assertQ(q, 2.0, -2.0, 11.0, -2.0, 0.0, 11.0)

    def test_ee02_jfet_self(self):
        p = _jfet_params(vdd_v=15.0, rd_kohm=2.0, rs_kohm=1.0)
        q = solve_q_point("jfet", "self", p)
        self.assertQ(q, 2.0, -2.0, 9.0, 0.0, 2.0, 11.0)

    def test_ee03_jfet_divider(self):
        p = _jfet_params(vdd_v=15.0, rd_kohm=1.0, rs_kohm=1.0, r1_kohm=400.0, r2_kohm=100.0)
        q = solve_q_point("jfet", "divider", p)
        self.assertQ(q, 4.12701665, -1.12701665, 6.74596669, 3.0, 4.12701665, 10.87298335)

    def test_ee04_dmos_fixed(self):
        p = _dmos_params(vdd_v=15.0, rd_kohm=0.5, vg_v=1.0)
        q = solve_q_point("dmos", "fixed", p)
        self.assertQ(q, 12.5, 1.0, 8.75, 1.0, 0.0, 8.75)

    def test_ee05_dmos_self(self):
        p = _dmos_params(vdd_v=15.0, rd_kohm=2.0, rs_kohm=1.0)
        q = solve_q_point("dmos", "self", p)
        self.assertQ(q, 2.0, -2.0, 9.0, 0.0, 2.0, 11.0)

    def test_ee06_dmos_divider(self):
        p = _dmos_params(vdd_v=15.0, rd_kohm=0.5, rs_kohm=0.2, r1_kohm=400.0, r2_kohm=100.0)
        q = solve_q_point("dmos", "divider", p)
        self.assertQ(q, 11.26602828, 0.74679434, 7.11378021, 3.0, 2.25320566, 9.36698586)

    def test_ee07_emos_fixed(self):
        p = _emos_params(vdd_v=15.0, rd_kohm=2.0, vg_v=4.0)
        q = solve_q_point("emos", "fixed", p)
        self.assertQ(q, 4.0, 4.0, 7.0, 4.0, 0.0, 7.0)

    def test_ee08_emos_divider(self):
        p = _emos_params(vdd_v=15.0, rd_kohm=2.0, rs_kohm=0.5, r1_kohm=200.0, r2_kohm=100.0, k_ma_per_v2=0.5)
        q = solve_q_point("emos", "divider", p)
        self.assertQ(q, 2.0, 4.0, 10.0, 5.0, 1.0, 11.0)

    def test_ee09_emos_feedback(self):
        p = _emos_params(vdd_v=12.0, rd_kohm=2.0)
        q = solve_q_point("emos", "feedback", p)
        self.assertQ(q, 4.0, 4.0, 4.0, 4.0, 0.0, 4.0)
        self.assertAlmostEqual(q["vgsq_v"], q["vd_v"], places=9)


class TestCutoffAndLimits(unittest.TestCase):
    def test_jfet_fixed_cutoff(self):
        p = _jfet_params(vdd_v=15.0, rd_kohm=2.0, vg_v=-5.0)
        q = solve_q_point("jfet", "fixed", p)
        self.assertEqual(q["status"], "Cutoff")
        self.assertAlmostEqual(q["idq_ma"], 0.0)
        self.assertAlmostEqual(q["vgsq_v"], -5.0)
        self.assertAlmostEqual(q["vdsq_v"], 15.0)
        self.assertAlmostEqual(q["vg_v"], -5.0)
        self.assertAlmostEqual(q["vs_v"], 0.0)
        self.assertAlmostEqual(q["vd_v"], 15.0)
        self.assertTrue(q["warning"])

    def test_emos_fixed_cutoff(self):
        p = _emos_params(vdd_v=15.0, rd_kohm=2.0, vg_v=1.0)
        q = solve_q_point("emos", "fixed", p)
        self.assertEqual(q["status"], "Cutoff")
        self.assertAlmostEqual(q["idq_ma"], 0.0)
        self.assertAlmostEqual(q["vdsq_v"], 15.0)

    def test_emos_divider_cutoff(self):
        p = _emos_params(vdd_v=15.0, rd_kohm=2.0, rs_kohm=0.5, r1_kohm=450.0, r2_kohm=50.0)
        q = solve_q_point("emos", "divider", p)
        self.assertEqual(q["status"], "Cutoff")
        self.assertAlmostEqual(q["vg_v"], 1.5)
        self.assertAlmostEqual(q["vgsq_v"], 1.5)
        self.assertAlmostEqual(q["idq_ma"], 0.0)

    def test_low_vdd_self_bias_model_not_applicable(self):
        p = _jfet_params(vdd_v=6.0, rd_kohm=2.0, rs_kohm=1.0)
        q = solve_q_point("jfet", "self", p)
        self.assertEqual(q["status"], "Model not applicable")
        self.assertAlmostEqual(q["idq_ma"], 2.0)
        self.assertAlmostEqual(q["vdsq_v"], 0.0)
        self.assertIn("UNRELIABLE", q["warning"])

    def test_negative_vds_fixed_still_returns_numbers_with_warning(self):
        p = _jfet_params(vdd_v=2.0, rd_kohm=2.0, vg_v=-2.0)
        q = solve_q_point("jfet", "fixed", p)
        self.assertEqual(q["status"], "Model not applicable")
        self.assertAlmostEqual(q["idq_ma"], 2.0)
        self.assertAlmostEqual(q["vdsq_v"], -2.0)
        self.assertIn("UNRELIABLE", q["warning"])

    def test_boundary_vds_equals_overdrive_is_saturation(self):
        p = _jfet_params(vdd_v=6.0, rd_kohm=2.0, vg_v=-2.0)
        q = solve_q_point("jfet", "fixed", p)
        self.assertAlmostEqual(q["vdsq_v"], 2.0)
        self.assertEqual(q["status"], "Saturation")

    def test_no_physical_root_has_none_fields(self):
        p = _jfet_params(
            vdd_v=15.0, rd_kohm=1.0, rs_kohm=1.0, r1_kohm=100.0, r2_kohm=400.0
        )
        q = solve_q_point("jfet", "divider", p)
        self.assertEqual(q["status"], "No physical root")
        for key in ("idq_ma", "vgsq_v", "vdsq_v", "vg_v", "vs_v", "vd_v"):
            self.assertIsNone(q[key], key)
        self.assertEqual(q["equations"], [])
        self.assertTrue(q["warning"])

    def test_equations_include_device_and_node_relations(self):
        p = _jfet_params(vdd_v=15.0, rd_kohm=2.0, rs_kohm=1.0)
        q = solve_q_point("jfet", "self", p)
        text = "\n".join(q["equations"])
        self.assertIn("IDSS", text)
        self.assertIn("VGS", text)
        self.assertIn("VDS", text)


if __name__ == "__main__":
    unittest.main()
