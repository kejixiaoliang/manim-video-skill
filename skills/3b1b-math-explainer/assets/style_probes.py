"""Three original silent style probes; mathematical models remain explicit."""
import json
from pathlib import Path
import numpy as np

from manim import *
from style import BG, BLUE, GREEN, TEAL, YELLOW, GREY, WHITE, caption, assert_caption_separation
from components import curve, conditional_counts
from continuity_demo import ContinuityDemo


def save(name, value):
    target = Path(config.media_dir) / 'style-evidence'
    target.mkdir(parents=True, exist_ok=True)
    (target / name).write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')


class GeometryProbe(ContinuityDemo):
    def construct(self):
        super().construct()
        state = self.style_state
        k = state['driver'].get_value()
        expected = np.array([-2.3, -1.2, 0]) + 2.2 * np.array([
            [0, 0, 0], [1, 0, 0], [1+k, 1, 0], [k, 1, 0]])
        actual = state['polygon'].get_vertices()
        assert np.allclose(actual, expected)
        assert np.allclose(state['dot'].get_center(), expected[2])
        save('geometry-state.json', dict(k=k, vertices=actual.tolist(),
             dot=state['dot'].get_center().tolist(), model_area=1,
             x_color=GREEN, y_color=BLUE, k_color=YELLOW))


def phase_values(xs, phase):
    f = np.sin(xs); g = np.sin(xs + phase)
    return f, g, f + g


class WaveProbe(Scene):
    def construct(self):
        self.camera.background_color = BG
        phase = ValueTracker(0); position = ValueTracker(PI/2)
        xs = np.linspace(0, TAU, 201)
        axes = Axes(x_range=[0, TAU, PI/2], y_range=[-2.2, 2.2, 1],
                    x_length=9.2, y_length=3.7,
                    axis_config=dict(color=GREY, stroke_width=1, include_tip=False)).move_to([-.7, .3, 0])
        formula = MathTex('s(x)=f(x)+g(x)', substrings_to_isolate=['s', 'f', 'g'], font_size=42).move_to([-.5, 2.9, 0])
        for token, color in [('s', TEAL), ('f', BLUE), ('g', GREEN)]:
            formula.set_color_by_tex(token, color, substring=False)
        label = MathTex(r'\phi=', font_size=32, color=YELLOW).move_to([4.7, 1.8, 0])
        number = DecimalNumber(0, num_decimal_places=2, font_size=30, color=YELLOW)
        number.add_updater(lambda m: m.set_value(phase.get_value()).next_to(label, RIGHT, buff=.12))
        number.update()
        f_definition = MathTex(r'f(x)=\sin x', substrings_to_isolate=['f'], font_size=26).move_to([4.9, .7, 0])
        f_definition.set_color_by_tex('f', BLUE, substring=False)
        g_definition = MathTex(r'g(x)=\sin(x+\phi)', substrings_to_isolate=['g', r'\phi'], font_size=26).move_to([4.9, -.1, 0])
        g_definition.set_color_by_tex('g', GREEN, substring=False).set_color_by_tex(r'\phi', YELLOW, substring=False)
        # A wide blue stroke and narrower green stroke keep identical inputs distinguishable.
        f = curve(axes, xs, phase_values(xs, 0)[0], BLUE, 5)
        g = always_redraw(lambda: curve(axes, xs, phase_values(xs, phase.get_value())[1], GREEN, 2.5))
        total = always_redraw(lambda: curve(axes, xs, phase_values(xs, phase.get_value())[2], TEAL, 4))
        markers = always_redraw(lambda: VGroup(
            DashedLine(axes.c2p(position.get_value(), -2), axes.c2p(position.get_value(), 2),
                       color=GREY, stroke_width=1),
            Dot(axes.c2p(position.get_value(), np.sin(position.get_value())), color=BLUE, radius=.055),
            Circle(radius=.085, color=GREEN, stroke_width=2).move_to(axes.c2p(position.get_value(),
                           np.sin(position.get_value()+phase.get_value()))),
            Dot(axes.c2p(position.get_value(), sum(phase_values(position.get_value(), phase.get_value())[:2])),
                color=TEAL, radius=.065)))
        content = VGroup(axes, formula, label, number, f_definition, g_definition, f, g, total, markers)
        sub = caption('两个相同的分量，在同一位置相加。')
        assert_caption_separation(content, subtitle=sub)
        self.add(axes, formula, label, number, f_definition, g_definition, sub)
        self.play(Create(f), Create(g), run_time=1)
        self.play(Create(total), FadeIn(markers), run_time=1)
        self.wait(.5)
        states = []

        def snapshot():
            expected = np.array([axes.c2p(x, y) for x, y in zip(xs, phase_values(xs, phase.get_value())[2])])
            actual = np.vstack([total.get_start(), total.get_end_anchors()])
            assert np.allclose(actual, expected)
            assert_caption_separation(content, subtitle=sub)
            states.append(dict(phase=phase.get_value(), position=position.get_value(),
                               total_anchors=actual.tolist()))

        snapshot()
        self.remove(sub); sub = caption('只改变相位，观察合成结果。'); self.add(sub)
        self.play(phase.animate.set_value(PI), run_time=3.5, rate_func=linear)
        snapshot()
        self.remove(sub); sub = caption('相反的值相加，结果处处为零。'); self.add(sub)
        self.wait(.7)
        self.play(position.animate.set_value(TAU-.1), run_time=2.5, rate_func=linear)
        snapshot(); self.wait(.8)
        for mob in (number, g, total, markers): mob.clear_updaters()
        save('wave-states.json', dict(samples=states, xs=xs.tolist(),
             axes_origin=axes.c2p(0, 0).tolist(), axes_x=axes.c2p(1, 0).tolist(),
             axes_y=axes.c2p(0, 1).tolist(), colors=dict(f=BLUE, g=GREEN, s=TEAL, phase=YELLOW)))


