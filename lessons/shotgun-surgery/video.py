"""Shotgun Surgery — narrated explainer (ManimCE + qwen-tts voiceover).

Render one scene:   LESSON=shotgun-surgery .venv/bin/manim -ql --disable_caching --media_dir media/shotgun-surgery \
                        lessons/shotgun-surgery/video.py S1Hook
Render everything:  LESSON=shotgun-surgery ./render.sh [l|m|h|k]
Code strings are byte-identical copies of lessons/shotgun-surgery/outline.md.
"""
import sys
import textwrap
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # repo root: components.py, lesson.py
from components import *

# ═════════════════════════════════════════════════════════════════════
# Lesson palette (outline.md): one color per class / concept, everywhere
# ═════════════════════════════════════════════════════════════════════
C_CHANGE = HILITE       # the change request (Mermaid hl / warn)
C_EDIT = "#FF6F61"      # edits / wounds (bad)
C_OWNER = "#83C167"     # the single owner: Tier, Dates (good / c2)
C_PRICE = "#F4B400"     # PriceCalculator (c4)
C_SHIP = "#58C4DD"      # ShippingService (c1)
C_LOYAL = "#9A72AC"     # LoyaltyService (c5)
C_INVOICE = "#9CC3FF"   # InvoicePrinter (c6)
C_DIVERGE = "#9A72AC"   # Divergent Change / Customer (c5)
PANEL_COLORS = [C_PRICE, C_SHIP, C_LOYAL, C_INVOICE]

# ═════════════════════════════════════════════════════════════════════
# Code (copied byte-for-byte from outline.md)
# ═════════════════════════════════════════════════════════════════════
CODE_SCATTERED = '''// PriceCalculator
if (tier.equals("GOLD")) price = price * 0.90;

// ShippingService
if (tier.equals("GOLD")) return 0.0;

// LoyaltyService
int points = tier.equals("GOLD") ? base * 3 : base;

// InvoicePrinter
String badge = tier.equals("GOLD") ? "Gold member" : "";'''

CODE_PLATINUM_EDITS = '''// PriceCalculator
if (tier.equals("GOLD")) price = price * 0.90;
if (tier.equals("PLATINUM")) price = price * 0.85;

// LoyaltyService
int points = tier.equals("GOLD") ? base * 3
           : tier.equals("PLATINUM") ? base * 5 : base;'''

CODE_GREP = '''$ grep -rn '"GOLD"' src/
src/pricing/PriceCalculator.java:41:   if (tier.equals("GOLD")) ...
src/shipping/ShippingService.java:27:  if (tier.equals("GOLD")) ...
src/loyalty/LoyaltyService.java:63:    tier.equals("GOLD") ? ...
src/billing/InvoicePrinter.java:88:    tier.equals("GOLD") ? ...'''

CODE_TIER = '''enum Tier {
    STANDARD(1.00, false, 1, ""),
    GOLD    (0.90, true,  3, "Gold member");

    private final double priceFactor;
    private final boolean freeShipping;
    private final int pointsMultiplier;
    private final String badge;

    Tier(double priceFactor, boolean freeShipping,
         int pointsMultiplier, String badge) {
        this.priceFactor = priceFactor;
        this.freeShipping = freeShipping;
        this.pointsMultiplier = pointsMultiplier;
        this.badge = badge;
    }

    double price(double base) { return base * priceFactor; }
    boolean freeShipping()    { return freeShipping; }
    int points(int base)      { return base * pointsMultiplier; }
    String badge()            { return badge; }
}'''

CODE_CALLERS = '''// PriceCalculator
price = tier.price(price);

// ShippingService
if (tier.freeShipping()) return 0.0;

// LoyaltyService
int points = tier.points(base);

// InvoicePrinter
String badge = tier.badge();'''

CODE_TIER_PLATINUM = '''enum Tier {
    STANDARD(1.00, false, 1, ""),
    GOLD    (0.90, true,  3, "Gold member"),
    PLATINUM(0.85, true,  5, "Platinum member");'''

CODE_ENVY_AGAIN = '''// envy again: the caller does Tier's math
price = price * tier.getPriceFactor();

// behavior stays with the owner
price = tier.price(price);'''

CODE_TINY = '''class TierDiscount {
    double factor(String t) { return t.equals("GOLD") ? 0.90 : 1.00; }
}

class TierShipping {
    boolean isFree(String t) { return t.equals("GOLD"); }
}

class TierPoints {
    int multiplier(String t) { return t.equals("GOLD") ? 3 : 1; }
}'''

CODE_DATES_BEFORE = '''// OrderPage
String shown = date.format(DateTimeFormatter.ofPattern("dd/MM/yyyy"));

// InvoicePdf
pdf.text(due.format(DateTimeFormatter.ofPattern("dd/MM/yyyy")));

// ReminderEmail
body += when.format(DateTimeFormatter.ofPattern("dd/MM/yyyy"));'''

CODE_DATES = '''final class Dates {
    private static final DateTimeFormatter DISPLAY =
        DateTimeFormatter.ofPattern("dd/MM/yyyy");

    static String display(LocalDate date) {
        return date.format(DISPLAY);
    }
}'''


def parts(code):
    """The blank-line-separated parts of a CODE_* string (same text, one panel each)."""
    return code.split("\n\n")


# ═════════════════════════════════════════════════════════════════════
# Code helpers
# ═════════════════════════════════════════════════════════════════════


# ═════════════════════════════════════════════════════════════════════
# Small UI pieces
# ═════════════════════════════════════════════════════════════════════


def place_top(m, x_left, top):
    return m.move_to([x_left + m.width / 2, top - m.height / 2, 0])


def panels(code, size=16, colors=PANEL_COLORS, buff=0.28):
    ps = VGroup(*[framed(CodeBlock(p, size), c) for p, c in zip(parts(code), colors)])
    return ps.arrange(DOWN, buff=buff, aligned_edge=LEFT)


def edit_mark(text="+1 edit", color=C_EDIT, size=16):
    return chip(text, color, size, mono=False, fill=0.2, pad=0.1)


