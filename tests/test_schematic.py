import unittest

from src.schematic import bias_schematic_svg


class TestSchematic(unittest.TestCase):
    def test_jfet_self_bias_symbol_and_labels(self):
        p = {"vdd_v": 15.0, "rd_kohm": 2.0, "rs_kohm": 1.0}
        svg = bias_schematic_svg("jfet", "self", p)
        self.assertIn("<svg", svg)
        self.assertIn('data-device="jfet"', svg)
        self.assertIn('data-bias="self"', svg)
        self.assertIn('data-symbol="jfet"', svg)
        self.assertIn("N-channel JFET", svg)
        self.assertNotIn("MOSFET", svg)
        self.assertIn("RD = 2.000 kΩ", svg)
        self.assertIn("RS = 1.000 kΩ", svg)
        self.assertIn("RG", svg)
        self.assertIn("VDD = 15.000 V", svg)

    def test_fixed_bias_shows_vg_source_without_rs(self):
        p = {"vdd_v": 15.0, "rd_kohm": 2.0, "rs_kohm": 0.0, "vg_v": -2.0}
        svg = bias_schematic_svg("jfet", "fixed", p)
        self.assertIn("VG = -2.000 V", svg)
        self.assertNotIn("RS =", svg)
        self.assertNotIn("R1 =", svg)

    def test_divider_bias_shows_r1_r2_rs(self):
        p = {
            "vdd_v": 15.0,
            "rd_kohm": 1.0,
            "rs_kohm": 1.0,
            "r1_kohm": 400.0,
            "r2_kohm": 100.0,
        }
        svg = bias_schematic_svg("jfet", "divider", p)
        self.assertIn("R1 = 400.000 kΩ", svg)
        self.assertIn("R2 = 100.000 kΩ", svg)
        self.assertIn("RS = 1.000 kΩ", svg)
        self.assertIn("RD = 1.000 kΩ", svg)

    def test_dmos_and_emos_have_distinct_symbols(self):
        p = {"vdd_v": 15.0, "rd_kohm": 2.0, "rs_kohm": 0.0, "vg_v": 4.0, "vt_v": 2.0, "k_ma_per_v2": 1.0}
        dmos = bias_schematic_svg("dmos", "fixed", p)
        emos = bias_schematic_svg("emos", "fixed", p)
        self.assertIn('data-symbol="dmos"', dmos)
        self.assertIn("N-channel d-MOSFET", dmos)
        self.assertIn('data-symbol="emos"', emos)
        self.assertIn("N-channel e-MOSFET", emos)
        self.assertNotEqual(dmos, emos)
        self.assertIn("stroke-dasharray", emos)
        self.assertIn("MOSFET", dmos)
        self.assertNotIn("stroke-dasharray", dmos)

    def test_feedback_bias_shows_rg_drain_gate_and_no_rs(self):
        p = {"vdd_v": 12.0, "rd_kohm": 2.0, "rs_kohm": 0.0, "vt_v": 2.0, "k_ma_per_v2": 1.0}
        svg = bias_schematic_svg("emos", "feedback", p)
        self.assertIn("RG (drain-gate", svg)
        self.assertIn("RD = 2.000 kΩ", svg)
        self.assertNotIn("RS =", svg)
        self.assertIn("N-channel e-MOSFET", svg)


if __name__ == "__main__":
    unittest.main()
