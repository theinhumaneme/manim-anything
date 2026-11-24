"""Refused Bequest — narrated explainer (ManimCE + qwen-tts voiceover).

Render one scene:   LESSON=refused-bequest .venv/bin/manim -ql --disable_caching --media_dir media/refused-bequest \
                        lessons/refused-bequest/video.py S1Hook
Render everything:  LESSON=refused-bequest ./render.sh [l|m|h|k]
Code strings are byte-identical copies of lessons/refused-bequest/outline.md.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # repo root: components.py, lesson.py
from components import *

# ═════════════════════════════════════════════════════════════════════
# Lesson palette (outline.md): one color per class / concept, everywhere
# ═════════════════════════════════════════════════════════════════════
C_BASE = "#9CC3FF"      # Car / the base class (c6)
C_FUEL = "#F4B400"      # fuel cars (c4)
C_EV = "#58C4DD"        # ElectricCar (c1)
C_REFUSE = "#FF6F61"    # refusals / crashes (bad)
C_FIX = "#83C167"       # the fix (good)
C_SHAPE = "#9A72AC"     # Rectangle / Square (c5)
C_VECTOR = C_FUEL       # Vector (c4)
C_STACK = C_EV          # Stack / History (c1)
C_EMPH = HILITE         # emphasis (hl)

# ═════════════════════════════════════════════════════════════════════
# Code (copied byte-for-byte from outline.md)
# ═════════════════════════════════════════════════════════════════════
CODE_CAR = '''class Car {
    protected double fuelLevel;

    void drive(double km) { ... }
    void refuel(double liters) { fuelLevel += liters; }
    void changeOil() { ... }
}'''

CODE_REFUSED = '''class ElectricCar extends Car {
    private double batteryLevel;

    @Override
    void refuel(double liters) {
        throw new UnsupportedOperationException("no fuel tank");
    }

    @Override
    void changeOil() { }   // nothing to change
}'''

CODE_SERVICE = '''void nightlyService(List<Car> fleet) {
    for (Car car : fleet) {
        car.refuel(40);
        car.changeOil();
    }
}'''

CODE_INSTANCEOF = '''for (Car car : fleet) {
    if (!(car instanceof ElectricCar)) {
        car.refuel(40);
        car.changeOil();
    }
}'''

CODE_SQUARE = '''class Square extends Rectangle {
    @Override
    void setWidth(int w)  { this.width = w; this.height = w; }

    @Override
    void setHeight(int h) { this.width = h; this.height = h; }
}'''

CODE_RESIZE = '''void stretch(Rectangle r) {
    r.setWidth(5);
    r.setHeight(4);
    assert r.area() == 20;   // a Square gives 16
}'''

CODE_HIERARCHY = '''abstract class Car {
    void drive(double km) { ... }
}

class FuelCar extends Car {
    private double fuelLevel;
    void refuel(double liters) { fuelLevel += liters; }
    void changeOil() { ... }
}

class ElectricCar extends Car {
    private double batteryLevel;
    void charge(double kWh) { batteryLevel += kWh; }
}'''

CODE_SERVICEABLE = '''interface Serviceable {
    void service();
}

void nightlyService(List<Serviceable> fleet) {
    for (Serviceable s : fleet) {
        s.service();
    }
}'''

CODE_STACK = '''Stack<String> history = new Stack<>();
history.push("home");
history.push("search");
history.add(0, "sneaky");   // inherited from Vector
history.remove(1);          // so is this'''

CODE_DELEGATION = '''class History {
    private final Deque<String> pages = new ArrayDeque<>();

    void push(String page) { pages.push(page); }
    String pop()           { return pages.pop(); }
    String peek()          { return pages.peek(); }
}'''

CODE_OPTIONAL = '''List<String> days = Collections.unmodifiableList(all);
days.get(0);          // fine
days.add("Funday");   // throws UnsupportedOperationException'''


# ═════════════════════════════════════════════════════════════════════
# Lesson-only helpers
# ═════════════════════════════════════════════════════════════════════
def place_top(m, x_left, top):
    return m.move_to([x_left + m.width / 2, top - m.height / 2, 0])


def sailboat(scale=1.0):
    hull = Polygon([-1.3, 0, 0], [1.3, 0, 0], [0.9, -0.5, 0], [-0.9, -0.5, 0]).set_fill("#8A5A3B", 1).set_stroke(
        "#5C3A24", 2)
    mast = Line([0, 0, 0], [0, 2.2, 0]).set_stroke(GREY_A, 4)
    sail = Polygon([0.08, 2.1, 0], [0.08, 0.2, 0], [1.1, 0.2, 0]).set_fill("#EDE7DA", 1).set_stroke(GREY_A, 1.5)
    jib = Polygon([-0.08, 1.8, 0], [-0.08, 0.2, 0], [-0.8, 0.2, 0]).set_fill("#D9D2C3", 1).set_stroke(GREY_A, 1.5)
    waves = VGroup(*[ArcBetweenPoints([x, -0.62, 0], [x + 0.6, -0.62, 0], angle=-PI / 2).set_stroke("#58C4DD", 3)
                     for x in [-1.8, -1.2, -0.6, 0, 0.6, 1.2]])
    return VGroup(waves, hull, mast, sail, jib).scale(scale)


def note(text, w=1.5, h=0.9, size=16):
    sq = Rectangle(width=w, height=h).set_fill("#FFE98A", 1).set_stroke(width=0)
    t = T(text, size, "#3A2F00", weight=BOLD, line_spacing=1.0).move_to(sq)
    return VGroup(sq, t).rotate(-4 * DEGREES)


def car_icon(color, scale=1.0):
    body = RoundedRectangle(width=1.2, height=0.4, corner_radius=0.12).set_fill(color, 0.85).set_stroke(color, 2)
    cabin = RoundedRectangle(width=0.66, height=0.32, corner_radius=0.1).set_fill(color, 0.55).set_stroke(color, 2)
    cabin.next_to(body, UP, buff=-0.04)
    wheels = VGroup(*[Circle(radius=0.13).set_fill("#1E2228", 1).set_stroke(GREY_B, 2).move_to(
        body.get_bottom() + RIGHT * dx) for dx in (-0.35, 0.35)])
    return VGroup(cabin, body, wheels).scale(scale)


def checklist(texts, color=C_EMPH, size=20):
    rows = VGroup()
    for k, t in enumerate(texts):
        circ = Circle(radius=0.24).set_fill(color, 0.2).set_stroke(color, 2.5)
        n = VGroup(circ, T(str(k + 1), size, color, weight=BOLD).move_to(circ))
        rows.add(VGroup(n, T(t, size, FG, line_spacing=1.0).next_to(n, RIGHT, buff=0.3)))
    return rows.arrange(DOWN, buff=0.36, aligned_edge=LEFT)


def row_alpha(row, o):
    circ, num = row[0]
    return [circ.animate.set_stroke(opacity=o).set_fill(opacity=0.2 * o), num.animate.set_opacity(o),
            row[1].animate.set_opacity(o)]


def page_card(label, color=GREY_A, w=2.0, h=0.55):
    r = RoundedRectangle(width=w, height=h, corner_radius=0.08).set_fill(PANEL, 1).set_stroke(color, 2.5)
    return VGroup(r, C(f'"{label}"', 18, color).move_to(r))


# ═════════════════════════════════════════════════════════════════════
# Scene 1 — Hook: the sailboat you didn't want
# ═════════════════════════════════════════════════════════════════════
class S1Hook(VoiceScene):
    def construct(self):
        will = card("Last will", ["To my nephew:", "my sailboat."], C_EMPH, width=3.4, size=22).move_to([-4.4, 1.2, 0])
        boat = sailboat(1.1).move_to([2.6, 0.6, 0])

        with self.voice("s1_a") as v:
            self.play(FadeIn(will, shift=RIGHT * 0.2))
            self.wait_until(v, 0.3)
            self.play(FadeIn(boat, shift=UP * 0.2))
            self.wait_until(v, 0.7)
            sick = T("you get seasick", 24, C_REFUSE, weight=BOLD).next_to(boat, DOWN, buff=0.4)
            self.play(FadeIn(sick))

        with self.voice("s1_b") as v:
            n = note("DO NOT\nSAIL").move_to(boat[1].get_center() + UP * 0.05)
            self.wait_until(v, 0.15)
            self.play(FadeIn(n, scale=1.4))
            self.wait_until(v, 0.55)
            crowd = VGroup(*[chip("expects a sailor", DIM, 16, mono=False, fill=0.08) for _ in range(3)])
            crowd.arrange(DOWN, buff=0.2).next_to(will, DOWN, buff=0.4)
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.1) for c in crowd], lag_ratio=0.25), FadeOut(sick))

        with self.voice("s1_c") as v:
            self.play(FadeOut(VGroup(will, boat, n, crowd)), run_time=0.6)
            car = UMLClass("Car", ["drive()", "refuel()", "changeOil()"], color=C_BASE, size=28).move_to([0, 1.7, 0])
            ev = UMLClass("ElectricCar", ["drive()", "refuel()", "changeOil()"], color=C_EV, size=28).move_to([0, -1.8, 0])
            for m in ev.members:
                m.set_opacity(0)
            inh = inherit_arrow(ev, car, C_EV, dashed=False)
            self.play(FadeIn(car))
            self.wait_until(v, 0.15)
            self.play(FadeIn(ev.box), FadeIn(ev.title), FadeIn(ev.submobjects[1]), Create(inh))
            self.add(ev)
            self.play(*[ReplacementTransform(car.members[k].copy(), ev.members[k].copy().set_opacity(1))
                        for k in range(3)], *[ev.members[k].animate.set_opacity(1) for k in range(3)], run_time=1.0)
            self.remove(*[m for m in self.mobjects if m not in (car, ev, inh)])
            self.add(car, ev, inh)
            self.wait_until(v, 0.55)
            self.play(ev.members[1].animate.set_color(C_REFUSE))
            no = T("“no!”", 26, C_REFUSE, weight=BOLD).next_to(ev, RIGHT, buff=0.4).set_y(ev.members[1].get_y())
            self.play(FadeIn(no, scale=1.3))
            prom = T("the type still promises: every car can refuel", 20, DIM).next_to(car, RIGHT, buff=0.5)
            self.wait_until(v, 0.8)
            self.play(FadeIn(prom))

        with self.voice("s1_d") as v:
            self.play(FadeOut(VGroup(car, ev, inh, no, prom)), run_time=0.6)
            title = title_card("Refused Bequest", "Inherit a promise, not just code.")
            self.play(Write(title[0]), run_time=1.1)
            self.play(FadeIn(title[1], shift=UP * 0.2))
            agenda = VGroup(*[chip(s, DIM, 18, mono=False, fill=0.08) for s in
                              ["what it looks like", "why it hurts", "how to spot it", "fix the family tree"]])
            agenda.arrange(RIGHT, buff=0.3).next_to(title, DOWN, buff=0.7)
            self.wait_until(v, 0.45)
            self.play(LaggedStart(*[FadeIn(a, shift=UP * 0.15) for a in agenda], lag_ratio=0.5),
                      run_time=max(1.0, v.remaining * 0.8))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 2 — What it looks like
# ═════════════════════════════════════════════════════════════════════
class S2Looks(VoiceScene):
    def construct(self):
        base = CodeBlock(CODE_CAR, 16)
        place_top(base, -6.9, 3.7)
        sub = CodeBlock(CODE_REFUSED, 16)
        place_top(sub, -6.9, base.get_bottom()[1] - 0.45)
        rx = 4.9

        with self.voice("s2_a") as v:
            self.play(FadeIn(base.bg), show_lines(base, range(7), lag=0.1), run_time=1.2)
            self.remove(*base.lines)
            self.add(base)
            self.wait_until(v, 0.45)
            self.play(LaggedStart(*[Indicate(base.lines[i], color=C_BASE, scale_factor=1.04) for i in (3, 4, 5, 1)],
                                  lag_ratio=0.3), run_time=1.6)

        with self.voice("s2_b") as v:
            self.wait_until(v, 0.35)
            self.play(FadeIn(sub.bg), show_lines(sub, [0, 1, 10]), run_time=0.8)
            isa = chip("is a Car… right?", C_EV, 20, mono=False).move_to([rx, sub.lines[0].get_y(), 0])
            self.play(FadeIn(isa, shift=LEFT * 0.15))

        with self.voice("s2_c") as v:
            self.play(show_lines(sub, [3, 4, 5, 6]), run_time=0.8)
            self.wait_until(v, 0.4)
            loud = sub.line_box(5, color=C_REFUSE, opacity=0.25)
            ll = chip("refuses loudly", C_REFUSE, 18, mono=False).move_to([rx, sub.lines[5].get_y() + 0.1, 0])
            self.play(FadeIn(loud), FadeIn(ll, shift=LEFT * 0.15), FadeOut(isa))

        with self.voice("s2_d") as v:
            self.play(show_lines(sub, [8, 9]), run_time=0.6)
            self.remove(*sub.lines)
            self.add(sub, loud)
            quiet = sub.line_box(9, color=C_REFUSE, opacity=0.25)
            ql = chip("refuses quietly", C_REFUSE, 18, mono=False).move_to([rx, sub.lines[9].get_y(), 0])
            self.wait_until(v, 0.1)
            self.play(FadeIn(quiet), FadeIn(ql, shift=LEFT * 0.15))
            self.wait_until(v, 0.6)
            fb = tok_box(base, 1, "fuelLevel", GREY_B, opacity=0.25)
            fl = chip("inherited, always 0", GREY_B, 18, mono=False).move_to([rx, base.lines[1].get_y(), 0])
            self.play(FadeIn(fb), FadeIn(fl, shift=LEFT * 0.15))

        with self.voice("s2_e") as v:
            self.play(FadeOut(VGroup(ll, ql, fl)), run_time=0.4)
            d = card("Refused Bequest", ["a subclass uses only some", "of what it inherits,", "and refuses the rest"],
                     C_REFUSE, width=3.9, size=20).move_to([4.95, 0.4, 0])
            self.play(FadeIn(d, shift=LEFT * 0.2))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 3 — Why it hurts
# ═════════════════════════════════════════════════════════════════════
class S3Hurts(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_SERVICE, 18)
        place_top(code, -6.9, 3.5)
        cols = [C_FUEL, C_FUEL, C_EV, C_FUEL]
        cars = VGroup(*[car_icon(c, 0.9) for c in cols]).arrange(RIGHT, buff=0.35).move_to([3.7, -0.2, 0])
        station = RoundedRectangle(width=6.4, height=2.6, corner_radius=0.15).set_stroke(DIM, 2).set_fill(opacity=0)
        station.move_to([3.7, 0.0, 0])
        st = T("nightly service", 20, DIM, weight=BOLD).next_to(station, UP, buff=0.12)
        costs = VGroup(*[chip(t, C_REFUSE, 18, mono=False) for t in ["runtime crashes", "silent lies", "instanceof checks"]])
        costs.arrange(RIGHT, buff=0.3).to_edge(DOWN, buff=0.4)

        with self.voice("s3_a") as v:
            self.play(FadeIn(code), run_time=0.8)
            self.wait_until(v, 0.35)
            self.play(Create(station), FadeIn(st), LaggedStart(*[FadeIn(c, shift=RIGHT * 0.2) for c in cars],
                                                                lag_ratio=0.15), run_time=1.2)
            self.wait_until(v, 0.7)
            self.play(Indicate(code.lines[2], color=C_EMPH), Indicate(code.lines[3], color=C_EMPH), run_time=0.9)

        with self.voice("s3_b") as v:
            ticks = VGroup()
            for k in range(2):
                self.wait_until(v, 0.12 + 0.12 * k)
                t = check(26).next_to(cars[k], UP, buff=0.15)
                ticks.add(t)
                self.play(FadeIn(t, scale=1.4), Indicate(cars[k], color=C_FIX, scale_factor=1.08), run_time=0.45)
            self.wait_until(v, 0.42)
            boom = Star(n=10, outer_radius=0.75, inner_radius=0.4).set_fill(C_REFUSE, 0.85).set_stroke(C_REFUSE, 2)
            boom.move_to(cars[2])
            ex = chip("UnsupportedOperationException", C_REFUSE, 15).next_to(station, DOWN, buff=0.25)
            self.play(FadeIn(boom, scale=0.4), Flash(cars[2], color=C_REFUSE, num_lines=12), FadeIn(ex), run_time=0.7)
            self.play(FadeIn(costs[0], shift=UP * 0.15))
            self.wait_until(v, 0.75)
            cc = T("the compiler couldn't warn you", 20, DIM).next_to(code, DOWN, buff=0.3).align_to(code, LEFT)
            self.play(FadeIn(cc))

        with self.voice("s3_c") as v:
            self.play(FadeOut(VGroup(boom, ex, cc)), run_time=0.4)
            log = VGroup(*[C(s, 17, "#7CFC9A") for s in ["car 1: oil changed ✓", "car 2: oil changed ✓",
                                                          "car 3: oil changed ✓"]]).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
            term = SurroundingRectangle(log, buff=0.25, corner_radius=0.1).set_fill("#111418", 1).set_stroke(DIM, 2)
            lg = VGroup(term, log).next_to(code, DOWN, buff=0.45).align_to(code, LEFT)
            self.wait_until(v, 0.25)
            self.play(FadeIn(lg, shift=UP * 0.15))
            self.wait_until(v, 0.6)
            q = T("?", 34, C_REFUSE, weight=BOLD).next_to(log[2], RIGHT, buff=0.25)
            nothing = T("(it did nothing)", 18, C_REFUSE).next_to(lg, DOWN, buff=0.15).align_to(lg, LEFT)
            self.play(FadeIn(q, scale=1.4), FadeIn(nothing), FadeIn(costs[1], shift=UP * 0.15))

        with self.voice("s3_d") as v:
            self.play(FadeOut(VGroup(lg, q, nothing, code, ticks)), run_time=0.5)
            guard = CodeBlock(CODE_INSTANCEOF, 18)
            place_top(guard, -6.9, 3.5)
            self.play(FadeIn(guard), run_time=0.8)
            self.wait_until(v, 0.45)
            gb = guard.line_box(1, color=C_REFUSE, opacity=0.25)
            self.play(FadeIn(gb), FadeIn(costs[2], shift=UP * 0.15))
            skip = T("skip", 18, C_EV).next_to(cars[2], UP, buff=0.15)
            self.play(FadeIn(skip))

        with self.voice("s3_e") as v:
            h2 = car_icon(GREY_A, 0.9).next_to(station, DOWN, buff=0.35).align_to(station, LEFT).shift(RIGHT * 0.4)
            hl = T("+ HydrogenCar next year", 18, GREY_A).next_to(h2, RIGHT, buff=0.3)
            self.wait_until(v, 0.35)
            self.play(FadeIn(h2, shift=RIGHT * 0.3), FadeIn(hl))
            self.wait_until(v, 0.6)
            find = chip("find every check", C_REFUSE, 18, mono=False).next_to(guard, DOWN, buff=0.35).align_to(guard, LEFT)
            self.play(FadeIn(find, shift=UP * 0.15))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 4 — The principle: Liskov Substitution (Square / Rectangle)
# ═════════════════════════════════════════════════════════════════════
class S4Liskov(VoiceScene):
    def construct(self):
        with self.voice("s4_a") as v:
            lsp = card("Liskov Substitution Principle", ["Anywhere the program expects a parent,",
                                                          "a child must work, with no surprises."], C_EMPH,
                       width=7.4, size=24).move_to([0, 0.6, 0])
            self.play(FadeIn(lsp, shift=UP * 0.2))
            sw = VGroup(chip("Car", C_BASE, 22), T("→", 30, FG), chip("ElectricCar", C_EV, 22)).arrange(RIGHT, buff=0.3)
            sw.next_to(lsp, DOWN, buff=0.5)
            self.wait_until(v, 0.5)
            self.play(FadeIn(sw))

        with self.voice("s4_b") as v:
            prom = T("A subclass must keep every promise its parent makes.", 30, C_EMPH, weight=BOLD)
            prom.next_to(sw, DOWN, buff=0.5)
            self.wait_until(v, 0.1)
            self.play(Write(prom), run_time=1.6)

        with self.voice("s4_c") as v:
            self.play(FadeOut(VGroup(lsp, sw, prom)), run_time=0.5)
            q = T("Is a square a rectangle?", 30, FG, weight=BOLD).move_to([0, 3.3, 0])
            self.play(FadeIn(q))
            self.wait_until(v, 0.25)
            geo = T("in geometry: yes", 22, C_FIX).next_to(q, DOWN, buff=0.15)
            self.play(FadeIn(geo))
            self.wait_until(v, 0.5)
            sq = CodeBlock(CODE_SQUARE, 15)
            place_top(sq, -6.9, 2.1)
            self.play(FadeIn(sq), run_time=0.8)
            self.play(FadeIn(sq.line_box(2, color=C_SHAPE, opacity=0.22)), FadeIn(sq.line_box(5, color=C_SHAPE, opacity=0.22)))

        with self.voice("s4_d") as v:
            rs = CodeBlock(CODE_RESIZE, 15)
            place_top(rs, -6.9, sq.get_bottom()[1] - 0.35)
            self.play(FadeIn(rs), run_time=0.7)
            u = 0.45
            rect = Rectangle(width=5 * u, height=4 * u).set_stroke(C_FIX, 4).set_fill(C_FIX, 0.15).move_to([4.7, 0.1, 0])
            rl = T("5 × 4 = 20", 24, C_FIX, weight=BOLD).next_to(rect, DOWN, buff=0.25)
            self.wait_until(v, 0.3)
            self.play(Create(rect), run_time=0.8)
            self.wait_until(v, 0.7)
            self.play(FadeIn(rl))

        with self.voice("s4_e") as v:
            sqr = Rectangle(width=5 * u, height=5 * u).set_stroke(C_REFUSE, 4).set_fill(C_REFUSE, 0.15).move_to([4.7, 0.1, 0])
            sql = T("a Square", 20, C_SHAPE, weight=BOLD).next_to(sqr, UP, buff=0.2)
            self.play(FadeOut(rl), ReplacementTransform(rect, sqr), FadeIn(sql), run_time=0.8)
            self.wait_until(v, 0.2)
            small = Rectangle(width=4 * u, height=4 * u).set_stroke(C_REFUSE, 4).set_fill(C_REFUSE, 0.15).move_to([4.7, 0.1, 0])
            drag = T("setHeight(4) drags the width", 18, C_REFUSE).next_to(sqr, DOWN, buff=0.25)
            self.play(Transform(sqr, small), FadeIn(drag), Indicate(rs.lines[2], color=C_REFUSE), run_time=1.0)
            self.wait_until(v, 0.45)
            al = T("4 × 4 = 16", 24, C_REFUSE, weight=BOLD).next_to(drag, DOWN, buff=0.2)
            self.play(FadeIn(al), FadeIn(rs.line_box(3, color=C_REFUSE, opacity=0.25)))

        with self.voice("s4_f") as v:
            cap = VGroup(T("Geometry: is-a ✓", 26, C_FIX, weight=BOLD), T("Behavior: is-a ✗", 26, C_REFUSE, weight=BOLD))
            cap.arrange(RIGHT, buff=1.0).to_edge(DOWN, buff=0.35)
            self.play(FadeIn(cap[0]))
            self.wait_until(v, 0.5)
            self.play(FadeIn(cap[1]))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 5 — How to spot it: five signals
# ═════════════════════════════════════════════════════════════════════
class S5Spotting(VoiceScene):
    def construct(self):
        head = T("Five signals", 32, FG, weight=BOLD).to_edge(UP, buff=0.4).to_edge(LEFT, buff=0.6)
        rows = checklist(["Overrides that throw", "Empty overrides,\ndummy values", "Unused inherited fields",
                          "instanceof checks\nin callers", "Is-a only by name"])
        rows.next_to(head, DOWN, buff=0.4).align_to(head, LEFT)
        code = CodeBlock(CODE_REFUSED, 13)
        code.move_to([3.2, 1.0, 0])
        base = CodeBlock(CODE_CAR, 13)
        base.move_to([3.2, -2.0, 0])
        foc = VGroup()

        def focus(k):
            return [a for j in range(k) for a in row_alpha(rows[j], 0.35)]

        with self.voice("s5_a") as v:
            self.play(FadeIn(head, shift=DOWN * 0.2), FadeIn(code), FadeIn(base))

        with self.voice("s5_b") as v:
            self.play(FadeIn(rows[0], shift=RIGHT * 0.2))
            foc = code.line_box(5, color=C_REFUSE, opacity=0.3)
            self.wait_until(v, 0.3)
            self.play(FadeIn(foc))

        with self.voice("s5_c") as v:
            self.play(*focus(1), FadeIn(rows[1], shift=RIGHT * 0.2), FadeOut(foc))
            foc = code.line_box(9, color=C_REFUSE, opacity=0.3)
            self.wait_until(v, 0.25)
            self.play(FadeIn(foc))

        with self.voice("s5_d") as v:
            self.play(*focus(2), FadeIn(rows[2], shift=RIGHT * 0.2), FadeOut(foc))
            foc = tok_box(base, 1, "protected double fuelLevel;", C_REFUSE)
            self.wait_until(v, 0.25)
            self.play(FadeIn(foc))

        with self.voice("s5_e") as v:
            guard = CodeBlock(CODE_INSTANCEOF, 17).move_to([3.2, 0.2, 0])
            self.play(*focus(3), FadeIn(rows[3], shift=RIGHT * 0.2), FadeOut(foc), FadeOut(code), FadeOut(base))
            self.play(FadeIn(guard))
            foc = tok_box(guard, 1, "car instanceof ElectricCar", C_REFUSE)
            self.wait_until(v, 0.4)
            self.play(FadeIn(foc))
            foc = VGroup(foc, guard)

        with self.voice("s5_f") as v:
            self.play(*focus(4), FadeIn(rows[4], shift=RIGHT * 0.2), FadeOut(foc))
            a = VGroup(chip("“I want to reuse its code”", C_REFUSE, 20, mono=False), cross(30)).arrange(RIGHT, buff=0.25)
            b = VGroup(chip("“It really is a kind of…”", C_FIX, 20, mono=False), check(30)).arrange(RIGHT, buff=0.25)
            g = VGroup(a, b).arrange(DOWN, buff=0.5, aligned_edge=LEFT).move_to([3.2, 0.4, 0])
            self.wait_until(v, 0.35)
            self.play(FadeIn(a[0]))
            self.wait_until(v, 0.6)
            self.play(FadeIn(b[0]))
            self.play(FadeIn(a[1], scale=1.3), FadeIn(b[1], scale=1.3))
            foc = g

        with self.voice("s5_g") as v:
            self.play(*[x for j in range(5) for x in row_alpha(rows[j], 1.0)], FadeOut(foc), run_time=0.5)
            n = note("Don't use\nthis!", w=2.6, h=1.6, size=24).move_to([3.4, 1.0, 0])
            cap = T("the smell, written down", 26, C_REFUSE, weight=BOLD).next_to(n, DOWN, buff=0.5)
            self.play(FadeIn(n, scale=1.2))
            self.wait_until(v, 0.35)
            self.play(FadeIn(cap))
            self.wait_until(v, 0.7)
            boat = sailboat(0.45).next_to(cap, DOWN, buff=0.45)
            self.play(FadeIn(boat))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 6 — Key insight: inherit a promise, not just code (Push Down, Extract Superclass)
# ═════════════════════════════════════════════════════════════════════
class S6PushDown(VoiceScene):
    def construct(self):
        car = UMLClass("Car", ["fuelLevel", "drive()", "refuel()", "changeOil()"], color=C_BASE, size=22)
        car.move_to([3.9, 2.0, 0])
        ev = UMLClass("ElectricCar", ["batteryLevel", "refuel()  ✗", "changeOil()  ✗"], color=C_EV, size=22)
        ev.members[1].set_color(C_REFUSE)
        ev.members[2].set_color(C_REFUSE)
        ev.move_to([5.4, -1.8, 0])
        inh_ev = inherit_arrow(ev, car, C_EV, dashed=False)

        with self.voice("s6_a") as v:
            self.play(FadeIn(car), FadeIn(ev), Create(inh_ev), run_time=0.9)
            self.wait_until(v, 0.25)
            prom = card("Inheritance is a promise", ["to every caller,", "not a way to copy code."], C_EMPH,
                        width=4.6, size=22).move_to([-4.0, 1.4, 0])
            self.play(FadeIn(prom, shift=RIGHT * 0.2))
            self.wait_until(v, 0.7)
            cp = T("Inherit a promise,\nnot just code.", 30, C_EMPH, weight=BOLD, line_spacing=1.1).next_to(prom, DOWN, buff=0.5)
            self.play(Write(cp), run_time=1.2)

        with self.voice("s6_b") as v:
            tag = chip("Push Down Method / Field", C_FIX, 20, mono=False).move_to([-4.0, -1.6, 0])
            self.play(FadeIn(tag))
            fuel = UMLClass("FuelCar", ["fuelLevel", "refuel()", "changeOil()"], color=C_FUEL, size=22)
            fuel.move_to([2.0, -1.8, 0])
            inh_f = inherit_arrow(fuel, car, C_FUEL, dashed=False)
            self.wait_until(v, 0.45)
            self.play(FadeIn(fuel.box), FadeIn(fuel.title), FadeIn(fuel.submobjects[1]), Create(inh_f),
                      *[ReplacementTransform(car.members[i].copy(), fuel.members[j]) for i, j in [(0, 0), (2, 1), (3, 2)]],
                      *[car.members[i].animate.set_opacity(0.2) for i in (0, 2, 3)], run_time=1.4)
            self.add(fuel)

        with self.voice("s6_c") as v:
            tag2 = chip("Extract Superclass", C_FIX, 20, mono=False).next_to(tag, DOWN, buff=0.3)
            self.play(FadeIn(tag2))
            new_car = UMLClass("Car", ["drive()"], color=C_BASE, stereotype="abstract", size=22).move_to([3.9, 2.0, 0])
            self.wait_until(v, 0.35)
            self.play(ReplacementTransform(car, new_car), Transform(inh_ev, inherit_arrow(ev, new_car, C_EV, dashed=False)),
                      Transform(inh_f, inherit_arrow(fuel, new_car, C_FUEL, dashed=False)), run_time=1.0)
            self.play(Indicate(new_car.members[0], color=C_BASE))

        with self.voice("s6_d") as v:
            new_ev = UMLClass("ElectricCar", ["batteryLevel", "charge()"], color=C_EV, size=22).move_to([5.4, -1.8, 0])
            new_ev.members[1].set_color(C_FIX)
            self.wait_until(v, 0.1)
            self.play(ReplacementTransform(ev, new_ev), Transform(inh_ev, inherit_arrow(new_ev, new_car, C_EV, dashed=False)),
                      run_time=1.0)
            self.wait_until(v, 0.35)
            nothing = T("nothing to refuse", 22, C_FIX, weight=BOLD).next_to(new_ev, DOWN, buff=0.25)
            self.play(FadeIn(nothing))
            self.play(FadeOut(VGroup(prom, cp, tag, tag2)), run_time=0.5)
            code = CodeBlock(CODE_HIERARCHY, 14)
            place_top(code, -6.9, 3.5)
            self.play(FadeIn(code, shift=RIGHT * 0.2), run_time=0.8)
            self.wait_until(v, 0.8)
            keeps = T("every class keeps every promise", 22, C_EMPH).next_to(code, DOWN, buff=0.3).align_to(code, LEFT)
            self.play(FadeIn(keeps))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 7 — Callers ask for what they need (Extract Interface)
# ═════════════════════════════════════════════════════════════════════
class S7Interface(VoiceScene):
    def construct(self):
        cols = [C_FUEL, C_EV, C_FUEL]
        cars = VGroup(*[car_icon(c, 1.3) for c in cols]).arrange(RIGHT, buff=0.7).move_to([3.8, 0.5, 0])
        jobs = ["refuel + oil", "charge", "refuel + oil"]

        with self.voice("s7_a") as v:
            self.play(LaggedStart(*[FadeIn(c, shift=RIGHT * 0.2) for c in cars], lag_ratio=0.2), run_time=1.0)
            q1 = T("“What kind of car are you?”", 22, DIM).move_to([3.6, 2.6, 0])
            self.play(FadeIn(q1))
            self.wait_until(v, 0.55)
            q2 = T("“Can you be serviced?”", 26, C_FIX, weight=BOLD).move_to([3.6, 2.6, 0])
            self.play(FadeOut(q1, shift=UP * 0.2), FadeIn(q2, shift=UP * 0.2))

        with self.voice("s7_b") as v:
            tag = chip("Extract Interface", C_FIX, 22, mono=False).move_to([-3.9, 3.4, 0])
            code = CodeBlock(CODE_SERVICEABLE, 17)
            place_top(code, -6.9, 2.8)
            self.play(FadeIn(tag))
            self.play(FadeIn(code.bg), show_lines(code, [0, 1, 2]), run_time=0.8)
            self.wait_until(v, 0.6)
            self.play(show_lines(code, [4, 5, 6, 7, 8]), run_time=0.8)
            self.remove(*code.lines)
            self.add(code)

        with self.voice("s7_c") as v:
            labels = VGroup()
            for k, (c, j) in enumerate(zip(cars, jobs)):
                labels.add(VGroup(C("service()", 16, cols[k]), T(j, 16, FG)).arrange(DOWN, buff=0.08).next_to(c, DOWN, buff=0.25))
            self.wait_until(v, 0.15)
            self.play(FadeIn(labels[0]), FadeIn(labels[2]), Indicate(code.lines[6], color=C_EMPH))
            self.wait_until(v, 0.55)
            self.play(FadeIn(labels[1]))
            self.wait_until(v, 0.75)
            ticks = VGroup(*[check(26).next_to(c, UP, buff=0.15) for c in cars])
            self.play(LaggedStart(*[FadeIn(t, scale=1.4) for t in ticks], lag_ratio=0.2))
            ins = chip("instanceof", C_REFUSE, 18).next_to(code, DOWN, buff=0.35).align_to(code, LEFT)
            self.play(FadeIn(ins))
            self.play(Create(strike(ins)))

        with self.voice("s7_d") as v:
            h2 = car_icon(GREY_A, 1.3).move_to([3.0, -2.2, 0])
            hl = VGroup(C("service()", 16, GREY_A), T("+ HydrogenCar", 16, GREY_A)).arrange(DOWN, buff=0.08)
            hl.next_to(h2, RIGHT, buff=0.3)
            self.wait_until(v, 0.1)
            self.play(FadeIn(h2, shift=RIGHT * 0.4), FadeIn(hl))
            unch = T("the job doesn't change ✓", 20, C_FIX).next_to(ins, RIGHT, buff=0.4)
            self.play(FadeIn(unch))
            self.wait_until(v, 0.55)
            cap = T("Depend on the capability, not the family tree.", 28, C_EMPH, weight=BOLD).to_edge(DOWN, buff=0.3)
            self.play(Write(cap), run_time=1.2)
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 8 — A real example: java.util.Stack (Replace Inheritance with Delegation)
# ═════════════════════════════════════════════════════════════════════
class S8Stack(VoiceScene):
    def construct(self):
        vec = UMLClass("Vector", ["add(int, e)", "remove(int)", "get(int)", "set(int, e)", "…"], color=C_VECTOR, size=26)
        vec.move_to([-3.6, 1.6, 0])
        stk = UMLClass("Stack", ["push()", "pop()", "peek()"], color=C_STACK, size=26).move_to([-3.6, -2.1, 0])
        inh = inherit_arrow(stk, vec, C_STACK, dashed=False)

        with self.voice("s8_a") as v:
            jl = T("java.util", 22, DIM).move_to([-3.6, 3.5, 0])
            self.play(FadeIn(jl), FadeIn(vec), FadeIn(stk), Create(inh), run_time=1.0)

        with self.voice("s8_b") as v:
            lifo = T("last in, first out", 24, C_STACK).next_to(stk, RIGHT, buff=0.4)
            self.wait_until(v, 0.2)
            self.play(Indicate(stk.members, color=C_STACK), FadeIn(lifo))
            self.wait_until(v, 0.6)
            extra = VGroup(*[C(m, 20, C_REFUSE) for m in ["+ add(int, e)", "+ remove(int)", "+ get(int)", "+ set(int, e)"]])
            extra.arrange(DOWN, buff=0.08, aligned_edge=LEFT).next_to(lifo, DOWN, buff=0.3).align_to(lifo, LEFT)
            self.play(*[TransformFromCopy(vec.members[k], extra[k]) for k in range(4)], run_time=1.2)
            inh_l = T("inherited", 18, C_REFUSE).next_to(extra, RIGHT, buff=0.25)
            self.play(FadeIn(inh_l))

        with self.voice("s8_c") as v:
            self.play(FadeOut(VGroup(vec, stk, inh, jl, lifo, extra, inh_l)), run_time=0.5)
            code = CodeBlock(CODE_STACK, 16)
            place_top(code, -6.9, 3.3)
            x = 4.6
            home = page_card("home").move_to([x, -1.6, 0])
            search = page_card("search").move_to([x, -0.95, 0])
            sneaky = page_card("sneaky", C_REFUSE).move_to([x, -2.25, 0])
            top_l = T("top", 16, DIM).next_to(search, RIGHT, buff=0.2)
            self.play(FadeIn(code.bg), FadeIn(code.lines[0]), run_time=0.5)
            self.play(FadeIn(code.lines[1]), FadeIn(home, shift=DOWN * 0.4), run_time=0.5)
            self.play(FadeIn(code.lines[2]), FadeIn(search, shift=DOWN * 0.4), FadeIn(top_l), run_time=0.5)
            self.wait_until(v, 0.2)
            self.play(FadeIn(code.lines[3]), FadeIn(sneaky, shift=RIGHT * 0.6), run_time=0.7)
            self.wait_until(v, 0.4)
            self.play(FadeIn(code.lines[4]), home.animate.shift(RIGHT * 1.3).set_opacity(0.3), run_time=0.7)
            self.remove(*code.lines)
            self.add(code)
            self.play(FadeIn(VGroup(code.line_box(3, color=C_REFUSE, opacity=0.22), code.line_box(4, color=C_REFUSE, opacity=0.22))))
            self.wait_until(v, 0.55)
            na = T("not a stack anymore", 24, C_REFUSE, weight=BOLD).move_to([x, 0.6, 0])
            self.play(FadeIn(na))
            stack_g = VGroup(home, search, sneaky, top_l, na)

        with self.voice("s8_d") as v:
            self.play(FadeOut(stack_g), run_time=0.4)
            a = VGroup(chip("Stack", C_STACK, 22), T("is a", 22, FG), chip("Vector", C_VECTOR, 22)).arrange(RIGHT, buff=0.3)
            a.move_to([3.6, 0.5, 0])
            self.play(FadeIn(a))
            self.wait_until(v, 0.3)
            self.play(Create(strike(a, C_REFUSE)))
            tag = chip("Replace Inheritance with Delegation", C_FIX, 22, mono=False).move_to([2.2, -1.2, 0])
            self.wait_until(v, 0.6)
            self.play(FadeIn(tag, scale=1.1))

        with self.voice("s8_e") as v:
            self.play(FadeOut(Group(*self.mobjects)), run_time=0.4)
            dele = CodeBlock(CODE_DELEGATION, 16)
            place_top(dele, -6.9, 3.4)
            self.play(FadeIn(dele), run_time=0.8)
            hist = chip("History", C_STACK, 22).move_to([-4.0, -1.5, 0])
            dq = chip("Deque", GREY_A, 22).move_to([-0.6, -1.5, 0])
            has = has_arrow(hist, dq, C_FIX)
            hl = T("has-a", 20, C_FIX).next_to(has, UP, buff=0.1)
            self.wait_until(v, 0.2)
            self.play(FadeIn(hist), FadeIn(dq), Create(has), FadeIn(hl))
            self.wait_until(v, 0.4)
            ex = VGroup(*[dele.line_box(i, color=C_FIX, opacity=0.2) for i in (3, 4, 5)])
            only = T("push, pop, peek. Nothing else.", 22, C_FIX).next_to(dq, RIGHT, buff=0.5)
            self.play(FadeIn(ex), FadeIn(only))
            self.wait_until(v, 0.6)
            cap = T("If the is-a is false, use has-a.", 30, C_EMPH, weight=BOLD).to_edge(DOWN, buff=0.6)
            self.play(Write(cap), run_time=1.1)
            self.wait_until(v, 0.82)
            jd = chip("JDK docs: prefer Deque", DIM, 16, mono=False, fill=0.08).next_to(cap, UP, buff=0.2).align_to(cap, RIGHT)
            self.play(FadeIn(jd))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 9 — Refusing code vs refusing the interface (and Template Method)
# ═════════════════════════════════════════════════════════════════════
class S9Strengths(VoiceScene):
    def construct(self):
        pivot = Triangle().scale(0.35).set_fill(GREY_B, 1).set_stroke(width=0).move_to([0, -0.9, 0])
        beam = Line([-3.6, 0, 0], [3.6, 0, 0]).set_stroke(GREY_A, 6).next_to(pivot, UP, buff=0)

        def pan(x, color, text, sub):
            c = card(text, [sub], color, width=4.4, size=20)
            return c.move_to([x, 1.1, 0])

        light = pan(-3.6, GREY_B, "Refuses implementation", "never calls an inherited helper")
        heavy = pan(3.6, C_REFUSE, "Refuses the interface", "throws, or does nothing")

        with self.voice("s9_a") as v:
            self.play(FadeIn(pivot), Create(beam))
            t = T("Not every refusal is equally bad.", 28, FG, weight=BOLD).to_edge(UP, buff=0.4)
            self.play(FadeIn(t))

        with self.voice("s9_b") as v:
            self.wait_until(v, 0.1)
            self.play(FadeIn(light, shift=DOWN * 0.2))
            self.wait_until(v, 0.65)
            mild = T("mild, often fine", 22, GREY_A).next_to(beam.get_start(), DOWN, buff=0.4)
            self.play(FadeIn(mild))

        with self.voice("s9_c") as v:
            self.play(FadeIn(heavy, shift=DOWN * 0.2))
            self.wait_until(v, 0.4)
            grp = VGroup(beam, light, heavy, mild)
            self.play(Rotate(VGroup(beam), angle=-10 * DEGREES, about_point=beam.get_center()),
                      light.animate.shift(UP * 0.6), heavy.animate.shift(DOWN * 0.6), mild.animate.shift(UP * 0.6),
                      run_time=1.0)
            real = T("the real smell", 26, C_REFUSE, weight=BOLD).next_to(heavy, UP, buff=0.25)
            self.play(FadeIn(real))

        with self.voice("s9_d") as v:
            self.play(FadeOut(Group(*self.mobjects)), run_time=0.5)
            head = T("Template Method: fighting the skeleton", 28, FG, weight=BOLD).to_edge(UP, buff=0.4)
            steps = VGroup(*[chip(s, C_BASE, 20) for s in ["1  open()", "2  process()", "3  close()"]])
            steps.arrange(DOWN, buff=0.45, aligned_edge=LEFT).move_to([-3.2, -0.2, 0])
            sk = T("base class skeleton", 18, DIM).next_to(steps, UP, buff=0.25)
            ov = VGroup(C("process() { }", 20, C_REFUSE), C('close() { throw new …; }', 20, C_REFUSE))
            ov[0].move_to([2.6, steps[1].get_y(), 0])
            ov[1].move_to([2.6, steps[2].get_y(), 0])
            ars = VGroup(*[arrow(o.get_left(), steps[k + 1].get_right(), C_REFUSE, 2.5, buff=0.15) for k, o in enumerate(ov)])
            sl = T("subclass overrides", 18, DIM).next_to(ov, UP, buff=0.25).set_y(sk.get_y())
            self.play(FadeIn(head), FadeIn(sk), LaggedStart(*[FadeIn(s) for s in steps], lag_ratio=0.2), run_time=1.0)
            self.wait_until(v, 0.35)
            self.play(FadeIn(sl), LaggedStart(*[AnimationGroup(FadeIn(o), GrowArrow(a)) for o, a in zip(ov, ars)],
                                              lag_ratio=0.3), run_time=1.2)
            self.wait_until(v, 0.7)
            w = T("the skeleton is wrong for them", 24, C_REFUSE, weight=BOLD).to_edge(DOWN, buff=0.7)
            self.play(FadeIn(w, shift=UP * 0.15))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 10 — When it's acceptable
# ═════════════════════════════════════════════════════════════════════
class S10Acceptable(VoiceScene):
    def construct(self):
        head = T("When is a little refusal acceptable?", 32, FG, weight=BOLD).to_edge(UP, buff=0.4)

        with self.voice("s10_a") as v:
            self.play(FadeIn(head, shift=DOWN * 0.2))

        with self.voice("s10_b") as v:
            seat = RoundedRectangle(width=1.6, height=0.45, corner_radius=0.1).set_fill("#8A5A3B", 1).set_stroke(width=0)
            back = RoundedRectangle(width=1.6, height=1.0, corner_radius=0.15).set_fill("#6B4530", 1).set_stroke(width=0)
            back.next_to(seat, UP, buff=-0.05)
            arms = VGroup(*[RoundedRectangle(width=0.3, height=0.8, corner_radius=0.1).set_fill("#5C3A24", 1)
                            .set_stroke(width=0).next_to(seat, s, buff=-0.05).shift(UP * 0.15) for s in (LEFT, RIGHT)])
            chair = VGroup(back, seat, arms).scale(1.3).move_to([-3.8, 1.2, 0])
            c1 = card("Harmless", ["an inherited method you", "don't need, no caller relies on"], C_FIX, width=4.8, size=21)
            c1.next_to(chair, DOWN, buff=0.4)
            self.play(FadeIn(chair, shift=UP * 0.2))
            self.wait_until(v, 0.2)
            self.play(FadeIn(c1))

        with self.voice("s10_c") as v:
            hook = CodeBlock("void onStart() { }   // optional", 20).move_to([3.4, 1.2, 0])
            c2 = card("Documented hook", ["the base class says", "it's optional"], C_FIX, width=4.4, size=21)
            c2.next_to(hook, DOWN, buff=0.4)
            self.play(FadeIn(hook), FadeIn(c2))

        with self.voice("s10_d") as v:
            code = CodeBlock(CODE_OPTIONAL, 19).move_to([0, -2.6, 0])
            self.play(FadeOut(VGroup(chair, c1, hook, c2)), run_time=0.4)
            code.move_to([0, 0.6, 0])
            self.play(FadeIn(code), run_time=0.8)
            self.wait_until(v, 0.3)
            ok = code.line_box(1, color=C_FIX, opacity=0.22)
            warn = code.line_box(2, color=C_FUEL, opacity=0.25)
            self.play(FadeIn(ok))
            self.play(FadeIn(warn))
            self.wait_until(v, 0.55)
            lab = T("documented trade-off, but it can still surprise a caller", 24, C_FUEL).next_to(code, DOWN, buff=0.4)
            self.play(FadeIn(lab))

        with self.voice("s10_e") as v:
            q = chip("Can every caller trust the parent's promise?", C_EMPH, 24, mono=False).to_edge(DOWN, buff=0.6)
            self.wait_until(v, 0.25)
            self.play(FadeIn(q, shift=UP * 0.15))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 11 — Recap
# ═════════════════════════════════════════════════════════════════════
class S11Recap(VoiceScene):
    def construct(self):
        def row(label, color, items):
            l = T(label, 28, color, weight=BOLD)
            cs = VGroup(*[chip(t, color, 18, mono=False, fill=0.12) for t in items]).arrange(RIGHT, buff=0.2)
            return VGroup(l, cs)

        spot = row("Spot it", C_REFUSE, ["throws", "does nothing", "unused fields", "breaks Liskov"])
        fix1 = row("is-a real", C_FIX, ["Push Down", "Extract Superclass", "Extract Interface"])
        fix2 = row("is-a false", C_FIX, ["Replace Inheritance with Delegation"])
        rows = VGroup(spot, fix1, fix2).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        lx = -6.6
        for r in rows:
            r[0].move_to([lx, r.get_y(), 0], aligned_edge=LEFT)
            r[1].move_to([lx + 2.6, r.get_y(), 0], aligned_edge=LEFT)
        rows.move_to(DOWN * 0.1)

        with self.voice("s11_a") as v:
            d = T("A subclass that doesn't want what it inherits.", 28, FG).to_edge(UP, buff=0.6)
            self.play(FadeIn(d, shift=DOWN * 0.2))
            self.wait_until(v, 0.3)
            self.play(FadeIn(spot[0]))
            for k, frac in enumerate([0.4, 0.5, 0.62, 0.82]):
                self.wait_until(v, frac)
                self.play(FadeIn(spot[1][k], shift=RIGHT * 0.2), run_time=0.35)

        with self.voice("s11_b") as v:
            self.play(FadeIn(fix1[0]), FadeIn(fix1[1][0], shift=RIGHT * 0.2))
            for c, frac in zip([fix1[1][1], fix1[1][2]], [0.25, 0.45]):
                self.wait_until(v, frac)
                self.play(FadeIn(c, shift=RIGHT * 0.2), run_time=0.4)
            self.wait_until(v, 0.65)
            self.play(FadeIn(fix2, shift=RIGHT * 0.2))

        with self.voice("s11_c") as v:
            self.play(FadeOut(VGroup(d, rows)), run_time=0.6)
            boat = sailboat(0.7).move_to(UP * 1.9)
            l1 = T("If you'd refuse it, don't inherit it.", 32, DIM)
            l2 = T("Inherit a promise, not just code.", 42, C_EMPH, weight=BOLD)
            VGroup(l1, l2).arrange(DOWN, buff=0.4).move_to(DOWN * 1.2)
            self.play(FadeIn(boat, shift=UP * 0.2), FadeIn(l1))
            self.wait_until(v, 0.45)
            self.play(Write(l2), run_time=1.3)
        self.wait(1.5)
        self.clear_all()


SCENES = ["S1Hook", "S2Looks", "S3Hurts", "S4Liskov", "S5Spotting", "S6PushDown", "S7Interface", "S8Stack",
          "S9Strengths", "S10Acceptable", "S11Recap"]