def recipe_card(label="GOLD", w=1.0, h=0.7):
    r = RoundedRectangle(width=w, height=h, corner_radius=0.06).set_fill("#F3E9D2", 1).set_stroke("#B9A77E", 1.5)
    lines = VGroup(*[Line(LEFT * w * 0.32, RIGHT * w * 0.32, stroke_color="#B9A77E", stroke_width=1.5)
                     for _ in range(2)]).arrange(DOWN, buff=0.1).move_to(r).shift(DOWN * 0.1)
    t = C(label, 13, "#6B4E00", weight=BOLD).move_to(r.get_top() + DOWN * 0.15)
    return VGroup(r, lines, t)


# ═════════════════════════════════════════════════════════════════════
# Scene 1 — Hook: one small change, five files
# ═════════════════════════════════════════════════════════════════════
class S1Hook(VoiceScene):
    def construct(self):
        req = card("Product manager", ["“Let's add a Platinum tier.”"], C_CHANGE, width=4.6, size=22)
        req.move_to(LEFT * 4.2 + UP * 0.2)
        names = ["PriceCalculator", "ShippingService", "LoyaltyService", "InvoicePrinter", "TierNames"]
        cols = PANEL_COLORS + [GREY_B]
        tiles = VGroup(*[chip(n + ".java", c, 20, fill=0.12) for n, c in zip(names, cols)])
        tiles.arrange(DOWN, buff=0.38, aligned_edge=LEFT).move_to(RIGHT * 2.6)
        lines = VGroup(*[arrow(req.get_right(), t.get_left(), C_CHANGE, 3, buff=0.12) for t in tiles])
        marks = VGroup(*[edit_mark().next_to(t, RIGHT, buff=0.3) for t in tiles])

        with self.voice("s1_a") as v:
            self.play(FadeIn(req, shift=RIGHT * 0.2))
            self.wait_until(v, 0.72)
            one = T("one sentence", 20, DIM).next_to(req, DOWN, buff=0.2)
            self.play(FadeIn(one))

        with self.voice("s1_b") as v:
            for k, frac in enumerate([0.05, 0.3, 0.5, 0.66, 0.84]):
                self.wait_until(v, frac)
                self.play(GrowArrow(lines[k]), FadeIn(tiles[k], shift=RIGHT * 0.2), FadeIn(marks[k], scale=1.3),
                          run_time=0.6)

        with self.voice("s1_c") as v:
            flashes = [ShowPassingFlash(l.copy().set_stroke(WHITE, 6), time_width=0.6) for l in lines]
            holes = VGroup(*[VGroup(*[Dot(radius=0.05, color=C_EDIT).move_to(
                t.get_center() + np.array([dx, dy, 0])) for dx, dy in ((-0.9, 0.08), (0.2, -0.1), (1.0, 0.1))])
                for t in tiles])
            self.play(*flashes, run_time=0.6)
            self.play(LaggedStart(*[FadeIn(h, scale=2) for h in holes], lag_ratio=0.08), run_time=0.8)
            self.wait_until(v, 0.55)
            self.play(FadeOut(VGroup(req, one, tiles, lines, marks, holes)), run_time=0.6)
            title = title_card("Shotgun Surgery", "One change, one place.")
            self.play(Write(title[0]), run_time=1.1)
            self.play(FadeIn(title[1], shift=UP * 0.2))

        with self.voice("s1_d") as v:
            agenda = VGroup(*[chip(t, DIM, 18, mono=False, fill=0.08) for t in
                              ["what it looks like", "why it hurts", "how to spot it", "a single home"]])
            agenda.arrange(RIGHT, buff=0.3).next_to(title, DOWN, buff=0.7)
            self.play(LaggedStart(*[FadeIn(a, shift=UP * 0.15) for a in agenda], lag_ratio=0.5), run_time=v.duration * 0.8)
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 2 — What it looks like: one rule, four copies
# ═════════════════════════════════════════════════════════════════════
class S2Looks(VoiceScene):
    def construct(self):
        ps = panels(CODE_SCATTERED, 17).to_edge(LEFT, buff=0.4).shift(DOWN * 0.1)
        meaning = ["10% off", "free shipping", "3× points", "a badge"]

        with self.voice("s2_a") as v:
            self.play(LaggedStart(*[FadeIn(p, shift=RIGHT * 0.2) for p in ps], lag_ratio=0.25), run_time=1.6)

        with self.voice("s2_b") as v:
            boxes, labels = VGroup(), VGroup()
            for k, frac in enumerate([0.02, 0.27, 0.5, 0.74]):
                self.wait_until(v, frac)
                b = tok_box(ps[k], 1, '"GOLD"', C_CHANGE)
                l = T("GOLD: " + meaning[k], 22, PANEL_COLORS[k], weight=BOLD).move_to([3.9, ps[k].get_y(), 0],
                                                                                    aligned_edge=LEFT)
                boxes.add(b)
                labels.add(l)
                self.play(FadeIn(b), FadeIn(l, shift=LEFT * 0.2), run_time=0.5)

        with self.voice("s2_c") as v:
            self.wait_until(v, 0.3)
            master = recipe_card().move_to([2.8, 3.3, 0])
            cards = VGroup(*[recipe_card().move_to([2.8, p.get_y(), 0]) for p in ps])
            self.play(FadeIn(master, shift=DOWN * 0.2))
            self.play(LaggedStart(*[TransformFromCopy(master, c) for c in cards], lag_ratio=0.25), run_time=1.4)
            self.wait_until(v, 0.7)
            kit = T("4 kitchens, 4 copies of one recipe", 20, DIM).next_to(master, LEFT, buff=0.3)
            self.play(FadeIn(kit))

        with self.voice("s2_d") as v:
            self.play(FadeOut(VGroup(labels, cards, master, kit)), run_time=0.5)
            q = card("Martin Fowler, Refactoring", ["“Every time you make a change,", "you have to make a lot of",
                                                     "little edits to a lot of", "different classes.”"],
                     C_CHANGE, width=4.6, size=20).move_to([4.6, 0, 0])
            self.play(FadeIn(q, shift=LEFT * 0.2))
            self.play(LaggedStart(*[Indicate(b, color=C_EDIT, scale_factor=1.15) for b in boxes], lag_ratio=0.2))

        with self.voice("s2_e") as v:
            self.play(FadeOut(VGroup(ps, boxes, q)), run_time=0.6)
            head = T("Seen before: the State pattern lesson", 28, FG, weight=BOLD).to_edge(UP, buff=0.6)
            req = chip("+ MAINTENANCE mode", C_CHANGE, 22, mono=False).move_to(LEFT * 4.3)
            meths = VGroup(*[chip(m, FG, 20, fill=0.06) for m in ["pressButton()", "insertCoin()", "refill()", "cancel()"]])
            meths.arrange(DOWN, buff=0.4, aligned_edge=LEFT).move_to(RIGHT * 0.6)
            ls = VGroup(*[arrow(req.get_right(), m.get_left(), C_CHANGE, 3, buff=0.12) for m in meths])
            cases = VGroup(*[edit_mark("+ case MAINTENANCE", C_EDIT, 16).next_to(m, RIGHT, buff=0.3) for m in meths])
            self.play(FadeIn(head), FadeIn(req))
            self.wait_until(v, 0.3)
            self.play(LaggedStart(*[AnimationGroup(GrowArrow(a), FadeIn(m), FadeIn(c)) for a, m, c in zip(ls, meths, cases)],
                                  lag_ratio=0.3), run_time=2.0)
            self.wait_until(v, 0.78)
            same = T("same smell, inside one class", 24, C_EDIT).to_edge(DOWN, buff=0.7)
            self.play(FadeIn(same, shift=UP * 0.15))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 3 — Why it hurts: the edit you forget
