"""Long Method — narrated explainer (ManimCE + qwen-tts voiceover).

Render one scene:   LESSON=long-method .venv/bin/manim -ql --disable_caching --media_dir media/long-method \
                        lessons/long-method/video.py S1Hook
Render everything:  LESSON=long-method ./render.sh [l|m|h|k]
Code strings are byte-identical copies of lessons/long-method/outline.md.
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # repo root: components.py, lesson.py
from components import *

# ═════════════════════════════════════════════════════════════════════
# Lesson palette (outline.md): one color per section / concept, everywhere
# ═════════════════════════════════════════════════════════════════════
C_GROSS = "#F4B400"     # gross pay (Mermaid c4)
C_TAX = "#58C4DD"       # tax (c1)
C_DED = "#9A72AC"       # pension / deductions (c5)
C_PRINT = "#9CC3FF"     # printing (c6)
C_NAMED = "#83C167"     # extracted, named methods (good / c2)
C_PAIN = "#FF6F61"      # the smell / pain (bad / c3)
C_EMPH = HILITE         # emphasis (hl)
C_GRACE, C_NIGHT, C_RATE = C_TAX, C_DED, C_GROSS   # parking: grace period, night, hourly rate
SECTION_COLORS = [C_GROSS, C_TAX, C_DED, C_PRINT]

# ═════════════════════════════════════════════════════════════════════
# Code (copied byte-for-byte from outline.md)
# ═════════════════════════════════════════════════════════════════════
CODE_LONG = '''void printPayslip(Employee e) {
    // calculate gross pay
    double gross = e.getHourlyRate() * Math.min(e.getHours(), 40);
    if (e.getHours() > 40) {
        gross += (e.getHours() - 40) * e.getHourlyRate() * 1.5;
    }
    // calculate tax
    double tax;
    if (gross > 1000) {
        tax = gross * 0.3;
    } else {
        tax = gross * 0.2;
    }
    // deductions
    double pension = gross * 0.05;
    double net = gross - tax - pension;
    // print the payslip
    System.out.println("Payslip for " + e.getName());
    System.out.println("Gross:   " + gross);
    System.out.println("Tax:     " + tax);
    System.out.println("Pension: " + pension);
    System.out.println("Net:     " + net);
}'''

CODE_COPIED = '''// DashboardService: copied from printPayslip
double gross = e.getHourlyRate() * Math.min(e.getHours(), 40);
if (e.getHours() > 40) {
    gross += (e.getHours() - 40) * e.getHourlyRate() * 1.5;
}
double tax = gross > 1000 ? gross * 0.3 : gross * 0.2;
double net = gross - tax - gross * 0.05;'''

CODE_EXTRACTED = '''void printPayslip(Employee e) {
    double gross = grossPay(e);
    double tax = tax(gross);
    double pension = pension(gross);
    printLines(e, gross, tax, pension);
}'''

CODE_HELPERS = '''double grossPay(Employee e) {
    double gross = e.getHourlyRate() * Math.min(e.getHours(), 40);
    if (e.getHours() > 40) {
        gross += (e.getHours() - 40) * e.getHourlyRate() * 1.5;
    }
    return gross;
}

double tax(double gross) {
    return gross > 1000 ? gross * 0.3 : gross * 0.2;
}'''

CODE_PAYSLIP = '''record Payslip(double gross, double tax) {
    double pension() { return gross * 0.05; }
    double net()     { return gross - tax - pension(); }
}'''

CODE_FINAL = '''void printPayslip(Employee e) {
    double gross = grossPay(e);
    Payslip slip = new Payslip(gross, tax(gross));
    print(e.getName(), slip);
}'''

CODE_FEE_BEFORE = '''double fee(Ticket t, LocalDateTime exit) {
    long minutes = Duration.between(t.entry(), exit).toMinutes();
    if (minutes > 15) {
        if (exit.getHour() >= 22 || exit.getHour() < 6) {
            return 8.0;
        } else {
            if (t.isValidated()) {
                return Math.ceil(minutes / 60.0) * 1.5;
            } else {
                return Math.ceil(minutes / 60.0) * 3.0;
            }
        }
    }
    return 0;
}'''

CODE_FEE_AFTER = '''double fee(Ticket t, LocalDateTime exit) {
    long minutes = Duration.between(t.entry(), exit).toMinutes();
    if (isGracePeriod(minutes)) return 0;
    if (isNight(exit)) return NIGHT_FLAT_RATE;
    return hoursStarted(minutes) * hourlyRate(t);
}

boolean isNight(LocalDateTime time) {
    return time.getHour() >= 22 || time.getHour() < 6;
}

double hourlyRate(Ticket t) {
    return t.isValidated() ? 1.5 : 3.0;
}'''

CODE_METHOD_OBJECT = '''class PayslipPrinter {
    private final Employee e;
    private double gross, tax, pension;

    PayslipPrinter(Employee e) { this.e = e; }

    void print() {
        computeGross();
        computeTax();
        computePension();
        printLines();
    }
}'''

CODE_ROUTES = '''void registerRoutes(Router r) {
    r.get("/payslips", payslips::list);
    r.get("/payslips/{id}", payslips::show);
    r.post("/payslips", payslips::create);
    r.get("/employees", employees::list);
    r.get("/employees/{id}", employees::show);
    r.post("/employees", employees::create);
}'''

# Sections of CODE_LONG: (first line, last line) for gross pay, tax, deductions, printing.
SECTIONS = [(1, 5), (6, 12), (13, 15), (16, 21)]
COMMENT_LINES = [1, 6, 13, 16]
SECTION_NAMES = ["gross pay", "tax", "deductions", "printing"]
TEMPS = [(2, "gross"), (7, "tax"), (14, "pension"), (15, "net")]


# ═════════════════════════════════════════════════════════════════════
# Lesson-only helpers
# ═════════════════════════════════════════════════════════════════════
def place_top(m, x_left, top):
    return m.move_to([x_left + m.width / 2, top - m.height / 2, 0])


def bracket(cb, i, j, color, x=None, label=None, size=20):
    """Vertical bracket to the right of lines i..j, with an optional label."""
    top = cb.lines[i].get_top()[1] + 0.04
    bot = cb.lines[j].get_bottom()[1] - 0.04
    x = x if x is not None else cb.bg.get_right()[0] + 0.25
    br = VGroup(Line([x - 0.12, top, 0], [x, top, 0]), Line([x, top, 0], [x, bot, 0]),
                Line([x, bot, 0], [x - 0.12, bot, 0])).set_stroke(color, 3)
    if label:
        lab = T(label, size, color, weight=BOLD).next_to(br, RIGHT, buff=0.18)
        return VGroup(br, lab)
    return br


def scroller(center, w=5.4, h=5.0, n=44, seed=7):
    """A code window whose faint lines scroll upward as `t` grows (wrap-around, never leaves the window)."""
    frame = RoundedRectangle(width=w, height=h, corner_radius=0.15).set_fill(CODE_BG, 1).set_stroke(CODE_STROKE, 2)
    frame.move_to(center)
    rng = random.Random(seed)
    cols = ["#9AA4B2", "#A6E22E", "#66D9EF", "#F92672", "#E6DB74", "#9AA4B2"]
    gap = 0.3
    loop = n * gap
    bars = VGroup()
    for i in range(n):
        ind = rng.choice([0, 1, 1, 2, 2, 3]) * 0.32
        ln = rng.uniform(0.8, w - 1.4 - ind)
        b = RoundedRectangle(width=ln, height=0.1, corner_radius=0.04).set_stroke(width=0)
        b.set_fill(rng.choice(cols), 0.55)
        b.ind, b.base = ind, i * gap
        bars.add(b)
    t = ValueTracker(0)
    span = h - 0.6

    def upd(g):
        x_left = frame.get_left()[0] + 0.35
        top = frame.get_top()[1] - 0.3
        for b in g:
            d = (b.base + t.get_value()) % loop
            vis = d < span
            b.move_to([x_left + b.ind + b.width / 2, top - d, 0])
            b.set_fill(opacity=0.55 if vis else 0)
    bars.add_updater(upd)
    upd(bars)
    track = Line(frame.get_corner(UR) + DOWN * 0.25 + LEFT * 0.18, frame.get_corner(DR) + UP * 0.25 + LEFT * 0.18,
                 stroke_color=CODE_STROKE, stroke_width=6)
    return VGroup(frame, bars, track), t, frame


def book(w=2.2, h=3.0, cover="#6B4E3D"):
    pages = Rectangle(width=w, height=h).set_fill("#EDE7DA", 1).set_stroke("#B9B2A3", 1.5)
    pages.shift(RIGHT * 0.14 + DOWN * 0.1)
    edges = VGroup(*[Line(pages.get_corner(UR) + DOWN * (0.12 + k * 0.08) + LEFT * 0.02,
                          pages.get_corner(DR) + UP * (0.12 + k * 0.08) * 0 + LEFT * 0.02 + UP * 0.1,
                          stroke_color="#C9C2B2", stroke_width=1) for k in range(1)])
    body = RoundedRectangle(width=w, height=h, corner_radius=0.06).set_fill(cover, 1).set_stroke("#4A362A", 2)
    spine = Rectangle(width=0.28, height=h).set_fill("#4A362A", 1).set_stroke(width=0).align_to(body, LEFT)
    return VGroup(pages, edges, body, spine)


def toc_card(entries, colors, title="Contents", size=22, width=3.8):
    head = T(title, size + 4, FG, weight=BOLD)
    rows = VGroup()
    for k, (e, c) in enumerate(zip(entries, colors)):
        rows.add(VGroup(T(f"{k + 1}", size, c, weight=BOLD), T(e, size, FG)).arrange(RIGHT, buff=0.3))
    rows.arrange(DOWN, aligned_edge=LEFT, buff=0.22)
    content = VGroup(head, rows).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
    box = RoundedRectangle(width=max(width, content.width + 0.7), height=content.height + 0.6, corner_radius=0.12)
    box.set_fill("#EDE7DA", 0.08).set_stroke(FG, 2)
    content.move_to(box)
    g = VGroup(box, content)
    g.rows = rows
    return g


def checklist(texts, color=C_EMPH, size=20):
    rows = VGroup()
    for k, t in enumerate(texts):
        circ = Circle(radius=0.24).set_fill(color, 0.2).set_stroke(color, 2.5)
        n = VGroup(circ, T(str(k + 1), size, color, weight=BOLD).move_to(circ))
        rows.add(VGroup(n, T(t, size, FG, line_spacing=1.0).next_to(n, RIGHT, buff=0.3)))
    return rows.arrange(DOWN, buff=0.38, aligned_edge=LEFT)


def row_alpha(row, o):
    circ, num = row[0]
    return [circ.animate.set_stroke(opacity=o).set_fill(opacity=0.2 * o), num.animate.set_opacity(o),
            row[1].animate.set_opacity(o)]


def section_boxes(cb, opacity=0.12):
    return VGroup(*[cb.line_box(i, color=c, opacity=opacity, j=j) for (i, j), c in zip(SECTIONS, SECTION_COLORS)])


def nest_outline(cb, idx, color=C_PAIN):
    """Indentation bars: from the block's left margin to each line's first glyph (how far the code drifts right)."""
    x0 = cb.text.get_left()[0]
    bars = VGroup()
    for i in idx:
        g = cb.lines[i]
        w = g.get_left()[0] - 0.06 - x0
        if w > 0.05:
            bars.add(Rectangle(width=w, height=cb.line_h * 0.55).set_fill(color, 0.35).set_stroke(width=0)
                     .move_to([x0 + w / 2, g.get_center()[1], 0]))
    return bars


# ═════════════════════════════════════════════════════════════════════
# Scene 1 — Hook: the method you have to scroll
# ═════════════════════════════════════════════════════════════════════
class S1Hook(VoiceScene):
    def construct(self):
        bug = card("Bug report", ["“Overtime pay is wrong.”"], C_PAIN, width=4.4, size=22).move_to([-4.3, 1.6, 0])
        win, t, frame = scroller([2.9, -0.1, 0])
        name = C("printPayslip(Employee e)", 22, C_EMPH, weight=BOLD).next_to(frame, UP, buff=0.2)
        thumb = RoundedRectangle(width=0.16, height=0.7, corner_radius=0.06).set_fill(GREY_B, 1).set_stroke(width=0)
        y_top, y_bot = frame.get_top()[1] - 0.6, frame.get_bottom()[1] + 0.6
        x_thumb = frame.get_right()[0] - 0.18
        thumb.add_updater(lambda m: m.move_to([x_thumb, y_top - (y_top - y_bot) * min(t.get_value() / 60, 1), 0]))
        thumb.update()
        counter = always_redraw(lambda: T(f"line {1 + int(199 * min(t.get_value() / 60, 1))} of 200", 20, DIM)
                                .next_to(frame, DOWN, buff=0.2).align_to(frame, RIGHT))

        with self.voice("s1_a") as v:
            self.play(FadeIn(bug, shift=RIGHT * 0.2))
            self.wait_until(v, 0.55)
            self.play(FadeIn(win), FadeIn(name, shift=DOWN * 0.15), run_time=0.8)
            self.add(thumb, counter)

        with self.voice("s1_b") as v:
            q = T("where is overtime?", 22, C_PAIN).next_to(bug, DOWN, buff=0.5)
            self.play(FadeIn(q), t.animate.set_value(22), run_time=2.5, rate_func=linear)
            self.play(t.animate.set_value(60), run_time=max(1.0, v.remaining - 1.0), rate_func=smooth)

        with self.voice("s1_c") as v:
            thumb.clear_updaters()
            win[1].clear_updaters()
            self.remove(counter)
            self.play(FadeOut(VGroup(bug, q, win, name, thumb)), run_time=0.6)
            bk = book().move_to(LEFT * 3.0)
            spine_q = T("no chapters", 22, DIM).next_to(bk, DOWN, buff=0.3)
            self.play(FadeIn(bk, shift=UP * 0.2), FadeIn(spine_q))
            self.wait_until(v, 0.3)
            toc = toc_card(["?", "?", "?"], [DIM] * 3).move_to(RIGHT * 2.6)
            nt = T("no table of contents", 22, DIM).next_to(toc, DOWN, buff=0.3)
            self.play(FadeIn(toc, shift=LEFT * 0.2), FadeIn(nt))
            self.wait_until(v, 0.65)
            read = T("to find one thing, read everything", 26, C_PAIN, weight=BOLD).to_edge(DOWN, buff=0.7)
            self.play(Write(read), run_time=1.0)

        with self.voice("s1_d") as v:
            self.play(FadeOut(VGroup(bk, spine_q, toc, nt, read)), run_time=0.6)
            title = title_card("Long Method", "Name the intent.")
            self.play(Write(title[0]), run_time=1.1)
            self.play(FadeIn(title[1], shift=UP * 0.2))
            agenda = VGroup(*[chip(s, DIM, 18, mono=False, fill=0.08) for s in
                              ["what it looks like", "why it hurts", "how to spot it", "good names"]])
            agenda.arrange(RIGHT, buff=0.3).next_to(title, DOWN, buff=0.7)
            self.wait_until(v, 0.35)
            self.play(LaggedStart(*[FadeIn(a, shift=UP * 0.15) for a in agenda], lag_ratio=0.5),
                      run_time=max(1.0, v.remaining * 0.8))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 2 — What it looks like: one method, four jobs
# ═════════════════════════════════════════════════════════════════════
class S2Looks(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_LONG, 15).to_edge(LEFT, buff=0.35)
        boxes = section_boxes(code)
        brs = VGroup(*[bracket(code, i, j, c, label=n) for (i, j), c, n in zip(SECTIONS, SECTION_COLORS, SECTION_NAMES)])

        with self.voice("s2_a") as v:
            self.play(FadeIn(code.bg), show_lines(code, range(len(code.lines)), lag=0.04), run_time=1.8)
            self.remove(*code.lines)
            self.add(code)
            self.wait_until(v, 0.6)
            self.play(Circumscribe(code.lines[0], color=C_EMPH), run_time=1.0)

        with self.voice("s2_b") as v:
            for k, frac in enumerate([0.03, 0.3, 0.45, 0.78]):
                self.wait_until(v, frac)
                self.play(FadeIn(boxes[k]), FadeIn(brs[k], shift=LEFT * 0.15), run_time=0.5)

        with self.voice("s2_c") as v:
            cboxes = VGroup(*[code.line_box(i, color=C_EMPH, opacity=0.3) for i in COMMENT_LINES])
            for k, frac in enumerate([0.12, 0.26, 0.38, 0.48]):
                self.wait_until(v, frac)
                self.play(FadeIn(cboxes[k]), run_time=0.35)
            self.wait_until(v, 0.6)
            cap = T("chapter titles,\nscribbled in the margin", 22, C_EMPH, line_spacing=1.0)
            cap.move_to([4.9, -2.9, 0])
            self.play(FadeIn(cap, shift=UP * 0.15))

        with self.voice("s2_d") as v:
            self.play(FadeOut(cboxes), FadeOut(cap), run_time=0.4)
            tboxes = VGroup(*[tok_box(code, i, n, C_PAIN) for i, n in TEMPS])
            for k, frac in enumerate([0.12, 0.2, 0.28, 0.36]):
                self.wait_until(v, frac)
                self.play(FadeIn(tboxes[k], scale=1.2), run_time=0.3)
            uses = VGroup(*[tok_underline(code, i, n, C_PAIN, width=3) for i, n in
                            [(4, "gross"), (8, "gross"), (9, "tax"), (11, "tax"), (14, "gross"), (15, "gross"),
                             (15, "tax"), (15, "pension"), (18, "gross"), (19, "tax"), (20, "pension"), (21, "net")]])
            self.wait_until(v, 0.45)
            self.play(LaggedStart(*[Create(u) for u in uses], lag_ratio=0.08), run_time=1.4)
            alive = T("alive for the\nwhole method", 22, C_PAIN, line_spacing=1.0).move_to([4.9, -2.9, 0])
            self.play(FadeIn(alive))

        with self.voice("s2_e") as v:
            self.play(FadeOut(VGroup(uses, alive)), *[FadeOut(b[1]) for b in brs], run_time=0.5)
            d = card("Long Method", ["a method that has", "grown to do too much"], C_PAIN, width=3.9, size=22)
            d.move_to([4.95, 1.2, 0])
            self.play(FadeIn(d, shift=LEFT * 0.2))
            self.wait_until(v, 0.5)
            jobs = VGroup(*[chip(n, c, 18, mono=False, fill=0.12) for n, c in zip(SECTION_NAMES, SECTION_COLORS)])
            jobs.arrange_in_grid(2, 2, buff=0.2).next_to(d, DOWN, buff=0.45)
            lab = T("1 method, 4 jobs", 24, FG, weight=BOLD).next_to(jobs, DOWN, buff=0.3)
            self.play(LaggedStart(*[FadeIn(j, shift=UP * 0.1) for j in jobs], lag_ratio=0.2), FadeIn(lab), run_time=1.2)
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 3 — Why it hurts
# ═════════════════════════════════════════════════════════════════════
class S3Hurts(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_LONG, 11)
        place_top(code, -6.9, 3.6)
        costs = VGroup(*[chip(t, C_PAIN, 18, mono=False) for t in
                         ["hard to understand", "hard to change", "can't reuse", "hard to test"]])
        costs.arrange(RIGHT, buff=0.25).to_edge(DOWN, buff=0.35)
        mem_box = RoundedRectangle(width=4.2, height=4.4, corner_radius=0.15).set_fill(PANEL, 1).set_stroke(DIM, 2)
        mem_box.move_to([4.2, 0.9, 0])
        mem_t = T("in your head", 22, DIM, weight=BOLD).next_to(mem_box.get_top(), DOWN, buff=0.2)

        with self.voice("s3_a") as v:
            self.play(FadeIn(code), FadeIn(costs[0], shift=UP * 0.15), run_time=0.8)
            self.play(FadeIn(mem_box), FadeIn(mem_t))
            scan = Line(code.bg.get_left(), code.bg.get_right(), stroke_color=C_EMPH, stroke_width=3)
            scan.move_to([code.bg.get_center()[0], code.lines[0].get_y(), 0])
            self.add(scan)
            mems = VGroup()
            slots = [mem_box.get_top() + DOWN * (1.0 + 0.62 * k) for k in range(4)]
            for k, (i, n) in enumerate(TEMPS):
                self.play(scan.animate.set_y(code.lines[i].get_y()), run_time=0.55, rate_func=linear)
                m = chip(n, C_PAIN, 20, fill=0.15).move_to(slots[k])
                mems.add(m)
                self.play(TransformFromCopy(tok(code, i, n), m), run_time=0.45)
            self.play(scan.animate.set_y(code.lines[21].get_y()), run_time=0.8, rate_func=linear)
            self.wait_until(v, 0.66)
            qs = VGroup(*[T(s, 18, C_EMPH) for s in ["where was gross set?", "changed since?", "is tax final?"]])
            qs.arrange(DOWN, buff=0.12).next_to(mems, DOWN, buff=0.25)
            for k, frac in enumerate([0.66, 0.78, 0.88]):
                self.wait_until(v, frac)
                self.play(FadeIn(qs[k]), run_time=0.3)

        with self.voice("s3_b") as v:
            self.play(FadeOut(scan), FadeOut(VGroup(mems, qs, mem_box, mem_t)), FadeIn(costs[1], shift=UP * 0.15))
            ot = code.line_box(3, color=C_GROSS, opacity=0.3, j=4)
            lab = T("the overtime rule", 22, C_GROSS, weight=BOLD).move_to([3.4, code.lines[4].get_y(), 0])
            self.wait_until(v, 0.2)
            self.play(FadeIn(ot), FadeIn(lab, shift=LEFT * 0.2))
            self.wait_until(v, 0.55)
            deps = VGroup(*[tok_underline(code, i, "gross", C_PAIN, width=3) for i in (8, 9, 11, 14, 15, 18)])
            dl = T("…and everything below\nthat reads gross", 20, C_PAIN, line_spacing=1.0).move_to([3.4, -0.6, 0])
            self.play(LaggedStart(*[Create(d) for d in deps], lag_ratio=0.1), FadeIn(dl), run_time=1.2)

        with self.voice("s3_c") as v:
            self.play(FadeOut(VGroup(ot, lab, deps, dl)), FadeIn(costs[2], shift=UP * 0.15))
            req = card("HR", ["“Show net pay on the dashboard.”"], C_EMPH, width=4.6, size=19)
            place_top(req, 1.6, 3.6)
            self.play(FadeIn(req, shift=LEFT * 0.2))
            self.wait_until(v, 0.5)
            copy_ = CodeBlock(CODE_COPIED, 12)
            place_top(copy_, 0.25, 1.75)
            src = code.line_box(2, color=C_PAIN, opacity=0.2, j=15)
            self.play(FadeIn(src))
            self.play(TransformFromCopy(VGroup(*code.lines[2:16]), copy_.text), FadeIn(copy_.bg), run_time=1.2)
            self.remove(copy_.text)
            self.add(copy_)
            ctag = chip("copied", C_PAIN, 16, mono=False).next_to(copy_, DOWN, buff=0.2).align_to(copy_, RIGHT)
            self.play(FadeIn(ctag))

        with self.voice("s3_d") as v:
            self.play(FadeOut(src), run_time=0.3)
            t1 = code.line_box(8, color=C_TAX, opacity=0.3, j=12)
            t2 = copy_.line_box(5, color=C_TAX, opacity=0.3)
            two = T("the tax rule, in two places", 20, C_TAX, weight=BOLD).next_to(copy_, DOWN, buff=0.25)
            two.align_to(copy_, LEFT)
            self.play(FadeIn(t1), FadeIn(t2), FadeIn(two))
            self.wait_until(v, 0.55)
            old = tok(code, 9, "0.3")
            new = C("0.32", 11, "#AE81FF").move_to(old, aligned_edge=LEFT)
            self.play(FadeOut(old, shift=UP * 0.1), FadeIn(new, shift=UP * 0.1))
            stale = chip("still 0.3", C_PAIN, 16).next_to(two, DOWN, buff=0.2).align_to(two, LEFT)
            self.play(FadeIn(stale, scale=1.2), Indicate(tok(copy_, 5, "0.3", 0), color=C_PAIN))

        with self.voice("s3_e") as v:
            self.play(FadeOut(VGroup(req, copy_, ctag, t1, t2, two, stale)), FadeIn(costs[3], shift=UP * 0.15))
            con = VGroup(*[C(s, 18, "#7CFC9A") for s in ["$ java Payroll", "Payslip for Ana", "Gross:   1060.0",
                                                        "Tax:     339.2", "Pension: 53.0", "Net:     667.8"]])
            con.arrange(DOWN, aligned_edge=LEFT, buff=0.12)
            term = SurroundingRectangle(con, buff=0.3, corner_radius=0.12).set_fill("#111418", 1).set_stroke(DIM, 2)
            tg = VGroup(term, con).move_to([3.9, 1.1, 0])
            self.wait_until(v, 0.15)
            self.play(FadeIn(tg, shift=UP * 0.2))
            self.wait_until(v, 0.55)
            only = T("the only output: text", 22, C_PAIN, weight=BOLD).next_to(tg, DOWN, buff=0.3)
            self.play(FadeIn(only))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 4 — How to spot it: five signals
# ═════════════════════════════════════════════════════════════════════
class S4Spotting(VoiceScene):
    def construct(self):
        head = T("Five signals", 32, FG, weight=BOLD).to_edge(UP, buff=0.4).to_edge(LEFT, buff=0.6)
        rows = checklist(["You scroll: it doesn't\nfit on one screen", "Comment headers\nmark sections",
                          "Many temps, alive\ntop to bottom", "Deep nesting:\narrow-shaped code",
                          "Hard to name:\nthe name needs “and”"])
        rows.next_to(head, DOWN, buff=0.4).align_to(head, LEFT)
        code = CodeBlock(CODE_LONG, 10)
        code.move_to([3.55, 0.35, 0])
        foc = []

        def focus(k):
            anims = []
            for j in range(len(rows)):
                if j < k:
                    anims += row_alpha(rows[j], 0.35)
            return anims

        with self.voice("s4_a") as v:
            self.play(FadeIn(head, shift=DOWN * 0.2), FadeIn(code), run_time=0.8)

        with self.voice("s4_b") as v:
            self.play(FadeIn(rows[0], shift=RIGHT * 0.2))
            screen = DashedVMobject(Rectangle(width=code.width + 0.3, height=code.height * 0.55)
                                    .set_stroke(C_EMPH, 3), num_dashes=60)
            screen.move_to(code.get_top() + DOWN * code.height * 0.275)
            sl = T("your screen", 18, C_EMPH).next_to(screen, UP, buff=0.08).align_to(screen, RIGHT)
            down = arrow(screen.get_bottom() + DOWN * 0.1 + RIGHT * (code.width / 2 + 0.4),
                         code.get_bottom() + RIGHT * (code.width / 2 + 0.4), C_EMPH, 3)
            self.wait_until(v, 0.3)
            self.play(Create(screen), FadeIn(sl), GrowArrow(down))
            foc = [screen, sl, down]

        with self.voice("s4_c") as v:
            cb = VGroup(*[code.line_box(i, color=C_EMPH, opacity=0.35) for i in COMMENT_LINES])
            self.play(*focus(1), FadeIn(rows[1], shift=RIGHT * 0.2), FadeOut(VGroup(*foc)))
            self.wait_until(v, 0.25)
            self.play(LaggedStart(*[FadeIn(b) for b in cb], lag_ratio=0.2), run_time=0.8)
            cap = T("a method name waiting to happen", 22, C_EMPH, weight=BOLD).next_to(code, DOWN, buff=0.3)
            self.wait_until(v, 0.55)
            self.play(FadeIn(cap, shift=UP * 0.1))
            foc = [cb, cap]

        with self.voice("s4_d") as v:
            self.play(*focus(2), FadeIn(rows[2], shift=RIGHT * 0.2), FadeOut(VGroup(*foc)))
            tb = VGroup(*[tok_box(code, i, n, C_PAIN, buff=0.03) for i, n in TEMPS])
            life = VGroup(*[Line([code.bg.get_right()[0] + 0.15 + 0.15 * k, code.lines[i].get_y(), 0],
                                 [code.bg.get_right()[0] + 0.15 + 0.15 * k, code.lines[21].get_y(), 0],
                                 stroke_color=C_PAIN, stroke_width=4) for k, (i, _) in enumerate(TEMPS)])
            self.wait_until(v, 0.25)
            self.play(LaggedStart(*[FadeIn(b) for b in tb], lag_ratio=0.2), run_time=0.8)
            self.play(LaggedStart(*[Create(l) for l in life], lag_ratio=0.2), run_time=1.0)
            foc = [tb, life]

        with self.voice("s4_e") as v:
            self.play(*focus(3), FadeIn(rows[3], shift=RIGHT * 0.2), FadeOut(VGroup(*foc)),
                      code.animate.set_opacity(0.12), run_time=0.7)
            sil = VGroup()
            ind = [0, 1, 2, 3, 4, 4, 3, 4, 4, 3, 2, 1, 0]
            for k, d in enumerate(ind):
                sil.add(RoundedRectangle(width=2.2 - 0.1 * d, height=0.14, corner_radius=0.05)
                        .set_fill(GREY_B, 0.7).set_stroke(width=0))
            sil.arrange(DOWN, buff=0.14, aligned_edge=LEFT)
            for b, d in zip(sil, ind):
                b.shift(RIGHT * 0.45 * d)
            sil.move_to(code)
            wedge = VMobject().set_points_as_corners([b.get_left() + LEFT * 0.08 for b in sil]).set_stroke(C_PAIN, 4)
            self.wait_until(v, 0.2)
            self.play(LaggedStart(*[FadeIn(b, shift=RIGHT * 0.2) for b in sil], lag_ratio=0.06), run_time=1.2)
            self.play(Create(wedge), run_time=0.8)
            foc = [sil, wedge]

        with self.voice("s4_f") as v:
            self.play(*focus(4), FadeIn(rows[4], shift=RIGHT * 0.2), FadeOut(VGroup(*foc)),
                      code.animate.set_opacity(1), run_time=0.7)
            nm = C("calculateAndTaxAndPrint()", 22, C_PAIN, weight=BOLD).next_to(code, DOWN, buff=0.35)
            unders = VGroup(*[Underline(tok_g, color=C_EMPH, buff=0.03, stroke_width=4) for tok_g in
                              [VGroup(*nm[9:12]), VGroup(*nm[15:18])]])
            self.wait_until(v, 0.4)
            self.play(FadeIn(nm, shift=UP * 0.1))
            self.play(Create(unders))
            foc = [nm, unders]

        with self.voice("s4_g") as v:
            self.play(*[a for j in range(5) for a in row_alpha(rows[j], 1.0)], FadeOut(VGroup(*foc)),
                      FadeOut(code), run_time=0.6)
            what = chip("what it does", C_NAMED, 24, mono=False).move_to([2.0, 1.2, 0])
            how = chip("how it does it", C_PAIN, 24, mono=False).move_to([5.0, -1.2, 0])
            notn = T("not a line count", 24, DIM).move_to([3.5, 2.6, 0])
            self.wait_until(v, 0.08)
            self.play(FadeIn(notn))
            self.wait_until(v, 0.45)
            self.play(FadeIn(what, shift=RIGHT * 0.2), FadeIn(how, shift=LEFT * 0.2))
            dist = DoubleArrow(what.get_bottom(), how.get_top(), buff=0.12, color=C_EMPH, stroke_width=4)
            dl = T("the distance", 22, C_EMPH, weight=BOLD).next_to(dist.get_center(), LEFT, buff=0.3)
            self.play(GrowFromCenter(dist), FadeIn(dl))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 5 — The key insight: Extract Method, name the intent
# ═════════════════════════════════════════════════════════════════════
class S5Extract(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_LONG, 15).to_edge(LEFT, buff=0.35)
        boxes = section_boxes(code, 0.14)
        tag = chip("Extract Method", C_NAMED, 24, mono=False).move_to([4.9, 3.3, 0])
        names = ["grossPay(e)", "tax(gross)", "pension(gross)", "printLines(…)"]
        chips_ = VGroup(*[chip(n, C_NAMED, 20, fill=0.14) for n in names])
        chips_.arrange(DOWN, buff=0.35, aligned_edge=LEFT).move_to([4.9, 0.4, 0])

        with self.voice("s5_a") as v:
            self.play(FadeIn(code), FadeIn(boxes), run_time=0.8)
            self.wait_until(v, 0.5)
            self.play(FadeIn(tag, scale=1.2))

        with self.voice("s5_b") as v:
            self.wait_until(v, 0.1)
            self.play(Circumscribe(VGroup(*code.lines[1:6]), color=C_GROSS), run_time=1.0)
            self.wait_until(v, 0.45)
            cm = tok(code, 1, "calculate gross pay")
            self.play(boxes[0].animate.set_fill(C_GROSS, 0.35))
            self.play(TransformFromCopy(cm, chips_[0]), run_time=1.0)
            wn = T("what, not how", 20, DIM).next_to(chips_, DOWN, buff=0.45)
            self.wait_until(v, 0.8)
            self.play(FadeIn(wn))

        with self.voice("s5_c") as v:
            needles = [None, "calculate tax", "deductions", "print the payslip"]
            for k, frac in zip([1, 2, 3], [0.1, 0.4, 0.65]):
                self.wait_until(v, frac)
                self.play(boxes[k].animate.set_fill(SECTION_COLORS[k], 0.35),
                          TransformFromCopy(tok(code, COMMENT_LINES[k], needles[k]), chips_[k]), run_time=0.7)

        with self.voice("s5_d") as v:
            ext = CodeBlock(CODE_EXTRACTED, 20)
            place_top(ext, -6.7, 2.2)
            self.play(FadeOut(VGroup(code, boxes, wn)), FadeOut(tag), run_time=0.6)
            self.play(FadeIn(ext.bg), FadeIn(ext.lines[0]), FadeIn(ext.lines[5]),
                      *[ReplacementTransform(chips_[k], ext.lines[k + 1]) for k in range(4)], run_time=1.2)
            self.remove(*ext.lines)
            self.add(ext)
            four = chip("4 lines", C_NAMED, 20, mono=False).next_to(ext, DOWN, buff=0.3).align_to(ext, LEFT)
            self.play(FadeIn(four))
            toc = toc_card(["Gross pay", "Tax", "Pension", "Print"], SECTION_COLORS).move_to([4.5, 0.6, 0])
            self.wait_until(v, 0.35)
            self.play(FadeIn(toc[0]), FadeIn(toc[1][0]))
            for k, frac in enumerate([0.62, 0.72, 0.82, 0.9]):
                self.wait_until(v, frac)
                self.play(FadeIn(toc.rows[k], shift=RIGHT * 0.15),
                          ext.lines[k + 1].animate.set_opacity(1), run_time=0.35)

        with self.voice("s5_e") as v:
            helpers = CodeBlock(CODE_HELPERS, 14)
            self.play(FadeOut(VGroup(toc, four)), ext.animate.scale(0.75).to_corner(UL, buff=0.35), run_time=0.8)
            place_top(helpers, -6.85, ext.get_bottom()[1] - 0.3)
            self.play(FadeIn(helpers.bg), show_lines(helpers, range(len(helpers.lines)), lag=0.05), run_time=1.4)
            self.remove(*helpers.lines)
            self.add(helpers)
            self.wait_until(v, 0.42)
            ot = helpers.line_box(2, color=C_GROSS, opacity=0.3, j=4)
            addr = chip("the overtime bug lives here", C_GROSS, 18, mono=False)
            addr.move_to([4.4, ext.get_y(), 0])
            ar = arrow(addr.get_bottom(), [helpers.bg.get_right()[0] - 0.4, helpers.lines[2].get_top()[1] + 0.05, 0],
                       C_GROSS, 3)
            self.play(FadeIn(ot), FadeIn(addr), GrowArrow(ar))
            self.wait_until(v, 0.7)
            extras = VGroup(*[chip(s, C_NAMED, 16, mono=False, fill=0.12) for s in
                              ["read it", "test it alone", "fix it alone"]]).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
            extras.next_to(helpers, RIGHT, buff=0.3).align_to(helpers, DOWN)
            self.play(LaggedStart(*[FadeIn(x, shift=LEFT * 0.15) for x in extras], lag_ratio=0.3), run_time=1.0)

        with self.voice("s5_f") as v:
            self.play(FadeOut(Group(*self.mobjects)), run_time=0.6)
            l1 = T("Name the intent.", 48, C_EMPH, weight=BOLD)
            l2 = T("Small methods read like a table of contents.", 30, FG)
            VGroup(l1, l2).arrange(DOWN, buff=0.45)
            self.play(Write(l1), run_time=1.0)
            self.wait_until(v, 0.45)
            self.play(FadeIn(l2, shift=UP * 0.15))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 6 — Temps in the way: Replace Temp with Query, Introduce Parameter Object
# ═════════════════════════════════════════════════════════════════════
class S6Temps(VoiceScene):
    def construct(self):
        ext = CodeBlock(CODE_EXTRACTED, 19)
        place_top(ext, -6.7, 3.5)

        with self.voice("s6_a") as v:
            self.play(FadeIn(ext))
            self.wait_until(v, 0.2)
            pb = tok_box(ext, 4, "e, gross, tax, pension", C_PAIN)
            self.play(FadeIn(pb))
            params = VGroup(*[chip(n, c, 20, fill=0.14) for n, c in
                              zip(["e", "gross", "tax", "pension"], [GREY_B, C_GROSS, C_TAX, C_DED])])
            params.arrange(RIGHT, buff=0.3).move_to([-2.6, -0.35, 0])
            self.play(*[TransformFromCopy(tok(ext, 4, n), p) for n, p in
                        zip(["e", "gross", "tax", "pension"], params)], run_time=1.0)
            four = T("4 parameters, passed around", 22, C_PAIN).next_to(params, DOWN, buff=0.3)
            self.play(FadeIn(four))

        with self.voice("s6_b") as v:
            t1 = chip("Replace Temp with Query", C_NAMED, 22, mono=False).move_to([3.8, 1.1, 0])
            self.play(FadeIn(t1, shift=LEFT * 0.2), FadeOut(four))
            self.wait_until(v, 0.55)
            q_pen = chip("pension()", C_DED, 20, fill=0.14).move_to(params[3])
            q_net = chip("net()", C_DED, 20, fill=0.14).next_to(params, RIGHT, buff=0.3)
            self.play(ReplacementTransform(params[3], q_pen), FadeIn(q_net, shift=LEFT * 0.2), run_time=0.9)
            ql = T("temps become queries", 20, C_DED).next_to(VGroup(q_pen, q_net), DOWN, buff=0.3)
            self.play(FadeIn(ql))

        with self.voice("s6_c") as v:
            t2 = chip("Introduce Parameter Object", C_NAMED, 22, mono=False).next_to(t1, DOWN, buff=0.3)
            self.play(FadeIn(t2, shift=LEFT * 0.2), FadeOut(ql))
            self.wait_until(v, 0.35)
            group = VGroup(params[1], params[2], q_pen, q_net)
            self.play(group.animate.arrange(RIGHT, buff=0.2).move_to([-2.2, -0.6, 0]), FadeOut(params[0]), run_time=0.8)
            sheet = SurroundingRectangle(group, buff=0.3, corner_radius=0.1).set_fill("#EDE7DA", 0.06).set_stroke(C_NAMED, 3)
            staple = Line(sheet.get_corner(UL) + RIGHT * 0.3 + DOWN * 0.12, sheet.get_corner(UL) + RIGHT * 0.75 + DOWN * 0.12,
                          stroke_color=GREY_A, stroke_width=6)
            pl = C("Payslip", 22, C_NAMED, weight=BOLD).next_to(sheet, UP, buff=0.12).align_to(sheet, RIGHT)
            self.play(Create(sheet), FadeIn(staple, scale=1.5), FadeIn(pl))
            self.wait_until(v, 0.75)
            ps = CodeBlock(CODE_PAYSLIP, 17)
            place_top(ps, -6.7, -1.6)
            self.play(FadeIn(ps.bg), show_lines(ps, range(4)), run_time=1.0)
            self.remove(*ps.lines)
            self.add(ps)
            booklet = VGroup(group, sheet, staple, pl)

        with self.voice("s6_d") as v:
            fin = CodeBlock(CODE_FINAL, 19)
            place_top(fin, -6.7, 3.5)
            self.play(FadeOut(booklet), FadeOut(pb), run_time=0.4)
            morph(self, ext, [(fin, {0: 0, 1: 1, 5: 4})], run_time=1.0)
            self.play(FadeIn(fin.line_box(2, color=C_NAMED, opacity=0.25, j=3)))
            self.wait_until(v, 0.4)
            old = chip("copied lines", C_PAIN, 18, mono=False).move_to([4.6, -1.5, 0])
            dash = VGroup(T("DashboardService", 20, DIM, weight=BOLD), C("slip.net()", 24, C_NAMED, weight=BOLD))
            dash.arrange(DOWN, buff=0.15).move_to([4.6, -2.7, 0])
            self.play(FadeIn(old))
            self.play(Create(strike(old)), FadeIn(dash, shift=UP * 0.15))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 7 — Second example: the parking fee (Decompose Conditional)
# ═════════════════════════════════════════════════════════════════════
class S7Parking(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_FEE_BEFORE, 15)
        place_top(code, -6.9, 3.0)
        head = T("Parking garage: the exit fee", 26, FG, weight=BOLD).to_edge(UP, buff=0.3).to_edge(LEFT, buff=0.5)
        sign_rows = [("first 15 minutes", "free", C_GRACE), ("night, 10pm to 6am", "flat 8.00", C_NIGHT),
                     ("by the hour", "3.00", C_RATE), ("validated ticket", "1.50", C_RATE)]
        rows = VGroup()
        for k, (a, b, c) in enumerate(sign_rows):
            la, lb = T(a, 18, FG), T(b, 18, c, weight=BOLD)
            la.move_to([0, -0.42 * k, 0], aligned_edge=LEFT)
            lb.move_to([2.35, -0.42 * k, 0], aligned_edge=LEFT)
            rows.add(VGroup(la, lb))
        st = T("RATES", 22, C_EMPH, weight=BOLD)
        sc = VGroup(st, rows).arrange(DOWN, buff=0.25)
        sbox = RoundedRectangle(width=sc.width + 0.6, height=sc.height + 0.5, corner_radius=0.12)
        sbox.set_fill("#1B3A5C", 1).set_stroke(GREY_A, 2.5)
        sign = VGroup(sbox, sc.move_to(sbox)).move_to([4.7, 1.3, 0])

        with self.voice("s7_a") as v:
            self.play(FadeIn(head, shift=DOWN * 0.2))
            self.wait_until(v, 0.3)
            self.play(FadeIn(code.bg), show_lines(code, range(len(code.lines)), lag=0.05), run_time=1.6)
            self.remove(*code.lines)
            self.add(code)

        with self.voice("s7_b") as v:
            self.play(FadeIn(sbox), FadeIn(st))
            for k, frac in enumerate([0.05, 0.3, 0.6, 0.8]):
                self.wait_until(v, frac)
                self.play(FadeIn(rows[k], shift=RIGHT * 0.15), run_time=0.4)

        with self.voice("s7_c") as v:
            wedge = nest_outline(code, [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13])
            self.wait_until(v, 0.05)
            self.play(LaggedStart(*[GrowFromEdge(b, LEFT) for b in wedge], lag_ratio=0.08), run_time=1.4)
            conds = [(2, "minutes > 15", C_GRACE), (3, "exit.getHour() >= 22 || exit.getHour() < 6", C_NIGHT),
                     (6, "t.isValidated()", C_RATE)]
            cb = VGroup(*[tok_box(code, i, n, c) for i, n, c in conds])
            self.wait_until(v, 0.55)
            self.play(LaggedStart(*[FadeIn(b) for b in cb], lag_ratio=0.3), run_time=1.0)
            qm = VGroup(*[T("?", 26, c, weight=BOLD).next_to(b, RIGHT, buff=0.12) for b, (_, _, c) in zip(cb, conds)])
            self.play(FadeIn(qm))

        with self.voice("s7_d") as v:
            tag = chip("Decompose Conditional", C_NAMED, 22, mono=False).move_to([4.7, -1.4, 0])
            self.play(FadeIn(tag, shift=UP * 0.15), FadeOut(qm), FadeOut(wedge))
            labels = ["isGracePeriod(minutes)", "isNight(exit)", "hourlyRate(t)"]
            nchips = VGroup(*[chip(l, c, 17, fill=0.15) for l, (_, _, c) in zip(labels, conds)])
            nchips.arrange(DOWN, buff=0.18, aligned_edge=LEFT).next_to(tag, DOWN, buff=0.3)
            for k, frac in enumerate([0.55, 0.68, 0.8]):
                self.wait_until(v, frac)
                self.play(TransformFromCopy(cb[k], nchips[k]), run_time=0.5)

        with self.voice("s7_e") as v:
            new = CodeBlock(CODE_FEE_AFTER, 15)
            place_top(new, -6.9, 3.0)
            self.play(FadeOut(cb), FadeOut(nchips), FadeOut(tag), run_time=0.4)
            morph(self, code, [(new, {0: 0, 1: 1, 14: 5})], run_time=1.2)
            g = chip("guard clauses", C_NAMED, 18, mono=False).move_to([4.7, -1.4, 0])
            flat = new.line_box(2, color=C_NAMED, opacity=0.22, j=4)
            self.play(FadeIn(flat), FadeIn(g))
            self.wait_until(v, 0.45)
            for k, (row, line) in enumerate(zip([rows[0], rows[1], rows[2]], [2, 3, 4])):
                self.play(Indicate(row, color=C_EMPH, scale_factor=1.06),
                          Indicate(new.lines[line], color=C_EMPH, scale_factor=1.04), run_time=0.7)
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 8 — Replace Method with Method Object
# ═════════════════════════════════════════════════════════════════════
class S8MethodObject(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_LONG, 10)
        place_top(code, -6.9, 3.2)
        tb = VGroup(*[tok_box(code, i, n, C_PAIN, buff=0.03) for i, n in TEMPS])

        with self.voice("s8_a") as v:
            self.play(FadeIn(code), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(b) for b in tb], lag_ratio=0.15), run_time=0.8)
            pts = [b.get_right() + RIGHT * 0.05 for b in tb]
            tangle = VGroup(*[CurvedArrow(pts[a], pts[b], angle=-PI / 2.5, color=C_PAIN, stroke_width=2.5, tip_length=0.12)
                              for a, b in [(0, 1), (0, 2), (1, 3), (2, 3), (0, 3)]])
            self.play(Create(tangle), run_time=1.2)
            five = chip("each extraction: 5 parameters", C_PAIN, 18, mono=False).move_to([3.6, -2.8, 0])
            self.wait_until(v, 0.5)
            self.play(FadeIn(five, shift=UP * 0.15))

        with self.voice("s8_b") as v:
            tag = chip("Replace Method with Method Object", C_NAMED, 22, mono=False).move_to([3.0, 3.3, 0])
            self.play(FadeIn(tag), FadeOut(five), FadeOut(tangle))
            uml = UMLClass("PayslipPrinter", ["e", "gross", "tax", "pension", "computeGross()", "computeTax()",
                                              "computePension()", "printLines()"], color=C_NAMED, size=22)
            uml.move_to([3.6, -0.3, 0])
            for m in uml.members:
                m.set_opacity(0)
            self.wait_until(v, 0.3)
            self.play(FadeIn(uml.box), FadeIn(uml.title), FadeIn(uml.submobjects[1]))
            self.add(uml)
            self.wait_until(v, 0.6)
            srcs = [(1, "e")] + TEMPS[:3]
            self.play(*[TransformFromCopy(tok(code, i, n) if k else tok(code, 0, "e", 2), uml.members[k].copy().set_opacity(1))
                        for k, (i, n) in enumerate(srcs)],
                      *[uml.members[k].animate.set_opacity(1) for k in range(4)], run_time=1.0)
            self.remove(*[m for m in self.mobjects if m not in (code, tb, tag, uml)])
            self.add(uml)
            fl = T("locals become fields", 20, C_NAMED).next_to(uml, DOWN, buff=0.25)
            self.play(FadeIn(fl))

        with self.voice("s8_c") as v:
            self.wait_until(v, 0.15)
            for k in range(4, 8):
                self.play(uml.members[k].animate.set_opacity(1).set_color(C_NAMED), run_time=0.35)
            self.wait_until(v, 0.6)
            mo = CodeBlock(CODE_METHOD_OBJECT, 16)
            mo.move_to([3.4, -0.2, 0])
            self.play(FadeOut(VGroup(code, tb, fl)), ReplacementTransform(uml, mo), run_time=1.0)
            self.play(mo.animate.move_to([-2.2, -0.2, 0]), run_time=0.6)
            np_ = chip("no parameters", C_NAMED, 18, mono=False).next_to(mo, RIGHT, buff=0.4)
            np_.set_y(VGroup(*mo.lines[7:11]).get_y())
            self.play(FadeIn(mo.line_box(7, color=C_NAMED, opacity=0.2, j=10)), FadeIn(np_))

        with self.voice("s8_d") as v:
            caller = VGroup(T("caller", 18, DIM), C("new PayslipPrinter(e).print();", 20, C_EMPH, weight=BOLD))
            caller.arrange(DOWN, buff=0.12, aligned_edge=LEFT).next_to(mo, DOWN, buff=0.3).align_to(mo, LEFT)
            self.play(FadeIn(caller, shift=UP * 0.15))
            self.wait_until(v, 0.5)
            bk = book(1.1, 1.5).move_to([5.0, 1.4, 0])
            bl = T("its own book", 20, C_NAMED).next_to(bk, DOWN, buff=0.2)
            self.play(FadeIn(bk, shift=UP * 0.2), FadeIn(bl))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 9 — Commonly confused: Large Class
# ═════════════════════════════════════════════════════════════════════
class S9LargeClass(VoiceScene):
    def construct(self):
        lx, rx = -3.6, 3.6
        div = DashedLine(UP * 3.4, DOWN * 2.2, stroke_color=DIM, stroke_width=2)
        t1 = T("Long Method", 30, C_PAIN, weight=BOLD).move_to([lx, 3.0, 0])
        t2 = T("Large Class", 30, C_DED, weight=BOLD).move_to([rx, 3.0, 0])

        with self.voice("s9_a") as v:
            self.play(FadeIn(t1), Create(div))
            self.wait_until(v, 0.3)
            self.play(FadeIn(t2))

        with self.voice("s9_b") as v:
            meth = RoundedRectangle(width=1.6, height=3.6, corner_radius=0.1).set_fill(CODE_BG, 1).set_stroke(C_PAIN, 2.5)
            meth.move_to([lx, 0.3, 0])
            steps = VGroup(*[Line(LEFT * 0.55, RIGHT * (0.55 - 0.3 * (k % 3) / 2), stroke_color=GREY_B, stroke_width=3)
                             for k in range(16)]).arrange(DOWN, buff=0.13, aligned_edge=LEFT).move_to(meth)
            ml = T("one method,\ntoo many steps", 22, FG, line_spacing=1.0).next_to(meth, DOWN, buff=0.3)
            self.play(FadeIn(meth), LaggedStart(*[Create(s) for s in steps], lag_ratio=0.05), run_time=1.2)
            self.play(FadeIn(ml))
            self.wait_until(v, 0.5)
            cls = UMLClass("PayrollService", ["grossPay()", "pension()", "tax()", "taxBand()", "printLines()",
                                              "formatMoney()"], color=C_DED, size=24)
            cols = [C_GROSS, C_GROSS, C_TAX, C_TAX, C_PRINT, C_PRINT]
            for m, c in zip(cls.members, cols):
                m.set_color(c)
            cls.move_to([rx, 0.4, 0])
            cl = T("one class,\ntoo many responsibilities", 22, FG, line_spacing=1.0).next_to(cls, DOWN, buff=0.3)
            self.play(FadeIn(cls, shift=UP * 0.2))
            self.play(FadeIn(cl))

        with self.voice("s9_c") as v:
            self.play(FadeOut(VGroup(meth, steps, ml, cl, t1, t2, div)), cls.animate.scale(1.25).move_to([0, 0.0, 0]), run_time=0.8)
            legend = VGroup(*[chip(s, c, 18, mono=False, fill=0.12) for s, c in
                              [("payslips", C_GROSS), ("tax rules", C_TAX), ("printing", C_PRINT)]])
            legend.arrange(RIGHT, buff=0.3).to_edge(UP, buff=0.5)
            for k, frac in enumerate([0.45, 0.62, 0.8]):
                self.wait_until(v, frac)
                self.play(FadeIn(legend[k], shift=DOWN * 0.1), Indicate(VGroup(*cls.members[2 * k:2 * k + 2]),
                                                                        color=[C_GROSS, C_TAX, C_PRINT][k]), run_time=0.6)

        with self.voice("s9_d") as v:
            tax = UMLClass("TaxRules", ["tax()", "taxBand()"], color=C_TAX, size=26).move_to([-4.6, -0.6, 0])
            fmt = UMLClass("PayslipFormatter", ["printLines()", "formatMoney()"], color=C_PRINT, size=26)
            fmt.move_to([4.4, -0.6, 0])
            pay = UMLClass("PayrollService", ["grossPay()", "pension()"], color=C_GROSS, size=26).move_to([0, -0.6, 0])
            tag = chip("Extract Class", C_NAMED, 22, mono=False).move_to([0, 2.0, 0])
            self.play(FadeIn(tag, scale=1.1))
            self.play(ReplacementTransform(cls, VGroup(tax, pay, fmt)), run_time=1.2)
            link = T("the Large Class lesson", 20, DIM).next_to(tag, DOWN, buff=0.15)
            self.play(FadeIn(link))
            self.wait_until(v, 0.65)
            ok = T("many small methods: not a smell", 24, C_NAMED, weight=BOLD).to_edge(DOWN, buff=0.6)
            self.play(FadeIn(ok, shift=UP * 0.15))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 10 — When it's acceptable
# ═════════════════════════════════════════════════════════════════════
class S10Acceptable(VoiceScene):
    def construct(self):
        head = T("Is every long method a problem?", 32, FG, weight=BOLD).to_edge(UP, buff=0.4)

        with self.voice("s10_a") as v:
            self.play(FadeIn(head, shift=DOWN * 0.2))
            self.wait_until(v, 0.5)
            no = T("Not always.", 28, C_NAMED, weight=BOLD).next_to(head, DOWN, buff=0.2)
            self.play(FadeIn(no, scale=1.2))

        with self.voice("s10_b") as v:
            code = CodeBlock(CODE_ROUTES, 19)
            place_top(code, -6.8, 2.0)
            self.play(FadeIn(code.bg), show_lines(code, range(8), lag=0.1), run_time=1.4)
            self.remove(*code.lines)
            self.add(code)
            self.wait_until(v, 0.5)
            ok = VGroup(check(28), T("each line says what it does", 20, C_NAMED)).arrange(RIGHT, buff=0.15)
            ok.next_to(code, DOWN, buff=0.3).align_to(code, LEFT)
            self.play(FadeIn(ok))

        with self.voice("s10_c") as v:
            pb = RoundedRectangle(width=2.0, height=2.6, corner_radius=0.08).set_fill("#C9A227", 1).set_stroke("#8A6D12", 2)
            tabs = VGroup(*[RoundedRectangle(width=0.34, height=0.38, corner_radius=0.05).set_fill(c, 1).set_stroke(width=0)
                            for c in ["#58C4DD", "#83C167", "#FF6F61", "#9A72AC", "#F4B400"]])
            tabs.arrange(DOWN, buff=0.08).next_to(pb, RIGHT, buff=-0.08)
            letters = VGroup(*[T(l, 12, "#1E2228", weight=BOLD).move_to(t) for l, t in zip("AFKPU", tabs)])
            tl = T("PHONE\nBOOK", 22, "#2A2F37", weight=BOLD, line_spacing=1.0).move_to(pb)
            phone = VGroup(tabs, letters, pb, tl).move_to([4.3, 0.9, 0])
            pl = T("long, but nobody\ngets lost in it", 20, FG, line_spacing=1.0).next_to(phone, DOWN, buff=0.3)
            self.play(FadeIn(phone, shift=UP * 0.2))
            self.play(FadeIn(pl))

        with self.voice("s10_d") as v:
            self.play(FadeOut(VGroup(phone, pl)), run_time=0.4)
            lab = T("profiler", 20, DIM, weight=BOLD).move_to([4.4, 1.8, 0])
            b1 = VGroup(T("inline", 18, FG), Rectangle(width=2.4, height=0.32).set_fill(C_TAX, 0.8).set_stroke(width=0))
            b2 = VGroup(T("extracted", 18, FG), Rectangle(width=2.42, height=0.32).set_fill(C_NAMED, 0.8).set_stroke(width=0))
            for b in (b1, b2):
                b.arrange(RIGHT, buff=0.2)
            bars = VGroup(b1, b2).arrange(DOWN, buff=0.3, aligned_edge=RIGHT).next_to(lab, DOWN, buff=0.3)
            jit = T("the JIT inlines small methods", 18, DIM).next_to(bars, DOWN, buff=0.3)
            VGroup(lab, bars, jit).move_to([4.2, 0.9, 0])
            self.play(FadeIn(lab), FadeIn(bars), FadeIn(jit))
            self.wait_until(v, 0.55)
            m = chip("measure first", C_EMPH, 22, mono=False).next_to(jit, DOWN, buff=0.35)
            self.play(FadeIn(m, scale=1.2))

        with self.voice("s10_e") as v:
            self.play(FadeOut(Group(*self.mobjects)), run_time=0.6)
            a = T("Not: how long is it?", 30, DIM)
            b = T("But: do you need comments to find your way?", 32, C_EMPH, weight=BOLD)
            VGroup(a, b).arrange(DOWN, buff=0.5)
            self.play(FadeIn(a))
            self.wait_until(v, 0.35)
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
            cs = VGroup(*[chip(t, color, 18, mono=False, fill=0.12) for t in items]).arrange(RIGHT, buff=0.2)
            return VGroup(l, cs)

        spot = row("Spot it", C_PAIN, ["scrolling", "comment headers", "many temps", "deep nesting", "“and” names"])
        fix1 = row("Fix it", C_NAMED, ["Extract Method", "Replace Temp with Query", "Parameter Object"])
        fix2 = row("", C_NAMED, ["Decompose Conditional", "Method Object"])
        rows = VGroup(spot, fix1, fix2).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        lx = -6.6
        for r in rows:
            r[0].move_to([lx, r.get_y(), 0], aligned_edge=LEFT)
            r[1].move_to([lx + 2.2, r.get_y(), 0], aligned_edge=LEFT)
        rows.move_to(DOWN * 0.2)

        with self.voice("s11_a") as v:
            d = T("A long method does too much.", 30, FG).to_edge(UP, buff=0.6)
            self.play(FadeIn(d, shift=DOWN * 0.2))
            self.wait_until(v, 0.25)
            self.play(FadeIn(spot[0]))
            for k, frac in enumerate([0.35, 0.47, 0.6, 0.75, 0.86]):
                self.wait_until(v, frac)
                self.play(FadeIn(spot[1][k], shift=RIGHT * 0.2), run_time=0.35)

        with self.voice("s11_b") as v:
            self.play(FadeIn(fix1[0]), FadeIn(fix1[1][0], shift=RIGHT * 0.2))
            for c, frac in zip([fix1[1][1], fix1[1][2], fix2[1][0], fix2[1][1]], [0.3, 0.5, 0.65, 0.85]):
                self.wait_until(v, frac)
                self.play(FadeIn(c, shift=RIGHT * 0.2), run_time=0.4)

        with self.voice("s11_c") as v:
            self.play(FadeOut(VGroup(d, rows)), run_time=0.6)
            toc = toc_card(["Gross pay", "Tax", "Pension", "Print"], SECTION_COLORS, size=18, width=3.0)
            toc.move_to(UP * 1.6)
            l1 = T("Small methods read like a table of contents.", 30, DIM)
            l2 = T("Name the intent.", 46, C_EMPH, weight=BOLD)
            VGroup(l1, l2).arrange(DOWN, buff=0.4).move_to(DOWN * 1.6)
            self.play(FadeIn(toc, scale=0.9))
            self.wait_until(v, 0.25)
            self.play(FadeIn(l1))
            self.wait_until(v, 0.6)
            self.play(Write(l2), run_time=1.2)
        self.wait(1.5)
        self.clear_all()


SCENES = ["S1Hook", "S2Looks", "S3Hurts", "S4Spotting", "S5Extract", "S6Temps", "S7Parking", "S8MethodObject",
          "S9LargeClass", "S10Acceptable", "S11Recap"]
