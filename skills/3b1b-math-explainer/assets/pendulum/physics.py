"""Two equal point masses with unit length massless rods. Angles from down."""

import json
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

HERE = Path(__file__).resolve().parent
G = 9.81
HZ = 240
END = 15.5
COUNT = 201
TIMES = np.arange(int(HZ * END) + 1) / HZ


def rhs(_, flat):
    a, w, b, v = flat.reshape(4, -1)
    c = np.cos(a - b)
    s = np.sin(a - b)
    x = -v * v * s - 2 * G * np.sin(a)
    y = w * w * s - G * np.sin(b)
    u = (x - c * y) / (2 - c * c)
    return np.r_[w, u, v, y - c * u]


def solve(offsets, tol=1e-13):
    start = np.zeros((4, len(offsets)))
    start[0] = np.deg2rad(120)
    start[2] = np.deg2rad(-10 + np.asarray(offsets))
    result = solve_ivp(
        rhs,
        (0, END),
        start.ravel(),
        method="DOP853",
        rtol=tol,
        atol=tol * 0.01,
        t_eval=TIMES,
        max_step=1 / 220 if tol >= 1e-13 else 1 / 360,
    )
    if not result.success:
        raise RuntimeError(result.message)
    return result.y.reshape(4, len(offsets), -1)


def geometry(states):
    a, w, b, v = states
    # Image convention: positive imaginary axis points down.
    p, r = 1j * np.exp(-1j * a), 1j * np.exp(-1j * b)
    return p, p + r, -1j * (w * p + v * r)


def energy(states):
    a, w, b, v = states
    return w * w + 0.5 * v * v + w * v * np.cos(a - b) - G * (2 * np.cos(a) + np.cos(b))


if __name__ == "__main__":
    for name in ("media", "review"):
        (HERE / name).mkdir(exist_ok=True)
    samples = np.linspace(0, 0.1, COUNT)
    sol = solve(samples)
    p, q, vel = geometry(sol)
    drift = np.max(np.abs(energy(sol) - energy(sol)[:, :1]))
    other = solve(samples, 2.4e-14)
    err = np.max(abs(geometry(other)[1] - q))
    print("energy", drift, "position", err, flush=True)
    assert drift < 1e-6
    side = np.sum(q.real[:, -1] < 0)
    print("left", side, "right", COUNT - side, "near axis", min(abs(q.real[:, -1])))
    d = abs(q[0] - q[-1])
    j = 6 * HZ + np.argmin(d[6 * HZ + 144 : 6 * HZ + 184]) + 144
    print(j, "closest", TIMES[j], d[j], p[[0, -1], j], q[[0, -1], j], vel[[0, -1], j])
    print("switches", np.where(np.diff(np.sign(q.real[:, -1])))[0])
    for t in [0, 2, 4, 5, 6, 6.5, 6.7, 6.9, 7, 8, 9, 10, 11, 12, 13, 14, 15, 15.5]:
        i = round(t * HZ)
        print(
            t,
            round(d[i], 5),
            np.sum(q.real[:, i] < 0),
            q[[0, 1, 20, 50, 100, -1], i].real.round(2),
        )
    assert np.all((q.real[:, -1] < 0) == (geometry(other)[1].real[:, -1] < 0))
    assert err < 1e-3
    np.savez(HERE / "media" / "data.npz", p=p, q=q, vel=vel[[0, -1]])
    (HERE / "review" / "model.json").write_text(
        json.dumps(
            {
                "energy_max_drift_J": float(drift),
                "max_change_m": float(err),
                "near_frame_240Hz": int(j),
                "near_m": float(d[j]),
                "left": int(side),
                "side_changes": np.where(np.diff(np.sign(q.real[:, -1])))[0].tolist(),
                "time": TIMES[::24].tolist(),
                "distance": d[::24].tolist(),
            },
            indent=2,
        )
    )