# ═════════════════════════════════════════════════════════════════════
class S3Hurts(VoiceScene):
    def construct(self):
        x0 = -6.7
        old = panels(CODE_SCATTERED, 16)
        new_price, new_loyal = [framed(CodeBlock(p, 16), c) for p, c in zip(parts(CODE_PLATINUM_EDITS),
                                                                            (C_PRICE, C_LOYAL))]
        tops = [3.4, 1.85, 0.6, -0.95]
        for p, t in zip(old, tops):
            place_top(p, x0, t)
        place_top(new_price, x0, tops[0])
        place_top(new_loyal, x0, tops[2])
        rx = 4.6

        with self.voice("s3_a") as v:
            self.play(FadeIn(old), run_time=0.8)
            self.wait_until(v, 0.12)
            morph(self, old[0], [(new_price, {0: 0, 1: 1})], run_time=1.0)
            self.play(FadeIn(new_price.line_box(2, color=C_OWNER, opacity=0.2)), run_time=0.4)
            self.wait_until(v, 0.42)
            morph(self, old[2], [(new_loyal, {0: 0, 1: 1})], run_time=1.0)
            self.play(FadeIn(new_loyal.line_box(2, color=C_OWNER, opacity=0.2)), run_time=0.4)
            self.wait_until(v, 0.72)
            inv = edit_mark("+ PLATINUM badge", C_OWNER, 18).next_to(old[3], RIGHT, buff=0.35)
            self.play(FadeIn(inv, shift=LEFT * 0.2))

        with self.voice("s3_b") as v:
            self.wait_until(v, 0.05)
            ring = DashedVMobject(SurroundingRectangle(old[1], buff=0.12, corner_radius=0.15).set_stroke(C_EDIT, 3),
                                  num_dashes=50)
            fg = T("forgotten", 20, C_EDIT, weight=BOLD).next_to(ring, RIGHT, buff=0.25)
            self.play(Create(ring), FadeIn(fg))
            self.wait_until(v, 0.3)
            nothing = VGroup(T("compiles ✓", 20, DIM), T("tests green ✓", 20, DIM)).arrange(DOWN, buff=0.12,
                                                                                         aligned_edge=LEFT)
            nothing.next_to(fg, RIGHT, buff=0.4)
            self.play(FadeIn(nothing))
            self.wait_until(v, 0.6)
            pays = chip("Platinum customer pays shipping", C_EDIT, 18, mono=False).move_to([rx, -2.45, 0])
            self.play(FadeIn(pays, shift=UP * 0.2))

        with self.voice("s3_c") as v:
            big = T("It's the one\nyou forget.", 36, C_EDIT, weight=BOLD, line_spacing=1.1).move_to([rx, 2.7, 0])
            self.wait_until(v, 0.3)
            self.play(Write(big), run_time=1.2)

        with self.voice("s3_d") as v:
            self.play(FadeOut(VGroup(pays, nothing)), run_time=0.4)
            costs = VGroup(*[chip(t, C_EDIT, 18, mono=False) for t in
                             ["missed spots", "slow changes", "merge conflicts", "the rule lives nowhere"]])
            costs.arrange(RIGHT, buff=0.3).to_edge(DOWN, buff=0.45)
            for k, frac in enumerate([0.02, 0.25, 0.48, 0.66]):
                self.wait_until(v, frac)
                self.play(FadeIn(costs[k], shift=UP * 0.2), run_time=0.5)
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 4 — How to spot it: four signals
# ═════════════════════════════════════════════════════════════════════
class S4Spotting(VoiceScene):
    def construct(self):
        head = T("Four signals", 32, FG, weight=BOLD).to_edge(UP, buff=0.4).to_edge(LEFT, buff=0.6)
        texts = ["Search hits:\nsame literal, many files", "Co-change: files that\nchange together",
                 "Parallel conditionals:\nsame switch, many classes", "Checklists:\n“also update…”"]
        rows = VGroup()
        for k, t in enumerate(texts):
            circ = Circle(radius=0.24).set_fill(C_CHANGE, 0.2).set_stroke(C_CHANGE, 2.5)
            n = VGroup(circ, T(str(k + 1), 20, C_CHANGE, weight=BOLD).move_to(circ))
            rows.add(VGroup(n, T(t, 20, FG, line_spacing=1.0).next_to(n, RIGHT, buff=0.3)))
        rows.arrange(DOWN, buff=0.5, aligned_edge=LEFT).next_to(head, DOWN, buff=0.5).align_to(head, LEFT)
        cx = 3.0

        def dim(j, o):
            circ, num = rows[j][0]
            return [circ.animate.set_stroke(opacity=o).set_fill(opacity=0.2 * o), num.animate.set_opacity(o),
                    rows[j][1].animate.set_opacity(o)]

        with self.voice("s4_a") as v:
            self.play(FadeIn(head, shift=DOWN * 0.2))

        with self.voice("s4_b") as v:
            self.play(FadeIn(rows[0], shift=RIGHT * 0.2))
            grep = CodeBlock(CODE_GREP, 15).move_to([0, -2.45, 0])
            self.wait_until(v, 0.3)
            self.play(FadeIn(grep.bg), show_lines(grep, range(5), lag=0.3), run_time=1.6)
            self.remove(*grep.lines)
            self.add(grep)
            hits = VGroup(*[tok_box(grep, i, '"GOLD"', C_CHANGE) for i in range(1, 5)])
            self.play(LaggedStart(*[FadeIn(h) for h in hits], lag_ratio=0.2), run_time=0.8)

        with self.voice("s4_c") as v:
            self.play(*dim(0, 0.35), FadeIn(rows[1], shift=RIGHT * 0.2), FadeOut(VGroup(grep, hits)))
            files = ["PriceCalculator", "ShippingService", "LoyaltyService", "InvoicePrinter", "CartController"]
            fcols = PANEL_COLORS + [GREY_B]
            ys = [1.6, 1.0, 0.4, -0.2, -0.8]
            xs = [2.6 + 0.75 * k for k in range(6)]
            labs = VGroup(*[C(f, 15, c).move_to([2.2, y, 0], aligned_edge=RIGHT) for f, c, y in zip(files, fcols, ys)])
            hdr = VGroup(*[C(f"c{k + 1}", 14, DIM).move_to([x, 2.25, 0]) for k, x in enumerate(xs)])
            cap = T("commits", 16, DIM).next_to(hdr, UP, buff=0.12)
            changed = {0: [4], 1: [0, 1, 2, 3], 2: [4], 3: [0, 1, 2, 3], 4: [4], 5: [0, 1, 2, 3]}
            dots = VGroup()
            tier_cols = VGroup()
            for c, rows_on in changed.items():
                for r in rows_on:
                    dots.add(Dot([xs[c], ys[r], 0], radius=0.11, color=fcols[r]))
                if c in (1, 3, 5):
                    tier_cols.add(RoundedRectangle(width=0.5, height=3.0, corner_radius=0.12).move_to([xs[c], 0.7, 0])
                                  .set_stroke(C_CHANGE, 2.5).set_fill(opacity=0))
            self.wait_until(v, 0.25)
            self.play(FadeIn(labs), FadeIn(hdr), FadeIn(cap), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(d, scale=1.5) for d in dots], lag_ratio=0.06), run_time=1.6)
            self.wait_until(v, 0.7)
            self.play(Create(tier_cols), run_time=0.8)
            secret = T("they always change together", 20, C_CHANGE).move_to([cx + 1.2, -1.5, 0])
            self.play(FadeIn(secret))
            grid = VGroup(labs, hdr, cap, dots, tier_cols, secret)

        with self.voice("s4_d") as v:
            self.play(*dim(1, 0.35), FadeIn(rows[2], shift=RIGHT * 0.2), FadeOut(grid))
            sws = VGroup()
            for n, c in zip(["PriceCalculator", "ShippingService", "LoyaltyService"], PANEL_COLORS):
                lab = C(n, 16, c, weight=BOLD)
                sw = CodeBlock("switch (tier) {\n    case GOLD -> ...\n}", 16)
                framed(sw, c)
                sws.add(VGroup(lab, sw).arrange(DOWN, buff=0.1, aligned_edge=LEFT))
            sws.arrange(DOWN, buff=0.25, aligned_edge=LEFT).move_to([cx + 0.6, 0.3, 0])
            self.wait_until(v, 0.2)
            self.play(LaggedStart(*[FadeIn(s, shift=UP * 0.2) for s in sws], lag_ratio=0.3), run_time=1.4)

        with self.voice("s4_e") as v:
            self.play(*dim(2, 0.35), FadeIn(rows[3], shift=RIGHT * 0.2), FadeOut(sws))
            note = Square(3.4).set_fill("#FFE98A", 1).set_stroke(width=0).rotate(-3 * DEGREES)
            txt = VGroup(T("When you add a tier,", 19, "#3A2F00", weight=BOLD), T("also update:", 19, "#3A2F00", weight=BOLD),
                         *[C("• " + n, 16, "#3A2F00") for n in ["PriceCalculator", "ShippingService", "LoyaltyService",
                                                              "InvoicePrinter", "TierNames"]])
            txt.arrange(DOWN, buff=0.1, aligned_edge=LEFT).move_to(note).rotate(-3 * DEGREES)
            sticky = VGroup(note, txt).move_to([cx + 0.6, 0.4, 0])
            self.wait_until(v, 0.2)
            self.play(FadeIn(sticky, shift=DOWN * 0.3, scale=0.9))
            self.wait_until(v, 0.75)
            lbl = T("the smell, written down", 22, C_EDIT, weight=BOLD).next_to(sticky, DOWN, buff=0.3)
            self.play(FadeIn(lbl, shift=UP * 0.15))

        with self.voice("s4_f") as v:
            self.play(*dim(3, 1.0), *[a for j in range(3) for a in dim(j, 1.0)], FadeOut(VGroup(sticky, lbl)))
            rule = T("If files always change together,\nthe knowledge they share\nwants to live together.", 30,
                     C_CHANGE, weight=BOLD, line_spacing=1.15).move_to([cx + 0.6, 0.2, 0])
            self.wait_until(v, 0.3)
            self.play(Write(rule), run_time=2.0)
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 5 — The key insight: give the knowledge a single owner
# ═════════════════════════════════════════════════════════════════════
class S5SingleOwner(VoiceScene):
    def construct(self):
        ps = panels(CODE_SCATTERED, 16).to_edge(LEFT, buff=0.4).shift(DOWN * 0.15)
        mems = ["priceFactor  0.90", "freeShipping true", "pointsMultiplier 3", 'badge "Gold member"',
                "price(base)", "freeShipping()", "points(base)", "badge()"]
        tier = UMLClass("Tier", mems, color=C_OWNER, size=20)
        tier.move_to([4.6, -0.2, 0])
        for m in tier.members:
            m.set_opacity(0)
        for m in tier.members[4:]:
            m.set_color(C_OWNER)

        with self.voice("s5_a") as v:
            self.play(FadeIn(ps), run_time=0.8)
            self.wait_until(v, 0.3)
            master = recipe_card("GOLD", 1.8, 1.2).move_to(tier)
            mt = T("one master recipe", 20, C_OWNER).next_to(master, DOWN, buff=0.2)
            self.play(FadeIn(master, scale=0.8), FadeIn(mt))
            self.wait_until(v, 0.7)
            self.play(FadeOut(master), FadeOut(mt), FadeIn(VGroup(tier.box, tier.title, *tier.submobjects[1:2])),
                      run_time=0.8)
            self.add(tier)

        with self.voice("s5_b") as v:
            tag = chip("Move Field", C_OWNER, 20, mono=False).next_to(tier, UP, buff=0.3)
            self.play(FadeIn(tag, shift=DOWN * 0.15))
            srcs = [(0, "0.90"), (1, "return 0.0"), (2, "base * 3"), (3, '"Gold member"')]
            for k, (frac, (line_k, needle)) in enumerate(zip([0.32, 0.5, 0.66, 0.84], srcs)):
                self.wait_until(v, frac)
                src = tok(ps[line_k], 1, needle).copy()
                self.play(ReplacementTransform(src, tier.members[k].copy().set_opacity(1)),
                          tier.members[k].animate.set_opacity(1), run_time=0.7)
            self.remove(*[m for m in self.mobjects if m not in (ps, tier, tag) and m not in ps])
            self.add(tier, tag)

        with self.voice("s5_c") as v:
            tag2 = chip("Move Method", C_OWNER, 20, mono=False).move_to(tag)
            self.play(FadeOut(tag, shift=UP * 0.2), FadeIn(tag2, shift=UP * 0.2))
            for k, frac in enumerate([0.3, 0.5, 0.65, 0.8]):
                self.wait_until(v, frac)
                self.play(tier.members[4 + k].animate.set_opacity(1), run_time=0.4)
            tag = tag2

        with self.voice("s5_d") as v:
            callers = panels(CODE_CALLERS, 16)
            for c, p in zip(callers, ps):
                c.align_to(p, LEFT).align_to(p, UP)
            for k in range(4):
                morph(self, ps[k], [(callers[k], {0: 0, 1: 1})], run_time=0.6 if k else 0.9)
            self.wait_until(v, 0.55)
            ask = VGroup(*[arrow(c.get_right(), tier.box.get_left(), C_OWNER, 2.5, buff=0.15) for c in callers])
            self.play(LaggedStart(*[GrowArrow(a) for a in ask], lag_ratio=0.2), run_time=1.0)

        with self.voice("s5_e") as v:
            self.play(FadeOut(VGroup(callers, ask, tag)), run_time=0.5)
            full = framed(CodeBlock(CODE_TIER, 14), C_OWNER).to_edge(LEFT, buff=0.35)
            self.play(ReplacementTransform(tier, full), run_time=1.0)
            fe = card("Feature Envy", ["one method moves", "to its data"], C_EDIT, width=4.0, size=20)
            ss = card("Shotgun Surgery", ["many copies of a rule", "move into one place"], C_OWNER, width=4.0, size=20)
            VGroup(fe, ss).arrange(DOWN, buff=0.4).move_to([4.8, 0, 0])
            self.wait_until(v, 0.35)
            self.play(FadeIn(fe, shift=LEFT * 0.2))
            self.wait_until(v, 0.65)
            self.play(FadeIn(ss, shift=LEFT * 0.2))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 6 — One change, one place (and the Feature Envy warning)
