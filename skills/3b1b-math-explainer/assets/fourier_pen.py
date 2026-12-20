"""A Fourier pen, an equal-scale experiment. Original artwork and Manim CE Cairo scene."""
from functools import lru_cache
from math import pi, sin, cos, tau, log, exp
from pathlib import Path
import json

import cairo
import numpy as np
from manim import Camera, Scene, VMobject, UpdateFromAlphaFunc, config, linear, Text, MathTex
from manimpango import list_fonts

TIMES = [
    0,
    96,
    192,
    311,
    485,
    611,
    773,
    880,
    964,
    1088,
    1224,
    1417,
    1535,
    1678,
    1839,
    2011,
    2152,
    2339,
    2450,
    2657,
    2815,
    2950,
    3109,
    3201,
    3316,
    3431,
    3499,
    3642,
    3764,
    3950,
    4036,
    4193,
    4328,
    4464,
    4649,
    4771,
    4882,
    5026,
    5091,
    5237,
    5419,
    5583,
]
LAST = TIMES[-1]
WHITE = "#F2F6FA"
CYAN = "#63DBF5"
AQUA = "#59E9C1"
BLUE = "#5D94F7"
VIOLET = "#ACA3FF"
AMBER = "#FFC466"
HOT = "#FFF1BB"
OLD = "#879DBB"
ROSE = "#FF857D"
DEEP = "#050912"
COLORS = (CYAN, AQUA, VIOLET)
FONTS = list_fonts()
FONT = next(
    (
        s
        for s in ("KaiTi", "STKaiti", "Kaiti SC", "Noto Serif CJK SC", "Microsoft YaHei", "SimSun")
        if s in FONTS
    ),
    None,
)
SAMPLE_COUNT = 4096
OUTLINE = np.array(
    [
        1.8j,
        0.38 + 1.15j,
        0.56 + 0.35j,
        0.56 - 0.38j,
        1.08 - 1.15j,
        0.46 - 0.94j,
        0.3 - 1.35j,
        -0.3 - 1.35j,
        -0.46 - 0.94j,
        -1.08 - 1.15j,
        -0.56 - 0.38j,
        -0.56 + 0.35j,
        -0.38 + 1.15j,
        1.8j,
    ]
)
DIST = np.r_[0, np.cumsum(np.abs(np.diff(OUTLINE)))]
DIST = DIST / DIST[-1]
BASE = np.arange(SAMPLE_COUNT) / SAMPLE_COUNT
DATA = np.interp(BASE, DIST, OUTLINE)
ORIGIN = DATA.mean()
GOAL = OUTLINE[0] - ORIGIN
COEFF = np.fft.fft(DATA - ORIGIN) / SAMPLE_COUNT
ORDER = np.argsort(-abs(COEFF[1:]), kind="stable") + 1
K = np.rint(np.fft.fftfreq(SAMPLE_COUNT) * SAMPLE_COUNT).astype(int)[ORDER]
C = COEFF[ORDER]
UNIT = 221.0
MAG = 22.0


def target(t):
    return np.interp(np.mod(t, 1.0), DIST, OUTLINE) - ORIGIN


def chain(n, t):
    return np.r_[0j, np.cumsum(C[:n] * np.exp(2j * pi * K[:n] * t))]


@lru_cache(None)
def trace(n):
    spectrum = np.zeros_like(COEFF)
    spectrum[ORDER[:n]] = COEFF[ORDER[:n]]
    return np.fft.ifft(spectrum) * SAMPLE_COUNT


def error(n):
    residual = trace(n) - (DATA - ORIGIN)
    return float(np.sqrt(np.mean(abs(residual) ** 2))), float(abs(residual[0]))


def ramp(t, a, b):
    return max(0.0, min(1.0, (t - a) / (b - a)))


def ease(t, a, b):
    u = ramp(t, a, b)
    return u * u * u * (10 + u * (-15 + 6 * u))


def span(t, a, b, c, d):
    return ease(t, a, b) * (1 - ease(t, c, d))


def mix(a, b, u):
    return a + (b - a) * u


def interp(t, points, smooth=True):
    for (a, x), (b, y) in zip(points, points[1:]):
        if t <= b:
            return mix(x, y, (ease if smooth else ramp)(t, a, b))
    return points[-1][1]


def view(z, center=960 + 412j, scale=UNIT, anchor=0.35j):
    return center + np.conjugate(z - anchor) * scale


def zoom_pose(t, locked=False):
    u = 0 if locked else span(t, 3483, 3556, 4193, 4275) + span(t, 4824, 4902, 5025, 5098)
    return (960 + 1j * mix(412 - (GOAL.imag - 0.35) * UNIT, 142, u), UNIT * exp(log(MAG) * u))


