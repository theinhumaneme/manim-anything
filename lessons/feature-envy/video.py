"""Feature Envy — narrated explainer (ManimCE + qwen-tts voiceover).

Render one scene:   LESSON=feature-envy .venv/bin/manim -ql --disable_caching --media_dir media/feature-envy \
                        lessons/feature-envy/video.py S1Hook
Render everything:  LESSON=feature-envy ./render.sh [l|m|h|k]
Code strings are byte-identical copies of lessons/feature-envy/outline.md.
"""
import sys
import textwrap
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # repo root: components.py, lesson.py
from components import *

# ═════════════════════════════════════════════════════════════════════
# Lesson palette (outline.md): one color per class, everywhere
# ═════════════════════════════════════════════════════════════════════
C_SHIP = "#9CC3FF"      # ShippingService / the envious class (Mermaid c6)
C_ORDER = "#F4B400"     # Order (c4)
C_CUST = "#9A72AC"      # Customer (c5)
C_ADDR = "#58C4DD"      # Address (c1)
C_ITEM = "#83C167"      # Item (c2)
C_ENVY = "#FF6F61"      # envy / broken (bad, c3)
C_LOAN, C_BOOK, C_CAT = C_ORDER, C_ADDR, C_CUST

# ═════════════════════════════════════════════════════════════════════
# Code (copied byte-for-byte from outline.md)
# ═════════════════════════════════════════════════════════════════════
CODE_CHAIN = '''String zip = order.getCustomer().getAddress().getZip();'''

CODE_ENVY = '''class ShippingService {
    private final double baseRate = 4.99;

    boolean isRemote(Order order) {
        Address a = order.getCustomer().getAddress();
        return a.getCountry().equals("US")
            && a.getZip().startsWith("99");
    }

    double cost(Order order) {
        double weight = 0;
        for (Item item : order.getItems()) {
            weight += item.getWeight() * item.getQuantity();
        }
        double rate = isRemote(order) ? 2.0 : 0.5;
        return baseRate + weight * rate;
    }
}'''

CODE_SCATTERED = '''// ShippingService
boolean remote = a.getZip().startsWith("99");

// InvoicePrinter
String line3 = a.getZip() + " " + a.getCity();

// TaxService
String region = a.getZip().substring(0, 2);'''

CODE_ADDRESS = '''class Address {
    private String zip;
    private String country;

    boolean isRemote() {
        return country.equals("US") && zip.startsWith("99");
    }
}'''

CODE_COST_V1 = '''double cost(Order order) {
    double weight = 0;
    for (Item item : order.getItems()) {
        weight += item.getWeight() * item.getQuantity();
    }
    Address a = order.getCustomer().getAddress();
    double rate = a.isRemote() ? 2.0 : 0.5;
    return baseRate + weight * rate;
}'''

CODE_COST_EXTRACTED = '''double cost(Order order) {
    Address a = order.getCustomer().getAddress();
    double rate = a.isRemote() ? 2.0 : 0.5;
    return baseRate + totalWeight(order) * rate;
}

double totalWeight(Order order) {
    double weight = 0;
    for (Item item : order.getItems()) {
        weight += item.getWeight() * item.getQuantity();
    }
    return weight;
}'''

CODE_ORDER = '''class Order {
    private List<Item> items;

    double totalWeight() {
        double weight = 0;
        for (Item item : items) {
            weight += item.getWeight() * item.getQuantity();
        }
        return weight;
    }
}'''

CODE_COST_AFTER = '''double cost(Order order) {
    Address a = order.getCustomer().getAddress();
    double rate = a.isRemote() ? 2.0 : 0.5;
    return baseRate + order.totalWeight() * rate;
}'''

CODE_LOAN_BEFORE = '''class LateFeeCalculator {
    double fee(Loan loan, LocalDate today) {
        LocalDate due = loan.getDueDate();
        if (!today.isAfter(due)) {
            return 0;
        }
        long days = ChronoUnit.DAYS.between(due, today);
        double daily = loan.getBook().getCategory().getDailyFee();
        return Math.min(days * daily, loan.getBook().getPrice());
    }
}'''

CODE_LOAN = '''class Loan {
    private Book book;
    private LocalDate dueDate;

    double lateFee(LocalDate today) {
        if (!today.isAfter(dueDate)) {
            return 0;
        }
        long days = ChronoUnit.DAYS.between(dueDate, today);
        return Math.min(days * book.dailyFee(), book.getPrice());
    }
}'''

CODE_BOOK = '''class Book {
    private Category category;
    private double price;

    double dailyFee() { return category.getDailyFee(); }
    double getPrice() { return price; }
}'''

CODE_HIDE_DELEGATE = '''class Order {
    private Customer customer;

    Address shippingAddress() {
        return customer.getAddress();
    }
}

double rate = order.shippingAddress().isRemote() ? 2.0 : 0.5;'''

CODE_MAPPER = '''class OrderMapper {
    OrderDto toDto(Order order) {
        return new OrderDto(
            order.getId(),
            order.getCustomer().getName(),
            order.totalWeight());
    }
}'''


def excerpt(code, i, j):
    """Lines i..j (inclusive) of a CODE_* string, dedented: a view of the same text."""
    return textwrap.dedent("\n".join(code.split("\n")[i:j + 1]))


# ═════════════════════════════════════════════════════════════════════
# Code helpers
# ═════════════════════════════════════════════════════════════════════


# ═════════════════════════════════════════════════════════════════════
# Small UI pieces
# ═════════════════════════════════════════════════════════════════════


# ═════════════════════════════════════════════════════════════════════
# Illustrations: houses, fridge, a stick figure
# ═════════════════════════════════════════════════════════════════════
class House(VGroup):
    def __init__(self, label, color, w=3.2, h=2.2, fridge=False, **kw):
        super().__init__(**kw)
        self.body = Rectangle(width=w, height=h).set_fill(PANEL, 1).set_stroke(color, 3)
        self.roof = Polygon(self.body.get_corner(UL) + LEFT * 0.25, self.body.get_corner(UR) + RIGHT * 0.25,
                            self.body.get_top() + UP * 1.0).set_fill(color, 0.22).set_stroke(color, 3)
        self.label = C(label, 20, color, weight=BOLD).next_to(self.body, DOWN, buff=0.2)
        self.door = Rectangle(width=0.55, height=0.95).set_fill(CODE_BG, 1).set_stroke(color, 2)
        self.add(self.roof, self.body, self.label)
        self.fridge = None
        self.items = VGroup()
        if fridge:
            self.fridge = RoundedRectangle(width=0.95, height=1.55, corner_radius=0.08).set_fill("#DCE3EC", 1)
            self.fridge.set_stroke("#8C97A6", 2).move_to(self.body.get_right() + LEFT * 0.75 + DOWN * 0.22)
            split = Line(self.fridge.get_left() + UP * 0.25, self.fridge.get_right() + UP * 0.25,
                         stroke_color="#8C97A6", stroke_width=2)
            handle = Line(ORIGIN, DOWN * 0.3, stroke_color="#5C6570", stroke_width=4).move_to(
                self.fridge.get_left() + RIGHT * 0.13 + UP * 0.05)
            cols = [C_ENVY, C_ORDER, C_ITEM]
            self.items = VGroup(*[Circle(radius=0.11).set_fill(c, 1).set_stroke(WHITE, 1) for c in cols])
            self.items.arrange(RIGHT, buff=0.08).move_to(self.fridge.get_bottom() + UP * 0.45)
            self.add(self.fridge, split, handle, self.items)
            self.door.move_to(self.body.get_left() + RIGHT * 0.65 + DOWN * (h / 2 - 0.475))
        else:
            self.door.move_to(self.body.get_bottom() + UP * 0.475)
        self.add(self.door)


