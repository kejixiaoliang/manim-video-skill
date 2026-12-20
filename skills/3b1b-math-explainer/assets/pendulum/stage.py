"""Drawing primitives shared with our Fourier pen. Geometry uses screen coordinates."""

from functools import lru_cache
from math import pi, sin, cos, tau, log, exp
from pathlib import Path
import json

import cairo
import numpy as np
from manim import (
    Camera,
    Scene,
    VMobject,
    UpdateFromAlphaFunc,
    config,
    linear,
    Text,
    MathTex,
)
from manimpango import list_fonts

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
        for s in (
            "KaiTi",
            "STKaiti",
            "Kaiti SC",
            "Noto Serif CJK SC",
            "Microsoft YaHei",
            "SimSun",
        )
        if s in FONTS
    ),
    None,
)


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
                b[0] * factor,
                -b[1] * factor,
                c[0] * factor,
                -c[1] * factor,
                d[0] * factor,
                -d[1] * factor,
            )
            prev = d
    return ctx.copy_path(), obj.width * factor


@lru_cache(maxsize=3)
def backdrop(w, h):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    x = cairo.Context(s)
    x.scale(w / 1920, h / 1080)
    grad = cairo.RadialGradient(955, 396, 14, 955, 396, 1040)
    for v, c in [(0, "#0D1B25"), (0.46, "#071321"), (1, "#020509")]:
        grad.add_color_stop_rgb(v, *rgb(c))
    x.set_source(grad)
    x.paint()
    rng = np.random.default_rng(114)
    for a, b, r in rng.random((135, 3)):
        x.set_source_rgba(*rgb("#A7CDEA"), 0.13 + 0.36 * r**3)
        x.arc(1920 * a, 842 * b, 0.42 + 1.0 * r**4, 0, tau)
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
        for v in (
            q + (-1 + 0.42j) * tip * d,
            q - 0.78 * tip * d,
            q + (-1 - 0.42j) * tip * d,
        ):
            x.line_to(v.real, v.imag)
        x.close_path()
        self.color(c, a)
        x.fill()