# ═════════════════════════════════════════════════════════════════════
class S6OnePlace(VoiceScene):
    def construct(self):
        header = framed(CodeBlock("\n".join(CODE_TIER.split("\n")[:3]), 18), C_OWNER)
        place_top(header, -6.7, 1.9)
        callers = framed(CodeBlock(CODE_CALLERS, 15), GREY_B)
        place_top(callers, 1.9, 1.9)
        cl = T("callers", 20, DIM).next_to(callers, UP, buff=0.12).align_to(callers, LEFT)

        with self.voice("s6_a") as v:
            req = chip("“Add a Platinum tier.”", C_CHANGE, 22, mono=False).move_to([-3.4, 3.2, 0])
            self.play(FadeIn(req, shift=DOWN * 0.2), FadeIn(header), FadeIn(callers), FadeIn(cl))
            self.wait_until(v, 0.45)
            a = arrow(req.get_bottom(), header.get_top(), C_CHANGE, 4, buff=0.1)
            self.play(GrowArrow(a))
            new = framed(CodeBlock(CODE_TIER_PLATINUM, 18), C_OWNER)
            place_top(new, -6.7, 1.9)
            morph(self, header, [(new, {0: 0, 1: 1, 2: 2})], run_time=1.0)
            fl = new.line_box(3, color=C_OWNER, opacity=0.3)
            one = chip("one line, one file", C_OWNER, 20, mono=False).next_to(new, DOWN, buff=0.35).align_to(new, LEFT)
            self.play(FadeIn(fl), FadeIn(one, shift=UP * 0.15))

        with self.voice("s6_b") as v:
            ok = T("unchanged ✓", 20, OK, weight=BOLD).next_to(callers, DOWN, buff=0.25)
            self.play(FadeIn(ok))
            self.wait_until(v, 0.45)
            comp = chip("compiler checks every use", C_OWNER, 20, mono=False).next_to(one, DOWN, buff=0.3).align_to(one, LEFT)
            self.play(FadeIn(comp, shift=UP * 0.15))
            self.wait_until(v, 0.78)
            nofile = T("no fourth file to forget", 22, FG).next_to(comp, DOWN, buff=0.3).align_to(comp, LEFT)
            self.play(FadeIn(nofile))

        with self.voice("s6_c") as v:
            self.play(FadeOut(Group(*self.mobjects)), run_time=0.6)
            code = CodeBlock(CODE_ENVY_AGAIN, 20).move_to(LEFT * 1.3 + UP * 0.3)
            self.play(FadeIn(code.bg), show_lines(code, [0, 1]), run_time=0.8)
            self.remove(*code.lines[:2])
            self.add(code.bg, code.lines[0], code.lines[1])
            self.wait_until(v, 0.5)
            b1 = code.line_box(1, color=C_EDIT, opacity=0.2)
            fe = chip("Feature Envy", C_EDIT, 20, mono=False).next_to(code, RIGHT, buff=0.35).set_y(code.lines[1].get_y())
            self.play(FadeIn(b1), FadeIn(fe, shift=LEFT * 0.2))
            self.wait_until(v, 0.8)
            back = T("…and the scattering creeps back", 22, C_EDIT).next_to(code, DOWN, buff=0.35)
            self.play(FadeIn(back))

        with self.voice("s6_d") as v:
            self.play(FadeOut(back), show_lines(code, [3, 4]), run_time=0.7)
            self.remove(*code.lines)
            self.add(code)
            b2 = code.line_box(4, color=C_OWNER, opacity=0.2)
            own = chip("owner", C_OWNER, 20, mono=False).next_to(code, RIGHT, buff=0.35).set_y(code.lines[4].get_y())
            self.play(FadeIn(b2), FadeIn(own, shift=LEFT * 0.2))
            self.wait_until(v, 0.72)
            cap = T("One change, one place.", 36, C_CHANGE, weight=BOLD).to_edge(DOWN, buff=0.7)
            self.play(Write(cap), run_time=1.0)
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 7 — Inline Class: tiny classes that always change together
# ═════════════════════════════════════════════════════════════════════
class S7InlineClass(VoiceScene):
    def construct(self):
        ps = panels(CODE_TINY, 15, colors=[C_PRICE, C_SHIP, C_LOYAL], buff=0.35).to_edge(LEFT, buff=0.3)
        ps.shift(UP * 0.4)

        with self.voice("s7_a") as v:
            for k, frac in enumerate([0.3, 0.55, 0.78]):
                self.wait_until(v, frac)
                self.play(FadeIn(ps[k], shift=RIGHT * 0.2), run_time=0.6)

        with self.voice("s7_b") as v:
            golds = VGroup(*[tok_box(p, 1, '"GOLD"', C_EDIT) for p in ps])
            self.play(FadeIn(golds))
            req = chip("+ PLATINUM", C_CHANGE, 22).move_to([5.4, 3.1, 0])
            marks = VGroup(*[edit_mark().next_to(p, RIGHT, buff=0.3) for p in ps])
            ls = VGroup(*[arrow(req.get_bottom(), m.get_top() + UP * 0.02, C_CHANGE, 2.5, buff=0.08) for m in marks])
            self.wait_until(v, 0.3)
            self.play(FadeIn(req))
            self.play(LaggedStart(*[AnimationGroup(GrowArrow(l), FadeIn(m)) for l, m in zip(ls, marks)], lag_ratio=0.3),
                      run_time=1.2)
            self.wait_until(v, 0.75)
            tog = T("always change together", 22, C_EDIT).next_to(ps, DOWN, buff=0.35).align_to(ps, LEFT)
            self.play(FadeIn(tog))

        with self.voice("s7_c") as v:
            tag = chip("Inline Class", C_OWNER, 22, mono=False).move_to([0, 3.2, 0])
            self.play(FadeIn(tag), FadeOut(VGroup(req, marks, ls, tog, golds)))
            tier = UMLClass("Tier", ["price(base)", "freeShipping()", "points(base)"], color=C_OWNER, size=30)
            tier.move_to(DOWN * 0.1)
            self.remove(*ps)
            self.add(ps)
            self.wait_until(v, 0.2)
            self.play(ps.animate.arrange(DOWN, buff=0.0, aligned_edge=LEFT).scale(0.7).move_to(tier), run_time=1.0)
            self.play(ReplacementTransform(ps, tier), run_time=1.0)
            self.wait_until(v, 0.6)
            drawers = T("three drawers, one spoon each → one drawer", 24, DIM).to_edge(DOWN, buff=0.8)
            self.play(FadeIn(drawers, shift=UP * 0.15))

        with self.voice("s7_d") as v:
            one = chip("+ PLATINUM: one line", C_OWNER, 20).next_to(tier, RIGHT, buff=0.5)
            self.wait_until(v, 0.5)
            self.play(FadeIn(one, shift=LEFT * 0.2))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 8 — Second example: the date format
