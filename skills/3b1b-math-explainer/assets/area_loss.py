"""Two readings of the same missing area. Original Manim CE scene, 30 fps cue sheet."""
from functools import lru_cache
from math import ceil, cos, sin, pi
import numpy as np
from manim import (
    Scene,
    VMobject,
    VGroup,
    MathTex,
    Text,
    Dot,
    UpdateFromAlphaFunc,
    config,
    linear,
    interpolate_color,
    ManimColor,
)
from manimpango import list_fonts

CUES = [
    0,
    125,
    277,
    473,
    638,
    746,
    878,
    999,
    1134,
    1302,
    1459,
    1642,
    1748,
    1956,
    2110,
    2245,
    2442,
    2608,
    2785,
    2953,
]
LAST = CUES[-1]
BG, INK, MUTED, GRID = "#04070D", "#F1F4F5", "#97ABC1", "#475669"
ICE, SEA, GLASS = "#81E3EF", "#0D506B", "#1B86A0"
GOLD, OCHRE, ROSE, WINE = "#FFD074", "#B8731D", "#FF8376", "#4E1E2A"
FONT = next(
    (s for s in ("KaiTi", "STKaiti", "Noto Serif CJK SC", "Microsoft YaHei") if s in list_fonts()), None
)


def pt(x, y):
    return np.array((x, y, 0.0), dtype=float)


def mix(a, b, u):
    return (1 - u) * a + u * b


def ease(t, a, b):
    s = max(0.0, min(1.0, (t - a) / (b - a)))
    return min(1.0, max(0.0, s * s * s * (10 + s * (-15 + 6 * s))))


def show(t, a, b, c, d):
    return ease(t, a, b) * (1 - ease(t, c, d))


def tint(a, b, u):
    if u <= 0:
        return a
    if u >= 1:
        return b
    return interpolate_color(ManimColor(a), ManimColor(b), u)


def area(w):
    return w * (8 - w)


def measure(d, a=4):
    """Length excess, deficit and the difference of areas have distinct units."""
    if not 0 <= d < a:
        raise ValueError("Require 0 <= d < a")
    return a + d, a - d, (a + d) * (a - d), d * d


def chart_xy(w, A):
    return pt(1.29 + (w - 2) * 1.12, -1.30 + (A - 12) * 0.835)


def strip_vertices(d, turn, slide, a=4):
    """Rigid rotation about the top of the seam, then horizontal translation."""
    if not 0 <= d < a or not 0 <= turn <= 1 or not 0 <= slide <= 1 or (slide > 0 and turn < 1):
        raise ValueError("Invalid dissection")
    angle = pi * 0.5 * turn
    h = a - d
    r = np.array([[cos(angle), -sin(angle)], [sin(angle), cos(angle)]])
    return np.array([[0.0, -h], [d, -h], [d, 0.0], [0.0, 0.0]]) @ r.T + [a * (1 - slide), h]


@lru_cache(maxsize=128)
def glyph(s, cn):
    if cn and not FONT:
        raise RuntimeError("Select an installed Chinese font for the axis labels")
    return Text(s, font=FONT, font_size=48) if cn else MathTex(s, font_size=48)


