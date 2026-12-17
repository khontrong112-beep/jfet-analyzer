import unittest
from src.validate import parse_argv, ValidationError


class TestParseArgv(unittest.TestCase):
    BASE = ["--idss", "8", "--vp", "-4", "--vdd", "15",
            "--rd", "2", "--rs", "1", "--vgs", "-2"]

    def test_valid_input_parses(self):
        p = parse_argv(self.BASE)
        self.assertAlmostEqual(p.idss_ma, 8.0)
        self.assertAlmostEqual(p.vp_v, -4.0)
        self.assertAlmostEqual(p.vgs_v, -2.0)

    def test_positive_vp_is_rejected(self):
        argv = self.BASE.copy()
        argv[3] = "4"
        with self.assertRaises(ValidationError):
            parse_argv(argv)

    def test_zero_rs_is_rejected(self):
        argv = self.BASE.copy()
        argv[9] = "0"
        with self.assertRaises(ValidationError):
            parse_argv(argv)

    def test_vgs_above_zero_is_rejected(self):
        argv = self.BASE.copy()
        argv[11] = "1"
        with self.assertRaises(ValidationError):
            parse_argv(argv)

    def test_non_numeric_is_rejected(self):
        argv = self.BASE.copy()
        argv[1] = "abc"
        with self.assertRaises(ValidationError):
            parse_argv(argv)