# ═════════════════════════════════════════════════════════════════════
class S8Dates(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_DATES_BEFORE, 15)
        place_top(code, -6.8, 3.5)
        pat = 'DateTimeFormatter.ofPattern("dd/MM/yyyy")'

        with self.voice("s8_a") as v:
            self.play(FadeIn(code.bg), run_time=0.3)
            for k, frac in enumerate([0.05, 0.4, 0.55]):
                self.wait_until(v, frac)
                self.play(FadeIn(code.lines[3 * k]), FadeIn(code.lines[3 * k + 1], shift=RIGHT * 0.2), run_time=0.5)
            self.remove(*code.lines)
            self.add(code)
            self.wait_until(v, 0.75)
            boxes = VGroup(*[tok_box(code, i, pat, C_EDIT) for i in (1, 4, 7)])
            self.play(LaggedStart(*[FadeIn(b) for b in boxes], lag_ratio=0.25), run_time=0.9)

        with self.voice("s8_b") as v:
            req = chip("ISO dates: yyyy-MM-dd", C_CHANGE, 20).move_to([4.9, 0.0, 0])
            self.play(FadeIn(req, shift=LEFT * 0.2))
            self.wait_until(v, 0.5)
            marks = VGroup(*[edit_mark().move_to([3.6, code.lines[i].get_y(), 0]) for i in (1, 4, 7)])
            self.play(LaggedStart(*[FadeIn(m, scale=1.3) for m in marks], lag_ratio=0.3), run_time=1.0)

        with self.voice("s8_c") as v:
            dates = framed(CodeBlock(CODE_DATES, 16), C_OWNER)
            place_top(dates, -6.8, -0.35)
            self.play(FadeOut(marks), FadeOut(req), FadeIn(dates.bg), show_lines(dates, [0, 1, 3, 4, 5, 6, 7]),
                      run_time=0.8)
            self.wait_until(v, 0.25)
            self.play(*[ReplacementTransform(tok(code, i, pat).copy(), dates.lines[2].copy()) for i in (1, 4, 7)],
                      FadeIn(dates.lines[2]), run_time=1.2)
            self.remove(*[m for m in self.mobjects if m not in (code, boxes, dates, dates.bg) and m not in dates.lines])
            self.remove(*dates.lines)
            self.add(dates)
            self.wait_until(v, 0.7)
            calls = VGroup(*[C(f"Dates.display({n})", 17, C_OWNER) for n in ("date", "due", "when")])
            calls.arrange(DOWN, buff=0.35, aligned_edge=LEFT).move_to([4.4, -1.6, 0])
            ct = T("every page calls", 18, DIM).next_to(calls, UP, buff=0.2).align_to(calls, LEFT)
            self.play(FadeIn(ct), LaggedStart(*[FadeIn(c, shift=LEFT * 0.2) for c in calls], lag_ratio=0.25),
                      code.animate.set_opacity(0.4), boxes.animate.set_stroke(opacity=0.4).set_fill(opacity=0.1))

        with self.voice("s8_d") as v:
            self.wait_until(v, 0.2)
            const = chip("constant alone: not enough", C_EDIT, 18, mono=False).move_to([4.6, 0.05, 0])
            self.play(FadeIn(const, shift=LEFT * 0.2))
            self.play(Circumscribe(VGroup(*dates.lines[4:7]), color=C_OWNER))
            self.wait_until(v, 0.7)
            old = tok(dates, 2, '"dd/MM/yyyy"')
            iso = C('"yyyy-MM-dd"', 16, "#E6DB74").move_to(old)
            self.play(FadeOut(old, shift=UP * 0.2), FadeIn(iso, shift=UP * 0.2))
            one = chip("one edit", C_OWNER, 18, mono=False).next_to(dates, RIGHT, buff=0.3).set_y(dates.lines[2].get_y())
            self.play(FadeIn(one), FadeIn(SurroundingRectangle(iso, buff=0.05).set_stroke(C_OWNER, 2.5)))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 9 — The mirror image: Divergent Change
