"""Fixed perimeter, two stages of evidence. Silent CE scene, 49.4 seconds at 30 fps."""
import numpy as np
from manim import (
    Scene, VGroup, VMobject, Line, DashedLine, Dot, Rectangle, MathTex,
    ValueTracker, FadeIn, FadeOut, Create, Rotate,
    TransformFromCopy, LaggedStart, ShowPassingFlash, SurroundingRectangle,
    GrowFromCenter, always_redraw, PI, RIGHT, LEFT, UP,
    DOWN, WHITE, config
)

ICE, SEA, GOLD, ROSE = "#76D7EC", "#177CA0", "#FFCA65", "#FF7868"
PAPER, FAINT = "#ECF1F6", "#8C9BAF"


def at(x, y):
    return np.array([x, y, 0.])


def label(*tex, x, y, size=50, color=PAPER):
    return MathTex(*tex, font_size=size, color=color).move_to(at(x, y))


def panel(w, h, unit, corner, ink=ICE, paint=SEA, grid=True):
    """Coordinates are measured from the same lower left corner."""
    r = Rectangle(width=w*unit, height=h*unit, stroke_color=ink, stroke_width=3.2,
                  fill_color=paint, fill_opacity=.74).move_to(corner + unit*at(w/2, h/2))
    parts = VGroup(r)
    if grid:
        for i in range(1, int(np.ceil(w-1e-6))):
            parts.add(Line(corner+unit*at(i, 0), corner+unit*at(i, h),
                           color=ink, stroke_width=1.6, stroke_opacity=.54))
        for j in range(1, int(np.ceil(h-1e-6))):
            parts.add(Line(corner+unit*at(0, j), corner+unit*at(w, j),
                           color=ink, stroke_width=1.6, stroke_opacity=.54))
    return parts


def gallery():
    result = VGroup()
    for x, w in zip([-5.32, -2.22, .55, 2.95, 5.08], [6, 5, 4, 3, 2]):
        h = 8-w
        rect = panel(w, h, .405, at(x-w*.405/2, .63-h*.405/2))
        name = label(fr"{w}\times {h}", x=x, y=-1.35, size=42)
        result.add(VGroup(rect, name))
    return result


def area(w):
    return w*(8-w)


def plot(w):
    return at(1.74+(w-2)*1.03, -1.24+(area(w)-12)*.66)


def curve(lo, hi):
    if hi-lo < 1e-5:
        return VGroup()
    return VMobject().set_points_as_corners([plot(x) for x in np.linspace(lo, hi, 90)]
                                            ).set_stroke(ICE, 4.5)


def marks(a, b, color):
    """Ticked dimension line."""
    n = b-a
    cross = at(-n[1], n[0]) / np.linalg.norm(n) * .085
    return VGroup(*[Line(p, q, color=color, stroke_width=2.8)
                    for p, q in [(a, b), (a-cross, a+cross), (b-cross, b+cross)]])