def person(color=FG):
    head = Circle(radius=0.17).set_fill(color, 1).set_stroke(width=0)
    body = Line(ORIGIN, DOWN * 0.6, stroke_color=color, stroke_width=5).next_to(head, DOWN, buff=0.02)
    arms = VGroup(Line(body.get_top() + DOWN * 0.15, body.get_top() + DOWN * 0.45 + LEFT * 0.3),
                  Line(body.get_top() + DOWN * 0.15, body.get_top() + DOWN * 0.45 + RIGHT * 0.3)).set_stroke(color, 5)
    legs = VGroup(Line(body.get_bottom(), body.get_bottom() + LEFT * 0.22 + DOWN * 0.4),
                  Line(body.get_bottom(), body.get_bottom() + RIGHT * 0.22 + DOWN * 0.4)).set_stroke(color, 5)
    return VGroup(head, body, arms, legs)


def bar(count, color, x0, y, unit=0.62, h=0.36):
    r = Rectangle(width=max(count * unit, 0.04), height=h).set_fill(color, 0.85 if count else 0.0)
    r.set_stroke(color, 0 if count else 2)
    return r.move_to([x0, y, 0], aligned_edge=LEFT)


# ═════════════════════════════════════════════════════════════════════
# Scene 1 — Hook: three hops from home
# ═════════════════════════════════════════════════════════════════════
class S1Hook(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_CHAIN, 22).move_to(UP * 2.6)
        parts = [("order", C_ORDER), ("getCustomer()", C_CUST), ("getAddress()", C_ADDR), ("getZip()", HILITE)]

        with self.voice("s1_a") as v:
            self.play(FadeIn(code, shift=DOWN * 0.2), run_time=1.0)
            for k, frac in enumerate([0.55, 0.68, 0.8, 0.9]):
                self.wait_until(v, frac)
                self.play(tok(code, 0, parts[k][0]).animate.set_color(parts[k][1]), run_time=0.35)

        with self.voice("s1_b") as v:
            names = [("order", "Order", C_ORDER), ("customer", "Customer", C_CUST),
                     ("address", "Address", C_ADDR), ("zip", "String", HILITE)]
            nodes = VGroup()
            for var, cls, col in names:
                c = chip(var, col, 24)
                c.add(T(cls, 16, DIM).next_to(c, DOWN, buff=0.12))
                nodes.add(c)
            nodes.arrange(RIGHT, buff=1.25).move_to(UP * 0.55)
            arrs = VGroup(*[arrow(nodes[k][0].get_right(), nodes[k + 1][0].get_left(), HILITE, 4, buff=0.12)
                            for k in range(3)])
            hops = VGroup(*[T(f"hop {k + 1}", 16, HILITE).next_to(arrs[k], UP, buff=0.08) for k in range(3)])
            self.play(FadeIn(nodes[0], shift=UP * 0.2), run_time=0.6)
            for k, frac in enumerate([0.22, 0.4, 0.62]):
                self.wait_until(v, frac)
                self.play(GrowArrow(arrs[k]), FadeIn(hops[k]), FadeIn(nodes[k + 1], shift=RIGHT * 0.2), run_time=0.7)
            self.wait_until(v, 0.8)
            br = Brace(VGroup(nodes), DOWN, buff=0.2, color=DIM)
            br_t = T("three hops away from where the code lives", 22, DIM).next_to(br, DOWN, buff=0.12)
            self.play(GrowFromCenter(br), FadeIn(br_t))

        with self.voice("s1_c") as v:
            self.play(FadeOut(br), FadeOut(br_t), run_time=0.4)
            home = chip("ShippingService", C_SHIP, 22).move_to(LEFT * 4.2 + DOWN * 2.3)
            home_t = T("the code lives here", 20, C_SHIP).next_to(home, DOWN, buff=0.15)
            self.wait_until(v, 0.3)
            self.play(FadeIn(home, shift=UP * 0.2), FadeIn(home_t))
            self.wait_until(v, 0.6)
            frame = DashedVMobject(SurroundingRectangle(nodes, buff=0.3, corner_radius=0.2).set_stroke(C_ENVY, 3),
                                   num_dashes=60)
            frame_t = T("the data lives here: somebody else's", 20, C_ENVY).next_to(frame, DOWN, buff=0.15)
            frame_t.align_to(frame, RIGHT)
            reach = arrow(home.get_top(), nodes[0][0].get_bottom() + DOWN * 0.45, C_SHIP, 3)
            self.play(Create(frame), FadeIn(frame_t), GrowArrow(reach), run_time=1.0)

        with self.voice("s1_d") as v:
            self.play(FadeOut(VGroup(code, nodes, arrs, hops, home, home_t, frame, frame_t, reach)), run_time=0.7)
            mine = House("ShippingService", C_SHIP).move_to(LEFT * 4.0 + DOWN * 0.3)
            theirs = House("Address", C_ADDR, fridge=True).move_to(RIGHT * 4.0 + DOWN * 0.3)
            me = person().scale(0.9).move_to(mine.body.get_right() + LEFT * 0.6 + DOWN * 0.35)
            self.play(FadeIn(mine), FadeIn(theirs), FadeIn(me), run_time=0.8)
            table = Rectangle(width=1.2, height=0.12).set_fill("#8C97A6", 1).set_stroke(width=0)
            table.move_to(mine.body.get_left() + RIGHT * 0.95 + DOWN * 0.4)
            self.play(FadeIn(table), run_time=0.3)
            at_fridge = theirs.fridge.get_left() + LEFT * 0.4 + DOWN * 0.15
            home_pos = me.get_center()
            for k in range(3):
                item = theirs.items[k]
                self.play(me.animate.move_to(at_fridge), run_time=0.55)
                self.play(item.animate.next_to(me, UP, buff=0.05), run_time=0.25)
                self.play(me.animate.move_to(home_pos), item.animate.move_to(home_pos + UP * 0.75), run_time=0.55)
                self.play(item.animate.move_to(table.get_top() + UP * 0.12 + LEFT * 0.35 + RIGHT * 0.35 * k),
                          run_time=0.25)
            self.wait_until(v, 0.8)
            self.play(FadeOut(VGroup(mine, theirs, me, table)), run_time=0.6)
            title = title_card("Feature Envy", "Put behavior next to the data it uses.")
            self.play(Write(title[0]), run_time=1.2)
            self.play(FadeIn(title[1], shift=UP * 0.2))
        self.wait(0.8)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 2 — Who does each method talk to?
