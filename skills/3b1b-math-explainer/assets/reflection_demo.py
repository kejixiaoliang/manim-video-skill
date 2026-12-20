"""Original 2D reflection proof excerpt. The scene is intentionally silent."""

import math

import numpy as np
from manim import (
    DOWN, UP, Arc, Circle, Create, DashedLine, Dot, FadeIn, FadeOut, Line,
    MathTex, MoveAlongPath, Scene, Text, ValueTracker, VGroup, VMobject,
    config, smooth,
)

from style import BG, BLUE, assert_caption_separation

INK = "#DDDDDD"
SUPPORT = "#888888"
FOCUS = "#F0AC5F"
WALL_Y = 0.38
A = np.array([-5.2, 2.45, 0.0])
B = np.array([4.8, 2.32, 0.0])
MIRROR = np.array([B[0], 2 * WALL_Y - B[1], 0.0])
P_START = -3.35
P_STAR = A[0] + (B[0] - A[0]) * (A[1] - WALL_Y) / (A[1] - MIRROR[1])

# The numbers below are the 30 fps timeline of this example, including pauses.
END_FRAME = 968
ANCHOR_FRAMES = {
    "mirror": 28,
    "symmetry": 162,
    "rotate": 298,
    "straight": 577,
    "slide": 624,
    "equality": 790,
    "intersection": 879,
}


def point_on_wall(x):
    return np.array([x, WALL_Y, 0.0])


def tick(segment, half_length=0.10):
    tangent = segment.get_unit_vector()
    normal = np.array([-tangent[1], tangent[0], 0.0])
    center = segment.get_center()
    return Line(center - half_length * normal, center + half_length * normal,
                color=INK, stroke_width=3)


def trace(*points):
    return VMobject(stroke_color=BLUE, stroke_width=9).set_points_as_corners(points)


