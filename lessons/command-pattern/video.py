"""Command Pattern: narrated explainer (ManimCE + qwen-tts voiceover).

Render one scene:   LESSON=command-pattern .venv/bin/manim -ql --disable_caching --media_dir media/command-pattern \
                        lessons/command-pattern/video.py S1Hook
Render everything:  LESSON=command-pattern ./render.sh [l|m|h|k]
Code strings are byte-identical copies of lessons/command-pattern/outline.md.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # repo root: components.py, lesson.py
from components import *

# ═════════════════════════════════════════════════════════════════════
# Lesson palette (outline.md)
# ═════════════════════════════════════════════════════════════════════
C_CMD = HILITE          # a command / to-do card
C_INS = "#58C4DD"       # InsertText
C_BOLD = "#F4B400"      # MakeBold
C_MAC = "#9A72AC"       # Macro
C_DOC = "#83C167"       # receiver: Document
C_INV = "#9CC3FF"       # invokers: button, menu, shortcut
C_HIST = "#F28FAD"      # history stacks
C_BAD = WARN

# ═════════════════════════════════════════════════════════════════════
# Code (copied byte-for-byte from outline.md)
# ═════════════════════════════════════════════════════════════════════
CODE_NAIVE = '''class BoldButton {
    void onClick() { editor.document().bold(editor.selection()); }
}

class BoldMenuItem {
    void onSelect() { editor.document().bold(editor.selection()); }
}

class Shortcuts {
    void onKey(KeyEvent key) {
        if (key.is("Ctrl+B")) editor.document().bold(editor.selection());
        if (key.is("Ctrl+Z")) { /* undo... what? */ }
    }
}'''

CODE_COMMAND = '''interface Command {
    void execute();
    void undo();
}'''

CODE_INSERT = '''class InsertText implements Command {
    private final Document doc;
    private final int position;
    private final String text;

    InsertText(Document doc, int position, String text) {
        this.doc = doc;
        this.position = position;
        this.text = text;
    }

    public void execute() { doc.insert(position, text); }
    public void undo()    { doc.delete(position, text.length()); }
}'''

CODE_BOLD = '''class MakeBold implements Command {
    private final Document doc;
    private final Range range;
    private Style before;                        // remembered for undo

    MakeBold(Document doc, Range range) { this.doc = doc; this.range = range; }

    public void execute() { before = doc.styleAt(range); doc.bold(range); }
    public void undo()    { doc.setStyle(range, before); }
}'''

CODE_HISTORY = '''class History {
    private final Deque<Command> done = new ArrayDeque<>();
    private final Deque<Command> undone = new ArrayDeque<>();

    void run(Command c) {
        c.execute();
        done.push(c);
        undone.clear();
    }

    void undo() {
        if (done.isEmpty()) return;
        Command c = done.pop();
        c.undo();
        undone.push(c);
    }

    void redo() {
        if (undone.isEmpty()) return;
        Command c = undone.pop();
        c.execute();
        done.push(c);
    }
}'''

CODE_WIRING = '''boldButton.onClick(() -> history.run(new MakeBold(doc, editor.selection())));
boldMenuItem.onSelect(() -> history.run(new MakeBold(doc, editor.selection())));
shortcuts.bind("Ctrl+B", () -> history.run(new MakeBold(doc, editor.selection())));
shortcuts.bind("Ctrl+Z", history::undo);
shortcuts.bind("Ctrl+Y", history::redo);'''

CODE_MACRO = '''class Macro implements Command {
    private final List<Command> steps;

    Macro(List<Command> steps) { this.steps = List.copyOf(steps); }

    public void execute() { steps.forEach(Command::execute); }
    public void undo()    { steps.reversed().forEach(Command::undo); }
}'''

CODE_JOB = '''interface Job {
    void run(Services services);
}

record SendInvoiceEmail(String invoiceId) implements Job {
    public void run(Services services) {
        services.mailer().send(services.invoices().find(invoiceId));
    }
}

jobQueue.enqueue(new SendInvoiceEmail("INV-2041"));   // stored, run by a worker, retried on failure'''

CODE_EXECUTOR = '''ExecutorService workers = Executors.newFixedThreadPool(4);
workers.submit(() -> mailer.send(invoice));   // a Runnable is a command: run it later, elsewhere'''


# ═════════════════════════════════════════════════════════════════════
# Helpers (lesson-specific)
# ═════════════════════════════════════════════════════════════════════
def wipe(scene, run_time=0.6):
    if scene.mobjects:
        scene.play(*[FadeOut(m) for m in scene.mobjects], run_time=run_time)
    scene.clear()


def box(title, sub, color, w=2.6, size=22, sub_size=16, mono=True):
    t = (C if mono else T)(title, size, color, weight=BOLD)
    s = T(sub, sub_size, FG, line_spacing=1.0) if sub else VGroup()
    content = VGroup(t, s).arrange(DOWN, buff=0.12) if sub else VGroup(t)
    if content.width > w - 0.25:
        content.scale_to_fit_width(w - 0.25)
    r = RoundedRectangle(width=w, height=max(0.9, content.height + 0.4), corner_radius=0.14)
    r.set_fill(color, 0.14).set_stroke(color, 3)
    content.move_to(r)
    g = VGroup(r, content)
    g.box = r
    return g


def todo_card(lines, color=C_CMD, w=3.6, h=2.2, size=22, tag=None):
    """A to-do card: lined paper with handwritten-ish text (Open Sans)."""
    r = RoundedRectangle(width=w, height=h, corner_radius=0.12).set_fill("#3A3A2E", 1).set_stroke(color, 3)
    rules = VGroup(*[Line(r.get_left() + RIGHT * 0.2, r.get_right() + LEFT * 0.2).shift(DOWN * (k * 0.4 - 0.2))
                     .set_stroke(color, 1, opacity=0.25) for k in range(int(h / 0.4) - 1)])
    rules.move_to(r).shift(DOWN * 0.15)
    txt = VGroup(*[T(l, size, FG) for l in lines]).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
    if txt.width > w - 0.4:
        txt.scale_to_fit_width(w - 0.4)
    txt.move_to(r)
    g = VGroup(r, rules, txt)
    if tag:
        tg = T(tag, 15, color, weight=BOLD).next_to(r.get_corner(UL), DR, buff=0.12)
        g.add(tg)
    return g


def mini_card(name, color, w=2.3, size=18):
    """A command as a small card (used on stacks, queues, macros)."""
    r = RoundedRectangle(width=w, height=0.62, corner_radius=0.1).set_fill(color, 0.2).set_stroke(color, 2.5)
    t = C(name, size, color, weight=BOLD)
    if t.width > w - 0.2:
        t.scale_to_fit_width(w - 0.2)
    return VGroup(r, t.move_to(r))


def flip(scene, front, back, run_time=0.5):
    """Flip a card: squash the front, then unsquash the back in its place."""
    w = front.width
    back.move_to(front)
    scene.play(front.animate(run_time=run_time / 2).stretch_to_fit_width(0.02))
    scene.remove(front)
    back.stretch_to_fit_width(0.02)
    scene.add(back)
    scene.play(back.animate(run_time=run_time / 2).stretch_to_fit_width(w))


class Editor(VGroup):
    """A small editor window: title bar + page; the text is managed by the scene."""

    def __init__(self, w=6.4, h=3.6, **kw):
        super().__init__(**kw)
        self.frame_ = RoundedRectangle(width=w, height=h, corner_radius=0.15).set_fill("#20242B", 1).set_stroke("#5A6270", 2)
        bar = Rectangle(width=w, height=0.45).set_fill("#343A44", 1).set_stroke(width=0)
        bar.align_to(self.frame_, UP)
        dots = VGroup(*[Circle(radius=0.07).set_fill(c, 1).set_stroke(width=0) for c in ("#FF6F61", "#F4B400", "#83C167")])
        dots.arrange(RIGHT, buff=0.12).move_to(bar).align_to(bar, LEFT).shift(RIGHT * 0.25)
        name = T("notes.txt", 15, DIM).move_to(bar)
        self.add(self.frame_, bar, dots, name)

    @property
    def origin(self):
        return self.frame_.get_corner(UL) + RIGHT * 0.4 + DOWN * 0.75

    def word(self, s, bold=False, italic=False, size=38, color=FG):
        t = Text(s, font_size=size, color=color, font=FONT_TEXT, weight=BOLD if bold else NORMAL,
                 slant=ITALIC if italic else NORMAL)
        return t


def key(label, color=C_INV, size=22):
    return chip(label, color, size, fill=0.15)


def stack_bin(label, color, h=3.0, w=2.7):
    r = RoundedRectangle(width=w, height=h, corner_radius=0.12).set_fill(color, 0.05).set_stroke(color, 2.5)
    t = T(label, 20, color, weight=BOLD).next_to(r, UP, buff=0.12)
    g = VGroup(r, t)
    g.r = r
    return g


def slot(bin_, k):
    """Position of the k-th card (0 = bottom) in a stack bin."""
    return bin_.r.get_bottom() + UP * (0.45 + 0.72 * k)


# ═════════════════════════════════════════════════════════════════════
# Scene 1: Ctrl+Z
# ═════════════════════════════════════════════════════════════════════
class S1Hook(VoiceScene):
    def construct(self):
        ed = Editor(6.6, 3.4).move_to(LEFT * 2.6 + UP * 0.4)
        hello = ed.word("Hello")
        hello.move_to(ed.origin, aligned_edge=UL)
        bold = ed.word("Hello", bold=True).move_to(ed.origin, aligned_edge=UL)
        world = ed.word(" world").next_to(bold, RIGHT, buff=0.18).align_to(bold, DOWN)
        hist_h = T("what happened", 20, DIM).move_to(RIGHT * 4.4 + UP * 2.0)
        items = [mini_card("insert Hello", C_INS, 2.8), mini_card("bold Hello", C_BOLD, 2.8),
                 mini_card("insert world", C_INS, 2.8)]
        for k, it in enumerate(items):
            it.move_to(RIGHT * 4.4 + UP * (1.2 - 0.8 * k))

        with self.voice("s1_a") as v:
            self.play(FadeIn(ed, shift=UP * 0.2), run_time=0.8)
            self.play(FadeIn(hist_h))
            self.wait_until(v, 0.25)
            self.play(AddTextLetterByLetter(hello, run_time=0.8), FadeIn(items[0], shift=LEFT * 0.2))
            self.wait_until(v, 0.5)
            self.play(Transform(hello, bold), FadeIn(items[1], shift=LEFT * 0.2), run_time=0.6)
            self.wait_until(v, 0.75)
            self.play(AddTextLetterByLetter(world, run_time=0.8), FadeIn(items[2], shift=LEFT * 0.2))

        z = key("Ctrl+Z", C_HIST, 26).move_to(LEFT * 2.6 + DOWN * 2.3)
        plain = ed.word("Hello").move_to(ed.origin, aligned_edge=UL)
        with self.voice("s1_b") as v:
            self.play(FadeIn(z, scale=0.8))
            for k, f in enumerate([0.12, 0.45, 0.75]):
                self.wait_until(v, f)
                self.play(z.animate(rate_func=there_and_back, run_time=0.3).scale(0.85))
                it = items[2 - k]
                if k == 0:
                    self.play(FadeOut(world), FadeOut(it, shift=RIGHT * 0.4), run_time=0.5)
                elif k == 1:
                    self.play(Transform(hello, plain), FadeOut(it, shift=RIGHT * 0.4), run_time=0.5)
                else:
                    self.play(FadeOut(hello), FadeOut(it, shift=RIGHT * 0.4), run_time=0.5)

        with self.voice("s1_c") as v:
            call = C("doc.bold(range);", 30, C_BOLD).move_to(RIGHT * 3.8 + UP * 0.4)
            self.play(FadeOut(hist_h), FadeIn(call))
            self.wait_until(v, 0.15)
            gone = T("gone once it returns", 22, C_BAD).next_to(call, DOWN, buff=0.3)
            self.play(call.animate.set_opacity(0.15), FadeIn(gone), run_time=1.0)
            self.wait_until(v, 0.6)
            q = T("so what is the editor undoing?", 26, HILITE, weight=BOLD).to_edge(DOWN, buff=0.5)
            self.play(FadeIn(q, shift=UP * 0.1))

        with self.voice("s1_d") as v:
            self.wait_until(v, 0.08)
            wipe(self, 0.6)
            title = title_card("Command Pattern")
            sub = T("Turn the call into an object.", 28, DIM, t2c={"object.": C_CMD})
            title.add(sub).arrange(DOWN, buff=0.3)
            self.wait_until(v, 0.45)
            self.play(Write(title[0]), run_time=1.2)
            self.play(FadeIn(sub, shift=UP * 0.2))
        self.wait(0.8)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 2: The to-do card
# ═════════════════════════════════════════════════════════════════════
class S2Card(VoiceScene):
    def construct(self):
        front = todo_card(["insert “Hello”", "at the start"], tag="DO", w=4.8, h=2.8, size=30).move_to(UP * 0.4)
        back = todo_card(["delete those", "5 letters again"], color=C_HIST, tag="UNDO", w=4.8, h=2.8, size=30).move_to(UP * 0.4)
        with self.voice("s2_a") as v:
            hand = T("instead of doing it on the spot…", 24, DIM).to_edge(UP, buff=0.7)
            self.play(FadeIn(hand))
            self.wait_until(v, 0.4)
            self.play(FadeIn(front[0]), FadeIn(front[1]), FadeIn(front[3]), run_time=0.5)
            self.play(Write(front[2]), run_time=1.2)

        with self.voice("s2_b") as v:
            self.wait_until(v, 0.1)
            flip(self, front, back, 0.6)
            self.play(Indicate(back[2], color=C_HIST, scale_factor=1.05))

        with self.voice("s2_c") as v:
            self.play(FadeOut(hand), back.animate.scale(0.55).move_to(UP * 1.9), run_time=0.6)
            uses = [("wait in a tray", "a queue", C_INV), ("be filed", "a log", C_DOC),
                    ("picked up by anyone", "the invoker", C_INS), ("clipped together", "a macro", C_MAC)]
            cards = VGroup(*[box(a, "→ " + b, c, 3.0, 20, 18, mono=False) for a, b, c in uses])
            cards.arrange(RIGHT, buff=0.3).move_to(DOWN * 1.2)
            for k, f in enumerate([0.08, 0.35, 0.55, 0.78]):
                self.wait_until(v, f)
                mc = mini_card("card", C_CMD, 1.0, 14).move_to(back)
                self.play(FadeIn(cards[k], shift=UP * 0.2),
                          mc.animate.move_to(cards[k].get_top() + UP * 0.45), run_time=0.6)

        with self.voice("s2_d") as v:
            cap = T("A request that's written down can be\nstored, passed on, and reversed.", 30, FG, weight=BOLD,
                    line_spacing=1.1, t2c={"stored,": C_INV, "passed on,": C_INS, "reversed.": C_HIST})
            cap.to_edge(DOWN, buff=0.35)
            self.play(Write(cap), run_time=1.6)
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 3: The obvious way: every entry point calls the document
# ═════════════════════════════════════════════════════════════════════
CALL = "editor.document().bold(editor.selection())"


class S3Direct(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_NAIVE, 15).to_edge(LEFT, buff=0.3).shift(UP * 0.3)
        doc = box("Document", "the receiver", C_DOC, 2.4, 22).move_to(RIGHT * 5.6 + UP * 0.3)
        with self.voice("s3_a") as v:
            self.play(FadeIn(code), run_time=0.8)
            self.bring_to_back(code)
            self.wait_until(v, 0.5)
            self.play(FadeIn(doc, shift=LEFT * 0.2))

        rows = [(1, "button"), (5, "menu"), (10, "Ctrl+B")]
        with self.voice("s3_b") as v:
            for k, (ln, name) in enumerate(rows):
                self.wait_until(v, 0.05 + 0.3 * k)
                b = tok_box(code, ln, CALL, C_BOLD)
                a = arrow([code.bg.get_right()[0], b.get_center()[1], 0], doc.get_left(), C_INV, 2.5, buff=0.08)
                self.play(FadeIn(b), GrowArrow(a), run_time=0.6)

        with self.voice("s3_c") as v:
            z = code.line_box(11, color=C_BAD, opacity=0.25)
            self.play(FadeIn(z))
            w = T("undo… what?", 26, C_BAD, weight=BOLD).next_to(code, DOWN, buff=0.35).align_to(code, LEFT)
            self.play(FadeIn(w))
            self.wait_until(v, 0.55)
            nf = T("nothing was written down", 22, DIM).next_to(w, RIGHT, buff=0.5)
            self.play(FadeIn(nf))

        with self.voice("s3_d") as v:
            ok = VGroup(check(28), T("it works", 22, OK)).arrange(RIGHT, buff=0.12)
            ok.move_to(RIGHT * 5.6 + DOWN * 1.4)
            self.play(FadeIn(ok))
            self.wait_until(v, 0.45)
            three = T("same call,\nthree places", 22, C_BOLD, line_spacing=1.0).next_to(ok, DOWN, buff=0.3)
            self.play(FadeIn(three))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 4: Why it breaks
# ═════════════════════════════════════════════════════════════════════
class S4Breaks(VoiceScene):
    def construct(self):
        ed = Editor(5.6, 2.6).move_to(LEFT * 3.4 + UP * 1.4)
        it = ed.word("Hello", italic=True).move_to(ed.origin, aligned_edge=UL)
        bd = ed.word("Hello", bold=True).move_to(ed.origin, aligned_edge=UL)
        with self.voice("s4_a") as v:
            self.play(FadeIn(ed), FadeIn(it))
            lab = T("it was italic", 18, DIM).next_to(it, DOWN, buff=0.2).align_to(it, LEFT)
            self.play(FadeIn(lab))
            self.wait_until(v, 0.3)
            click = key("click: bold", C_INV).move_to(RIGHT * 2.8 + UP * 1.4)
            a = arrow(click.get_left(), ed.get_right(), C_INV, 3)
            self.play(FadeIn(click), GrowArrow(a))
            self.play(Transform(it, bd), FadeOut(lab), run_time=0.5)
            self.wait_until(v, 0.6)
            self.play(FadeOut(a), click.animate.set_opacity(0.25), run_time=0.8)
            before = T("how did it look before? forgotten", 22, C_BAD).next_to(ed, DOWN, buff=0.3)
            self.play(FadeIn(before))

        feats = ["redo", "repeat last action", "record a macro", "run it later"]
        with self.voice("s4_b") as v:
            fs = VGroup(*[VGroup(cross(26), T(f, 22, FG)).arrange(RIGHT, buff=0.15) for f in feats])
            fs.arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to(RIGHT * 3.6 + DOWN * 1.0)
            for k, f in enumerate([0.05, 0.15, 0.3, 0.45]):
                self.wait_until(v, f)
                self.play(FadeIn(fs[k], shift=LEFT * 0.2), run_time=0.4)
            self.wait_until(v, 0.7)
            data = T("they need the action as data", 24, HILITE, weight=BOLD).to_edge(DOWN, buff=0.4)
            self.play(FadeIn(data))

        with self.voice("s4_c") as v:
            wipe(self, 0.5)
            doc = box("Document", "", C_DOC, 2.6, 24).move_to(RIGHT * 3.6)
            invs = VGroup(*[box(n, "", C_INV, 2.6, 20, mono=False) for n in ("Button", "Menu item", "Shortcut")])
            invs.arrange(DOWN, buff=0.55).move_to(LEFT * 3.4)
            links = VGroup(*[Line(i.get_right(), doc.get_left()).set_stroke(C_BAD, 6) for i in invs])
            copies = VGroup(*[T("copy", 16, C_BAD).next_to(i, LEFT, buff=0.2) for i in invs])
            self.play(FadeIn(invs), FadeIn(doc))
            self.play(LaggedStart(*[Create(l) for l in links], lag_ratio=0.2), run_time=0.9)
            self.wait_until(v, 0.35)
            self.play(LaggedStart(*[FadeIn(c) for c in copies], lag_ratio=0.3))
            self.wait_until(v, 0.7)
            weld = T("welded to the document", 24, C_BAD, weight=BOLD).to_edge(DOWN, buff=1.0)
            self.play(FadeIn(weld))

        with self.voice("s4_d") as v:
            wipe(self, 0.4)
            cap = T("A call you didn't keep\nis a call you can't undo.", 40, FG, weight=BOLD, line_spacing=1.15,
                    t2c={"keep": C_CMD, "undo.": C_HIST})
            self.play(Write(cap), run_time=1.6)
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 5: Turn the call into an object
# ═════════════════════════════════════════════════════════════════════
class S5Insight(VoiceScene):
    def construct(self):
        card = todo_card(["insert “Hello”", "at the start"], tag="DO", w=3.2, h=1.9, size=20).move_to(LEFT * 4.4 + UP * 1.4)
        code = CodeBlock(CODE_COMMAND, 24).move_to(RIGHT * 0.2 + UP * 1.4)
        with self.voice("s5_a") as v:
            self.play(FadeIn(card, shift=UP * 0.2))
            self.wait_until(v, 0.3)
            self.play(TransformFromCopy(card[0], code.bg), FadeIn(code.text), run_time=1.0)
            self.bring_to_back(code)
            self.wait_until(v, 0.6)
            e = tok_box(code, 1, "execute()", C_DOC)
            u = tok_box(code, 2, "undo()", C_HIST)
            le = T("front: do it", 20, C_DOC).next_to(code, RIGHT, buff=0.3).align_to(code, UP).shift(DOWN * 0.45)
            lu = T("back: take it back", 20, C_HIST).next_to(le, DOWN, buff=0.18).align_to(le, LEFT)
            self.play(FadeIn(e), FadeIn(le))
            self.wait_until(v, 0.82)
            self.play(FadeIn(u), FadeIn(lu))

        rec = box("Document", "receiver: does the work", C_DOC, 2.9, 22).move_to(RIGHT * 4.9 + DOWN * 1.6)
        cmd = box("MakeBold", "command: receiver + args", C_CMD, 2.9, 22).move_to(DOWN * 1.6)
        inv = box("Button", "invoker: calls execute()", C_INV, 2.9, 22).move_to(LEFT * 4.9 + DOWN * 1.6)
        cli = box("client", "creates the command", GREY_A, 2.9, 22, mono=False).move_to(LEFT * 4.9 + UP * 1.0)
        with self.voice("s5_b") as v:
            self.play(FadeOut(card), FadeOut(le), FadeOut(lu), VGroup(code, e, u).animate.scale(0.75).move_to(RIGHT * 4.6 + UP * 1.9),
                      run_time=0.7)
            self.wait_until(v, 0.4)
            self.play(FadeIn(rec, shift=UP * 0.2))

        with self.voice("s5_c") as v:
            self.play(FadeIn(cmd, shift=UP * 0.2))
            a1 = arrow(cmd.get_right(), rec.get_left(), C_CMD, 3)
            l1 = C("doc.bold(range)", 13, DIM).next_to(a1, UP, buff=0.08)
            self.wait_until(v, 0.4)
            self.play(GrowArrow(a1), FadeIn(l1))

        with self.voice("s5_d") as v:
            self.play(FadeIn(inv, shift=UP * 0.2))
            a2 = arrow(inv.get_right(), cmd.get_left(), C_INV, 3)
            l2 = C("execute()", 13, DIM).next_to(a2, UP, buff=0.08)
            self.wait_until(v, 0.5)
            self.play(GrowArrow(a2), FadeIn(l2))

        with self.voice("s5_e") as v:
            self.play(FadeIn(cli, shift=DOWN * 0.2))
            a3 = arrow(cli.get_right(), cmd.get_top(), GREY_A, 3)
            l3 = T("new MakeBold(…)", 15, DIM).next_to(a3.get_center(), UR, buff=0.05)
            a4 = arrow(cli.get_bottom(), inv.get_top(), GREY_A, 3)
            l4 = T("hands it over", 15, DIM).next_to(a4, LEFT, buff=0.1)
            self.play(GrowArrow(a3), FadeIn(l3), GrowArrow(a4), FadeIn(l4))
            self.wait_until(v, 0.55)
            dl = DashedLine(inv.get_bottom() + DOWN * 0.1, rec.get_bottom() + DOWN * 0.1).set_stroke(C_BAD, 2)
            dl = ArcBetweenPoints(inv.get_bottom() + DOWN * 0.1, rec.get_bottom() + DOWN * 0.1, angle=PI / 6)
            dl = DashedVMobject(dl.set_stroke(C_BAD, 2.5), num_dashes=40)
            x = cross(26).move_to(dl.get_center() + DOWN * 0.05)
            nk = T("don't know each other", 20, C_BAD).next_to(x, DOWN, buff=0.08)
            self.play(Create(dl), FadeIn(x), FadeIn(nk))

        with self.voice("s5_f") as v:
            cp = T("Turn the call into an object.", 40, FG, weight=BOLD, t2c={"object.": C_CMD})
            cp.move_to(RIGHT * 1.6 + UP * 2.6)
            self.play(FadeOut(VGroup(code, e, u)), run_time=0.4)
            self.play(Write(cp), run_time=1.3)
        self.wait(0.8)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 6: Building the commands
# ═════════════════════════════════════════════════════════════════════
class S6Commands(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_INSERT, 15).to_edge(LEFT, buff=0.35)
        ed = Editor(3.6, 2.0).move_to(RIGHT * 5.0 + UP * 1.6)
        word = ed.word("Hello", size=30).move_to(ed.origin + DOWN * 0.1, aligned_edge=UL)
        with self.voice("s6_a") as v:
            self.play(FadeIn(code), FadeIn(ed), run_time=0.8)
            self.bring_to_back(code)
            self.wait_until(v, 0.25)
            self.play(FadeIn(code.line_box(1, color=C_DOC, opacity=0.2)))
            self.play(FadeIn(code.line_box(2, color=C_INS, opacity=0.2, j=3)))
            self.wait_until(v, 0.7)
            lab = VGroup(T("receiver", 20, C_DOC, weight=BOLD), T("+ arguments", 20, C_INS, weight=BOLD))
            lab.arrange(DOWN, aligned_edge=LEFT, buff=0.1).move_to(RIGHT * 5.0 + DOWN * 0.2)
            self.play(FadeIn(lab))

        with self.voice("s6_b") as v:
            self.play(FadeIn(code.line_box(11, color=C_DOC, opacity=0.25)))
            self.play(AddTextLetterByLetter(word, run_time=0.7))
            self.wait_until(v, 0.5)
            self.play(FadeIn(code.line_box(12, color=C_HIST, opacity=0.25)))
            self.play(FadeOut(word, shift=LEFT * 0.2), run_time=0.6)
            same = T("same spot, same length", 18, C_HIST).next_to(lab, DOWN, buff=0.3)
            self.play(FadeIn(same))

        bold = CodeBlock(CODE_BOLD, 15).to_edge(UP, buff=0.4)
        ed2 = Editor(4.4, 2.0).move_to(LEFT * 3.4 + DOWN * 2.0)
        it = ed2.word("Hello", italic=True, size=32).move_to(ed2.origin + DOWN * 0.1, aligned_edge=UL)
        bd = ed2.word("Hello", bold=True, size=32).move_to(ed2.origin + DOWN * 0.1, aligned_edge=UL)
        it2 = ed2.word("Hello", italic=True, size=32).move_to(ed2.origin + DOWN * 0.1, aligned_edge=UL)
        with self.voice("s6_c") as v:
            wipe(self, 0.5)
            self.play(FadeIn(bold), FadeIn(ed2), FadeIn(it), run_time=0.8)
            self.bring_to_back(bold)
            self.wait_until(v, 0.65)
            self.play(FadeIn(bold.line_box(3, color=C_HIST, opacity=0.22)))

        with self.voice("s6_d") as v:
            mem = RoundedRectangle(width=2.0, height=0.9, corner_radius=0.1).set_stroke(C_HIST, 2.5).move_to(RIGHT * 3.6 + DOWN * 2.0)
            ml = C("before", 18, C_HIST).next_to(mem, UP, buff=0.1)
            self.play(FadeIn(tok_box(bold, 7, "before = doc.styleAt(range);", C_HIST)), Create(mem), FadeIn(ml))
            st = chip("italic", C_HIST, 20, mono=False).next_to(it, DOWN, buff=0.15).align_to(it, LEFT)
            self.play(FadeIn(st, scale=0.8))
            self.play(st.animate.move_to(mem), run_time=0.8)
            self.wait_until(v, 0.3)
            self.play(FadeIn(tok_box(bold, 7, "doc.bold(range);", C_BOLD)), Transform(it, bd), run_time=0.6)
            self.wait_until(v, 0.55)
            self.play(FadeIn(bold.line_box(8, color=C_HIST, opacity=0.25)))
            self.play(st.copy().animate.move_to(it).set_opacity(0), Transform(it, it2), run_time=0.8)
            back = T("italic again", 18, C_HIST).next_to(ed2, DOWN, buff=0.15)
            self.play(FadeIn(back))

        with self.voice("s6_e") as v:
            wipe(self, 0.5)
            cards = VGroup(mini_card("InsertText", C_INS, 3.0, 22), mini_card("MakeBold", C_BOLD, 3.0, 22))
            cards.arrange(RIGHT, buff=0.8).move_to(UP * 0.6)
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in cards], lag_ratio=0.3))
            tags = T("small · one thing · testable on its own", 28, OK, weight=BOLD).next_to(cards, DOWN, buff=0.6)
            self.play(FadeIn(tags))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 7: The invoker and the history
# ═════════════════════════════════════════════════════════════════════
class S7History(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_HISTORY, 14).to_edge(LEFT, buff=0.3)
        done = stack_bin("done", C_HIST, 2.6, 2.5).move_to(RIGHT * 2.4 + DOWN * 1.6)
        undone = stack_bin("undone", C_HIST, 2.6, 2.5).move_to(RIGHT * 5.4 + DOWN * 1.6)
        ed = Editor(5.4, 1.7).move_to(RIGHT * 3.9 + UP * 2.4)
        o = ed.origin + DOWN * 0.05 + LEFT * 0.0
        hello = ed.word("Hello", size=30).move_to(o, aligned_edge=UL)
        hb = ed.word("Hello", bold=True, size=30).move_to(o, aligned_edge=UL)
        hp = ed.word("Hello", size=30).move_to(o, aligned_edge=UL)
        hb2 = ed.word("Hello", bold=True, size=30).move_to(o, aligned_edge=UL)
        ins = mini_card("InsertText", C_INS)
        mb = mini_card("MakeBold", C_BOLD)

        with self.voice("s7_a") as v:
            self.play(FadeIn(code), run_time=0.8)
            self.bring_to_back(code)
            self.wait_until(v, 0.4)
            self.play(FadeIn(code.line_box(1, color=C_HIST, opacity=0.2, j=2)), FadeIn(done), FadeIn(undone), FadeIn(ed))

        with self.voice("s7_b") as v:
            self.play(FadeIn(code.line_box(4, color=C_DOC, opacity=0.15, j=8)))
            self.wait_until(v, 0.45)
            ins.move_to(done.r.get_top() + UP * 0.5)
            self.play(FadeIn(ins), run_time=0.3)
            self.play(ins.animate.move_to(slot(done, 0)), AddTextLetterByLetter(hello, run_time=0.6))
            mb.move_to(done.r.get_top() + UP * 0.5)
            self.play(FadeIn(mb), run_time=0.3)
            self.play(mb.animate.move_to(slot(done, 1)), Transform(hello, hb), run_time=0.6)

        with self.voice("s7_c") as v:
            ub = code.line_box(10, color=C_HIST, opacity=0.15, j=15)
            self.play(FadeIn(ub))
            self.wait_until(v, 0.3)
            self.play(mb.animate.move_to(slot(undone, 0)), Transform(hello, hp), run_time=0.9)

        with self.voice("s7_d") as v:
            rb = code.line_box(17, color=C_DOC, opacity=0.15, j=22)
            self.play(FadeIn(rb))
            self.wait_until(v, 0.3)
            self.play(mb.animate.move_to(slot(done, 1)), Transform(hello, hb2), run_time=0.9)

        with self.voice("s7_e") as v:
            self.play(mb.animate.move_to(slot(undone, 0)), Transform(hello, ed.word("Hello", size=30).move_to(o, aligned_edge=UL)),
                      run_time=0.7)
            self.wait_until(v, 0.25)
            nw = mini_card("InsertText", C_INS).move_to(done.r.get_top() + UP * 0.5)
            world = ed.word(" world", size=30).next_to(hello, RIGHT, buff=0.15).align_to(hello, DOWN)
            self.play(FadeIn(nw), FadeIn(tok_box(code, 7, "undone.clear();", C_BAD)), run_time=0.4)
            self.play(nw.animate.move_to(slot(done, 1)), AddTextLetterByLetter(world, run_time=0.6))
            self.play(FadeOut(mb, shift=DOWN * 0.3), run_time=0.6)
            gone = T("redo cleared", 18, C_BAD).next_to(undone.r, DOWN, buff=0.15)
            self.play(FadeIn(gone))

        wcode = CodeBlock(CODE_WIRING, 14).to_edge(UP, buff=0.5)
        with self.voice("s7_f") as v:
            wipe(self, 0.5)
            self.play(FadeIn(wcode), run_time=0.7)
            self.bring_to_back(wcode)
            invs = VGroup(*[box(n, "", C_INV, 2.4, 20, mono=False) for n in ("Button", "Menu item", "Ctrl+B")])
            invs.arrange(DOWN, buff=0.35).move_to(LEFT * 4.6 + DOWN * 1.7)
            hist = box("history.run(…)", "", C_HIST, 3.0, 20).move_to(LEFT * 0.4 + DOWN * 1.7)
            doc = box("Document", "", C_DOC, 2.4, 20).move_to(RIGHT * 4.6 + DOWN * 1.7)
            self.wait_until(v, 0.2)
            for k in range(3):
                self.play(FadeIn(wcode.line_box(k, color=C_INV, opacity=0.15)), run_time=0.3)
            self.play(FadeIn(invs), FadeIn(hist))
            self.play(LaggedStart(*[GrowArrow(arrow(i.get_right(), hist.get_left(), C_INV, 2.5)) for i in invs], lag_ratio=0.2))
            self.wait_until(v, 0.75)
            self.play(FadeIn(wcode.line_box(3, color=C_HIST, opacity=0.2, j=4)))

        with self.voice("s7_g") as v:
            self.play(FadeIn(doc))
            a = arrow(hist.get_right(), doc.get_left(), C_CMD, 3)
            al = T("commands do the calling", 16, DIM).next_to(a, UP, buff=0.08)
            self.play(GrowArrow(a), FadeIn(al))
            self.wait_until(v, 0.5)
            nk = T("no invoker knows the document", 22, OK).to_edge(DOWN, buff=0.3)
            self.play(FadeIn(nk))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 8: Macros, queues and logs
# ═════════════════════════════════════════════════════════════════════
class S8Macro(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_MACRO, 16).to_edge(UP, buff=0.4)
        steps = VGroup(mini_card("InsertText", C_INS, 2.6), mini_card("MakeBold", C_BOLD, 2.6), mini_card("Center", FG, 2.6))
        steps.arrange(RIGHT, buff=0.5).move_to(DOWN * 1.2)
        with self.voice("s8_a") as v:
            self.play(FadeIn(code), run_time=0.8)
            self.bring_to_back(code)
            self.wait_until(v, 0.4)
            self.play(LaggedStart(*[FadeIn(s, shift=UP * 0.2) for s in steps], lag_ratio=0.2))
            frame = SurroundingRectangle(steps, buff=0.3, corner_radius=0.15).set_stroke(C_MAC, 3).set_fill(C_MAC, 0.08)
            ml = C("Macro: a command made of commands", 20, C_MAC, weight=BOLD).next_to(frame, UP, buff=0.12)
            self.play(Create(frame), FadeIn(ml), FadeIn(code.line_box(1, color=C_MAC, opacity=0.2)))

        with self.voice("s8_b") as v:
            self.play(FadeIn(code.line_box(5, color=C_DOC, opacity=0.22)))
            nums = VGroup()
            for k, f in enumerate([0.45, 0.62, 0.8]):
                self.wait_until(v, f)
                n = T(str(k + 1), 22, C_DOC, weight=BOLD).next_to(steps[k], DOWN, buff=0.45)
                nums.add(n)
                self.play(Indicate(steps[k], color=C_DOC, scale_factor=1.08), FadeIn(n), run_time=0.5)
            ex = C("execute()", 18, C_DOC).next_to(nums, LEFT, buff=0.6)
            self.play(FadeIn(ex))

        with self.voice("s8_c") as v:
            self.play(FadeIn(code.line_box(6, color=C_HIST, opacity=0.22)))
            un = VGroup()
            for k, f in enumerate([0.25, 0.42, 0.58]):
                self.wait_until(v, f)
                i = 2 - k
                n = T(str(k + 1), 22, C_HIST, weight=BOLD).next_to(nums[i], DOWN, buff=0.2)
                un.add(n)
                self.play(Indicate(steps[i], color=C_HIST, scale_factor=1.08), FadeIn(n), run_time=0.5)
            ux = C("undo()", 18, C_HIST).next_to(un, LEFT, buff=0.6).align_to(ex, RIGHT)
            self.play(FadeIn(ux))
            last = T("last done, first undone", 20, C_HIST).next_to(frame, RIGHT, buff=0.3)
            if last.get_right()[0] > 7.0:
                last.next_to(un, DOWN, buff=0.25)
            self.play(FadeIn(last))

        with self.voice("s8_d") as v:
            wipe(self, 0.5)
            card = mini_card("MakeBold", C_BOLD, 2.6, 22).move_to(UP * 1.6)
            self.play(FadeIn(card))
            uses = [("queue", "run it later", C_INV), ("log", "replay after a crash", C_DOC),
                    ("send", "to another machine", C_INS)]
            bs = VGroup(*[box(a, b, c, 3.4, 26, 18, mono=False) for a, b, c in uses]).arrange(RIGHT, buff=0.5)
            bs.move_to(DOWN * 1.2)
            for k, f in enumerate([0.15, 0.45, 0.75]):
                self.wait_until(v, f)
                cp = card.copy()
                self.play(FadeIn(bs[k], shift=UP * 0.2), cp.animate.scale(0.6).next_to(bs[k], UP, buff=0.15), run_time=0.6)
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 9: A job queue
# ═════════════════════════════════════════════════════════════════════
class S9Jobs(VoiceScene):
    def construct(self):
        web = box("POST /orders", "web request", C_INV, 2.8, 20).move_to(LEFT * 4.9 + UP * 1.2)
        q = stack_bin("job queue", C_CMD, 2.4, 2.8).move_to(LEFT * 0.4 + DOWN * 0.4)
        w1 = box("worker 1", "", C_DOC, 2.2, 20, mono=False).move_to(RIGHT * 4.6 + UP * 1.0)
        w2 = box("worker 2", "", C_DOC, 2.2, 20, mono=False).move_to(RIGHT * 4.6 + DOWN * 1.4)
        with self.voice("s9_a") as v:
            head = T("A realistic example: a background job queue", 28, FG, weight=BOLD).to_edge(UP, buff=0.5)
            self.play(FadeIn(head))
            self.wait_until(v, 0.5)
            self.play(FadeIn(web, shift=RIGHT * 0.2))
            inv = T("email the invoice", 18, DIM).next_to(web, DOWN, buff=0.15)
            self.play(FadeIn(inv))

        job = mini_card("SendInvoiceEmail", C_CMD, 2.6, 16)
        with self.voice("s9_b") as v:
            self.play(FadeIn(q))
            self.wait_until(v, 0.3)
            job.next_to(web, RIGHT, buff=0.3)
            self.play(FadeIn(job, scale=0.8))
            self.play(job.animate.move_to(slot(q, 0)), run_time=0.8)
            self.wait_until(v, 0.75)
            ret = chip("returns at once", OK, 18, mono=False).next_to(inv, DOWN, buff=0.25)
            self.play(FadeIn(ret, shift=LEFT * 0.1))

        with self.voice("s9_c") as v:
            self.play(FadeIn(w1), FadeIn(w2))
            self.play(job.animate.next_to(w1, LEFT, buff=0.2), run_time=0.7)
            self.wait_until(v, 0.35)
            fail = VGroup(cross(24), T("mail server down", 16, C_BAD)).arrange(RIGHT, buff=0.08).next_to(w1, DOWN, buff=0.12)
            self.play(FadeIn(fail))
            self.play(job.animate.move_to(slot(q, 0)), run_time=0.7)
            rt = T("retry later", 16, C_CMD).next_to(q.r, DOWN, buff=0.12)
            self.play(FadeIn(rt))
            self.wait_until(v, 0.8)
            self.play(job.animate.next_to(w2, LEFT, buff=0.2), run_time=0.6)
            ok = VGroup(check(24), T("sent", 16, OK)).arrange(RIGHT, buff=0.08).next_to(w2, DOWN, buff=0.12)
            self.play(FadeIn(ok))

        code = CodeBlock(CODE_JOB, 13).to_edge(UP, buff=0.4)
        ex = CodeBlock(CODE_EXECUTOR, 13).next_to(code, DOWN, buff=0.4)
        with self.voice("s9_d") as v:
            wipe(self, 0.5)
            self.play(FadeIn(code), run_time=0.8)
            self.bring_to_back(code)
            self.wait_until(v, 0.25)
            self.play(FadeIn(tok_box(code, 4, "String invoiceId", C_CMD)))
            jl = T("just an id, not the invoice", 22, C_CMD, weight=BOLD).next_to(code, DOWN, buff=0.25)
            self.play(FadeIn(jl))
            self.wait_until(v, 0.6)
            self.play(FadeIn(code.line_box(10, color=C_INV, opacity=0.18)))

        with self.voice("s9_e") as v:
            self.play(FadeOut(jl), FadeIn(ex, shift=UP * 0.1), run_time=0.6)
            self.bring_to_back(ex)
            self.wait_until(v, 0.45)
            self.play(FadeIn(tok_box(ex, 1, "() -> mailer.send(invoice)", C_CMD)))
            rl = T("a Runnable is a command", 22, C_CMD, weight=BOLD).next_to(ex, DOWN, buff=0.25)
            self.play(FadeIn(rl))

        with self.voice("s9_f") as v:
            wipe(self, 0.5)
            a = VGroup(cross(32), T("undo? you can't unsend an email", 28, FG)).arrange(RIGHT, buff=0.2)
            b = VGroup(check(32), T("compensate: send a correction", 28, FG)).arrange(RIGHT, buff=0.2)
            VGroup(a, b).arrange(DOWN, aligned_edge=LEFT, buff=0.5).move_to(UP * 0.4)
            self.play(FadeIn(a))
            self.wait_until(v, 0.5)
            self.play(FadeIn(b))

        with self.voice("s9_g") as v:
            log = VGroup(*[C(t, 18, DIM) for t in ("10:02  SendInvoiceEmail(INV-2041)", "10:02  ResizeImage(img-88)",
                                                    "10:03  SendInvoiceEmail(INV-2042)")])
            log.arrange(DOWN, aligned_edge=LEFT, buff=0.12)
            pnl = SurroundingRectangle(log, buff=0.25, corner_radius=0.12).set_fill(CODE_BG, 1).set_stroke(CODE_STROKE, 2)
            g = VGroup(pnl, log).move_to(DOWN * 2.2)
            self.play(FadeIn(pnl), LaggedStart(*[FadeIn(l) for l in log], lag_ratio=0.3), run_time=1.0)
            rec = T("the queue is a record", 20, C_DOC).next_to(g, RIGHT, buff=0.3)
            self.play(FadeIn(rec))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 10: Command vs Strategy
# ═════════════════════════════════════════════════════════════════════
class S10VsStrategy(VoiceScene):
    def construct(self):
        div = DashedLine(UP * 2.4, DOWN * 3.4).set_stroke(DIM, 2)
        hl = T("Strategy: how", 30, C_INS, weight=BOLD).move_to(LEFT * 3.6 + UP * 3.2)
        hr = T("Command: what, and when", 30, C_CMD, weight=BOLD).move_to(RIGHT * 3.6 + UP * 3.2)
        with self.voice("s10_a") as v:
            self.play(FadeIn(hl), FadeIn(hr), Create(div))
            self.wait_until(v, 0.5)
            both = T("both: behavior behind an interface", 22, DIM).move_to(UP * 2.65)
            self.play(FadeIn(both))

        with self.voice("s10_b") as v:
            ctx = box("orders.sort(…)", "the context", C_INV, 3.2, 20).move_to(LEFT * 3.6 + UP * 1.0)
            cmp_ = box("byTotal", "Comparator", C_INS, 2.6, 20).move_to(LEFT * 3.6 + DOWN * 1.6)
            self.play(FadeOut(both), FadeIn(ctx), FadeIn(cmp_))
            calls = VGroup(*[arrow(ctx.get_bottom() + RIGHT * (k - 2) * 0.35, cmp_.get_top() + RIGHT * (k - 2) * 0.35,
                                   C_INS, 2, buff=0.05, tip=0.12) for k in range(5)])
            cl = C("compare() × many", 16, C_INS).next_to(calls, RIGHT, buff=0.2)
            self.wait_until(v, 0.3)
            self.play(LaggedStart(*[GrowArrow(c) for c in calls], lag_ratio=0.2), FadeIn(cl), run_time=1.0)
            self.wait_until(v, 0.65)
            sw = T("swap it: a different algorithm", 18, C_INS).next_to(cmp_, DOWN, buff=0.2)
            self.play(FadeIn(sw))

        with self.voice("s10_c") as v:
            c = mini_card("MakeBold(doc, range)", C_CMD, 3.4, 16).move_to(RIGHT * 3.6 + UP * 1.4)
            now = T("packed up now", 16, DIM).next_to(c, UP, buff=0.1)
            self.play(FadeIn(c), FadeIn(now))
            tl = Arrow(RIGHT * 1.2 + DOWN * 0.3, RIGHT * 6.4 + DOWN * 0.3, buff=0, stroke_width=3, color=GREY_B, tip_length=0.18)
            tlab = T("time", 14, DIM).next_to(tl, DOWN, buff=0.05).align_to(tl, RIGHT)
            self.wait_until(v, 0.35)
            self.play(GrowArrow(tl), FadeIn(tlab))
            c2 = c.copy()
            self.play(c2.animate.move_to(RIGHT * 4.8 + DOWN * 1.3), run_time=0.7)
            run = T("run later, once", 16, C_DOC).next_to(c2, DOWN, buff=0.1)
            self.play(FadeIn(run))
            self.wait_until(v, 0.8)
            und = T("maybe undone", 16, C_HIST).next_to(run, DOWN, buff=0.1)
            self.play(FadeIn(und))

        with self.voice("s10_d") as v:
            wipe(self, 0.5)
            outer = RoundedRectangle(width=5.2, height=2.4, corner_radius=0.15).set_fill(C_CMD, 0.08).set_stroke(C_CMD, 3)
            ol = C("ExportReport  (a command)", 20, C_CMD, weight=BOLD).next_to(outer.get_top(), DOWN, buff=0.2)
            inner = mini_card("CsvFormat  (a strategy)", C_INS, 3.8, 16).move_to(outer).shift(DOWN * 0.3)
            self.play(FadeIn(outer), FadeIn(ol))
            self.wait_until(v, 0.3)
            self.play(FadeIn(inner, scale=0.8))
            self.wait_until(v, 0.6)
            t = T("the request · one of its tools", 22, DIM).next_to(outer, DOWN, buff=0.3)
            self.play(FadeIn(t))

        with self.voice("s10_e") as v:
            wipe(self, 0.4)
            cp = VGroup(T("Strategy is how.", 42, FG, weight=BOLD, t2c={"how.": C_INS}),
                        T("Command is what, and when.", 42, FG, weight=BOLD, t2c={"what, and when.": C_CMD}))
            cp.arrange(DOWN, buff=0.35)
            self.play(Write(cp[0]), run_time=0.8)
            self.play(Write(cp[1]), run_time=1.0)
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
            items = ["you need undo and redo", "actions are queued, scheduled, or retried",
                     "you want a log to audit or replay", "many entry points trigger the same actions"]
            rows = VGroup(*[VGroup(check(30), T(t, 26, FG)).arrange(RIGHT, buff=0.25) for t in items])
            rows.arrange(DOWN, aligned_edge=LEFT, buff=0.4).next_to(head, DOWN, buff=0.45).align_to(head, LEFT)
            for k, f in enumerate([0.05, 0.25, 0.5, 0.72]):
                self.wait_until(v, f)
                self.play(FadeIn(rows[k], shift=RIGHT * 0.2), run_time=0.5)

        with self.voice("s11_b") as v:
            wipe(self, 0.5)
            head = T("Skip it when…", 34, DIM, weight=BOLD).to_edge(UP, buff=0.6).to_edge(LEFT, buff=0.8)
            self.play(FadeIn(head))
            items = [("a one-off call with none of those needs", "just call the method"),
                     ("it's tiny", "a lambda is already a tiny command"),
                     ("history grows forever", "cap its size")]
            rows = VGroup(*[VGroup(cross(30, DIM), T(a, 24, FG), T("→ " + b, 22, C_CMD)).arrange(RIGHT, buff=0.25)
                            for a, b in items]).arrange(DOWN, aligned_edge=LEFT, buff=0.45)
            rows.next_to(head, DOWN, buff=0.5).align_to(head, LEFT)
            for k, f in enumerate([0.05, 0.4, 0.62]):
                self.wait_until(v, f)
                self.play(FadeIn(rows[k], shift=RIGHT * 0.2), run_time=0.5)

        with self.voice("s11_c") as v:
            wipe(self, 0.5)
            steps = [("direct calls: done and forgotten", C_BAD), ("a Command with execute() and undo()", C_CMD),
                     ("invokers only call execute()", C_INV), ("a history of objects", C_HIST),
                     ("undo · redo · macros · queues", C_DOC)]
            col = VGroup(*[chip(t, c, 24, mono=False, fill=0.12) for t, c in steps]).arrange(DOWN, buff=0.38)
            col.move_to(UP * 0.1)
            ars = VGroup(*[arrow(a.get_bottom(), b.get_top(), GREY_B, 2.5, buff=0.04, tip=0.14) for a, b in zip(col[:-1], col[1:])])
            self.play(FadeIn(col[0]))
            self.play(FadeIn(cross(30).next_to(col[0], RIGHT, buff=0.2)))
            for k, f in enumerate([0.25, 0.45, 0.65, 0.82]):
                self.wait_until(v, f)
                self.play(GrowArrow(ars[k]), FadeIn(col[k + 1], shift=DOWN * 0.1), run_time=0.5)

        with self.voice("s11_d") as v:
            wipe(self, 0.5)
            card = todo_card(["insert “Hello”", "at the start"], tag="DO", w=3.2, h=1.9, size=20).move_to(UP * 1.3)
            cp = T("Turn the call into an object.", 46, FG, weight=BOLD, t2c={"object.": C_CMD}).move_to(DOWN * 1.4)
            self.play(FadeIn(card), Write(cp), run_time=1.1)
        self.wait(1.5)
        self.clear_all()


SCENES = ["S1Hook", "S2Card", "S3Direct", "S4Breaks", "S5Insight", "S6Commands", "S7History", "S8Macro", "S9Jobs",
          "S10VsStrategy", "S11Recap"]