# ═════════════════════════════════════════════════════════════════════
class S2Counting(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_ENVY, 15).to_edge(LEFT, buff=0.3).shift(UP * 0.35)
        rows = [("ShippingService", C_SHIP), ("Order", C_ORDER), ("Customer", C_CUST),
                ("Address", C_ADDR), ("Item", C_ITEM)]
        x_lab, x0 = 4.0, 4.2
        ys = [1.6, 0.95, 0.3, -0.35, -1.0]
        labels = VGroup(*[C(n, 16, c, weight=BOLD).move_to([x_lab, y, 0], aligned_edge=RIGHT)
                          for (n, c), y in zip(rows, ys)])
        own_tag = T("(own)", 14, DIM).next_to(labels[0], DOWN, buff=0.04).align_to(labels[0], RIGHT)
        axis = Line([x0, ys[0] + 0.35, 0], [x0, ys[-1] - 0.35, 0], stroke_color=DIM, stroke_width=2)

        def bars(counts):
            g = VGroup()
            for (n, c), y, k in zip(rows, ys, counts):
                b = bar(k, c, x0 + 0.02, y)
                num = C(str(k), 18, C_ENVY if (n == "ShippingService" and k == 0) else FG, weight=BOLD)
                num.next_to(b, RIGHT, buff=0.12)
                g.add(VGroup(b, num))
            return g

        with self.voice("s2_a") as v:
            self.play(FadeIn(code, shift=RIGHT * 0.2), run_time=1.0)
            self.wait_until(v, 0.3)
            f = code.line_box(1, color=C_SHIP, opacity=0.25)
            self.play(FadeIn(f))
            self.wait_until(v, 0.7)
            m1 = code.line_box(3, color=HILITE, opacity=0.18)
            m2 = code.line_box(9, color=HILITE, opacity=0.18)
            self.play(FadeIn(m1), run_time=0.4)
            self.play(FadeIn(m2), run_time=0.4)

        with self.voice("s2_b") as v:
            head = C("Who does isRemote() talk to?", 20, FG, weight=BOLD).move_to([4.3, 2.55, 0])
            chart = bars([0, 0, 0, 0, 0])
            self.play(FadeOut(f), FadeOut(m2), FadeIn(head), FadeIn(labels), FadeIn(own_tag), Create(axis),
                      FadeIn(chart), run_time=0.9)
            hits = [(4, "order.getCustomer()", C_ORDER, [0, 1, 0, 0, 0], 0.25),
                    (4, ".getAddress()", C_CUST, [0, 1, 1, 0, 0], 0.45),
                    (5, "a.getCountry()", C_ADDR, [0, 1, 1, 1, 0], 0.7),
                    (6, "a.getZip()", C_ADDR, [0, 1, 1, 2, 0], 0.86)]
            boxes_r = VGroup()
            for line, needle, col, counts, frac in hits:
                self.wait_until(v, frac)
                b = tok_box(code, line, needle, col)
                boxes_r.add(b)
                self.play(FadeIn(b), Transform(chart, bars(counts)), run_time=0.5)

        with self.voice("s2_c") as v:
            self.wait_until(v, 0.25)
            ring = SurroundingRectangle(VGroup(labels[0], chart[0]), buff=0.12, corner_radius=0.1)
            ring.set_stroke(C_ENVY, 3)
            zero = T("own class: 0", 24, C_ENVY, weight=BOLD).move_to([4.3, -1.85, 0])
            self.play(Create(ring), FadeIn(zero, shift=UP * 0.15))
            self.play(Indicate(chart[0][1], color=C_ENVY, scale_factor=1.6))

        with self.voice("s2_d") as v:
            head2 = C("Who does cost() talk to?", 20, FG, weight=BOLD).move_to(head)
            self.play(FadeOut(boxes_r), FadeOut(m1), FadeOut(ring), FadeOut(zero), Transform(head, head2),
                      Transform(chart, bars([0, 0, 0, 0, 0])), run_time=0.7)
            self.play(FadeIn(code.line_box(9, color=HILITE, opacity=0.18)), run_time=0.3)
            self.wait_until(v, 0.12)
            own = VGroup(tok_box(code, 15, "baseRate", C_SHIP), tok_box(code, 14, "isRemote(order)", C_SHIP))
            self.play(FadeIn(own), Transform(chart, bars([2, 0, 0, 0, 0])), run_time=0.6)
            self.wait_until(v, 0.45)
            loop = code.line_box(11, color=C_ENVY, opacity=0.12, j=13)
            other = VGroup(tok_box(code, 11, "order.getItems()", C_ORDER))
            self.play(FadeIn(loop), FadeIn(other), Transform(chart, bars([2, 1, 0, 0, 0])), run_time=0.6)
            self.wait_until(v, 0.62)
            items = VGroup(tok_box(code, 12, "item.getWeight()", C_ITEM), tok_box(code, 12, "item.getQuantity()", C_ITEM))
            self.play(FadeIn(items), Transform(chart, bars([2, 1, 0, 0, 2])), run_time=0.6)
            mixed = T("mixed: part of it envies Order and Item", 20, C_ENVY).move_to([4.3, -1.85, 0])
            self.play(FadeIn(mixed, shift=UP * 0.15))

        with self.voice("s2_e") as v:
            self.play(FadeOut(mixed), run_time=0.4)
            d = card("Feature Envy", ["A method more interested in", "another class's data than its own."],
                     C_ENVY, width=5.4, size=20).move_to([4.15, -2.55, 0])
            self.play(FadeIn(d, shift=UP * 0.2))
            self.wait_until(v, 0.6)
            q = T("“I wish I lived somewhere else.”", 20, HILITE, slant=ITALIC).next_to(d, UP, buff=0.15)
            self.play(FadeIn(q))
        self.wait(0.6)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 3 — Why it hurts: one change, every envious method breaks