class Drawing:
    """Geometry is regenerated from a single, seekable frame number."""

    def __init__(self):
        self.fig = VGroup()

    def path(self, points, c=INK, stroke=3, alpha=1, paint=None, fill=0):
        if alpha <= 0.001 or len(points) < 2:
            return
        m = VMobject()
        m.set_points_as_corners(points)
        m.set_stroke(c, width=stroke, opacity=alpha)
        if paint is not None:
            m.set_fill(paint, opacity=fill * alpha)
        self.fig.add(m)

    def seg(self, a, b, c=INK, stroke=3, alpha=1):
        if np.linalg.norm(b - a) > 0.0001:
            self.path([a, b], c, stroke, alpha)

    def dash(self, a, b, c=MUTED, alpha=1, stroke=2, step=0.18):
        if alpha < 0.001:
            return
        n = max(1, round(np.linalg.norm(b - a) / step))
        m = VMobject().set_stroke(c, width=stroke, opacity=alpha)
        for i in range(n):
            m.start_new_path(mix(a, b, i / n))
            m.add_line_to(mix(a, b, (i + 0.59) / n))
        self.fig.add(m)

    def rect(self, a, b, c=INK, stroke=3, alpha=1, paint=None, fill=0):
        self.path([a, pt(b[0], a[1]), b, pt(a[0], b[1]), a], c, stroke, alpha, paint, fill)

    def bead(self, p, c=GOLD, alpha=1, r=0.077):
        if alpha < 0.001:
            return
        for radius, opacity in ((2.75, 0.075), (1.64, 0.18), (1, 1)):
            self.fig.add(Dot(p, radius * r, color=c, fill_opacity=opacity * alpha, stroke_width=0))

    def text(self, s, p, size=48, c=INK, alpha=1, cn=False):
        if alpha < 0.002:
            return
        m = glyph(s, cn).copy()
        m.scale(size / 48).set_color(c).set_opacity(min(1.0, alpha)).move_to(p)
        self.fig.add(m)

    def dim(self, p, q, offset, s, c=INK, alpha=1, size=43):
        if alpha < 0.001:
            return
        n = offset / np.linalg.norm(offset)
        a, b = p + offset, q + offset
        self.seg(a, b, c, 2.4, alpha)
        for z in (a, b):
            self.seg(z - 0.076 * n, z + 0.076 * n, c, 2.4, alpha)
        self.text(s, (a + b) / 2 + 0.275 * n, size, c, alpha)

    def tile(self, corners, nx, ny, edge, paint, grid=1, alpha=1):
        a, b, c, d = corners
        self.path([a, b, c, d, a], edge, 3.3, alpha, paint, 0.97)
        if grid < 0.001:
            return
        for n, x, y, z, w in [(nx, a, b, d, c), (ny, a, d, b, c)]:
            for i in range(1, ceil(n - 1e-6)):
                self.seg(mix(x, y, i / n), mix(z, w, i / n), edge, 1.95, 0.59 * alpha * grid)

    def hole(self, p, d, alpha, grid):
        if d < 0.015 or alpha < 0.001:
            return
        a, b = p(4 - d, 4 - d), p(4, 4)
        self.rect(a, b, ROSE, 3.2, alpha, WINE, 0.92)
        # Clip the diagonal hatching to the square, even for fractional d.
        for i in range(1, ceil(d * 10 - 1e-6)):
            x = i / 5
            u, v = max(0.0, x - d), min(d, x)
            self.seg(p(4 - d + u, 4 - v), p(4 - d + v, 4 - u), ROSE, 1.4, alpha * 0.44)
        if grid > 0.001 and d > 1:
            for j in range(1, ceil(d - 1e-6)):
                self.seg(p(4 - j, 4), p(4 - j, 4 - d), ROSE, 2.6, alpha * grid)
                self.seg(p(4, 4 - j), p(4 - d, 4 - j), ROSE, 2.6, alpha * grid)

    def chart(self, opacity, hi, lo=4, grow_x=1, grow_y=1):
        if opacity < 0.001:
            return
        o = opacity
        self.seg(pt(0.80, -1.30), pt(6.27, -1.30), MUTED, 2.3, o)
        self.seg(pt(0.80, -1.30), pt(0.80, 2.49), MUTED, 2.3, o)
        for g in (12, 13, 14, 15, 16):
            y = chart_xy(2, g)[1]
            if g != 12:
                self.dash(pt(0.8, y), pt(5.99, y), GRID, o * (1 if g == 16 else 0.64), 1.75)
            self.text(str(g), pt(0.38, y), 36, GOLD if g == 16 else MUTED, o * grow_y)
        for w in range(2, 7):
            x = chart_xy(w, 12)[0]
            self.seg(pt(x, -1.37), pt(x, -1.24), MUTED, 2, o)
            self.text(str(w), pt(x, -1.68), 38, INK, o * grow_x)
        self.text("底边", pt(6.47, -1.68), 30, ICE, o * grow_x, True)
        self.text("面积", pt(0.78, 2.85), 30, ICE, o * grow_y, True)
        if hi - lo > 0.001:
            self.path([chart_xy(x, area(x)) for x in np.linspace(lo, hi, 69)], ICE, 4.4, o)
        self.bead(chart_xy(4, 16), GOLD, o, 0.085)

    def loss(self, d, opacity, level=1, token="", token_alpha=1):
        if opacity < 0.001 or d < 0.015:
            return
        pos = chart_xy(4 + d, area(4 + d))
        ref = chart_xy(4 + d, 16)
        self.seg(chart_xy(4, 16), ref, GOLD, 2.8, opacity * 0.78)
        self.dash(pos, chart_xy(4 + d, 12), MUTED, opacity * 0.7, 1.9)
        end = mix(ref, pos, level)
        self.seg(ref, end, ROSE, 5.3, opacity)
        self.seg(ref - pt(0.10, 0), ref + pt(0.10, 0), ROSE, 3, opacity)
        if token:
            self.text(token, (pos + ref) / 2 + pt(0.38, 0), 51, ROSE, opacity * token_alpha)
        self.bead(pos, ROSE, opacity)


