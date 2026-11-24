"""Strategy Pattern: narrated explainer (ManimCE + qwen-tts voiceover).

Render one scene:   LESSON=strategy-pattern .venv/bin/manim -ql --disable_caching --media_dir media/strategy-pattern \
                        lessons/strategy-pattern/video.py S1Hook
Render everything:  LESSON=strategy-pattern ./render.sh [l|m|h|k]
Code strings are byte-identical copies of lessons/strategy-pattern/outline.md.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # repo root: components.py, lesson.py
from components import *

# ═════════════════════════════════════════════════════════════════════
# Lesson palette (outline.md): one color per strategy / role, everywhere
# ═════════════════════════════════════════════════════════════════════
C_FAST = "#F4B400"      # Fastest
C_TOLLS = "#58C4DD"     # AvoidTolls
C_WALK = "#83C167"      # Walking
C_BIKE = "#9A72AC"      # Cycling
C_SLOT = HILITE         # the strategy interface / socket
C_CTX = "#9CC3FF"       # the context (Navigator, Checkout)
C_LAMBDA = "#F28FAD"    # lambdas
STRAT = {"Fastest": C_FAST, "AvoidTolls": C_TOLLS, "Walking": C_WALK, "Cycling": C_BIKE}

# ═════════════════════════════════════════════════════════════════════
# Code (copied byte-for-byte from outline.md)
# ═════════════════════════════════════════════════════════════════════
CODE_NAIVE = '''enum Mode { FASTEST, AVOID_TOLLS, WALKING }

class Navigator {
    Route route(Point from, Point to, Mode mode) {
        switch (mode) {
            case FASTEST:     return fastestRoute(from, to);
            case AVOID_TOLLS: return noTollRoute(from, to);
            case WALKING:     return walkingRoute(from, to);
            default: throw new IllegalArgumentException("mode: " + mode);
        }
    }

    private Route fastestRoute(Point from, Point to) { /* 40 lines */ }
    private Route noTollRoute(Point from, Point to)  { /* 35 lines */ }
    private Route walkingRoute(Point from, Point to) { /* 30 lines */ }
}'''

CODE_NAIVE_ETA = '''Duration eta(Route r, Mode mode) {
    switch (mode) {
        case FASTEST:     return r.driveTime();
        case AVOID_TOLLS: return r.driveTime();
        case WALKING:     return r.walkTime();
        case CYCLING:     return r.bikeTime();   // easy to forget
        default: throw new IllegalArgumentException("mode: " + mode);
    }
}'''

CODE_INTERFACE = '''interface RouteStrategy {
    Route plan(Point from, Point to);
}'''

CODE_STRATEGIES = '''class Fastest implements RouteStrategy {
    public Route plan(Point from, Point to) { /* highways, live traffic */ }
}

class AvoidTolls implements RouteStrategy {
    public Route plan(Point from, Point to) { /* skip toll roads */ }
}

class Walking implements RouteStrategy {
    public Route plan(Point from, Point to) { /* paths, stairs, shortcuts */ }
}'''

CODE_CONTEXT = '''class Navigator {
    private RouteStrategy strategy;

    Navigator(RouteStrategy strategy) { this.strategy = strategy; }

    void setStrategy(RouteStrategy strategy) { this.strategy = strategy; }

    Route route(Point from, Point to) {
        return strategy.plan(from, to);
    }
}'''

CODE_CLIENT = '''Navigator nav = new Navigator(new Fastest());
nav.route(home, airport);           // highway, 25 min

nav.setStrategy(new AvoidTolls());  // the user taps "avoid tolls"
nav.route(home, airport);           // back roads, 34 min'''

CODE_CYCLING = '''class Cycling implements RouteStrategy {
    public Route plan(Point from, Point to) { /* bike lanes, no highways */ }
}'''

CODE_LAMBDA = '''@FunctionalInterface
interface RouteStrategy {
    Route plan(Point from, Point to);
}

Navigator nav = new Navigator((from, to) -> map.shortestPath(from, to));
nav.setStrategy(Planners::scenic);   // a method reference works too'''

CODE_COMPARATOR = '''List<Order> orders = loadOrders();
orders.sort(Comparator.comparing(Order::total));              // cheapest first
orders.sort(Comparator.comparing(Order::placedAt).reversed()); // newest first'''

CODE_PAYMENT = '''interface PaymentMethod {
    Receipt pay(Money amount);
}

class CardPayment implements PaymentMethod {
    private final String cardNumber;
    CardPayment(String cardNumber) { this.cardNumber = cardNumber; }
    public Receipt pay(Money amount) { /* charge the card */ }
}

class GiftCard implements PaymentMethod {
    private Money balance;
    GiftCard(Money balance) { this.balance = balance; }
    public Receipt pay(Money amount) { /* subtract from the balance */ }
}'''

CODE_CHECKOUT = '''class Checkout {
    Receipt complete(Cart cart, PaymentMethod method) {
        return method.pay(cart.total());   // never asks which method it is
    }
}

PaymentMethod chosen = switch (form.choice()) {   // the client picks, once
    case "card" -> new CardPayment(form.cardNumber());
    case "gift" -> new GiftCard(account.giftBalance());
    default     -> throw new IllegalArgumentException(form.choice());
};
checkout.complete(cart, chosen);'''


# ═════════════════════════════════════════════════════════════════════
# Helpers (lesson-specific)
# ═════════════════════════════════════════════════════════════════════
def tok(cb: CodeBlock, line: int, needle: str, nth: int = 0) -> VGroup:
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


def wipe(scene, run_time=0.7):
    if scene.mobjects:
        scene.play(*[FadeOut(m) for m in scene.mobjects], run_time=run_time)
    scene.clear()


def chip(text, color, size=20, mono=True, fill=0.18, pad=0.16, weight=BOLD):
    t = (C if mono else T)(text, size, color, weight=weight)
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


def role_box(title, sub, color, width=3.2, size=24, sub_size=18, mono=False):
    t = (C if mono else T)(title, size, color, weight=BOLD)
    s = T(sub, sub_size, FG, line_spacing=1.0) if sub else VGroup()
    content = VGroup(t, s).arrange(DOWN, buff=0.16) if sub else VGroup(t)
    box = RoundedRectangle(width=max(width, content.width + 0.5), height=content.height + 0.5, corner_radius=0.15)
    box.set_fill(color, 0.14).set_stroke(color, 3)
    content.move_to(box)
    return VGroup(box, content)


def check(color=OK, size=36):
    return C("✓", size, color, weight=BOLD)


def cross(color=WARN, size=36):
    return C("✗", size, color, weight=BOLD)


def arrow(a, b, color=GREY_B, width=3, buff=0.1, tip=0.18):
    return Arrow(a, b, buff=buff, stroke_width=width, color=color, tip_length=tip, max_tip_length_to_length_ratio=0.3)


def socket(label="RouteStrategy", width=2.6, height=1.05, size=18):
    """Dashed yellow slot that every strategy cartridge fits."""
    r = DashedVMobject(RoundedRectangle(width=width, height=height, corner_radius=0.12).set_stroke(C_SLOT, 3),
                       num_dashes=36)
    lab = C(label, size, C_SLOT, weight=BOLD).next_to(r, UP, buff=0.12)
    g = VGroup(r, lab)
    g.slot = r
    return g


def finger(color=FG):
    """A simple pointer (the user's tap)."""
    tip = Triangle().scale(0.16).set_fill(color, 1).set_stroke(width=0)
    stem = RoundedRectangle(width=0.16, height=0.42, corner_radius=0.06).set_fill(color, 1).set_stroke(width=0)
    stem.next_to(tip, DOWN, buff=-0.02)
    return VGroup(stem, tip)


class MapView(VGroup):
    """Home → airport map with three (four) routes. Coordinates in local units, scaled by `s`."""

    ROUTES = {
        "Fastest": [(-3.2, -1.6), (-2.0, -1.4), (-0.4, -0.6), (1.2, 0.3), (2.4, 1.0), (3.2, 1.6)],
        "AvoidTolls": [(-3.2, -1.6), (-3.0, -0.2), (-2.0, 0.9), (-0.6, 1.5), (1.0, 1.9), (2.2, 1.9), (3.2, 1.6)],
        "Walking": [(-3.2, -1.6), (-1.6, -2.0), (0.0, -1.7), (1.4, -1.0), (2.6, 0.2), (3.2, 1.6)],
        "Cycling": [(-3.2, -1.6), (-2.4, -0.9), (-1.0, -0.3), (0.6, 0.9), (2.0, 1.5), (3.2, 1.6)],
    }
    TIMES = {"Fastest": "25 min", "AvoidTolls": "34 min", "Walking": "2 h 10", "Cycling": "48 min"}
    LABEL_AT = {"Fastest": (0.55, DR), "AvoidTolls": (0.45, UP), "Walking": (0.62, DR), "Cycling": (0.5, UL)}

    def __init__(self, s=1.0, center=ORIGIN, **kw):
        super().__init__(**kw)
        self.s = s
        self.panel = RoundedRectangle(width=8.6 * s, height=4.9 * s, corner_radius=0.2 * s).set_fill("#232830", 1)
        self.panel.set_stroke("#4A5260", 2)
        streets = VGroup()
        for x in np.arange(-3.6, 4.2, 1.2):
            streets.add(Line([x * s, -2.3 * s, 0], [x * s, 2.3 * s, 0]))
        for y in np.arange(-1.8, 2.4, 1.2):
            streets.add(Line([-4.1 * s, y * s, 0], [4.1 * s, y * s, 0]))
        streets.set_stroke("#3A414C", 1.5)
        self.streets = streets
        self.home = self._pin("home", (-3.2, -1.6), FG)
        self.airport = self._pin("airport", (3.2, 1.6), FG)
        self.routes, self.times = {}, {}
        for name, pts in self.ROUTES.items():
            path = VMobject().set_points_smoothly([np.array([x * s, y * s, 0]) for x, y in pts])
            path.set_stroke(STRAT[name], 6 * min(1, s + 0.2))
            f, d = self.LABEL_AT[name]
            anchor = path.point_from_proportion(f)
            if name == "Fastest":
                self._toll_at = path.point_from_proportion(0.32)
            if name == "Walking":
                path = DashedVMobject(path, num_dashes=40)
            self.routes[name] = path
            t = chip(self.TIMES[name], STRAT[name], max(14, int(20 * s)), mono=False, fill=0.85)
            t[1].set_color(BG)
            t.move_to(anchor + d * 0.35 * s)
            self.times[name] = t
        toll = chip("$", C_FAST, max(12, int(16 * s)), fill=0.0)
        toll.move_to(self._toll_at + UL * 0.3 * s)
        self.toll = toll
        self.add(self.panel, self.streets, self.home, self.airport)
        # routes/labels are drawn later, so they live outside the group: shift everything together, once
        for mob in [self, *self.routes.values(), *self.times.values(), self.toll]:
            mob.shift(np.array(center))

    def _pin(self, name, xy, color):
        p = np.array([xy[0] * self.s, xy[1] * self.s, 0])
        dot = Dot(p, radius=0.13 * max(self.s, 0.6), color=color)
        ring = Circle(radius=0.22 * max(self.s, 0.6)).move_to(p).set_stroke(color, 2)
        lab = T(name, max(14, int(20 * self.s)), color).next_to(dot, LEFT if xy[1] < 0 else UP, buff=0.3)
        return VGroup(ring, dot, lab)

    def draw(self, name, run_time=1.2):
        return Create(self.routes[name], run_time=run_time)


def drill():
    body = RoundedRectangle(width=2.6, height=1.0, corner_radius=0.3).set_fill("#5B6270", 1).set_stroke("#A3ACB9", 3)
    handle = RoundedRectangle(width=0.6, height=1.5, corner_radius=0.15).set_fill("#4A5160", 1).set_stroke("#A3ACB9", 3)
    handle.next_to(body, DOWN, buff=-0.1).shift(LEFT * 0.5)
    trigger = RoundedRectangle(width=0.2, height=0.35, corner_radius=0.06).set_fill(WARN, 1).set_stroke(width=0)
    trigger.next_to(handle, RIGHT, buff=0).align_to(handle, UP).shift(DOWN * 0.15)
    chuck = Rectangle(width=0.5, height=0.55).set_fill("#2F343C", 1).set_stroke(C_SLOT, 3)
    chuck.next_to(body, RIGHT, buff=0)
    g = VGroup(handle, trigger, body, chuck)
    g.chuck = chuck
    return g


def bit(color):
    shank = Rectangle(width=0.7, height=0.2).set_fill(color, 1).set_stroke(WHITE, 1)
    flute = Polygon([0, 0.1, 0], [1.0, 0.07, 0], [1.25, 0, 0], [1.0, -0.07, 0], [0, -0.1, 0])
    flute.set_fill(color, 0.75).set_stroke(WHITE, 1)
    flute.next_to(shank, RIGHT, buff=0)
    return VGroup(shank, flute)


def strategy_cart(name, w=2.3, size=18):
    return Cartridge(name, STRAT.get(name, C_LAMBDA), width=w, height=0.9, size=size)


def plug(cart, sock):
    return cart.animate.move_to(sock.slot.get_center())


# ═════════════════════════════════════════════════════════════════════
# Scene 1: One trip, three routes
# ═════════════════════════════════════════════════════════════════════
class S1Hook(VoiceScene):
    def construct(self):
        m = MapView(1.0, center=UP * 0.55)
        with self.voice("s1_a") as v:
            self.play(FadeIn(m.panel), Create(m.streets), run_time=1.0)
            self.play(FadeIn(m.home, scale=0.6))
            self.wait_until(v, 0.45)
            self.play(FadeIn(m.airport, scale=0.6))
            self.wait_until(v, 0.75)
            q = T("route from home to the airport?", 24, DIM).next_to(m.panel, DOWN, buff=0.25)
            self.play(FadeIn(q, shift=UP * 0.1))

        with self.voice("s1_b") as v:
            self.play(FadeOut(q), run_time=0.3)
            self.wait_until(v, 0.08)
            self.play(m.draw("Fastest"), FadeIn(m.toll))
            self.play(FadeIn(m.times["Fastest"], scale=0.7))
            self.wait_until(v, 0.42)
            self.play(m.draw("AvoidTolls"))
            self.play(FadeIn(m.times["AvoidTolls"], scale=0.7))
            self.wait_until(v, 0.72)
            self.play(m.draw("Walking"))
            self.play(FadeIn(m.times["Walking"], scale=0.7))

        with self.voice("s1_c") as v:
            names = [("Fastest", "fastest"), ("AvoidTolls", "avoid tolls"), ("Walking", "walking")]
            picker = VGroup(*[chip(lbl, STRAT[n], 22, mono=False, fill=0.12) for n, lbl in names])
            picker.arrange(RIGHT, buff=0.5).move_to(DOWN * 2.85)
            self.play(LaggedStart(*[FadeIn(p, shift=UP * 0.2) for p in picker], lag_ratio=0.2), run_time=1.0)
            self.wait_until(v, 0.5)
            f = finger().next_to(picker[1], DOWN, buff=0.02).shift(UP * 0.1)
            self.play(FadeIn(f, shift=UP * 0.3))
            self.play(picker[1][0].animate.set_fill(C_TOLLS, 0.6),
                      m.routes["Fastest"].animate.set_stroke(opacity=0.2),
                      m.routes["Walking"].animate.set_stroke(opacity=0.2),
                      VGroup(m.times["Fastest"], m.times["Walking"], m.toll).animate.set_opacity(0.2), run_time=0.6)
            you = T("you choose", 26, HILITE, weight=BOLD).next_to(picker, RIGHT, buff=0.4)
            self.play(FadeIn(you, shift=LEFT * 0.2))

        with self.voice("s1_d") as v:
            self.wait_until(v, 0.15)
            wipe(self, 0.7)
            title = title_card("Strategy Pattern")
            title.add(T("Keep the what. Swap the how.", 26, DIM, t2c={"what.": C_CTX, "how.": C_SLOT}))
            title.arrange(DOWN, buff=0.3)
            self.wait_until(v, 0.6)
            self.play(Write(title[0]), run_time=1.3)
            self.play(FadeIn(title[1], shift=UP * 0.2))
        self.wait(0.8)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 2: The obvious way: a switch on the mode
# ═════════════════════════════════════════════════════════════════════
class S2Switch(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_NAIVE, 16).to_edge(LEFT, buff=0.3).shift(DOWN * 0.1)
        right_x = (code.get_right()[0] + 7.1) / 2
        cases = [(5, "Fastest", 12), (6, "AvoidTolls", 13), (7, "Walking", 14)]

        with self.voice("s2_a") as v:
            self.play(FadeIn(code.bg), FadeIn(code.lines[0], shift=RIGHT * 0.2), run_time=0.8)
            self.wait_until(v, 0.3)
            self.play(FadeIn(tok_box(code, 0, "enum Mode", C_SLOT)))
            self.wait_until(v, 0.6)
            self.play(LaggedStart(*[FadeIn(code.lines[i], shift=RIGHT * 0.2) for i in range(1, 4)], lag_ratio=0.3))
            self.play(FadeIn(tok_box(code, 3, "Mode mode", C_SLOT)))

        with self.voice("s2_b") as v:
            self.play(LaggedStart(*[FadeIn(code.lines[i], shift=RIGHT * 0.2) for i in range(4, 16)], lag_ratio=0.08),
                      run_time=1.4)
            self.add(code)
            sw = code.line_box(4, color=WARN, opacity=0.18)
            self.play(FadeIn(sw))
            for k, (ln, name, helper) in enumerate(cases):
                self.wait_until(v, 0.3 + 0.2 * k)
                a = code.line_box(ln, color=STRAT[name], opacity=0.2)
                b = code.line_box(helper, color=STRAT[name], opacity=0.2)
                self.play(FadeIn(a), FadeIn(b), run_time=0.5)

        with self.voice("s2_c") as v:
            nav = RoundedRectangle(width=3.2, height=1.0, corner_radius=0.15).set_stroke(C_CTX, 3).set_fill(C_CTX, 0.08)
            nav.move_to([right_x, -2.6, 0], aligned_edge=DOWN)
            nl = C("Navigator", 22, C_CTX, weight=BOLD).next_to(nav, DOWN, buff=0.12)
            self.play(Create(nav), FadeIn(nl))
            bars = VGroup()
            for k, (n, name, _) in enumerate([(40, "Fastest", 0), (35, "AvoidTolls", 0), (30, "Walking", 0)]):
                b = Rectangle(width=0.75, height=n * 0.075).set_fill(STRAT[name], 0.6).set_stroke(STRAT[name], 2)
                bars.add(VGroup(b, T(f"{n} lines", 16, FG).next_to(b, UP, buff=0.08)))
            bars.arrange(RIGHT, buff=0.2, aligned_edge=DOWN).move_to(nav.get_bottom() + UP * 0.15, aligned_edge=DOWN)
            for k in range(3):
                self.wait_until(v, 0.2 + 0.18 * k)
                target_h = bars.height + 0.45
                self.play(GrowFromEdge(bars[k][0], DOWN), FadeIn(bars[k][1]),
                          nav.animate.stretch_to_fit_height(max(nav.height, target_h)).align_to(nav, DOWN),
                          run_time=0.7)

        with self.voice("s2_d") as v:
            ok = VGroup(check(OK, 30), T("it works", 22, OK)).arrange(RIGHT, buff=0.12)
            ok.move_to([right_x, 3.2, 0])
            self.play(FadeIn(ok))
            self.wait_until(v, 0.5)
            knows = T("knows every\nalgorithm", 26, WARN, weight=BOLD, line_spacing=1.1)
            knows.move_to([right_x, 1.9, 0])
            self.play(FadeIn(knows, shift=DOWN * 0.1), Indicate(VGroup(nav, nl), color=WARN, scale_factor=1.05))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 3: Why it breaks: one more mode touches everything
# ═════════════════════════════════════════════════════════════════════
class S3Ripple(VoiceScene):
    def construct(self):
        with self.voice("s3_a") as v:
            req = chip("+ CYCLING", C_BIKE, 30).move_to(LEFT * 4.6 + UP * 0.2)
            self.play(FadeIn(req, scale=0.7))
            self.wait_until(v, 0.35)
            m = MapView(0.45, center=LEFT * 4.6 + DOWN * 1.75)
            self.play(FadeIn(m), m.draw("Cycling", 1.0))
            self.wait_until(v, 0.75)
            cnt = T("what do we touch?", 24, DIM).next_to(req, UP, buff=0.3)
            self.play(FadeIn(cnt))

        targets = ["enum Mode", "route() switch", "new private helper", "NavigatorTest"]
        tgs = VGroup(*[chip(t, FG, 22, fill=0.06) for t in targets]).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        tgs.move_to(RIGHT * 2.0 + UP * 0.6)
        links = VGroup(*[arrow(req.get_right(), t.get_left(), C_BIKE, 3) for t in tgs])
        with self.voice("s3_b") as v:
            for k in range(4):
                self.wait_until(v, 0.05 + 0.2 * k)
                self.play(GrowArrow(links[k]), FadeIn(tgs[k], shift=RIGHT * 0.2), run_time=0.5)
                self.play(tgs[k][0].animate.set_stroke(WARN).set_fill(WARN, 0.15), run_time=0.3)

        with self.voice("s3_c") as v:
            wipe(self, 0.5)
            eta = CodeBlock(CODE_NAIVE_ETA, 19).move_to(UP * 1.1)
            self.play(FadeIn(eta, shift=UP * 0.2), run_time=0.8)
            self.add(eta)
            self.play(FadeIn(eta.line_box(1, color=WARN, opacity=0.15)))
            self.wait_until(v, 0.35)
            cy = eta.line_box(5, color=C_BIKE, opacity=0.3)
            self.play(FadeIn(cy))
            self.wait_until(v, 0.5)
            strike = Line(eta.lines[5].get_left(), eta.lines[5].get_right(), stroke_color=WARN, stroke_width=4)
            self.play(Create(strike), eta.lines[5].animate.set_opacity(0.35))
            ex = chip("IllegalArgumentException: mode: CYCLING", WARN, 22).next_to(eta, DOWN, buff=0.45)
            when = T("at run time, in front of a user", 22, WARN).next_to(ex, DOWN, buff=0.2)
            self.wait_until(v, 0.65)
            self.play(FadeIn(ex, shift=UP * 0.1), FadeIn(when))

        with self.voice("s3_d") as v:
            wipe(self, 0.5)
            a = card("Can't test it alone", ["Walking lives inside Navigator", "test one, test them all"], WARN, 5.6, 22)
            b = card("Can't extend from outside", ["a new mode = edit Navigator", "no plug-ins, no config"], WARN, 5.6, 22)
            VGroup(a, b).arrange(RIGHT, buff=0.6).move_to(UP * 0.3)
            self.play(FadeIn(a, shift=UP * 0.2))
            self.wait_until(v, 0.5)
            self.play(FadeIn(b, shift=UP * 0.2))

        with self.voice("s3_e") as v:
            cap = T("When the how lives inside the class,\nevery new how is surgery on that class.", 30, FG,
                    weight=BOLD, line_spacing=1.15, t2c={"how": C_SLOT}).move_to(DOWN * 2.5)
            self.play(Write(cap), run_time=2.0)
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 4: The key insight: one interface, many algorithms (drill bits)
# ═════════════════════════════════════════════════════════════════════
class S4Insight(VoiceScene):
    def construct(self):
        d = drill().scale(1.5).move_to(LEFT * 3.6 + UP * 0.4)
        bits = [bit(STRAT[n]).scale(1.5) for n in ("Fastest", "AvoidTolls", "Walking")]
        mats = VGroup(*[chip(t, FG, 22, mono=False, fill=0.06) for t in ("wood", "metal", "concrete")])
        mats.arrange(DOWN, buff=0.35).move_to(RIGHT * 3.9 + UP * 0.4)
        with self.voice("s4_a") as v:
            self.play(FadeIn(d, shift=RIGHT * 0.3), run_time=0.8)
            spin = T("one job: it turns", 24, DIM).next_to(d, DOWN, buff=0.4)
            self.play(FadeIn(spin))
            self.wait_until(v, 0.5)
            self.play(LaggedStart(*[FadeIn(mm, shift=LEFT * 0.2) for mm in mats], lag_ratio=0.3), run_time=1.2)

        with self.voice("s4_b") as v:
            for k, frac in enumerate([0.05, 0.3, 0.55]):
                self.wait_until(v, frac)
                b = bits[k].move_to(d.chuck.get_right() + RIGHT * 1.0 + UP * 1.6)
                self.play(FadeIn(b, shift=DOWN * 0.3), run_time=0.4)
                self.play(b.animate.next_to(d.chuck, RIGHT, buff=0), mats[k][0].animate.set_stroke(STRAT[
                    ("Fastest", "AvoidTolls", "Walking")[k]]), run_time=0.5)
                if k < 2:
                    self.play(b.animate.shift(RIGHT * 0.6 + DOWN * 1.6).set_opacity(0), run_time=0.4)
                    self.remove(b)
            self.wait_until(v, 0.8)
            outside = T("swapped from the outside", 24, C_SLOT).next_to(spin, DOWN, buff=0.15)
            self.play(FadeIn(outside))

        with self.voice("s4_c") as v:
            wipe(self, 0.5)
            intf = CodeBlock(CODE_INTERFACE, 26).move_to(UP * 2.3)
            self.wait_until(v, 0.25)
            self.play(FadeIn(intf, shift=DOWN * 0.2))
            self.add(intf)
            self.wait_until(v, 0.7)
            pbox = tok_box(intf, 1, "plan(Point from, Point to)", C_SLOT)
            self.play(FadeIn(pbox))

        code = CodeBlock(CODE_STRATEGIES, 15).move_to(DOWN * 1.0)
        with self.voice("s4_d") as v:
            self.play(VGroup(intf, pbox).animate.scale(0.7).to_edge(UP, buff=0.3), FadeIn(code.bg), run_time=0.6)
            blocks = [(0, 2, "Fastest"), (4, 6, "AvoidTolls"), (8, 10, "Walking")]
            for k, (i, j, name) in enumerate(blocks):
                self.wait_until(v, 0.05 + 0.2 * k)
                self.play(*[FadeIn(code.lines[n], shift=RIGHT * 0.2) for n in range(i, j + 1)],
                          FadeIn(code.line_box(i, j=j, color=STRAT[name], opacity=0.1)), run_time=0.6)
            for n in (3, 7):
                self.add(code.lines[n])
            self.add(code)
            self.wait_until(v, 0.7)
            impl = VGroup(*[tok_box(code, i, "implements RouteStrategy", C_SLOT, opacity=0.15) for i in (0, 4, 8)])
            self.play(LaggedStart(*[FadeIn(b) for b in impl], lag_ratio=0.2))
            fits = T("each one fits the same socket", 24, C_SLOT).next_to(code, DOWN, buff=0.25)
            self.play(FadeIn(fits))

        with self.voice("s4_f") as v:
            wipe(self, 0.5)
            carts = VGroup(*[strategy_cart(n, 2.6, 20) for n in ("Fastest", "AvoidTolls", "Walking")])
            carts.arrange(RIGHT, buff=1.0).move_to(UP * 0.6)
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in carts], lag_ratio=0.25), run_time=1.0)
            self.wait_until(v, 0.25)
            gaps = VGroup(*[cross(DIM, 30).move_to((carts[k].get_right() + carts[k + 1].get_left()) / 2)
                            for k in range(2)])
            nk = T("they don't know each other, or the navigator", 24, DIM).next_to(carts, DOWN, buff=0.5)
            self.play(FadeIn(gaps), FadeIn(nk))
            self.wait_until(v, 0.6)
            small = T("small · focused · readable alone", 26, C_WALK, weight=BOLD).next_to(nk, DOWN, buff=0.35)
            self.play(FadeIn(small, shift=UP * 0.1))

        with self.voice("s4_e") as v:
            wipe(self, 0.5)
            nav = role_box("Navigator", "the what:\nplan a route", C_CTX, 3.4).move_to(LEFT * 4.0 + UP * 0.8)
            sock = socket().move_to(UP * 0.7 + RIGHT * 0.4)
            a = arrow(nav.get_right(), sock.slot.get_left(), C_CTX, 3)
            cart = strategy_cart("AvoidTolls", 2.4).move_to(RIGHT * 4.6 + UP * 0.7)
            how = T("the how", 24, C_SLOT).next_to(cart, DOWN, buff=0.25)
            self.play(FadeIn(nav), GrowArrow(a), FadeIn(sock), run_time=0.8)
            self.wait_until(v, 0.3)
            self.play(FadeIn(cart), FadeIn(how))
            self.play(plug(cart, sock), how.animate.next_to(sock.slot, DOWN, buff=0.25), run_time=0.8)
            self.wait_until(v, 0.6)
            cp = T("Keep the what. Swap the how.", 44, FG, weight=BOLD, t2c={"what.": C_CTX, "how.": C_SLOT})
            cp.move_to(DOWN * 2.3)
            self.play(Write(cp), run_time=1.4)
        self.wait(0.8)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 5: Building it: the context, the client, swapping, Cycling