# ═════════════════════════════════════════════════════════════════════
class S9Divergent(VoiceScene):
    def construct(self):
        lx, rx = -3.6, 3.6
        div = DashedLine(UP * 3.4, DOWN * 2.6, stroke_color=DIM, stroke_width=2)
        t1 = T("Shotgun Surgery", 30, C_EDIT, weight=BOLD).move_to([lx, 3.0, 0])
        t2 = T("Divergent Change", 30, C_DIVERGE, weight=BOLD).move_to([rx, 3.0, 0])

        with self.voice("s9_a") as v:
            self.play(FadeIn(t1), Create(div))
            self.wait_until(v, 0.45)
            self.play(FadeIn(t2))

        with self.voice("s9_b") as v:
            ch = chip("+ Platinum tier", C_CHANGE, 20, mono=False).move_to([lx, 1.8, 0])
            cls = VGroup(*[chip(n, c, 16, fill=0.12) for n, c in zip(
                ["PriceCalculator", "ShippingService", "LoyaltyService", "InvoicePrinter"], PANEL_COLORS)])
            cls.arrange_in_grid(2, 2, buff=(0.25, 0.9)).move_to([lx, -0.4, 0])
            ar = VGroup(*[arrow(ch.get_bottom(), c.get_top(), C_CHANGE, 2.5, buff=0.08) for c in cls])
            self.play(FadeIn(ch))
            self.wait_until(v, 0.35)
            self.play(LaggedStart(*[AnimationGroup(GrowArrow(a), FadeIn(c)) for a, c in zip(ar, cls)], lag_ratio=0.2),
                      run_time=1.4)
            l1 = T("one change → many classes", 22, FG).move_to([lx, -1.75, 0])
            self.play(FadeIn(l1))

        with self.voice("s9_c") as v:
            cust = chip("Customer", C_DIVERGE, 24).move_to([rx, -0.6, 0])
            chs = VGroup(*[chip(n, c, 16, mono=False, fill=0.12) for n, c in zip(
                ["tax rules", "email templates", "database schema"], [C_PRICE, C_SHIP, C_INVOICE])])
            chs.arrange(RIGHT, buff=0.25).move_to([rx, 1.8, 0])
            ar2 = VGroup(*[arrow(c.get_bottom(), cust.get_top(), c[0].get_stroke_color(), 2.5, buff=0.08) for c in chs])
            self.play(FadeIn(cust))
            for k, frac in enumerate([0.4, 0.6, 0.8]):
                self.wait_until(v, frac)
                self.play(FadeIn(chs[k], shift=DOWN * 0.15), GrowArrow(ar2[k]), run_time=0.5)
            l2 = T("one class ← many changes", 22, FG).move_to([rx, -1.75, 0])
            self.play(FadeIn(l2))

        with self.voice("s9_d") as v:
            f1 = chip("consolidate: Move Method / Field, Inline Class", C_OWNER, 15, mono=False).move_to([lx, -2.55, 0])
            f2 = chip("split: Extract Class", C_OWNER, 15, mono=False).move_to([rx, -2.55, 0])
            self.wait_until(v, 0.15)
            self.play(FadeIn(f1, shift=UP * 0.15))
            self.wait_until(v, 0.7)
            self.play(FadeIn(f2, shift=UP * 0.15))

        with self.voice("s9_e") as v:
            cap = T("Things that change together belong together.", 30, C_CHANGE, weight=BOLD).to_edge(DOWN, buff=0.35)
            self.wait_until(v, 0.1)
            self.play(Write(cap), run_time=1.4)
            self.wait_until(v, 0.6)
            srp = T("Single Responsibility: one reason to change", 20, DIM).next_to(cap, UP, buff=0.18)
            self.play(FadeOut(VGroup(f1, f2)), FadeIn(srp))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 10 — When it's acceptable