class Perimeter(Scene):
    def construct(self):
        self.camera.background_color = "#06090F"
        # Use absolute cues. This prevents an early rounding error drifting into later beats.
        def until(frame, *actions, **options):
            n = round(frame*config.frame_rate/30)-round(self.time*config.frame_rate)
            if n < 1:
                if actions:
                    raise ValueError(f"Missed cue {frame} at {self.time:.3f}s")
                return
            if actions:
                self.play(*actions, run_time=(n-.01)/config.frame_rate, **options)
            else:
                self.wait(n/config.frame_rate)

        row = gallery()
        perimeter = label(r"P=16", x=0, y=2.91, size=54)
        question = label(r"A_{\max}=?", x=2.0, y=2.91, size=54, color=GOLD)
        self.add(perimeter)
        until(48, LaggedStart(*(GrowFromCenter(r) for r in row), lag_ratio=.19))
        until(70, perimeter.animate.shift(LEFT*1.45), FadeIn(question, shift=.18*UP))
        until(83)
        u, base = .84, at(-5.10, -1.77)
        initial = panel(5, 3, u, base)
        focus = row[1][0]
        self.remove(row)
        rest = VGroup(row[0], row[1][1], *row[2:])
        self.add(rest, focus)
        until(110, FadeOut(rest, question),
              focus.animate.scale(u/.405).move_to(initial),
              perimeter.animate.move_to(at(3.45, 2.98)))

        width = ValueTracker(5)
        w = width.get_value
        corner = lambda: base + u*at(w(), 8-w())
        shape = always_redraw(lambda: panel(w(), 8-w(), u, base))
        track = DashedLine(base+u*at(1.7, 6.3), base+u*at(6.4, 1.6),
                           color=FAINT, stroke_width=2.2, dash_length=.105)
        pin = Dot(corner(), color=GOLD, radius=.085)
        pin.add_updater(lambda m: m.move_to(corner()))
        name = label("w", x=0, y=0, size=48, color=GOLD)
        height = label("8-w", x=0, y=0, size=41)
        name.add_updater(lambda m: m.move_to(base+at(w()*u/2, (8-w())*u+.34)))
        height.add_updater(lambda m: m.move_to(base+at(-.79, (8-w())*u/2)))
        self.remove(focus)
        self.add(shape, pin)
        name.update()
        height.update()
        until(123, FadeIn(name, height), Create(track))
        until(174, width.animate.set_value(6))
        pair = label(r"6+2=\frac{16}{2}=8", x=3.45, y=1.62, size=48)
        until(197, FadeIn(pair, shift=.15*DOWN))
        until(222)
        axes = VGroup(Line(at(1.16,-1.24), at(6.32,-1.24)),
                      Line(at(1.16,-1.24), at(1.16,1.93))).set_stroke(FAINT, 2.2)
        for k in (2,4,6):
            x = plot(k)[0]
            axes.add(Line(at(x,-1.34),at(x,-1.14),color=FAINT,stroke_width=2),
                     label(str(k),x=x,y=-1.79,size=35))
        for a in (12,14,16):
            y = -1.24+(a-12)*.66
            if a > 12:
                axes.add(DashedLine(at(1.16,y),at(6.05,y),color=FAINT,stroke_opacity=.6,
                                    stroke_width=1.6))
            axes.add(label(str(a),x=.72,y=y,size=35))
        axes.add(label("w",x=6.55,y=-1.24,size=41,color=GOLD),
                 label("A",x=1.16,y=2.28,size=45,color=ICE))
        read = label(r"6\times2=12",x=3.49,y=2.94,size=53)
        bead = Dot(plot(6), color=GOLD, radius=.091).set_z_index(4)
        bead.add_updater(lambda m: m.move_to(plot(w())))
        trail = always_redraw(lambda: curve(w(),6))
        until(233, FadeOut(pair,perimeter))
        until(248, FadeIn(axes,read,bead))
        self.add(trail)
        until(259)
        until(269, FadeOut(read))
        until(305, width.animate.set_value(4))
        square = label(r"4\times4=16", x=3.49, y=2.94, size=53, color=GOLD)
        peak = Dot(plot(4), color=GOLD, radius=.075)
        guide = DashedLine(plot(4),at(plot(4)[0],-1.24),stroke_width=2,color=GOLD)
        until(329, Create(guide), FadeIn(square))
        self.add(peak)
        until(350)
        until(362, FadeOut(square))
        until(417, width.animate.set_value(2))
        low = label(r"2\times6=12",x=3.49,y=2.94,size=53)
        until(432, FadeIn(low))
        until(451)
        trail.clear_updaters()
        until(462, FadeOut(low))
        until(491, width.animate.set_value(4))
        until(500)
        until(539, width.animate.set_value(5), FadeOut(axes, guide, trail, peak, bead, track, name, height))
        for m in (shape, pin, name, height):
            m.clear_updaters()
        self.remove(shape, pin, name, height)

        # Keep the same 5 by 3 rectangle, enlarging it for the cut.
        U, O = 1.09, at(-4.96, -1.62)
        def p(x,y):
            return O+U*at(x,y)
        block = panel(4,3,U,O)
        strip = panel(1,3,U,p(4,0))
        pieces = VGroup(block,strip)
        home = pieces.get_center()
        pieces.scale(u/U).move_to(initial)
        self.add(pieces)
        five = label("5",x=p(2.5,3)[0],y=p(2.5,3)[1]+.42)
        three = label("3",x=O[0]-.49,y=p(0,1.5)[1])
        until(570, pieces.animate.scale(U/u).move_to(home), FadeIn(five,three))
        self.remove(pieces)
        self.add(block,strip)
        average = label(r"a", "=", r"\frac{5+3}{2}", "=", "4", x=3.48,y=1.98,size=55)
        average[0].set_color(ICE)
        until(613, FadeIn(average,shift=UP*.2))
        outline = VGroup(*[DashedLine(p(*a),p(*b),color=PAPER,stroke_width=2.7,dash_length=.12)
                           for a,b in [((0,3),(0,4)),((0,4),(4,4)),((4,4),(4,3))]])
        until(642, Create(outline), FadeOut(five,three))
        plus = label("5","=","4","+","1",x=3.48,y=.54,size=51)
        less = label("3","=","4","-","1",x=3.48,y=-.54,size=51)
        for eq in (plus,less):
            eq[2].set_color(ICE)
            eq[4].set_color(GOLD)
        extra = marks(p(4,0)-.23*UP,p(5,0)-.23*UP,GOLD)
        short = marks(p(0,3)-.23*RIGHT,p(0,4)-.23*RIGHT,GOLD)
        dx = label("d",x=p(4.5,0)[0],y=O[1]-.54,size=41,color=GOLD)
        dy = label("d",x=O[0]-.53,y=p(0,3.5)[1],size=41,color=GOLD)
        until(662, Create(extra),FadeIn(dx,plus))
        until(686, Create(short),FadeIn(dy,less))
        general = label("a","+","d",x=3.48,y=.54,size=52)
        other = label("a","-","d",x=3.48,y=-.54,size=52)
        for term in (general,other):
            term[0].set_color(ICE)
            term[2].set_color(GOLD)
        # Leave the operators visible. Unmatched TeX groups can otherwise fly to the origin.
        self.remove(plus,less)
        self.add(*plus,*less)
        until(697, FadeOut(plus[:3],plus[4],less[:3],less[4]),
              plus[3].animate.move_to(general[1]), less[3].animate.move_to(other[1]))
        until(710, FadeIn(general[0],general[2],other[0],other[2]))
        self.remove(plus[3],less[3],*general,*other)
        self.add(general,other)
        until(740, strip.animate.set_stroke(GOLD).set_fill("#D5912D",opacity=.90))
        seam = Line(p(4,3),p(4,0),stroke_width=5,color=WHITE)
        until(761, FadeOut(average, general, other, extra,dx,short,dy))
        # Reframe before the pivot. All pieces translate by exactly the same amount.
        shift = 1.11*RIGHT
        until(781, Create(seam))
        pivot = Dot(p(4,3),radius=.074,color=PAPER).set_z_index(4)
        until(801, FadeOut(seam,shift=shift), FadeIn(pivot.move_to(p(4,3)+shift),shift=shift),
              block.animate.shift(shift), strip.animate.shift(shift), outline.animate.shift(shift))
        O = O + shift
        until(802)
        until(834, Rotate(strip,PI/2,about_point=p(4,3)))
        until(843)
        until(890, strip.animate.shift(LEFT*4*U), FadeOut(pivot))
        until(913)
        shell = Rectangle(width=4*U,height=4*U,color=PAPER,stroke_width=3.2).move_to(p(2,2))
        length = VGroup(marks(p(0,0)-.22*UP,p(4,0)-.22*UP,ICE),
                        label("a",x=p(2,0)[0],y=O[1]-.51,size=46,color=ICE))
        until(955, ShowPassingFlash(shell.copy().set_stroke(WHITE,6),time_width=.55),
              FadeIn(length))
        hole = panel(1,1,U,p(3,3),ROSE,"#883A3B",False)
        gapx = VGroup(marks(p(3,4)+.24*UP,p(4,4)+.24*UP,ROSE),
                      label("d",x=p(3.5,4)[0],y=p(3.5,4)[1]+.58,size=44,color=ROSE))
        gapy = VGroup(marks(p(4,3)+.24*RIGHT,p(4,4)+.24*RIGHT,ROSE),
                      label("d",x=p(4,3.5)[0]+.58,y=p(4,3.5)[1],size=44,color=ROSE))
        self.remove(outline)
        self.add(shell)
        until(977, FadeIn(gapx))
        until(993, FadeIn(gapy))
        missing = label("d^2",x=p(3.5,3.5)[0],y=p(3.5,3.5)[1],size=47)
        until(1018, FadeIn(hole), FadeIn(missing))
        until(1033)
        until(1064, *(m.animate.shift(-shift) for m in
                      (shell, block, strip, hole, missing, length, gapx, gapy)))
        O = O - shift
        # Prompts are attached to the geometry until their quantities are established.
        sides = label("(","a","+","d",")","(","a","-","d",")",x=3.16,y=2.12,size=49)
        for i in (1,6):
            sides[i].set_color(ICE)
        for i in (3,8):
            sides[i].set_color(GOLD)
        answer = label("A","=","a^2","-","d^2",x=3.16,y=.70,size=68)
        answer[0].set_color(ICE)
        answer[-1].set_color(ROSE)
        until(1094, FadeIn(sides), FadeIn(answer[:2]))
        until(1139, ShowPassingFlash(shell.copy().set_stroke(WHITE,7),time_width=.65),
              FadeIn(answer[2],shift=.16*UP))
        until(1177, FadeIn(answer[3]), TransformFromCopy(missing,answer[-1]))
        numbers = label("16","-","1","=","15",x=3.16,y=-.65,size=48)
        numbers[2].set_color(ROSE)
        until(1205, FadeIn(numbers))
        until(1214)
        until(1247, FadeOut(gapx,gapy,missing,numbers,sides,length))
        self.remove(block, strip, hole)
        d = ValueTracker(1.)
        def dissection():
            q = d.get_value()
            parts = VGroup(panel(4,4-q,U,O))
            if q>1e-5:
                parts.add(panel(4-q,q,U,p(0,4-q),GOLD,"#D5912D"),
                          panel(q,q,U,p(4-q,4-q),ROSE,"#883A3B",False))
            return parts
        joined = always_redraw(dissection)
        self.add(joined)
        zero = label("d=0",x=3.16,y=2.08,size=50,color=ROSE)
        until(1297,d.animate.set_value(0))
        until(1310,FadeIn(zero))
        final = label("A", "=", "a^2", "=", "16",x=3.16,y=.70,size=64)
        final[0].set_color(ICE)
        final[-1].set_color(GOLD)
        self.remove(*answer)
        kept = answer[:3]
        lost = answer[3:]
        self.add(kept,lost)
        self.bring_to_front(shell)
        until(1322, FadeOut(lost,shift=UP*.18),shell.animate.set_stroke(GOLD,4))
        until(1338, kept.animate.move_to(final[:3]), FadeIn(final[3:]))
        self.remove(kept, *final)
        self.add(final)
        until(1360)
        joined.clear_updaters()
        row = gallery()
        box = SurroundingRectangle(row[2],buff=.15,color=GOLD,stroke_width=2.8)
        until(1396, FadeOut(shell,zero,final), joined.animate.scale(.405/U).move_to(row[2][0]),
              FadeIn(perimeter.move_to(at(.55,2.95))))
        self.remove(joined)
        self.add(row[2][0])
        until(1424,FadeIn(row[2][1],row[0],row[1],row[3],row[4]), Create(box))
        until(1482)