# ═════════════════════════════════════════════════════════════════════
class S5Build(VoiceScene):
    def construct(self):
        ctx = CodeBlock(CODE_CONTEXT, 19).move_to(UP * 0.7)
        with self.voice("s5_a") as v:
            self.play(FadeIn(ctx), run_time=0.9)
            self.add(ctx)
            self.wait_until(v, 0.3)
            fb = ctx.line_box(1, color=C_SLOT, opacity=0.2)
            self.play(FadeIn(fb))
            self.wait_until(v, 0.65)
            q = T("which one? it doesn't know", 24, C_SLOT).next_to(ctx, DOWN, buff=0.3)
            self.play(FadeIn(q))

        with self.voice("s5_b") as v:
            self.play(FadeOut(q), run_time=0.3)
            c1 = ctx.line_box(3, color=C_CTX, opacity=0.18)
            self.play(FadeIn(c1))
            self.wait_until(v, 0.3)
            c2 = ctx.line_box(5, color=C_CTX, opacity=0.18)
            self.play(FadeIn(c2))
            self.wait_until(v, 0.6)
            c3 = ctx.line_box(8, color=C_SLOT, opacity=0.3)
            one = T("one line: delegate", 24, C_SLOT, weight=BOLD).next_to(ctx, DOWN, buff=0.3)
            self.play(FadeIn(c3), FadeIn(one))

        m = MapView(0.55, center=RIGHT * 4.6 + DOWN * 0.6)
        with self.voice("s5_c") as v:
            wipe(self, 0.5)
            cl = CodeBlock(CODE_CLIENT, 14).to_edge(LEFT, buff=0.3).shift(UP * 0.4)
            head = T("the client chooses", 26, FG, weight=BOLD).next_to(cl, UP, buff=0.4).align_to(cl, LEFT)
            self.play(FadeIn(head), FadeIn(cl.bg), FadeIn(cl.lines[0]), FadeIn(m), run_time=0.8)
            self.play(FadeIn(cl.line_box(0, color=C_FAST, opacity=0.18)))
            self.wait_until(v, 0.45)
            self.play(FadeIn(cl.lines[1]), m.draw("Fastest", 1.0), FadeIn(m.toll))
            self.play(FadeIn(m.times["Fastest"], scale=0.7))

        with self.voice("s5_d") as v:
            self.wait_until(v, 0.12)
            self.play(FadeIn(cl.lines[3]), FadeIn(cl.line_box(3, color=C_TOLLS, opacity=0.18)))
            self.wait_until(v, 0.35)
            self.play(FadeIn(cl.lines[4]), m.routes["Fastest"].animate.set_stroke(opacity=0.15),
                      m.times["Fastest"].animate.set_opacity(0.15), m.toll.animate.set_opacity(0.15),
                      m.draw("AvoidTolls", 1.0))
            self.play(FadeIn(m.times["AvoidTolls"], scale=0.7))
            self.add(cl)
            self.wait_until(v, 0.72)
            same = VGroup(check(OK, 26), T("Navigator unchanged", 22, OK)).arrange(RIGHT, buff=0.12)
            same.next_to(cl, DOWN, buff=0.35).align_to(cl, LEFT)
            self.play(FadeIn(same))

        client = UMLClass("Client", [], width=2.2, size=20).move_to(LEFT * 5.2 + UP * 2.2)
        nav = UMLClass("Navigator", ["route(from, to)"], color=C_CTX, width=3.2, size=20).move_to(LEFT * 1.4 + UP * 2.2)
        intf = UMLClass("RouteStrategy", ["plan(from, to)"], color=C_SLOT, stereotype="interface", width=3.4,
                        size=20).move_to(RIGHT * 3.6 + UP * 2.2)
        concs = VGroup(*[UMLClass(n, ["plan(…)"], color=STRAT[n], width=2.4, size=18)
                         for n in ("Fastest", "AvoidTolls", "Walking", "Cycling")]).arrange(RIGHT, buff=0.3)
        concs.move_to(RIGHT * 1.6 + DOWN * 0.9)
        with self.voice("s5_e") as v:
            wipe(self, 0.5)
            uses = arrow(client.get_right(), nav.get_left(), FG, 3)
            u_l = T("hands in", 16, DIM).next_to(uses, UP, buff=0.05)
            has = has_arrow(nav, intf)
            inh = VGroup(*[inherit_arrow(c, intf) for c in concs[:3]])
            self.play(FadeIn(client), FadeIn(nav), run_time=0.6)
            self.wait_until(v, 0.15)
            self.play(GrowArrow(uses), FadeIn(u_l))
            self.wait_until(v, 0.45)
            self.play(FadeIn(intf), Create(has))
            self.wait_until(v, 0.7)
            self.play(LaggedStart(*[AnimationGroup(FadeIn(c, shift=UP * 0.2), Create(a))
                                    for c, a in zip(concs[:3], inh)], lag_ratio=0.25), run_time=1.2)

        with self.voice("s5_f") as v:
            cyc = CodeBlock(CODE_CYCLING, 15).move_to(DOWN * 3.0)
            ia = inherit_arrow(concs[3], intf)
            self.play(FadeIn(concs[3], shift=UP * 0.3), Create(ia), FadeIn(cyc, shift=UP * 0.2), run_time=0.9)
            self.play(Flash(concs[3], color=C_BIKE, flash_radius=1.4))
            self.wait_until(v, 0.35)
            unch = T("unchanged", 20, OK).next_to(nav, DOWN, buff=0.2)
            self.play(FadeIn(unch), nav.box.animate.set_stroke(OK))
            self.wait_until(v, 0.75)
            tests = VGroup(*[chip("test", STRAT[n], 15, mono=False, fill=0.1).next_to(c, DOWN, buff=0.12)
                             for n, c in zip(("Fastest", "AvoidTolls", "Walking", "Cycling"), concs)])
            self.play(LaggedStart(*[FadeIn(t, shift=UP * 0.1) for t in tests], lag_ratio=0.15))

        with self.voice("s5_g") as v:
            wipe(self, 0.5)
            head = T("Design choice 1: what does a strategy see?", 30, FG, weight=BOLD).to_edge(UP, buff=0.5)
            self.play(FadeIn(head))
            sig = C("plan(Point from, Point to)", 30, C_SLOT, weight=BOLD).move_to(UP * 1.2)
            self.wait_until(v, 0.3)
            self.play(FadeIn(sig, shift=UP * 0.1))
            self.wait_until(v, 0.55)
            opts = VGroup(chip("pass more in: plan(from, to, traffic)", C_CTX, 22, fill=0.1),
                          chip("or give it its own TrafficFeed", C_CTX, 22, mono=False, fill=0.1))
            opts.arrange(DOWN, buff=0.4).move_to(DOWN * 0.8)
            self.play(LaggedStart(*[FadeIn(o, shift=UP * 0.15) for o in opts], lag_ratio=0.4), run_time=1.2)

        with self.voice("s5_h") as v:
            wipe(self, 0.5)
            head = T("Design choice 2: set once, or swap?", 30, FG, weight=BOLD).to_edge(UP, buff=0.5)
            ch = VGroup(chip("constructor: set once", C_CTX, 22, mono=False, fill=0.1),
                        chip("setStrategy(): users change their minds", C_SLOT, 22, mono=False, fill=0.1))
            ch.arrange(RIGHT, buff=0.5).move_to(UP * 1.6)
            self.play(FadeIn(head), FadeIn(ch[0]))
            self.wait_until(v, 0.2)
            self.play(FadeIn(ch[1]))
            self.wait_until(v, 0.5)
            shared = strategy_cart("Fastest", 2.4).move_to(DOWN * 2.2)
            navs = VGroup(*[chip(f"nav {k}", C_CTX, 20, fill=0.1) for k in (1, 2, 3)]).arrange(RIGHT, buff=1.2)
            navs.move_to(DOWN * 0.3)
            links = VGroup(*[arrow(n.get_bottom(), shared.get_top(), C_CTX, 2.5) for n in navs])
            sl = T("stateless → one shared instance", 22, C_FAST).next_to(shared, RIGHT, buff=0.4)
            self.play(FadeIn(navs), FadeIn(shared))
            self.play(LaggedStart(*[GrowArrow(a) for a in links], lag_ratio=0.2), FadeIn(sl))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 6: Strategies as lambdas; Comparator
