import unittest

from src.fet_graphs import load_line_svg, transfer_bias_svg


class TestTransferBiasGraph(unittest.TestCase):
    def test_jfet_transfer_with_q_point_has_units_and_marker(self):
        params = {"idss_ma": 8.0, "vp_v": -4.0}
        p = {"vdd_v": 15.0, "rd_kohm": 2.0, "rs_kohm": 1.0}
        q = {
            "vgsq_v": -2.0,
            "idq_ma": 2.0,
            "status": "Saturation",
        }
        svg = transfer_bias_svg("jfet", params, p, q)
        self.assertIn("<svg", svg)
        self.assertNotIn("<?xml", svg)
        self.assertIn("VGS (V)", svg)
        self.assertIn("ID (mA)", svg)
        self.assertIn("Q-point", svg)
        self.assertIn("Q (VGSQ = -2.000 V, IDQ = 2.000 mA)", svg)
        self.assertIn("JFET", svg)

    def test_q_none_has_no_q_marker(self):
        params = {"vt_v": 2.0, "k_ma_per_v2": 1.0}
        p = {"vdd_v": 12.0, "rd_kohm": 2.0, "rs_kohm": 0.0}
        svg = transfer_bias_svg("emos", params, p, None)
        self.assertIn("<svg", svg)
        self.assertIn("VGS (V)", svg)
        self.assertNotIn("Q-point", svg)
        self.assertNotIn("Q (", svg)
        self.assertIn("e-MOSFET", svg)

    def test_dmos_fixed_with_positive_vg(self):
        params = {"idss_ma": 8.0, "vp_v": -4.0}
        p = {"vdd_v": 15.0, "rd_kohm": 0.5, "rs_kohm": 0.0, "vg_v": 1.0}
        q = {"vgsq_v": 1.0, "idq_ma": 12.5, "status": "Saturation"}
        svg = transfer_bias_svg("dmos", params, p, q)
        self.assertIn("d-MOSFET", svg)
        self.assertIn("Q (VGSQ = 1.000 V, IDQ = 12.500 mA)", svg)

    def test_model_not_applicable_marker_is_labelled(self):
        params = {"idss_ma": 8.0, "vp_v": -4.0}
        p = {"vdd_v": 6.0, "rd_kohm": 2.0, "rs_kohm": 1.0}
        q = {"vgsq_v": -2.0, "idq_ma": 2.0, "status": "Model not applicable"}
        svg = transfer_bias_svg("jfet", params, p, q)
        self.assertIn("Q-point", svg)
        self.assertIn("Model not applicable", svg)


class TestLoadLineGraph(unittest.TestCase):
    def test_load_line_with_q_point(self):
        q = {"vdsq_v": 9.0, "idq_ma": 2.0, "status": "Saturation"}
        svg = load_line_svg(15.0, 2.0, 1.0, q)
        self.assertIn("<svg", svg)
        self.assertIn("VDS (V)", svg)
        self.assertIn("ID (mA)", svg)
        self.assertIn("Q-point", svg)
        self.assertIn("Q (VDSQ = 9.000 V, IDQ = 2.000 mA)", svg)

    def test_load_line_without_q(self):
        svg = load_line_svg(15.0, 2.0, 1.0, None)
        self.assertIn("<svg", svg)
        self.assertIn("VDS (V)", svg)
        self.assertNotIn("Q-point", svg)
        self.assertNotIn("Q (", svg)

    def test_load_line_with_negative_vds_does_not_crash(self):
        q = {"vdsq_v": -2.0, "idq_ma": 2.0, "status": "Model not applicable"}
        svg = load_line_svg(2.0, 2.0, 0.0, q)
        self.assertIn("Q-point", svg)
        self.assertIn("Model not applicable", svg)


if __name__ == "__main__":
    unittest.main()