def nose_y(n, t=3700, locked=False):
    pos, s = zoom_pose(t, locked)
    return view(chain(n, 0)[-1], pos, s, GOAL).imag


def number_at(t):
    if t < 3950:
        return 9
    if t < 4010:
        return 25
    if t < 4065:
        return 9
    if t < 4905:
        return 25
    return 65


@lru_cache(None)
def rgb(c):
    # Manim uses RGBA bytes on a native Cairo ARGB32 surface.
    return tuple(int(c[i : i + 2], 16) / 255 for i in (5, 3, 1))


@lru_cache(256)
def letters(s, math):
    if not math and not FONT:
        raise RuntimeError("Choose a CJK typeface for the brief Chinese labels.")
    obj = MathTex(s, font_size=48) if math else Text(s, font=FONT, font_size=48)
    ctx = cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32, 1, 1))
    factor = 1 / obj.height
    for item in obj.family_members_with_points():
        prev = None
        for a, b, c, d in item.points.reshape((-1, 4, 3)):
            if prev is None or abs(a[0] - prev[0]) + abs(a[1] - prev[1]) > 1e-6:
                ctx.move_to(a[0] * factor, -a[1] * factor)
            ctx.curve_to(
                b[0] * factor, -b[1] * factor, c[0] * factor, -c[1] * factor, d[0] * factor, -d[1] * factor
            )
            prev = d
    return ctx.copy_path(), obj.width * factor


@lru_cache(maxsize=3)
def backdrop(w, h):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    x = cairo.Context(s)
    x.scale(w / 1920, h / 1080)
    grad = cairo.RadialGradient(955, 396, 14, 955, 396, 1040)
    for v, c in [(0, "#0D1B2B"), (0.46, "#081321"), (1, "#03060D")]:
        grad.add_color_stop_rgb(v, *rgb(c))
    x.set_source(grad)
    x.paint()
    rng = np.random.default_rng(114)
    for a, b, r in rng.random((235, 3)):
        x.set_source_rgba(*rgb("#A7CDEA"), 0.13 + 0.36 * r ** 3)
        x.arc(1920 * a, 842 * b, 0.42 + 1.0 * r ** 4, 0, tau)
        x.fill()
    return s