# ═════════════════════════════════════════════════════════════════════
class S3WhyItHurts(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_SCATTERED, 18).move_to(LEFT * 2.75 + UP * 0.2)
        addr = UMLClass("Address", ["street", "city", "zip", "country"], color=C_ADDR, size=22, width=3.0)
        addr.move_to(RIGHT * 4.6 + UP * 0.2)
        zip_m = addr.members[2]

        with self.voice("s3_a") as v:
            self.play(FadeIn(addr, shift=LEFT * 0.2), FadeIn(code.bg), show_lines(code, [0, 1]), run_time=1.0)
            self.add(code)
            for i in range(3, 8):
                code.lines[i].set_opacity(0)
            ok = check(28).next_to(code.bg, RIGHT, buff=0.2).set_y(code.lines[1].get_y())
            self.wait_until(v, 0.25)
            self.play(FadeIn(ok, scale=1.4))

        with self.voice("s3_b") as v:
            self.wait_until(v, 0.12)
            self.play(code.lines[3].animate.set_opacity(1), code.lines[4].animate.set_opacity(1), run_time=0.6)
            self.wait_until(v, 0.35)
            self.play(code.lines[6].animate.set_opacity(1), code.lines[7].animate.set_opacity(1), run_time=0.6)
            self.wait_until(v, 0.6)
            links = VGroup(*[arrow([code.bg.get_right()[0] + 0.05, code.lines[i].get_y(), 0],
                                   zip_m.get_left() + LEFT * 0.12, GREY_B, 3, buff=0.05) for i in (1, 4, 7)])
            self.play(FadeOut(ok), LaggedStart(*[GrowArrow(a) for a in links], lag_ratio=0.25), run_time=1.2)
            self.play(Circumscribe(zip_m, color=C_ADDR, buff=0.08), run_time=0.9)

        with self.voice("s3_c") as v:
            banner = chip("International: zip becomes postalCode", HILITE, 22, mono=False).move_to(UP * 3.2)
            self.play(FadeIn(banner, shift=DOWN * 0.2))
            self.wait_until(v, 0.45)
            new_m = C("postalCode", 17, GREY_A).move_to(zip_m, aligned_edge=LEFT)
            flash = SurroundingRectangle(new_m, buff=0.06, corner_radius=0.05).set_stroke(HILITE, 2.5)
            self.play(Transform(zip_m, new_m), Create(flash), run_time=0.8)
            self.wait_until(v, 0.7)
            broken = VGroup()
            for i in (1, 4, 7):
                b = tok_box(code, i, "getZip()", C_ENVY, opacity=0.3)
                x = cross(26).next_to(code.bg, LEFT, buff=0.12).set_y(code.lines[i].get_y())
                broken.add(VGroup(b, x))
            self.play(LaggedStart(*[FadeIn(b, scale=1.2) for b in broken], lag_ratio=0.25),
                      links.animate.set_color(C_ENVY), run_time=1.2)

        with self.voice("s3_d") as v:
            costs = VGroup(chip("coupling", C_ENVY, 22, mono=False), chip("copied rules", C_ENVY, 22, mono=False),
                           chip("bugs", C_ENVY, 22, mono=False)).arrange(RIGHT, buff=0.6).move_to(DOWN * 2.85)
            self.play(FadeIn(costs[0], shift=UP * 0.2))
            self.wait_until(v, 0.5)
            self.play(FadeIn(costs[1], shift=UP * 0.2))
            self.wait_until(v, 0.75)
            self.play(FadeIn(costs[2], shift=UP * 0.2))

        with self.voice("s3_e") as v:
            self.wait_until(v, 0.35)
            nxt = chip("Shotgun Surgery: the next lesson", C_CUST, 22, mono=False).move_to(DOWN * 2.85)
            self.play(FadeOut(costs, shift=DOWN * 0.2), FadeIn(nxt, shift=UP * 0.2))
        self.wait(0.6)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 4 — How to spot it (four tests + the Law of Demeter)
# ═════════════════════════════════════════════════════════════════════
class S4Spotting(VoiceScene):
    def construct(self):
        head = T("Four quick tests", 32, FG, weight=BOLD).to_edge(UP, buff=0.4).to_edge(LEFT, buff=0.6)
        texts = ["More calls to another object's\ngetters than to its own fields",
                 "Getter chains:\nget().get().get()",
                 "Uses nothing from its own class\n(“could be static”)",
                 "The same getters copied\ninto several places"]
        rows = VGroup()
        for k, t in enumerate(texts):
            circ = Circle(radius=0.24).set_fill(HILITE, 0.2).set_stroke(HILITE, 2.5)
            n = VGroup(circ, T(str(k + 1), 20, HILITE, weight=BOLD).move_to(circ))
            txt = T(t, 20, FG, line_spacing=1.0, t2f={"get().get().get()": FONT_CODE})
            rows.add(VGroup(n, txt.next_to(n, RIGHT, buff=0.3)))
        rows.arrange(DOWN, buff=0.45, aligned_edge=LEFT).next_to(head, DOWN, buff=0.5).align_to(head, LEFT)
        snip = CodeBlock(excerpt(CODE_ENVY, 3, 7), 16).move_to(RIGHT * 3.3 + UP * 1.0)

        def dim(j, o):
            # set_opacity would turn the circle's fill solid (LEARNINGS): stroke/fill separately
            circ, num = rows[j][0]
            return [circ.animate.set_stroke(opacity=o).set_fill(opacity=0.2 * o), num.animate.set_opacity(o),
                    rows[j][1].animate.set_opacity(o)]

        def focus(k):
            return [a for j in range(k) for a in dim(j, 0.35)]

        with self.voice("s4_a") as v:
            self.play(FadeIn(head, shift=DOWN * 0.2))
            self.wait_until(v, 0.4)
            self.play(FadeIn(snip, shift=LEFT * 0.2))

        with self.voice("s4_b") as v:
            self.play(FadeIn(rows[0], shift=RIGHT * 0.2))
            self.wait_until(v, 0.35)
            g = VGroup(*[tok_box(snip, l, n, C_ENVY) for l, n in
                         [(1, "getCustomer()"), (1, "getAddress()"), (2, "getCountry()"), (3, "getZip()")]])
            tally = T("foreign getters: 4   ·   own fields: 0", 20, C_ENVY).next_to(snip, DOWN, buff=0.3)
            self.play(LaggedStart(*[FadeIn(b) for b in g], lag_ratio=0.2), run_time=1.0)
            self.play(FadeIn(tally, shift=UP * 0.15))

        with self.voice("s4_c") as v:
            self.play(*focus(1), FadeIn(rows[1], shift=RIGHT * 0.2), FadeOut(g), FadeOut(tally))
            self.wait_until(v, 0.3)
            ul = tok_underline(snip, 1, "order.getCustomer().getAddress()", HILITE)
            hop = T("2 hops: it knows the whole path", 20, HILITE).next_to(snip, DOWN, buff=0.3)
            self.play(Create(ul), FadeIn(hop, shift=UP * 0.15))

        with self.voice("s4_d") as v:
            self.play(*focus(2), FadeIn(rows[2], shift=RIGHT * 0.2), FadeOut(ul), FadeOut(hop))
            self.wait_until(v, 0.4)
            st = chip("IDE: could be static", C_ORDER, 18, mono=False).next_to(snip, DOWN, buff=0.3)
            self.play(FadeIn(st, shift=UP * 0.15), Circumscribe(snip.lines[0], color=C_ORDER))

        with self.voice("s4_e") as v:
            self.play(*focus(3), FadeIn(rows[3], shift=RIGHT * 0.2), FadeOut(st))
            self.wait_until(v, 0.3)
            dup = chip("getZip() in 3 places", C_ENVY, 18).next_to(snip, DOWN, buff=0.3)
            zb = tok_box(snip, 3, "getZip()", C_ENVY)
            self.play(FadeIn(dup, shift=UP * 0.15), FadeIn(zb))

        with self.voice("s4_f") as v:
            self.play(FadeOut(VGroup(snip, dup, zb)), *dim(1, 1.0), *dim(3, 0.35), run_time=0.7)
            center = RIGHT * 3.3 + DOWN * 0.2
            law = T("Law of Demeter", 28, C_ITEM, weight=BOLD).move_to(RIGHT * 3.3 + UP * 3.3)
            me = chip("a method", HILITE, 22, mono=False).move_to(center)
            self.play(FadeIn(law), FadeIn(me))
            friends_txt = ["this", "parameters", "fields", "new objects"]
            offs = [(-1.9, 1.05), (1.9, 1.05), (1.9, -1.05), (-1.9, -1.05)]
            friends = VGroup(*[chip(t, C_ITEM, 20, mono=False).move_to(center + np.array([dx, dy, 0]))
                               for t, (dx, dy) in zip(friends_txt, offs)])
            lines_f = VGroup(*[Line(me, f, buff=0.06, stroke_color=C_ITEM, stroke_width=3) for f in friends])
            ftag = T("friends", 18, C_ITEM).next_to(me, DOWN, buff=0.55)
            self.wait_until(v, 0.25)
            self.play(LaggedStart(*[AnimationGroup(Create(l), FadeIn(f, scale=0.8)) for l, f in zip(lines_f, friends)],
                                  lag_ratio=0.25), FadeIn(ftag), run_time=2.0)
            self.wait_until(v, 0.78)
            strangers = VGroup(*[chip("friend of a friend", GREY_B, 18, mono=False, fill=0.08)
                                 .move_to(friends[k].get_center() + UP * dy) for k, dy in ((1, 1.3), (2, -1.3))])
            lines_s = VGroup(*[DashedLine(friends[k], s_, buff=0.06, stroke_color=GREY_B, stroke_width=2.5)
                               for k, s_ in zip((1, 2), strangers)])
            xs = VGroup(*[cross(24).next_to(l, LEFT, buff=0.12) for l in lines_s])
            self.play(FadeIn(strangers), Create(lines_s), run_time=0.7)
            self.play(FadeIn(xs, scale=1.4), run_time=0.4)
        self.wait(0.6)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 5 — The key insight: tell, don't ask (Move Method)