# ═════════════════════════════════════════════════════════════════════
ORDERS = [("#1041", 18, "Mar 3"), ("#1042", 42, "Mar 9"), ("#1043", 7, "Mar 1"), ("#1044", 25, "Mar 7")]


def order_card(oid, total, date):
    box = RoundedRectangle(width=2.6, height=1.1, corner_radius=0.12).set_fill(PANEL, 1).set_stroke("#4A5260", 2)
    a = C(oid, 18, DIM).move_to(box.get_top() + DOWN * 0.27)
    b = T(f"€{total}", 24, FG, weight=BOLD).move_to(box.get_center() + DOWN * 0.12 + LEFT * 0.55)
    c = T(date, 18, DIM).move_to(box.get_center() + DOWN * 0.12 + RIGHT * 0.6)
    return VGroup(box, a, b, c)


class S6Lambdas(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_LAMBDA, 17).move_to(UP * 1.6)
        with self.voice("s6_a") as v:
            self.play(FadeIn(code.bg), *[FadeIn(code.lines[i]) for i in range(4)], run_time=0.9)
            self.wait_until(v, 0.35)
            one = code.line_box(2, color=C_SLOT, opacity=0.2)
            ol = T("exactly one abstract method", 22, C_SLOT).next_to(code, DOWN, buff=0.3)
            self.play(FadeIn(one), FadeIn(ol))
            self.wait_until(v, 0.7)
            self.play(FadeIn(tok_box(code, 0, "@FunctionalInterface", C_LAMBDA)))

        with self.voice("s6_b") as v:
            self.play(FadeOut(ol), FadeIn(code.lines[5], shift=RIGHT * 0.2), run_time=0.6)
            lam = tok_box(code, 5, "(from, to) -> map.shortestPath(from, to)", C_LAMBDA, opacity=0.2)
            self.play(FadeIn(lam))
            sock = socket(width=3.3).move_to(DOWN * 2.3 + RIGHT * 2.8)
            cart = strategy_cart("Fastest", 2.4).move_to(DOWN * 2.3 + LEFT * 3.6)
            self.play(FadeIn(sock), FadeIn(cart))
            self.wait_until(v, 0.3)
            lchip = chip("(from, to) -> …", C_LAMBDA, 22)
            lchip.move_to(cart)
            nc = T("no class at all", 20, C_LAMBDA).next_to(lchip, DOWN, buff=0.15)
            self.play(ReplacementTransform(cart, lchip), FadeIn(nc), run_time=0.8)
            self.play(lchip.animate.move_to(sock.slot), nc.animate.next_to(sock.slot, DOWN, buff=0.15), run_time=0.7)
            self.wait_until(v, 0.6)
            self.play(FadeIn(code.lines[6], shift=RIGHT * 0.2),
                      FadeIn(tok_box(code, 6, "Planners::scenic", C_LAMBDA, opacity=0.2)))
            self.add(code)
            self.wait_until(v, 0.8)
            same = T("Navigator still just calls plan()", 22, C_CTX).move_to(DOWN * 2.3 + LEFT * 3.4)
            self.play(FadeIn(same))

        cmp = CodeBlock(CODE_COMPARATOR, 16).move_to(UP * 2.4)
        cards = [order_card(*o) for o in ORDERS]
        for c in cards:
            c.move_to(DOWN * 1.2)
        by_total = sorted(range(4), key=lambda i: ORDERS[i][1])
        by_date = [1, 3, 0, 2]   # newest first: Mar 9, Mar 7, Mar 3, Mar 1

        def slots(order):
            xs = [-4.65 + 3.1 * k for k in range(4)]
            return {i: xs[k] for k, i in enumerate(order)}

        with self.voice("s6_c") as v:
            wipe(self, 0.5)
            self.play(FadeIn(cmp.bg), FadeIn(cmp.lines[0]), run_time=0.6)
            start = slots([0, 1, 2, 3])
            for i, c in enumerate(cards):
                c.set_x(start[i])
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in cards], lag_ratio=0.15), run_time=1.0)
            self.wait_until(v, 0.4)
            hl = cmp.line_box(1, color=C_LAMBDA, opacity=0.2)
            self.play(FadeIn(cmp.lines[1]), FadeIn(hl))
            tgt = slots(by_total)
            self.wait_until(v, 0.7)
            self.play(*[cards[i].animate.set_x(tgt[i]) for i in range(4)], run_time=1.0)
            lab = T("cheapest first", 24, C_LAMBDA).next_to(cards[by_total[0]], DOWN, buff=0.3)
            self.play(FadeIn(lab))

        with self.voice("s6_d") as v:
            self.play(FadeOut(hl), FadeOut(lab), FadeIn(cmp.lines[2]), run_time=0.5)
            self.add(cmp)
            hl2 = cmp.line_box(2, color=C_LAMBDA, opacity=0.2)
            self.play(FadeIn(hl2))
            tgt = slots(by_date)
            self.play(*[cards[i].animate.set_x(tgt[i]) for i in range(4)], run_time=1.0)
            lab = T("newest first", 24, C_LAMBDA).next_to(cards[by_date[0]], DOWN, buff=0.3)
            self.play(FadeIn(lab))
            self.wait_until(v, 0.6)
            note = T("sort() stays · the comparing rule is swapped", 24, FG,
                     t2c={"sort()": C_CTX, "comparing rule": C_LAMBDA}).move_to(DOWN * 3.2)
            self.play(FadeIn(note, shift=UP * 0.1))

        with self.voice("s6_e") as v:
            wipe(self, 0.5)
            k = card("Keep a class when the strategy has…", ["its own state", "several methods",
                                                              "a name for logs and settings"], C_SLOT, 7.0, 26)
            self.play(FadeIn(k[0]), FadeIn(k[1][0]))
            for i, frac in enumerate([0.25, 0.45, 0.65]):
                self.wait_until(v, frac)
                self.play(FadeIn(k[1][1][i], shift=RIGHT * 0.2), run_time=0.5)
            self.add(k)
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 7: A realistic example: paying at checkout
# ═════════════════════════════════════════════════════════════════════
def pay_card(title, data, color, w=3.4):
    box = RoundedRectangle(width=w, height=1.35, corner_radius=0.15).set_fill(color, 0.14).set_stroke(color, 3)
    t = C(title, 20, color, weight=BOLD).move_to(box.get_top() + DOWN * 0.38)
    d = C(data, 20, FG).move_to(box.get_bottom() + UP * 0.38)
    return VGroup(box, t, d)