class Ink:
    """Screen-space line weights, with the model projected before drawing."""

    def __init__(self, ctx, w, h):
        self.x = ctx
        ctx.save()
        ctx.identity_matrix()
        ctx.set_source_surface(backdrop(w, h), 0, 0)
        ctx.paint()
        ctx.scale(w / 1920, h / 1080)
        ctx.rectangle(0, 0, 1920, 865)
        ctx.clip()
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)

    def finish(self):
        x = self.x
        g = cairo.LinearGradient(0, 790, 0, 865)
        g.add_color_stop_rgba(0, *rgb(DEEP), 0)
        g.add_color_stop_rgba(1, *rgb(DEEP), 1)
        x.set_source(g)
        x.rectangle(0, 790, 1920, 76)
        x.fill()
        x.restore()

    def color(self, c, a=1):
        self.x.set_source_rgba(*rgb(c), min(1, max(0, a)))

    def line(self, z, c=WHITE, width=3, a=1, dash=(), lum=0):
        if a < 0.004 or len(z) < 2:
            return
        x = self.x
        x.move_to(z[0].real, z[0].imag)
        for p in z[1:]:
            x.line_to(p.real, p.imag)
        if dash:
            x.set_dash(dash)
        if lum:
            for w, o in [(4, 0.044), (2, 0.11)]:
                self.color(c, o * lum * a)
                x.set_line_width(width * w)
                x.stroke_preserve()
        self.color(c, a)
        x.set_line_width(width)
        x.stroke()
        if dash:
            x.set_dash([])

    def circle(self, p, r, c=OLD, width=1.6, a=0.5, fill=False):
        if a < 0.004 or r < 0.25:
            return
        x = self.x
        x.arc(p.real, p.imag, r, 0, tau)
        self.color(c, a)
        x.set_line_width(width)
        if fill:
            x.fill()
        else:
            x.stroke()

    def bead(self, z, c=HOT, r=6, a=1, flare=True):
        if a < 0.004:
            return
        if flare:
            g = cairo.RadialGradient(z.real, z.imag, 0.4 * r, z.real, z.imag, 5.8 * r)
            for v, o in [(0, 0.96), (0.19, 0.42), (0.43, 0.117), (1, 0)]:
                g.add_color_stop_rgba(v, *rgb(c), o * a)
            self.x.set_source(g)
            self.x.arc(z.real, z.imag, 5.9 * r, 0, tau)
            self.x.fill()
        self.circle(z, r, c, 1, a, True)

    def arrow(self, z, q, c=CYAN, w=4, a=1):
        if a < 0.004:
            return
        r = abs(q - z)
        if r < 0.25:
            return
        d = (q - z) / r
        tip = min(w * 4.3, r * 0.27)
        self.line([z, q - 0.67 * tip * d], c, min(w, 0.15 * r), a)
        x = self.x
        x.move_to(q.real, q.imag)
        for v in (q + (-1 + 0.42j) * tip * d, q - 0.78 * tip * d, q + (-1 - 0.42j) * tip * d):
            x.line_to(v.real, v.imag)
        x.close_path()
        self.color(c, a)
        x.fill()

    def label(self, s, z, h=44, c=WHITE, a=1, math=False):
        if a < 0.004:
            return
        path, width = letters(s, math)
        x = self.x
        x.save()
        x.translate(z.real, z.imag)
        x.scale(h, h)
        x.append_path(path)
        self.color(c, a)
        x.fill()
        x.restore()

    def bracket(self, z, r, a, c=CYAN):
        for d in (1 + 1j, 1 - 1j, -1 + 1j, -1 - 1j):
            corner = z + d * r
            self.line([corner - 0.36 * r * d.real, corner, corner - 0.36j * r * d.imag], c, 2.4, a)

    def trail(self, sample, t, amount=1, a=1, c=AMBER, w=4.7, tail=0.21):
        if a < 0.005 or amount < 0.00001:
            return
        t0 = t - amount

        def part(lo, hi, brightness, weight):
            if hi - lo <= 0.00001:
                return
            values = np.linspace(lo, hi, max(3, int(1050 * (hi - lo)) + 2))
            self.line(sample(values), c, w * weight, a * brightness, lum=0.82)

        k = max(t0, t - tail)
        part(t0, k, 0.76, 0.82)
        for i in range(12):
            u, v = i / 12, (i + 1) / 12
            part(mix(k, t, u), mix(k, t, v), 0.76 + 0.24 * v, 0.82 + 0.41 * v)

    def rig(self, n, t, proj, alpha=1, loops=1, tip=1):
        q = proj(chain(n, t))
        if alpha > 0.005:
            for i, (p, r) in enumerate(zip(q, q[1:])):
                radius = abs(p - r)
                hue = COLORS[i] if i < 3 else (CYAN if i % 2 else WHITE)
                if radius > 4:
                    self.circle(
                        p, radius, hue, 1.65 if i < 3 else 1.2, loops * alpha * (0.46 if i < 3 else 0.28)
                    )
            for i, (p, r) in enumerate(zip(q, q[1:])):
                hue = COLORS[i] if i < 3 else (CYAN if i % 2 else WHITE)
                self.arrow(p, r, hue, 4.9 if i < 3 else 2.85, alpha * (0.97 if i < 3 else 0.79))
                if i < 3:
                    self.bead(p, hue, 4.4, alpha, False)
        self.bead(q[-1], AMBER, 8.4, tip)
        self.bead(q[-1], HOT, 4, tip, False)
        return q


def sample(n, t):
    t = np.asarray(t)
    p = (t % 1) * SAMPLE_COUNT
    i = np.floor(p).astype(int)
    values = trace(n)
    return values[i % SAMPLE_COUNT] + (p - i) * (values[(i + 1) % SAMPLE_COUNT] - values[i % SAMPLE_COUNT])


def arc(b, p, r, theta, angle, c, a):
    if a < 0.005 or abs(angle) < 1e-6:
        return
    path = p + r * np.exp(1j * np.linspace(theta, theta + angle, 88))
    b.line(path, c, 3, a)
    b.arrow(
        path[-1] - np.sign(angle) * 1j * np.exp(1j * (theta + angle)) * min(56, r * 0.65),
        path[-1],
        c,
        3.1,
        a,
    )


def sweep(b, path, u, c, a=1):
    if a < 0.005:
        return
    s = u * (len(path) - 1)
    k = min(int(s), len(path) - 2)
    q = mix(path[k], path[k + 1], s - k)
    b.line([*path[: k + 1], q], c, 6, a, lum=1)
    b.bead(q, c, 7, a)


def count(b, n, a=1, y=196):
    b.label(str(n), 285 + 1j * y, 67, CYAN, a, True)
    b.label("根箭头", 285 + 1j * (y + 80), 34, WHITE, a)


