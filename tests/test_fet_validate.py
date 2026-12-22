import unittest

from src.fet_validate import (
    BIASES_BY_DEVICE,
    DEFAULT_BIAS,
    DEVICES,
    SUPPORTED_COMBOS,
    ValidationError,
    parse_case,
)


class TestParseCase(unittest.TestCase):
    def test_jfet_fixed_full_keys_and_ignores_unrelated(self):
        p = parse_case(
            "jfet",
            "fixed",
            {
                "vdd_v": "15",
                "rd_kohm": "2",
                "idss_ma": "8",
                "vp_v": "-4",
                "vg_v": "-2",
                "rs_kohm": "not-a-number",
                "r1_kohm": "",
            },
        )
        self.assertAlmostEqual(p["vdd_v"], 15.0)
        self.assertAlmostEqual(p["vg_v"], -2.0)
        self.assertAlmostEqual(p["rs_kohm"], 0.0)
        self.assertNotIn("r1_kohm", p)

    def test_short_aliases_are_accepted(self):
        p = parse_case(
            "emos",
            "feedback",
            {"vdd": "12", "rd": "2", "vt": "2", "k": "1"},
        )
        self.assertAlmostEqual(p["vdd_v"], 12.0)
        self.assertAlmostEqual(p["rd_kohm"], 2.0)
        self.assertAlmostEqual(p["vt_v"], 2.0)
        self.assertAlmostEqual(p["k_ma_per_v2"], 1.0)
        self.assertAlmostEqual(p["rs_kohm"], 0.0)

    def test_divider_requires_and_parses_r1_r2_rs(self):
        p = parse_case(
            "jfet",
            "divider",
            {
                "vdd_v": "15",
                "rd_kohm": "1",
                "rs_kohm": "1",
                "r1_kohm": "400",
                "r2_kohm": "100",
                "idss_ma": "8",
                "vp_v": "-4",
            },
        )
        self.assertAlmostEqual(p["r1_kohm"], 400.0)
        self.assertAlmostEqual(p["r2_kohm"], 100.0)
        self.assertAlmostEqual(p["rs_kohm"], 1.0)

    def test_dmos_fixed_positive_vg_allowed(self):
        p = parse_case(
            "dmos",
            "fixed",
            {"vdd_v": "15", "rd_kohm": "0.5", "idss_ma": "8", "vp_v": "-4", "vg_v": "1"},
        )
        self.assertAlmostEqual(p["vg_v"], 1.0)

    def test_invalid_device_or_bias_pair_raises(self):
        form = {"vdd_v": "15", "rd_kohm": "2", "rs_kohm": "1", "vt_v": "2", "k_ma_per_v2": "1"}
        for device, bias in [
            ("bjt", "fixed"),
            ("jfet", "feedback"),
            ("emos", "self"),
            ("dmos", "unknown"),
        ]:
            with self.subTest(device=device, bias=bias):
                with self.assertRaises(ValidationError):
                    parse_case(device, bias, form)

    def test_missing_blank_and_non_numeric_raise_thai_error(self):
        base = {"vdd_v": "15", "rd_kohm": "2", "idss_ma": "8", "vp_v": "-4", "vg_v": "-2"}
        cases = [
            {**base, "vdd_v": ""},
            {**base, "rd_kohm": "abc"},
            {**base, "vg_v": "   "},
            {k: v for k, v in base.items() if k != "idss_ma"},
            {**base, "vp_v": "nan"},
            {**base, "vdd_v": "inf"},
        ]
        for form in cases:
            with self.subTest(form=form):
                with self.assertRaises(ValidationError) as ctx:
                    parse_case("jfet", "fixed", form)
                self.assertTrue(str(ctx.exception).strip())

    def test_numeric_range_checks(self):
        base = {"vdd_v": "15", "rd_kohm": "2", "idss_ma": "8", "vp_v": "-4", "vg_v": "-2"}
        cases = [
            {**base, "vdd_v": "0"},
            {**base, "rd_kohm": "-1"},
            {**base, "idss_ma": "0"},
            {**base, "vp_v": "0"},
            {**base, "vp_v": "4"},
        ]
        for form in cases:
            with self.subTest(form=form):
                with self.assertRaises(ValidationError):
                    parse_case("jfet", "fixed", form)

    def test_jfet_fixed_rejects_positive_vg(self):
        form = {"vdd_v": "15", "rd_kohm": "2", "idss_ma": "8", "vp_v": "-4", "vg_v": "1"}
        with self.assertRaises(ValidationError):
            parse_case("jfet", "fixed", form)

    def test_emos_parameters_and_rs_checks(self):
        with self.assertRaises(ValidationError):
            parse_case("emos", "fixed", {"vdd_v": "15", "rd_kohm": "2", "vt_v": "0", "k_ma_per_v2": "1", "vg_v": "4"})
        with self.assertRaises(ValidationError):
            parse_case("emos", "fixed", {"vdd_v": "15", "rd_kohm": "2", "vt_v": "2", "k_ma_per_v2": "-1", "vg_v": "4"})
        with self.assertRaises(ValidationError):
            parse_case("jfet", "self", {"vdd_v": "15", "rd_kohm": "2", "rs_kohm": "0", "idss_ma": "8", "vp_v": "-4"})

    def test_divider_r1_r2_must_be_positive(self):
        base = {"vdd_v": "15", "rd_kohm": "2", "rs_kohm": "1", "idss_ma": "8", "vp_v": "-4"}
        for extra in ({"r1_kohm": "0", "r2_kohm": "100"}, {"r1_kohm": "100", "r2_kohm": "-1"}):
            with self.subTest(extra=extra):
                with self.assertRaises(ValidationError):
                    parse_case("jfet", "divider", {**base, **extra})

    def test_constants_cover_nine_combos(self):
        self.assertEqual(DEVICES, ("jfet", "dmos", "emos"))
        self.assertEqual(DEFAULT_BIAS, {"jfet": "self", "dmos": "self", "emos": "fixed"})
        self.assertEqual(len(SUPPORTED_COMBOS), 9)
        self.assertEqual(len(BIASES_BY_DEVICE["jfet"]), 3)
        self.assertEqual(len(BIASES_BY_DEVICE["dmos"]), 3)
        self.assertEqual(len(BIASES_BY_DEVICE["emos"]), 3)


if __name__ == "__main__":
    unittest.main()