def track(t, stops):
    for (f, a), (g, b) in zip(stops, stops[1:]):
        if t <= g:
            return mix(a, b, ease(t, f, g))
    return stops[-1][1]


def state(t):
    # The second trial restarts at 4. Heights are derived, never tweened separately.
    d = track(
        t,
        [
            (0, 0),
            (125, 0),
            (181, 1),
            (1443, 1),
            (1462, 0),
            (1519, 2),
            (1956, 2),
            (2016, 1.3),
            (2530, 1.3),
            (2608, 2),
            (2674, 1),
            (2686, 1),
            (2751, 0),
        ],
    )
    turn = show(t, 999, 1046, 1415, 1443) + show(t, 1642, 1682, 1914, 1948) + ease(t, 2109, 2137)
    slide = show(t, 1050, 1106, 1386, 1414) + show(t, 1686, 1735, 1875, 1913) + ease(t, 2139, 2165)
    return d, turn, slide


def framing(t):
    centered = pt(-2.32, -1.73)
    left = pt(-5.66, -1.57)
    wide = pt(-4.12, -1.56)
    close = pt(-2.52, -1.66)
    # x,y of the common corner and pixels' relative scale in scene units.
    poses = [
        (0, *centered[:2], 1.16),
        (34, *centered[:2], 1.16),
        (100, -5.2, -1.58, 1.06),
        (440, -5.2, -1.58, 1.06),
        (492, *left[:2], 1),
        (750, *left[:2], 1),
        (858, *wide[:2], 1.09),
        (1055, *wide[:2], 1.09),
        (1136, *close[:2], 1.18),
        (1254, *close[:2], 1.18),
        (1304, *left[:2], 1),
        (1386, *left[:2], 1),
        (1424, *wide[:2], 1.09),
        (1530, -4.55, -1.56, 1.09),
        (1694, -4.55, -1.56, 1.09),
        (1750, *close[:2], 1.18),
        (1802, *close[:2], 1.18),
        (1846, *left[:2], 1),
        (1876, *left[:2], 1),
        (1912, *wide[:2], 1.09),
        (2140, *wide[:2], 1.09),
        (2189, *close[:2], 1.18),
        (2225, *close[:2], 1.18),
        (2280, -5.4, -1.58, 1.07),
        (2546, -5.4, -1.58, 1.07),
        (2607, *left[:2], 1),
        (2754, *left[:2], 1),
        (2786, -5.52, -1.83, 0.84),
        (2845, -5.52, -1.83, 0.84),
        (2886, *left[:2], 1),
    ]
    return track(t, [(f, np.array([x, y, u])) for f, x, y, u in poses])