def opening(b, t):
    # Start in motion. First the pen, then its smallest moving supports.
    u = interp(t, [(0, 0.24), (96, 0.57), (184, 1), (192, 1), (312, 1.037), (423, 1.0)], False)
    zoom = span(t, 190, 262, 306, 395)
    left = 1 - ease(t, 68, 153)
    unit = UNIT * exp(log(10) * zoom)
    anchor = chain(65, u)[-1]
    center = mix(view(anchor, 960 + 247 * left + 414j, UNIT, 0.35j), 960 + 353j, zoom)
    proj = lambda z: view(z, center, unit, anchor)
    b.label("傅里叶描图", 495 + 341j, 82, WHITE, left)
    b.label(r"z(t)=\sum_n c_n e^{2\pi i n t}", 490 + 493j, 99, CYAN, left * 0.84, True)
    b.line(proj(OUTLINE - ORIGIN), WHITE, 2.5, span(t, 315, 390, 487, 532) * 0.85)
    b.trail(lambda r: proj(sample(65, r)), u, 1, 1 - ease(t, 508, 592), w=4.5, tail=mix(0.24, 0.019, zoom))
    fade = 1 - ease(t, 521, 596)
    if fade > 0.001:
        b.rig(65, u, proj, fade, 1, fade)
    b.bracket(proj(chain(65, u)[-1]), 41 + 29 * (1 - ease(t, 34, 70)), span(t, 24, 51, 71, 96))
    b.label(r"10\times", 1530 + 134j, 43, WHITE, span(t, 260, 278, 308, 329), True)
    if t > 500:
        x = ease(t, 500, 611)
        morph = lambda z: view(z, 960 + 1j * mix(414, 446, x), mix(UNIT, 276, x), 0.35j * (1 - x))
        b.rig(1, 0, morph, x, x, x)


