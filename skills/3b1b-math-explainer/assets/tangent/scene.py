"""Silent, formula-free 9.8 s trial for first-time learners."""
from manim import (
    Scene, ValueTracker, ParametricFunction, Dot, Line, DashedLine, Text,
    Create, FadeIn, FadeOut, Wait, Succession, WHITE, BLACK, UP
)
from model import A, Q0, Q1, point, tips
import manimpango

CURVE, GOLD, GHOST = "#58C4DD", "#F4D345", "#BBBBBB"


def ease(t):
    return t*t*(3-2*t)


def prompt(s):
    return Text(s, font="KaiTi", font_size=36, color=WHITE,
                t2c={"连线": GOLD, "切线": GOLD}).move_to(2.99*UP)


class TwoSides(Scene):
    def construct(self):
        assert 'KaiTi' in manimpango.list_fonts()
        self.camera.background_color = BLACK
        q = ValueTracker(Q0)
        graph = ParametricFunction(point, t_range=[-4.95,4.95,.05],
                                   color=CURVE, stroke_width=5.6)
        line = Line(*tips(Q0), color=GOLD, stroke_width=4.7).set_z_index(2)
        ball = Dot(point(Q0), radius=.164, color=GOLD, stroke_width=1.8,
                   stroke_color=BLACK).set_z_index(3)
        pin = Dot(point(A), radius=.105, color=WHITE, stroke_width=2,
                  stroke_color=BLACK).set_z_index(4)
        hint = prompt("两点靠近，连线怎么转？")
        guess = prompt("从右边靠近呢？")
        answer = prompt("连线都趋近白点处的切线")
        self.add(graph, pin, ball, hint)
        self.play(Create(line), run_time=.8)
        self.wait(.4)
        ball.add_updater(lambda m: m.move_to(point(q.get_value())))
        line.add_updater(lambda m: m.put_start_and_end_on(*tips(q.get_value())))
        self.play(q.animate(run_time=3.4, rate_func=ease).set_value(A),
                  Succession(Wait(run_time=2.8), FadeOut(hint,run_time=.6)))
        self.wait(.4)
        reference = DashedLine(*tips(A), color=GHOST, dash_length=.16,
                               stroke_width=3.6).set_z_index(1)
        self.add(reference)
        self.play(q.animate(run_time=1.4,rate_func=ease).set_value(Q1))
        self.play(FadeIn(guess,run_time=.4))
        self.play(q.animate(run_time=1.6,rate_func=ease).set_value(A),
                  Succession(Wait(run_time=1.), FadeOut(guess,run_time=.6)))
        ball.clear_updaters()
        line.clear_updaters()
        self.remove(reference)
        self.play(FadeIn(answer,run_time=.4))
        self.wait(1.)