class S7Payment(VoiceScene):
    def construct(self):
        C_CARD, C_GIFT = C_TOLLS, C_FAST
        with self.voice("s7_a") as v:
            panel = RoundedRectangle(width=6.0, height=3.6, corner_radius=0.2).set_fill(PANEL, 1).set_stroke("#4A5260", 2)
            panel.move_to(UP * 0.3)
            ttl = T("Checkout", 30, FG, weight=BOLD).move_to(panel.get_top() + DOWN * 0.5)
            tot = T("Total  €42.00", 28, FG).next_to(ttl, DOWN, buff=0.35)
            btns = VGroup(chip("Card", C_CARD, 26, mono=False, fill=0.15), chip("Gift card", C_GIFT, 26, mono=False, fill=0.15))
            btns.arrange(RIGHT, buff=0.6).next_to(tot, DOWN, buff=0.5)
            self.play(FadeIn(panel), FadeIn(ttl), FadeIn(tot), run_time=0.8)
            self.wait_until(v, 0.5)
            self.play(LaggedStart(*[FadeIn(b, scale=0.8) for b in btns], lag_ratio=0.3))

        code = CodeBlock(CODE_PAYMENT, 15).to_edge(LEFT, buff=0.35)
        rx = (code.get_right()[0] + 7.1) / 2
        with self.voice("s7_b") as v:
            wipe(self, 0.5)
            self.play(FadeIn(code), run_time=0.8)
            self.add(code)
            self.play(FadeIn(code.line_box(1, color=C_SLOT, opacity=0.2)))
            self.wait_until(v, 0.45)
            cp = pay_card("CardPayment", "•••• 4242", C_CARD).move_to([rx, 1.2, 0])
            self.play(FadeIn(code.line_box(5, color=C_CARD, opacity=0.2)), FadeIn(cp, shift=LEFT * 0.2))
            self.wait_until(v, 0.72)
            gc = pay_card("GiftCard", "balance €20", C_GIFT).move_to([rx, -1.2, 0])
            self.play(FadeIn(code.line_box(11, color=C_GIFT, opacity=0.2)), FadeIn(gc, shift=LEFT * 0.2))

        co = CodeBlock(CODE_CHECKOUT, 15).to_edge(LEFT, buff=0.35)
        rx2 = (co.get_right()[0] + 7.1) / 2
        with self.voice("s7_c") as v:
            wipe(self, 0.5)
            self.play(FadeIn(co.bg), *[FadeIn(co.lines[i]) for i in range(5)], run_time=0.8)
            sock = socket("PaymentMethod", 2.6, 1.0, 16).move_to([rx2, 1.6, 0])
            box = SurroundingRectangle(sock, buff=0.3, corner_radius=0.15, stroke_color=C_CTX, stroke_width=3)
            bl = C("Checkout", 20, C_CTX, weight=BOLD).next_to(box, UP, buff=0.1)
            self.play(FadeIn(sock), Create(box), FadeIn(bl))
            self.wait_until(v, 0.3)
            pc = pay_card("CardPayment", "•••• 4242", C_CARD, 2.4).scale(0.9).move_to([rx2, -1.6, 0])
            self.play(FadeIn(pc, shift=UP * 0.2), FadeIn(co.line_box(2, color=C_CTX, opacity=0.25)))
            self.play(pc.animate.move_to(sock.slot), run_time=0.8)
            rc = chip("Receipt", C_WALK, 20, mono=False, fill=0.2).next_to(box, DOWN, buff=0.4)
            self.wait_until(v, 0.6)
            self.play(FadeIn(rc, shift=DOWN * 0.2))
            na = T("never asks which", 20, C_CTX).next_to(rc, DOWN, buff=0.25)
            self.play(FadeIn(na))

        with self.voice("s7_d") as v:
            self.play(*[FadeIn(co.lines[i]) for i in range(5, 12)], run_time=0.8)
            self.add(co)
            self.wait_until(v, 0.25)
            sw = co.line_box(6, j=10, color=C_SLOT, opacity=0.15)
            edge = T("the one choice,\nat the edge", 24, C_SLOT, weight=BOLD, line_spacing=1.1)
            edge.next_to(co, DOWN, buff=0.25).align_to(co, LEFT)
            self.play(FadeIn(sw), FadeIn(edge))
            self.wait_until(v, 0.75)
            once = chip("runs once", C_SLOT, 20, mono=False, fill=0.1).next_to(edge, RIGHT, buff=0.5)
            self.play(FadeIn(once))

        with self.voice("s7_e") as v:
            wipe(self, 0.5)
            mis = VGroup(cross(WARN, 34), T("“Strategy removes every if and switch”", 28, WARN)).arrange(RIGHT, buff=0.25)
            mis.move_to(UP * 1.2)
            self.play(FadeIn(mis, shift=DOWN * 0.1))
            self.wait_until(v, 0.45)
            fact = VGroup(check(OK, 34), T("It moves the choice to one place,", 28, FG)).arrange(RIGHT, buff=0.25)
            fact2 = T("so the rest of the code can stop asking.", 28, FG)
            g = VGroup(fact, fact2).arrange(DOWN, buff=0.2, aligned_edge=LEFT).move_to(DOWN * 0.6)
            fact2.align_to(fact[1], LEFT)
            self.play(FadeIn(fact, shift=UP * 0.1))
            self.wait_until(v, 0.75)
            self.play(FadeIn(fact2, shift=UP * 0.1))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 8: Strategy vs State