# ═════════════════════════════════════════════════════════════════════
class S5MoveMethod(VoiceScene):
    def construct(self):
        mine = House("ShippingService", C_SHIP, w=2.8, h=1.9).move_to(LEFT * 4.6 + DOWN * 0.1)
        theirs = House("Address", C_ADDR, w=2.8, h=1.9, fridge=True).move_to(RIGHT * 4.6 + DOWN * 0.1)
        xl, xr = mine.body.get_right()[0] + 0.25, theirs.body.get_left()[0] - 0.25

        def exchange(q, a, y, color=GREY_B):
            go = arrow([xl, y + 0.17, 0], [xr, y + 0.17, 0], color, 3, buff=0)
            back = arrow([xr, y - 0.17, 0], [xl, y - 0.17, 0], color, 3, buff=0)
            tq = C(q, 17, color).next_to(go, UP, buff=0.06)
            ta = C(a, 17, color).next_to(back, DOWN, buff=0.06)
            return VGroup(go, tq), VGroup(back, ta)

        with self.voice("s5_a") as v:
            self.play(FadeIn(mine), FadeIn(theirs), run_time=0.8)
            asks = VGroup()
            for k, (q, a) in enumerate([("country?", '"US"'), ("zip?", '"99501"')]):
                g, b = exchange(q, a, 1.6 - 1.25 * k)
                self.play(GrowArrow(g[0]), FadeIn(g[1]), run_time=0.45)
                self.play(GrowArrow(b[0]), FadeIn(b[1]), run_time=0.45)
                asks.add(g, b)
            self.wait_until(v, 0.42)
            x = strike(asks, C_ENVY, 4)
            self.play(Create(x), asks.animate.set_opacity(0.35), run_time=0.6)
            self.wait_until(v, 0.6)
            g, b = exchange("isRemote()?", "true", -1.25, C_ITEM)
            self.play(GrowArrow(g[0]), FadeIn(g[1]), run_time=0.5)
            self.play(Indicate(theirs.fridge, color=C_ITEM, scale_factor=1.08), run_time=0.6)
            self.play(GrowArrow(b[0]), FadeIn(b[1]), run_time=0.5)
            tell = VGroup(g, b)

        with self.voice("s5_b") as v:
            l1 = T("Put behavior next to the data it uses.", 34, HILITE, weight=BOLD).move_to(UP * 3.2)
            self.play(Write(l1), run_time=1.3)
            self.wait_until(v, 0.38)
            l2 = T("Tell, don't ask.", 30, C_ITEM, weight=BOLD).move_to(DOWN * 2.85)
            self.play(FadeIn(l2, shift=UP * 0.2))
            self.wait_until(v, 0.6)
            self.play(Indicate(asks, color=C_ENVY, scale_factor=1.03), run_time=0.8)
            self.wait_until(v, 0.85)
            self.play(Indicate(tell, color=C_ITEM, scale_factor=1.05), run_time=0.8)

        with self.voice("s5_c") as v:
            self.play(FadeOut(VGroup(mine, theirs, asks, x, tell, l2)), l1.animate.scale(0.7).to_edge(UP, buff=0.25),
                      run_time=0.8)
            snip = CodeBlock(excerpt(CODE_ENVY, 3, 7), 17)
            framed(snip, C_SHIP).move_to(LEFT * 3.0 + UP * 1.35)
            snip_t = C("ShippingService", 18, C_SHIP, weight=BOLD).next_to(snip, DOWN, buff=0.12).align_to(snip, LEFT)
            addr = framed(CodeBlock(CODE_ADDRESS, 16), C_ADDR).move_to(RIGHT * 2.55 + DOWN * 1.75)
            self.play(FadeIn(snip), FadeIn(snip_t), FadeIn(addr.bg), show_lines(addr, [0, 1, 2, 7]), run_time=1.0)
            self.wait_until(v, 0.55)
            self.play(Transform(snip.lines[0], addr.lines[4]), FadeOut(snip.lines[1], shift=DOWN * 0.4),
                      Transform(snip.lines[2], addr.lines[5]), Transform(snip.lines[3], addr.lines[5].copy()),
                      Transform(snip.lines[4], addr.lines[6]), FadeOut(snip.bg), FadeOut(snip_t), run_time=1.6)
            self.remove(snip, snip.bg, snip.text, *snip.lines)
            self.remove(*addr.lines)
            self.add(addr)

        with self.voice("s5_d") as v:
            self.wait_until(v, 0.2)
            own = VGroup(tok_box(addr, 5, "country", C_ITEM), tok_box(addr, 5, "zip", C_ITEM),
                         addr.line_box(1, color=C_ITEM, opacity=0.15, j=2))
            self.play(FadeIn(own))
            self.wait_until(v, 0.62)
            note = chip("no getters · no parameter", C_ITEM, 20, mono=False).next_to(addr, UP, buff=0.35)
            note.align_to(addr, RIGHT)
            self.play(FadeIn(note, shift=UP * 0.15), Circumscribe(tok(addr, 4, "isRemote()"), color=C_ITEM))

        with self.voice("s5_e") as v:
            call = framed(CodeBlock(excerpt(CODE_COST_V1, 5, 6), 17), C_SHIP).move_to(LEFT * 3.0 + UP * 1.45)
            call_t = C("ShippingService.cost()", 18, C_SHIP, weight=BOLD).next_to(call, UP, buff=0.12)
            call_t.align_to(call, LEFT)
            self.play(FadeOut(note), FadeIn(call, shift=RIGHT * 0.2), FadeIn(call_t))
            self.wait_until(v, 0.45)
            hb = tok_box(call, 1, "a.isRemote()", HILITE)
            link = CurvedArrow(hb.get_bottom() + DOWN * 0.05, addr.lines[4].get_left() + LEFT * 0.15,
                               angle=0.6, color=HILITE, stroke_width=3, tip_length=0.18)
            self.play(FadeIn(hb), Create(link))
            self.wait_until(v, 0.72)
            one = T("what “remote” means\nnow lives in one place", 24, FG, line_spacing=1.1).move_to(RIGHT * 3.9 + UP * 1.45)
            self.play(FadeIn(one, shift=UP * 0.15))
        self.wait(0.6)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 6 — Only part envies: Extract, then Move