class ReflectionReveal(Scene):
    def construct(self):
        self.camera.background_color = BG
        wall = Line(point_on_wall(-6.2), point_on_wall(6.2),
                    color=SUPPORT, stroke_width=3)
        wall_label = Text("墙", font="KaiTi", font_size=34, color=SUPPORT)
        wall_label.move_to([-5.95, WALL_Y + 0.32, 0])
        a_dot = Dot(A, radius=0.075, color=INK)
        b_dot = Dot(B, radius=0.085, color=BLUE)
        mirror_dot = Circle(radius=0.103, color=BLUE, stroke_width=4).move_to(MIRROR)
        a_label = MathTex("A", font_size=52, color=INK).next_to(a_dot, UP, buff=0.12)
        b_label = MathTex("B", font_size=52, color=BLUE).next_to(b_dot, UP, buff=0.12)
        mirror_label = MathTex("B'", font_size=52, color=BLUE).next_to(mirror_dot, DOWN, buff=0.12)
        p = ValueTracker(P_START)
        p_dot = Dot(point_on_wall(P_START), radius=0.095, color=FOCUS).set_z_index(3)
        p_label = MathTex("P", font_size=49, color=FOCUS).next_to(p_dot, DOWN, buff=0.18)
        a_leg = Line(A, p_dot.get_center(), color=INK, stroke_width=5.5)
        b_leg = Line(p_dot.get_center(), B, color=BLUE, stroke_width=5.5)
        self.add(wall, wall_label, a_leg, b_leg, a_dot, b_dot, a_label, b_label, p_dot, p_label)

        def to_frame(target):
            # Half-frame interior avoids quantization drift in CE's wait iterator.
            remaining = target / 30 - self.time
            count = round(remaining * config.frame_rate)
            if count < 0:
                raise ValueError(f"Scene passed frame {target}: {self.time:.3f}s")
            if count:
                self.wait(max(1, count - 0.5) / config.frame_rate, frozen_frame=False)

        guide = DashedLine(B, MIRROR, dash_length=0.14, color=SUPPORT, stroke_width=2.8)
        moving_mirror = mirror_dot.copy().move_to(B)
        to_frame(ANCHOR_FRAMES["mirror"])
        self.play(MoveAlongPath(moving_mirror, Line(B, MIRROR)), Create(guide), run_time=1.27)
        self.remove(moving_mirror)
        self.add(mirror_dot)
        to_frame(83)
        self.play(FadeIn(mirror_label, shift=0.12 * DOWN), run_time=0.47)

        upper_half = Line(B, point_on_wall(B[0]))
        lower_half = Line(point_on_wall(B[0]), MIRROR)
        symmetry = VGroup(tick(upper_half, 0.14), tick(lower_half, 0.14))
        to_frame(ANCHOR_FRAMES["symmetry"])
        self.play(Create(symmetry), run_time=0.57)
        center = point_on_wall(P_START)
        reflected_guide = DashedLine(center, MIRROR, dash_length=0.19,
                                     color=BLUE, stroke_width=3, stroke_opacity=0.62)
        to_frame(227)
        self.play(Create(reflected_guide), run_time=0.6)
        to_frame(269)
        self.play(b_leg.animate.set_stroke(width=7.2), run_time=0.4)

        distance = np.linalg.norm(B - center)
        start_angle = math.atan2(B[1] - WALL_Y, B[0] - P_START)
        sweep = Arc(radius=distance, start_angle=start_angle, angle=-2 * start_angle,
                    arc_center=center, stroke_width=2.8, color=SUPPORT)
        rotation = ValueTracker(0)
        mirror_leg = Line(center, B, color=BLUE, stroke_width=7.2)

        def rotate_leg(line):
            angle = start_angle * (1 - 2 * rotation.get_value())
            tip = center + distance * np.array([math.cos(angle), math.sin(angle), 0])
            line.put_start_and_end_on(center, tip)

        to_frame(ANCHOR_FRAMES["rotate"])
        mirror_leg.add_updater(rotate_leg)
        self.add(mirror_leg)
        self.play(rotation.animate.set_value(1), Create(sweep), run_time=0.83, rate_func=smooth)
        mirror_leg.clear_updaters()
        mirror_leg.put_start_and_end_on(center, MIRROR)
        self.remove(reflected_guide)
        same_length = VGroup(tick(b_leg), tick(mirror_leg))
        to_frame(333)
        self.play(FadeOut(sweep), FadeIn(same_length), run_time=0.4)

        to_frame(385)
        original_trace = trace(A, center, B)
        self.play(Create(original_trace), run_time=0.83)
        to_frame(423)
        mirrored_trace = trace(A, center, MIRROR)
        self.play(FadeOut(original_trace), Create(mirrored_trace), run_time=0.9)
        to_frame(475)
        self.play(FadeOut(mirrored_trace, same_length, symmetry, guide),
                  b_leg.animate.set_stroke(opacity=0.48, width=5.5),
                  mirror_leg.animate.set_stroke(width=5.5), run_time=0.67)

        straight = DashedLine(A, MIRROR, color=SUPPORT, stroke_width=3.6, dash_length=0.24)
        straight.set_z_index(-1)
        to_frame(507)
        self.play(a_dot.animate.scale(1.4), run_time=0.33)
        to_frame(525)
        self.play(mirror_dot.animate.scale(1.3), run_time=0.33)
        to_frame(ANCHOR_FRAMES["straight"])
        self.play(Create(straight), a_dot.animate.scale(1 / 1.4),
                  mirror_dot.animate.scale(1 / 1.3), run_time=0.93)

        def moving_p():
            return point_on_wall(p.get_value())

        a_leg.add_updater(lambda line: line.put_start_and_end_on(A, moving_p()))
        b_leg.add_updater(lambda line: line.put_start_and_end_on(moving_p(), B))
        mirror_leg.add_updater(lambda line: line.put_start_and_end_on(moving_p(), MIRROR))
        p_dot.add_updater(lambda dot: dot.move_to(moving_p()))
        p_label.add_updater(lambda label: label.next_to(p_dot, DOWN, buff=0.18))
        to_frame(ANCHOR_FRAMES["slide"])
        self.play(p.animate.set_value(P_STAR), run_time=2.13)
        for mob in (a_leg, b_leg, mirror_leg, p_dot, p_label):
            mob.update()
            mob.clear_updaters()

        to_frame(737)
        coincident = trace(A, moving_p(), MIRROR)
        self.play(Create(coincident), run_time=0.93)
        equation = MathTex("AP", "+", "PB", "=", "AB'", font_size=56, color=INK)
        equation[2].set_color(BLUE)
        equation.move_to([0.5, 2.92, 0])
        to_frame(ANCHOR_FRAMES["equality"])
        self.play(FadeIn(equation, shift=0.12 * UP), FadeOut(coincident), run_time=0.57)

        solution = Circle(radius=0.181, color=FOCUS, stroke_width=3.2).move_to(p_dot)
        solution_label = MathTex("P_*", font_size=49, color=FOCUS).next_to(p_dot, DOWN, buff=0.22)
        to_frame(ANCHOR_FRAMES["intersection"])
        self.play(Create(solution), FadeOut(p_label, equation), FadeIn(solution_label), run_time=0.5)
        to_frame(905)
        self.play(b_leg.animate.set_stroke(opacity=1), run_time=0.67)
        assert_caption_separation(*self.mobjects)
        to_frame(END_FRAME)
