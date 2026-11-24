"""Builder Pattern: narrated explainer (ManimCE + qwen-tts voiceover).

Render one scene:   LESSON=builder-pattern .venv/bin/manim -ql --disable_caching --media_dir media/builder-pattern \
                        lessons/builder-pattern/video.py S1Hook
Render everything:  LESSON=builder-pattern ./render.sh [l|m|h|k]
Code strings are byte-identical copies of lessons/builder-pattern/outline.md.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # repo root: components.py, lesson.py
from components import *

# ═════════════════════════════════════════════════════════════════════
# Lesson palette (outline.md): one color per concept, everywhere
# ═════════════════════════════════════════════════════════════════════
C_BUILDER = "#F4B400"    # builder / order slip / still changing
C_PRODUCT = "#83C167"    # finished, immutable product
C_DIRECTOR = "#9A72AC"   # GoF Director
C_FACTORY = "#58C4DD"    # factories
C_MENU = "#9CC3FF"       # second concrete builder (MenuCard)
PAPER = "#F3EBDD"
INK = "#2B2F36"

# ═════════════════════════════════════════════════════════════════════
# Code (copied byte-for-byte from outline.md)
# ═════════════════════════════════════════════════════════════════════
CODE_HOOK = '''Pizza p = new Pizza(30, "thin", true, false, true, true, true);'''

CODE_SWAPPED = '''Pizza p = new Pizza(30, "thin", true, true, false, true, true);'''

CODE_TELESCOPE = '''public Pizza(int size, String crust) {
    this(size, crust, true);
}

public Pizza(int size, String crust, boolean cheese) {
    this(size, crust, cheese, false);
}

public Pizza(int size, String crust, boolean cheese, boolean pepperoni) {
    this(size, crust, cheese, pepperoni, false);
}

// ...three more, up to all seven parameters'''

CODE_MUSHROOMS = '''Pizza p = new Pizza(30, "thin", true, false, true);   // just mushrooms'''

CODE_SETTERS = '''Pizza p = new Pizza();
p.setSize(30);
p.setCrust("thin");
p.setMushrooms(true);
p.setOlives(true);
p.setGlutenFree(true);'''

CODE_SETTERS_BUG = '''Pizza p = new Pizza();
p.setSize(30);
oven.bake(p);           // no crust yet!
p.setCrust("thin");

menu.featured = p;
p.setPepperoni(true);   // changes the pizza everyone shares'''

CODE_CLIENT = '''Pizza p = new Pizza.Builder(30, "thin")
        .mushrooms()
        .olives()
        .glutenFree()
        .build();'''

CODE_PRODUCT = '''public final class Pizza {
    private final int size;
    private final String crust;
    private final boolean cheese, pepperoni, mushrooms, olives, glutenFree;

    private Pizza(Builder b) {
        this.size = b.size;
        this.crust = b.crust;
        this.cheese = b.cheese;
        this.pepperoni = b.pepperoni;
        this.mushrooms = b.mushrooms;
        this.olives = b.olives;
        this.glutenFree = b.glutenFree;
    }

    // getters only, no setters
    // public static class Builder { ... } lives in here
}'''

CODE_STEPS = '''public static class Builder {
    private final int size;
    private final String crust;
    private boolean cheese = true;
    private boolean pepperoni, mushrooms, olives, glutenFree;

    public Builder(int size, String crust) {
        this.size = size;
        this.crust = crust;
    }

    public Builder noCheese()   { cheese = false;    return this; }
    public Builder pepperoni()  { pepperoni = true;  return this; }
    public Builder mushrooms()  { mushrooms = true;  return this; }
    public Builder olives()     { olives = true;     return this; }
    public Builder glutenFree() { glutenFree = true; return this; }'''

CODE_BUILD = '''    public Pizza build() {
        if (size < 20 || size > 45)
            throw new IllegalStateException("size must be 20 to 45 cm");
        if (glutenFree && crust.equals("stuffed"))
            throw new IllegalStateException("no gluten-free stuffed crust");
        return new Pizza(this);
    }
}'''

CODE_GOF = '''interface PizzaBuilder {
    void size(int cm);
    void crust(String type);
    void topping(String name);
}

class Kitchen {   // the Director: knows the recipe
    void margherita(PizzaBuilder b) {
        b.size(30);
        b.crust("thin");
        b.topping("tomato");
        b.topping("mozzarella");
        b.topping("basil");
    }
}'''

CODE_GOF_USE = '''Kitchen kitchen = new Kitchen();

PizzaMaker maker = new PizzaMaker();
kitchen.margherita(maker);
Pizza pizza = maker.getResult();

MenuCard card = new MenuCard();
kitchen.margherita(card);
String text = card.getResult();   // same recipe, menu text'''

CODE_HTTP = '''HttpRequest request = HttpRequest.newBuilder()
        .uri(URI.create("https://api.example.com/orders"))
        .header("Content-Type", "application/json")
        .timeout(Duration.ofSeconds(10))
        .POST(HttpRequest.BodyPublishers.ofString(orderJson))
        .build();'''

CODE_HTTP_TEMPLATE = '''HttpRequest.Builder base = HttpRequest.newBuilder()
        .header("Authorization", "Bearer " + token)
        .timeout(Duration.ofSeconds(10));

HttpRequest orders = base.copy().uri(URI.create(API + "/orders")).build();
HttpRequest stock  = base.copy().uri(URI.create(API + "/stock")).build();'''

CODE_VS = '''// Factory: which kind of pizza?
Pizza a = PizzaFactory.create("margherita");

// Abstract Factory: a matching family of products
MenuFactory menu = new ItalianMenu();
Pizza b = menu.createPizza();
Drink d = menu.createDrink();

// Builder: how to assemble one pizza, step by step
Pizza c = new Pizza.Builder(30, "thin").mushrooms().olives().build();'''

CODE_RECORD = '''public record Pizza(int size, String crust, boolean cheese) {
    public Pizza(int size, String crust) {
        this(size, crust, true);
    }
}'''


# ═════════════════════════════════════════════════════════════════════
# Code helpers: tokens inside a CodeBlock (monospace glyph indexing)
# ═════════════════════════════════════════════════════════════════════
def tok_range(cb: CodeBlock, line: int, needle: str, nth: int = 0):
    s = cb.src_lines[line]
    pos = -1
    for _ in range(nth + 1):
        pos = s.index(needle, pos + 1)
    start = sum(1 for ch in s[:pos] if not ch.isspace())
    n = sum(1 for ch in needle if not ch.isspace())
    return start, n


def tok(cb: CodeBlock, line: int, needle: str, nth: int = 0) -> VGroup:
    """Glyphs of `needle` on `line` (whitespace-free glyph indexing)."""
    start, n = tok_range(cb, line, needle, nth)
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
    out = VGroup()
    for i in lines:
        s = cb.src_lines[i]
        if "//" in s:
            out.add(tok(cb, i, s[s.index("//"):].rstrip()))
    out.set_opacity(0)
    return out


def reveal(glyphs, color):
    return glyphs.animate.set_fill(color, opacity=1)


def show_code(cb, lines=None, shift=RIGHT * 0.2, lag=0.15):
    """FadeIn bg + lines (all, or the given indices)."""
    idx = range(len(cb.lines)) if lines is None else lines
    return AnimationGroup(FadeIn(cb.bg), LaggedStart(*[FadeIn(cb.lines[i], shift=shift) for i in idx],
                                                     lag_ratio=lag))


def drop(scene, *mobs, run_time=0.6):
    """FadeOut and remove every family member (no ghosts from extracted submobjects)."""
    mobs = [m for m in mobs if m is not None]
    scene.play(*[FadeOut(m) for m in mobs], run_time=run_time)
    for m in mobs:
        scene.remove(*m.get_family())


def wipe(scene, run_time=0.7):
    """Fade out everything on screen and clear the scene list."""
    if scene.mobjects:
        scene.play(*[FadeOut(m) for m in scene.mobjects], run_time=run_time)
    scene.clear()


# ═════════════════════════════════════════════════════════════════════
# Small visual helpers
# ═════════════════════════════════════════════════════════════════════
def chip(text, color, size=20, mono=True, fill=0.18, pad=0.16, weight=BOLD):
    t = (C if mono else T)(text, size, color, weight=weight)
    r = RoundedRectangle(width=t.width + 2 * pad + 0.1, height=t.height + 2 * pad, corner_radius=0.12)
    r.set_fill(color, fill).set_stroke(color, 2.5)
    return VGroup(r, t.move_to(r))


def card(title, lines, color, width=4.6, size=20, title_mono=False):
    head = (C if title_mono else T)(title, size + 4, color, weight=BOLD)
    body = VGroup(*[T(l, size, FG) for l in lines]).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
    content = VGroup(head, body).arrange(DOWN, aligned_edge=LEFT, buff=0.22) if lines else VGroup(head)
    box = RoundedRectangle(width=max(width, content.width + 0.6), height=content.height + 0.55, corner_radius=0.15)
    box.set_fill(PANEL, 1).set_stroke(color, 2.5)
    content.move_to(box)
    return VGroup(box, content)


def check(color=OK, size=36):
    return C("✓", size, color, weight=BOLD)


def cross(color=WARN, size=36):
    return C("✗", size, color, weight=BOLD)


def arrow(a, b, color=GREY_B, width=3, buff=0.1, tip=0.18):
    return Arrow(a, b, buff=buff, stroke_width=width, color=color, tip_length=tip, max_tip_length_to_length_ratio=0.3)


def lock(color=C_PRODUCT, s=0.36):
    body = RoundedRectangle(width=s, height=s * 0.78, corner_radius=s * 0.12).set_fill(color, 1).set_stroke(width=0)
    shackle = Arc(radius=s * 0.3, start_angle=0, angle=PI).set_stroke(color, max(2.5, s * 11))
    shackle.next_to(body, UP, buff=-0.01)
    hole = Dot(radius=s * 0.08, color=BG).move_to(body)
    return VGroup(shackle, body, hole)


def bubble(text, size=22):
    t = T(text, size, "#16324F", weight=BOLD)
    r = RoundedRectangle(width=t.width + 0.5, height=t.height + 0.4, corner_radius=0.18).set_fill("#EAF2FF", 1)
    r.set_stroke(width=0)
    tail = Polygon(r.get_bottom() + LEFT * 0.35, r.get_bottom() + LEFT * 0.05, r.get_bottom() + LEFT * 0.5 + DOWN * 0.3)
    tail.set_fill("#EAF2FF", 1).set_stroke(width=0)
    return VGroup(r, tail, t.move_to(r))


# ═════════════════════════════════════════════════════════════════════
# Illustrations
# ═════════════════════════════════════════════════════════════════════
TOPPING_SPOTS = {
    "mushrooms": [(0.55, 20), (0.55, 140), (0.55, 260), (0.18, 80)],
    "olives": [(0.6, 80), (0.6, 200), (0.6, 320), (0.25, 230)],
    "pepperoni": [(0.5, 50), (0.5, 170), (0.5, 290), (0.2, 340)],
}


def _mushroom(k):
    cap = Sector(radius=0.15 * k, angle=PI).set_fill("#B89A7E", 1).set_stroke("#6E5A47", 1.5)
    stem = Rectangle(width=0.08 * k, height=0.1 * k).set_fill("#EADDCB", 1).set_stroke("#6E5A47", 1)
    stem.next_to(cap, DOWN, buff=0)
    return VGroup(stem, cap)


def _olive(k):
    return Annulus(inner_radius=0.035 * k, outer_radius=0.08 * k).set_fill("#1E1E1E", 1).set_stroke("#555", 1)


def _pepperoni(k):
    c = Circle(radius=0.14 * k).set_fill("#B03A2E", 1).set_stroke("#7E2A21", 1.5)
    dots = VGroup(*[Dot(radius=0.018 * k, color="#7E2A21").move_to(c.get_center() + 0.06 * k * np.array([np.cos(a), np.sin(a), 0]))
                    for a in (0.4, 2.3, 4.2)])
    return VGroup(c, dots)


class PizzaArt(VGroup):
    """Flat pizza. Parts: .outline (dashed, the 'empty object'), .dough, .sauce, .cheese, .tops[name], .gf"""

    def __init__(self, r=1.1, cheese=True, toppings=("mushrooms", "olives"), gf=True, **kw):
        super().__init__(**kw)
        self.r = r
        self.outline = DashedVMobject(Circle(radius=r).set_stroke(DIM, 3), num_dashes=28)
        self.dough = Circle(radius=r).set_fill("#E3B871", 1).set_stroke("#B8863B", 4)
        self.sauce = Circle(radius=r * 0.84).set_fill("#C8452F", 1).set_stroke(width=0)
        self.cheese = Circle(radius=r * 0.79).set_fill("#F4D46A", 1).set_stroke("#E7BE4A", 2)
        if not cheese:
            self.cheese.set_opacity(0)
        self.tops = {}
        makers = {"mushrooms": _mushroom, "olives": _olive, "pepperoni": _pepperoni}
        for name in ("mushrooms", "olives", "pepperoni"):
            g = VGroup()
            for rad, deg in TOPPING_SPOTS[name]:
                m = makers[name](r / 1.1)
                m.move_to(r * rad * np.array([np.cos(deg * DEGREES), np.sin(deg * DEGREES), 0]))
                g.add(m)
            if name not in toppings:
                g.set_opacity(0)
            self.tops[name] = g
        self.gf = chip("GF", C_PRODUCT, max(12, int(16 * r / 1.1)), fill=0.9)
        self.gf[1].set_color(BG)
        self.gf.move_to(r * 0.78 * np.array([np.cos(PI / 4), np.sin(PI / 4), 0]) + RIGHT * 0.12 * r + UP * 0.1 * r)
        if not gf:
            self.gf.set_opacity(0)
        self.add(self.outline, self.dough, self.sauce, self.cheese, *self.tops.values(), self.gf)
        self.outline.set_opacity(0)

    def food(self):
        return VGroup(self.dough, self.sauce, self.cheese, *self.tops.values(), self.gf)


class OrderSlip(VGroup):
    """Paper order slip (the builder). write(text) / strike(i) return animations."""

    def __init__(self, width=3.1, height=3.8, title="ORDER", rows=5, **kw):
        super().__init__(**kw)
        self.paper = Rectangle(width=width, height=height).set_fill(PAPER, 1).set_stroke(C_BUILDER, 4)
        self.title = T(title, 22, "#5A4630", weight=BOLD).move_to(self.paper.get_top() + DOWN * 0.38)
        self.rule = DashedLine(self.paper.get_left() + RIGHT * 0.25, self.paper.get_right() + LEFT * 0.25,
                               stroke_color="#B9A88E", stroke_width=2).next_to(self.title, DOWN, buff=0.14)
        self.step = (height - 1.0) / (rows + 0.3)
        self.rows = []
        self.add(self.paper, self.title, self.rule)

    def row_pos(self, i):
        return self.rule.get_left() + RIGHT * 0.15 + DOWN * (0.42 + self.step * i)

    def write(self, text, size=22, i=None):
        i = len(self.rows) if i is None else i
        t = T(text, size, INK).move_to(self.row_pos(i), aligned_edge=LEFT)
        mark = C("✓", size, "#2E7D32", weight=BOLD).move_to([self.paper.get_right()[0] - 0.35, t.get_center()[1], 0])
        mark.set_opacity(0)
        row = VGroup(t, mark)
        self.rows.append(row)
        self.add(row)
        return Write(t, run_time=0.6)

    def strike(self, i):
        t = self.rows[i][0]
        ln = Line(t.get_left() + LEFT * 0.05, t.get_right() + RIGHT * 0.05, stroke_color=WARN, stroke_width=4)
        self.add(ln)
        return Create(ln), ln

    def tick_all(self):
        return LaggedStart(*[r[1].animate.set_opacity(1) for r in self.rows], lag_ratio=0.15)


def oven(width=2.6, height=2.0):
    body = RoundedRectangle(width=width, height=height, corner_radius=0.15).set_fill("#3B3F46", 1).set_stroke("#A3ACB9", 3)
    window = RoundedRectangle(width=width * 0.72, height=height * 0.5, corner_radius=0.1).set_fill("#1B1D21", 1)
    window.set_stroke("#6C7A89", 2).move_to(body).shift(DOWN * 0.1)
    glow = window.copy().set_fill("#F28C28", 0).set_stroke(width=0)
    knobs = VGroup(*[Circle(radius=0.09).set_fill("#A3ACB9", 1).set_stroke(width=0) for _ in range(3)])
    knobs.arrange(RIGHT, buff=0.25).next_to(window, UP, buff=0.16)
    g = VGroup(body, window, glow, knobs)
    g.glow = glow
    return g


def mini_slip(color=C_BUILDER):
    paper = Rectangle(width=0.7, height=0.85).set_fill(PAPER, 1).set_stroke(color, 3)
    lines = VGroup(*[Line(LEFT * 0.22, RIGHT * 0.22, stroke_color="#8C7A60", stroke_width=2) for _ in range(4)])
    lines.arrange(DOWN, buff=0.13).move_to(paper)
    return VGroup(paper, lines)


def stick_user(color=FG, s=1.0):
    head = Circle(radius=0.16 * s).set_fill(color, 1).set_stroke(width=0)
    body = Arc(radius=0.3 * s, start_angle=0, angle=PI).set_fill(color, 1).set_stroke(width=0)
    body.next_to(head, DOWN, buff=0.04 * s)
    return VGroup(head, body)


class RequestCard(VGroup):
    """An HTTP request being filled in: rows [(label, value)] appear with fill(i)."""

    def __init__(self, rows, width=3.7, color=C_BUILDER, title="request", **kw):
        super().__init__(**kw)
        self.panel = RoundedRectangle(width=width, height=0.75 + 0.62 * len(rows), corner_radius=0.15)
        self.panel.set_fill(PANEL, 1).set_stroke(color, 3)
        self.title = T(title, 22, color, weight=BOLD).move_to(self.panel.get_top() + DOWN * 0.35)
        self.rowm = VGroup()
        for k, (lab, val) in enumerate(rows):
            y = self.panel.get_top()[1] - 0.9 - 0.62 * k
            l = C(lab, 17, DIM).move_to([self.panel.get_left()[0] + 0.25, y, 0], aligned_edge=LEFT)
            x0 = self.panel.get_left()[0] + 1.45
            v = C(val, 17, FG, weight=BOLD)
            room = self.panel.get_right()[0] - 0.15 - x0
            if v.width > room:
                v.scale(room / v.width)
            v.move_to([x0, y, 0], aligned_edge=LEFT)
            self.rowm.add(VGroup(l, v))
        self.rowm.set_opacity(0)
        self.add(self.panel, self.title, self.rowm)

    def fill(self, k):
        return self.rowm[k].animate.set_opacity(1)


def role_box(title, sub, color, width=3.2, size=24, sub_size=18, mono=False):
    t = (C if mono else T)(title, size, color, weight=BOLD)
    s = T(sub, sub_size, FG, line_spacing=1.0) if sub else VGroup()
    content = VGroup(t, s).arrange(DOWN, buff=0.16) if sub else VGroup(t)
    box = RoundedRectangle(width=max(width, content.width + 0.5), height=content.height + 0.5, corner_radius=0.15)
    box.set_fill(color, 0.14).set_stroke(color, 3)
    content.move_to(box)
    return VGroup(box, content)


# ═════════════════════════════════════════════════════════════════════
# Scene 1: Hook: thirty, thin, true, false, true, true, true
# ═════════════════════════════════════════════════════════════════════
ARG_NAMES = ["cheese", "pepperoni", "mushrooms", "olives", "gluten-free"]
ARG_VALS = ["true", "false", "true", "true", "true"]


def arg_tokens(cb, vals):
    """Glyph groups of the five boolean arguments, in order."""
    out, pos = [], cb.src_lines[0].index('"thin",') + 7
    s = cb.src_lines[0]
    for v in vals:
        p = s.index(v, pos)
        start = sum(1 for ch in s[:p] if not ch.isspace())
        out.append(VGroup(*cb.lines[0][start:start + len(v)]))
        pos = p + len(v)
    return out


class S1Hook(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_HOOK, 21).move_to(UP * 2.2)
        args = arg_tokens(code, ARG_VALS)
        pizza = PizzaArt(1.25).move_to(DOWN * 1.75)

        with self.voice("s1_a") as v:
            self.play(FadeIn(code.bg), FadeIn(code.lines[0], shift=RIGHT * 0.2), run_time=1.2)
            self.wait_until(v, 0.42)
            self.play(Indicate(VGroup(*tok(code, 0, "30"), *tok(code, 0, '"thin"')), color=HILITE), run_time=0.9)
            self.wait_until(v, 0.66)
            boxes = VGroup(*[SurroundingRectangle(a, buff=0.05, corner_radius=0.05, stroke_color=HILITE,
                                                  stroke_width=2.5, fill_color=HILITE, fill_opacity=0.15)
                             for a in args])
            self.play(LaggedStart(*[FadeIn(b) for b in boxes], lag_ratio=0.35), run_time=1.8)

        with self.voice("s1_b") as v:
            qs = VGroup(*[T("?", 34, HILITE, weight=BOLD).next_to(a, UP, buff=0.32) for a in args])
            self.play(LaggedStart(*[FadeIn(q, shift=DOWN * 0.15) for q in qs], lag_ratio=0.15), run_time=1.0)
            self.wait_until(v, 0.25)
            olive_q = T("olives?", 26, FG).move_to(LEFT * 4.5 + DOWN * 0.9)
            gf_q = T("gluten free?", 26, FG).move_to(RIGHT * 4.5 + DOWN * 0.9)
            self.play(FadeIn(olive_q, shift=RIGHT * 0.2), FadeIn(pizza.outline.set_opacity(1)), run_time=0.7)
            self.play(FadeIn(gf_q, shift=LEFT * 0.2), run_time=0.6)
            self.wait_until(v, 0.6)
            names = VGroup(*[T(n, 16, DIM).next_to(a, DOWN, buff=0.4 + 0.32 * (k % 2))
                             for k, (n, a) in enumerate(zip(ARG_NAMES, args))])
            for k, n in enumerate(names):
                self.play(FadeIn(n, shift=UP * 0.1), FadeOut(qs[k]), run_time=0.35)
            self.play(FadeOut(pizza.outline), FadeIn(pizza.food()), FadeOut(olive_q), FadeOut(gf_q), run_time=0.8)
            pizza.outline.set_opacity(0)
            self.add(pizza)

        with self.voice("s1_c") as v:
            new = CodeBlock(CODE_SWAPPED, 21).move_to(code)
            new_args = arg_tokens(new, ["true", "true", "false", "true", "true"])
            moved = set()
            for a in (args[1], args[2]):
                moved.update(id(g) for g in a)
            rest_old = VGroup(*[g for g in code.lines[0] if id(g) not in moved])
            moved_new = set()
            for a in (new_args[1], new_args[2]):
                moved_new.update(id(g) for g in a)
            rest_new = VGroup(*[g for g in new.lines[0] if id(g) not in moved_new])
            self.play(boxes[1].animate.set_stroke(WARN).set_fill(WARN, 0.25),
                      boxes[2].animate.set_stroke(WARN).set_fill(WARN, 0.25), FadeOut(names), run_time=0.6)
            self.play(FadeOut(VGroup(boxes[0], boxes[3], boxes[4])),
                      args[1].animate(path_arc=-PI / 2).move_to(new_args[2]),
                      args[2].animate(path_arc=-PI / 2).move_to(new_args[1]),
                      boxes[1].animate(path_arc=-PI / 2).move_to(new_args[2]).stretch_to_fit_width(new_args[2].width + 0.1),
                      boxes[2].animate(path_arc=-PI / 2).move_to(new_args[1]).stretch_to_fit_width(new_args[1].width + 0.1),
                      ReplacementTransform(rest_old, rest_new), run_time=1.4)
            self.wait_until(v, 0.3)
            ok = VGroup(check(OK, 30), T("still compiles", 22, OK)).arrange(RIGHT, buff=0.15)
            ok.next_to(code.bg, DOWN, buff=0.3).align_to(code.bg, RIGHT)
            self.play(FadeIn(ok, shift=UP * 0.1))
            self.wait_until(v, 0.55)
            self.play(pizza.tops["mushrooms"].animate.set_opacity(0),
                      pizza.tops["pepperoni"].animate.set_opacity(1), run_time=1.0)
            wrong = T("wrong pizza: pepperoni, no mushrooms", 24, WARN).next_to(pizza, DOWN, buff=0.25)
            self.play(FadeIn(wrong, shift=UP * 0.1), Indicate(pizza, color=None, scale_factor=1.06))

        with self.voice("s1_d") as v:
            wipe(self, 0.6)
            things = VGroup(*[chip(t, c, 22, mono=False, fill=0.12) for t, c in [
                ("pizzas", C_BUILDER), ("HTTP requests", C_FACTORY), ("database connections", C_DIRECTOR),
                ("reports", C_PRODUCT)]]).arrange(RIGHT, buff=0.4).move_to(UP * 0.4)
            self.play(LaggedStart(*[FadeIn(t, scale=0.8) for t in things], lag_ratio=0.25), run_time=1.6)
            self.wait_until(v, 0.6)
            self.play(FadeOut(things), run_time=0.6)
            title = title_card("Builder Pattern")
            title.add(T("Order step by step. Bake once.", 26, DIM, t2c={"step by step.": C_BUILDER,
                                                                         "Bake once.": C_PRODUCT}))
            title.arrange(DOWN, buff=0.3)
            self.play(Write(title[0]), run_time=1.3)
            self.play(FadeIn(title[1], shift=UP * 0.2))
        self.wait(0.8)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 2: Telescoping constructors
# ═════════════════════════════════════════════════════════════════════
class S2Telescoping(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_TELESCOPE, 17).move_to(UP * 0.6 + RIGHT * 0.35)
        groups = [(0, 2), (4, 6), (8, 10)]

        with self.voice("s2_a") as v:
            head = T("Fix #1: overloads", 30, FG, weight=BOLD).to_corner(UL, buff=0.35)
            self.play(FadeIn(head), FadeIn(code.bg), LaggedStart(*[FadeIn(code.lines[i], shift=RIGHT * 0.2)
                                                                   for i in range(0, 3)], lag_ratio=0.3), run_time=1.2)
            self.wait_until(v, 0.55)
            self.play(LaggedStart(*[FadeIn(code.lines[i], shift=RIGHT * 0.2) for i in range(3, 13)],
                                  lag_ratio=0.12), run_time=2.0)
            self.add(code)

        with self.voice("s2_b") as v:
            # this(...) arrows: each constructor's body calls the next, longer one
            x = code.bg.get_left()[0] - 0.05
            links = VGroup()
            for (a0, _), (b0, _) in zip(groups[:-1], groups[1:]):
                start = [x, code.lines[a0 + 1].get_center()[1], 0]
                end = [x, code.lines[b0].get_center()[1], 0]
                links.add(CurvedArrow(np.array(start), np.array(end), angle=PI / 2, color=HILITE, stroke_width=4,
                                      tip_length=0.18))
            dflt = VGroup(tok_box(code, 1, "true", HILITE), tok_box(code, 5, "false", HILITE),
                          tok_box(code, 9, "false", HILITE))
            self.play(LaggedStart(*[AnimationGroup(Create(l), FadeIn(d)) for l, d in zip(links, dflt)],
                                  lag_ratio=0.5), run_time=2.0)
            self.wait_until(v, 0.45)
            # the telescope: three segments, each one longer
            segs = VGroup()
            widths = [code.lines[g[0]].width for g in groups]
            for k, (g0, _) in enumerate(groups):
                bar = Rectangle(width=widths[k] * 0.2, height=0.3 + 0.08 * k).set_fill(C_FACTORY, 0.18 + 0.12 * k)
                bar.set_stroke(C_FACTORY, 2.5)
                segs.add(bar)
            segs.arrange(RIGHT, buff=-0.05, aligned_edge=DOWN).move_to(DOWN * 3.35)
            segs.align_to(code.bg, LEFT)
            lab = T("telescoping constructor", 26, C_FACTORY, weight=BOLD).next_to(segs, RIGHT, buff=0.4)
            self.play(LaggedStart(*[GrowFromEdge(s, LEFT) for s in segs], lag_ratio=0.4), FadeIn(lab), run_time=1.6)
            self.wait_until(v, 0.78)
            self.play(LaggedStart(*[Indicate(VGroup(*code.lines[g0]), color=C_FACTORY, scale_factor=1.03)
                                    for g0, _ in groups], lag_ratio=0.3), run_time=1.4)

        with self.voice("s2_c") as v:
            self.play(FadeOut(VGroup(links, dflt, segs, lab)), code.animate.set_opacity(0.3), run_time=0.6)
            call = CodeBlock(CODE_MUSHROOMS, 20).move_to(DOWN * 2.95)
            self.play(FadeIn(call, shift=UP * 0.2))
            self.wait_until(v, 0.3)
            m = tok_box(call, 0, "true", C_PRODUCT, nth=1)
            m_l = T("mushrooms", 18, C_PRODUCT).next_to(m, UP, buff=0.12)
            self.play(FadeIn(m), FadeIn(m_l))
            self.wait_until(v, 0.5)
            forced = VGroup(tok_box(call, 0, "true", WARN, nth=0), tok_box(call, 0, "false", WARN))
            f_l = T("cheese, pepperoni: forced to pass these first", 18, WARN)
            f_l.next_to(forced, UP, buff=0.12).align_to(forced, RIGHT)
            self.play(FadeIn(forced), FadeIn(f_l), m_l.animate.next_to(m, DOWN, buff=0.12))

        with self.voice("s2_d") as v:
            n = chip("7 options → 6 constructors", C_FACTORY, 24, mono=False).move_to(UP * 3.3 + RIGHT * 3.8)
            self.play(FadeIn(n, shift=DOWN * 0.2), code.animate.set_opacity(0.55))
            self.wait_until(v, 0.45)
            bools = VGroup(*tok(call, 0, "true", 0), *tok(call, 0, "false"), *tok(call, 0, "true", 1))
            ul = Line(bools.get_left() + DOWN * 0.25, bools.get_right() + DOWN * 0.25, stroke_color=WARN, stroke_width=5)
            self.play(FadeOut(VGroup(m, m_l, forced, f_l)), run_time=0.4)
            row = T("a row of look-alike booleans", 24, WARN, weight=BOLD).next_to(call, UP, buff=0.3)
            self.play(Create(ul), FadeIn(row, shift=UP * 0.1))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 3: JavaBeans setters: readable, but half built and mutable
# ═════════════════════════════════════════════════════════════════════
class S3Setters(VoiceScene):
    def construct(self):
        head = T("Fix #2: setters", 30, FG, weight=BOLD).to_corner(UL, buff=0.35)
        code = CodeBlock(CODE_SETTERS, 24).move_to(LEFT * 3.0 + DOWN * 0.2)
        pizza = PizzaArt(1.5, toppings=("mushrooms", "olives")).move_to(RIGHT * 3.6 + DOWN * 0.2)
        steps = [pizza.outline, VGroup(pizza.dough), VGroup(pizza.sauce, pizza.cheese),
                 pizza.tops["mushrooms"], pizza.tops["olives"], pizza.gf]

        with self.voice("s3_a") as v:
            self.play(FadeIn(head), FadeIn(code.bg), run_time=0.5)
            for k in range(6):
                self.wait_until(v, 0.05 + 0.08 * k)
                anims = [FadeIn(code.lines[k], shift=RIGHT * 0.2)]
                if k == 0:
                    pizza.outline.set_opacity(1).scale(0.45)
                    anims.append(Create(pizza.outline))
                elif k == 1:
                    anims.append(pizza.outline.animate.scale(1 / 0.45))
                elif k == 2:
                    anims.append(FadeIn(VGroup(pizza.dough, pizza.sauce, pizza.cheese), scale=0.9))
                else:
                    anims.append(FadeIn(steps[k], scale=1.3))
                self.play(*anims, run_time=0.5)
            self.add(code)
            self.wait_until(v, 0.7)
            nice = VGroup(check(OK, 30), T("every line says what it sets", 22, OK)).arrange(RIGHT, buff=0.15)
            nice.next_to(code, DOWN, buff=0.35)
            self.play(FadeIn(nice, shift=UP * 0.1))

        with self.voice("s3_b") as v:
            bug = CodeBlock(CODE_SETTERS_BUG, 16).move_to(LEFT * 2.35 + DOWN * 0.2)
            bug.to_edge(LEFT, buff=0.45)
            half = PizzaArt(1.3, cheese=False, toppings=(), gf=False).move_to(RIGHT * 4.6 + UP * 1.0)
            self.play(FadeOut(VGroup(code, nice, pizza)), run_time=0.5)
            self.remove(*pizza.get_family())
            self.play(FadeIn(bug.bg), *[FadeIn(bug.lines[i]) for i in range(len(bug.lines))], run_time=0.8)
            self.wait_until(v, 0.2)
            hl = bug.line_box(0, j=1, color=C_BUILDER, opacity=0.2)
            half.outline.set_opacity(1)
            hb = T("half built", 24, C_BUILDER, weight=BOLD).next_to(half.outline, DOWN, buff=0.2)
            self.play(FadeIn(hl), Create(half.outline), FadeIn(hb))
            self.wait_until(v, 0.6)
            hl2 = bug.line_box(2, color=WARN, opacity=0.25)
            nocrust = T("no crust yet!", 22, WARN).next_to(hb, DOWN, buff=0.12)
            self.play(FadeIn(hl2), FadeIn(nocrust), Indicate(VGroup(half.outline, hb), color=WARN, scale_factor=1.05))

        with self.voice("s3_c") as v:
            self.play(FadeOut(VGroup(hl, hl2, nocrust, hb, half.outline)), run_time=0.5)
            shared = PizzaArt(1.0, toppings=("mushrooms",), gf=False).move_to(RIGHT * 4.0 + UP * 0.6)
            feat = T("menu.featured", 18, DIM, mono=True).next_to(shared, UP, buff=0.15)
            users = VGroup(*[stick_user(FG, 0.9) for _ in range(3)]).arrange(RIGHT, buff=0.7)
            users.move_to(RIGHT * 4.0 + DOWN * 2.3)
            u_lab = VGroup(*[T(n, 16, DIM).next_to(u, DOWN, buff=0.08) for n, u in zip(["menu", "orders", "kitchen"], users)])
            links = VGroup(*[arrow(u.get_top(), shared.get_bottom(), DIM, 2.5, buff=0.12) for u in users])
            hl3 = bug.line_box(5, color=C_PRODUCT, opacity=0.18)
            self.play(FadeIn(hl3), FadeIn(shared.food()), FadeIn(feat), run_time=0.8)
            self.add(shared)
            self.play(LaggedStart(*[AnimationGroup(FadeIn(u), FadeIn(l), GrowArrow(a))
                                    for u, l, a in zip(users, u_lab, links)], lag_ratio=0.25), run_time=1.2)
            self.wait_until(v, 0.6)
            hl4 = bug.line_box(6, color=WARN, opacity=0.25)
            pep = shared.tops["pepperoni"]
            pep.shift(UP * 1.8)
            self.play(FadeIn(hl4), pep.animate.set_opacity(1).shift(DOWN * 1.8), run_time=0.9)
            self.play(*[Indicate(VGroup(u), color=WARN, scale_factor=1.15) for u in users], run_time=0.7)

        with self.voice("s3_d") as v:
            self.play(FadeOut(VGroup(shared, feat, users, u_lab, links, hl3, hl4)), run_time=0.5)
            self.remove(*shared.get_family())
            qs = VGroup(T("size allowed?", 24, FG), T("combination possible?", 24, FG)).arrange(DOWN, buff=0.35)
            qs.move_to(RIGHT * 4.3 + UP * 1.2)
            self.play(LaggedStart(*[FadeIn(q, shift=LEFT * 0.2) for q in qs], lag_ratio=0.5), run_time=1.0)
            self.wait_until(v, 0.55)
            tl = Line(LEFT * 1.8, RIGHT * 1.8, stroke_color=DIM, stroke_width=3).move_to(RIGHT * 4.3 + DOWN * 1.0)
            ticks = VGroup(*[Line(UP * 0.12, DOWN * 0.12, stroke_color=DIM, stroke_width=3).move_to(
                tl.point_from_proportion(f)) for f in (0.05, 0.25, 0.45, 0.65, 0.85)])
            tl_l = T("setter calls", 18, DIM).next_to(tl, DOWN, buff=0.22)
            done = VGroup(T("“complete” here?", 22, WARN), cross(WARN, 28)).arrange(RIGHT, buff=0.12)
            done.next_to(tl, UP, buff=0.25)
            self.play(Create(tl), FadeIn(ticks), FadeIn(tl_l))
            self.play(FadeIn(done, shift=DOWN * 0.1))

        with self.voice("s3_e") as v:
            wipe(self, 0.6)
            a = card("Telescoping constructors", ["unreadable call sites", "values hide in positions"], C_FACTORY, 6.0, 24)
            b = card("JavaBeans setters", ["readable, but half built", "mutable forever, no validation"], C_BUILDER, 6.0, 24)
            VGroup(a, b).arrange(RIGHT, buff=0.7).move_to(UP * 0.2)
            xa = cross(WARN, 44).next_to(a, DOWN, buff=0.3)
            xb = cross(WARN, 44).next_to(b, DOWN, buff=0.3)
            self.play(FadeIn(a, shift=UP * 0.2), FadeIn(xa))
            self.wait_until(v, 0.35)
            self.play(FadeIn(b, shift=UP * 0.2), FadeIn(xb))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 4: The key insight: the order slip
# ═════════════════════════════════════════════════════════════════════
class S4OrderSlip(VoiceScene):
    def construct(self):
        with self.voice("s4_a") as v:
            counter = Line(LEFT * 6.5, RIGHT * 6.5, stroke_color="#A3ACB9", stroke_width=6).move_to(DOWN * 2.2)
            c_lab = T("the pizza counter", 22, DIM).next_to(counter, DOWN, buff=0.2)
            self.play(Create(counter), FadeIn(c_lab), run_time=0.8)
            bools = C("true, false, true, true, true", 28, FG).move_to(LEFT * 3.1 + UP * 0.6)
            self.play(FadeIn(bools, shift=RIGHT * 0.2))
            x1 = Line(bools.get_left(), bools.get_right(), stroke_color=WARN, stroke_width=5)
            self.play(Create(x1))
            self.wait_until(v, 0.55)
            half = PizzaArt(1.1, cheese=False, toppings=("mushrooms",), gf=False).move_to(RIGHT * 3.4 + UP * 0.3)
            half.sauce.set_opacity(0)
            self.play(FadeIn(VGroup(half.dough, half.tops["mushrooms"])), run_time=0.7)
            x2 = cross(WARN, 90).move_to(half)
            hl = T("half made", 22, WARN).next_to(half, DOWN, buff=0.25)
            self.play(FadeIn(x2, scale=1.4), FadeIn(hl))

        slip = OrderSlip().move_to(LEFT * 4.2 + DOWN * 0.1)
        with self.voice("s4_b") as v:
            self.play(FadeOut(VGroup(bools, x1, half, x2, hl, counter, c_lab)), run_time=0.5)
            self.remove(*half.get_family())
            self.play(FadeIn(slip, shift=UP * 0.2), run_time=0.6)
            for k, (txt, frac) in enumerate([("30 cm", 0.14), ("thin crust", 0.3), ("mushrooms", 0.44),
                                             ("olives", 0.56), ("gluten-free", 0.68)]):
                self.wait_until(v, frac)
                self.play(slip.write(txt))
            self.wait_until(v, 0.82)
            lab = T("order slip", 24, C_BUILDER, weight=BOLD).next_to(slip, UP, buff=0.2)
            self.play(FadeIn(lab, shift=DOWN * 0.1))

        with self.voice("s4_c") as v:
            s, ln = slip.strike(3)
            self.wait_until(v, 0.2)
            self.play(s)
            redo = T("olives", 22, "#1E5AA8").move_to(slip.rows[3][0]).shift(RIGHT * 1.35)
            slip.add(redo)
            self.play(Write(redo, run_time=0.6))
            may = T("may still change", 22, C_BUILDER).next_to(slip, DOWN, buff=0.25)
            self.play(FadeIn(may, shift=UP * 0.1))
            self.wait_until(v, 0.7)
            nb = T("nothing baked yet", 22, DIM).next_to(may, DOWN, buff=0.12)
            self.play(FadeIn(nb))

        ov = oven().move_to(RIGHT * 0.9 + DOWN * 0.1)
        with self.voice("s4_d") as v:
            say = bubble("That's it!").next_to(slip, UP, buff=0.1).shift(RIGHT * 1.4)
            self.play(FadeOut(VGroup(may, nb, lab)), FadeIn(say, shift=UP * 0.2), FadeIn(ov), run_time=0.7)
            self.wait_until(v, 0.25)
            self.play(slip.tick_all(), run_time=1.0)
            self.play(FadeOut(say), slip.animate.scale(0.35).move_to(ov[1]).set_opacity(0.0), run_time=0.9)
            self.remove(*slip.get_family())
            self.play(ov.glow.animate.set_fill(opacity=0.85), run_time=0.5)
            pizza = PizzaArt(1.15).move_to(RIGHT * 4.6 + DOWN * 0.1)
            lk = lock(C_PRODUCT, 0.42).next_to(pizza, UR, buff=-0.15)
            self.play(ov.glow.animate.set_fill(opacity=0), FadeIn(pizza.food(), shift=RIGHT * 0.8), run_time=0.9)
            self.add(pizza)
            self.wait_until(v, 0.72)
            dc = T("baked: doesn't change", 22, C_PRODUCT).next_to(pizza, DOWN, buff=0.3)
            self.play(FadeIn(lk, scale=1.4), FadeIn(dc))

        with self.voice("s4_e") as v:
            wipe(self, 0.6)
            b = role_box("Builder", "step by step\nmay still change", C_BUILDER, 3.4).move_to(LEFT * 4.4 + UP * 0.6)
            bt = chip("build()", HILITE, 26).move_to(UP * 0.6)
            p = role_box("Product", "complete\nimmutable", C_PRODUCT, 3.4).move_to(RIGHT * 4.4 + UP * 0.6)
            a1 = arrow(b.get_right(), bt.get_left(), FG, 4)
            a2 = arrow(bt.get_right(), p.get_left(), FG, 4)
            self.wait_until(v, 0.18)
            self.play(FadeIn(b, shift=RIGHT * 0.2))
            self.wait_until(v, 0.45)
            self.play(GrowArrow(a1), FadeIn(bt), GrowArrow(a2), FadeIn(p, shift=LEFT * 0.2))
            self.play(FadeIn(lock(C_PRODUCT, 0.36).next_to(p, UR, buff=-0.18), scale=1.3))
            self.wait_until(v, 0.8)
            cap = T("The order slip is the builder.", 30, FG, weight=BOLD, t2c={"order slip": C_BUILDER,
                                                                                "builder.": C_BUILDER})
            cap.move_to(DOWN * 1.9)
            self.play(Write(cap), run_time=1.1)

        with self.voice("s4_f") as v:
            wipe(self, 0.5)
            code = CodeBlock(CODE_CLIENT, 26).move_to(LEFT * 2.0 + UP * 0.5)
            slip = OrderSlip(3.5, 3.5, rows=5).move_to(RIGHT * 4.75 + UP * 0.5)
            self.play(FadeIn(code.bg), FadeIn(slip), run_time=0.5)
            texts = ["30 cm, thin crust", "mushrooms", "olives", "gluten-free"]
            for k, frac in enumerate([0.05, 0.3, 0.38, 0.46]):
                self.wait_until(v, frac)
                self.play(FadeIn(code.lines[k], shift=RIGHT * 0.2), slip.write(texts[k], 20), run_time=0.6)
            self.wait_until(v, 0.58)
            self.play(FadeIn(code.lines[4], shift=RIGHT * 0.2), slip.tick_all(),
                      FadeIn(code.line_box(4, color=HILITE, opacity=0.2)), run_time=0.8)
            self.add(code)
            self.wait_until(v, 0.7)
            cp = T("Order step by step. Bake once.", 40, FG, weight=BOLD,
                   t2c={"step by step.": C_BUILDER, "Bake once.": C_PRODUCT}).move_to(DOWN * 2.8)
            self.play(Write(cp), run_time=1.4)
        self.wait(0.8)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 5: Building it: product, builder, fluent steps, build()
# ═════════════════════════════════════════════════════════════════════
class S5BuildIt(VoiceScene):
    def construct(self):
        prod = CodeBlock(CODE_PRODUCT, 15).to_edge(LEFT, buff=0.4).shift(DOWN * 0.1)
        right_x = (prod.get_right()[0] + 7.1) / 2

        with self.voice("s5_a") as v:
            head = T("1 · the product", 26, C_PRODUCT, weight=BOLD).move_to([right_x, 3.0, 0])
            self.play(FadeIn(prod, shift=RIGHT * 0.2), FadeIn(head), run_time=1.0)
            self.wait_until(v, 0.3)
            finals = VGroup(*[tok_box(prod, i, "final", C_PRODUCT) for i in (1, 2, 3)], tok_box(prod, 0, "final", C_PRODUCT))
            self.play(LaggedStart(*[FadeIn(f) for f in finals], lag_ratio=0.2), run_time=1.0)
            self.wait_until(v, 0.55)
            pv = tok_box(prod, 5, "private Pizza(Builder b)", HILITE)
            self.play(FadeIn(pv))
            only = T("only way in:\nthe builder", 22, HILITE, line_spacing=1.1).move_to([right_x, 1.5, 0])
            self.play(FadeIn(only, shift=LEFT * 0.2))

        with self.voice("s5_b") as v:
            copy_box = prod.line_box(6, j=12, color=C_BUILDER, opacity=0.14)
            self.play(FadeIn(copy_box), FadeOut(only))
            cp_l = T("copies every choice", 22, C_BUILDER).move_to([right_x, 1.6, 0])
            self.play(FadeIn(cp_l))
            self.wait_until(v, 0.5)
            gs = prod.line_box(15, color=C_PRODUCT, opacity=0.2)
            pizza = PizzaArt(0.95).move_to([right_x, -0.6, 0])
            lk = lock(C_PRODUCT, 0.36).next_to(pizza, UR, buff=-0.15)
            self.play(FadeIn(gs), FadeIn(pizza.food()), FadeIn(lk, scale=1.3))
            self.add(pizza)
            ms = T("made once, stays made", 22, C_PRODUCT).next_to(pizza, DOWN, buff=0.3)
            self.play(FadeIn(ms))

        steps = CodeBlock(CODE_STEPS, 15).to_edge(LEFT, buff=0.4).shift(DOWN * 0.1)
        with self.voice("s5_c") as v:
            wipe(self, 0.5)
            head = T("2 · the builder", 26, C_BUILDER, weight=BOLD).move_to([right_x + 0.4, 3.0, 0])
            self.play(FadeIn(steps.bg), *[FadeIn(steps.lines[i]) for i in range(len(steps.lines))], FadeIn(head),
                      run_time=0.9)
            self.add(steps)
            nested = tok_box(steps, 0, "static class Builder", C_BUILDER)
            n_l = T("nested inside Pizza", 22, C_BUILDER).move_to([right_x + 0.4, 2.2, 0])
            self.wait_until(v, 0.2)
            self.play(FadeIn(nested), FadeIn(n_l))
            self.wait_until(v, 0.55)
            req = steps.line_box(6, j=9, color=C_PRODUCT, opacity=0.16)
            r_l = T("required parts:\nsize, crust", 22, C_PRODUCT, line_spacing=1.1).move_to([right_x + 0.4, 0.9, 0])
            self.play(FadeIn(req), FadeIn(r_l, shift=LEFT * 0.2))

        with self.voice("s5_d") as v:
            dflt = tok_box(steps, 3, "cheese = true", HILITE)
            d_l = T("defaults", 22, HILITE).move_to([right_x + 0.4, -0.1, 0])
            self.play(FadeIn(dflt), FadeIn(d_l))
            self.wait_until(v, 0.3)
            meth = VGroup(*[tok_box(steps, i, steps.src_lines[i].split("(")[0].split()[-1] + "()", C_BUILDER, opacity=0.15)
                            for i in range(11, 16)])
            self.play(LaggedStart(*[FadeIn(m) for m in meth], lag_ratio=0.15), run_time=1.0)
            self.wait_until(v, 0.62)
            rets = VGroup(*[tok_box(steps, i, "return this;", HILITE, opacity=0.25) for i in range(11, 16)])
            rt_l = C("return this", 24, HILITE, weight=BOLD).move_to([right_x + 0.4, -1.6, 0])
            self.play(LaggedStart(*[FadeIn(r) for r in rets], lag_ratio=0.12), FadeIn(rt_l), run_time=1.0)

        with self.voice("s5_e") as v:
            wipe(self, 0.5)
            code = CodeBlock(CODE_CLIENT, 26).move_to(LEFT * 1.6 + UP * 0.4)
            self.play(FadeIn(code), run_time=0.6)
            token = mini_slip()
            token.move_to([code.bg.get_right()[0] + 1.3, code.lines[0].get_center()[1], 0])
            tl = T("the same builder", 20, C_BUILDER).next_to(token, RIGHT, buff=0.2)
            self.play(FadeIn(token, scale=0.6), FadeIn(tl))
            for k in (1, 2, 3):
                self.wait_until(v, 0.12 + 0.13 * k)
                hl = code.line_box(k, color=C_BUILDER, opacity=0.2)
                self.play(FadeIn(hl, run_time=0.25),
                          token.animate.move_to([token.get_center()[0], code.lines[k].get_center()[1], 0]),
                          tl.animate.next_to([token.get_center()[0] + 0.375, code.lines[k].get_center()[1], 0], RIGHT,
                                             buff=0.2), run_time=0.5)
                self.play(FadeOut(hl), run_time=0.25)
            self.wait_until(v, 0.75)
            fl = T("fluent style: each call returns the builder", 26, FG, t2c={"fluent style:": C_BUILDER})
            fl.move_to(DOWN * 2.6)
            self.play(FadeIn(fl, shift=UP * 0.15))

        build = CodeBlock(CODE_BUILD, 17).move_to(UP * 2.05)
        with self.voice("s5_f") as v:
            wipe(self, 0.5)
            self.play(FadeIn(build, shift=DOWN * 0.2), run_time=0.7)
            self.add(build)
            self.wait_until(v, 0.18)
            one = T("the one moment the order is complete", 24, HILITE).next_to(build, DOWN, buff=0.3)
            self.play(FadeIn(one, shift=UP * 0.1))
            self.wait_until(v, 0.42)
            c1 = build.line_box(1, j=2, color=HILITE, opacity=0.18)
            self.play(FadeIn(c1))
            self.wait_until(v, 0.6)
            c2 = build.line_box(3, j=4, color=HILITE, opacity=0.18)
            self.play(FadeIn(c2))
            self.wait_until(v, 0.76)
            order = chip("60 cm, thin", C_BUILDER, 24).move_to(LEFT * 4.5 + DOWN * 1.9)
            self.play(FadeIn(order, shift=RIGHT * 0.3), FadeOut(one))
            fail = chip("IllegalStateException: size must be 20 to 45 cm", WARN, 20).move_to(RIGHT * 2.3 + DOWN * 1.9)
            self.play(order.animate.shift(RIGHT * 1.0), c1.animate.set_fill(WARN, 0.3).set_stroke(WARN), run_time=0.5)
            self.play(FadeIn(fail, shift=RIGHT * 0.2), run_time=0.6)
            nb = T("no broken pizza ever exists", 22, WARN).next_to(fail, DOWN, buff=0.25)
            self.play(FadeIn(nb))

        with self.voice("s5_g") as v:
            self.play(FadeOut(VGroup(order, fail, nb)), c1.animate.set_fill(OK, 0.18).set_stroke(OK), run_time=0.5)
            good = chip("30 cm, thin", C_BUILDER, 24).move_to(LEFT * 4.5 + DOWN * 2.2)
            self.play(FadeIn(good, shift=RIGHT * 0.3), c2.animate.set_fill(OK, 0.18).set_stroke(OK), run_time=0.6)
            ret = build.line_box(5, color=C_PRODUCT, opacity=0.3)
            self.wait_until(v, 0.3)
            self.play(FadeIn(ret))
            pizza = PizzaArt(1.0).move_to(RIGHT * 1.2 + DOWN * 2.2)
            lk = lock(C_PRODUCT, 0.36).next_to(pizza, UR, buff=-0.15)
            a = arrow(good.get_right(), pizza.get_left(), FG, 4)
            self.play(GrowArrow(a), FadeIn(pizza.food(), shift=RIGHT * 0.3))
            self.add(pizza)
            self.wait_until(v, 0.7)
            imm = T("finished · immutable", 24, C_PRODUCT, weight=BOLD).next_to(pizza, RIGHT, buff=0.5)
            self.play(FadeIn(lk, scale=1.4), FadeIn(imm))
        self.wait(0.6)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 6: The GoF builder (Director) vs the fluent builder
# ═════════════════════════════════════════════════════════════════════
class S6GoF(VoiceScene):
    def construct(self):
        with self.voice("s6_a") as v:
            bl = role_box("Fluent builder", "Joshua Bloch, Effective Java", C_BUILDER, 5.0).move_to(LEFT * 3.4 + UP * 0.3)
            gof = role_box("GoF builder", "Gang of Four, 1994", C_DIRECTOR, 5.0).move_to(RIGHT * 3.4 + UP * 0.3)
            self.play(FadeIn(bl, shift=UP * 0.2))
            nw = T("what we just built", 20, DIM).next_to(bl, DOWN, buff=0.25)
            self.play(FadeIn(nw))
            self.wait_until(v, 0.55)
            self.play(FadeIn(gof, shift=UP * 0.2))
            og = T("the original", 20, DIM).next_to(gof, DOWN, buff=0.25)
            self.play(FadeIn(og))

        intf = UMLClass("PizzaBuilder", ["size(int cm)", "crust(String type)", "topping(String name)"], color=HILITE,
                        stereotype="interface", width=3.9, size=20).move_to(UP * 1.6 + RIGHT * 1.8)
        kit = UMLClass("Kitchen", ["margherita(b)"], color=C_DIRECTOR, width=3.0, size=20).move_to(UP * 1.6 + LEFT * 4.2)
        k_role = T("Director: knows the recipe", 20, C_DIRECTOR).next_to(kit, DOWN, buff=0.2)
        uses = has_arrow(kit, intf)

        with self.voice("s6_b") as v:
            wipe(self, 0.5)
            self.play(FadeIn(intf, shift=DOWN * 0.2), run_time=0.8)
            self.wait_until(v, 0.18)
            self.play(LaggedStart(*[Indicate(m, color=HILITE) for m in intf.members], lag_ratio=0.3), run_time=1.2)
            self.wait_until(v, 0.5)
            self.play(FadeIn(kit, shift=RIGHT * 0.2), Create(uses), FadeIn(k_role))
            self.wait_until(v, 0.8)
            nk = T("…but not what's being built", 20, DIM).next_to(k_role, DOWN, buff=0.1)
            self.play(FadeIn(nk))

        with self.voice("s6_c") as v:
            uml = VGroup(intf, kit, uses, k_role, nk)
            gof_code = CodeBlock(CODE_GOF, 16).to_edge(LEFT, buff=0.4).shift(DOWN * 0.2)
            self.play(FadeOut(uml), run_time=0.5)
            self.remove(*uml.get_family())
            self.play(FadeIn(gof_code, shift=RIGHT * 0.2), run_time=0.8)
            self.add(gof_code)
            dir_box = gof_code.line_box(6, j=14, color=C_DIRECTOR, opacity=0.12)
            self.play(FadeIn(dir_box))
            rx = gof_code.get_right()[0] + 0.5
            steps = VGroup(*[C(s, 22, FG) for s in ["size(30)", 'crust("thin")', 'topping("tomato")',
                                                    'topping("mozzarella")', 'topping("basil")']])
            steps.arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to([(rx + 7.0) / 2, 0.2, 0])
            r_l = T("the recipe", 24, C_DIRECTOR, weight=BOLD).next_to(steps, UP, buff=0.35)
            self.play(FadeIn(r_l))
            for k in range(5):
                self.wait_until(v, 0.42 + 0.1 * k)
                hl = gof_code.line_box(8 + k, color=C_DIRECTOR, opacity=0.3)
                self.play(FadeIn(hl, run_time=0.2), FadeIn(steps[k], shift=RIGHT * 0.2), run_time=0.4)
                self.play(FadeOut(hl), run_time=0.15)

        with self.voice("s6_d") as v:
            self.play(FadeOut(VGroup(gof_code, dir_box, r_l)), steps.animate.scale(0.8).move_to(UP * 2.4 + LEFT * 3.7),
                      run_time=0.7)
            self.remove(*gof_code.get_family())
            use = CodeBlock(CODE_GOF_USE, 16).move_to(DOWN * 1.6 + LEFT * 2.6)
            mk = chip("PizzaMaker", C_BUILDER, 22).move_to(UP * 2.9 + RIGHT * 1.9)
            mc = chip("MenuCard", C_MENU, 22).move_to(UP * 1.4 + RIGHT * 1.9)
            to1 = arrow(steps.get_right(), mk.get_left(), C_DIRECTOR, 3)
            to2 = arrow(steps.get_right(), mc.get_left(), C_DIRECTOR, 3)
            self.play(FadeIn(use), run_time=0.7)
            self.add(use)
            self.wait_until(v, 0.12)
            self.play(FadeIn(use.line_box(2, j=4, color=C_BUILDER, opacity=0.15)), GrowArrow(to1), FadeIn(mk))
            pizza = PizzaArt(0.6, toppings=(), gf=False).next_to(mk, RIGHT, buff=0.9)
            basil = VGroup(*[Ellipse(width=0.24, height=0.13).set_fill("#3E8E41", 1).set_stroke(width=0).move_to(
                pizza.get_center() + 0.32 * np.array([np.cos(a), np.sin(a), 0])) for a in (0.5, 2.6, 4.6)])
            a1 = arrow(mk.get_right(), pizza.get_left(), C_BUILDER, 3)
            self.play(GrowArrow(a1), FadeIn(pizza.food()), FadeIn(basil))
            self.add(pizza)
            self.wait_until(v, 0.4)
            self.play(FadeIn(use.line_box(6, j=8, color=C_MENU, opacity=0.15)), GrowArrow(to2), FadeIn(mc))
            txt = VGroup(T("Margherita", 18, INK, weight=BOLD), T("30 cm, thin crust,", 15, INK),
                         T("tomato, mozzarella, basil", 15, INK)).arrange(DOWN, buff=0.06, aligned_edge=LEFT)
            paper = RoundedRectangle(width=txt.width + 0.35, height=txt.height + 0.3, corner_radius=0.08)
            paper.set_fill(PAPER, 1).set_stroke(C_MENU, 3)
            menu_card = VGroup(paper, txt.move_to(paper)).next_to(mc, RIGHT, buff=0.5)
            a2 = arrow(mc.get_right(), menu_card.get_left(), C_MENU, 3)
            self.play(GrowArrow(a2), FadeIn(menu_card))
            self.wait_until(v, 0.72)
            same = T("same recipe,\ndifferent products", 28, HILITE, weight=BOLD, line_spacing=1.1)
            same.move_to(RIGHT * 4.4 + DOWN * 1.6)
            self.play(Write(same), run_time=1.0)

        with self.voice("s6_e") as v:
            wipe(self, 0.5)
            p1 = card("GoF builder", ["one construction process", "→ different products", "(Director + Builder interface)"],
                      C_DIRECTOR, 5.6, 22)
            p2 = card("Fluent builder", ["one object, many options", "→ readable and safe", "(modern Java: the usual one)"],
                      C_BUILDER, 5.6, 22)
            VGroup(p1, p2).arrange(RIGHT, buff=0.6).move_to(UP * 0.2)
            self.wait_until(v, 0.1)
            self.play(FadeIn(p1, shift=UP * 0.2))
            self.wait_until(v, 0.42)
            self.play(FadeIn(p2, shift=UP * 0.2))
            self.wait_until(v, 0.8)
            star = SurroundingRectangle(p2, buff=0.12, corner_radius=0.18, stroke_color=HILITE, stroke_width=4)
            self.play(Create(star))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 7: A realistic example: the JDK's HttpRequest
# ═════════════════════════════════════════════════════════════════════
class S7HttpRequest(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_HTTP, 16).to_edge(LEFT, buff=0.35).shift(UP * 1.3)
        req = RequestCard([("uri", "/orders"), ("header", "Content-Type"), ("timeout", "10 s"), ("method", "POST + body")],
                          width=3.6).move_to(RIGHT * 5.15 + UP * 1.1)

        with self.voice("s7_a") as v:
            jdk = chip("java.net.http · Java 11", C_FACTORY, 22).to_edge(UP, buff=0.35)
            self.play(FadeIn(jdk, shift=DOWN * 0.2))
            self.wait_until(v, 0.4)
            self.play(FadeIn(code.bg), FadeIn(code.lines[0], shift=RIGHT * 0.2), FadeIn(req))

        with self.voice("s7_b") as v:
            for k, frac in enumerate([0.12, 0.26, 0.4, 0.55]):
                self.wait_until(v, frac)
                hl = code.line_box(k + 1, color=C_BUILDER, opacity=0.2)
                self.play(FadeIn(code.lines[k + 1], shift=RIGHT * 0.2), FadeIn(hl, run_time=0.3), req.fill(k),
                          run_time=0.6)
                self.play(FadeOut(hl), run_time=0.2)
            self.play(FadeIn(code.lines[5], shift=RIGHT * 0.2), run_time=0.4)
            self.add(code)
            self.wait_until(v, 0.75)
            named = T("named parts, only the ones you need", 24, C_BUILDER).next_to(code, DOWN, buff=0.35)
            named.align_to(code, LEFT)
            self.play(FadeIn(named, shift=UP * 0.1))

        with self.voice("s7_c") as v:
            self.play(FadeOut(named), run_time=0.3)
            self.wait_until(v, 0.2)
            strike = Line(code.lines[1].get_left(), code.lines[1].get_right(), stroke_color=WARN, stroke_width=4)
            self.play(Create(strike), code.lines[1].animate.set_opacity(0.35), req.rowm[0].animate.set_opacity(0.2))
            self.wait_until(v, 0.45)
            bh = code.line_box(5, color=HILITE, opacity=0.25)
            ex = chip("IllegalStateException", WARN, 22).next_to(code, DOWN, buff=0.4).align_to(code, LEFT)
            nw = T("instead of a request to nowhere", 22, WARN).next_to(ex, RIGHT, buff=0.3)
            self.play(FadeIn(bh))
            self.play(FadeIn(ex, shift=UP * 0.1), FadeIn(nw))

        with self.voice("s7_d") as v:
            self.play(FadeOut(VGroup(strike, ex, nw)), code.lines[1].animate.set_opacity(1),
                      req.rowm[0].animate.set_opacity(1), bh.animate.set_fill(C_PRODUCT, 0.2).set_stroke(C_PRODUCT),
                      req.panel.animate.set_stroke(C_PRODUCT), req.title.animate.set_color(C_PRODUCT), run_time=0.7)
            lk = lock(C_PRODUCT, 0.4).next_to(req.panel, UR, buff=-0.2)
            self.play(FadeIn(lk, scale=1.4))
            self.wait_until(v, 0.35)
            threads = VGroup(*[chip(f"thread {k}", FG, 16, mono=False, fill=0.06) for k in (1, 2, 3)])
            threads.arrange(RIGHT, buff=0.15).next_to(req, DOWN, buff=1.0).set_x(4.75)
            links = VGroup(*[arrow(t.get_top(), req.get_bottom(), DIM, 2.5, buff=0.08) for t in threads])
            self.play(LaggedStart(*[AnimationGroup(FadeIn(t), GrowArrow(a)) for t, a in zip(threads, links)],
                                  lag_ratio=0.25), run_time=1.2)
            self.wait_until(v, 0.7)
            again = T("send it again and again", 22, C_PRODUCT).next_to(threads, DOWN, buff=0.3)
            self.play(FadeIn(again))

        with self.voice("s7_e") as v:
            wipe(self, 0.5)
            tmpl = CodeBlock(CODE_HTTP_TEMPLATE, 16).move_to(UP * 2.2)
            self.play(FadeIn(tmpl.bg), *[FadeIn(tmpl.lines[i]) for i in range(3)], run_time=0.8)
            base = RequestCard([("header", "Authorization"), ("timeout", "10 s")], width=3.3, title="base")
            base.move_to(LEFT * 4.3 + DOWN * 1.9)
            self.play(FadeIn(base), FadeIn(tmpl.line_box(0, j=2, color=C_BUILDER, opacity=0.12)), run_time=0.6)
            self.play(base.fill(0), base.fill(1), run_time=0.6)
            self.wait_until(v, 0.55)
            outs = []
            for k, (name, uri) in enumerate([("orders", "/orders"), ("stock", "/stock")]):
                r = RequestCard([("uri", uri), ("+ base", "header, timeout")], width=3.3, color=C_PRODUCT, title=name)
                r.move_to([1.0 + 4.1 * k, -1.9, 0])
                outs.append(r)
            a1 = arrow(base.get_right(), outs[0].get_left(), C_BUILDER, 3)
            self.play(FadeIn(tmpl.lines[4]), GrowArrow(a1), TransformFromCopy(base.panel, outs[0].panel),
                      FadeIn(outs[0].title), outs[0].fill(0), outs[0].fill(1), run_time=1.0)
            a2 = CurvedArrow(base.get_bottom() + DOWN * 0.05, outs[1].get_bottom() + DOWN * 0.05, angle=PI / 5,
                             color=C_BUILDER, stroke_width=3, tip_length=0.18)
            self.play(FadeIn(tmpl.lines[5]), FadeIn(tmpl.lines[3]), Create(a2),
                      TransformFromCopy(base.panel, outs[1].panel), FadeIn(outs[1].title), outs[1].fill(0),
                      outs[1].fill(1), run_time=1.0)
            cp = C("copy()", 22, C_BUILDER).next_to(a1, UP, buff=0.08)
            self.play(FadeIn(cp))

        with self.voice("s7_f") as v:
            wipe(self, 0.5)
            head = T("Builders all over Java", 32, FG, weight=BOLD).move_to(UP * 2.0)
            self.play(FadeIn(head))
            items = VGroup(*[chip(t, C_BUILDER, 26) for t in
                             ["StringBuilder", "Stream.builder()", "Locale.Builder", "@Builder (Lombok)"]])
            items.arrange_in_grid(2, 2, buff=(0.6, 0.5)).move_to(DOWN * 0.3)
            for k, frac in enumerate([0.12, 0.25, 0.38, 0.55]):
                self.wait_until(v, frac)
                self.play(FadeIn(items[k], scale=0.8), run_time=0.5)
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 8: Builder vs Factory vs Abstract Factory
# ═════════════════════════════════════════════════════════════════════
class S8VsFactory(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_VS, 16).move_to(UP * 1.4)
        head = T("Three creational patterns, three questions", 28, FG, weight=BOLD).to_edge(UP, buff=0.3)
        cards = [
            role_box("Which kind?", "Factory\none call → one of\nseveral classes", C_FACTORY, 3.9, 26, 19),
            role_box("Which family?", "Abstract Factory\nmatching pizza\n+ drink", C_DIRECTOR, 3.9, 26, 19),
            role_box("How?", "Builder\none object,\nstep by step", C_BUILDER, 3.9, 26, 19),
        ]
        row = VGroup(*cards).arrange(RIGHT, buff=0.4, aligned_edge=UP).move_to(DOWN * 2.05)

        with self.voice("s8_a") as v:
            self.play(FadeIn(head, shift=DOWN * 0.2))
            self.wait_until(v, 0.4)
            self.play(FadeIn(code), run_time=0.9)
            self.add(code)
            self.play(code.animate.set_opacity(0.35), run_time=0.5)

        spans = [(0, 1), (3, 6), (8, 9)]
        colors = [C_FACTORY, C_DIRECTOR, C_BUILDER]
        boxes = []
        for k, key in enumerate(["s8_b", "s8_c", "s8_d"]):
            with self.voice(key) as v:
                i, j = spans[k]
                self.play(*[code.lines[n].animate.set_opacity(1) for n in range(i, j + 1)], run_time=0.4)
                b = code.line_box(i, j=j, color=colors[k], opacity=0.14)
                boxes.append(b)
                self.play(FadeIn(b), FadeIn(cards[k], shift=UP * 0.2), run_time=0.7)
                self.wait_until(v, 0.6)
                self.play(Indicate(cards[k], color=None, scale_factor=1.05), run_time=0.8)

        with self.voice("s8_e") as v:
            self.play(FadeOut(VGroup(code, *boxes, head)), row.animate.move_to(UP * 0.8), run_time=0.8)
            cp = T("A factory picks the kind. A builder assembles the parts.", 32, FG, weight=BOLD,
                   t2c={"picks the kind.": C_FACTORY, "assembles the parts.": C_BUILDER}).move_to(DOWN * 2.0)
            self.play(Write(cp), run_time=1.6)
        self.wait(0.8)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 9: When not to use it, a misconception, and the recap
# ═════════════════════════════════════════════════════════════════════
class S9Recap(VoiceScene):
    def construct(self):
        with self.voice("s9_a") as v:
            head = T("When to skip it", 32, FG, weight=BOLD).to_edge(UP, buff=0.4)
            self.play(FadeIn(head))
            few = role_box("2–3 parameters, all required", "a plain constructor is clearer", DIM, 6.4, 26, 22)
            few.move_to(UP * 1.2)
            self.wait_until(v, 0.15)
            self.play(FadeIn(few, shift=UP * 0.2))
            self.wait_until(v, 0.7)
            extra = T("a builder = a second class to maintain", 24, WARN).next_to(few, DOWN, buff=0.35)
            self.play(FadeIn(extra, shift=UP * 0.1))

        with self.voice("s9_b") as v:
            rec = CodeBlock(CODE_RECORD, 20).move_to(DOWN * 1.9)
            self.play(FadeOut(extra), FadeIn(rec, shift=UP * 0.2), run_time=0.8)
            self.add(rec)
            self.wait_until(v, 0.5)
            d = rec.line_box(1, j=3, color=C_PRODUCT, opacity=0.15)
            dl = T("extra constructor = a default (cheese on)", 20, C_PRODUCT).next_to(rec, DOWN, buff=0.2)
            self.play(FadeIn(d), FadeIn(dl))

        with self.voice("s9_c") as v:
            wipe(self, 0.5)
            mis = T("Misconception: “a builder makes it immutable”", 30, WARN, weight=BOLD).move_to(UP * 2.4)
            self.play(FadeIn(mis, shift=DOWN * 0.2))
            self.wait_until(v, 0.4)
            needs = VGroup(*[VGroup(check(C_PRODUCT, 28), T(t, 26, FG)).arrange(RIGHT, buff=0.25) for t in
                             ["final fields", "no setters", "its own copies of lists"]])
            needs.arrange(DOWN, buff=0.4, aligned_edge=LEFT).move_to(DOWN * 0.1)
            nl = T("the product still needs:", 24, DIM).next_to(needs, UP, buff=0.45)
            self.play(FadeIn(nl))
            for k, frac in enumerate([0.55, 0.65, 0.78]):
                self.wait_until(v, frac)
                self.play(FadeIn(needs[k], shift=RIGHT * 0.2), run_time=0.5)

        with self.voice("s9_d") as v:
            wipe(self, 0.5)
            head = T("Reach for a builder when…", 32, C_PRODUCT, weight=BOLD).move_to(UP * 2.2)
            self.play(FadeIn(head))
            items = VGroup(*[VGroup(check(C_PRODUCT, 28), T(t, 26, FG)).arrange(RIGHT, buff=0.25) for t in
                             ["many optional parts", "several parameters of the same type",
                              "rules to check before the object exists"]])
            items.arrange(DOWN, buff=0.45, aligned_edge=LEFT).move_to(DOWN * 0.2)
            for k, frac in enumerate([0.25, 0.45, 0.68]):
                self.wait_until(v, frac)
                self.play(FadeIn(items[k], shift=RIGHT * 0.2), run_time=0.5)

        with self.voice("s9_e") as v:
            wipe(self, 0.5)
            bad = VGroup(chip("long constructors: unreadable", WARN, 20, mono=False, fill=0.1),
                         chip("setters: half built", WARN, 20, mono=False, fill=0.1)).arrange(DOWN, buff=0.3)
            bad.arrange(RIGHT, buff=0.5).move_to(UP * 1.5)
            self.play(LaggedStart(*[FadeIn(b, shift=RIGHT * 0.2) for b in bad], lag_ratio=0.4), run_time=1.0)
            slip = OrderSlip(2.2, 2.4, rows=3).move_to(LEFT * 4.0 + DOWN * 1.2)
            bt = chip("build()", HILITE, 24).move_to(DOWN * 1.2)
            pizza = PizzaArt(0.95).move_to(RIGHT * 4.0 + DOWN * 1.2)
            lk = lock(C_PRODUCT, 0.34).next_to(pizza, UR, buff=-0.15)
            a1 = arrow(slip.get_right(), bt.get_left(), FG, 4)
            a2 = arrow(bt.get_right(), pizza.get_left(), FG, 4)
            self.wait_until(v, 0.35)
            self.play(FadeIn(slip), run_time=0.5)
            for t in ("30 cm, thin", "mushrooms", "olives"):
                self.play(slip.write(t, 17), run_time=0.4)
            self.wait_until(v, 0.62)
            self.play(GrowArrow(a1), FadeIn(bt), slip.tick_all())
            self.wait_until(v, 0.78)
            self.play(GrowArrow(a2), FadeIn(pizza.food()), FadeIn(lk, scale=1.3))
            self.add(pizza)
            labs = VGroup(T("step by step", 20, C_BUILDER).next_to(slip, DOWN, buff=0.2),
                          T("validate", 20, HILITE).next_to(bt, DOWN, buff=0.2),
                          T("complete, immutable", 20, C_PRODUCT).next_to(pizza, DOWN, buff=0.2))
            self.play(FadeIn(labs))

        with self.voice("s9_f") as v:
            wipe(self, 0.6)
            pizza = PizzaArt(1.1).move_to(UP * 1.4)
            cp = T("Order step by step. Bake once.", 48, FG, weight=BOLD,
                   t2c={"step by step.": C_BUILDER, "Bake once.": C_PRODUCT}).move_to(DOWN * 1.2)
            self.play(FadeIn(pizza.food(), scale=0.8), run_time=0.6)
            self.add(pizza)
            self.play(Write(cp), run_time=1.6)
        self.wait(1.5)
        self.clear_all()


SCENES = ["S1Hook", "S2Telescoping", "S3Setters", "S4OrderSlip", "S5BuildIt", "S6GoF", "S7HttpRequest",
          "S8VsFactory", "S9Recap"]
