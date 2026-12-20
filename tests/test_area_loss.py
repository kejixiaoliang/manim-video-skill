"""Numerical and staging checks for the second fixed-perimeter example."""
import sys
import unittest
from pathlib import Path

import numpy as np

ASSETS = Path(__file__).resolve().parents[1] / "skills" / "3b1b-math-explainer" / "assets"
sys.path.insert(0, str(ASSETS))
import area_loss as film


class AreaLoss(unittest.TestCase):
    def test_perimeter_and_loss(self):
        for a in (0.4, 4, 7.3):
            for d in np.linspace(0, 0.999 * a, 93):
                w, h, area, loss = film.measure(d, a)
                self.assertAlmostEqual(2 * (w + h), 4 * a)
                self.assertAlmostEqual(a * a - area, loss)
                x, y = film.strip_vertices(d, 1, 1, a).T
                np.testing.assert_allclose(
                    [x.min(), x.max(), y.min(), y.max()], [0, a - d, a - d, a], atol=1e-12
                )
        for d in (-1, 4, 5):
            with self.assertRaises(ValueError):
                film.measure(d)

    def test_drop_is_vertical_and_in_area_units(self):
        unit = film.chart_xy(4, 16)[1] - film.chart_xy(4, 15)[1]
        for d in (0, 0.5, 1, 1.3, 2):
            w, h, area, loss = film.measure(d)
            self.assertAlmostEqual(film.area(w), area)
            self.assertAlmostEqual(film.area(h), area)
            diff = film.chart_xy(w, 16) - film.chart_xy(w, area)
            np.testing.assert_allclose(diff, [0, loss * unit, 0], atol=1e-12)

    def test_rigid_strip_and_clearance(self):
        previous = None
        for t in range(film.LAST):
            d, turn, slide = film.state(t)
            corners = film.strip_vertices(d, turn, slide)
            lengths = np.linalg.norm(np.roll(corners, -1, axis=0) - corners, axis=1)
            np.testing.assert_allclose(lengths, [d, 4 - d, d, 4 - d], atol=1e-12)
            if previous and (turn, slide) != previous[1:]:
                self.assertAlmostEqual(previous[0], d, msg=f"Resize during a move at {t}")
            previous = (d, turn, slide)
            if slide > 0:
                self.assertGreaterEqual(corners[:, 1].min(), 4 - d - 1e-12)
            else:
                self.assertGreaterEqual(corners[:, 0].min(), 4 - 1e-12)
        with self.assertRaises(ValueError):
            film.strip_vertices(1, 0.5, 0.5)

    def test_paired_states_and_closure(self):
        for t, d in [(1347, 1), (1857, 2), (2608, 2), (2680, 1), (2751, 0)]:
            np.testing.assert_allclose(film.state(t), (d, 1, 1))
        values = [film.state(t)[0] for t in range(2608, 2752)]
        self.assertTrue(all(b <= a for a, b in zip(values, values[1:])))

    def test_no_false_intermediate_equality(self):
        class Recorder:
            def __init__(self):
                self.visible = set()

            def text(self, value, pos, size, color, alpha):
                if alpha > 0.05:
                    self.visible.add(value)

            def rect(self, *args):
                pass

        for t in range(2441, 2596):
            page = Recorder()
            film.perimeter_proof(page, t)
            if {"A", "=", "a^2"} <= page.visible:
                self.assertIn("-", page.visible, f"Misleading identity on frame {t}")


if __name__ == "__main__":
    unittest.main()