# ═════════════════════════════════════════════════════════════════════
class S6ExtractMove(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_COST_V1, 17).to_edge(LEFT, buff=0.35).shift(UP * 0.2)
        rx = 4.75

        with self.voice("s6_a") as v:
            self.play(FadeIn(code, shift=RIGHT * 0.2))
            self.wait_until(v, 0.18)
            loop = code.line_box(1, color=C_ENVY, opacity=0.14, j=4)
            env = chip("envies Order & Item", C_ENVY, 18, mono=False).move_to([rx, code.lines[2].get_y(), 0])
            self.play(FadeIn(loop), FadeIn(env, shift=LEFT * 0.2))
            self.wait_until(v, 0.42)
            br = tok_box(code, 7, "baseRate", C_SHIP)
            stay = chip("stays: ShippingService", C_SHIP, 18, mono=False).move_to([rx, code.lines[7].get_y(), 0])
            self.play(FadeIn(br), FadeIn(stay, shift=LEFT * 0.2))

        with self.voice("s6_b") as v:
            step1 = chip("Step 1 · Extract Method", HILITE, 22, mono=False).move_to([rx, 2.6, 0])
            self.play(FadeIn(step1, shift=DOWN * 0.2), FadeOut(env), FadeOut(stay), FadeOut(br))
            self.wait_until(v, 0.45)
            ext = CodeBlock(CODE_COST_EXTRACTED, 17).to_edge(LEFT, buff=0.35).shift(DOWN * 0.15)
            morph(self, code, [(ext, {0: 0, 1: 7, 2: 8, 3: 9, 4: 10, 5: 1, 6: 2, 8: 4})], run_time=1.6,
                  extra=[FadeOut(loop)])
            fl = ext.line_box(3, color=HILITE, opacity=0.25)
            self.play(FadeIn(fl), Circumscribe(tok(ext, 6, "totalWeight"), color=HILITE), run_time=0.8)
            code = ext

        with self.voice("s6_c") as v:
            self.play(FadeOut(fl), run_time=0.3)
            self.wait_until(v, 0.15)
            tw = code.line_box(6, color=C_ENVY, opacity=0.14, j=12)
            only = chip("uses only the order's data", C_ENVY, 18, mono=False).move_to([rx, code.lines[9].get_y(), 0])
            self.play(FadeIn(tw), FadeIn(only, shift=LEFT * 0.2))
            self.wait_until(v, 0.65)
            step2 = chip("Step 2 · Move Method", HILITE, 22, mono=False).move_to(step1)
            self.play(FadeOut(step1, shift=UP * 0.2), FadeIn(step2, shift=UP * 0.2))
            step1 = step2

        with self.voice("s6_d") as v:
            after = CodeBlock(CODE_COST_AFTER, 17).to_edge(LEFT, buff=0.35).to_edge(UP, buff=0.35)
            order = framed(CodeBlock(CODE_ORDER, 16), C_ORDER).to_edge(LEFT, buff=0.35).shift(DOWN * 1.15)
            morph(self, code, [(after, {0: 0, 1: 1, 2: 2, 3: 3, 4: 4}),
                               (order, {6: 3, 7: 4, 8: 5, 9: 6, 10: 7, 11: 8, 12: 9})],
                  run_time=1.8, extra=[FadeOut(tw), FadeOut(only), step1.animate.move_to([rx, -2.0, 0])])
            lbl = chip("Order", C_ORDER, 20).move_to([rx, order.get_y() + 0.6, 0])
            self.play(FadeIn(lbl, shift=LEFT * 0.2), FadeIn(tok_box(order, 5, "items", C_ORDER)))
            self.wait_until(v, 0.6)
            hb = tok_box(after, 3, "order.totalWeight()", HILITE)
            self.play(FadeIn(hb), Indicate(tok(after, 3, "baseRate"), color=C_SHIP))

        with self.voice("s6_e") as v:
            cap = T("Extract first,\nthen move.", 32, HILITE, weight=BOLD, line_spacing=1.1).move_to([rx, -2.2, 0])
            self.play(FadeOut(step1), FadeIn(cap, shift=UP * 0.2))
        self.wait(0.6)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 7 — Second example: the library late fee
# ═════════════════════════════════════════════════════════════════════
class S7Library(VoiceScene):
    def construct(self):
        title = T("Example 2: a library", 30, FG, weight=BOLD).to_edge(UP, buff=0.35)
        code = framed(CodeBlock(CODE_LOAN_BEFORE, 15), C_SHIP).to_edge(LEFT, buff=0.3).shift(DOWN * 0.15)
        rx = 4.75

        with self.voice("s7_a") as v:
            self.play(FadeIn(title, shift=DOWN * 0.2))
            self.wait_until(v, 0.35)
            self.play(FadeIn(code, shift=RIGHT * 0.2), run_time=1.0)

        with self.voice("s7_b") as v:
            hits = [(2, "loan.getDueDate()", C_LOAN, 0.12), (7, "loan.getBook()", C_LOAN, 0.27),
                    (7, ".getCategory()", C_BOOK, 0.4), (7, ".getDailyFee()", C_CAT, 0.52),
                    (8, "loan.getBook()", C_LOAN, 0.62), (8, ".getPrice()", C_BOOK, 0.7)]
            boxes = VGroup()
            for line, needle, col, frac in hits:
                self.wait_until(v, frac)
                b = tok_box(code, line, needle, col)
                boxes.add(b)
                self.play(FadeIn(b), run_time=0.35)
            counts = VGroup(chip("Loan × 3", C_LOAN, 20), chip("Book × 2", C_BOOK, 20), chip("Category × 1", C_CAT, 20),
                            chip("own class: 0", C_ENVY, 20, mono=False))
            counts.arrange(DOWN, buff=0.3).move_to([rx, -0.1, 0])
            self.play(LaggedStart(*[FadeIn(c, shift=LEFT * 0.2) for c in counts], lag_ratio=0.25), run_time=1.2)

        with self.voice("s7_c") as v:
            loan = framed(CodeBlock(CODE_LOAN, 15), C_LOAN).to_edge(LEFT, buff=0.3).to_edge(UP, buff=0.3)
            morph(self, code, [(loan, {0: 0, 1: 4, 3: 5, 4: 6, 5: 7, 6: 8, 8: 9, 9: 10, 10: 11})], run_time=1.8,
                  extra=[FadeOut(boxes), FadeOut(counts), FadeOut(title)])
            self.wait_until(v, 0.6)
            dd = VGroup(tok_box(loan, 5, "dueDate", C_ITEM), tok_box(loan, 8, "dueDate", C_ITEM))
            self.play(FadeIn(dd))

        with self.voice("s7_d") as v:
            book = framed(CodeBlock(CODE_BOOK, 15), C_BOOK).next_to(loan, DOWN, buff=0.25).align_to(loan, LEFT)
            self.play(FadeOut(dd), FadeIn(book, shift=UP * 0.2))
            chain = VGroup(chip("Loan", C_LOAN, 22), chip("Book", C_BOOK, 22), chip("Category", C_CAT, 22))
            chain.arrange(DOWN, buff=0.85).move_to([rx + 0.3, 1.0, 0])
            a1 = arrow(chain[0].get_bottom(), chain[1].get_top(), HILITE, 3, buff=0.06)
            a2 = arrow(chain[1].get_bottom(), chain[2].get_top(), HILITE, 3, buff=0.06)
            t1 = C("dailyFee()", 16, HILITE).next_to(a1, LEFT, buff=0.1)
            t2 = C("getDailyFee()", 16, HILITE).next_to(a2, LEFT, buff=0.1)
            self.wait_until(v, 0.25)
            self.play(FadeIn(chain[0]), FadeIn(tok_box(loan, 9, "book.dailyFee()", C_BOOK)))
            self.play(GrowArrow(a1), FadeIn(t1), FadeIn(chain[1]))
            self.wait_until(v, 0.55)
            self.play(GrowArrow(a2), FadeIn(t2), FadeIn(chain[2]), FadeIn(tok_box(book, 4, "category.getDailyFee()", C_CAT)))
            self.wait_until(v, 0.78)
            one = T("one hop each", 20, HILITE).next_to(chain, DOWN, buff=0.2)
            self.play(FadeIn(one))

        with self.voice("s7_e") as v:
            calc = chip("LateFeeCalculator", C_SHIP, 18).move_to([rx, -2.0, 0])
            self.play(FadeIn(calc), FadeOut(one))
            self.play(Create(strike(calc, C_ENVY, 4)), *chip_alpha(calc, 0.6), run_time=0.6)
            self.wait_until(v, 0.55)
            caller = chip("loan.lateFee(today)", C_ITEM, 20).move_to([rx, -3.0, 0])
            self.play(FadeIn(caller, shift=UP * 0.2))
        self.wait(0.6)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 8 — Commonly confused: Message Chains, Inappropriate Intimacy