# ═════════════════════════════════════════════════════════════════════
class S10Acceptable(VoiceScene):
    def construct(self):
        head = T("Is every multi-file change a smell?", 32, FG, weight=BOLD).to_edge(UP, buff=0.4)

        with self.voice("s10_a") as v:
            self.play(FadeIn(head, shift=DOWN * 0.2))
            self.wait_until(v, 0.3)
            no = T("No.", 32, C_EDIT, weight=BOLD).next_to(head, DOWN, buff=0.25)
            self.play(FadeIn(no, scale=1.3))

        with self.voice("s10_b") as v:
            self.play(FadeOut(no), run_time=0.3)
            names = ["Form (UI)", "API", "Domain", "Database"]
            cols = [C_INVOICE, C_SHIP, C_PRICE, C_LOYAL]
            layers = VGroup(*[VGroup(RoundedRectangle(width=4.2, height=0.7, corner_radius=0.1).set_fill(c, 0.12)
                                     .set_stroke(c, 2.5)) for c in cols]).arrange(DOWN, buff=0.15)
            layers.move_to([-3.4, 0.0, 0])
            for L, n, c in zip(layers, names, cols):
                L.add(T(n, 20, c, weight=BOLD).move_to(L[0].get_left() + RIGHT * 0.25, aligned_edge=LEFT))
            phones = VGroup(*[edit_mark("+ phone", C_OWNER, 16).move_to(L[0].get_right() + LEFT * 0.75) for L in layers])
            self.play(LaggedStart(*[FadeIn(L) for L in reversed(layers)], lag_ratio=0.2), run_time=1.0)
            self.wait_until(v, 0.4)
            self.play(LaggedStart(*[FadeIn(p, scale=1.3) for p in reversed(phones)], lag_ratio=0.25), run_time=1.2)
            self.wait_until(v, 0.75)
            by = T("by design: one edit per layer", 20, C_OWNER).next_to(layers, DOWN, buff=0.25)
            self.play(FadeIn(by))

        with self.voice("s10_c") as v:
            svc = VGroup(*[VGroup(RoundedRectangle(width=2.6, height=1.6, corner_radius=0.15).set_fill(PANEL, 1)
                                  .set_stroke(C_SHIP, 2.5)) for _ in range(2)]).arrange(RIGHT, buff=0.5)
            svc.move_to([3.6, 0.3, 0])
            for s_, n in zip(svc, ["Orders", "Billing"]):
                s_.add(T(n + " service", 18, C_SHIP, weight=BOLD).move_to(s_[0].get_top() + DOWN * 0.3))
                s_.add(chip("formatMoney()", C_PRICE, 15, fill=0.12).move_to(s_[0].get_center() + DOWN * 0.2))
            dup = T("deliberate duplication", 20, C_OWNER).next_to(svc, DOWN, buff=0.25)
            self.play(FadeIn(svc, shift=LEFT * 0.2))
            self.wait_until(v, 0.5)
            self.play(FadeIn(dup))

        with self.voice("s10_d") as v:
            q = chip("Same knowledge, or just similar code?", C_CHANGE, 22, mono=False).move_to(DOWN * 2.5)
            self.wait_until(v, 0.3)
            self.play(FadeIn(q, shift=UP * 0.2))

        with self.voice("s10_e") as v:
            self.play(FadeOut(VGroup(layers, phones, by, svc, dup, q)), run_time=0.6)
            a = T("Not: how many files did I touch?", 30, DIM)
            b = T("But: am I editing one copied rule?", 34, C_CHANGE, weight=BOLD)
            VGroup(a, b).arrange(DOWN, buff=0.5).move_to(DOWN * 0.2)
            self.play(FadeIn(a))
            self.wait_until(v, 0.4)
            self.play(FadeIn(b, shift=UP * 0.15))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 11 — Recap
