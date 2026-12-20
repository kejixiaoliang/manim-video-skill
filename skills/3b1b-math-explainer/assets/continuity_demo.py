"""Original shear-area demonstration. No upstream video code or assets copied."""
from manim import *
from style import BG, BLUE, GREEN, YELLOW, GREY, WHITE, caption, assert_caption_separation

def shear_formula():
    formula = MathTex(r"(x,y)\longmapsto(x+ky,y)",
                      substrings_to_isolate=['x', 'y', 'k'], font_size=42)
    for token, color in [('x', GREEN), ('y', BLUE), ('k', YELLOW)]:
        formula.set_color_by_tex(token, color, substring=False)
    return formula

class ContinuityDemo(Scene):
    def construct(self):
        self.camera.background_color = BG
        k = ValueTracker(0)
        origin = np.array([-2.3, -1.2, 0])
        unit = 2.2
        def point(x, y):
            return origin + unit * np.array([x + k.get_value()*y, y, 0])
        grid = NumberPlane(x_range=[-1, 2.8, 0.5], y_range=[-0.5, 1.5, 0.5],
                           x_length=3.8*unit, y_length=2*unit,
                           background_line_style={"stroke_color": GREY, "stroke_width": 1, "stroke_opacity": 0.22},
                           axis_config={"stroke_color": GREY, "stroke_width": 1.2, "stroke_opacity": 0.5})
        grid.shift(origin - grid.c2p(0, 0))
        square = always_redraw(lambda: Polygon(point(0,0), point(1,0), point(1,1), point(0,1),
                        color=BLUE, stroke_width=3, fill_color=BLUE, fill_opacity=0.2))
        basis = always_redraw(lambda: VGroup(
            Arrow(point(0,0), point(1,0), buff=0, color=GREEN, stroke_width=4),
            Arrow(point(0,0), point(0,1), buff=0, color=BLUE, stroke_width=4)))
        dot = always_redraw(lambda: Dot(point(1,1), radius=0.065, color=YELLOW))
        formula = shear_formula().move_to([0,2.7,0])
        label = MathTex("k=", font_size=34, color=YELLOW)
        number = DecimalNumber(0, num_decimal_places=2, font_size=34, color=YELLOW)
        number.add_updater(lambda m: m.set_value(k.get_value()))
        readout = VGroup(label, number).arrange(RIGHT, buff=0.15).move_to([3.8,1.8,0])
        # Anchor numeric display; digit changes must not shift neighboring labels.
        number.add_updater(lambda m: m.next_to(label, RIGHT, buff=0.15))
        area = MathTex(r"A=1", font_size=38, color=GREEN).move_to([3.8,0.6,0])
        height = VGroup(
            DashedLine(origin + LEFT*0.4, origin + LEFT*0.4 + UP*unit, color=GREY, stroke_width=2),
            MathTex("1", font_size=28, color=WHITE).move_to(origin + LEFT*0.7 + UP*unit/2),
            MathTex("1", font_size=28, color=WHITE).move_to(origin + RIGHT*unit/2 + DOWN*0.35))
        sub = caption("倾斜之后，面积会变吗？")
        self.style_state = dict(driver=k, polygon=square, basis=basis, dot=dot,
                                readout=number, formula=formula)
        assert_caption_separation(grid, square, basis, dot, formula, readout, area, height, subtitle=sub)
        self.play(Create(grid), Write(formula), run_time=1.2)
        self.play(FadeIn(square), GrowArrow(basis[0]), GrowArrow(basis[1]), FadeIn(dot),
                  FadeIn(readout), FadeIn(area), FadeIn(height), FadeIn(sub), run_time=1)
        self.add(basis)
        self.play(k.animate.set_value(1.2), run_time=3, rate_func=smooth)
        next_sub = caption("底和高没有变，面积保持为一")
        self.play(FadeOut(sub), run_time=0.3)
        self.play(FadeIn(next_sub), run_time=0.3)
        self.play(k.animate.set_value(-0.6), run_time=3, rate_func=smooth)
        self.play(k.animate.set_value(0.7), run_time=2, rate_func=smooth)
        self.play(Circumscribe(area, color=YELLOW), run_time=1)
        self.wait(0.7)
        for mob in [square,basis,dot,number]: mob.clear_updaters()