def addition(b, t):
    # Step along the vectors before replacing the trip by its direct chord.
    s = 276 - 50 * ease(t, 726, 805)
    center = 960 + 1j * (446 + 18 * ease(t, 730, 801))
    z = mix(0j, 0.23j, ease(t, 741, 801)) * (1 - ease(t, 1150, 1216))
    proj = lambda q: view(q, center, s, z)
    # Angular ticks stay attached to the clock, while the observer compares directions.
    dial = span(t, 627, 688, 739, 784) + span(t, 1212, 1252, 1580, 1630)
    if dial:
        center0 = proj(0j)
        for k in range(48):
            direction = np.exp(1j * tau * k / 48)
            at = center0 + direction * (abs(C[0]) * s + 10)
            b.line(
                [at, at + direction * (16 if k % 12 == 0 else 6)],
                CYAN,
                2.5 if k % 12 == 0 else 1.6,
                dial * (0.84 if k % 12 == 0 else 0.33),
            )
    if t < 773:
        u = ramp(t, 662, 750)
        b.trail(lambda q: proj(sample(1, q)), u, u, 1 - ease(t, 729, 772))
        b.rig(1, u, proj)
        p = proj(0j)
        b.circle(p, 11, CYAN, 2.7, span(t, 608, 625, 642, 670))
        b.label("固定", p - 93 + 11j, 38, CYAN, span(t, 608, 629, 648, 669))
        return
    origin = proj(0j)
    if t < 1224:
        turn = 0.152
        v = chain(2, turn)
        angle = ease(t, 773, 833)
        v = chain(2, angle * turn + 0.848 * ramp(t, 1170, 1224))
        p, q, r = proj(v)
        shift = (1 - ease(t, 813, 865)) * (324 + 198j)
        a = ease(t, 773, 805)
        b.circle(p, abs(p - q), CYAN, 1.9, 0.43)
        b.circle(q + shift, abs(q - r), AQUA, 1.8, 0.48 * a)
        b.arrow(p, q, CYAN, 5.6)
        b.arrow(q + shift, r + shift, AQUA, 5.2, a)
        b.bead(p, CYAN, 5)
        b.bead(q, AQUA, 5, a)
        b.bead(q + shift, AQUA, 5, a)
        b.bead(r + shift, AMBER, 8, a)
        b.bead(q, AMBER, 8, 1 - a)
        sweep(b, [p, q, r], ease(t, 907, 955), WHITE, span(t, 899, 917, 962, 987))
        b.arrow(p, r, AMBER, 4.5, span(t, 990, 1018, 1148, 1194))
        sweep(b, [p, r], ease(t, 962, 1015), HOT, span(t, 956, 970, 1017, 1047))
        b.circle(r, 15 + 50 * ease(t, 1020, 1080), HOT, 2, span(t, 1016, 1032, 1046, 1080))
        b.label(r"\vec u+\vec v", 483 + 408j, 68, WHITE, span(t, 1077, 1104, 1151, 1189), True)
        b.label("向量相加", 483 + 500j, 42, CYAN, span(t, 1084, 1112, 1156, 1194))
        if t > 1170:
            u = 0.848 * ramp(t, 1170, 1224)
            b.trail(lambda a: proj(sample(2, a)), 0.152 + u, u, 1)
        return
    # The true phase of the first two terms is +pi/2 at t=0.
    if t < 1839:
        u = interp(
            t,
            [
                (1224, 0),
                (1417, 1),
                (1448, 1),
                (1535, 1),
                (1579, 1.25),
                (1678, 1.25),
                (1803, 2.25),
                (1839, 3),
            ],
            False,
        )
        if t >= 1678:
            u = 1.25 + 0.75 * ramp(t, 1684, 1821)
        top = proj(chain(2, 0)[-1])
        right = proj(chain(2, 0.25)[-1])
        a = span(t, 1450, 1471, 1733, 1815)
        b.line([top, 2 * origin - top], OLD, 2, a, (7, 10))
        b.line([2 * origin - right, right], OLD, 2, span(t, 1574, 1604, 1733, 1815), (7, 10))
        amt = min(1, u + 0.848) if t < 1417 else (1 - ease(t, 1417, 1464) if t < 1535 else min(1, u - 1))
        b.trail(lambda a: proj(sample(2, a)), u, amt)
        q = b.rig(2, u, proj)
        arc(b, q[0], abs(q[1] - q[0]) + 20, -1.58, 1.6, CYAN, span(t, 1223, 1249, 1300, 1325))
        arc(b, q[1], abs(q[2] - q[1]) + 15, -0.44, -2.2, AQUA, span(t, 1310, 1338, 1392, 1417))
        a = span(t, 1450, 1472, 1521, 1534)
        for i, c in enumerate([CYAN, AQUA]):
            b.arrow(q[i] + 56, q[i + 1] + 56, c, 4.8, a)
        b.line([q[1] + 33j, q[2] + 33j], ROSE, 5, span(t, 1592, 1616, 1664, 1689))
        b.label("抵消", q[1] - 31 + 84j, 39, ROSE, span(t, 1604, 1629, 1664, 1688))
        return
    u = ramp(t, 1875, 2000) + ramp(t, 2000, 2151)
    a = 1 - ease(t, 2115, 2192)
    b.line(proj(trace(2)[::7]), AMBER, 3, 0.62 * (1 - ease(t, 1843, 1974)))
    if t < 1875:
        q = b.rig(2, 0, proj)
        end = proj(chain(3, 0)[-1])
        b.arrow(q[-1], mix(q[-1], end, ease(t, 1840, 1875)), VIOLET, 4.6)
    else:
        b.trail(lambda v: proj(sample(3, v)), u, min(1, u))
        b.rig(3, u, proj, a, 1, a)
    for i, (s1, s2, c) in enumerate([("顺时针", "1", CYAN), ("逆时针", "2", VIOLET)]):
        alpha = span(t, 1868 + 46 * i, 1896 + 46 * i, 1990, 2023)
        p = (426 + 1056 * i) + 388j
        b.label(s1, p, 39, c, alpha)
        b.label(s2, p - 27 + 91j, 57, c, alpha, True)
        b.label("圈", p + 29 + 94j, 35, WHITE, alpha)


