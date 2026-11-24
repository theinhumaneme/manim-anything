"""Template Method Pattern: narrated explainer (ManimCE + qwen-tts voiceover).

Render one scene:   LESSON=template-method-pattern .venv/bin/manim -ql --disable_caching \
                        --media_dir media/template-method-pattern lessons/template-method-pattern/video.py S1Hook
Render everything:  LESSON=template-method-pattern ./render.sh [l|m|h|k]
Code strings are byte-identical copies of lessons/template-method-pattern/outline.md (Java "\n" is written as
"\\n" here so the Python value matches; check with dev/code_parity_values.py).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # repo root: components.py, lesson.py
from components import *

# ═════════════════════════════════════════════════════════════════════
# Lesson palette (outline.md)
# ═════════════════════════════════════════════════════════════════════
C_SKEL = "#9CC3FF"      # skeleton / base class / final template method
C_STEP = HILITE         # abstract steps (the blanks)
C_HOOK = "#83C167"      # hooks
C_CSV = "#58C4DD"       # CsvExporter
C_PDF = "#F4B400"       # PdfExporter
C_BAD = WARN            # JsonExporter, drift, pitfalls
C_STRAT = "#9A72AC"     # Strategy side

# ═════════════════════════════════════════════════════════════════════
# Code (copied byte-for-byte from outline.md)
# ═════════════════════════════════════════════════════════════════════
CODE_NAIVE = '''class CsvExporter {
    void export(Report report, Path file) throws IOException {
        List<Row> rows = report.load();
        rows.removeIf(Row::isCancelled);                  // fixed last month
        StringBuilder out = new StringBuilder("date,customer,total\\n");
        for (Row row : rows) out.append(row.toCsv()).append("\\n");
        Files.writeString(file, out);
    }
}

class PdfExporter {
    void export(Report report, Path file) throws IOException {
        List<Row> rows = report.load();                   // cancelled orders still in
        PdfDoc pdf = new PdfDoc();
        pdf.addTitle("Sales report");
        for (Row row : rows) pdf.addLine(row.date(), row.customer(), row.total());
        pdf.save(file);
    }
}'''

CODE_TEMPLATE = '''abstract class ReportExporter {
    public final void export(Report report, Path file) throws IOException {
        List<Row> rows = report.load();
        rows.removeIf(Row::isCancelled);
        writeHeader();
        for (Row row : rows) {
            writeRow(row);
        }
        if (wantsTotals()) {
            writeTotals(rows);
        }
        save(file);
    }

    protected abstract void writeHeader();
    protected abstract void writeRow(Row row);
    protected abstract void save(Path file) throws IOException;

    protected boolean wantsTotals() { return false; }      // a hook: override if you like
    protected void writeTotals(List<Row> rows) { }         // a hook with an empty default
}'''

CODE_SUBCLASSES = '''class CsvExporter extends ReportExporter {
    private final StringBuilder out = new StringBuilder();

    protected void writeHeader()     { out.append("date,customer,total\\n"); }
    protected void writeRow(Row row) { out.append(row.toCsv()).append("\\n"); }
    protected void save(Path file) throws IOException { Files.writeString(file, out); }
}

class PdfExporter extends ReportExporter {
    private final PdfDoc pdf = new PdfDoc();

    protected void writeHeader()     { pdf.addTitle("Sales report"); }
    protected void writeRow(Row row) { pdf.addLine(row.date(), row.customer(), row.total()); }
    protected boolean wantsTotals()  { return true; }
    protected void writeTotals(List<Row> rows) { pdf.addTotal(Row.sum(rows)); }
    protected void save(Path file) throws IOException { pdf.save(file); }
}'''

CODE_CLIENT = '''new CsvExporter().export(november, Path.of("sales.csv"));
new PdfExporter().export(november, Path.of("sales.pdf"));   // same steps: 41 orders in both'''

CODE_ABSTRACTLIST = '''class NumberRange extends AbstractList<Integer> {
    private final int from, to;

    NumberRange(int from, int to) { this.from = from; this.to = to; }

    public Integer get(int i) { return from + i; }
    public int size()         { return to - from; }
}

List<Integer> range = new NumberRange(1, 6);   // 1, 2, 3, 4, 5
range.contains(3);    // true: AbstractList's contains() calls your get() and size()
range.indexOf(5);     // 4'''

CODE_FIGHT = '''class JsonExporter extends ReportExporter {
    private final StringBuilder out = new StringBuilder();

    protected void writeHeader()     { out.append("["); }
    protected void writeRow(Row row) { out.append(row.toJson()).append(","); }  // comma after each row...
    protected void save(Path file) throws IOException {
        out.setLength(out.length() - 1);                  // ...so cut the last one off
        Files.writeString(file, out.append("]"));
    }
}'''

CODE_STRATEGY = '''class ReportExporter {
    private final ReportFormat format;                    // composition: a strategy
    ReportExporter(ReportFormat format) { this.format = format; }

    void export(Report report, Path file) throws IOException {
        List<Row> rows = report.load();
        rows.removeIf(Row::isCancelled);
        format.writeHeader();
        for (Row row : rows) format.writeRow(row);
        format.save(file);
    }
}'''


# ═════════════════════════════════════════════════════════════════════
# Helpers (lesson-specific)
# ═════════════════════════════════════════════════════════════════════
def wipe(scene, run_time=0.6):
    if scene.mobjects:
        scene.play(*[FadeOut(m) for m in scene.mobjects], run_time=run_time)
    scene.clear()


def box(title, sub, color, w=2.6, size=22, sub_size=16, mono=True, h=None):
    t = (C if mono else T)(title, size, color, weight=BOLD)
    s = T(sub, sub_size, FG, line_spacing=1.0) if sub else VGroup()
    content = VGroup(t, s).arrange(DOWN, buff=0.1) if sub else VGroup(t)
    if content.width > w - 0.25:
        content.scale_to_fit_width(w - 0.25)
    r = RoundedRectangle(width=w, height=h or max(0.8, content.height + 0.36), corner_radius=0.12)
    r.set_fill(color, 0.14).set_stroke(color, 2.5)
    content.move_to(r)
    g = VGroup(r, content)
    g.box = r
    return g


STEPS = ["load rows", "drop cancelled", "write header", "write rows", "save"]


def strip(labels, colors, w=2.4, size=16, gap=0.12, missing=()):
    """A vertical list of step chips; indices in `missing` become dashed coral gaps."""
    g = VGroup()
    for k, (l, c) in enumerate(zip(labels, colors)):
        r = RoundedRectangle(width=w, height=0.46, corner_radius=0.08)
        if k in missing:
            r = DashedVMobject(r.set_stroke(C_BAD, 2), num_dashes=24)
            t = T("missing", size, C_BAD)
        else:
            r.set_fill(c, 0.16).set_stroke(c, 2)
            t = T(l, size, FG)
        g.add(VGroup(r, t.move_to(r)))
    return g.arrange(DOWN, buff=gap)


def file_icon(ext, color, count=None):
    r = Polygon([-0.6, 0.8, 0], [0.35, 0.8, 0], [0.6, 0.55, 0], [0.6, -0.8, 0], [-0.6, -0.8, 0])
    r.set_fill(color, 0.15).set_stroke(color, 3)
    t = C(ext, 24, color, weight=BOLD).move_to(r).shift(UP * 0.2)
    g = VGroup(r, t)
    if count is not None:
        g.add(T(count, 18, FG).move_to(r).shift(DOWN * 0.35))
    return g


def dim(mob, o=0.3):
    return [mob[0].animate.set_stroke(opacity=o).set_fill(opacity=0.14 * o), mob[1].animate.set_opacity(o)]


def form(rows, w=3.6, color=C_SKEL, fills=None, size=18):
    """A printed form: section titles (blue) with blank lines (yellow) or filled answers."""
    panel = RoundedRectangle(width=w, height=0.62 * len(rows) + 0.5, corner_radius=0.12)
    panel.set_fill("#F3F1EA", 0.06).set_stroke("#A3ACB9", 2)
    items = VGroup()
    for k, (title, kind) in enumerate(rows):
        t = T(title, size, color if kind != "hook" else C_HOOK, weight=BOLD)
        line = Line(LEFT * 0.9, RIGHT * 0.9).set_stroke(C_STEP if kind != "hook" else C_HOOK, 2)
        if kind == "hook":
            line = DashedLine(LEFT * 0.9, RIGHT * 0.9, dash_length=0.08).set_stroke(C_HOOK, 2)
        row = VGroup(t, line).arrange(RIGHT, buff=0.2)
        if fills and fills[k]:
            ans = T(fills[k], size - 2, FG).move_to(line).shift(UP * 0.12)
            row.add(ans)
        items.add(row)
    items.arrange(DOWN, aligned_edge=LEFT, buff=0.28).move_to(panel)
    return VGroup(panel, items)


# ═════════════════════════════════════════════════════════════════════
# Scene 1: Same report, two answers
# ═════════════════════════════════════════════════════════════════════
class S1Hook(VoiceScene):
    def construct(self):
        rep = box("November sales", "report", GREY_A, 3.0, 24, 18, mono=False).move_to(UP * 2.3)
        csv = file_icon("CSV", C_CSV).move_to(LEFT * 3.0 + DOWN * 0.3)
        pdf = file_icon("PDF", C_PDF).move_to(RIGHT * 3.0 + DOWN * 0.3)
        a1 = arrow(rep.get_bottom(), csv.get_top(), C_CSV, 3)
        a2 = arrow(rep.get_bottom(), pdf.get_top(), C_PDF, 3)
        with self.voice("s1_a") as v:
            self.play(FadeIn(rep, shift=DOWN * 0.2))
            self.wait_until(v, 0.45)
            self.play(GrowArrow(a1), FadeIn(csv))
            self.wait_until(v, 0.75)
            self.play(GrowArrow(a2), FadeIn(pdf))

        with self.voice("s1_b") as v:
            n1 = T("41 orders", 28, C_CSV, weight=BOLD).next_to(csv, DOWN, buff=0.3)
            n2 = T("43 orders", 28, C_PDF, weight=BOLD).next_to(pdf, DOWN, buff=0.3)
            self.wait_until(v, 0.25)
            self.play(FadeIn(n1, shift=UP * 0.1))
            self.wait_until(v, 0.45)
            self.play(FadeIn(n2, shift=UP * 0.1))
            ne = T("≠", 60, C_BAD, weight=BOLD).move_to((n1.get_center() + n2.get_center()) / 2)
            self.play(FadeIn(ne, scale=0.6))
            self.wait_until(v, 0.8)
            q = T("which one is right?", 26, HILITE, weight=BOLD).to_edge(DOWN, buff=0.6)
            self.play(FadeIn(q))

        with self.voice("s1_c") as v:
            wipe(self, 0.5)
            cols = [C_SKEL, C_BAD, C_STEP, C_STEP, C_STEP]
            s1 = strip(STEPS, cols, 3.0, 20).move_to(LEFT * 3.0 + DOWN * 0.3)
            s2 = strip(STEPS, cols, 3.0, 20, missing=(1,)).move_to(RIGHT * 3.0 + DOWN * 0.3)
            h1 = C("CsvExporter", 24, C_CSV, weight=BOLD).next_to(s1, UP, buff=0.35)
            h2 = C("PdfExporter", 24, C_PDF, weight=BOLD).next_to(s2, UP, buff=0.35)
            self.play(FadeIn(h1), FadeIn(h2))
            self.play(LaggedStart(*[FadeIn(VGroup(a, b)) for k, (a, b) in enumerate(zip(s1, s2)) if k != 1],
                                  lag_ratio=0.25), run_time=1.6)
            self.wait_until(v, 0.6)
            self.play(FadeIn(s1[1], scale=1.1), Create(s2[1][0]), FadeIn(s2[1][1]))
            self.wait_until(v, 0.85)
            fx = T("fixed in one place", 22, C_BAD).next_to(s2, DOWN, buff=0.3)
            self.play(FadeIn(fx))

        with self.voice("s1_d") as v:
            self.wait_until(v, 0.2)
            wipe(self, 0.6)
            title = title_card("Template Method Pattern")
            sub = T("Fix the skeleton. Fill in the steps.", 28, DIM, t2c={"skeleton.": C_SKEL, "steps.": C_STEP})
            title.add(sub).arrange(DOWN, buff=0.3)
            self.wait_until(v, 0.55)
            self.play(Write(title[0]), run_time=1.2)
            self.play(FadeIn(sub, shift=UP * 0.2))
        self.wait(0.8)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 2: The fill-in form
# ═════════════════════════════════════════════════════════════════════
FORM_ROWS = [("1. Name", "step"), ("2. Address", "step"), ("3. Details", "step"), ("4. Anything else?", "hook"),
             ("5. Signature", "step")]


class S2Form(VoiceScene):
    def construct(self):
        f = form(FORM_ROWS, 5.0, size=22).move_to(UP * 0.2)
        with self.voice("s2_a") as v:
            self.play(FadeIn(f[0]), run_time=0.5)
            for k, fr in enumerate([0.15, 0.4, 0.55, 0.7]):
                idx = [0, 1, 2, 4][k]
                self.wait_until(v, fr)
                self.play(FadeIn(f[1][idx][0], shift=RIGHT * 0.1), Create(f[1][idx][1]), run_time=0.4)
            order = T("fixed order", 20, C_SKEL).next_to(f, LEFT, buff=0.3)
            self.play(FadeIn(order))

        with self.voice("s2_b") as v:
            self.wait_until(v, 0.3)
            lock = T("can't skip", 18, C_SKEL).next_to(f[1][4], RIGHT, buff=0.3)
            self.play(FadeIn(lock))
            self.wait_until(v, 0.6)
            blanks = VGroup(*[f[1][i][1] for i in (0, 1, 2, 4)])
            self.play(Indicate(blanks, color=C_STEP, scale_factor=1.05))
            fi = T("you fill in the blanks", 20, C_STEP).next_to(f, RIGHT, buff=0.3)
            self.play(FadeIn(fi))

        with self.voice("s2_c") as v:
            self.play(FadeIn(f[1][3][0]), Create(f[1][3][1]))
            opt = T("optional", 20, C_HOOK, weight=BOLD).next_to(f[1][3], RIGHT, buff=0.3)
            self.play(FadeIn(opt))

        with self.voice("s2_d") as v:
            wipe(self, 0.5)
            a = form(FORM_ROWS, 4.6, fills=["Ana", "Lisbon", "student", "", "A. S."], size=18).move_to(LEFT * 3.4)
            b = form(FORM_ROWS, 4.6, fills=["Ben", "Oslo", "nurse", "allergic to cats", "B. K."], size=18).move_to(RIGHT * 3.4)
            self.play(FadeIn(a, shift=UP * 0.2))
            self.wait_until(v, 0.35)
            self.play(FadeIn(b, shift=UP * 0.2))
            self.wait_until(v, 0.65)
            same = T("different answers, same shape", 24, C_SKEL, weight=BOLD).to_edge(DOWN, buff=0.6)
            self.play(FadeIn(same))

        with self.voice("s2_e") as v:
            wipe(self, 0.5)
            words = [("template method", "the fixed sequence", C_SKEL), ("steps", "blanks every variant fills in", C_STEP),
                     ("hooks", "optional steps, with a default", C_HOOK)]
            cards = VGroup(*[box(w, d, c, 3.9, 28, 18, mono=False) for w, d, c in words]).arrange(RIGHT, buff=0.35)
            for k, fr in enumerate([0.1, 0.35, 0.7]):
                self.wait_until(v, fr)
                self.play(FadeIn(cards[k], shift=UP * 0.2), run_time=0.5)
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 3: The obvious way: two complete exporters
# ═════════════════════════════════════════════════════════════════════
class S3Naive(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_NAIVE, 14).to_edge(LEFT, buff=0.3).shift(UP * 0.35)
        lx = code.get_right()[0] + 0.25
        with self.voice("s3_a") as v:
            self.play(FadeIn(code.bg), show_lines(code, [0, 1, 7, 8]), run_time=0.8)
            self.wait_until(v, 0.5)
            self.play(show_lines(code, [10, 11, 17, 18]), run_time=0.6)

        pairs = [((2, 2), (12, 12), C_SKEL, "load"), ((4, 4), (13, 14), C_STEP, "header"),
                 ((5, 5), (15, 15), C_CSV, "rows"), ((6, 6), (16, 16), C_PDF, "save")]
        with self.voice("s3_b") as v:
            self.play(show_lines(code, [2, 4, 5, 6, 12, 13, 14, 15, 16]), run_time=1.0)
            for k, ((a, b), (c, d), col, lab) in enumerate(pairs):
                self.wait_until(v, 0.15 + 0.18 * k)
                self.play(FadeIn(code.line_box(a, color=col, opacity=0.16, j=b)),
                          FadeIn(code.line_box(c, color=col, opacity=0.16, j=d)), run_time=0.4)
            self.wait_until(v, 0.85)
            same = T("same steps,\nsame order", 22, C_SKEL, line_spacing=1.0).move_to(
                [lx, code.lines[8].get_center()[1], 0], aligned_edge=LEFT)
            self.play(FadeIn(same))

        with self.voice("s3_c") as v:
            self.wait_until(v, 0.1)
            self.play(show_lines(code, [3]), FadeIn(code.line_box(3, color=C_HOOK, opacity=0.3)))
            self.bring_to_back(code)
            fixed = T("added last month", 18, C_HOOK).move_to([lx, code.lines[3].get_center()[1], 0], aligned_edge=LEFT)
            self.play(FadeIn(fixed))
            self.wait_until(v, 0.6)
            self.play(FadeIn(tok_box(code, 12, "// cancelled orders still in", C_BAD)))
            miss = T("PDF never got the fix", 18, C_BAD).move_to([lx, code.lines[14].get_center()[1], 0], aligned_edge=LEFT)
            self.play(FadeIn(miss))

        with self.voice("s3_d") as v:
            ok = VGroup(check(26), T("easy to write, reads top to bottom", 20, OK)).arrange(RIGHT, buff=0.12)
            ok.next_to(code, DOWN, buff=0.2).align_to(code, LEFT)
            self.play(FadeIn(ok))
            self.wait_until(v, 0.6)
            twice = T("one algorithm, written twice", 22, C_BAD, weight=BOLD).next_to(ok, RIGHT, buff=0.6)
            self.play(FadeIn(twice))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 4: Why it breaks: drift
# ═════════════════════════════════════════════════════════════════════
class S4Drift(VoiceScene):
    def construct(self):
        cols = [C_SKEL, C_BAD, C_STEP, C_STEP, C_STEP]
        names = [("CsvExporter", C_CSV), ("PdfExporter", C_PDF), ("ExcelExporter", C_HOOK), ("JsonExporter", C_STRAT)]
        heads = VGroup(*[C(n, 18, c, weight=BOLD) for n, c in names])
        strips = [strip(STEPS, cols, 2.6, 15), strip(STEPS, cols, 2.6, 15, missing=(1,)),
                  strip(["load rows", "drop cancelled", "write rows", "write header", "save"], cols, 2.6, 15),
                  strip(STEPS, cols, 2.6, 15)]
        groups = VGroup(*[VGroup(h, s).arrange(DOWN, buff=0.25) for h, s in zip(heads, strips)])
        groups.arrange(RIGHT, buff=0.45, aligned_edge=UP).move_to(DOWN * 0.1)
        with self.voice("s4_a") as v:
            self.play(FadeIn(groups[0]), FadeIn(groups[1]))
            self.wait_until(v, 0.35)
            self.play(LaggedStart(FadeIn(groups[2], shift=LEFT * 0.2), FadeIn(groups[3], shift=LEFT * 0.2), lag_ratio=0.4))
            more = T("two more copies", 22, C_BAD).to_edge(UP, buff=0.6)
            self.play(FadeIn(more))

        with self.voice("s4_b") as v:
            self.wait_until(v, 0.3)
            self.play(Indicate(strips[1][1], color=C_BAD), FadeIn(T("forgot a step", 18, C_BAD).next_to(groups[1], DOWN, buff=0.2)))
            self.wait_until(v, 0.6)
            sw = VGroup(strips[2][2], strips[2][3])
            self.play(Circumscribe(sw, color=C_BAD), FadeIn(T("swapped two", 18, C_BAD).next_to(groups[2], DOWN, buff=0.2)))

        with self.voice("s4_c") as v:
            fix = chip("fix: …", C_HOOK, 20, mono=False).move_to(UP * 2.9 + LEFT * 5.0)
            self.play(FadeIn(fix))
            self.play(fix.animate.next_to(groups[0], UP, buff=0.1), run_time=0.7)
            self.wait_until(v, 0.4)
            q = VGroup(*[T("?", 30, C_BAD, weight=BOLD).next_to(g, UP, buff=0.1) for g in groups[1:]])
            self.play(FadeIn(q))
            self.wait_until(v, 0.7)
            nothing = T("nothing enforces the same steps, in the same order", 22, DIM).to_edge(DOWN, buff=0.4)
            self.play(FadeIn(nothing))

        with self.voice("s4_d") as v:
            wipe(self, 0.4)
            cap = T("The order is duplicated,\nso it drifts.", 42, FG, weight=BOLD, line_spacing=1.15,
                    t2c={"drifts.": C_BAD})
            self.play(Write(cap), run_time=1.4)
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 5: The key insight: the base class owns the skeleton
# ═════════════════════════════════════════════════════════════════════
SKEL = [("load rows", C_SKEL), ("drop cancelled", C_SKEL), ("writeHeader()", C_STEP), ("writeRow(row) × n", C_STEP),
        ("totals? (hook)", C_HOOK), ("save(file)", C_STEP)]


def skeleton(w=3.4, size=18):
    rows = VGroup()
    for t, c in SKEL:
        r = RoundedRectangle(width=w, height=0.5, corner_radius=0.08).set_fill(c, 0.16).set_stroke(c, 2)
        if c == C_HOOK:
            r = VGroup(r.set_stroke(opacity=0), DashedVMobject(r.copy().set_stroke(C_HOOK, 2, opacity=1), num_dashes=28))
        lab = (C if "(" in t else T)(t, size, FG)
        rows.add(VGroup(r, lab.move_to(r)))
    rows.arrange(DOWN, buff=0.12)
    frame = SurroundingRectangle(rows, buff=0.22, corner_radius=0.14).set_stroke(C_SKEL, 3).set_fill(C_SKEL, 0.05)
    head = C("ReportExporter.export()", 18, C_SKEL, weight=BOLD).next_to(frame, UP, buff=0.12)
    g = VGroup(frame, rows, head)
    g.rows = rows
    return g


def pieces(color, labels, w=2.6, size=15):
    return VGroup(*[box(l, "", color, w, size, h=0.5) for l in labels])


class S5Insight(VoiceScene):
    def construct(self):
        sk = skeleton(4.0, 20).move_to(LEFT * 1.4 + UP * 0.3)
        with self.voice("s5_a") as v:
            st = strip(STEPS, [GREY_B] * 5, 3.4, 20).move_to(LEFT * 1.4 + UP * 0.3)
            self.play(FadeIn(st))
            self.wait_until(v, 0.45)
            self.play(ReplacementTransform(st, sk.rows[:2] + sk.rows[2:4] + sk.rows[5:]), run_time=0.9)
            self.play(Create(sk[0]), FadeIn(sk[2]), FadeIn(sk.rows[4]))
            ab = T("abstract base class", 18, C_SKEL).next_to(sk[2], UP, buff=0.1)
            self.play(FadeIn(ab))

        with self.voice("s5_b") as v:
            self.wait_until(v, 0.2)
            br = Brace(sk.rows[:2], LEFT, buff=0.3).set_color(C_SKEL)
            once = T("written once", 20, C_SKEL).next_to(br, LEFT, buff=0.15)
            self.play(GrowFromCenter(br), FadeIn(once))

        with self.voice("s5_c") as v:
            blanks = [sk.rows[i] for i in (2, 3, 5)]
            for k, fr in enumerate([0.3, 0.5, 0.7]):
                self.wait_until(v, fr)
                self.play(Indicate(blanks[k], color=C_STEP, scale_factor=1.06), run_time=0.5)
            br2 = Brace(VGroup(sk.rows[2], sk.rows[5]), LEFT, buff=0.3).set_color(C_STEP)
            bl = T("blanks:\nabstract", 20, C_STEP, line_spacing=1.0).next_to(br2, LEFT, buff=0.15)
            self.play(FadeOut(br), FadeOut(once), GrowFromCenter(br2), FadeIn(bl))

        csv = pieces(C_CSV, ['"date,customer…"', "row.toCsv()", "Files.writeString"], 3.0, 17)
        pdf = pieces(C_PDF, ['addTitle(…)', "pdf.addLine(…)", "pdf.save(file)"], 3.0, 17)
        for grp, x in ((csv, 4.6), (pdf, 4.6)):
            for p, i in zip(grp, (2, 3, 5)):
                p.move_to([x, sk.rows[i].get_center()[1], 0])
        hc = C("CsvExporter", 20, C_CSV, weight=BOLD).next_to(csv, UP, buff=0.25)
        hp = C("PdfExporter", 20, C_PDF, weight=BOLD).next_to(csv, UP, buff=0.25)
        with self.voice("s5_d") as v:
            self.play(FadeIn(hc), LaggedStart(*[FadeIn(p, shift=LEFT * 0.3) for p in csv], lag_ratio=0.2), run_time=1.0)
            self.wait_until(v, 0.55)
            self.play(FadeOut(csv, shift=RIGHT * 0.3), FadeOut(hc), run_time=0.4)
            self.play(FadeIn(hp), LaggedStart(*[FadeIn(p, shift=LEFT * 0.3) for p in pdf], lag_ratio=0.2), run_time=1.0)

        with self.voice("s5_e") as v:
            calls = VGroup(*[arrow(sk.rows[i].get_right(), pdf[k].get_left(), C_SKEL, 2.5, buff=0.08)
                             for k, i in enumerate((2, 3, 5))])
            self.play(LaggedStart(*[GrowArrow(c) for c in calls], lag_ratio=0.25), run_time=0.9)
            wl = T("we call you", 20, C_SKEL, weight=BOLD).move_to(
                [calls.get_center()[0], (sk.rows[3].get_center()[1] + sk.rows[5].get_center()[1]) / 2, 0])
            self.play(FadeIn(wl))
            self.wait_until(v, 0.4)
            nc = VGroup(cross(24), C("never calls export()", 16, C_BAD)).arrange(RIGHT, buff=0.1)
            nc.next_to(pdf, DOWN, buff=0.3)
            self.play(FadeIn(nc))
            self.wait_until(v, 0.7)
            hw = T("Don't call us, we'll call you.", 30, C_SKEL, weight=BOLD).to_edge(DOWN, buff=0.25)
            self.play(Write(hw), run_time=1.1)

        with self.voice("s5_f") as v:
            self.play(FadeOut(hw), run_time=0.3)
            cp = T("Fix the skeleton. Fill in the steps.", 38, FG, weight=BOLD,
                   t2c={"skeleton.": C_SKEL, "steps.": C_STEP}).to_edge(DOWN, buff=0.25)
            self.play(Write(cp), run_time=1.3)
        self.wait(0.8)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 6: Building it in Java
# ═════════════════════════════════════════════════════════════════════
class S6Build(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_TEMPLATE, 14).to_edge(LEFT, buff=0.3)
        lx = code.get_right()[0] + 0.2

        def side(text, line, color, j=None):
            y = code.lines[line].get_center()[1] if j is None else (code.lines[line].get_center()[1] + code.lines[j].get_center()[1]) / 2
            return T(text, 16, color, weight=BOLD).move_to([lx, y, 0], aligned_edge=LEFT)

        with self.voice("s6_a") as v:
            self.play(FadeIn(code), run_time=0.8)
            self.bring_to_back(code)
            self.wait_until(v, 0.35)
            self.play(FadeIn(code.line_box(1, color=C_SKEL, opacity=0.18)), FadeIn(side("template method", 1, C_SKEL)))
            self.wait_until(v, 0.7)
            self.play(FadeIn(tok_box(code, 1, "final", C_SKEL)))

        with self.voice("s6_b") as v:
            self.play(FadeIn(code.line_box(2, color=C_SKEL, opacity=0.12, j=3)), FadeIn(side("shared steps", 3, C_SKEL)))
            self.wait_until(v, 0.4)
            for ln in (4, 6, 11):
                self.play(FadeIn(code.line_box(ln, color=C_STEP, opacity=0.2)), run_time=0.3)
            self.wait_until(v, 0.75)
            self.play(FadeIn(code.line_box(14, color=C_STEP, opacity=0.2, j=16)), FadeIn(side("abstract\nsteps", 14, C_STEP, 16)))

        with self.voice("s6_c") as v:
            self.play(FadeIn(code.line_box(8, color=C_HOOK, opacity=0.2, j=9)))
            self.wait_until(v, 0.25)
            self.play(FadeIn(code.line_box(18, color=C_HOOK, opacity=0.22, j=19)), FadeIn(side("hooks", 18, C_HOOK, 19)))

        sub = CodeBlock(CODE_SUBCLASSES, 13).move_to(UP * 0.3)
        with self.voice("s6_d") as v:
            wipe(self, 0.5)
            self.play(FadeIn(sub.bg), show_lines(sub, range(0, 7)), run_time=0.8)
            self.wait_until(v, 0.3)
            self.play(FadeIn(sub.line_box(3, color=C_CSV, opacity=0.18, j=5)))
            three = T("three steps, that's all", 20, C_CSV).next_to(sub, DOWN, buff=0.25).align_to(sub, LEFT)
            self.play(FadeIn(three))

        with self.voice("s6_e") as v:
            self.play(show_lines(sub, range(8, 17)), run_time=0.8)
            self.bring_to_back(sub)
            self.play(FadeIn(sub.line_box(11, color=C_PDF, opacity=0.18, j=12)), FadeIn(sub.line_box(15, color=C_PDF, opacity=0.18)))
            self.wait_until(v, 0.55)
            self.play(FadeIn(sub.line_box(13, color=C_HOOK, opacity=0.25, j=14)))
            hk = T("+ the totals hook", 20, C_HOOK).next_to(three, RIGHT, buff=0.6)
            self.play(FadeIn(hk))

        cl = CodeBlock(CODE_CLIENT, 14).to_edge(UP, buff=0.4)
        with self.voice("s6_f") as v:
            wipe(self, 0.5)
            self.play(FadeIn(cl), run_time=0.6)
            sk = skeleton(3.2, 16).next_to(cl, DOWN, buff=0.55).shift(LEFT * 1.8)
            self.play(FadeIn(sk))
            ring = SurroundingRectangle(sk.rows[0], buff=0.05, corner_radius=0.08).set_stroke(HILITE, 4)
            self.wait_until(v, 0.2)
            self.play(Create(ring), run_time=0.3)
            for k in range(1, 6):
                self.wait_until(v, 0.2 + 0.09 * k)
                self.play(ring.animate.move_to(sk.rows[k]), run_time=0.3)
            self.wait_until(v, 0.8)
            f1 = file_icon("CSV", C_CSV, "41 orders").scale(0.8).move_to(RIGHT * 2.6 + DOWN * 1.2)
            f2 = file_icon("PDF", C_PDF, "41 orders").scale(0.8).move_to(RIGHT * 5.2 + DOWN * 1.2)
            eq = T("=", 50, OK, weight=BOLD).move_to((f1.get_center() + f2.get_center()) / 2)
            self.play(FadeIn(f1), FadeIn(f2), FadeIn(eq))

        with self.voice("s6_g") as v:
            self.play(FadeOut(ring))
            br = SurroundingRectangle(sk.rows[1], buff=0.06, corner_radius=0.08).set_stroke(OK, 4)
            once = T("the rule lives once,\nfor every format", 22, OK, line_spacing=1.0).next_to(f1, DOWN, buff=0.45).shift(RIGHT * 1.3)
            self.play(Create(br), FadeIn(once))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 7: Anatomy and the Hollywood Principle
# ═════════════════════════════════════════════════════════════════════
class S7Anatomy(VoiceScene):
    def construct(self):
        kinds = [("template method", "final · fixes the order", C_SKEL, "export()"),
                 ("abstract step", "must be filled in", C_STEP, "writeRow(row)"),
                 ("hook", "has a default · may override", C_HOOK, "wantsTotals()")]
        rows = VGroup(*[VGroup(box(c, "", col, 3.2, 20, h=0.7), T(t, 24, col, weight=BOLD), T(d, 20, FG))
                        .arrange(RIGHT, buff=0.4) for t, d, col, c in kinds])
        for r in rows:
            r[2].next_to(r[1], DOWN, buff=0.08, aligned_edge=LEFT)
            VGroup(r[1], r[2]).next_to(r[0], RIGHT, buff=0.4)
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.45).scale(1.25).move_to(UP * 0.5)
        for k, key in enumerate(["s7_a", "s7_b", "s7_c"]):
            with self.voice(key) as v:
                self.play(FadeIn(rows[k], shift=RIGHT * 0.2))
                if k == 2:
                    self.wait_until(v, 0.5)
                    pr = chip("all steps: protected", GREY_A, 20, mono=False).next_to(rows, DOWN, buff=0.45).align_to(rows, LEFT)
                    self.play(FadeIn(pr))

        with self.voice("s7_d") as v:
            wipe(self, 0.5)
            base = box("ReportExporter", "decides when", C_SKEL, 3.6, 24, 18).move_to(UP * 1.7)
            sub = box("PdfExporter", "supplies what", C_PDF, 3.6, 24, 18).move_to(DOWN * 1.3)
            self.play(FadeIn(base), FadeIn(sub))
            down = arrow(base.get_bottom() + LEFT * 0.6, sub.get_top() + LEFT * 0.6, C_SKEL, 3.5)
            dl = T("we call you", 20, C_SKEL).next_to(down, LEFT, buff=0.2)
            up = DashedLine(sub.get_top() + RIGHT * 0.6, base.get_bottom() + RIGHT * 0.6).set_stroke(C_BAD, 3)
            x = cross(28).move_to(up.get_center())
            ul = T("you don't call us", 20, C_BAD).next_to(up, RIGHT, buff=0.3)
            self.play(GrowArrow(down), FadeIn(dl))
            self.play(Create(up), FadeIn(x), FadeIn(ul))
            self.wait_until(v, 0.45)
            hw = T("Don't call us, we'll call you.", 34, FG, weight=BOLD).to_edge(DOWN, buff=0.5)
            self.play(Write(hw), run_time=1.1)
            self.wait_until(v, 0.8)
            small = T("keep steps and hooks few", 20, DIM).to_edge(UP, buff=0.3)
            self.play(FadeIn(small))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 8: You already use it: AbstractList
# ═════════════════════════════════════════════════════════════════════
class S8AbstractList(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_ABSTRACTLIST, 13).to_edge(LEFT, buff=0.3).shift(UP * 1.3)
        with self.voice("s8_a") as v:
            self.play(FadeIn(code.bg), show_lines(code, [0, 7]), run_time=0.7)
            self.wait_until(v, 0.4)
            self.play(FadeIn(tok_box(code, 0, "AbstractList<Integer>", C_SKEL)))

        with self.voice("s8_b") as v:
            self.play(show_lines(code, [1, 3]), run_time=0.6)
            self.wait_until(v, 0.45)
            self.play(show_lines(code, [5, 6]), FadeIn(code.line_box(5, color=C_STEP, opacity=0.25, j=6)), run_time=0.7)
            two = T("you write 2", 24, C_STEP, weight=BOLD).next_to(code, RIGHT, buff=0.35).align_to(code, UP).shift(DOWN * 0.3)
            self.play(FadeIn(two))

        names = ["contains", "indexOf", "iterator", "equals", "hashCode", "toString", "subList", "lastIndexOf",
                 "containsAll", "forEach", "stream", "listIterator"]
        cloud = VGroup(*[chip(n + "()", C_SKEL, 16, fill=0.1) for n in names]).arrange_in_grid(3, 4, buff=(0.25, 0.25))
        cloud.to_edge(DOWN, buff=0.5)
        with self.voice("s8_c") as v:
            self.play(LaggedStart(*[FadeIn(c, scale=0.8) for c in cloud], lag_ratio=0.08), run_time=1.6)
            inh = T("you inherit dozens", 22, C_SKEL, weight=BOLD).next_to(two, DOWN, buff=0.3).align_to(two, LEFT)
            self.play(FadeIn(inh))

        with self.voice("s8_d") as v:
            self.play(show_lines(code, [9, 10, 11]), run_time=0.6)
            self.bring_to_back(code)
            self.play(FadeIn(code.line_box(10, color=C_SKEL, opacity=0.2)), Indicate(cloud[0], color=HILITE))
            self.wait_until(v, 0.3)
            gets = VGroup(*[C(f"get({i})", 16, C_STEP) for i in range(3)]).arrange(RIGHT, buff=0.25)
            gets.next_to(inh, DOWN, buff=0.4).align_to(two, LEFT)
            for g in gets:
                self.play(FadeIn(g, shift=DOWN * 0.1), run_time=0.35)
            found = VGroup(check(24), T("found it", 18, OK)).arrange(RIGHT, buff=0.08).next_to(gets, DOWN, buff=0.15).align_to(gets, LEFT)
            self.play(FadeIn(found))

        with self.voice("s8_e") as v:
            wipe(self, 0.5)
            svc = box("HttpServlet.service()", "the template", C_SKEL, 4.4, 22).move_to(UP * 1.5)
            gets = box("doGet()", "yours", C_STEP, 2.6, 22).move_to(LEFT * 2.0 + DOWN * 1.2)
            posts = box("doPost()", "yours", C_STEP, 2.6, 22).move_to(RIGHT * 2.0 + DOWN * 1.2)
            self.play(FadeIn(svc))
            self.wait_until(v, 0.4)
            self.play(FadeIn(gets), FadeIn(posts), GrowArrow(arrow(svc.get_bottom(), gets.get_top(), C_SKEL, 3)),
                      GrowArrow(arrow(svc.get_bottom(), posts.get_top(), C_SKEL, 3)))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 9: Pitfalls: fragile base class, fighting subclasses
# ═════════════════════════════════════════════════════════════════════
class S9Pitfalls(VoiceScene):
    def construct(self):
        sk = skeleton(3.2, 16).move_to(LEFT * 3.4)
        subs = VGroup(*[box(n, "", c, 2.8, 20) for n, c in (("CsvExporter", C_CSV), ("PdfExporter", C_PDF),
                                                              ("ExcelExporter", C_HOOK))]).arrange(DOWN, buff=0.5)
        subs.move_to(RIGHT * 3.4)
        links = VGroup(*[arrow(s.get_left(), sk[0].get_right(), GREY_B, 2.5) for s in subs])
        with self.voice("s9_a") as v:
            self.play(FadeIn(sk), FadeIn(subs), LaggedStart(*[GrowArrow(l) for l in links], lag_ratio=0.2), run_time=1.0)
            self.wait_until(v, 0.3)
            self.play(Flash(sk.rows[2], color=C_BAD, flash_radius=1.2), sk.rows[2][0].animate.set_stroke(C_BAD, 4))
            self.play(*[Wiggle(s, scale_value=1.05, rotation_angle=0.03 * TAU) for s in subs], run_time=0.9)
            fb = T("fragile base class", 28, C_BAD, weight=BOLD).to_edge(DOWN, buff=0.5)
            self.play(FadeIn(fb))

        code = CodeBlock(CODE_FIGHT, 13).move_to(UP * 0.8)
        with self.voice("s9_b") as v:
            wipe(self, 0.5)
            self.play(FadeIn(code.bg), show_lines(code, [0, 1, 3, 9]), run_time=0.8)
            self.wait_until(v, 0.5)
            want = T('needs: [ row , row , row ]', 24, C_BAD).next_to(code, DOWN, buff=0.4)
            self.play(FadeIn(want))

        with self.voice("s9_c") as v:
            self.play(show_lines(code, [4, 5, 6, 7, 8]), FadeOut(want), run_time=0.8)
            self.bring_to_back(code)
            self.wait_until(v, 0.25)
            self.play(FadeIn(tok_box(code, 4, '.append(",")', C_BAD)))
            self.wait_until(v, 0.55)
            self.play(FadeIn(code.line_box(6, color=C_BAD, opacity=0.25)))
            fight = T("fighting the skeleton", 28, C_BAD, weight=BOLD).next_to(code, DOWN, buff=0.4)
            self.play(FadeIn(fight))

        with self.voice("s9_d") as v:
            self.play(FadeOut(fight), run_time=0.3)
            others = VGroup(chip("protected void writeHeader() { }", C_BAD, 16, fill=0.1),
                            chip("throw new UnsupportedOperationException()", C_BAD, 16, fill=0.1)).arrange(RIGHT, buff=0.4)
            others.next_to(code, DOWN, buff=0.4)
            self.play(LaggedStart(*[FadeIn(o, shift=UP * 0.1) for o in others], lag_ratio=0.4), run_time=1.0)
            self.wait_until(v, 0.6)
            rb = chip("code smell: Refused Bequest", C_STRAT, 22, mono=False).next_to(others, DOWN, buff=0.35)
            self.play(FadeIn(rb, scale=0.9))

        with self.voice("s9_e") as v:
            wipe(self, 0.5)
            fixes = VGroup(chip("add a better step: writeSeparator()", C_HOOK, 22),
                           chip("split the algorithm", C_HOOK, 22, mono=False),
                           chip("switch to composition", C_STRAT, 22, mono=False)).arrange(DOWN, buff=0.35)
            fixes.move_to(UP * 0.8)
            for k, fr in enumerate([0.1, 0.32, 0.45]):
                self.wait_until(v, fr)
                self.play(FadeIn(fixes[k], shift=RIGHT * 0.2), run_time=0.4)
            self.wait_until(v, 0.65)
            cap = T("If subclasses fight the skeleton,\nthe skeleton is wrong.", 32, FG, weight=BOLD, line_spacing=1.1,
                    t2c={"skeleton is wrong.": C_BAD}).to_edge(DOWN, buff=0.5)
            self.play(Write(cap), run_time=1.4)
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 10: Template Method vs Strategy
# ═════════════════════════════════════════════════════════════════════
class S10VsStrategy(VoiceScene):
    def construct(self):
        div = DashedLine(UP * 2.4, DOWN * 3.4).set_stroke(DIM, 2)
        hl = T("Template Method: inheritance", 28, C_SKEL, weight=BOLD).move_to(LEFT * 3.6 + UP * 3.2)
        hr = T("Strategy: composition", 28, C_STRAT, weight=BOLD).move_to(RIGHT * 3.6 + UP * 3.2)
        with self.voice("s10_a") as v:
            self.play(FadeIn(hl), FadeIn(hr), Create(div))
            self.wait_until(v, 0.5)
            both = T("both vary part of an algorithm", 22, DIM).move_to(UP * 2.65)
            self.play(FadeIn(both))

        with self.voice("s10_b") as v:
            base = box("ReportExporter", "abstract", C_SKEL, 3.2, 20).move_to(LEFT * 3.6 + UP * 1.1)
            kids = VGroup(box("CsvExporter", "", C_CSV, 2.5, 18), box("PdfExporter", "", C_PDF, 2.5, 18)).arrange(RIGHT, buff=0.4)
            kids.move_to(LEFT * 3.6 + DOWN * 1.2)
            inh = VGroup(*[inherit_arrow(k, base) for k in kids])
            self.play(FadeOut(both), FadeIn(base))
            self.play(FadeIn(kids), Create(inh))
            isa = T("is a · fixed when you pick the class", 18, C_SKEL).next_to(kids, DOWN, buff=0.3)
            self.wait_until(v, 0.55)
            self.play(FadeIn(isa))

        with self.voice("s10_c") as v:
            ex = box("ReportExporter", "", C_SKEL, 3.0, 20).move_to(RIGHT * 2.6 + UP * 1.1)
            slot = DashedVMobject(RoundedRectangle(width=2.4, height=0.8, corner_radius=0.1).set_stroke(C_STRAT, 2.5), num_dashes=30)
            slot.move_to(RIGHT * 5.5 + UP * 1.1)
            sl = C("ReportFormat", 16, C_STRAT).next_to(slot, UP, buff=0.1)
            ha = has_arrow(ex, slot)
            self.play(FadeIn(ex), Create(slot), FadeIn(sl), Create(ha))
            fmts = VGroup(box("CsvFormat", "", C_CSV, 2.2, 18), box("PdfFormat", "", C_PDF, 2.2, 18)).arrange(RIGHT, buff=0.3)
            fmts.move_to(RIGHT * 3.9 + DOWN * 1.2)
            self.play(FadeIn(fmts))
            self.wait_until(v, 0.4)
            c = fmts[0].copy()
            self.play(c.animate.move_to(slot), run_time=0.6)
            self.wait_until(v, 0.6)
            self.play(c.animate.move_to(fmts[0]), run_time=0.4)
            c2 = fmts[1].copy()
            self.play(c2.animate.move_to(slot), run_time=0.6)
            hasa = T("has a · swap at run time", 18, C_STRAT).next_to(fmts, DOWN, buff=0.3)
            self.play(FadeIn(hasa))

        code = CodeBlock(CODE_STRATEGY, 15).move_to(UP * 0.2)
        with self.voice("s10_d") as v:
            wipe(self, 0.5)
            self.play(FadeIn(code), run_time=0.8)
            self.bring_to_back(code)
            self.wait_until(v, 0.35)
            self.play(FadeIn(code.line_box(1, color=C_STRAT, opacity=0.22)))
            self.wait_until(v, 0.6)
            self.play(*[FadeIn(tok_box(code, ln, "format.", C_STRAT)) for ln in (7, 8, 9)])

        with self.voice("s10_e") as v:
            wipe(self, 0.5)
            a = box("Template Method", "steps use the object's own state,\nnever change at run time", C_SKEL, 5.6, 26, 20, mono=False)
            b = box("Strategy", "steps vary on their own,\nor need swapping", C_STRAT, 5.6, 26, 20, mono=False)
            VGroup(a, b).arrange(RIGHT, buff=0.6).move_to(UP * 0.4)
            self.play(FadeIn(a, shift=UP * 0.2))
            self.wait_until(v, 0.55)
            self.play(FadeIn(b, shift=UP * 0.2))

        with self.voice("s10_f") as v:
            wipe(self, 0.4)
            cp = VGroup(T("Template Method inherits the steps.", 38, FG, weight=BOLD, t2c={"inherits": C_SKEL}),
                        T("Strategy plugs them in.", 38, FG, weight=BOLD, t2c={"plugs them in.": C_STRAT})).arrange(DOWN, buff=0.35)
            self.play(Write(cp[0]), run_time=1.0)
            self.play(Write(cp[1]), run_time=0.9)
        self.wait(0.8)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 11: When to use it + recap
# ═════════════════════════════════════════════════════════════════════
class S11Recap(VoiceScene):
    def construct(self):
        with self.voice("s11_a") as v:
            head = T("Use it when…", 34, OK, weight=BOLD).to_edge(UP, buff=0.6).to_edge(LEFT, buff=0.8)
            self.play(FadeIn(head))
            items = ["several classes run the same steps in the same order,\nand differ in only a few of them",
                     "you must guarantee the order, and a step that always runs",
                     "you're writing a base class for others to extend"]
            rows = VGroup(*[VGroup(check(30), T(t, 24, FG, line_spacing=1.0)).arrange(RIGHT, buff=0.25, aligned_edge=UP)
                            for t in items]).arrange(DOWN, aligned_edge=LEFT, buff=0.4)
            rows.next_to(head, DOWN, buff=0.45).align_to(head, LEFT)
            for k, fr in enumerate([0.05, 0.45, 0.75]):
                self.wait_until(v, fr)
                self.play(FadeIn(rows[k], shift=RIGHT * 0.2), run_time=0.5)

        with self.voice("s11_b") as v:
            wipe(self, 0.5)
            head = T("Skip it when…", 34, DIM, weight=BOLD).to_edge(UP, buff=0.6).to_edge(LEFT, buff=0.8)
            self.play(FadeIn(head))
            items = [("the variants differ in more than a few steps", ""),
                     ("the behavior should be swapped at run time", "→ a strategy"),
                     ("subclasses fight the skeleton", "→ change the skeleton")]
            rows = VGroup(*[VGroup(cross(30, DIM), T(a, 24, FG), T(b, 22, C_STRAT)).arrange(RIGHT, buff=0.25)
                            for a, b in items]).arrange(DOWN, aligned_edge=LEFT, buff=0.45)
            rows.next_to(head, DOWN, buff=0.5).align_to(head, LEFT)
            for k, fr in enumerate([0.05, 0.4, 0.75]):
                self.wait_until(v, fr)
                self.play(FadeIn(rows[k], shift=RIGHT * 0.2), run_time=0.5)

        with self.voice("s11_c") as v:
            wipe(self, 0.5)
            steps = [("duplicated algorithms drift apart", C_BAD), ("one final template method", C_SKEL),
                     ("abstract steps + hooks", C_STEP), ("subclasses fill in, the base calls them", C_HOOK)]
            col = VGroup(*[chip(t, c, 24, mono=False, fill=0.12) for t, c in steps]).arrange(DOWN, buff=0.45)
            col.move_to(UP * 0.1)
            ars = VGroup(*[arrow(a.get_bottom(), b.get_top(), GREY_B, 2.5, buff=0.04, tip=0.14) for a, b in zip(col[:-1], col[1:])])
            self.play(FadeIn(col[0]))
            self.play(FadeIn(cross(30).next_to(col[0], RIGHT, buff=0.2)))
            for k, fr in enumerate([0.3, 0.55, 0.75]):
                self.wait_until(v, fr)
                self.play(GrowArrow(ars[k]), FadeIn(col[k + 1], shift=DOWN * 0.1), run_time=0.5)

        with self.voice("s11_d") as v:
            wipe(self, 0.5)
            sk = skeleton(3.2, 16).scale(0.85).move_to(UP * 1.2)
            self.play(FadeIn(sk))
            cp = T("Fix the skeleton. Fill in the steps.", 44, FG, weight=BOLD,
                   t2c={"skeleton.": C_SKEL, "steps.": C_STEP}).to_edge(DOWN, buff=0.7)
            self.play(Write(cp), run_time=0.9)
        self.wait(1.5)
        self.clear_all()


SCENES = ["S1Hook", "S2Form", "S3Naive", "S4Drift", "S5Insight", "S6Build", "S7Anatomy", "S8AbstractList",
          "S9Pitfalls", "S10VsStrategy", "S11Recap"]