# ═════════════════════════════════════════════════════════════════════
class S8Confused(VoiceScene):
    def construct(self):
        names = VGroup(chip("Feature Envy", C_ENVY, 22, mono=False), chip("Message Chains", C_ORDER, 22, mono=False),
                       chip("Inappropriate Intimacy", C_CUST, 22, mono=False)).arrange(RIGHT, buff=0.5)
        names.to_edge(UP, buff=0.35)

        with self.voice("s8_a") as v:
            self.play(FadeIn(names[0], shift=DOWN * 0.2))
            self.wait_until(v, 0.35)
            self.play(LaggedStart(FadeIn(names[1], shift=DOWN * 0.2), FadeIn(names[2], shift=DOWN * 0.2), lag_ratio=0.4))

        with self.voice("s8_b") as v:
            self.play(*chip_alpha(names[0], 0.35), *chip_alpha(names[2], 0.35), run_time=0.5)
            line = CodeBlock(excerpt(CODE_COST_AFTER, 1, 1), 20).move_to(UP * 1.45)
            self.play(FadeIn(line, shift=UP * 0.15))
            self.wait_until(v, 0.3)
            u1 = tok_underline(line, 0, "order.getCustomer()", C_ORDER)
            u2 = tok_underline(line, 0, ".getAddress()", C_CUST)
            self.play(Create(u1), run_time=0.5)
            self.play(Create(u2), run_time=0.5)
            self.wait_until(v, 0.6)
            hide = framed(CodeBlock(CODE_HIDE_DELEGATE, 16), C_ORDER).move_to(DOWN * 1.6 + LEFT * 1.4)
            tag = chip("Hide Delegate", C_ORDER, 22, mono=False).next_to(hide, RIGHT, buff=0.4).align_to(hide, UP)
            self.play(FadeIn(hide, shift=UP * 0.2), FadeIn(tag, shift=LEFT * 0.2))
            self.play(FadeIn(tok_box(hide, 8, "order.shippingAddress()", HILITE)))

        with self.voice("s8_c") as v:
            self.play(FadeOut(Group(*[m for m in self.mobjects if m is not names and m not in list(names)])), *chip_alpha(names[0], 1),
                      *chip_alpha(names[1], 0.35), run_time=0.6)
            q1 = card("Feature Envy", ["Which class does this", "method belong in?", "→ Move Method"], C_ENVY, width=5.2, size=22)
            q2 = card("Message Chains", ["How far does the", "caller have to travel?", "→ Hide Delegate"], C_ORDER,
                      width=5.2, size=22)
            VGroup(q1, q2).arrange(RIGHT, buff=0.8).move_to(DOWN * 0.3)
            self.play(FadeIn(q1, shift=UP * 0.2))
            self.wait_until(v, 0.3)
            self.play(FadeIn(q2, shift=UP * 0.2))
            self.wait_until(v, 0.72)
            both = T("often fixed together, but different problems", 22, DIM).next_to(VGroup(q1, q2), DOWN, buff=0.4)
            self.play(FadeIn(both))

        with self.voice("s8_d") as v:
            self.play(FadeOut(VGroup(q1, q2, both)), *chip_alpha(names[0], 0.35), *chip_alpha(names[2], 1),
                      run_time=0.6)
            a = UMLClass("Order", ["- total", "- lines"], color=C_ORDER, size=22, width=2.8).move_to(LEFT * 3.2 + UP * 0.4)
            b = UMLClass("Invoice", ["- paid", "- taxLines"], color=C_CUST, size=22, width=2.8).move_to(RIGHT * 3.2 + UP * 0.4)
            self.play(FadeIn(a), FadeIn(b))
            ya, yb = a.members[0].get_y(), a.members[1].get_y()
            ab = arrow([a.box.get_right()[0], ya, 0], b.members[0].get_left() + LEFT * 0.08, C_ENVY, 3, buff=0.08)
            ba = arrow([b.box.get_left()[0], yb, 0], a.members[1].get_right() + RIGHT * 0.08, C_ENVY, 3, buff=0.08)
            ab.set_y(ya)
            ba.set_y(yb)
            self.wait_until(v, 0.15)
            self.play(GrowArrow(ab), run_time=0.7)
            self.play(GrowArrow(ba), run_time=0.7)
            t_ab = T("reaches into private fields", 18, C_ENVY).next_to(VGroup(a.box, b.box), UP, buff=0.25)
            t_ba = T("in both directions", 18, C_ENVY).next_to(VGroup(a.box, b.box), DOWN, buff=0.25)
            self.play(FadeIn(t_ab), FadeIn(t_ba))
            self.wait_until(v, 0.55)
            l1 = T("Envy: one method with a crush on another class", 24, FG, t2c={"Envy:": C_ENVY})
            l2 = T("Intimacy: two classes that are far too close", 24, FG, t2c={"Intimacy:": C_CUST})
            VGroup(l1, l2).arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to(DOWN * 2.45)
            self.play(FadeIn(l1, shift=UP * 0.15))
            self.wait_until(v, 0.8)
            self.play(FadeIn(l2, shift=UP * 0.15))
        self.wait(0.6)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 9 — When it's acceptable