def inputs(b, t):
    u = span(t, 2439, 2495, 2591, 2676)
    sample_pos = interp(t, [(2450, 0), (2541, 0), (2657, 0.125), (2721, 1)], False)
    offset = span(t, 2720, 2800, 3070, 3198)
    center = 960 - 350 * offset + 1j * mix(414, 407, u)
    s = UNIT * exp(log(2.5) * u)
    anchor = target(sample_pos)
    center = mix(view(anchor, center, UNIT, 0.35j), center, u)
    proj = lambda z: view(z, center, s, anchor)
    origin = proj(0j)
    a = 1 - ease(t, 2251, 2354)
    pre = lambda z: view(
        z,
        960 + 1j * mix(464, 414, ease(t, 2152, 2251)),
        mix(226, UNIT, ease(t, 2152, 2251)),
        0.35j * ease(t, 2152, 2251),
    )
    if a:
        b.line(pre(trace(3)[::4]), AMBER, 4.3, a, lum=1)
        b.rig(3, 0, pre, 1 - ease(t, 2151, 2202), 1, 1 - ease(t, 2151, 2202))
    b.line(proj(OUTLINE - ORIGIN), WHITE, 2.8, 0.78 * ease(t, 2170, 2251))
    if 2339 <= t < 2460:
        d = ramp(t, 2351, 2445)
        b.trail(lambda x: proj(target(x)), d, d, 1 - ease(t, 2440, 2460))
    if 2435 < t < 2950:
        alpha = span(t, 2435, 2471, 2821, 2925)
        positions = proj(target(np.arange(64) / 64))
        for j, point in enumerate(positions):
            b.bead(point, CYAN, 4.4, alpha * ease(t, 2445 + j, 2454 + j), False)
        if t > 2646:
            for j, point in enumerate(proj(target(np.arange(256) / 256))):
                b.bead(point, CYAN, 2.6, alpha * ease(t, 2662 + j * 0.21, 2709 + j * 0.21), False)
        if 2714 <= t < 2925:
            # All measured samples. The spacing is subpixel in the wide view.
            ink = alpha * ease(t, 2714, 2782)
            b.x.new_path()
            for dot in proj(DATA - ORIGIN):
                b.x.rectangle(dot.real - 1.6, dot.imag - 1.6, 3.2, 3.2)
            b.color(CYAN, ink)
            b.x.fill()
        q = proj(target(sample_pos))
        b.bead(q, AMBER, 9, alpha)
        b.circle(q, 21, AMBER, 2, alpha)
        alpha = span(t, 2720, 2751, 2838, 2878)
        b.label("4096", 1310 + 367j, 79, CYAN, alpha, True)
        b.label("个采样点", 1310 + 478j, 44, WHITE, alpha)
    if 2832 < t < 3210:
        a = span(t, 2833, 2890, 3086, 3155)
        # Coefficients in descending magnitude. Don't rescale individual arrows.
        for i in range(9):
            y = 151 + 73 * i
            pt = 1146 + y * 1j
            col = COLORS[i] if i < 3 else OLD
            v = ease(t, 2862 + 9 * i, 2908 + 9 * i)
            p = pt + abs(C[i]) * 363 * v
            aa = a if i >= 3 else max(a, span(t, 2880, 2940, 3180, 3200))
            shift = ease(t, 3097 + 15 * i, 3156 + 15 * i) if i < 3 else 0
            if i < 3:
                real = proj(chain(3, 0))
                pt = mix(pt, real[i], shift) + 1j * (103 - 60 * i) * sin(pi * shift)
                # The coefficient bars are length projections. Rotate them to their own initial angles.
                p = pt + abs(C[i]) * v * mix(363, s, shift) * np.exp(-1j * mix(0, np.angle(C[i]), shift))
            b.bead(pt, col, 4, aa * v, False)
            b.arrow(pt, p, col, 4.3, aa)
            if i < 3:
                b.label(
                    f"{K[i]:+d}", 1669 + 1j * y, 35, col, a * ease(t, 2955 + 16 * i, 2983 + 16 * i), True
                )
        b.label("每周期转数", 1660 + 73j, 30, WHITE, a * ease(t, 2940, 2983))
        b.label("长度", 1304 + 73j, 30, WHITE, a)
    b.line(proj(trace(3)[::4]), AMBER, 4, ease(t, 3167, 3200), lum=1)