def trace(b, p, progress, alpha):
    if alpha < 0.001:
        return
    corners = [p(0, 0), p(4, 0), p(4, 4), p(0, 4), p(0, 0)]
    for i in range(4):
        a, c = corners[i : i + 2]
        z = mix(a, c, min(1, max(0, 4 * progress - i)))
        b.seg(a, z, GOLD, 4, alpha)
        if i <= 4 * progress < i + 1:
            b.bead(z, GOLD, alpha)


def perimeter_proof(b, t):
    # A line of length P is cut into four equal sides in a separate scale drawing.
    alpha = show(t, 2253, 2274, 2418, 2440)
    if alpha > 0.001:
        split = ease(t, 2304, 2339)
        turn = ease(t, 2339, 2383)
        u = 1.44
        center = pt(2.81, 0.40)
        b.text("P", pt(2.81, 1.26), 64, GOLD, alpha * (1 - turn))
        for i in range(4):
            x = pt(2.81 + (i - 1.5) * (u + 0.21 * split), 0.42)
            a = i * pi / 2
            z = mix(x, center + pt(sin(a), -cos(a)) * u / 2, turn)
            axis = pt(cos(a * turn), sin(a * turn)) * u / 2
            b.seg(z - axis, z + axis, GOLD, 5, alpha)
            b.bead(z - axis, GOLD, alpha, 0.046)
            if i == 3 or split > 0:
                b.bead(z + axis, GOLD, alpha, 0.046)
        b.text("a", center + pt(0, -1.12), 49, ICE, alpha * turn)
    b.text("a=P/4", pt(2.81, 2.35), 59, INK, show(t, 2368, 2391, 2442, 2462))
    b.text("A", pt(0.93, 0.67), 74, ICE, show(t, 2441, 2459, 2570, 2593))
    b.text("=", pt(1.83, 0.67), 69, INK, show(t, 2470, 2484, 2570, 2593))
    b.text("a^2", pt(2.85, 0.76), 74, GOLD, show(t, 2478, 2506, 2570, 2593))
    b.text("-", pt(3.86, 0.67), 69, INK, show(t, 2470, 2484, 2570, 2593))
    b.text("?", pt(4.85, 0.67), 64, MUTED, show(t, 2470, 2484, 2512, 2531))
    b.text("d^2", pt(4.85, 0.76), 74, ROSE, show(t, 2535, 2552, 2570, 2593))


def measurements(b, t, p, d):
    # Put numbers on stable endpoints, not halfway through a resize.
    for w, f, g, h, k in [
        (4, -15, 5, 123, 133),
        (5, 176, 190, 740, 764),
        (6, 1512, 1527, 1620, 1640),
        (4, 2858, 2872, 2955, 2970),
    ]:
        a = show(t, f, g, h, k)
        b.dim(p(0, 0), p(4 + d, 0), pt(0, -0.18), str(w), INK, a)
        b.dim(p(0, 0), p(0, 4 - d), pt(-0.18, 0), str(8 - w), INK, a)
    for s, f, g, h, k in [
        ("1", 151, 182, 431, 453),
        ("2", 1486, 1520, 1590, 1615),
        ("d", 1944, 1975, 2090, 2110),
    ]:
        a = show(t, f, g, h, k)
        b.dim(p(4, 4 - d), p(4 + d, 4 - d), pt(0, 0.19), s, GOLD, a)
        b.dim(p(0, 4 - d), p(0, 4), pt(-0.18, 0), s, GOLD, a)
    for s, f, g, h, k in [
        ("1", 1170, 1195, 1375, 1386),
        ("2", 1748, 1776, 1860, 1875),
        ("d", 2162, 2188, 2569, 2596),
    ]:
        a = show(t, f, g, h, k)
        b.dim(p(4 - d, 4), p(4, 4), pt(0, 0.18), s, ROSE, a)
        b.dim(p(4, 4 - d), p(4, 4), pt(0.18, 0), s, ROSE, show(t, f + 25, g + 25, h, k))
    b.dim(p(0, 0), p(4, 0), pt(0, -0.18), "a", GOLD, show(t, 2360, 2388, 2575, 2595))
    b.text("P=16", pt(3.4, 2.14), 49, MUTED, show(t, 172, 195, 442, 465))
    b.text(r"4\times 4=16", pt(3.4, 0.91), 61, GOLD, show(t, 62, 100, 440, 465))
    b.text(r"5\times 3", pt(2.51, -0.18), 61, ICE, show(t, 182, 207, 445, 466))
    b.text("=", pt(3.96, -0.18), 59, INK, show(t, 192, 212, 445, 466))
    b.text("?", pt(4.81, -0.18), 60, INK, show(t, 201, 226, 292, 307))
    b.text("15", pt(4.81, -0.18), 61, ICE, show(t, 304, 322, 445, 466))
    b.text("-1", pt(4.77, -1.24), 59, ROSE, show(t, 337, 363, 442, 465))
    b.text(r"16-A\,=\,?", pt(4.34, 0.39), 60, ROSE, show(t, 1522, 1547, 1612, 1631))


