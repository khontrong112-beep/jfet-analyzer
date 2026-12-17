import os
import tempfile
import unittest

from src.plot import save_transfer_curve


POINTS = [(0.0, 0.0), (1.0, 2.0), (2.0, 8.0)]


class TestPlot(unittest.TestCase):
    def test_saves_png_without_q_point(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "plain.png")
            save_transfer_curve(POINTS, path)
            self.assertGreater(os.path.getsize(path), 0)

    def test_saves_png_with_q_point_and_status(self):
        with tempfile.TemporaryDirectory() as folder:
            for status in ("Saturation", "Model not applicable"):
                path = os.path.join(folder, f"q_{status.replace(' ', '_')}.png")
                save_transfer_curve(
                    POINTS, path, q_point=(2.0, 8.0), status=status
                )
                self.assertGreater(os.path.getsize(path), 0)