def corner(b, t, locked=False):
    pos, s = zoom_pose(t, locked)
    proj = lambda z: view(z, pos, s, GOAL)
    close = span(t, 3483, 3556, 4193, 4275) + span(t, 4824, 4902, 5025, 5098)
    n = number_at(t)
    cnt = span(t, 3214, 3244, 4250, 4290) + span(t, 4809, 4853, 5020, 5064)
    if t < 3431:
        n = 3 if t < 3240 else 9
        u = ramp(t, 3264, 3400)
        b.line(proj(OUTLINE - ORIGIN), WHITE, 3, 0.82)
        b.line(proj(trace(3)[::4]), AMBER, 4.2, 1 - ease(t, 3241, 3323), lum=0.7)
        for i in range(3, 9):
            a = span(t, 3201 + (i - 3) * 7, 3218 + (i - 3) * 7, 3260, 3275)
            if a:
                q = proj(chain(9, 0))
                b.arrow(q[i], q[i + 1], WHITE, 3.5, a)
        if t >= 3240:
            b.trail(lambda x: proj(sample(9, x)), u, u)
            b.rig(9, u, proj, span(t, 3240, 3265, 3395, 3431), 1, 1)
        if t < 3261:
            b.rig(3, 0, proj, 1 - ease(t, 3220, 3240), 1, 1 - ease(t, 3220, 3240))
        count(b, n, cnt)
        return
    count(b, n, cnt)
    b.line(proj(OUTLINE - ORIGIN), WHITE, 3.7, 1 - ease(t, 5031, 5097))
    samples = np.linspace(-0.12, 0.12, 1025) if s > 1200 else np.linspace(-0.5, 0.5, 1601)
    tip = proj(chain(n, 0)[-1])
    last = 9 if n == 25 else 25
    before = proj(chain(last, 0)[-1])
    a = (span(t, 3949, 3950, 4145, 4188) if t >= 3950 else 0) + span(t, 4904, 4905, 4998, 5034)
    if a:
        b.line(proj(sample(last, samples)), OLD, 2.7, 0.86 * a, (10, 12))
    b.line(proj(sample(n, samples)), AMBER, 5.2, 1, lum=1)
    b.bead(tip, AMBER, 7.5)
    b.bead(tip, HOT, 3.6, 1, False)
    b.bracket(pos + 21j, 46, span(t, 3423, 3450, 3482, 3520) + span(t, 4804, 4829, 4862, 4892))
    m = "1" if locked else str(int(MAG))
    b.label(m + r"\times", (285 + 395j if locked else 1630 + 105j), 41, OLD, close, True)
    b.label("目标", pos - 207 + (-36j if not locked else 8j), 39, WHITE, span(t, 3546, 3571, 3650, 3692))
    b.label(
        "笔迹", tip + (143 + 96j if not locked else 312 + 106j), 39, AMBER, span(t, 3588, 3612, 3656, 3692)
    )
    show = span(t, 3640, 3680, 4184, 4209) + span(t, 4906, 4920, 5012, 5033)
    if show:
        # The perpendicular measurement is drawn over to a separate, fixed scale.
        x = mix(1000, 1366, ease(t, 3641, 3692)) if t < 4209 else 1366.0
        level = tip.imag
        top = pos.imag
        if a:
            b.line([before + 12, x + 45 + before.imag * 1j], OLD, 2.4, show * a, (6, 10))
        for h in [level, top]:
            b.line([973 + h * 1j, x + h * 1j], WHITE, 1.8, 0.64 * show, (4, 9))
            b.line([x - 13 + h * 1j, x + 13 + h * 1j], WHITE, 3.4, show)
        b.line([x + top * 1j, x + level * 1j], ROSE, 4.7, show, lum=0.9)
        alpha = show * (1 - span(t, 3736, 3775, 3949, 3965))
        if 3760 < t < 3942:
            b.circle(tip, 19 + 47 * ramp(t, 3790, 3890), AMBER, 2.5, span(t, 3787, 3815, 3830, 3890))
        if 3950 <= t < 4190:
            k = 3950 if t < 4065 else 4065
            if n == 25:
                b.arrow(before - 42, tip - 42, ROSE, 4.2, span(t, k, k + 7, k + 29, k + 52))
        b.label(f"{error(n)[1]:.3f}", 1578 + 1j * ((top + level) * 0.5 + 18), 54, ROSE, alpha, True)
        b.label("尖端距离", 1578 + 1j * ((top + level) * 0.5 + 95), 33, WHITE, alpha)
    if t >= 5032:
        b.rig(65, 0, proj, ease(t, 5032, 5090))