class ConditioningProbe(Scene):
    def construct(self):
        self.camera.background_color = BG
        h, e = conditional_counts(); selected = sorted(e)
        dots = VGroup(*(Dot([-2.7+.6*(i%10), 2.1-.45*(i//10), 0], radius=.062,
                            color=YELLOW if i in h else GREY) for i in range(100)))
        identities = [id(dot) for dot in dots]
        prior = MathTex('P(', 'H', ')', '=', r'\frac{20}{100}',
                        substrings_to_isolate=['20'], font_size=42).move_to([0, 3, 0])
        prior.set_color_by_tex('H', YELLOW, substring=False).set_color_by_tex('20', YELLOW, substring=False)
        sub = caption('黄色样本有二十个，总共有一百个。')
        assert_caption_separation(dots, prior, subtitle=sub)
        self.add(prior, sub)
        self.play(LaggedStartMap(FadeIn, dots, lag_ratio=.008), run_time=1.5)
        self.wait(.6)
        self.remove(sub); sub = caption('先保留满足条件的三十二个样本。'); self.add(sub)
        self.play(*[dots[i].animate.set_opacity(.12) for i in range(100) if i not in e],
                  *[dots[i].animate.set_color(BLUE) for i in selected if i not in h], run_time=1.4)
        self.wait(.6)
        self.play(FadeOut(VGroup(*(dots[i] for i in range(100) if i not in e))), run_time=.5)
        for i in range(100):
            if i not in e: self.remove(dots[i])
        targets = {i: np.array([-2.8+.8*(j%8), 1.3-.8*(j//8), 0]) for j, i in enumerate(selected)}
        self.play(*[dots[i].animate.move_to(targets[i]) for i in selected], run_time=2)
        posterior = MathTex('P(', 'H', r'\mid', 'E', ')', '=', r'\frac{16}{32}', r'=\frac12',
                            substrings_to_isolate=['16', '32'], font_size=42).move_to([0, 3, 0])
        for token, color in [('H', YELLOW), ('E', BLUE), ('16', YELLOW), ('32', BLUE)]:
            posterior.set_color_by_tex(token, color, substring=False)
        kept = VGroup(*(dots[i] for i in selected))
        brace = Brace(kept, RIGHT, color=WHITE)
        label = MathTex('32', font_size=32, color=BLUE).next_to(brace, RIGHT, buff=.15)
        self.remove(sub); sub = caption('分母变成三十二，分子是十六。'); self.add(sub)
        self.play(TransformMatchingTex(prior, posterior), GrowFromCenter(brace), FadeIn(label), run_time=1.2)
        self.wait(.8)
        focus = VGroup(*(dots[i] for i in selected if i in h))
        self.play(Circumscribe(focus, color=YELLOW), run_time=1)
        self.remove(sub); sub = caption('原来的样本保留，比例变成二分之一。'); self.add(sub)
        self.wait(1.1)
        assert_caption_separation(kept, posterior, brace, label, subtitle=sub)
        assert identities == [id(dot) for dot in dots]
        assert all(np.allclose(dots[i].get_center(), targets[i]) for i in selected)
        save('conditioning-state.json', dict(total=100, h=len(h), e=len(e), h_and_e=len(h&e),
             selected_ids=selected, identity_preserved=True,
             final_positions={i: dots[i].get_center().tolist() for i in selected},
             final_colors={i: dots[i].get_color().to_hex() for i in selected}))