def plot(b, t, d, w):
    first = show(t, 471, 499, 748, 787)
    one = show(t, 1270, 1306, 1386, 1407)
    two = show(t, 1815, 1845, 1875, 1896)
    last = ease(t, 2583, 2609)
    vis = first + one + two + last
    if vis < 0.001:
        return
    gx = ease(t, 518, 548)
    gy = ease(t, 559, 599)
    b.chart(vis, 4 + 2 * ease(t, 2578, 2609), 4 - 2 * ease(t, 2750, 2787), gx, gy)
    dot = chart_xy(5, 15)
    b.bead(dot, ICE, show(t, 482, 499, 643, 668) + two)
    for x, y in [(4, 16), (5, 15)]:
        a = chart_xy(x, y)
        b.dash(a, mix(a, chart_xy(x, 12), gx), ICE, first * show(t, 516, 536, 610, 636), 2.6)
        b.dash(a, mix(a, pt(0.8, a[1]), gy), ICE, first * show(t, 558, 580, 610, 636), 2.6)
    b.loss(1, first * ease(t, 637, 663), ease(t, 638, 678), "1", ease(t, 674, 696))
    b.loss(1, one, ease(t, 1302, 1327), "1", ease(t, 1322, 1338))
    b.loss(2, two, ease(t, 1821, 1849), "4", ease(t, 1841, 1856))
    b.loss(d, last)
    b.text("P=16", pt(3.76 - 1.29 * ease(t, 2840, 2871), 3.02), 45, INK, ease(t, 2586, 2608))
    if t >= 2761:
        x = chart_xy(w, area(w))
        b.dash(x, chart_xy(w, 12), ICE, show(t, 2761, 2781, 2850, 2868), 2.6)
        b.bead(x, ICE, show(t, 2761, 2781, 2850, 2868))
        b.text(r"A_{\max}=16", pt(4.93, 3.02), 49, GOLD, ease(t, 2860, 2886))


