"""Dynamic Dispatch — narrated explainer (ManimCE + qwen-tts voiceover).

Render one scene:   .venv/bin/manim -ql --disable_caching lessons/dynamic-dispatch/video.py S1Hook
Render everything:  LESSON=dynamic-dispatch ./render.sh [l|m|h|k]
Code strings are byte-identical copies of lessons/dynamic-dispatch/outline.md.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # repo root: components.py, lesson.py
from components import *

# ═════════════════════════════════════════════════════════════════════
# Lesson palette (outline.md): one color per class / concept, everywhere
# ═════════════════════════════════════════════════════════════════════
C_GUITAR = "#F4B400"
C_DRUM = "#FF6F61"
C_PIANO = "#58C4DD"
C_VIOLIN = "#9A72AC"
C_BASE = "#8FA3BF"
C_COMPILE = "#9CC3FF"   # label / static type / compile time
C_RUN = "#83C167"       # contents / dynamic type / run time
KRAFT = "#B98B5A"
KRAFT_DARK = "#7A5A38"
CLS_COLOR = {"Instrument": C_BASE, "Guitar": C_GUITAR, "Drum": C_DRUM, "Piano": C_PIANO, "Violin": C_VIOLIN}

# ═════════════════════════════════════════════════════════════════════
# Code (copied byte-for-byte from outline.md)
# ═════════════════════════════════════════════════════════════════════
CODE_CLASSES = '''abstract class Instrument {
    void tune() { System.out.println("tuning..."); }
    abstract void play();
}

class Guitar extends Instrument {
    void play() { System.out.println("strum!"); }
}

class Drum extends Instrument {
    void play() { System.out.println("boom!"); }
}

class Piano extends Instrument {
    void play() { System.out.println("plink!"); }
    void tune() { System.out.println("call a technician"); }
}'''

CODE_BAND = '''List<Instrument> band = List.of(new Guitar(), new Drum(), new Piano());
for (Instrument i : band) {
    i.play();
}'''

CODE_LABEL = '''Instrument i = new Guitar();
i.play();     // compiles: Instrument declares play()
i.strum();    // error: Instrument has no strum()'''

CODE_NAIVE = '''void perform(Instrument i) {
    if (i instanceof Guitar g)      g.strum();
    else if (i instanceof Drum d)   d.hit();
    else if (i instanceof Piano p)  p.press();
}'''

CODE_NAIVE_V2 = '''void perform(Instrument i) {
    if (i instanceof Guitar g)      g.strum();
    else if (i instanceof Drum d)   d.hit();
    else if (i instanceof Piano p)  p.press();
    else if (i instanceof Violin v) v.bow();
}'''

CODE_BYTECODE = '''aload_1
invokevirtual Instrument.play:()V'''

CODE_VIOLIN = '''class Violin extends Instrument {
    void play() { System.out.println("vibrato!"); }
}'''

CODE_TOSTRING = '''class Guitar extends Instrument {
    void play() { System.out.println("strum!"); }

    @Override
    public String toString() { return "Guitar"; }
}

System.out.println(new Guitar());   // prints: Guitar'''

CODE_NOT_DISPATCHED = '''class Instrument {
    String name = "instrument";
    static String family() { return "generic"; }
}

class Guitar extends Instrument {
    String name = "guitar";
    static String family() { return "strings"; }
}

Instrument i = new Guitar();
System.out.println(i.name);       // instrument
System.out.println(i.family());   // generic'''

CODE_OVERLOAD = '''class Tuner {
    void check(Instrument i) { System.out.println("generic check"); }
    void check(Guitar g)     { System.out.println("guitar check"); }
}

Instrument i = new Guitar();
new Tuner().check(i);   // generic check'''

CODE_DOUBLE = '''abstract class Instrument {
    abstract void accept(Tuner t);
}

class Guitar extends Instrument {
    void accept(Tuner t) { t.check(this); }   // here, this is a Guitar
}

i.accept(new Tuner());   // guitar check'''

CODE_SEALED = '''sealed abstract class Instrument permits Guitar, Drum, Piano { }

String insurance(Instrument i) {
    return switch (i) {
        case Guitar g -> "low";
        case Drum d   -> "medium";
        case Piano p  -> "high";
    };
}'''


def class_block(name, src=CODE_CLASSES, size=20):
    """One class from CODE_CLASSES as its own CodeBlock (text identical to the full listing)."""
    blocks = src.split("\n\n")
    body = next(b for b in blocks if f"class {name} " in b)
    return CodeBlock(body, size)


# ═════════════════════════════════════════════════════════════════════
# Code helpers: tokens inside a CodeBlock (monospace column math)
# ═════════════════════════════════════════════════════════════════════
def tok(cb: CodeBlock, line: int, needle: str, nth: int = 0) -> VGroup:
    """Glyphs of `needle` on `line` (whitespace-free glyph indexing)."""
    s = cb.src_lines[line]
    pos = -1
    for _ in range(nth + 1):
        pos = s.index(needle, pos + 1)
    start = sum(1 for ch in s[:pos] if not ch.isspace())
    n = sum(1 for ch in needle if not ch.isspace())
    return VGroup(*cb.lines[line][start:start + n])


def tok_box(cb, line, needle, color=HILITE, nth=0, opacity=0.22, buff=0.05):
    g = tok(cb, line, needle, nth)
    return SurroundingRectangle(g, buff=buff, corner_radius=0.05, stroke_color=color, stroke_width=2.5,
                                fill_color=color, fill_opacity=opacity)


def tok_underline(cb, line, needle, color, nth=0, width=5):
    g = tok(cb, line, needle, nth)
    y = cb.text.get_top()[1] - (line + 1) * cb.line_h + 0.02
    return Line([g.get_left()[0], y, 0], [g.get_right()[0], y, 0], stroke_color=color, stroke_width=width)


def hide_comments(cb: CodeBlock, lines):
    """Comment glyphs (from '//') on the given lines, made invisible; reveal with reveal()."""
    out = VGroup()
    for i in lines:
        s = cb.src_lines[i]
        if "//" in s:
            out.add(tok(cb, i, s[s.index("//"):].rstrip()))
    out.set_opacity(0)
    return out


def reveal(glyphs, color):
    return glyphs.animate.set_fill(color, opacity=1)


# ═════════════════════════════════════════════════════════════════════
# Illustrations
# ═════════════════════════════════════════════════════════════════════
class InstrumentIcon(VGroup):
    """Flat icons, ~1.3 units tall; `.kind`, `.color`."""

    def __init__(self, kind, **kw):
        super().__init__(**kw)
        self.kind, self.color = kind, CLS_COLOR[kind.capitalize()]
        col = self.color
        dark = "#1A2433"
        if kind in ("guitar", "violin"):
            violin = kind == "violin"
            lo = Ellipse(width=0.62 if violin else 0.86, height=0.62 if violin else 0.80)
            hi = Ellipse(width=0.48 if violin else 0.64, height=0.48 if violin else 0.60).shift(UP * (0.42 if violin else 0.52))
            for e in (lo, hi):
                e.set_fill(col, 1).set_stroke(WHITE, 1.5)
            hole = (Circle(radius=0.12).set_fill(dark, 1).set_stroke(width=0).shift(UP * 0.25) if not violin else
                    VGroup(Text("f", font_size=20, color=dark, slant=ITALIC).shift(LEFT * 0.12 + UP * 0.2),
                           Text("f", font_size=20, color=dark, slant=ITALIC).shift(RIGHT * 0.12 + UP * 0.2)))
            neck = Rectangle(width=0.12, height=0.95 if not violin else 0.7).set_fill("#5B4632", 1).set_stroke(width=0)
            neck.next_to(hi, UP, buff=-0.1)
            head = RoundedRectangle(width=0.22, height=0.24, corner_radius=0.05).set_fill(col, 1).set_stroke(WHITE, 1)
            head.next_to(neck, UP, buff=0)
            strings = VGroup(*[Line(neck.get_top() + RIGHT * dx, lo.get_center() + DOWN * 0.18 + RIGHT * dx,
                                    stroke_color="#E6E6E6", stroke_width=0.8) for dx in (-0.03, 0.03)])
            body = VGroup(lo, hi, hole, neck, head, strings)
            if violin:
                bow = Line(LEFT * 0.75 + DOWN * 0.15, RIGHT * 0.75 + UP * 0.55, stroke_color="#D8C8A8", stroke_width=3)
                body.add(bow)
            body.rotate(-25 * DEGREES)
            self.add(body)
        elif kind == "drum":
            shell = Rectangle(width=1.1, height=0.62).set_fill(col, 1).set_stroke(WHITE, 1.5)
            top = Ellipse(width=1.1, height=0.32).set_fill("#F3E9DC", 1).set_stroke(WHITE, 1.5).move_to(shell.get_top())
            bottom = Ellipse(width=1.1, height=0.32).set_fill(col, 1).set_stroke(WHITE, 1.5).move_to(shell.get_bottom())
            zig = VMobject(stroke_color=WHITE, stroke_width=1.5).set_points_as_corners(
                [shell.get_left() + RIGHT * (0.11 * k) + (UP * 0.22 if k % 2 else DOWN * 0.22) for k in range(11)])
            s1 = Line(UP * 0.85 + LEFT * 0.55, top.get_center() + RIGHT * 0.15, stroke_color="#E8D3B0", stroke_width=4)
            s2 = Line(UP * 0.85 + RIGHT * 0.55, top.get_center() + LEFT * 0.15, stroke_color="#E8D3B0", stroke_width=4)
            self.add(bottom, shell, zig, top, s1, s2)
        elif kind == "piano":
            body = RoundedRectangle(width=1.45, height=0.95, corner_radius=0.1).set_fill(col, 1).set_stroke(WHITE, 1.5)
            whites = VGroup(*[Rectangle(width=0.17, height=0.5).set_fill("#F7F7F7", 1).set_stroke("#333", 1)
                              for _ in range(7)]).arrange(RIGHT, buff=0).move_to(body.get_bottom() + UP * 0.33)
            blacks = VGroup(*[Rectangle(width=0.1, height=0.3).set_fill("#111", 1).set_stroke(width=0)
                              .move_to(whites[k].get_right() + UP * 0.1) for k in (0, 1, 3, 4, 5)])
            stand = RoundedRectangle(width=0.5, height=0.14, corner_radius=0.04).set_fill("#F3E9DC", 1).set_stroke(width=0)
            stand.move_to(body.get_top() + DOWN * 0.18)
            self.add(body, whites, blacks, stand)
        self.scale_to_fit_height(1.3)


def icon(kind, h=1.3):
    return InstrumentIcon(kind).scale_to_fit_height(h)


class ShippingBox(VGroup):
    """Kraft box with a light-blue label sticker (static type). Put the contents icon *behind* it."""

    def __init__(self, label="Instrument", width=2.8, height=1.8, **kw):
        super().__init__(**kw)
        self.front = Rectangle(width=width, height=height).set_fill(KRAFT, 1).set_stroke(KRAFT_DARK, 3)
        self.tape = Rectangle(width=0.32, height=height).set_fill("#D9B27C", 1).set_stroke(width=0)
        self.lid = Rectangle(width=width + 0.12, height=0.28).set_fill("#A67A4C", 1).set_stroke(KRAFT_DARK, 3)
        self.lid.next_to(self.front, UP, buff=0)
        self.hinge = self.lid.get_corner(DL)
        self.sticker = RoundedRectangle(width=width * 0.78, height=0.62, corner_radius=0.08)
        self.sticker.set_fill("#EAF2FF", 1).set_stroke(C_COMPILE, 4).move_to(self.front).shift(DOWN * 0.15)
        self.label = C(label, 24, "#16324F", weight=BOLD).move_to(self.sticker)
        if self.label.width > self.sticker.width - 0.3:
            self.label.scale_to_fit_width(self.sticker.width - 0.3)
        self.add(self.front, self.tape, self.lid, self.sticker, self.label)

    def open(self, run_time=0.8):
        """Lid lifts off and tilts aside (stays inside the box's own footprint)."""
        w = self.front.width
        return self.lid.animate(run_time=run_time).shift(UP * 0.45 + LEFT * w * 0.42).rotate(28 * DEGREES)

    def inside(self):
        return self.front.get_center() + DOWN * 0.1


class Console(VGroup):
    def __init__(self, width=3.4, height=2.6, title="output", **kw):
        super().__init__(**kw)
        self.panel = RoundedRectangle(width=width, height=height, corner_radius=0.15).set_fill(CODE_BG, 1)
        self.panel.set_stroke(CODE_STROKE, 2)
        self.title = T(title, 18, DIM).next_to(self.panel, UP, buff=0.1).align_to(self.panel, LEFT)
        self.rows = VGroup()
        self.add(self.panel, self.title)

    def line(self, text, color=FG, size=22):
        t = C(text, size, color)
        if len(self.rows):
            t.next_to(self.rows[-1], DOWN, buff=0.16).align_to(self.rows[0], LEFT)
        else:
            t.move_to(self.panel.get_corner(UL) + RIGHT * 0.3 + DOWN * 0.35, aligned_edge=UL)
        self.rows.add(t)
        self.add(t)
        return FadeIn(t, shift=RIGHT * 0.2)


def chip(text, color, size=20, mono=True, fill=0.18, pad=0.16):
    t = (C if mono else T)(text, size, color, weight=BOLD)
    r = RoundedRectangle(width=t.width + 2 * pad + 0.1, height=t.height + 2 * pad, corner_radius=0.12)
    r.set_fill(color, fill).set_stroke(color, 2.5)
    return VGroup(r, t.move_to(r))


def card(title, lines, color, width=4.6, size=20):
    head = T(title, size + 4, color, weight=BOLD)
    body = VGroup(*[T(l, size, FG) for l in lines]).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
    content = VGroup(head, body).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
    box = RoundedRectangle(width=max(width, content.width + 0.6), height=content.height + 0.55, corner_radius=0.15)
    box.set_fill(PANEL, 1).set_stroke(color, 2.5)
    content.move_to(box)
    return VGroup(box, content)


def check(color=OK, size=36):
    return C("✓", size, color, weight=BOLD)


def cross(color=WARN, size=36):
    return C("✗", size, color, weight=BOLD)


def caption(text, size=28, color=FG, t2c=None, **kw):
    return T(text, size, color, t2c=t2c or {}, **kw)


def badge(kind):
    """'javac' (compile time) or 'JVM' (run time) chip."""
    return chip("compiler", C_COMPILE, 20, mono=False) if kind == "compile" else chip("runtime", C_RUN, 20, mono=False)


class MethodTable(VGroup):
    """Header + slot rows: [(slot, method, impl_class)]."""

    def __init__(self, cls, rows, width=3.3, size=18, **kw):
        super().__init__(**kw)
        self.cls = cls
        color = CLS_COLOR[cls]
        self.header = VGroup(Rectangle(width=width, height=0.6).set_fill(color, 0.25).set_stroke(color, 2.5))
        self.header.add(C(cls, size + 2, color, weight=BOLD).move_to(self.header[0]))
        self.rows = VGroup()
        self.impls = []
        for k, (slot, method, impl) in enumerate(rows):
            box = Rectangle(width=width, height=0.56).set_fill(CODE_BG, 1).set_stroke(CODE_STROKE, 2)
            box.next_to(self.header if k == 0 else self.rows[-1], DOWN, buff=0)
            n = C(str(slot), size, HILITE, weight=BOLD).move_to(box.get_left() + RIGHT * 0.25)
            m = C(method, size, FG).next_to(n, RIGHT, buff=0.2)
            it = self._impl(impl, size).move_to(box.get_right() + LEFT * 0.12, aligned_edge=RIGHT)
            self.impls.append(it)
            self.rows.add(VGroup(box, n, m, it))
        self.size = size
        self.add(self.header, self.rows)

    def _impl(self, impl, size):
        if impl is None:
            return C("(abstract)", size - 3, DIM)
        owner = impl.split(".")[0]
        return C(impl, size - 3, CLS_COLOR[owner], weight=BOLD)

    def overwrite(self, k, impl):
        row = self.rows[k]
        new = self._impl(impl, self.size).move_to(row[0].get_right() + LEFT * 0.12, aligned_edge=RIGHT)
        flash = row[0].copy().set_fill(CLS_COLOR[impl.split(".")[0]], 0.35).set_stroke(width=0)
        old = self.impls[k]
        self.impls[k] = new
        row.remove(old)
        row.add(new)
        return AnimationGroup(FadeOut(old, shift=UP * 0.2), FadeIn(new, shift=UP * 0.2),
                              Succession(FadeIn(flash, run_time=0.25), FadeOut(flash, run_time=0.6)))

    def slot(self, k):
        return self.rows[k][0]


class HeapObject(VGroup):
    def __init__(self, cls, width=2.0, **kw):
        super().__init__(**kw)
        color = CLS_COLOR[cls]
        self.box = RoundedRectangle(width=width, height=1.0, corner_radius=0.12).set_fill(PANEL, 1).set_stroke(color, 2.5)
        self.head = Rectangle(width=width - 0.3, height=0.36).set_fill(CODE_BG, 1).set_stroke(CODE_STROKE, 1.5)
        self.head.move_to(self.box.get_top() + DOWN * 0.3)
        self.ptr = Dot(radius=0.07, color=HILITE).move_to(self.head.get_right() + LEFT * 0.2)
        hl = C("class", 15, DIM).next_to(self.head.get_left(), RIGHT, buff=0.12)
        self.name = T(f"a {cls}", 18, color, weight=BOLD).move_to(self.box.get_bottom() + UP * 0.28)
        self.add(self.box, self.head, hl, self.ptr, self.name)


def arrow(a, b, color=GREY_B, width=3, buff=0.1, tip=0.18):
    return Arrow(a, b, buff=buff, stroke_width=width, color=color, tip_length=tip, max_tip_length_to_length_ratio=0.3)


def flash_arrow(arr, color=HILITE):
    f = arr.copy().set_stroke(color, width=7)
    return ShowPassingFlash(f, time_width=0.7, run_time=0.7)


def pulse(mob, color=HILITE, scale=1.12):
    return Indicate(mob, color=None, scale_factor=scale) if color is None else Indicate(mob, scale_factor=scale, color=color)


CODE_PERFORM = '''void perform(Instrument i) {
    i.play();
}'''


def leader():
    """Band-leader stick figure with a baton."""
    head = Circle(radius=0.22).set_fill(FG, 1).set_stroke(width=0)
    body = Line(ORIGIN, DOWN * 0.8, stroke_color=FG, stroke_width=5).next_to(head, DOWN, buff=0.02)
    arms = VGroup(Line(body.get_top() + DOWN * 0.2, body.get_top() + DOWN * 0.2 + LEFT * 0.4 + DOWN * 0.3),
                  Line(body.get_top() + DOWN * 0.2, body.get_top() + DOWN * 0.2 + RIGHT * 0.45 + UP * 0.15))
    arms.set_stroke(FG, 5)
    legs = VGroup(Line(body.get_bottom(), body.get_bottom() + LEFT * 0.3 + DOWN * 0.5),
                  Line(body.get_bottom(), body.get_bottom() + RIGHT * 0.3 + DOWN * 0.5)).set_stroke(FG, 5)
    baton = Line(arms[1].get_end(), arms[1].get_end() + RIGHT * 0.35 + UP * 0.3, stroke_color=HILITE, stroke_width=3)
    return VGroup(head, body, arms, legs, baton)


def bubble(text, size=22, color=FG):
    t = T(text, size, "#16324F", weight=BOLD)
    r = RoundedRectangle(width=t.width + 0.5, height=t.height + 0.4, corner_radius=0.18).set_fill("#EAF2FF", 1)
    r.set_stroke(width=0)
    tail = Polygon(r.get_bottom() + LEFT * 0.35, r.get_bottom() + LEFT * 0.05, r.get_bottom() + LEFT * 0.5 + DOWN * 0.3)
    tail.set_fill("#EAF2FF", 1).set_stroke(width=0)
    return VGroup(r, tail, t.move_to(r))


def play_anim(ic, run_time=0.8):
    return Wiggle(ic, scale_value=1.15, rotation_angle=0.05 * TAU, run_time=run_time)


SOUND = {"guitar": "strum!", "drum": "boom!", "piano": "plink!", "violin": "vibrato!"}


# ═════════════════════════════════════════════════════════════════════
# Scene 1 — Hook: one line, three behaviors
# ═════════════════════════════════════════════════════════════════════
class S1Hook(VoiceScene):
    def construct(self):
        kinds = ["guitar", "drum", "piano"]
        icons = VGroup(*[icon(k) for k in kinds]).arrange(RIGHT, buff=1.4).move_to(LEFT * 2.4 + UP * 2.3)
        console = Console(3.4, 1.9).move_to(RIGHT * 4.7 + UP * 2.2)
        code = CodeBlock(CODE_BAND, 20).move_to(DOWN * 1.2)

        with self.voice("s1_a") as v:
            self.play(LaggedStart(*[FadeIn(i, scale=0.6) for i in icons], lag_ratio=0.35), run_time=1.6)
            self.wait_until(v, 0.55)
            self.play(FadeIn(code.bg), LaggedStart(*[FadeIn(l, shift=RIGHT * 0.2) for l in code.lines],
                                                    lag_ratio=0.3), run_time=1.6)
            self.add(code)

        with self.voice("s1_b") as v:
            loop_hl = code.line_box(1, opacity=0.15)
            self.play(FadeIn(loop_hl), FadeIn(console), run_time=0.6)
            hl = code.line_box(2, opacity=0.25)
            cursor = Triangle().scale(0.13).rotate(PI).set_fill(HILITE, 1).set_stroke(width=0)
            cursor.next_to(icons[0], UP, buff=0.15)
            self.play(FadeOut(loop_hl), FadeIn(hl), FadeIn(cursor), run_time=0.4)
            for k, frac in enumerate([0.42, 0.64, 0.84]):
                self.wait_until(v, frac)
                self.play(cursor.animate.next_to(icons[k], UP, buff=0.15), Indicate(hl, color=HILITE, scale_factor=1.02),
                          run_time=0.35)
                self.play(play_anim(icons[k]), console.line(SOUND[kinds[k]], icons[k].color), run_time=0.8)

        with self.voice("s1_c") as v:
            big = C("i.play();", 48, FG, weight=BOLD).move_to(UP * 0.1)
            src = tok(code, 2, "i.play();").copy()
            self.play(FadeOut(VGroup(code, hl, console, cursor)), ReplacementTransform(src, big), run_time=1.2)
            self.wait_until(v, 0.35)
            br = Brace(big, DOWN, color=DIM)
            br_t = T("one call site · one instruction", 24, DIM).next_to(br, DOWN, buff=0.15)
            self.play(GrowFromCenter(br), FadeIn(br_t, shift=UP * 0.1))
            self.wait_until(v, 0.72)
            chips = VGroup(*[chip(f"{k.capitalize()}.play()", icons[i].color, 22) for i, k in enumerate(kinds)])
            chips.arrange(RIGHT, buff=1.2).move_to(DOWN * 2.9)
            arrows = VGroup(*[arrow(br_t.get_bottom(), c.get_top(), HILITE, 4) for c in chips])
            self.play(LaggedStart(*[AnimationGroup(GrowArrow(a), FadeIn(c, shift=DOWN * 0.2))
                                    for a, c in zip(arrows, chips)], lag_ratio=0.3), run_time=1.4)

        with self.voice("s1_d") as v:
            q = T("Who decides which play() runs?", 32, HILITE, weight=BOLD, t2f={"play()": FONT_CODE})
            q.move_to(UP * 1.1)
            self.play(FadeOut(br_t), FadeOut(br), big.animate.shift(DOWN * 0.3), FadeIn(q, shift=DOWN * 0.2))
            self.wait_until(v, 0.62)
            self.play(FadeOut(VGroup(icons, big, q, chips, arrows)), run_time=0.8)
            title = title_card("Dynamic Dispatch")
            title.add(T("The compiler reads the label. The runtime opens the box.", 24, DIM,
                        t2c={"label.": C_COMPILE, "box.": C_RUN}))
            title.arrange(DOWN, buff=0.3)
            self.play(Write(title[0]), run_time=1.3)
            self.play(FadeIn(title[1], shift=UP * 0.2))
        self.wait(0.8)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 2 — Static type (label) vs dynamic type (contents)
# ═════════════════════════════════════════════════════════════════════
class S2Label(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_LABEL, 24).move_to(UP * 2.55)
        box = ShippingBox().move_to(DOWN * 1.05)
        guitar = icon("guitar", 1.25)

        with self.voice("s2_a") as v:
            self.play(FadeIn(code.bg), FadeIn(code.lines[0], shift=RIGHT * 0.2), run_time=1.0)
            self.wait_until(v, 0.6)
            u1 = tok_underline(code, 0, "Instrument", C_COMPILE)
            u2 = tok_underline(code, 0, "new Guitar()", C_RUN)
            self.play(Create(u1), tok(code, 0, "Instrument").animate.set_color(C_COMPILE), run_time=0.6)
            self.play(Create(u2), tok(code, 0, "Guitar").animate.set_color(C_RUN), run_time=0.6)

        with self.voice("s2_b") as v:
            lbl_src = tok(code, 0, "Instrument").copy()
            self.play(FadeIn(VGroup(box.front, box.tape, box.lid, box.sticker), shift=UP * 0.2), run_time=0.8)
            self.play(ReplacementTransform(lbl_src, box.label), run_time=0.9)
            self.add(box)
            self.wait_until(v, 0.55)
            g_src = tok(code, 0, "new Guitar()").copy()
            guitar.move_to(box.get_top() + UP * 1.0)
            self.play(ReplacementTransform(g_src, guitar), run_time=0.9)
            self.remove(guitar)
            self.bring_to_back(guitar)
            self.play(guitar.animate.move_to(box.inside()), run_time=0.9, rate_func=rush_into)

        with self.voice("s2_c") as v:
            st = card("Static type", ["declared type of the variable", "known at compile time", "= the label"],
                      C_COMPILE, width=3.9).move_to(LEFT * 4.95 + DOWN * 1.0)
            dy = card("Dynamic type", ["class of the actual object", "known only at run time", "= the contents"],
                      C_RUN, width=3.9).move_to(RIGHT * 4.95 + DOWN * 1.0)
            a1 = arrow(st.get_right(), box.sticker.get_left(), C_COMPILE)
            peek = icon("guitar", 0.55).set_opacity(0.5).move_to(box.front.get_right() + LEFT * 0.45 + UP * 0.45)
            a2 = arrow(dy.get_left(), box.front.get_right() + LEFT * 0.05, C_RUN)
            self.play(FadeIn(st, shift=RIGHT * 0.3), GrowArrow(a1))
            self.wait_until(v, 0.52)
            self.play(FadeIn(dy, shift=LEFT * 0.3), GrowArrow(a2), FadeIn(peek))

        with self.voice("s2_d") as v:
            self.play(FadeIn(code.lines[1], shift=RIGHT * 0.2))
            comp = badge("compile").move_to(LEFT * 2.6 + UP * 0.65)
            ring = SurroundingRectangle(box.sticker, buff=0.12, corner_radius=0.12, stroke_color=C_COMPILE, stroke_width=5)
            self.wait_until(v, 0.25)
            self.play(FadeIn(comp, shift=RIGHT * 0.2), Create(ring))
            self.wait_until(v, 0.7)
            ok1 = check(OK, 40).move_to([code.bg.get_right()[0] + 0.4, code.lines[1].get_center()[1], 0])
            self.play(FadeIn(ok1, scale=1.5))

        with self.voice("s2_e") as v:
            self.play(FadeIn(code.lines[2], shift=RIGHT * 0.2))
            u3 = tok_underline(code, 2, "strum()", WARN, nth=0)
            self.play(Create(u3))
            self.wait_until(v, 0.45)
            self.play(Indicate(VGroup(box.sticker, box.label), color=C_COMPILE, scale_factor=1.08))
            self.wait_until(v, 0.75)
            no = cross(WARN, 40).move_to([code.bg.get_right()[0] + 0.4, code.lines[2].get_center()[1], 0])
            self.play(FadeIn(no, scale=1.5))

        with self.voice("s2_f") as v:
            run = badge("run").move_to(RIGHT * 2.6 + UP * 0.65)
            self.play(FadeOut(ring), comp.animate.set_opacity(0.35), FadeIn(run, shift=LEFT * 0.2),
                      Indicate(code.lines[1], color=C_RUN, scale_factor=1.03))
            self.wait_until(v, 0.25)
            self.play(box.open(), FadeOut(peek))
            self.play(guitar.animate.move_to(box.front.get_top() + UP * 0.95), run_time=0.8)
            out = chip("Guitar.play()  →  strum!", C_GUITAR, 20).next_to(guitar, RIGHT, buff=0.35)
            self.play(play_anim(guitar), FadeIn(out, shift=RIGHT * 0.2), FadeOut(run), FadeOut(comp))
            self.wait_until(v, 0.72)
            cp = T("The compiler reads the label. The runtime opens the box.", 30, FG, weight=BOLD,
                   t2c={"label.": C_COMPILE, "box.": C_RUN}).move_to(DOWN * 3.35)
            self.play(Write(cp), run_time=1.5)
        self.wait(0.6)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 3 — The obvious way: ask what it is (instanceof chain)
# ═════════════════════════════════════════════════════════════════════
class S3Instanceof(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_NAIVE, 22).move_to(UP * 1.75 + LEFT * 1.0)
        boss = leader().scale(1.1).move_to(LEFT * 5.6 + DOWN * 2.2)
        kinds = ["guitar", "drum", "piano"]
        icons = VGroup(*[icon(k, 1.15) for k in kinds]).arrange(RIGHT, buff=1.1).move_to(LEFT * 0.9 + DOWN * 2.3)

        with self.voice("s3_a") as v:
            self.play(FadeIn(boss, shift=UP * 0.2), LaggedStart(*[FadeIn(i, scale=0.7) for i in icons], lag_ratio=0.2))
            self.wait_until(v, 0.55)
            self.play(FadeIn(code, shift=UP * 0.2), run_time=1.0)

        with self.voice("s3_b") as v:
            boxes = []
            for k, frac in enumerate([0.02, 0.15, 0.3]):
                self.wait_until(v, frac)
                b = code.line_box(k + 1, color=icons[k].color, opacity=0.25)
                boxes.append(b)
                self.play(FadeIn(b), play_anim(icons[k], 0.7), run_time=0.7)
            self.wait_until(v, 0.5)
            bub = bubble("What do you play?").next_to(boss, UP, buff=0.15).shift(RIGHT * 0.9)
            self.play(FadeIn(bub, shift=UP * 0.2))
            for k in range(3):
                self.play(Indicate(icons[k], color=None, scale_factor=1.12), run_time=0.45)

        with self.voice("s3_c") as v:
            self.wait_until(v, 0.2)
            vio = icon("violin", 1.15).move_to(RIGHT * 6.5 + DOWN * 2.3)
            self.play(FadeIn(vio, shift=LEFT * 1.0), FadeOut(bub), run_time=0.9)
            self.wait_until(v, 0.6)
            new = CodeBlock(CODE_NAIVE_V2, 22).align_to(code, UP).align_to(code, LEFT)
            anim, flashes = morph_code(code, new, {0: 0, 1: 1, 2: 2, 3: 3, 4: 5})
            self.play(anim, *[FadeOut(b) for b in boxes])
            self.remove(code, code.bg, code.text, *code.lines)
            self.add(new, flashes)
            code = new

        with self.voice("s3_d") as v:
            self.play(FadeOut(VGroup(boss, icons, flashes)),
                      code.animate.scale(0.62).to_corner(UL, buff=0.35),
                      vio.animate.move_to(LEFT * 4.9 + DOWN * 0.6), run_time=1.0)
            names = ["perform()", "tuneAll()", "price()", "pack()"]
            methods = VGroup(*[chip(n, FG, 22, fill=0.08) for n in names]).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
            methods.move_to(RIGHT * 0.4 + DOWN * 0.6)
            links = VGroup(*[arrow(vio.get_right() + RIGHT * 0.1, m.get_left(), C_VIOLIN, 3) for m in methods])
            self.wait_until(v, 0.12)
            self.play(LaggedStart(*[AnimationGroup(GrowArrow(a), FadeIn(m, shift=RIGHT * 0.2))
                                    for a, m in zip(links, methods)], lag_ratio=0.25), run_time=1.6)
            tags = VGroup(*[chip("+ instanceof Violin", WARN, 18) .next_to(m, RIGHT, buff=0.4) for m in methods])
            self.wait_until(v, 0.42)
            self.play(LaggedStart(*[FadeIn(t, shift=LEFT * 0.2) for t in tags[:3]], lag_ratio=0.35), run_time=1.3)
            miss = VGroup(DashedVMobject(tags[3][0].copy().set_fill(opacity=0).set_stroke(DIM, 2), num_dashes=30),
                          T("missing", 18, DIM).move_to(tags[3]))
            self.wait_until(v, 0.72)
            silent = T("violin silently does nothing", 20, WARN).next_to(vio, DOWN, buff=0.3)
            self.play(FadeIn(miss), links[3].animate.set_color(DIM), vio.animate.set_opacity(0.3), FadeIn(silent))

        with self.voice("s3_e") as v:
            cap = T("Asking “what are you?” spreads one type’s knowledge across every method.", 26, FG,
                    t2c={"“what are you?”": HILITE}).move_to(DOWN * 3.45)
            self.play(FadeIn(cap, shift=UP * 0.2), LaggedStart(*[Indicate(t, color=WARN, scale_factor=1.06)
                                                                 for t in tags[:3]], lag_ratio=0.2))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 4 — Tell, don't ask: each class brings its own play()
# ═════════════════════════════════════════════════════════════════════
class S4TellDontAsk(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_NAIVE, 22).move_to(UP * 2.4)
        kinds = ["guitar", "drum", "piano"]
        blocks = VGroup(*[class_block(k.capitalize(), size=18) for k in kinds])
        blocks.arrange(DOWN, buff=0.18, aligned_edge=LEFT).move_to(DOWN * 1.55 + RIGHT * 0.6)
        icons = VGroup(*[icon(k, 0.85).next_to(b, LEFT, buff=0.4) for k, b in zip(kinds, blocks)])
        branch = ["g.strum();", "d.hit();", "p.press();"]

        with self.voice("s4_a") as v:
            self.play(FadeIn(code, shift=DOWN * 0.2))
            self.wait_until(v, 0.5)
            ask = T("ask", 26, WARN, weight=BOLD)
            tell = T("tell", 26, OK, weight=BOLD)
            arrowed = VGroup(ask, T("→", 26, FG), tell).arrange(RIGHT, buff=0.25).next_to(code, DOWN, buff=0.25)
            self.play(FadeIn(arrowed, shift=UP * 0.15))

        with self.voice("s4_b") as v:
            self.play(FadeOut(arrowed), run_time=0.4)
            for k, frac in enumerate([0.08, 0.36, 0.62]):
                self.wait_until(v, frac)
                b = blocks[k]
                play_idx = b.find("void play()")[0]
                src = tok(code, k + 1, branch[k]).copy()
                others = [l for i, l in enumerate(b.lines) if i != play_idx]
                flash = b.line_box(play_idx, color=icons[k].color, opacity=0.3)
                self.play(FadeIn(b.bg), *[FadeIn(l) for l in others], FadeIn(icons[k], scale=0.7),
                          tok(code, k + 1, branch[k]).animate.set_opacity(0.3), run_time=0.6)
                self.play(ReplacementTransform(src, b.lines[play_idx]), FadeIn(flash), run_time=0.9)
                self.add(b)
                self.play(FadeOut(flash), play_anim(icons[k], 0.6), run_time=0.6)

        with self.voice("s4_c") as v:
            new = CodeBlock(CODE_PERFORM, 22).move_to(code).align_to(code, UP)
            self.play(*[FadeOut(code.lines[i]) for i in (1, 2, 3)],
                      Transform(code.bg, new.bg), Transform(code.lines[0], new.lines[0]),
                      Transform(code.lines[4], new.lines[2]), FadeIn(new.lines[1], shift=RIGHT * 0.3), run_time=1.2)
            self.remove(code, code.bg, code.text, *code.lines)
            self.add(new)
            fl = new.line_box(1, color=HILITE, opacity=0.25)
            self.play(FadeIn(fl))
            self.wait_until(v, 0.5)
            counts = VGroup(*[T(n, 34, HILITE, weight=BOLD) for n in ["1", "2", "3", "4"]])
            counts.arrange(RIGHT, buff=0.5).next_to(new, RIGHT, buff=0.6)
            for c in counts:
                self.play(FadeIn(c, scale=1.6), run_time=0.3)
            self.play(*[play_anim(i, 0.9) for i in icons])

        with self.voice("s4_d") as v:
            self.play(FadeOut(VGroup(new, fl, counts, blocks, icons)), run_time=0.8)
            head = T("Dynamic dispatch", 44, HILITE, weight=BOLD)
            body = T("The method that runs is chosen by the object’s class,\nnot by the variable’s type.", 30, FG,
                     t2c={"object’s class": C_RUN, "variable’s type": C_COMPILE}, line_spacing=1.1)
            g = VGroup(head, body).arrange(DOWN, buff=0.5)
            self.play(Write(head), run_time=1.0)
            self.play(FadeIn(body, shift=UP * 0.2))
        self.wait(0.8)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 5 — Under the hood: one method table per class
# ═════════════════════════════════════════════════════════════════════
class S5MethodTables(VoiceScene):
    def construct(self):
        heading = T("Inside the JVM", 34, FG, weight=BOLD).to_edge(UP, buff=0.4)
        xs = [-5.25, -1.75, 1.75, 5.25]
        y_top = 1.15

        def table(cls, impls):
            t = MethodTable(cls, [(0, "tune", impls[0]), (1, "play", impls[1])], width=3.4, size=19)
            return t.move_to([xs[["Instrument", "Guitar", "Drum", "Piano"].index(cls)], 0, 0]).align_to(
                [0, y_top, 0], UP)

        with self.voice("s5_a") as v:
            self.play(Write(heading), run_time=1.0)
            self.wait_until(v, 0.55)
            gear = VGroup(*[icon(k, 0.8) for k in ("guitar", "drum", "piano")]).arrange(RIGHT, buff=0.6)
            self.play(FadeIn(gear, scale=0.7), run_time=0.6)
            self.play(FadeOut(gear, scale=0.7), run_time=0.5)

        with self.voice("s5_b") as v:
            src = C("i.play()", 26, FG, weight=BOLD).move_to(LEFT * 5.6 + UP * 2.45)
            bc = CodeBlock(CODE_BYTECODE, 22).move_to(RIGHT * 0.1 + UP * 2.45)
            a = arrow(src.get_right(), bc.get_left(), DIM)
            jl = T("javac", 18, C_COMPILE).next_to(a, UP, buff=0.05)
            self.play(FadeOut(heading), FadeIn(src))
            self.play(GrowArrow(a), FadeIn(jl), FadeIn(bc, shift=RIGHT * 0.2))
            self.wait_until(v, 0.42)
            u = tok_underline(bc, 1, "Instrument.play", C_COMPILE)
            note = T("named from the label", 20, C_COMPILE).next_to(bc, RIGHT, buff=0.3)
            self.play(Create(u), tok(bc, 1, "Instrument.play").animate.set_color(C_COMPILE), FadeIn(note))

        with self.voice("s5_c") as v:
            t_inst = table("Instrument", ["Instrument.tune", None])
            self.wait_until(v, 0.15)
            self.play(FadeIn(t_inst.header, shift=DOWN * 0.2))
            self.wait_until(v, 0.6)
            self.play(FadeIn(t_inst.rows[0], shift=RIGHT * 0.2))
            self.wait_until(v, 0.85)
            self.play(FadeIn(t_inst.rows[1], shift=RIGHT * 0.2))
            self.add(t_inst)

        tables = {"Instrument": t_inst}
        with self.voice("s5_d") as v:
            t_g = table("Guitar", ["Instrument.tune", None])
            self.play(TransformFromCopy(t_inst, t_g), run_time=1.0)
            self.wait_until(v, 0.18)
            self.play(Indicate(t_g.impls[0], color=C_BASE, scale_factor=1.15))
            self.wait_until(v, 0.4)
            self.play(t_g.overwrite(1, "Guitar.play"))
            tables["Guitar"] = t_g
            self.wait_until(v, 0.6)
            t_d = table("Drum", ["Instrument.tune", None])
            self.play(TransformFromCopy(t_inst, t_d), run_time=0.8)
            self.play(t_d.overwrite(1, "Drum.play"))
            tables["Drum"] = t_d
            self.wait_until(v, 0.8)
            t_p = table("Piano", ["Instrument.tune", None])
            self.play(TransformFromCopy(t_inst, t_p), run_time=0.8)
            self.play(t_p.overwrite(0, "Piano.tune"), t_p.overwrite(1, "Piano.play"))
            tables["Piano"] = t_p

        # stack variable + heap object (one object slot; the loop swaps which object i points to)
        var = VGroup(Rectangle(width=1.7, height=0.85).set_fill(CODE_BG, 1).set_stroke(C_COMPILE, 2.5))
        var.add(C("i", 30, FG, weight=BOLD).move_to(var[0]))
        var.move_to([xs[0], -1.95, 0])
        var_t = T("label: Instrument", 20, C_COMPILE).next_to(var, DOWN, buff=0.12)
        obj_x = xs[1] - 0.0
        step = T("", 22)

        def show_step(text):
            new = T(text, 26, HILITE).move_to(DOWN * 3.5)
            return new

        with self.voice("s5_e") as v:
            obj = HeapObject("Guitar").scale(1.25).move_to([obj_x, -1.95, 0])
            to_obj = arrow(var.get_right(), obj.get_left(), FG, 3)
            ptr = arrow(obj.ptr.get_center(), t_g.get_bottom() + DOWN * 0.02, HILITE, 3, buff=0.05)
            self.play(FadeIn(var), FadeIn(var_t), FadeIn(obj), run_time=0.8)
            self.play(GrowArrow(ptr), Flash(obj.ptr, color=HILITE), run_time=0.7)
            self.wait_until(v, 0.4)
            step = show_step("1  follow i to the object")
            self.play(GrowArrow(to_obj), FadeIn(step), run_time=0.7)
            self.wait_until(v, 0.6)
            s2 = show_step("2  follow the object’s class pointer")
            self.play(flash_arrow(ptr), Indicate(t_g.header, color=HILITE, scale_factor=1.05), FadeTransform(step, s2))
            step = s2
            self.wait_until(v, 0.8)
            s3 = show_step("3  take slot 1   ·   4  jump")
            slot = SurroundingRectangle(t_g.slot(1), buff=0.03, stroke_color=HILITE, stroke_width=5)
            self.play(Create(slot), FadeTransform(step, s3))
            step = s3
            out = C(SOUND["guitar"], 26, C_GUITAR, weight=BOLD).next_to(obj, RIGHT, buff=0.4)
            self.play(Indicate(t_g.impls[1], color=HILITE, scale_factor=1.2), FadeIn(out, shift=DOWN * 0.15))

        with self.voice("s5_f") as v:
            self.play(FadeOut(step), FadeOut(var_t), run_time=0.4)
            for cls, frac in [("Drum", 0.25), ("Piano", 0.55)]:
                self.wait_until(v, frac)
                new_obj = HeapObject(cls).scale(1.25).move_to(obj)
                t = tables[cls]
                new_ptr = arrow(new_obj.ptr.get_center(), t.get_bottom() + DOWN * 0.02, HILITE, 3, buff=0.05)
                new_slot = SurroundingRectangle(t.slot(1), buff=0.03, stroke_color=HILITE, stroke_width=5)
                new_out = C(SOUND[cls.lower()], 26, CLS_COLOR[cls], weight=BOLD).move_to(out)
                self.play(FadeTransform(obj, new_obj), FadeOut(ptr), FadeOut(slot), FadeOut(out), run_time=0.5)
                self.play(GrowArrow(new_ptr), run_time=0.5)
                self.play(Create(new_slot), Indicate(t.impls[1], color=HILITE, scale_factor=1.2),
                          FadeIn(new_out, shift=DOWN * 0.15), run_time=0.7)
                obj, ptr, slot, out = new_obj, new_ptr, new_slot, new_out
            self.wait_until(v, 0.8)
            col = VGroup(*[SurroundingRectangle(tables[c].slot(1), buff=0.03, stroke_color=HILITE, stroke_width=3)
                           for c in ("Guitar", "Drum")])
            self.play(Create(col), run_time=0.5)

        with self.voice("s5_g") as v:
            self.play(FadeOut(VGroup(var, obj, ptr, to_obj, out)), FadeOut(col), FadeOut(slot), run_time=0.6)
            left = card("The compiler picks the slot", ["from the label (static type)", "slot 1 = play()"],
                        C_COMPILE, width=5.4).move_to(LEFT * 3.4 + DOWN * 2.3)
            right = card("The object picks the table", ["from its class (dynamic type)", "Guitar, Drum or Piano"],
                         C_RUN, width=5.4).move_to(RIGHT * 3.4 + DOWN * 2.3)
            rows = VGroup(*[SurroundingRectangle(t.slot(1), buff=0.03, stroke_color=C_COMPILE, stroke_width=3)
                            for t in tables.values()])
            self.play(FadeIn(left, shift=UP * 0.2), Create(rows))
            self.wait_until(v, 0.55)
            heads = VGroup(*[SurroundingRectangle(tables[c].header, buff=0.03, stroke_color=C_RUN, stroke_width=3)
                             for c in ("Guitar", "Drum", "Piano")])
            self.play(FadeIn(right, shift=UP * 0.2), Create(heads))
        self.wait(0.6)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 6 — Old code calls new code (Violin, println -> toString)
# ═════════════════════════════════════════════════════════════════════
class S6OldCallsNew(VoiceScene):
    def construct(self):
        vcode = CodeBlock(CODE_VIOLIN, 22).move_to(UP * 2.75 + LEFT * 1.2)
        vio = icon("violin", 1.2).next_to(vcode, RIGHT, buff=0.7)

        with self.voice("s6_a") as v:
            self.wait_until(v, 0.35)
            self.play(FadeIn(vio, shift=LEFT * 0.5))
            self.play(FadeIn(vcode, shift=UP * 0.2))
            self.play(Indicate(vcode.lines[1], color=C_VIOLIN, scale_factor=1.03))

        kinds = ["guitar", "drum", "piano", "violin"]
        band = CodeBlock(CODE_BAND, 20).move_to(UP * 0.55)
        lock = chip("unchanged · not recompiled", DIM, 16, mono=False, fill=0.1).next_to(band, DOWN, buff=0.15)
        lock.align_to(band, LEFT)
        icons = VGroup(*[icon(k, 1.0) for k in kinds[:3]]).arrange(RIGHT, buff=0.7).move_to(LEFT * 3.6 + DOWN * 2.3)
        console = Console(3.2, 2.3).move_to(RIGHT * 4.7 + DOWN * 2.35)

        with self.voice("s6_b") as v:
            self.play(FadeIn(band, shift=UP * 0.2), FadeIn(icons), run_time=0.8)
            self.wait_until(v, 0.22)
            self.play(FadeIn(lock, shift=UP * 0.1))
            self.play(vio.animate.scale(1.0 / 1.2).next_to(icons, RIGHT, buff=0.7), FadeIn(console), run_time=1.0)
            icons.add(vio)
            hl = band.line_box(2, opacity=0.25)
            self.add(hl)
            self.wait_until(v, 0.55)
            for k in range(4):
                self.play(play_anim(icons[k], 0.5), console.line(SOUND[kinds[k]], icons[k].color, 20),
                          Indicate(hl, color=HILITE, scale_factor=1.02), run_time=0.55)

        with self.voice("s6_c") as v:
            self.play(FadeOut(VGroup(vcode, band, lock, icons, console, hl)), run_time=0.7)
            ts = CodeBlock(CODE_TOSTRING, 22).move_to(UP * 1.55 + LEFT * 1.6)
            gtr = icon("guitar", 1.1).move_to(RIGHT * 5.3 + UP * 2.6)
            self.play(FadeIn(ts, shift=UP * 0.2), FadeIn(gtr))
            self.wait_until(v, 0.35)
            self.play(FadeIn(ts.line_box(3, j=4, color=C_GUITAR, opacity=0.2)))
            self.wait_until(v, 0.7)
            out = chip("Guitar", C_GUITAR, 26).move_to(RIGHT * 5.3 + UP * 1.1)
            pl = ts.line_box(7, opacity=0.2)
            self.play(FadeIn(pl), FadeIn(out, shift=DOWN * 0.2))

        with self.voice("s6_d") as v:
            frames = [("PrintStream.println(Object x)", DIM), ("String.valueOf(x)", DIM), ("x.toString()", DIM),
                      ("Guitar.toString()", C_GUITAR)]
            chain = VGroup(*[chip(t, c, 17, fill=0.12) for t, c in frames]).arrange(RIGHT, buff=0.55)
            if chain.width > 13.4:
                chain.scale_to_fit_width(13.4)
            chain.move_to(DOWN * 1.35)
            arrs = VGroup(*[arrow(chain[k].get_right(), chain[k + 1].get_left(), DIM if k < 2 else HILITE, 3, buff=0.06)
                            for k in range(3)])
            for k in range(3):
                frac = [0.0, 0.12, 0.24][k]
                self.wait_until(v, frac)
                self.play(FadeIn(chain[k], shift=RIGHT * 0.2), *( [GrowArrow(arrs[k - 1])] if k else []), run_time=0.5)
            jdk = Brace(chain[:3], DOWN, buff=0.12, color=DIM)
            jdk_t = T("JDK code (java.base), written years ago", 18, DIM).next_to(jdk, DOWN, buff=0.1)
            self.wait_until(v, 0.42)
            self.play(GrowFromCenter(jdk), FadeIn(jdk_t))
            self.wait_until(v, 0.72)
            self.play(GrowArrow(arrs[2]), FadeIn(chain[3], shift=RIGHT * 0.2))
            yours = T("your code", 18, C_GUITAR, weight=BOLD).next_to(chain[3], DOWN, buff=0.22)
            self.play(flash_arrow(arrs[2]), FadeIn(yours), Indicate(chain[3], color=HILITE, scale_factor=1.08))

        with self.voice("s6_e") as v:
            cap = T("Add new types. Old callers don’t change.", 32, FG, weight=BOLD,
                    t2c={"new types.": C_RUN, "Old callers": C_BASE}).move_to(DOWN * 3.45)
            self.play(Write(cap), run_time=1.3)
        self.wait(0.6)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 7 — What is NOT dispatched (fields, statics, ...)
# ═════════════════════════════════════════════════════════════════════
class S7NotDispatched(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_NOT_DISPATCHED, 20).move_to(LEFT * 2.55 + UP * 0.45)
        comments = hide_comments(code, [11, 12])
        box = ShippingBox(width=2.5, height=1.6).move_to(RIGHT * 4.6 + DOWN * 0.6)
        gtr = icon("guitar", 1.1).move_to(box.inside())

        with self.voice("s7_a") as v:
            heading = T("A classic trap", 30, WARN, weight=BOLD).to_edge(UP, buff=0.35).shift(RIGHT * 4.0)
            self.play(FadeIn(heading, shift=DOWN * 0.2))
            self.play(FadeIn(code.bg), *[FadeIn(l) for l in code.lines], run_time=1.0)
            self.add(code)

        with self.voice("s7_b") as v:
            b1 = VGroup(code.line_box(1, color=C_BASE, opacity=0.2), code.line_box(6, color=C_GUITAR, opacity=0.2))
            self.play(FadeIn(b1))
            self.wait_until(v, 0.3)
            b2 = VGroup(code.line_box(2, color=C_BASE, opacity=0.2), code.line_box(7, color=C_GUITAR, opacity=0.2))
            self.play(FadeIn(b2))
            self.wait_until(v, 0.55)
            self.add(gtr)
            self.play(FadeIn(box, shift=LEFT * 0.3), FadeOut(b1), FadeOut(b2))
            self.play(box.open(0.6))
            self.play(gtr.animate.shift(UP * 1.25), run_time=0.7)
            b3 = code.line_box(10, j=12, opacity=0.15)
            self.play(FadeIn(b3))

        with self.voice("s7_c") as v:
            guesses = VGroup(chip("guitar?", C_GUITAR, 18, fill=0.1), chip("strings?", C_GUITAR, 18, fill=0.1))
            for gch, ln in zip(guesses, (11, 12)):
                gch.move_to([code.bg.get_right()[0] - 1.0, code.lines[ln].get_center()[1], 0])
            self.play(FadeIn(guesses, shift=LEFT * 0.2))
            self.wait_until(v, 0.45)
            to_label = VGroup(*[arrow(code.bg.get_right() + UP * (code.lines[ln].get_center()[1] - code.bg.get_right()[1]),
                                      box.sticker.get_left(), C_COMPILE, 3) for ln in (11, 12)])
            self.play(FadeOut(guesses), reveal(comments, C_COMPILE))
            self.play(LaggedStart(*[GrowArrow(a) for a in to_label], lag_ratio=0.3),
                      Indicate(VGroup(box.sticker, box.label), color=C_COMPILE, scale_factor=1.08))

        with self.voice("s7_d") as v:
            self.play(FadeOut(VGroup(code, comments, b3, to_label, box, gtr, heading)), run_time=0.7)
            left = card("Opens the box (run time)", ["overridable instance methods"], C_RUN, width=5.6)
            right = card("Reads the label (compile time)",
                         ["fields", "static methods", "private methods", "constructors", "super.method() calls"],
                         C_COMPILE, width=5.6)
            VGroup(left, right).arrange(RIGHT, buff=0.6, aligned_edge=UP).move_to(UP * 0.4)
            self.play(FadeIn(right, shift=UP * 0.2))
            body = right[1][1]
            self.wait_until(v, 0.05)
            self.play(LaggedStart(*[Indicate(l, color=C_COMPILE, scale_factor=1.06) for l in body], lag_ratio=0.25),
                      run_time=2.6)
            self.wait_until(v, 0.72)
            self.play(FadeIn(left, shift=UP * 0.2))

        with self.voice("s7_e") as v:
            cap = T("Fields hide, they don’t override. Want it to vary? Make it a method.", 28, FG, weight=BOLD,
                    t2c={"hide,": C_COMPILE, "Make it a method.": C_RUN}).move_to(DOWN * 2.9)
            self.play(Write(cap), run_time=1.6)
        self.wait(0.6)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 8 — Overloading vs overriding; single vs double dispatch
# ═════════════════════════════════════════════════════════════════════
class S8Overloading(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_OVERLOAD, 20).move_to(UP * 2.15)
        comments = hide_comments(code, [6])

        with self.voice("s8_a") as v:
            h = T("Overloading", 34, HILITE, weight=BOLD).move_to(UP * 0.2)
            self.play(Write(h), run_time=1.0)
            self.wait_until(v, 0.55)
            self.play(FadeIn(code.bg), *[FadeIn(l) for l in code.lines], h.animate.move_to(DOWN * 3.5).scale(0.7))
            self.add(code)

        with self.voice("s8_b") as v:
            b1 = code.line_box(1, color=C_BASE, opacity=0.2)
            b2 = code.line_box(2, color=C_GUITAR, opacity=0.2)
            self.play(FadeIn(b1), run_time=0.5)
            self.wait_until(v, 0.35)
            self.play(FadeIn(b2), run_time=0.5)
            self.wait_until(v, 0.6)
            b3 = code.line_box(5, j=6, opacity=0.15)
            cands = VGroup(chip("check(Instrument)", C_BASE, 22), chip("check(Guitar)", C_GUITAR, 22))
            cands.arrange(RIGHT, buff=1.5).move_to(DOWN * 0.3)
            q = T("?", 40, HILITE, weight=BOLD).move_to(cands)
            self.play(FadeIn(b3), FadeIn(cands, shift=UP * 0.2), FadeIn(q))

        with self.voice("s8_c") as v:
            self.play(reveal(comments, C_COMPILE), FadeOut(q))
            win = SurroundingRectangle(cands[0], buff=0.1, corner_radius=0.12, stroke_color=OK, stroke_width=4)
            self.play(Create(win), cands[1].animate.set_opacity(0.3))
            self.wait_until(v, 0.42)
            box = ShippingBox(width=2.2, height=1.3).move_to(LEFT * 4.6 + DOWN * 2.25)
            box.label.scale(0.85)
            arg = C("argument i", 18, DIM).next_to(box, UP, buff=0.12).shift(DOWN * 0.0)
            comp = badge("compile").next_to(box, RIGHT, buff=0.6)
            self.play(FadeIn(box, shift=UP * 0.2), FadeIn(arg), FadeOut(h))
            self.wait_until(v, 0.6)
            self.play(FadeIn(comp, shift=LEFT * 0.2), Indicate(VGroup(box.sticker, box.label), color=C_COMPILE))
            lock_a = arrow(comp.get_top(), win.get_bottom(), C_COMPILE, 3)
            self.play(GrowArrow(lock_a))

        with self.voice("s8_d") as v:
            self.play(FadeOut(VGroup(cands, win, box, arg, comp, lock_a, b1, b2, b3)), run_time=0.6)

            def lane(title, color, what, result, y):
                t = chip(title, color, 22, mono=False).move_to([-5.3, y, 0])
                d = VGroup(*[T(w, 24, FG) for w in what.split("|")]).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
                d.next_to(t, RIGHT, buff=0.45)
                r = chip(result, color, 20).move_to([5.3, y, 0])
                a = arrow(d.get_right(), r.get_left(), color, 3)
                return VGroup(t, d, a, r)

            run = lane("run time", C_RUN, "overriding picks by the receiver|(the object before the dot)",
                       "Tuner.check", 0.0)
            comp_l = lane("compile time", C_COMPILE, "overloading picks by the|arguments’ labels",
                          "check(Instrument)", -1.7)
            for ln in (run, comp_l):
                if ln[1].get_right()[0] > ln[3].get_left()[0] - 0.7:
                    ln[1].scale_to_fit_width(ln[3].get_left()[0] - 0.7 - ln[1].get_left()[0])
                    ln[1].next_to(ln[0], RIGHT, buff=0.4)
                ln[2].become(arrow(ln[1].get_right(), ln[3].get_left(), ln[3][0].get_stroke_color(), 3))
            recv = tok_box(code, 6, "new Tuner()", C_RUN, opacity=0.15)
            argb = tok_box(code, 6, "(i)", C_COMPILE, opacity=0.15)
            self.play(FadeIn(run[:2]), FadeIn(recv))
            self.play(GrowArrow(run[2]), FadeIn(run[3]))
            self.wait_until(v, 0.33)
            self.play(FadeIn(comp_l[:2]), FadeIn(argb))
            self.play(GrowArrow(comp_l[2]), FadeIn(comp_l[3]))
            self.wait_until(v, 0.75)
            sd = T("single dispatch: only the receiver is dynamic", 30, HILITE, weight=BOLD).move_to(DOWN * 3.0)
            self.play(Write(sd), run_time=1.2)

        with self.voice("s8_e") as v:
            self.play(FadeOut(VGroup(code, comments, run, comp_l, recv, argb, sd)), run_time=0.6)
            dbl = CodeBlock(CODE_DOUBLE, 20).move_to(UP * 1.95)
            dcom = hide_comments(dbl, [8])
            self.play(FadeIn(dbl.bg), *[FadeIn(l) for l in dbl.lines])
            self.add(dbl)
            self.wait_until(v, 0.55)
            self.play(FadeIn(dbl.line_box(5, color=C_GUITAR, opacity=0.18)))

        with self.voice("s8_f") as v:
            nodes = VGroup(chip("i.accept(tuner)", FG, 20, fill=0.08), chip("Guitar.accept", C_GUITAR, 20),
                           chip("check(Guitar)", C_GUITAR, 20)).arrange(RIGHT, buff=2.6).move_to(DOWN * 1.35)
            h1 = arrow(nodes[0].get_right(), nodes[1].get_left(), C_RUN, 4)
            h2 = arrow(nodes[1].get_right(), nodes[2].get_left(), C_COMPILE, 4)
            l1 = VGroup(T("hop 1 · run time", 18, C_RUN, weight=BOLD), T("receiver is a Guitar", 16, FG))
            l1.arrange(DOWN, buff=0.06).next_to(h1, UP, buff=0.12)
            l2 = VGroup(T("hop 2 · compile time", 18, C_COMPILE, weight=BOLD), T("this is labeled Guitar", 16, FG))
            l2.arrange(DOWN, buff=0.06).next_to(h2, UP, buff=0.12)
            k1 = tok_box(dbl, 8, "i.accept(new Tuner());", C_RUN, opacity=0.15)
            self.play(FadeIn(nodes[0]), FadeIn(k1))
            self.wait_until(v, 0.1)
            self.play(GrowArrow(h1), FadeIn(l1), FadeIn(nodes[1], shift=RIGHT * 0.2), run_time=1.0)
            self.wait_until(v, 0.4)
            k2 = tok_box(dbl, 5, "t.check(this)", C_COMPILE, opacity=0.15)
            self.play(FadeIn(k2), Indicate(tok(dbl, 5, "// here, this is a Guitar"), color=C_COMPILE, scale_factor=1.04))
            self.play(GrowArrow(h2), FadeIn(l2), FadeIn(nodes[2], shift=RIGHT * 0.2), run_time=1.0)
            self.play(reveal(dcom, C_GUITAR))
            self.wait_until(v, 0.72)
            dd = T("two hops = double dispatch  →  the Visitor pattern", 28, HILITE, weight=BOLD).move_to(DOWN * 3.1)
            self.play(Write(dd), run_time=1.2)

        with self.voice("s8_g") as v:
            self.play(FadeOut(VGroup(dbl, dcom, nodes, h1, h2, l1, l2, k1, k2, dd)), run_time=0.6)
            for m in list(self.mobjects):
                self.remove(m)
            cp = T("The receiver is dynamic.\nThe arguments are static.", 40, FG, weight=BOLD, line_spacing=1.2,
                   t2c={"receiver": C_RUN, "dynamic.": C_RUN, "arguments": C_COMPILE, "static.": C_COMPILE})
            self.play(Write(cp), run_time=1.6)
        self.wait(0.8)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 9 — When to lean on it, the JIT myth, recap
# ═════════════════════════════════════════════════════════════════════
class S9Recap(VoiceScene):
    def construct(self):
        with self.voice("s9_a") as v:
            p1 = RoundedRectangle(width=13.4, height=2.3, corner_radius=0.2).set_fill(PANEL, 1).set_stroke(C_RUN, 2.5)
            p1.move_to(UP * 2.55)
            t1 = T("New types keep arriving → override", 26, C_RUN, weight=BOLD).move_to(p1.get_corner(UL) + RIGHT * 0.3 + DOWN * 0.38, aligned_edge=UL)
            band = VGroup(*[icon(k, 0.9) for k in ("guitar", "drum", "piano")]).arrange(RIGHT, buff=0.5)
            band.move_to(p1.get_left() + RIGHT * 2.6 + DOWN * 0.3)
            vio = icon("violin", 0.9).next_to(band, RIGHT, buff=0.5)
            newc = C("class Violin extends Instrument { … }", 20, C_VIOLIN).next_to(vio, RIGHT, buff=0.8)
            self.play(FadeIn(p1), FadeIn(t1), FadeIn(band))
            self.wait_until(v, 0.5)
            self.play(FadeIn(vio, shift=LEFT * 0.5), FadeIn(newc, shift=LEFT * 0.2))
            self.wait_until(v, 0.8)
            self.play(Indicate(newc, color=C_VIOLIN, scale_factor=1.05))

        with self.voice("s9_b") as v:
            p2 = RoundedRectangle(width=13.4, height=4.6, corner_radius=0.2).set_fill(PANEL, 1).set_stroke(C_COMPILE, 2.5)
            p2.move_to(DOWN * 1.15)
            t2 = T("Types fixed, new operations keep arriving → sealed + switch", 26, C_COMPILE, weight=BOLD)
            t2.move_to(p2.get_corner(UL) + RIGHT * 0.3 + DOWN * 0.38, aligned_edge=UL)
            sealed = CodeBlock(CODE_SEALED, 17).move_to(p2.get_left() + RIGHT * 0.35 + DOWN * 1.35, aligned_edge=LEFT)
            sealed.shift(UP * (p2.get_center()[1] - 0.25 - sealed.get_center()[1]))
            self.play(FadeIn(p2), FadeIn(t2))
            self.wait_until(v, 0.3)
            ops = VGroup(*[chip(o, C_COMPILE, 18, fill=0.1) for o in ("insurance()", "shipping()", "pricing()")])
            ops.arrange(DOWN, buff=0.25).move_to(p2.get_right() + LEFT * 2.0 + UP * 0.3)
            self.play(LaggedStart(*[FadeIn(o, shift=LEFT * 0.2) for o in ops], lag_ratio=0.3), FadeIn(sealed))
            self.wait_until(v, 0.75)
            note = VGroup(check(OK, 28), T("compiler checks every case", 20, OK)).arrange(RIGHT, buff=0.15)
            note.next_to(ops, DOWN, buff=0.35)
            note.shift(LEFT * max(0, note.get_right()[0] - (p2.get_right()[0] - 0.3)))
            self.play(FadeIn(note, shift=UP * 0.1),
                      FadeIn(sealed.line_box(4, j=6, color=C_COMPILE, opacity=0.15)))

        with self.voice("s9_c") as v:
            self.clear_all(0.6)
            site = chip("i.play()", FG, 30, fill=0.08).move_to(LEFT * 4.6 + DOWN * 0.4)
            tbl = chip("method table", DIM, 24, mono=False, fill=0.08).move_to(UP * 1.6)
            tgt = chip("Guitar.play()", C_GUITAR, 30).move_to(RIGHT * 4.4 + DOWN * 0.4)
            via1 = DashedLine(site.get_top(), tbl.get_left(), stroke_color=DIM, stroke_width=3)
            via2 = DashedLine(tbl.get_right(), tgt.get_top(), stroke_color=DIM, stroke_width=3)
            seen = T("seen here: Guitar, Guitar, Guitar, …", 22, C_GUITAR).next_to(site, DOWN, buff=0.35)
            seen.align_to(site, LEFT)
            self.play(FadeIn(site), FadeIn(tgt), FadeIn(tbl), Create(via1), Create(via2))
            self.wait_until(v, 0.3)
            self.play(FadeIn(seen, shift=UP * 0.1))
            self.wait_until(v, 0.6)
            direct = arrow(site.get_right(), tgt.get_left(), HILITE, 5)
            jit = T("JIT: one class seen → call it directly (inline)", 26, HILITE).move_to(DOWN * 2.4)
            self.play(VGroup(via1, via2, tbl).animate.set_opacity(0.25), GrowArrow(direct), FadeIn(jit))

        with self.voice("s9_d") as v:
            self.clear_all(0.6)
            steps = [
                (C("Instrument i = new Guitar();", 26, FG), None),
                (T("label = static type → the compiler checks what you may call", 26, C_COMPILE), 0.08),
                (T("contents = dynamic type → known at run time", 26, C_RUN), 0.32),
                (T("the object points to its class", 26, FG), 0.55),
                (T("the class’s table gives slot 1", 26, HILITE), 0.75),
                (C("Guitar.play()  →  strum!", 26, C_GUITAR, weight=BOLD), 0.88),
            ]
            col = VGroup(*[s for s, _ in steps]).arrange(DOWN, buff=0.62).move_to(ORIGIN)
            arrs = VGroup(*[arrow(col[k].get_bottom(), col[k + 1].get_top(), DIM, 3, buff=0.08)
                            for k in range(len(col) - 1)])
            self.play(FadeIn(col[0], shift=DOWN * 0.1))
            for k in range(1, len(col)):
                self.wait_until(v, steps[k][1])
                self.play(GrowArrow(arrs[k - 1]), FadeIn(col[k], shift=DOWN * 0.1), run_time=0.6)

        with self.voice("s9_e") as v:
            self.clear_all(0.6)
            band = VGroup(*[icon(k, 1.1) for k in ("guitar", "drum", "piano", "violin")]).arrange(RIGHT, buff=0.8)
            band.move_to(UP * 1.6)
            l1 = T("One line of code, many behaviors.", 30, DIM)
            l2 = T("The compiler reads the label.\nThe runtime opens the box.", 40, FG, weight=BOLD, line_spacing=1.2,
                   t2c={"label.": C_COMPILE, "box.": C_RUN})
            txt = VGroup(l1, l2).arrange(DOWN, buff=0.45).move_to(DOWN * 1.2)
            self.play(LaggedStart(*[FadeIn(i, scale=0.7) for i in band], lag_ratio=0.2), FadeIn(l1))
            self.wait_until(v, 0.35)
            self.play(Write(l2), run_time=1.8)
            self.play(*[play_anim(i, 0.9) for i in band])
        self.wait(1.5)
        self.clear_all()


SCENES = ["S1Hook", "S2Label", "S3Instanceof", "S4TellDontAsk", "S5MethodTables", "S6OldCallsNew",
          "S7NotDispatched", "S8Overloading", "S9Recap"]
