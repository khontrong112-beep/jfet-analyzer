import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from src.cli import main


class TestCli(unittest.TestCase):
    def _run(self, argv):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main(argv)
        return code, buf.getvalue()

    def test_success_prints_q_point_and_units(self):
        code, out = self._run(["--idss", "8", "--vp", "-4", "--vdd", "15",
                               "--rd", "2", "--rs", "1", "--vgs", "-2"])
        self.assertEqual(code, 0)
        self.assertIn("IDQ", out)
        self.assertIn("mA", out)
        self.assertIn("Saturation", out)

    def test_low_vdd_prints_warning(self):
        code, out = self._run(["--idss", "8", "--vp", "-4", "--vdd", "6",
                               "--rd", "2", "--rs", "1", "--vgs", "-2"])
        self.assertEqual(code, 0)
        self.assertIn("UNRELIABLE", out)
        self.assertIn("Model not applicable", out)

    def test_low_vdd_does_not_print_negative_zero(self):
        code, out = self._run(["--idss", "8", "--vp", "-4", "--vdd", "6",
                               "--rd", "2", "--rs", "1", "--vgs", "-2"])
        self.assertEqual(code, 0)
        self.assertNotIn("-0.000", out)

    def test_invalid_input_prints_thai_error_and_no_result(self):
        code, out = self._run(["--idss", "8", "--vp", "4", "--vdd", "15",
                               "--rd", "2", "--rs", "1", "--vgs", "-2"])
        self.assertEqual(code, 2)
        self.assertIn("VP", out)
        self.assertNotIn("IDQ", out)

    def test_q_point_is_passed_to_plot(self):
        with patch("src.cli.save_transfer_curve") as save:
            code, _ = self._run(["--idss", "8", "--vp", "-4", "--vdd", "15",
                                 "--rd", "2", "--rs", "1", "--vgs", "-2"])
        self.assertEqual(code, 0)
        save.assert_called_once()
        _, kwargs = save.call_args
        self.assertAlmostEqual(kwargs["q_point"][0], -2.0, places=3)
        self.assertAlmostEqual(kwargs["q_point"][1], 2.0, places=3)
        self.assertEqual(kwargs["status"], "Saturation")
