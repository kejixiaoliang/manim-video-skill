"""Keep each measurement attached to its original input during a rearrangement."""

import numpy as np


def rearrange(points, progress, *, center=960 + 438j, pitch=8, bend=128):
    """Screen coordinates (positive imaginary axis down), in original input order.

    Return the projected points and individual eased progress values. A point
    never changes identity. This is a layout change, not a physical trajectory.
    """
    z = np.asarray(points, dtype=complex)
    if z.ndim != 1 or len(z) < 2 or not np.isfinite(z).all():
        raise ValueError("Pass at least two finite, ordered points")
    if not np.isfinite(progress) or not 0 <= progress <= 1 or pitch <= 0:
        raise ValueError("Check unit interval and slot spacing")
    index = np.arange(len(z))
    fraction = index / (len(z) - 1)
    dest = center + (index - (len(z) - 1) / 2) * pitch
    u = np.clip((progress - 0.32 * fraction) / 0.68, 0, 1)
    u = u * u * u * (10 + u * (-15 + 6 * u))
    delta = 4 * u * (1 - u) * bend * np.cos(np.pi * fraction)
    return (1 - u) * z + u * dest + 1j * delta, u


def classify(points, axis=0):
    """Use the pre-layout abscissa. Keep on-axis points as their own class."""
    z = np.asarray(points)
    if not np.isfinite(z).all() or not np.isfinite(axis):
        raise ValueError("Non-finite sample")
    return np.sign(z.real - axis).astype(int)