def draw_frame(t):
    b = Drawing()
    d, turn, slide = state(t)
    ox, oy, u = framing(t)

    def p(x, y):
        return pt(ox + u * x, oy + u * y)

    w = track(t, [(0, 4), (2761, 4), (2788, 2), (2832, 6), (2861, 4)])
    grid = 1 - show(t, 1920, 1960, 2584, 2613)
    if t >= 2761:
        b.tile([p(0, 0), p(w, 0), p(w, 8 - w), p(0, 8 - w)], w, 8 - w, ICE, SEA, grid)
    else:
        if t < 145:
            grid = ease(t, 6, 67)
        width = 4 + d if t < 876 or 1455 <= t < 1593 else 4
        b.tile([p(0, 0), p(width, 0), p(width, 4 - d), p(0, 4 - d)], width, 4 - d, ICE, SEA, grid)
        if t < 122:
            for i in range(4):
                for j in range(4):
                    f = 41 + 8 * (3 - j) + 3 * i
                    a = show(t, f, f + 11, f + 14, f + 28)
                    if a:
                        b.rect(p(i, j), p(i + 1, j + 1), ICE, 1, a, ICE, 0.4)
        guide = (
            show(t, 120, 152, 428, 461)
            + show(t, 752, 835, 1410, 1447)
            + show(t, 1470, 1504, 1906, 1953)
            + show(t, 1953, 1976, 2742, 2760)
        )
        if guide:
            off = pt(-0.64, 0.52) * show(t, 752, 777, 790, 842)
            corners = [p(0, 0), p(4, 0), p(4, 4), p(0, 4), p(0, 0)]
            for a, c in zip(corners, corners[1:]):
                b.dash(a + off, c + off, INK, guide * 0.87, 2.6, 0.22)
            b.bead(p(0, 0) + off, GOLD, show(t, 765, 780, 851, 870))
        cut = show(t, 913, 948, 1425, 1455) + show(t, 1598, 1641, 1944, 1963) + ease(t, 1964, 1994)
        if width == 4 and d > 0.0001:
            strip = [p(*xy) for xy in strip_vertices(d, turn, slide)]
            b.tile(strip, d, 4 - d, tint(ICE, GOLD, cut), tint(SEA, OCHRE, cut), grid)
        b.bead(p(4 + d, 4 - d), GOLD, show(t, 111, 125, 185, 210) + show(t, 1425, 1459, 1520, 1540))
        a = show(t, 874, 890, 952, 984) + show(t, 1593, 1611, 1632, 1651)
        if a:
            z = p(4, (4 - d) * (1 - (ease(t, 877, 913) if t < 1550 else ease(t, 1598, 1633))))
            b.seg(p(4, 4 - d), z, INK, 5, a)
            b.bead(z, INK, a)
        b.bead(
            p(4, 4 - d),
            GOLD,
            show(t, 949, 974, 1045, 1062)
            + show(t, 1625, 1644, 1680, 1697)
            + show(t, 2081, 2107, 2136, 2148),
        )
        shade = show(t, 1231, 1263, 1385, 1405) + show(t, 1815, 1842, 1875, 1898) + ease(t, 2174, 2213)
        b.hole(p, d, shade, grid)
        if 1808 < t < 1877:
            for i, (x, y) in enumerate([(3, 3), (2, 3), (2, 2), (3, 2)]):
                f = 1808 + 9 * i
                b.rect(p(x, y), p(x + 1, y + 1), ROSE, 2, show(t, f, f + 9, f + 11, f + 27), ROSE, 0.5)
        b.text("1", p(3.5, 3.5), 55, INK, show(t, 1246, 1266, 1378, 1393))
        b.bead(p(4, 4), ROSE, show(t, 1131, 1150, 1160, 1180))
        if 2450 < t < 2593:
            b.rect(p(0, 0), p(4, 4), GOLD, 4, show(t, 2471, 2491, 2561, 2584))
            b.text("d^2", p(4 - d / 2, 4 - d / 2), 51, INK, show(t, 2533, 2557, 2568, 2591))
    trace(b, p, ease(t, 0, 63), show(t, -10, 5, 76, 111))
    trace(b, p, ease(t, 2861, 2901), ease(t, 2861, 2872))
    measurements(b, t, p, d)
    plot(b, t, d, w)
    if 2244 < t < 2596:
        perimeter_proof(b, t)
    return b.fig


class Perimeter(Scene):
    """Cairo renderer. The parent persists while its visible geometry changes."""

    def get_moving_and_static_mobjects(self, animations):
        return [self.board], []

    def construct(self):
        self.camera.background_color = BG
        self.board = VGroup(VMobject())
        self.add(self.board)
        count = round(LAST * config.frame_rate / 30)

        def update(mob, alpha):
            t = min(LAST - 1, round(alpha * count) * 30 / config.frame_rate)
            mob.submobjects = draw_frame(t).submobjects

        self.play(
            UpdateFromAlphaFunc(self.board, update, rate_func=linear),
            run_time=(count - 0.01) / config.frame_rate,
            rate_func=linear,
        )