# ═════════════════════════════════════════════════════════════════════
class S9Acceptable(VoiceScene):
    def construct(self):
        head = T("Should every envious method move?", 32, FG, weight=BOLD).to_edge(UP, buff=0.4)

        with self.voice("s9_a") as v:
            self.play(FadeIn(head, shift=DOWN * 0.2))
            self.wait_until(v, 0.3)
            no = T("No.", 34, C_ENVY, weight=BOLD).next_to(head, DOWN, buff=0.3)
            self.play(FadeIn(no, scale=1.3))
            self.wait_until(v, 0.6)
            rule = T("Sometimes keeping behavior apart from the data is the point.", 24, DIM).next_to(no, DOWN, buff=0.25)
            self.play(FadeIn(rule))

        with self.voice("s9_b") as v:
            self.play(FadeOut(no), FadeOut(rule), run_time=0.4)
            cards = VGroup(
                card("Strategy", ["swappable pricing rules", "read the order on purpose"], C_ITEM, width=5.2),
                card("Visitor", ["operations kept outside", "a class hierarchy"], C_ITEM, width=5.2),
                card("DTO mapper", ["reading every getter", "is its whole job"], C_ITEM, width=5.2),
            ).arrange(DOWN, buff=0.3).to_edge(LEFT, buff=0.6).shift(DOWN * 0.5)
            tags = VGroup(*[T("by design", 16, C_ITEM, weight=BOLD).next_to(c[0], UP, buff=-0.32).align_to(c[0], RIGHT)
                            .shift(LEFT * 0.2) for c in cards])
            self.play(FadeIn(cards[0], shift=RIGHT * 0.2), FadeIn(tags[0]))

        with self.voice("s9_c") as v:
            self.play(FadeIn(cards[1], shift=RIGHT * 0.2), FadeIn(tags[1]))
            self.wait_until(v, 0.45)
            mapper = CodeBlock(CODE_MAPPER, 17).move_to(RIGHT * 3.4 + DOWN * 0.5)
            self.play(FadeIn(cards[2], shift=RIGHT * 0.2), FadeIn(tags[2]), FadeIn(mapper, shift=LEFT * 0.2))
            self.mapper_hl = mapper.line_box(3, color=C_ITEM, opacity=0.15, j=5)
            self.play(FadeIn(self.mapper_hl))

        with self.voice("s9_d") as v:
            self.play(FadeOut(VGroup(cards, tags, mapper, head, self.mapper_hl)), run_time=0.6)
            ui = RoundedRectangle(width=9.0, height=1.5, corner_radius=0.15).set_fill(C_SHIP, 0.12).set_stroke(C_SHIP, 2.5)
            dom = RoundedRectangle(width=9.0, height=1.5, corner_radius=0.15).set_fill(C_ORDER, 0.12).set_stroke(C_ORDER, 2.5)
            VGroup(ui, dom).arrange(DOWN, buff=1.2).move_to(UP * 0.5)
            ui_t = T("User interface: formatting, screens", 24, C_SHIP, weight=BOLD).move_to(ui)
            dom_t = T("Domain: Order, Address", 24, C_ORDER, weight=BOLD).move_to(dom)
            self.play(FadeIn(ui), FadeIn(ui_t), FadeIn(dom), FadeIn(dom_t))
            mv = chip("formatLabel()", C_SHIP, 18).move_to(ui.get_right() + LEFT * 1.4 + DOWN * 0.0)
            self.play(FadeOut(ui_t), FadeIn(mv))
            ui_t.next_to(ui.get_left(), RIGHT, buff=0.4)
            self.play(FadeIn(ui_t), run_time=0.3)
            down = arrow(mv.get_bottom(), dom.get_top() + RIGHT * (mv.get_x() - dom.get_x()) + UP * 0.05, C_ENVY, 4)
            self.wait_until(v, 0.25)
            self.play(GrowArrow(down))
            x = cross(36).next_to(down, RIGHT, buff=0.15)
            self.play(FadeIn(x, scale=1.4))
            self.wait_until(v, 0.62)
            cap = T("If the separation is deliberate, the envy is by design.", 28, HILITE, weight=BOLD).move_to(DOWN * 2.9)
            self.play(FadeIn(cap, shift=UP * 0.2))
        self.wait(0.6)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 10 — Recap
# ═════════════════════════════════════════════════════════════════════
class S10Recap(VoiceScene):
    def construct(self):
        def row(label, color, items):
            l = T(label, 30, color, weight=BOLD)
            cs = VGroup(*[chip(t, color, 22, mono=False, fill=0.12) for t in items]).arrange(RIGHT, buff=0.3)
            return VGroup(l, cs)

        spot = row("Spot it", C_ENVY, ["count references", "getter chains", "ignores its own class"])
        fix = row("Fix it", C_ITEM, ["Move Method", "Extract, then Move"])
        rule = row("Principle", HILITE, ["Tell, don't ask"])
        rows = VGroup(spot, fix, rule)
        for r in rows:
            r[1].next_to(r[0], RIGHT, buff=0.5)
        rows.arrange(DOWN, buff=0.7, aligned_edge=LEFT).move_to(DOWN * 0.2)
        lx = rows.get_left()[0]
        for r in rows:
            r[1].set_x(lx + 2.6 + r[1].width / 2)

        with self.voice("s10_a") as v:
            d = T("A method more interested in another class's data than its own.", 26, FG).to_edge(UP, buff=0.6)
            self.play(FadeIn(d, shift=DOWN * 0.2))
            self.wait_until(v, 0.42)
            self.play(FadeIn(spot[0]))
            for k, frac in enumerate([0.5, 0.68, 0.84]):
                self.wait_until(v, frac)
                self.play(FadeIn(spot[1][k], shift=RIGHT * 0.2), run_time=0.4)

        with self.voice("s10_b") as v:
            self.play(FadeIn(fix[0]), FadeIn(fix[1][0], shift=RIGHT * 0.2))
            self.wait_until(v, 0.35)
            self.play(FadeIn(fix[1][1], shift=RIGHT * 0.2))
            self.wait_until(v, 0.75)
            self.play(FadeIn(rule, shift=RIGHT * 0.2))

        with self.voice("s10_c") as v:
            self.play(FadeOut(VGroup(d, rows)), run_time=0.6)
            mine = House("ShippingService", C_SHIP, w=2.8, h=1.9).scale(0.6).move_to(LEFT * 2.2 + UP * 1.6)
            theirs = House("Address", C_ADDR, w=2.8, h=1.9, fridge=True).scale(0.6).move_to(RIGHT * 2.2 + UP * 1.6)
            l1 = T("Don't raid the neighbor's fridge.", 30, DIM)
            l2 = T("Put behavior next to the data it uses.", 40, HILITE, weight=BOLD)
            VGroup(l1, l2).arrange(DOWN, buff=0.4).move_to(DOWN * 1.3)
            self.play(FadeIn(mine), FadeIn(theirs), FadeIn(l1))
            self.wait_until(v, 0.4)
            self.play(Write(l2), run_time=1.6)
        self.wait(1.5)
        self.clear_all()


SCENES = ["S1Hook", "S2Counting", "S3WhyItHurts", "S4Spotting", "S5MoveMethod", "S6ExtractMove", "S7Library",
          "S8Confused", "S9Acceptable", "S10Recap"]
