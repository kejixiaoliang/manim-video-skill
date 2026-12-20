"""The hidden half of a double pendulum, original Manim CE film."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from stage import *

data = np.load(ROOT / "media/data.npz")
P, Q, V = data["p"], data["q"], data["vel"]
clock = json.loads((ROOT / "timing.json").read_text())
T = clock["start"]
CROSS = 1610 / 240
STOP = clock["stop"]
LAST = round(T[-1] * 30)
ICE = "#45D7FF"
FIRE = "#FF9952"
GREEN = "#88FFC0"
ASH = "#ADBBCB"
PEARL = "#E9F1F9"
CENTER = 960 + 426j
HINGE = 960 + 234j
U = 278
AIM = (Q[0, 1610] + Q[-1, 1610]) / 2
ZERO = (Q[0, 0] + Q[-1, 0]) / 2
D = abs(Q[0] - Q[-1])
COL = (ICE, FIRE)
IDS = (0, 200)


def sample(v, s):
    k = max(0, min(3720, s * 240))
    j = int(k)
    return mix(v[..., j], v[..., min(3720, j + 1)], k - j)


def color(i):
    a, b = (ICE, GREEN) if i < 100 else (GREEN, FIRE)
    k = (i if i < 100 else i - 100) / 100
    return "#" + "".join(
        f"{round(mix(int(a[j:j+2],16),int(b[j:j+2],16),k)):02x}" for j in (1, 3, 5)
    )


SPECTRUM = [color(i) for i in range(201)]


class Studio(Ink):
    def text(self, s, z, h=39, c=PEARL, a=1, math=False):
        if a < 0.006:
            return
        x = self.x
        path, _ = letters(s, math)
        x.save()
        x.translate(z.real, z.imag)
        x.scale(h, h)
        x.append_path(path)
        self.color(c, a)
        x.fill()
        x.restore()

    def digits(self, s, z, h=48, c=WHITE, a=1):
        if a < 0.005:
            return
        x = self.x
        x.save()
        x.select_font_face("Cambria")
        x.set_font_size(h * 1.31)
        left, top, w, ht, *_ = x.text_extents(s)
        x.move_to(z.real - w / 2 - left, z.imag - ht / 2 - top)
        self.color(c, a)
        x.show_text(s)
        x.new_path()
        x.restore()

    def marble(self, p, r, c, a=1):
        if a < 0.005:
            return
        self.bead(p, c, r * 0.72, a)
        x = self.x
        g = cairo.RadialGradient(
            (p - 0.38 * r - 0.46j * r).real,
            p.imag - 0.46 * r,
            0.01 * r,
            p.real,
            p.imag,
            r,
        )
        for u, col, d in [
            (0, "#FFFFFF", 1),
            (0.15, c, 1),
            (0.49, c, 0.92),
            (0.86, c, 0.34),
            (1, c, 0.84),
        ]:
            g.add_color_stop_rgba(u, *[v * d for v in rgb(col)], a)
        x.arc(p.real, p.imag, r, 0, tau)
        x.set_source(g)
        x.fill()
        self.circle(p, r, c, max(1.4, r * 0.033), a * 0.85)
        self.circle(p - r * (0.37 + 0.47j), r * 0.085, WHITE, 1, a * 0.96, True)

    def guide(self, o, a):
        self.line([o - 600j, o + 800j], ASH, 2, a * 0.61, (9, 12))

    def pin(self, o, a=1):
        if not (-60 < o.imag < 900 and -100 < o.real < 2020):
            return
        self.line([o - 60, o + 60], ASH, 3, a * 0.65)
        for i in range(-3, 4):
            self.line([o + i * 16, o + i * 16 + 10 - 12j], ASH, 2, a * 0.55)
        self.circle(o, 10, DEEP, 1, a, True)
        self.circle(o, 10, PEARL, 2.8, a)
        self.circle(o, 3, PEARL, 2, a, True)

    def meter(self, x, y, a=1, h=18, col=PEARL):
        if a <= 0.001 or abs(y - x) < 1:
            return
        z = 1j * (x - y) / abs(x - y) * h
        self.line([x, y], col, 2.5, a)
        for v in [x, y]:
            self.line([v - z, v + z], col, 2.8, a)

    def halo(self, z, t, at, c=AMBER, size=105):
        u = ramp(t, at, at + 0.84)
        self.circle(z, mix(20, size, u), c, 4 * (1 - u) + 1, 4 * u * (1 - u) ** 2)

    def rod(self, o, p, z, c, a):
        if a < 0.005:
            return
        self.line([o, p, z], c, 8, a * 0.15, lum=0.25)
        self.line([o, p, z], c, 4, a * 0.87)
        self.line([o, p, z], WHITE, 1.5, a * 0.46)
        self.circle(p, 11, c, 2, a)
        self.circle(p, 8, DEEP, 1, a, True)
        self.circle(p, 5, c, 1, a, True)

    def comet(self, j, o, u, c, s, length, alpha=1, width=5):
        if length < 0.002 or alpha <= 0.004:
            return
        points = o + u * sample(Q[j], s)
        for n in range(12):
            start = max(0, s - length * (1 - n / 12))
            stop = max(0, s - length * (1 - (n + 1) / 12))
            if stop <= start:
                continue
            seg = Q[j, int(start * 240) + 1 : int(stop * 240) + 1]
            path = o + u * np.r_[sample(Q[j], start), seg, sample(Q[j], stop)]
            self.line(
                path,
                c,
                width * (0.29 + n * 0.066),
                alpha * ((n + 1) / 12) ** 1.24,
                lum=0.85,
            )

    def pair(
        self, s, o=HINGE, u=U, arms=1, tail=0.49, r=18, second=200, split=0, fade=1
    ):
        result = []
        for j, c, dx in zip((0, second), COL, (-split, split)):
            h = o + dx
            p = h + u * sample(P[j], s)
            q = h + u * sample(Q[j], s)
            self.comet(j, h, u, c, s, tail, fade, 6)
            self.rod(h, p, q, c, arms * fade)
            self.pin(h, arms * fade)
            result.append(q)
        x, y = result
        if abs(x - y) < r * 1.5:
            self.marble(x, r * 1.26, ICE, fade)
            self.marble(y, r * 0.69, FIRE, fade)
        else:
            for z, c in zip(result, COL):
                self.marble(z, r, c, fade)
        return result

    def stopwatch(self, s, a=1, z=1630 + 140j):
        self.digits(f"{s:05.2f} s", z, 44, PEARL, a)
        self.line([z - 98 + 47j, z + 98 + 47j], ASH, 2, 0.4 * a)
        self.line([z - 98 + 47j, z - 98 + 47j + 196 * s / 15.5], GREEN, 3, a)


def intro(b, t):
    reveal = T[2] - 0.58
    s = interp(
        t,
        [
            (reveal, CROSS),
            (T[3] - 0.36, CROSS + 0.202),
            (T[4], CROSS + 0.202),
            (T[5] - 0.45, CROSS - 0.182),
            (T[5] + 0.22, CROSS - 0.182),
            (T[6] - 0.19, CROSS),
        ],
    )
    zoom = interp(
        t,
        [
            (0, 3450),
            (reveal, 4000),
            (reveal + 1.6, 730),
            (T[4] - 0.5, 755),
            (T[4] + 0.62, 590),
            (T[5] - 0.42, 595),
            (T[6], 1440),
            (T[6] + 3, 1550),
            (T[7] - 0.2, U),
        ],
    )
    pull = ease(t, T[6] + 3, T[7] - 0.2)
    m, n = sample(Q[[0, 200]], s)
    half = (m - n) * 0.5
    # Bound both balls during the shot. Smoothly approach either axis limit.
    zoom = (zoom**-6 + (abs(half.real) / 774) ** 6 + (abs(half.imag) / 298) ** 6) ** (
        -1 / 6
    )
    origin = mix(CENTER, HINGE + U * (m + n) * 0.5, pull) - zoom * (m + n) * 0.5
    a = span(t, 0.6, 1.5, reveal - 0.45, reveal)
    for sign, word in [(-1, "左"), (1, "右")]:
        z = CENTER + sign * 465
        b.text(word, z, 76, PEARL, a)
        b.arrow(z + sign * 85, z + sign * mix(120, 249, ease(t, 1.5, 3.2)), ASH, 4, a)
    r = interp(t, [(0, 44), (reveal, 53), (T[2] + 1.2, 25), (T[6], 23), (T[7], 17)])
    path = (
        span(t, reveal, reveal + 0.34, T[3] + 0.2, T[4]) * 0.12
        + span(t, T[5] - 0.4, T[5] + 0.1, T[7] - 0.78, T[7]) * 0.066
    )
    xy = b.pair(
        s, origin, zoom, pull, min(path, max(0, s - CROSS)) if t < T[4] else path, r
    )
    for j, c in zip(IDS, COL):
        a = span(t, T[2] + 0.7, T[3] + 0.2, T[4] - 0.26, T[4] + 0.38)
        for k in range(1, 7):
            z = origin + zoom * sample(Q[j], CROSS + 0.202 * k / 7)
            b.circle(z, 6.3, c, 1, a * (0.23 + 0.1 * k), True)
    b.halo(xy[0], t, 1.23, ICE, 160)
    b.text("回 放", 960 + 102j, 33, AMBER, span(t, T[4], T[4] + 0.4, T[5] - 0.5, T[5]))
    for z, v, c in zip(xy, V[:, 1610], COL):
        show = span(t, T[5] + 0.35, T[6] + 0.2, T[6] + 3, T[7] - 0.3)
        b.arrow(z, z + v * 70 * show, c, 7, show)
    b.text(
        "速 度", 1540 + 159j, 42, PEARL, span(t, T[6], T[6] + 0.6, T[6] + 3, T[6] + 3.6)
    )


def setup(b, t):
    restart = ease(t, T[7] + 0.43, T[7] + 2.74)
    s = CROSS * (1 - restart)
    split = 410 * span(t, T[9] + 0.55, T[10] - 0.1, T[10] + 1.18, T[10] + 2.9)
    mag = span(t, T[11] + 0.65, T[11] + 3.05, T[13] - 0.18, T[13] + 1.88)
    u = U * exp(log(1180) * mag)
    z = mix(HINGE + U * ZERO, CENTER - 38j, mag)
    o = z - u * ZERO
    guide = span(t, T[7] + 2.65, T[8] + 0.46, T[9], T[9] + 0.76)
    b.guide(HINGE, guide)
    for dx, name in [(-410, "左？"), (410, "右？")]:
        b.text(name, 960 + dx + 565j, 49, PEARL, guide)
    b.text(
        "回到起点",
        365 + 380j,
        42,
        ASH,
        span(t, T[7] + 0.4, T[7] + 1, T[7] + 2.4, T[7] + 3),
    )
    b.digits("15.5 s", 960 + 107j, 54, AMBER, guide)
    x, y = b.pair(
        s, o, u, 1, 0.11 * 4 * restart * (1 - restart), 18 + 20 * mag, split=split
    )
    b.text(
        "双摆",
        306 + 187j,
        63,
        PEARL,
        span(t, T[9] + 0.5, T[9] + 1.3, T[10] + 1.2, T[10] + 2),
    )
    if split > 1:
        for h, c in [(HINGE - split, ICE), (HINGE + split, FIRE)]:
            b.line(
                [h, h + U * P[0, 0]],
                WHITE,
                5,
                span(t, T[10], T[10] + 0.3, T[10] + 1, T[10] + 1.6),
            )
    ang = span(t, T[10] + 1.98, T[10] + 2.66, T[11] + 0.72, T[11] + 1.36)
    b.text(r"0.1^\circ", 1480 + 390j, 65, AMBER, ang, True)
    b.line([1390 + 457j, 1320 + 490j, x + 26 + 26j], AMBER, 2, ang)
    b.halo(x, t, T[10] + 2.71, AMBER, 101)
    b.digits(
        "1 m",
        1094 + 99j,
        37,
        PEARL,
        span(t, T[11] - 0.23, T[11] + 0.1, T[11] + 0.88, T[11] + 1.22),
    )
    a = span(t, T[11] + 2.67, T[11] + 3.35, T[13], T[13] + 0.35)
    if a:
        mid = (x + y) / 2
        b.meter(x + 174j, y + 174j, a)
        for v in [x, y]:
            b.line([v + 54j, v + 173j], ASH, 2, a, (6, 8))
        b.digits(
            "1.7 mm",
            mid + 260j,
            57,
            WHITE,
            span(t, T[12], T[12] + 0.34, T[13], T[13] + 0.32),
        )
        b.digits("1180×", 1630 + 144j, 39, ASH, a)
    b.halo(x, t, T[14] + 0.25, ICE, 90)


from reorder import rearrange, classify


def crossing(b, t):
    now = t - clock["release"]
    s = min(CROSS, now)
    if t >= T[18]:
        s = interp(
            t,
            [
                (T[18] + 2.4, CROSS),
                (T[19] + 0.72, CROSS - 0.2),
                (T[20] - 0.16, CROSS - 0.2),
                (T[20] + 1.58, CROSS),
                (T[21] - 0.31, CROSS),
                (T[21] + 1.04, CROSS + 0.2),
                (T[22], CROSS + 0.2),
                (T[22] + 1.55, CROSS),
            ],
        )
    side = span(t, T[18], T[18] + 1.78, T[22], T[22] + 1.53)
    o = HINGE - 522 * side
    u = U - 26 * side
    b.stopwatch(s, max(0, 1 - side * 4))
    b.guide(o, 1 - ease(t, T[17], T[17] + 0.4))
    x, y = b.pair(s, o, u, 1 - 0.67 * side, 0.55 - 0.37 * side)
    b.halo((x + y) / 2, t, T[17], WHITE, 120)
    if side > 0.001:
        h = 1005 + 658j
        b.text("两球间距", 1190 + 190j, 40, ASH, side)
        b.digits(f"{sample(D,s):.3f} m", 1560 + 190j, 53, AMBER, side)
        b.line([h - 340j, h, h + 754], ASH, 2, 0.8 * side)
        for offset in [-0.2, 0, 0.2]:
            pos = h + 365 + 1670 * offset
            b.line([pos - 329j, pos], ASH, 1.3, 0.37 * side, (5, 7))
            b.digits(f"{CROSS+offset:.2f} s", pos + 52j, 30, PEARL, side)
        k = int(s * 240)
        lo = 1610 - 52
        idx = np.arange(lo, k + 1)
        path = h + 365 + (idx - 1610) / 240 * 1670 - 179j * D[idx]
        b.line(path, AMBER, 4, side, lum=1)
        edge = h + 365 + (s - CROSS) * 1670 - 179j * sample(D, s)
        b.line([edge, edge.real + h.imag * 1j], AMBER, 2, side * 0.8)
        b.bead(edge, AMBER, 9, side)
        b.line([x, y], AMBER, 4, side, (8, 6))
    if t < T[22]:
        return
    # No projections of the middle member until the spoken reveal.
    near = span(t, T[22] + 1.62, T[22] + 2.27, T[24] - 0.28, T[24])
    b.circle((x + y) / 2, 62 + 5 * cos(t * 4), AMBER, 2, near)
    b.text("？", (x + y) / 2 - 128, 63, AMBER, near)
    probe = ease(t, T[23] + 1.5, T[23] + 3.82)
    b.halo(x, t, T[23], ICE, 90)
    b.halo(y, t, T[23] + 0.34, FIRE, 90)
    if near and 0 < probe < 1:
        z = mix(420 + 392j, (x + y) * 0.5 - 146, probe) - 101j * sin(pi * probe)
        b.circle(z, 14, GREEN, 2.7, near * sin(pi * probe))
    b.text("起点在正中间", 420 + 276j, 46, GREEN, near)
    for i, c in enumerate((ICE, GREEN, FIRE)):
        z = 240 + 180 * i + 392j
        b.marble(z, 14, c, near)
        if i < 2:
            b.line([z + 28, z + 152], ASH, 2.2, near)
    a = ease(t, T[24], T[24] + 0.16)
    if a:
        p = o + u * sample(P[100], s)
        z = o + u * sample(Q[100], s)
        b.rod(o, p, z, GREEN, 0.89 * a)
        b.comet(100, o, u, GREEN, s, 0.32 * ease(t, T[24], T[24] + 0.92), a, 5)
        b.marble(z, 21, GREEN, a)
        b.halo(z, t, T[24], GREEN, 118)
        k = span(t, T[25] - 0.42, T[25] + 0.39, T[26] + 0.8, T[27] - 0.5)
        b.line([x, mix(x, z, k)], AMBER, 3.6, k, (8, 9))
        b.digits("1.53 m", (x + z) / 2 + 92 + 59j, 45, AMBER, k)
        b.text(
            "其他起点呢？", 436 + 438j, 51, PEARL, ease(t, T[26] + 0.86, T[26] + 1.67)
        )


def spectrum(b, t):
    # Magnified starting line, then the same 201 bobs at normal scale.
    pull = ease(t, T[29] - 0.75, clock["wave"] - 0.09)
    u = U * exp(log(3150) * (1 - pull))
    o = mix(CENTER, HINGE + U * ZERO, pull) - ZERO * u
    q = o + Q[:, 0] * u
    a = 1 - ease(t, T[29] - 0.63, T[29] + 0.15)
    b.line([q[0], q[-1]], ASH, 1.7, a)
    b.text("起点", 960 + 110j, 44, PEARL, a)
    b.digits("1.7 mm", 960 + 202j, 45, AMBER, a)
    b.meter(q[0] - 163j, q[-1] - 163j, a)
    mult = ease(t, T[27] + 1.23, T[28] + 0.7)
    opacity = 1 - ease(t, T[29] - 0.5, T[29] + 0.65)
    for j, z in enumerate(q):
        show = 1 if j in (0, 100, 200) else ramp(mult, j / 205, j / 205 + 0.024)
        if show:
            b.circle(z, 2.57 + 3 * pull, SPECTRUM[j], 1, show, True)
            if j % 20 == 0:
                b.line([z - 16j, z + 16j], SPECTRUM[j], 2, show * a)
    for i in (0, 100, 200):
        b.marble(q[i], mix(13, 8, pull), SPECTRUM[i], 1 - pull)
    if pull > 0.7:
        b.rod(o, o + u * P[0, 0], q[0], ASH, (pull - 0.7) * 1.5)
        b.pin(o, (pull - 0.7) * 2.5)
    n = span(t, T[28] - 0.66, T[28] + 0.21, T[29] - 0.6, T[29] + 0.05)
    b.text(r"200+1=201", 960 + 684j, 65, WHITE, n, True)


def wave_camera(t):
    if t < clock["resume"]:
        s = min(CROSS, max(0, t - clock["wave"]))
    else:
        s = min(15.5, CROSS + t - clock["resume"])
    return s


def stream(b, t):
    s = wave_camera(t)
    points = sample(Q, s)
    elbow = sample(P, s)
    rods = 0.45 * (1 - ease(t, clock["wave"], clock["wave"] + 0.91))
    if rods:
        b.rod(HINGE, HINGE + elbow[0] * U, HINGE + points[0] * U, ASH, rods)
        b.pin(HINGE, rods)
    u = U
    o = HINGE
    focus = span(t, T[30] - 0.5, T[30] + 0.89, T[30] + 1.28, T[30] + 3.39)
    radius = max(abs(points - points[100]))
    u *= 1 + focus * min(22, 254 / (U * max(radius, 0.0001)))
    # A soft follow only while all points still form a single knot.
    o = mix(HINGE + U * points[100], CENTER, focus) - u * points[100]
    xy = o + u * points
    thick = span(t, T[30], T[30] + 1, T[32] + 0.6, clock["resume"] + 0.24)
    beat = span(t, T[31] - 0.24, T[31] + 0.42, T[32] + 0.43, clock["resume"] + 0.05)
    progress = 1 - ease(t, clock["resume"], clock["resume"] + 0.73)
    if s < CROSS + 0.69:
        for j in range(0, 200, 4):
            b.line(
                xy[j : j + 5], SPECTRUM[j], 3 + 3.5 * thick, progress * 0.76, lum=1.1
            )
    # Motion trails of independently simulated samples. No joining distant points.
    if s > 0 and t < STOP:
        k = int(s * 240)
        a = (
            (1 - beat)
            * (1 - thick)
            * (0.16 + 0.52 * ease(t, clock["resume"], clock["resume"] + 1.1))
        )
        for j in range(0, 201, 2):
            path = o + u * Q[j, max(0, k - 36) : k + 1 : 2]
            b.line(path, SPECTRUM[j], 2.5, 0.55 * a)
            b.line(path[-6:], SPECTRUM[j], 3.0, a)
    b.stopwatch(s, max(0, 1 - focus * 4) * max(0, 1 - beat * 3))
    b.text("局部跟随", 1590 + 160j, 36, ASH, max(0, 2 * focus - 1))
    for j, z in enumerate(xy):
        b.circle(z, 6.0, SPECTRUM[j], 1, 0.95, True)
        if j % 3 == 0:
            b.circle(z, 13, SPECTRUM[j], 1, 0.14, True)
    for j in (0, 100, 200):
        b.marble(xy[j], 9 + beat * 6, SPECTRUM[j], progress)
    if beat:
        b.halo(xy[100], t, T[31] + 1.47, GREEN, 101)
        b.halo((xy[0] + xy[-1]) / 2, t, T[31], PEARL, 93)
        b.text("正中间的起点", xy[100] + 208 - 77j, 36, GREEN, beat)
        b.line([xy[100] - 30j, xy[100] + 68 - 74j], GREEN, 2, beat)
        b.text("两个端点", xy[0] + 77j + 28, 34, PEARL, beat)
        b.text("201", 383 + 369j, 89, PEARL, beat, True)
        b.text("个起点", 383 + 480j, 38, ASH, beat)


def order_frame(t, direct):
    a, b = T[36] + 1.54, T[37] - 0.39
    progress = ramp(t, a, b)
    return float(progress >= 0.5) if direct else progress


def line_up(b, t, direct):
    points = Q[:, -1]
    flags = classify(points)
    start = HINGE + U * points
    trans = order_frame(t, direct)
    xy, fraction = rearrange(start, trans)
    moving = span(t, T[36] + 1.32, T[36] + 1.71, T[37] - 0.65, T[37] - 0.28)
    left = ease(t, T[35], T[35] + 0.92)
    right = ease(t, T[35] + 1.7, T[35] + 2.68)
    fade = 1 - ease(t, T[36] + 0.38, T[36] + 1.27)
    expand = ease(t, T[38] + 0.57, T[39] + 0.13)
    a = ease(t, STOP, STOP + 0.56) * fade
    b.guide(HINGE, a)
    b.pin(HINGE, a * 0.48)
    b.stopwatch(15.5, fade)
    b.text("左", 275 + 220j, 53, ICE, a)
    b.text("右", 1679 + 323j, 53, FIRE, a)
    b.text(
        "按起点顺序",
        960 + 112j,
        43,
        PEARL,
        span(t, T[36] + 4.15, T[36] + 4.8, T[37] + 2.22, T[38] + 0.5),
    )
    b.digits(
        "201",
        960 + 210j,
        48,
        PEARL,
        span(t, T[36] + 3.95, T[36] + 4.66, T[37] + 2.22, T[38] + 0.5),
    )
    for j, (z, frac, side) in enumerate(zip(xy, fraction, flags)):
        c = ICE if side < 0 else FIRE
        recolor = left if side < 0 else right
        if expand:
            z = mix(z, 750 + j * 414 + 438j, expand)
        if z.real > 2030:
            continue
        op = (1 - ease(t, T[38] + 0.16, T[38] + 0.95)) if j > 1 else 1
        rad = mix(6, 3, frac)
        if frac < 0.98:
            b.circle(z, rad * 2.55, c, 1, 0.13 * op * recolor, True)
            b.circle(z, rad, SPECTRUM[j], 1, op, True)
        if moving and j in (0, 100, 200) and not direct:
            b.circle(z, 18, PEARL, 2.4, moving)
        ht = frac**5 * 60 * (1 - expand)
        b.line([z - ht * 1j, z + ht * 1j], c, 2 * rad, op * recolor)
        if frac < 0.06:
            b.circle(z, rad, c, 1, op * recolor, True)
        if expand and j < 2:
            b.marble(z, 30 * expand, c, expand)
    k = span(t, T[37] - 0.28, T[37] + 0.37, T[38] + 0.07, T[38] + 0.53)
    b.digits("89", 698 + 641j, 78, ICE, k)
    b.digits(
        "112",
        1222 + 641j,
        78,
        FIRE,
        span(t, T[37] + 0.93, T[37] + 1.3, T[38] + 0.07, T[38] + 0.53),
    )
    b.halo(164 + 438j, t, T[38] - 0.25, PEARL, 103)
    a = span(t, T[39], T[39] + 0.71, T[41] - 0.38, T[41])
    b.meter(750 + 559j, 1164 + 559j, a)
    b.text("相邻两个起点", 957 + 250j, 47, PEARL, a)
    b.text(
        r"?",
        957 + 652j,
        71,
        AMBER,
        span(t, T[39] + 0.1, T[39] + 0.62, T[40] - 0.35, T[40]),
    )
    b.text(
        r"8.73\,\mu\mathrm{m}",
        957 + 653j,
        67,
        AMBER,
        span(t, T[40] - 0.11, T[40] + 0.25, T[41] - 0.31, T[41]),
        True,
    )


def crowd(b, t, direct):
    if t < clock["wave"]:
        spectrum(b, t)
    elif t < STOP:
        stream(b, t)
    else:
        line_up(b, t, direct)


def ending(b, t):
    # Same first two samples as the first two bars. No invented intermediate states.
    collapse = ease(t, T[41], clock["fast"] - 0.12)
    if collapse < 1:
        o = HINGE
        for j, c in enumerate(COL):
            dest = o + U * Q[j, 0]
            start = 750 + 414 * j + 438j
            center = mix(start, dest, collapse) - 1j * 78 * sin(pi * collapse)
            b.marble(center, mix(30, 18, collapse), c)
        b.rod(o, o + U * P[0, 0], o + U * Q[0, 0], ASH, collapse)
        b.pin(o, collapse)
        return
    fast = clock["fast"]
    real = clock["real"]
    s = min(10, max(0, t - fast) * 4) + min(3, max(0, t - real))
    if t >= T[45]:
        s = interp(
            t,
            [
                (T[45], 13),
                (T[45] + 1.04, 10),
                (T[45] + 1.54, 10),
                (T[45] + 4.54, 13),
                (T[46] + 2, 13),
                (T[47] - 0.27, 0),
                (T[47] + 0.08, 0),
                (T[48] - 0.41, 10),
                (T[48] + 0.21, 10),
                (T[-1] - 0.62, 15.5),
            ],
            smooth=False,
        )
    a = span(t, T[44] - 0.13, T[44] + 0.5, T[46] + 0.12, T[46] + 0.94)
    for j, c in enumerate(COL):
        path = HINGE + U * Q[j, 2400:3121:2]
        b.line(path, c, 2.3, 0.42 * a, (5, 8))
    x, y = b.pair(s, tail=0.34, second=1)
    b.guide(HINGE, 0.44)
    b.stopwatch(s)
    b.digits(
        "4×",
        1630 + 268j,
        47,
        AMBER,
        span(t, fast - 0.27, fast + 0.1, fast + 2.4, fast + 2.58),
    )
    b.text(
        "原速",
        1630 + 268j,
        38,
        PEARL,
        span(t, real - 0.47, real + 0.24, T[44] - 0.4, T[44]),
    )
    b.text(
        "重 放",
        324 + 157j,
        42,
        ASH,
        span(t, T[45] - 0.22, T[45] + 0.4, T[46] - 0.7, T[46] - 0.25),
    )
    b.text(
        "快 放",
        324 + 157j,
        42,
        ASH,
        span(t, T[46] + 1.7, T[46] + 2.13, T[-1] - 0.85, T[-1] - 0.42),
    )
    small = span(t, T[42] - 0.24, T[42] + 0.68, T[43] - 0.26, real - 0.11)
    b.line([x - 28 + 16j, x - 145 + 93j, 312 + 294j], ASH, 2, small)
    b.digits("6.1 cm", 308 + 352j, 45, AMBER, small)
    large = span(t, real + 2.99, T[44] + 0.11, T[45] - 0.14, T[45] + 0.03)
    b.line([x, y], AMBER, 3, large, (8, 10))
    b.digits("3.80 m", 960 + 548j, 64, AMBER, large)
    alpha = span(t, T[46] - 0.18, T[46] + 0.55, T[46] + 1.79, T[46] + 2.07)
    b.text("左", 293 + 180j, 57, ICE, alpha)
    b.text("右", 1708 + 435j, 57, FIRE, alpha)
    b.text("双摆", 247 + 379j, 60, PEARL, ease(t, T[48] - 0.46, T[48] + 0.45))
    end = ease(t, T[-1] - 0.78, T[-1] - 0.55)
    b.text("左", 420 + 665j, 49, ICE, end)
    b.text("右", 1612 + 504j, 49, FIRE, end)


class Plate(VMobject):
    def __init__(self):
        super().__init__()
        self.set_points_as_corners([np.zeros(3), np.array([1.0, 0.0, 0.0])])
        self.time = 0
        self.direct = False


class Lens(Camera):
    def display_vectorized(self, m, ctx):
        if not isinstance(m, Plate):
            return super().display_vectorized(m, ctx)
        b = Studio(ctx, self.pixel_width, self.pixel_height)
        t = m.time
        if t < T[7]:
            intro(b, t)
        elif t < clock["release"]:
            setup(b, t)
        elif t < T[27]:
            crossing(b, t)
        elif t < T[41]:
            crowd(b, t, m.direct)
        else:
            ending(b, t)
        b.finish()
        return self


class DoublePendulum(Scene):
    first = 0
    last = LAST
    direct = False

    def __init__(self, **kwargs):
        super().__init__(camera_class=Lens, **kwargs)

    def construct(self):
        plate = Plate()
        plate.direct = self.direct
        self.add(plate)
        fps = config.frame_rate
        n = round((self.last - self.first) * fps / 30)

        def update(m, alpha):
            m.time = self.first / 30 + min(n - 1, round(n * alpha)) / fps

        self.play(
            UpdateFromAlphaFunc(plate, update, rate_func=linear),
            run_time=(n - 0.01) / fps,
            rate_func=linear,
        )


class Opening(DoublePendulum):
    last = round(T[7] * 30)


class Crowd(DoublePendulum):
    first = round(T[35] * 30)
    last = round(T[38] * 30)


class Sudden(Crowd):
    direct = True