# ═════════════════════════════════════════════════════════════════════
def skeleton(ctx_name, intf_name, impls, x, title, title_color):
    head = T(title, 30, title_color, weight=BOLD)
    ctx = UMLClass(ctx_name, [], width=2.9, size=18, color=C_CTX)
    intf = UMLClass(intf_name, [], stereotype="interface", width=2.6, size=18, color=C_SLOT)
    concs = VGroup(*[UMLClass(n, [], width=1.95, size=14, color=c) for n, c in impls]).arrange(RIGHT, buff=0.15)
    ctx.move_to([x - 1.55, 1.2, 0])
    intf.move_to([x + 1.6, 1.2, 0])
    concs.move_to([x, -1.1, 0])
    agg = has_arrow(ctx, intf)
    inh = VGroup(*[inherit_arrow(c, intf) for c in concs])
    head.move_to([x, 2.85, 0])
    g = VGroup(head, ctx, intf, concs, agg, inh)
    g.ctx, g.intf, g.concs = ctx, intf, concs
    return g


class S8VsState(VoiceScene):
    def construct(self):
        left = skeleton("Navigator", "RouteStrategy", [("Fastest", C_FAST), ("AvoidTolls", C_TOLLS),
                                                        ("Walking", C_WALK)], -3.55, "Strategy", C_SLOT)
        right = skeleton("VendingMachine", "State", [("NoCoinState", C_NOCOIN), ("HasCoinState", C_HASCOIN),
                                                      ("SoldOutState", C_SOLDOUT)], 3.55, "State", C_HASCOIN)
        div = DashedLine(UP * 3.3, DOWN * 3.6, stroke_color="#4A5260", stroke_width=2)
        with self.voice("s8_a") as v:
            self.play(FadeIn(left), run_time=0.9)
            self.wait_until(v, 0.35)
            self.play(FadeIn(right), Create(div), run_time=0.9)
            self.wait_until(v, 0.6)
            same = T("same shape", 24, DIM).move_to(DOWN * 2.3)
            self.play(FadeIn(same), Indicate(VGroup(left[1:], right[1:]), color=None, scale_factor=1.03))

        with self.voice("s8_b") as v:
            self.play(FadeOut(same), run_time=0.3)
            cl = chip("client", FG, 20, mono=False, fill=0.08).move_to(LEFT * 3.55 + DOWN * 2.7)
            pick = arrow(cl.get_top(), left.concs[1].get_bottom(), HILITE, 4)
            self.play(FadeIn(cl), GrowArrow(pick))
            self.play(left.concs[1].box.animate.set_fill(C_TOLLS, 0.4),
                      left.concs[0].animate.set_opacity(0.35), left.concs[2].animate.set_opacity(0.35))
            self.wait_until(v, 0.6)
            lbl = T("chosen from outside, stays put", 22, C_SLOT).next_to(cl, DOWN, buff=0.2)
            self.play(FadeIn(lbl))

        with self.voice("s8_c") as v:
            cs = right.concs
            hops = VGroup(CurvedArrow(cs[0].get_bottom() + DOWN * 0.08, cs[1].get_bottom() + DOWN * 0.08, angle=PI / 2,
                                      color=HILITE, stroke_width=3, tip_length=0.16),
                          CurvedArrow(cs[1].get_bottom() + DOWN * 0.08, cs[2].get_bottom() + DOWN * 0.08, angle=PI / 2,
                                      color=HILITE, stroke_width=3, tip_length=0.16))
            ring = SurroundingRectangle(cs[0], buff=0.08, stroke_color=HILITE, stroke_width=4)
            self.play(Create(ring))
            for k, frac in enumerate([0.3, 0.5]):
                self.wait_until(v, frac)
                self.play(Create(hops[k]), ring.animate.move_to(cs[k + 1]), run_time=0.7)
            self.wait_until(v, 0.7)
            lbl = T("changes itself, from inside", 22, C_HASCOIN).move_to(RIGHT * 3.55 + DOWN * 3.0)
            self.play(FadeIn(lbl))

        with self.voice("s8_d") as v:
            wipe(self, 0.5)
            gps = MapView(0.5, center=LEFT * 3.6 + UP * 0.5)
            self.play(FadeIn(gps), gps.draw("AvoidTolls", 0.8))
            g_l = T("you choose “avoid tolls”:\nstrategy", 24, C_SLOT, line_spacing=1.1).next_to(gps, DOWN, buff=0.3)
            self.play(FadeIn(g_l))
            self.wait_until(v, 0.45)
            tl = TrafficLight().scale(0.62).move_to(RIGHT * 3.6 + UP * 0.6)
            self.play(FadeIn(tl))
            for c in ("green", "yellow", "red"):
                self.play(tl.turn_on(c), run_time=0.35)
            t_l = T("changes on its own:\nstate", 24, C_HASCOIN, line_spacing=1.1).next_to(tl, DOWN, buff=0.3)
            t_l.align_to(g_l, UP)
            self.play(FadeIn(t_l))

        with self.voice("s8_e") as v:
            wipe(self, 0.5)
            cp = T("Strategy is chosen. State is lived.", 48, FG, weight=BOLD,
                   t2c={"chosen.": C_SLOT, "lived.": C_HASCOIN})
            self.play(Write(cp), run_time=1.6)
        self.wait(0.8)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 9: When to use it, when not, recap