# ═════════════════════════════════════════════════════════════════════
class S11Recap(VoiceScene):
    def construct(self):
        def row(label, color, items):
            l = T(label, 28, color, weight=BOLD)
            cs = VGroup(*[chip(t, color, 19, mono=False, fill=0.12) for t in items]).arrange(RIGHT, buff=0.25)
            return VGroup(l, cs)

        spot = row("Spot it", C_EDIT, ["search hits", "co-change", "parallel conditionals", "checklists"])
        fix = row("Fix it", C_OWNER, ["single owner", "Move Method / Field", "Inline Class"])
        opp = row("Opposite", C_DIVERGE, ["Divergent Change → split (Extract Class)"])
        rows = VGroup(spot, fix, opp).arrange(DOWN, buff=0.7, aligned_edge=LEFT)
        lx = -6.4
        for r in rows:
            r[0].move_to([lx, r.get_y(), 0], aligned_edge=LEFT)
            r[1].move_to([lx + 2.4, r.get_y(), 0], aligned_edge=LEFT)
        rows.move_to(DOWN * 0.2)

        with self.voice("s11_a") as v:
            d = T("One change forces many small edits across many classes.", 26, FG).to_edge(UP, buff=0.6)
            self.play(FadeIn(d, shift=DOWN * 0.2))
            self.wait_until(v, 0.5)
            self.play(FadeIn(spot[0]))
            for k, frac in enumerate([0.58, 0.7, 0.8, 0.9]):
                self.wait_until(v, frac)
                self.play(FadeIn(spot[1][k], shift=RIGHT * 0.2), run_time=0.35)

        with self.voice("s11_b") as v:
            self.play(FadeIn(fix[0]), FadeIn(fix[1][0], shift=RIGHT * 0.2))
            self.wait_until(v, 0.25)
            self.play(FadeIn(fix[1][1], shift=RIGHT * 0.2), run_time=0.4)
            self.play(FadeIn(fix[1][2], shift=RIGHT * 0.2), run_time=0.4)
            self.wait_until(v, 0.6)
            self.play(FadeIn(opp, shift=RIGHT * 0.2))

        with self.voice("s11_c") as v:
            self.play(FadeOut(VGroup(d, rows)), run_time=0.6)
            card_ = recipe_card("TIER", 1.6, 1.1).move_to(UP * 1.7)
            l1 = T("Things that change together belong together.", 32, DIM)
            l2 = T("One change, one place.", 46, C_CHANGE, weight=BOLD)
            VGroup(l1, l2).arrange(DOWN, buff=0.45).move_to(DOWN * 0.9)
            self.play(FadeIn(card_, scale=0.8), FadeIn(l1))
            self.wait_until(v, 0.5)
            self.play(Write(l2), run_time=1.4)
        self.wait(1.5)
        self.clear_all()


SCENES = ["S1Hook", "S2Looks", "S3Hurts", "S4Spotting", "S5SingleOwner", "S6OnePlace", "S7InlineClass", "S8Dates",
          "S9Divergent", "S10Acceptable", "S11Recap"]
