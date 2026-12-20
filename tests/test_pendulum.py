"""Ordered samples and their projections. No video files or paid services."""

import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "3b1b-math-explainer" / "assets" / "pendulum"))
from reorder import classify, rearrange
from physics import HZ, COUNT, solve, geometry, energy


class PendulumExperiment(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.state = solve(np.linspace(0, 0.1, COUNT))
        cls.elbow, cls.bob, cls.velocity = geometry(cls.state)

    def test_rods_and_energy(self):
        np.testing.assert_allclose(abs(self.elbow), 1, atol=1e-12)
        np.testing.assert_allclose(abs(self.bob - self.elbow), 1, atol=1e-12)
        values = energy(self.state)
        self.assertLess(np.max(abs(values - values[:, :1])), 1e-6)

    def test_hidden_velocities_and_middle_start(self):
        k = 1610
        x = self.bob[:, k]
        self.assertLess(abs(x[0] - x[-1]), 0.06)
        self.assertGreater(abs(x[0] - x[100]), 1.5)
        self.assertLess(self.velocity[0, k].real, 0)
        self.assertGreater(self.velocity[-1, k].real, 0)
        for side in (-1, 1):
            a = self.bob[:, k + side * round(0.2 * HZ)]
            self.assertGreater(abs(a[0] - a[-1]), 1.5)

    def test_first_two_samples(self):
        d = abs(self.bob[0] - self.bob[1])
        self.assertAlmostEqual(d[0] * 1e6, 8.73, places=2)
        self.assertAlmostEqual(d[10 * HZ], 0.061, places=3)
        self.assertAlmostEqual(d[13 * HZ], 3.80, places=2)
        tags = classify(self.bob[:, -1])
        self.assertEqual((int(sum(tags < 0)), int(sum(tags > 0))), (89, 112))
        self.assertEqual(list(tags[:2]), [-1, 1])

    def test_sort_by_initial_angle(self):
        z = 960 + 234j + self.bob[:, -1] * 278
        seq = np.array([rearrange(z, t)[0] for t in np.linspace(0, 1, 100)])
        np.testing.assert_allclose(seq[0], z)
        np.testing.assert_allclose(seq[-1], 160 + 8 * np.arange(COUNT) + 438j)
        self.assertGreater(seq.imag.min(), 30)
        self.assertLess(seq.imag.max(), 805)
        self.assertLess(abs(np.diff(seq, axis=0)).max(), 70)
        # The first and last identities have different travel durations on screen.
        _, phase = rearrange(z, 0.4)
        self.assertGreater(phase[0], phase[-1])

    def test_boundary_is_explicit(self):
        np.testing.assert_array_equal(classify([1, 2 + 1j, 3], axis=2), [-1, 0, 1])
        for bad in ([0], [0, np.inf], [[0, 1]]):
            with self.assertRaises(ValueError):
                rearrange(bad, 0.5)
        for t in [-1, 2, np.nan]:
            with self.assertRaises(ValueError):
                rearrange([0, 1], t)