# ═════════════════════════════════════════════════════════════════════
class S9Recap(VoiceScene):
    def construct(self):
        with self.voice("s9_a") as v:
            head = T("Use it when…", 32, OK, weight=BOLD).to_edge(UP, buff=0.5)
            self.play(FadeIn(head))
            items = VGroup(*[VGroup(check(OK, 28), T(t, 26, FG)).arrange(RIGHT, buff=0.25) for t in
                             ["several ways to do the same job, chosen by the user or config",
                              "the same switch on an algorithm type keeps appearing",
                              "you want to test and add algorithms without touching the context"]])
            items.arrange(DOWN, buff=0.5, aligned_edge=LEFT).move_to(UP * 0.2)
            for k, frac in enumerate([0.05, 0.45, 0.7]):
                self.wait_until(v, frac)
                self.play(FadeIn(items[k], shift=RIGHT * 0.2), run_time=0.6)

        with self.voice("s9_b") as v:
            wipe(self, 0.5)
            head = T("Skip it when…", 32, DIM, weight=BOLD).to_edge(UP, buff=0.5)
            self.play(FadeIn(head))
            a = role_box("two tiny variants that never change", "a plain if is fine", DIM, 6.5, 26, 22)
            b = role_box("a one-line algorithm", "use a lambda, not a class hierarchy", C_LAMBDA, 6.5, 26, 22)
            VGroup(a, b).arrange(DOWN, buff=0.5).move_to(DOWN * 0.1)
            self.wait_until(v, 0.1)
            self.play(FadeIn(a, shift=UP * 0.2))
            self.wait_until(v, 0.6)
            self.play(FadeIn(b, shift=UP * 0.2))

        with self.voice("s9_c") as v:
            wipe(self, 0.5)
            steps = [
                (chip("switch (mode) in the context", WARN, 22, fill=0.1), 0.0),
                (chip("one interface: RouteStrategy", C_SLOT, 22, fill=0.1), 0.28),
                (chip("one class (or lambda) per algorithm", C_TOLLS, 22, mono=False, fill=0.1), 0.42),
                (chip("client chooses · context delegates", C_CTX, 22, mono=False, fill=0.1), 0.58),
                (chip("new algorithm = new class, context unchanged", OK, 22, mono=False, fill=0.1), 0.75),
            ]
            col = VGroup(*[s for s, _ in steps]).arrange(DOWN, buff=0.45).move_to(ORIGIN)
            x = cross(WARN, 30).next_to(col[0], RIGHT, buff=0.25)
            arrs = VGroup(*[arrow(col[k].get_bottom(), col[k + 1].get_top(), DIM, 3, buff=0.06)
                            for k in range(len(col) - 1)])
            self.play(FadeIn(col[0]), FadeIn(x))
            for k in range(1, len(col)):
                self.wait_until(v, steps[k][1])
                self.play(GrowArrow(arrs[k - 1]), FadeIn(col[k], shift=DOWN * 0.1), run_time=0.6)

        with self.voice("s9_d") as v:
            wipe(self, 0.5)
            d = drill().scale(0.8).move_to(LEFT * 0.6 + UP * 1.3)
            b = bit(C_TOLLS).scale(0.8).next_to(d.chuck, RIGHT, buff=0)
            cp = T("Keep the what. Swap the how.", 48, FG, weight=BOLD,
                   t2c={"what.": C_CTX, "how.": C_SLOT}).move_to(DOWN * 1.3)
            self.play(FadeIn(d), FadeIn(b), run_time=0.6)
            self.play(Write(cp), run_time=1.6)
        self.wait(1.5)
        self.clear_all()


SCENES = ["S1Hook", "S2Switch", "S3Ripple", "S4Insight", "S5Build", "S6Lambdas", "S7Payment", "S8VsState",
          "S9Recap"]
