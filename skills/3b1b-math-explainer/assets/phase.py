"""One angular clock drives two unit vectors and the orbit of their sum."""
import numpy as np
from manim import (
    Scene, VGroup, ValueTracker, MathTex, Dot, Line, Arrow, Circle, Arc,
    Create, FadeIn, FadeOut, always_redraw, linear,
    PI, TAU, UP, RIGHT, WHITE
)

BLUE, PINK, HONEY = "#70D9F1", "#FF8197", "#FFDB72"
MUTED = "#8195AE"


def unit(angle):
    return np.array([np.cos(angle), np.sin(angle), 0.])


def state(theta, delta):
    a = unit(theta)
    return a, a+unit(theta+delta)


def vector(a, b, color, width=5):
    length = np.linalg.norm(b-a)
    if length < .025:
        return VGroup()
    return Arrow(a,b,buff=0,color=color,stroke_width=width,
                 tip_length=min(.21,length*.23),max_stroke_width_to_length_ratio=28)


class Phase(Scene):
    def construct(self):
        self.camera.background_color = "#06090F"
        center = np.array([-2.95,.58,0.])
        scale = 1.4
        theta, delta = ValueTracker(0), ValueTracker(PI/3)
        def model():
            a,b = state(theta.get_value(),delta.get_value())
            return center+scale*a, center+scale*b

        def arms():
            joint,tip = model()
            out = VGroup()
            if .02 < delta.get_value() < PI-.02:
                out.add(Line(joint, joint+.76*unit(theta.get_value()),
                             color=MUTED, stroke_width=2),
                        Arc(radius=.52,start_angle=theta.get_value(),
                            angle=delta.get_value(),arc_center=joint,
                            color=PINK,stroke_width=3))
            # At exact cancellation the pink vector returns over the blue one.
            out.add(vector(center,joint,BLUE,9), vector(joint,tip,PINK,4),
                    Dot(joint,radius=.065,color=BLUE))
            return out

        def path():
            radius = np.linalg.norm(model()[1]-center)
            if radius < .025:
                return VGroup()
            return Circle(radius=radius,color=HONEY,stroke_width=2.8,
                          stroke_opacity=.68).move_to(center)

        def line_of_sum():
            end = model()[1]
            result = VGroup()
            if .03 < delta.get_value() < PI-.03:
                result.add(Line(center,end,color=HONEY,stroke_width=4.5))
            return result.add(Dot(end,color=HONEY,radius=.095))

        carrier = Circle(radius=scale,color=BLUE,stroke_opacity=.4,stroke_width=2).move_to(center)
        origin = Dot(center,radius=.062,color=WHITE)
        fig = always_redraw(arms)
        addition = always_redraw(line_of_sum)
        for m,z in ((fig,2),(addition,3)):
            m.set_z_index(z)
        vec = MathTex(r"\vec u", "+", r"\vec v", "=", r"\vec s",font_size=71)
        vec[0].set_color(BLUE)
        vec[2].set_color(PINK)
        vec[4].set_color(HONEY)
        vec.move_to(3.22*RIGHT+2.23*UP)
        unit_eq = MathTex(r"|\vec u|","=",r"|\vec v|","=","1",font_size=48)
        unit_eq[0].set_color(BLUE)
        unit_eq[2].set_color(PINK)
        unit_eq.move_to(3.22*RIGHT+1.07*UP)
        def equation(tex):
            item = MathTex(r"\Delta\varphi", "=", tex, font_size=55)
            item[0].set_color(PINK)
            return item.move_to(3.22*RIGHT-.36*UP)
        def magnitude(tex):
            item = MathTex(r"|\vec s|", "=", tex, font_size=59)
            item[0].set_color(HONEY)
            return item.move_to(3.22*RIGHT-1.56*UP)

        self.add(carrier,origin,fig)
        self.play(FadeIn(vec), FadeIn(unit_eq), FadeIn(addition), run_time=.85)
        angle, length = equation(r"60^\circ"), magnitude(r"\sqrt3")
        self.play(FadeIn(angle),FadeIn(length),run_time=.52)
        # Trace the first circuit only. Later comparisons use a concentric reference.
        arc = Arc(radius=scale*np.sqrt(3), start_angle=PI/6, angle=TAU,
                  arc_center=center, color=HONEY,stroke_width=3,num_components=65)
        self.play(theta.animate.set_value(TAU),Create(arc),run_time=3.4,rate_func=linear)
        ring = always_redraw(path)
        self.remove(arc)
        self.add(ring)
        self.play(FadeOut(angle,length),run_time=.34)
        self.play(delta.animate.set_value(2*PI/3),run_time=1.75)
        angle, length = equation(r"120^\circ"),magnitude("1")
        self.play(FadeIn(angle),FadeIn(length),run_time=.45)
        self.play(theta.animate.set_value(TAU+PI),run_time=1.7,rate_func=linear)
        self.play(FadeOut(angle,length),run_time=.32)
        self.play(delta.animate.set_value(PI),run_time=1.7)
        angle,length = equation(r"180^\circ"), magnitude("0")
        self.play(FadeIn(angle),FadeIn(length),run_time=.45)
        self.play(theta.animate.set_value(2*TAU),run_time=2.1,rate_func=linear)
        self.wait(.65)
        self.play(FadeOut(angle,length),run_time=.32)
        self.play(delta.animate.set_value(PI/3),run_time=1.8)
        self.play(FadeIn(equation(r"60^\circ")),FadeIn(magnitude(r"\sqrt3")),run_time=.44)
        self.wait(.72)