def errors(b, t):
    left = span(t, 4285, 4360, 4801, 4824)
    proj = lambda z: view(z, 960 - 386 * left + 412j)
    white = proj(OUTLINE - ORIGIN)
    b.line(white, WHITE, 3.4, 0.89)
    old = span(t, 4274, 4305, 4370, 4410) + span(t, 4613, 4644, 4705, 4740)
    b.line(proj(trace(9)[::3]), CYAN, 3.5, old, (10, 8))
    b.line(proj(trace(25)[::3]), AMBER, 4.5, 1, lum=0.7)
    if t < 4348:
        for i in (4, 9):
            b.bracket(white[i], 49, span(t, 4245, 4266, 4310, 4348))
    u = ramp(t, 4328, 4464)
    a = span(t, 4310, 4344, 4485, 4526)
    if a:
        q = proj(sample(25, u))
        x = proj(target(u))
        b.bead(q, AMBER, 6, a)
        b.circle(x, 13, WHITE, 2.4, a)
        # Enlarge one separation in a dedicated view; focus is on equal time.
        loc = 1360 + 396j
        local = lambda z: view(z, loc, UNIT * 21, target(u))
        b.bracket(loc, 181, a * 0.77)
        b.line(local(target(np.linspace(u - 0.004, u + 0.004, 110))), WHITE, 3, a)
        b.line(local(sample(25, np.linspace(u - 0.004, u + 0.004, 110))), AMBER, 4, a)
        z = local(sample(25, u))
        b.line([loc, z], ROSE, 5, a)
        b.bead(loc, WHITE, 6, a)
        b.bead(z, AMBER, 6, a)
        b.label("同一时刻", 1360 + 126j, 42, WHITE, a)
        b.label(r"d_j", loc + 255, 51, ROSE, a, True)
    a = span(t, 4500, 4538, 4630, 4660)
    b.label(r"\sqrt{\frac{1}{4096}\sum_{j=1}^{4096}d_j^2}", 1380 + 338j, 199, WHITE, a, True)
    b.label("均方根误差", 1380 + 541j, 47, CYAN, a * ease(t, 4568, 4602))
    m = span(t, 4642, 4660, 4785, 4813)
    b.label("整圈误差", 1050 + 297j, 37, WHITE, m)
    b.label("尖端距离", 1050 + 504j, 37, WHITE, span(t, 4710, 4738, 4792, 4806))
    for i, n in enumerate((9, 25)):
        a = span(t, 4642 + 55 * i, 4665 + 55 * i, 4784, 4817)
        x = 1334 + 282 * i
        col = CYAN if n == 9 else AMBER
        b.label(str(n), x + 172j, 48, col, a, True)
        b.label(f"{error(n)[0]:.3f}", x + 297j, 52, col, a, True)
        b.label(f"{error(n)[1]:.3f}", x + 504j, 52, ROSE, span(t, 4710, 4738, 4792, 4806), True)
    b.label(r"\to", 1474 + 297j, 28, WHITE, span(t, 4690, 4711, 4784, 4815), True)
    b.label(r"\to", 1474 + 504j, 28, ROSE, span(t, 4710, 4738, 4792, 4806), True)


def finale(b, t):
    u = ramp(t, 5098, 5404)
    z = ease(t, 5400, 5520)
    proj = lambda p: view(p, 960 + 412j, UNIT + 9 * z)
    b.line(proj(trace(65)[::3]), AMBER, 4.1, 1 - ease(t, 5098, 5153))
    b.trail(lambda r: proj(sample(65, r)), u, u, 1, tail=0.26)
    b.rig(65, u, proj, 1 - z, 1, 1)
    glow = span(t, 5391, 5407, 5414, 5464)
    p = proj(chain(65, 0)[-1])
    b.circle(p, 11 + 54 * ease(t, 5402, 5464), AMBER, 2, glow)
    b.label("傅里叶描图", 455 + 387j, 58, WHITE, ease(t, 5465, 5520))
    b.label(r"65", 1468 + 342j, 71, AMBER, ease(t, 5465, 5511), True)
    b.label("根箭头", 1468 + 438j, 36, WHITE, ease(t, 5480, 5526))


def draw(b, t, locked=False):
    if t < 611:
        opening(b, t)
    elif t < 2152:
        addition(b, t)
    elif t < 3201:
        inputs(b, t)
    elif t < 4275 or 4824 <= t < 5098:
        corner(b, t, locked)
    elif t < 4824:
        errors(b, t)
    else:
        finale(b, t)


class PenPlate(VMobject):
    """Manim animates time; one Cairo layer shares a single viewport and clip."""

    def __init__(self):
        super().__init__()
        self.set_points_as_corners([np.zeros(3), np.array([1.0, 0.0, 0.0])])
        self.frame = 0
        self.locked = False


class PenCamera(Camera):
    def display_vectorized(self, vmobject, ctx):
        if not isinstance(vmobject, PenPlate):
            return super().display_vectorized(vmobject, ctx)
        ink = Ink(ctx, self.pixel_width, self.pixel_height)
        draw(ink, vmobject.frame, vmobject.locked)
        ink.finish()
        return self


class FourierPen(Scene):
    start_frame = 0
    end_frame = LAST
    locked = False

    def __init__(self, **kwargs):
        super().__init__(camera_class=PenCamera, **kwargs)

    def construct(self):
        plate = PenPlate()
        plate.locked = self.locked
        self.add(plate)
        fps = config.frame_rate
        frames = round((self.end_frame - self.start_frame) * fps / 30)

        def update(mob, alpha):
            mob.frame = self.start_frame + min(frames - 1, round(alpha * frames)) * 30 / fps

        self.play(
            UpdateFromAlphaFunc(plate, update, rate_func=linear),
            run_time=(frames - 0.01) / fps,
            rate_func=linear,
        )


class NoseClose(FourierPen):
    start_frame = 3420
    end_frame = 4280


class NoseWide(NoseClose):
    locked = True
