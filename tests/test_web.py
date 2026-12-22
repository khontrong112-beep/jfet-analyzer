import unittest

from src.webapp import CASES, create_app


EXPECTED = {
    "EE01": ("2.000", "-2.000", "11.000", "-2.000", "0.000", "11.000"),
    "EE02": ("2.000", "-2.000", "9.000", "0.000", "2.000", "11.000"),
    "EE03": ("4.127", "-1.127", "6.746", "3.000", "4.127", "10.873"),
    "EE04": ("12.500", "1.000", "8.750", "1.000", "0.000", "8.750"),
    "EE05": ("2.000", "-2.000", "9.000", "0.000", "2.000", "11.000"),
    "EE06": ("11.266", "0.747", "7.114", "3.000", "2.253", "9.367"),
    "EE07": ("4.000", "4.000", "7.000", "4.000", "0.000", "7.000"),
    "EE08": ("2.000", "4.000", "10.000", "5.000", "1.000", "11.000"),
    "EE09": ("4.000", "4.000", "4.000", "4.000", "0.000", "4.000"),
}


def _form_for(code):
    case = CASES[code]
    form = {k: v for k, v in case.items() if k not in ("device", "bias")}
    form["device"] = case["device"]
    form["bias"] = case["bias"]
    return form


class TestGetForm(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.testing = True
        self.client = self.app.test_client()

    def test_default_is_jfet_self_with_only_relevant_fields(self):
        resp = self.client.get("/")
        html = resp.get_data(as_text=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn('name="rs_kohm"', html)
        self.assertNotIn('name="r1_kohm"', html)
        self.assertNotIn('name="vg_v"', html)
        self.assertIn('name="bias" value="self"', html)
        self.assertNotIn("<script", html)
        self.assertNotIn('id="result"', html)

    def test_device_emos_defaults_to_fixed(self):
        resp = self.client.get("/?device=emos")
        html = resp.get_data(as_text=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn('name="vt_v"', html)
        self.assertIn('name="k_ma_per_v2"', html)
        self.assertIn('name="vg_v"', html)
        self.assertIn('name="bias" value="fixed"', html)
        self.assertNotIn('name="rs_kohm"', html)

    def test_unsupported_pair_shows_thai_error_and_falls_back(self):
        resp = self.client.get("/?device=emos&bias=self")
        html = resp.get_data(as_text=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn("ไม่รองรับ", html)
        self.assertIn('name="bias" value="fixed"', html)
        self.assertNotIn('id="result"', html)

    def test_case_ee03_prefills_divider_values(self):
        resp = self.client.get("/?case=EE03")
        html = resp.get_data(as_text=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn('name="device" value="jfet"', html)
        self.assertIn('name="bias" value="divider"', html)
        self.assertIn('name="r1_kohm"', html)
        self.assertIn('name="r2_kohm"', html)
        self.assertIn('name="r1_kohm" value="400"', html)
        self.assertIn('name="r2_kohm" value="100"', html)

    def test_case_ee09_prefills_feedback(self):
        resp = self.client.get("/?case=EE09")
        html = resp.get_data(as_text=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn('name="device" value="emos"', html)
        self.assertIn('name="bias" value="feedback"', html)
        self.assertIn('name="vdd_v" value="12"', html)
        self.assertNotIn('name="rs_kohm"', html)
        self.assertNotIn('name="r1_kohm"', html)

    def test_unknown_case_is_friendly_error(self):
        resp = self.client.get("/?case=EE99")
        html = resp.get_data(as_text=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn("EE99", html)
        self.assertIn("ไม่พบ", html)
        self.assertNotIn('id="result"', html)

    def test_case_wins_over_explicit_device_and_bias(self):
        resp = self.client.get("/?case=EE03&device=emos&bias=fixed")
        html = resp.get_data(as_text=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn('name="device" value="jfet"', html)
        self.assertIn('name="bias" value="divider"', html)
        self.assertNotIn('name="bias" value="fixed"', html)

    def test_unknown_device_falls_back_with_error(self):
        resp = self.client.get("/?device=foo")
        html = resp.get_data(as_text=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn("foo", html)
        self.assertIn('name="bias" value="self"', html)
        self.assertNotIn('id="result"', html)


class TestPostSolve(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.testing = True
        self.client = self.app.test_client()

    def test_all_nine_cases(self):
        for code, expected in EXPECTED.items():
            with self.subTest(code=code):
                resp = self.client.post("/", data=_form_for(code))
                html = resp.get_data(as_text=True)
                self.assertEqual(resp.status_code, 200)
                idq, vgsq, vdsq, vg, vs, vd = expected
                self.assertIn(f'data-field="idq_ma">{idq}<', html)
                self.assertIn(f'data-field="vgsq_v">{vgsq}<', html)
                self.assertIn(f'data-field="vdsq_v">{vdsq}<', html)
                self.assertIn(f'data-field="vg_v">{vg}<', html)
                self.assertIn(f'data-field="vs_v">{vs}<', html)
                self.assertIn(f'data-field="vd_v">{vd}<', html)
                self.assertIn("Saturation", html)
                self.assertGreaterEqual(html.count("<svg"), 3)
                self.assertIn("Transfer", html)
                self.assertIn("Load Line", html)
                self.assertNotIn("<script", html)

    def test_validation_error_has_no_result_or_svg(self):
        form = _form_for("EE02")
        form["rs_kohm"] = ""
        resp = self.client.post("/", data=form)
        html = resp.get_data(as_text=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn("กรุณากรอก", html)
        self.assertNotIn('id="result"', html)
        self.assertNotIn("<svg", html)
        self.assertNotIn("Saturation", html)

    def test_jfet_positive_vg_is_rejected_without_stale_result(self):
        ok = self.client.post("/", data=_form_for("EE01"))
        self.assertIn('id="result"', ok.get_data(as_text=True))
        form = _form_for("EE01")
        form["vg_v"] = "1"
        resp = self.client.post("/", data=form)
        html = resp.get_data(as_text=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn("JFET", html)
        self.assertIn("บวก", html)
        self.assertNotIn('id="result"', html)
        self.assertNotIn("<svg", html)
        self.assertNotIn("Saturation", html)

    def test_garbage_number_is_friendly_error(self):
        form = _form_for("EE03")
        form["r1_kohm"] = "abc"
        resp = self.client.post("/", data=form)
        html = resp.get_data(as_text=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn("ตัวเลข", html)
        self.assertNotIn('id="result"', html)
        self.assertNotIn("<svg", html)

    def test_no_physical_root_contract(self):
        form = {
            "device": "jfet",
            "bias": "divider",
            "vdd_v": "15",
            "rd_kohm": "1",
            "rs_kohm": "1",
            "r1_kohm": "100",
            "r2_kohm": "400",
            "idss_ma": "8",
            "vp_v": "-4",
        }
        resp = self.client.post("/", data=form)
        html = resp.get_data(as_text=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn("No physical root", html)
        self.assertIn("ไม่พบคำตอบทางกายภาพ", html)
        self.assertIn("—", html)
        self.assertNotIn("Saturation", html)
        self.assertNotIn("Q-point", html)
        self.assertGreaterEqual(html.count("<svg"), 3)

    def test_cutoff_warning_has_no_saturation(self):
        form = _form_for("EE01")
        form["vg_v"] = "-5"
        resp = self.client.post("/", data=form)
        html = resp.get_data(as_text=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn("Cutoff", html)
        self.assertIn("UNRELIABLE", html)
        self.assertNotIn("Saturation", html)


if __name__ == "__main__":
    unittest.main()
