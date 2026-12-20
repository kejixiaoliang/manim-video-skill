"""Offline numerical checks for the Fourier illustration. No LaTeX or recordings needed."""
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "3b1b-math-explainer" / "assets"))
import fourier_pen as pen


class FourierGeometry(unittest.TestCase):
    def test_stationary_origin_and_sample_order(self):
        self.assertEqual(len(pen.DATA), 4096)
        self.assertTrue(np.all(np.diff(pen.DIST) > 0))
        np.testing.assert_allclose(pen.target(pen.DIST), pen.OUTLINE - pen.ORIGIN, atol=1e-13)
        np.testing.assert_allclose(pen.target(pen.BASE).mean(), 0, atol=1e-13)
        np.testing.assert_array_equal(pen.K[:3], [-1, 1, 2])
        self.assertTrue(np.all(np.diff(abs(pen.C)) <= 0))

    def test_arrows_and_contour_use_the_same_clock(self):
        for count in (1, 2, 3, 9, 25, 65):
            for j in (0, 1, 803, 1024, 3059, 4095):
                t = j / pen.SAMPLE_COUNT
                points = pen.chain(count, t)
                np.testing.assert_allclose(abs(np.diff(points)), abs(pen.C[:count]), atol=1e-12)
                np.testing.assert_allclose(points, pen.chain(count, t + 1), atol=1e-12)
                np.testing.assert_allclose(pen.trace(count)[j], points[-1], atol=1e-12)

    def test_local_error_can_increase(self):
        global9, tip9 = pen.error(9)
        global25, tip25 = pen.error(25)
        self.assertLess(global25, global9)
        self.assertGreater(tip25, tip9)
        self.assertLess(pen.error(65)[1], tip9)
        np.testing.assert_allclose(
            [global9, global25, tip9, tip25], [0.057, 0.014, 0.050, 0.057], atol=0.0005
        )
        for n in (9, 25, 65):
            rms = np.sqrt(np.mean(abs(pen.trace(n) - pen.target(pen.BASE)) ** 2))
            self.assertAlmostEqual(pen.error(n)[0], rms)
            self.assertAlmostEqual(pen.error(n)[0], np.linalg.norm(pen.C[n:]))

    def test_fixed_camera_before_and_after_switch(self):
        for locked in (True, False):
            poses = [pen.zoom_pose(frame, locked) for frame in range(3556, 4194)]
            self.assertTrue(all(p == poses[0] for p in poses))
            self.assertEqual([pen.number_at(f) for f in (3949, 3950, 4038, 4066)], [9, 25, 9, 25])
            gap = pen.nose_y(25, 3950, locked) - pen.nose_y(9, 3949, locked)
            self.assertAlmostEqual(gap, (pen.error(25)[1] - pen.error(9)[1]) * poses[0][1])
            self.assertAlmostEqual(gap, 1.553 if locked else 34.17, delta=0.15)

    def test_first_push_keeps_the_pen_in_view(self):
        from unittest.mock import Mock

        for t in range(190, 396):
            ink = Mock()
            pen.opening(ink, t)
            n, u, project, *_ = ink.rig.call_args.args
            p = project(pen.chain(n, u)[-1])
            self.assertTrue(100 < p.real < 1820 and 30 < p.imag < 830, (t, p))

    def test_no_ghost_or_answer_during_the_question(self):
        from unittest.mock import Mock

        for t in (3764, 3830, 3900, 3949, 3950, 3970):
            for locked in (False, True):
                ink = Mock()
                pen.corner(ink, t, locked)
                ghost = any(
                    len(call.args[0]) > 100 and call.args[1] == pen.OLD for call in ink.line.call_args_list
                )
                self.assertEqual(ghost, t >= 3950)
                texts = {call.args[0] for call in ink.label.call_args_list if call.args[4] > 0.05}
                if t < 3950:
                    self.assertNotIn("0.057", texts)
                if t >= 3970:
                    self.assertIn("0.057", texts)


if __name__ == "__main__":
    unittest.main()
