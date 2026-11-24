"""Chain of Responsibility Pattern: narrated explainer (ManimCE + qwen-tts voiceover).

Render one scene:   LESSON=chain-of-responsibility-pattern .venv/bin/manim -ql --disable_caching \
                        --media_dir media/chain-of-responsibility-pattern \
                        lessons/chain-of-responsibility-pattern/video.py S1Hook
Render everything:  LESSON=chain-of-responsibility-pattern ./render.sh [l|m|h|k]
Code strings are byte-identical copies of lessons/chain-of-responsibility-pattern/outline.md.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # repo root: components.py, lesson.py
from components import *

# ═════════════════════════════════════════════════════════════════════
# Lesson palette (outline.md): one color per handler / role, everywhere
# ═════════════════════════════════════════════════════════════════════
C_REQ = HILITE          # the request (expense card, ticket, HTTP request)
C_LEAD = "#58C4DD"      # TeamLead / front desk
C_MGR = "#83C167"       # Manager / specialist
C_DIR = "#F4B400"       # Director / engineer
C_CFO = "#9A72AC"       # Cfo (the last link)
C_SEND = "#9CC3FF"      # sender / client, TravelDesk
C_FRAUD = "#F28FAD"     # FraudCheck
C_BAD = WARN            # the naive ladder, failures

# ═════════════════════════════════════════════════════════════════════
# Code (copied byte-for-byte from outline.md)
# ═════════════════════════════════════════════════════════════════════
CODE_NAIVE = '''class ExpenseService {
    void approve(Expense e) {
        if (e.amount() <= 1_000) {
            teamLead.approve(e);
        } else if (e.amount() <= 5_000) {
            manager.approve(e);
        } else if (e.amount() <= 25_000) {
            director.approve(e);
        } else {
            throw new IllegalStateException("nobody can approve " + e);
        }
    }
}'''

CODE_NAIVE_GROWN = '''void approve(Expense e) {
    if (fraudCheck.looksSuspicious(e)) {
        fraudTeam.review(e);
    } else if (e.isTravel() && e.amount() <= 2_000) {
        travelDesk.approve(e);
    } else if (e.amount() <= 1_000) {
        teamLead.approve(e);
    } else if (e.amount() <= 5_000 && !manager.onVacation()) {
        manager.approve(e);
    } else if (e.amount() <= 25_000) {
        director.approve(e);
    } else {
        throw new IllegalStateException("nobody can approve " + e);
    }
}'''

CODE_HANDLER = '''abstract class ExpenseHandler {
    private ExpenseHandler next;

    ExpenseHandler linkTo(ExpenseHandler next) {
        this.next = next;
        return next;
    }

    final void handle(Expense e) {
        if (canHandle(e)) {
            process(e);
        } else if (next != null) {
            next.handle(e);
        } else {
            throw new IllegalStateException("nobody can approve " + e);
        }
    }

    abstract boolean canHandle(Expense e);
    abstract void process(Expense e);
}'''

CODE_APPROVERS = '''class TeamLead extends ExpenseHandler {
    boolean canHandle(Expense e) { return e.amount() <= 1_000; }
    void process(Expense e) { /* the team lead signs */ }
}

class Manager extends ExpenseHandler {
    boolean canHandle(Expense e) { return e.amount() <= 5_000; }
    void process(Expense e) { /* the manager signs */ }
}

class Director extends ExpenseHandler {
    boolean canHandle(Expense e) { return e.amount() <= 25_000; }
    void process(Expense e) { /* the director signs */ }
}'''

CODE_CLIENT = '''ExpenseHandler chain = new TeamLead();
chain.linkTo(new Manager())
     .linkTo(new Director());

chain.handle(new Expense("flight to Lisbon", 3_000));   // the manager signs'''

CODE_REWIRED = '''ExpenseHandler chain = new FraudCheck();
chain.linkTo(new TravelDesk())
     .linkTo(new TeamLead())
     .linkTo(new Manager())
     .linkTo(new Director())
     .linkTo(new Cfo());          // the end of the chain always decides'''

CODE_ENDS = '''class FraudCheck extends ExpenseHandler {
    boolean canHandle(Expense e) { return looksSuspicious(e); }
    void process(Expense e) { /* send it to the fraud team, and stop */ }
}

class Cfo extends ExpenseHandler {
    boolean canHandle(Expense e) { return true; }   // catches everything that's left
    void process(Expense e) { /* approve or reject, but always answer */ }
}'''

CODE_AUTH = '''class AuthFilter implements Filter {
    public void doFilter(ServletRequest req, ServletResponse res, FilterChain chain)
            throws IOException, ServletException {
        if (!isLoggedIn(req)) {
            ((HttpServletResponse) res).sendError(401);   // handled: the chain stops here
            return;
        }
        chain.doFilter(req, res);                         // not mine: hand it on
    }
}'''

CODE_TIMING = '''class TimingFilter implements Filter {
    public void doFilter(ServletRequest req, ServletResponse res, FilterChain chain)
            throws IOException, ServletException {
        long start = System.nanoTime();
        chain.doFilter(req, res);                         // the rest of the chain runs here
        log.info("took " + (System.nanoTime() - start) + " ns");
    }
}'''

CODE_DECORATOR = '''InputStream in = new BufferedInputStream(
                     new GZIPInputStream(
                         new FileInputStream("report.gz")));'''


# ═════════════════════════════════════════════════════════════════════
# Helpers (lesson-specific)
# ═════════════════════════════════════════════════════════════════════
def wipe(scene, run_time=0.6):
    if scene.mobjects:
        scene.play(*[FadeOut(m) for m in scene.mobjects], run_time=run_time)
    scene.clear()


def handler_box(name, rule, color, w=2.3, size=20, rule_size=16, mono=True):
    """A link in the chain: a colored box with the handler's name and its rule."""
    t = (C if mono else T)(name, size, color, weight=BOLD)
    r = T(rule, rule_size, FG) if rule else VGroup()
    content = VGroup(t, r).arrange(DOWN, buff=0.12) if rule else VGroup(t)
    if content.width > w - 0.25:
        content.scale_to_fit_width(w - 0.25)
    box = RoundedRectangle(width=w, height=max(1.0, content.height + 0.45), corner_radius=0.14)
    box.set_fill(color, 0.14).set_stroke(color, 3)
    content.move_to(box)
    g = VGroup(box, content)
    g.box, g.color_ = box, color
    return g


def chain_row(specs, y=0.0, w=2.3, gap=0.7, size=20, rule_size=16, x=0.0, label=True):
    """specs: [(name, rule, color)] -> (boxes, arrows). Arrows are labelled 'next'."""
    boxes = VGroup(*[handler_box(n, r, c, w, size, rule_size) for n, r, c in specs])
    boxes.arrange(RIGHT, buff=gap).move_to([x, y, 0])
    arrows = VGroup()
    for a, b in zip(boxes[:-1], boxes[1:]):
        ar = arrow(a.get_right(), b.get_left(), GREY_B, 3, buff=0.06, tip=0.16)
        if label:
            ar = VGroup(ar, T("next", 14, DIM).next_to(ar, UP, buff=0.04))
        arrows.add(ar)
    return boxes, arrows


def expense(title, amount, w=2.3, amt_size=24):
    """The request: a yellow expense card."""
    a = T(title, 16, FG)
    b = T(amount, amt_size, C_REQ, weight=BOLD)
    content = VGroup(a, b).arrange(DOWN, buff=0.08)
    box = RoundedRectangle(width=max(w, content.width + 0.4), height=content.height + 0.3, corner_radius=0.12)
    box.set_fill(C_REQ, 0.12).set_stroke(C_REQ, 2.5)
    content.move_to(box)
    return VGroup(box, content)


def over(card, box, buff=0.15):
    return card.animate.next_to(box, UP, buff=buff)


def note(box, text, color, size=16, buff=0.15):
    return T(text, size, color).next_to(box, DOWN, buff=buff)


def dim(mob, o=0.3):
    """Fade a box group out of focus without making fills solid (LEARNINGS)."""
    return [mob[0].animate.set_stroke(opacity=o).set_fill(opacity=0.14 * o), mob[1].animate.set_opacity(o)]


def role_card(title, body, color, width=3.0, size=22, body_size=17):
    t = T(title, size, color, weight=BOLD)
    b = T(body, body_size, FG, line_spacing=1.0)
    content = VGroup(t, b).arrange(DOWN, buff=0.14)
    box = RoundedRectangle(width=max(width, content.width + 0.4), height=content.height + 0.45, corner_radius=0.14)
    box.set_fill(color, 0.12).set_stroke(color, 2.5)
    content.move_to(box)
    return VGroup(box, content)


def part_bg(cb, i, j, pad=0.3):
    """A code panel around lines i..j only (to show one class of a longer block)."""
    g = VGroup(*[cb.lines[k] for k in range(i, j + 1)])
    w = cb.text.width + 2 * pad
    r = Rectangle(width=w, height=g.height + 2 * pad).move_to([cb.text.get_center()[0], g.get_center()[1], 0])
    r = RoundedRectangle(width=w, height=g.height + 2 * pad, corner_radius=0.15).move_to(r)
    return r.set_fill(CODE_BG, 1).set_stroke(CODE_STROKE, 2)


def phone():
    body = RoundedRectangle(width=0.9, height=1.6, corner_radius=0.15).set_fill("#3C434E", 1).set_stroke("#A3ACB9", 3)
    screen = RoundedRectangle(width=0.7, height=1.1, corner_radius=0.06).set_fill("#1F242B", 1).set_stroke(width=0)
    screen.move_to(body).shift(UP * 0.08)
    btn = Circle(radius=0.06).set_fill("#A3ACB9", 1).set_stroke(width=0).next_to(screen, DOWN, buff=0.08)
    return VGroup(body, screen, btn)


LEAD = ("TeamLead", "up to 1,000", C_LEAD)
MGR = ("Manager", "up to 5,000", C_MGR)
DIRR = ("Director", "up to 25,000", C_DIR)


# ═════════════════════════════════════════════════════════════════════
# Scene 1: Who signs this?
# ═════════════════════════════════════════════════════════════════════
class S1Hook(VoiceScene):
    def construct(self):
        card = expense("flight to Lisbon", "3,000", 3.0).scale(1.3).move_to(LEFT * 4.0 + UP * 0.6)
        tag = T("conference expense", 20, DIM).next_to(card, UP, buff=0.25)
        with self.voice("s1_a") as v:
            self.play(FadeIn(card, shift=UP * 0.2), FadeIn(tag), run_time=0.9)
            self.wait_until(v, 0.6)
            need = T("needs an approval", 22, C_REQ).next_to(card, DOWN, buff=0.3)
            self.play(FadeIn(need))

        desks = VGroup(*[handler_box(n, r, c, 3.2, 24, 18, mono=False)
                         for n, r, c in [("Team lead", "up to 1,000", C_LEAD), ("Manager", "up to 5,000", C_MGR),
                                         ("Director", "up to 25,000", C_DIR)]])
        desks.arrange(DOWN, buff=0.45).move_to(RIGHT * 3.4 + UP * 0.3)
        with self.voice("s1_b") as v:
            self.wait_until(v, 0.1)
            for k, f in enumerate([0.12, 0.45, 0.7]):
                self.wait_until(v, f)
                self.play(FadeIn(desks[k], shift=LEFT * 0.3), run_time=0.6)

        with self.voice("s1_c") as v:
            qs = VGroup()
            for d in desks:
                a = DashedLine(card.get_right(), d.get_left(), dash_length=0.12, buff=0.15).set_stroke(DIM, 2.5)
                q = T("?", 26, DIM, weight=BOLD).move_to(a.get_center() + UP * 0.25)
                qs.add(VGroup(a, q))
            self.play(LaggedStart(*[Create(q) for q in qs], lag_ratio=0.25), run_time=1.2)
            self.wait_until(v, 0.45)
            submit = chip("Submit", C_SEND, 24, mono=False, fill=0.2).next_to(need, DOWN, buff=0.35)
            self.play(FadeIn(submit, scale=0.8))
            self.play(submit.animate(rate_func=there_and_back, run_time=0.4).scale(0.88))
            self.wait_until(v, 0.7)
            shouldnt = T("the sender shouldn't have to know", 26, HILITE, weight=BOLD).to_edge(DOWN, buff=0.45)
            self.play(FadeIn(shouldnt, shift=UP * 0.15))

        with self.voice("s1_d") as v:
            self.wait_until(v, 0.1)
            wipe(self, 0.7)
            title = title_card("Chain of Responsibility")
            sub = T("Handle it, or hand it on.", 28, DIM, t2c={"Handle it,": C_MGR, "hand it on.": C_REQ})
            title.add(sub).arrange(DOWN, buff=0.3)
            self.wait_until(v, 0.45)
            self.play(Write(title[0]), run_time=1.3)
            self.play(FadeIn(sub, shift=UP * 0.2))
        self.wait(0.8)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 2: Vocabulary: calling customer support
# ═════════════════════════════════════════════════════════════════════
class S2Support(VoiceScene):
    def construct(self):
        ph = phone().move_to(LEFT * 5.9 + UP * 0.4)
        one = T("one number", 18, C_SEND).next_to(ph, DOWN, buff=0.2)
        specs = [("Front desk", "passwords", C_LEAD), ("Specialist", "billing", C_MGR), ("Engineer", "real bugs", C_DIR)]
        desks = VGroup(*[handler_box(n, r, c, 2.6, 24, 18, mono=False) for n, r, c in specs])
        desks.arrange(RIGHT, buff=0.9).move_to(RIGHT * 1.0 + UP * 0.4)
        links = VGroup(*[arrow(a.get_right(), b.get_left(), GREY_B, 3, buff=0.08) for a, b in zip(desks[:-1], desks[1:])])
        call = arrow(ph.get_right(), desks[0].get_left(), C_SEND, 3, buff=0.15)
        ticket = expense("support ticket", "app crashes on login", 2.6, 18)
        ticket.next_to(ph, UP, buff=0.3)

        with self.voice("s2_a") as v:
            self.play(FadeIn(ph, shift=RIGHT * 0.2), FadeIn(one))
            self.wait_until(v, 0.55)
            self.play(GrowArrow(call), FadeIn(desks[0], shift=LEFT * 0.2))

        with self.voice("s2_b") as v:
            self.play(FadeIn(ticket, shift=DOWN * 0.2))
            self.wait_until(v, 0.25)
            self.play(over(ticket, desks[0]), run_time=0.8)
            self.wait_until(v, 0.5)
            n0 = note(desks[0], "can't fix it: pass it on", C_REQ)
            self.play(FadeIn(n0))
            self.wait_until(v, 0.75)
            self.play(GrowArrow(links[0]), FadeIn(desks[1], shift=LEFT * 0.2))

        with self.voice("s2_c") as v:
            self.play(over(ticket, desks[1]), run_time=0.8)
            n1 = note(desks[1], "not billing: pass it on", C_REQ)
            self.play(FadeIn(n1))
            self.wait_until(v, 0.45)
            self.play(GrowArrow(links[1]), FadeIn(desks[2], shift=LEFT * 0.2))
            self.play(over(ticket, desks[2]), run_time=0.8)
            self.wait_until(v, 0.8)
            ok = VGroup(check(30), T("fixed", 18, OK)).arrange(RIGHT, buff=0.1).next_to(desks[2], DOWN, buff=0.15)
            self.play(FadeIn(ok, scale=0.7), desks[2].box.animate.set_fill(C_DIR, 0.35))

        with self.voice("s2_d") as v:
            ring = SurroundingRectangle(VGroup(ph, one), buff=0.15, corner_radius=0.12).set_stroke(C_SEND, 3)
            self.play(Create(ring))
            self.wait_until(v, 0.45)
            never = T("you never chose who would answer", 26, HILITE, weight=BOLD).to_edge(DOWN, buff=0.6)
            self.play(FadeIn(never, shift=UP * 0.15))

        with self.voice("s2_e") as v:
            wipe(self, 0.5)
            words = [("request", "the thing that travels", C_REQ), ("handler", "deals with it, or passes it", C_MGR),
                     ("next", "the handler it passes to", GREY_A), ("sender", "knows only the first handler", C_SEND)]
            cards = VGroup(*[role_card(w, d, c, 2.9, 26, 17) for w, d, c in words]).arrange(RIGHT, buff=0.3)
            cards.move_to(UP * 0.2)
            for k, f in enumerate([0.05, 0.3, 0.55, 0.78]):
                self.wait_until(v, f)
                self.play(FadeIn(cards[k], shift=UP * 0.2), run_time=0.5)
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 3: The obvious way: an if/else ladder
# ═════════════════════════════════════════════════════════════════════
class S3Ladder(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_NAIVE, 17).to_edge(LEFT, buff=0.4).shift(UP * 0.2)
        rungs = [(2, 3, C_LEAD, "teamLead"), (4, 5, C_MGR, "manager"), (6, 7, C_DIR, "director")]
        tx = code.get_right()[0] + 1.6
        targets = VGroup(*[chip(n, c, 18, fill=0.15).move_to([tx, code.lines[j].get_center()[1], 0])
                           for i, j, c, n in rungs])
        with self.voice("s3_a") as v:
            self.play(FadeIn(code.bg), show_lines(code, [0, 1]), run_time=0.9)
            self.wait_until(v, 0.6)
            self.play(FadeIn(code.line_box(1, color=C_SEND, opacity=0.15)))

        with self.voice("s3_b") as v:
            for k, (i, j, c, n) in enumerate(rungs):
                self.wait_until(v, 0.05 + 0.3 * k)
                self.play(show_lines(code, [i, j]), FadeIn(code.line_box(i, color=c, opacity=0.16, j=j)),
                          FadeIn(targets[k], shift=LEFT * 0.2),
                          GrowArrow(arrow(code.lines[j].get_right(), targets[k].get_left(), c, 2.5)), run_time=0.7)

        with self.voice("s3_c") as v:
            self.play(show_lines(code, [8, 9, 10, 11, 12]), run_time=0.8)
            self.bring_to_back(code)
            self.wait_until(v, 0.35)
            self.play(FadeIn(code.line_box(9, color=C_BAD, opacity=0.18)))

        with self.voice("s3_d") as v:
            ok = VGroup(check(32), T("short · readable · works", 24, OK)).arrange(RIGHT, buff=0.15)
            ok.next_to(code, DOWN, buff=0.35).align_to(code, LEFT)
            self.play(FadeIn(ok, shift=UP * 0.1))
            self.wait_until(v, 0.7)
            later = T("for now", 24, DIM).next_to(ok, RIGHT, buff=0.4)
            self.play(FadeIn(later))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 4: Why it breaks: the ladder grows, and the sender knows everyone
# ═════════════════════════════════════════════════════════════════════
class S4Breaks(VoiceScene):
    def construct(self):
        old = CodeBlock(CODE_NAIVE, 15).to_edge(LEFT, buff=0.4).shift(DOWN * 0.3)
        self.add(old)
        reqs = VGroup(chip("+ fraud check first", C_FRAUD, 18, mono=False),
                      chip("+ trips under 2,000: travel desk", C_SEND, 18, mono=False),
                      chip("+ manager on vacation", C_MGR, 18, mono=False)).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        reqs.to_edge(RIGHT, buff=0.4).shift(UP * 1.4)
        new = CodeBlock(CODE_NAIVE_GROWN, 14).to_edge(LEFT, buff=0.3).shift(DOWN * 0.3)
        with self.voice("s4_a") as v:
            for k, f in enumerate([0.02, 0.35, 0.65]):
                self.wait_until(v, f)
                self.play(FadeIn(reqs[k], shift=LEFT * 0.3), run_time=0.5)
            self.wait_until(v, 0.85)
            morph(self, old, [(new, {1: 0, 3: 6, 5: 8, 7: 10, 8: 11, 9: 12, 10: 13, 11: 14})], run_time=1.3)
            fl = VGroup(new.line_box(1, color=C_BAD, opacity=0.25, j=4), tok_box(new, 7, "&& !manager.onVacation()", C_BAD))
            self.play(FadeIn(fl))

        with self.voice("s4_b") as v:
            rung = T("another rung, same method", 20, C_BAD).next_to(reqs, DOWN, buff=0.5).align_to(reqs, LEFT)
            self.play(FadeIn(rung))
            self.wait_until(v, 0.4)
            first = new.line_box(1, color=C_FRAUD, opacity=0.35)
            order = VGroup(T("order matters:", 20, FG, weight=BOLD),
                           T("move the fraud check", 18, FG), T("down a line, and", 18, FG),
                           T("suspicious trips get approved", 18, C_BAD)).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
            order.next_to(rung, DOWN, buff=0.45).align_to(reqs, LEFT)
            self.play(FadeIn(first), FadeIn(order, shift=UP * 0.1))

        with self.voice("s4_c") as v:
            wipe(self, 0.5)
            svc = handler_box("ExpenseService", "the sender", C_BAD, 3.4, 24, 18).move_to(LEFT * 4.2)
            who = [("fraudTeam", C_FRAUD), ("travelDesk", C_SEND), ("teamLead", C_LEAD), ("manager", C_MGR),
                   ("director", C_DIR)]
            tg = VGroup(*[chip(n, c, 20, fill=0.12) for n, c in who]).arrange(DOWN, buff=0.28).move_to(RIGHT * 1.6)
            lims = VGroup(*[T(t, 16, DIM).next_to(tg[k], RIGHT, buff=0.3)
                            for k, t in enumerate(["1st", "2nd · under 2,000", "3rd · up to 1,000",
                                                   "4th · up to 5,000 · not on vacation", "5th · up to 25,000"])])
            fan = VGroup(*[arrow(svc.get_right(), t.get_left(), C_BAD, 2.5) for t in tg])
            self.play(FadeIn(svc))
            self.play(LaggedStart(*[AnimationGroup(GrowArrow(a), FadeIn(t)) for a, t in zip(fan, tg)], lag_ratio=0.15),
                      run_time=1.4)
            self.wait_until(v, 0.55)
            self.play(LaggedStart(*[FadeIn(l, shift=LEFT * 0.1) for l in lims], lag_ratio=0.15), run_time=1.0)
            knows = T("knows every approver, every limit, and the order", 24, C_BAD).to_edge(DOWN, buff=0.6)
            self.play(FadeIn(knows))

        with self.voice("s4_d") as v:
            wipe(self, 0.5)
            a = CodeBlock(CODE_NAIVE_GROWN, 9).move_to(LEFT * 3.6 + UP * 0.5)
            b = CodeBlock(CODE_NAIVE_GROWN, 9).move_to(RIGHT * 3.6 + UP * 0.5)
            la = T("expenses", 20, DIM).next_to(a, UP, buff=0.2)
            lb = T("sales department", 20, DIM).next_to(b, UP, buff=0.2)
            self.play(FadeIn(a), FadeIn(la))
            self.play(TransformFromCopy(a, b), FadeIn(lb), run_time=0.9)
            self.bring_to_back(b)
            self.wait_until(v, 0.35)
            drift = VGroup(b.line_box(3, color=C_BAD, opacity=0.35), b.line_box(9, color=C_BAD, opacity=0.35))
            dl = T("two copies drift apart", 22, C_BAD).next_to(b, DOWN, buff=0.3)
            self.play(FadeIn(drift), FadeIn(dl))
            self.wait_until(v, 0.7)
            nt = VGroup(cross(28), T("no rule can be tested on its own", 22, FG)).arrange(RIGHT, buff=0.12)
            nt.next_to(a, DOWN, buff=0.3)
            self.play(FadeIn(nt))

        with self.voice("s4_e") as v:
            cap = T("The problem isn't the if statements.\nThe sender knows too much.", 32, FG, weight=BOLD,
                    line_spacing=1.15, t2c={"knows too much.": C_BAD}).to_edge(DOWN, buff=0.4)
            box = BackgroundRectangle(cap, color=BG, fill_opacity=0.92, buff=0.2)
            self.play(FadeIn(box), Write(cap), run_time=1.6)
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 5: The key insight: handle it, or hand it on
# ═════════════════════════════════════════════════════════════════════
class S5Insight(VoiceScene):
    def construct(self):
        with self.voice("s5_a") as v:
            job = handler_box("any handler", "", GREY_A, 4.6, 30, mono=False).move_to(UP * 1.4)
            self.play(FadeIn(job, shift=UP * 0.2))
            self.wait_until(v, 0.45)
            look = T("look at the request", 24, C_REQ).next_to(job, DOWN, buff=0.35)
            self.play(FadeIn(look))
            self.wait_until(v, 0.62)
            opts = VGroup(chip("mine? handle it", C_MGR, 26, mono=False), chip("not mine? hand it on", C_REQ, 26, mono=False))
            opts.arrange(RIGHT, buff=0.8).next_to(look, DOWN, buff=0.5)
            self.play(LaggedStart(*[FadeIn(o, shift=UP * 0.15) for o in opts], lag_ratio=0.4), run_time=1.0)

        boxes, arrows = chain_row([LEAD, MGR, DIRR], y=0.0, w=2.4, gap=0.8, x=1.2)
        sender = handler_box("sender", "", C_SEND, 1.8, 22, mono=False).move_to([-5.6, 0, 0])
        sa = arrow(sender.get_right(), boxes[0].get_left(), C_SEND, 3, buff=0.08)
        with self.voice("s5_b") as v:
            wipe(self, 0.5)
            self.play(LaggedStart(*[FadeIn(b, shift=UP * 0.2) for b in boxes], lag_ratio=0.2),
                      LaggedStart(*[GrowArrow(a[0]) for a in arrows], lag_ratio=0.3),
                      *[FadeIn(a[1]) for a in arrows], run_time=1.2)
            own = VGroup(*[note(b, t, DIM) for b, t in zip(boxes, ["its own rule", "its own rule", "its own rule"])])
            self.play(FadeIn(own))
            self.wait_until(v, 0.55)
            self.play(FadeIn(sender), GrowArrow(sa))
            first = T("knows only the first link", 18, C_SEND).next_to(sender, DOWN, buff=0.2)
            self.play(FadeIn(first))

        card = expense("flight", "3,000", 1.9).next_to(sender, UP, buff=0.25)
        with self.voice("s5_c") as v:
            self.play(FadeOut(own), FadeIn(card, shift=DOWN * 0.2))
            self.play(over(card, boxes[0]), run_time=0.7)
            self.wait_until(v, 0.2)
            n0 = note(boxes[0], "too big: hand it on", C_REQ)
            self.play(FadeIn(n0))
            self.wait_until(v, 0.42)
            self.play(over(card, boxes[1]), Indicate(arrows[0][0], color=C_REQ), run_time=0.8)
            self.wait_until(v, 0.62)
            n1 = VGroup(check(26), T("mine: signed", 16, OK)).arrange(RIGHT, buff=0.08).next_to(boxes[1], DOWN, buff=0.15)
            self.play(FadeIn(n1, scale=0.7), boxes[1].box.animate.set_fill(C_MGR, 0.4))
            self.wait_until(v, 0.8)
            self.play(*dim(boxes[2], 0.35), arrows[1].animate.set_opacity(0.3))
            stops = T("stops here", 18, OK).next_to(card, UP, buff=0.1)
            self.play(FadeIn(stops))

        with self.voice("s5_d") as v:
            self.play(FadeOut(VGroup(card, stops, n0, n1, first)), *dim(boxes[2], 1.0),
                      arrows[1].animate.set_opacity(1), boxes[1].box.animate.set_fill(C_MGR, 0.14), run_time=0.5)
            new_boxes, new_arrows = chain_row([("FraudCheck", "suspicious?", C_FRAUD), LEAD, MGR, DIRR],
                                              y=0.0, w=2.2, gap=0.55, x=1.25)
            sa2 = arrow(sender.get_right(), new_boxes[0].get_left(), C_SEND, 3, buff=0.08)
            self.wait_until(v, 0.25)
            fr = new_boxes[0].copy().shift(UP * 2.2)
            self.play(FadeIn(fr, shift=DOWN * 0.3), run_time=0.5)
            self.play(*[Transform(boxes[k], new_boxes[k + 1]) for k in range(3)],
                      *[Transform(arrows[k], new_arrows[k + 1]) for k in range(2)],
                      Transform(sa, sa2), fr.animate.move_to(new_boxes[0]), FadeIn(new_arrows[0]), run_time=1.0)
            self.wait_until(v, 0.6)
            unch = VGroup(*[T("unchanged", 16, OK).next_to(new_boxes[k], DOWN, buff=0.15) for k in (1, 2, 3)])
            us = T("unchanged", 16, OK).next_to(sender, DOWN, buff=0.15)
            built = T("the chain is built from the outside", 26, C_REQ, weight=BOLD).to_edge(UP, buff=0.8)
            self.play(FadeIn(unch), FadeIn(us), FadeIn(built))

        with self.voice("s5_e") as v:
            cp = T("Handle it, or hand it on.", 46, FG, weight=BOLD, t2c={"Handle it,": C_MGR, "hand it on.": C_REQ})
            cp.to_edge(DOWN, buff=0.7)
            self.play(Write(cp), run_time=1.4)
        self.wait(0.8)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 6: Building it in Java
# ═════════════════════════════════════════════════════════════════════
class S6Build(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_HANDLER, 15).to_edge(LEFT, buff=0.4)
        side_x = code.get_right()[0] + (7.1 - code.get_right()[0]) / 2

        def side(text, line, color):
            return T(text, 20, color, weight=BOLD).move_to([side_x, code.lines[line].get_center()[1], 0])

        with self.voice("s6_a") as v:
            self.play(FadeIn(code), run_time=0.9)
            self.bring_to_back(code)
            self.wait_until(v, 0.3)
            self.play(FadeIn(code.line_box(0, color=GREY_A, opacity=0.12)))
            self.wait_until(v, 0.65)
            l1 = side("the next link", 1, C_REQ)
            self.play(FadeIn(code.line_box(1, color=C_REQ, opacity=0.22)), FadeIn(l1))

        with self.voice("s6_b") as v:
            self.wait_until(v, 0.1)
            l2 = side("set it, return it", 4, C_SEND)
            self.play(FadeIn(code.line_box(3, color=C_SEND, opacity=0.16, j=6)), FadeIn(l2))
            self.wait_until(v, 0.55)
            self.play(FadeIn(tok_box(code, 5, "return next;", C_SEND)))

        with self.voice("s6_c") as v:
            self.play(FadeIn(code.line_box(8, color=GREY_A, opacity=0.12)))
            parts = [(9, 10, C_MGR, "handle it", 0.2), (11, 12, C_REQ, "hand it on", 0.45), (13, 14, C_BAD, "fail loudly", 0.75)]
            for i, j, c, t, f in parts:
                self.wait_until(v, f)
                self.play(FadeIn(code.line_box(i, color=c, opacity=0.2, j=j)),
                          FadeIn(T(t, 20, c, weight=BOLD).move_to([side_x, (code.lines[i].get_center()[1] +
                                                                           code.lines[j].get_center()[1]) / 2, 0])),
                          run_time=0.6)

        with self.voice("s6_d") as v:
            self.play(FadeIn(tok_box(code, 8, "final", C_BAD)))
            fl = side("no subclass can break it", 8, C_BAD).scale(0.85)
            self.play(FadeIn(fl))
            self.wait_until(v, 0.5)
            self.play(FadeIn(code.line_box(18, color=C_MGR, opacity=0.2, j=19)), FadeIn(side("fill in two methods", 18, C_MGR)))

        code2 = CodeBlock(CODE_APPROVERS, 17).move_to(UP * 0.2)
        with self.voice("s6_e") as v:
            wipe(self, 0.5)
            self.play(FadeIn(code2.bg), run_time=0.3)
            for k, (i, c, lim, f) in enumerate([(0, C_LEAD, "1_000", 0.02), (5, C_MGR, "5_000", 0.25),
                                                 (10, C_DIR, "25_000", 0.45)]):
                self.wait_until(v, f)
                self.play(show_lines(code2, range(i, i + 4 if k < 2 else i + 3)),
                          FadeIn(code2.line_box(i, color=c, opacity=0.12, j=i + 2)), run_time=0.6)
                self.play(FadeIn(tok_box(code2, i + 1, lim, c)), run_time=0.3)
            self.bring_to_back(code2)
            self.wait_until(v, 0.72)
            small = T("two lines each · knows nothing about the others", 24, OK).next_to(code2, DOWN, buff=0.35)
            self.play(FadeIn(small))

        cl = CodeBlock(CODE_CLIENT, 16).to_edge(UP, buff=0.5)
        boxes, arrows = chain_row([LEAD, MGR, DIRR], y=-1.2, w=2.5, gap=0.9, x=0.6)
        client = handler_box("client", "", C_SEND, 1.6, 20, mono=False).move_to([-5.7, -1.2, 0])
        ca = arrow(client.get_right(), boxes[0].get_left(), C_SEND, 3, buff=0.08)
        with self.voice("s6_f") as v:
            wipe(self, 0.5)
            self.play(FadeIn(cl.bg), show_lines(cl, [0]), FadeIn(client), run_time=0.7)
            self.play(FadeIn(boxes[0], shift=UP * 0.2), GrowArrow(ca))
            self.wait_until(v, 0.45)
            self.play(show_lines(cl, [1]), FadeIn(boxes[1], shift=UP * 0.2), GrowArrow(arrows[0][0]), FadeIn(arrows[0][1]))
            self.wait_until(v, 0.7)
            self.play(show_lines(cl, [2]), FadeIn(boxes[2], shift=UP * 0.2), GrowArrow(arrows[1][0]), FadeIn(arrows[1][1]))

        with self.voice("s6_g") as v:
            self.play(show_lines(cl, [4]))
            self.bring_to_back(cl)
            self.play(FadeIn(cl.line_box(4, color=C_REQ, opacity=0.18)))
            card = expense("flight to Lisbon", "3,000", 2.3).next_to(client, UP, buff=0.3)
            self.play(FadeIn(card, shift=DOWN * 0.2), run_time=0.4)
            self.play(over(card, boxes[0]), run_time=0.6)
            self.wait_until(v, 0.2)
            n0 = note(boxes[0], "no: hand it on", C_REQ, 18)
            self.play(FadeIn(n0))
            self.wait_until(v, 0.45)
            self.play(over(card, boxes[1]), run_time=0.7)
            n1 = VGroup(check(26), T("yes: signed", 18, OK)).arrange(RIGHT, buff=0.08).next_to(boxes[1], DOWN, buff=0.15)
            self.play(FadeIn(n1, scale=0.7), boxes[1].box.animate.set_fill(C_MGR, 0.4))
            self.wait_until(v, 0.75)
            n2 = note(boxes[2], "never sees it", DIM, 18)
            self.play(*dim(boxes[2], 0.35), FadeIn(n2))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 7: Anatomy and design choices
# ═════════════════════════════════════════════════════════════════════
class S7Design(VoiceScene):
    def construct(self):
        ends = CodeBlock(CODE_ENDS, 14).to_edge(UP, buff=0.4)
        ends_bg = part_bg(ends, 0, 3)
        FRAUD = ("FraudCheck", "suspicious?", C_FRAUD)
        TRAVEL = ("TravelDesk", "trips under 2,000", C_SEND)
        CFO = ("Cfo", "everything left", C_CFO)
        b3, a3 = chain_row([LEAD, MGR, DIRR], y=-1.4, w=2.1, gap=0.45, x=0, size=18, rule_size=14)
        b5, a5 = chain_row([FRAUD, TRAVEL, LEAD, MGR, DIRR], y=-1.4, w=2.1, gap=0.45, x=0, size=18, rule_size=14)
        with self.voice("s7_a") as v:
            self.play(FadeIn(b3), FadeIn(a3), run_time=0.6)
            self.wait_until(v, 0.1)
            self.play(FadeIn(ends_bg), show_lines(ends, [0, 1, 2, 3]), run_time=0.8)
            fb = ends.line_box(0, color=C_FRAUD, opacity=0.14, j=3)
            self.play(FadeIn(fb))
            self.wait_until(v, 0.35)
            self.play(*[Transform(b3[k], b5[k + 2]) for k in range(3)], *[Transform(a3[k], a5[k + 2]) for k in range(2)],
                      FadeIn(b5[0], shift=DOWN * 0.5), FadeIn(a5[0]), run_time=1.0)
            self.wait_until(v, 0.55)
            self.play(FadeIn(b5[1], shift=DOWN * 0.5), FadeIn(a5[1]), run_time=0.7)
            self.wait_until(v, 0.75)
            unch = VGroup(*[T("unchanged", 15, OK).next_to(b5[k], DOWN, buff=0.15) for k in (2, 3, 4)])
            self.play(FadeIn(unch))

        rew = CodeBlock(CODE_REWIRED, 17).to_edge(UP, buff=0.5)
        with self.voice("s7_b") as v:
            self.play(FadeOut(ends_bg), FadeOut(fb), *[FadeOut(ends.lines[k]) for k in range(4)], run_time=0.4)
            self.remove(ends, *ends.lines)
            self.play(FadeIn(rew, shift=DOWN * 0.1), run_time=0.7)
            self.bring_to_back(rew)
            cfg = T("the order is configuration", 24, C_REQ, weight=BOLD).next_to(rew, DOWN, buff=0.3)
            self.play(FadeIn(cfg))
            self.wait_until(v, 0.5)
            dep = T("another department: another chain, same pieces", 20, DIM).next_to(cfg, DOWN, buff=0.15)
            self.play(FadeIn(dep))

        with self.voice("s7_c") as v:
            wipe(self, 0.5)
            boxes, arrows = chain_row([LEAD, MGR, DIRR], y=0.0, w=2.4, gap=0.8, x=-0.8)
            self.play(FadeIn(boxes), FadeIn(arrows), run_time=0.6)
            card = expense("new office", "40,000", 2.1).next_to(boxes[0], UP, buff=0.9)
            self.play(FadeIn(card))
            self.wait_until(v, 0.3)
            ns = VGroup()
            for k in range(3):
                n = note(boxes[k], "no", C_REQ, 18)
                ns.add(n)
                self.play(over(card, boxes[k]), FadeIn(n, run_time=0.3), run_time=0.4)
            self.wait_until(v, 0.7)
            edge = DashedLine([5.2, 1.6, 0], [5.2, -1.6, 0]).set_stroke(DIM, 2)
            self.play(Create(edge), run_time=0.3)
            self.play(card.animate(rate_func=rush_into).shift(RIGHT * 2.6 + DOWN * 2.6).rotate(-0.5), run_time=0.9)
            off = T("off the end", 22, C_BAD, weight=BOLD).next_to(edge, UP, buff=0.15)
            self.play(FadeIn(off))

        with self.voice("s7_d") as v:
            thr = VGroup(T("our base class:", 20, DIM), chip("IllegalStateException", C_BAD, 20)).arrange(RIGHT, buff=0.2)
            thr.move_to(DOWN * 2.0 + LEFT * 2.2)
            self.play(FadeIn(thr))
            self.wait_until(v, 0.3)
            ghost = DashedVMobject(RoundedRectangle(width=2.1, height=0.9, corner_radius=0.12), num_dashes=30)
            ghost.set_stroke(DIM, 2)
            careless = VGroup(T("careless version:", 20, DIM), ghost, T("vanishes", 20, C_BAD)).arrange(RIGHT, buff=0.2)
            careless.move_to(DOWN * 3.1 + LEFT * 2.2)
            self.play(FadeIn(careless))
            self.wait_until(v, 0.7)
            pit = T("the request nobody handles", 26, C_BAD, weight=BOLD).to_edge(UP, buff=0.7)
            self.play(FadeIn(pit, shift=DOWN * 0.1))

        with self.voice("s7_e") as v:
            self.play(FadeOut(VGroup(thr, careless, card, off, edge, pit, ns)), run_time=0.5)
            cfo = handler_box(*CFO, 2.4).next_to(boxes[2], RIGHT, buff=0.8)
            ca = VGroup(arrow(boxes[2].get_right(), cfo.get_left(), GREY_B, 3, buff=0.06, tip=0.16))
            ca.add(T("next", 14, DIM).next_to(ca[0], UP, buff=0.04))
            shift = -VGroup(boxes, cfo).get_center()[0]
            self.play(VGroup(boxes, arrows).animate.shift(RIGHT * shift), run_time=0.5)
            cfo.shift(RIGHT * shift)
            ca.shift(RIGHT * shift)
            self.play(FadeIn(cfo, shift=LEFT * 0.3), GrowArrow(ca[0]), FadeIn(ca[1]))
            cc = CodeBlock(CODE_ENDS, 14)
            cc.shift(UP * (2.9 - cc.lines[6].get_center()[1]))
            cc_bg = part_bg(cc, 5, 8)
            self.play(FadeIn(cc_bg), show_lines(cc, [5, 6, 7, 8]), run_time=0.7)
            self.play(FadeIn(cc.line_box(5, color=C_CFO, opacity=0.14, j=8)))
            self.wait_until(v, 0.45)
            card2 = expense("new office", "40,000", 2.1).next_to(boxes[0], UP, buff=0.15)
            self.play(FadeIn(card2), run_time=0.3)
            for k in (1, 2):
                self.play(over(card2, boxes[k]), run_time=0.35)
            self.play(over(card2, cfo), run_time=0.4)
            ok = VGroup(check(26), T("always answers", 18, OK)).arrange(RIGHT, buff=0.08).next_to(cfo, DOWN, buff=0.15)
            self.play(FadeIn(ok, scale=0.7), cfo.box.animate.set_fill(C_CFO, 0.4))

        with self.voice("s7_f") as v:
            wipe(self, 0.5)
            q = T("Does the request stop at the first handler?", 28, FG, weight=BOLD).to_edge(UP, buff=0.6)
            self.play(FadeIn(q))
            s = [("A", "", C_LEAD), ("B", "", C_MGR), ("C", "", C_DIR)]
            r1, a1 = chain_row(s, y=0.9, w=1.4, gap=0.7, x=1.2, label=False)
            r2, a2 = chain_row(s, y=-1.4, w=1.4, gap=0.7, x=1.2, label=False)
            l1 = T("classic:\nstop at the first", 22, FG, line_spacing=1.0).next_to(r1, LEFT, buff=0.8)
            l2 = T("pipeline:\nwork, then pass on", 22, FG, line_spacing=1.0).next_to(r2, LEFT, buff=0.8)
            self.wait_until(v, 0.15)
            self.play(FadeIn(l1), FadeIn(r1), FadeIn(a1))
            self.play(FadeIn(check(26).next_to(r1[1], DOWN, buff=0.12)), *dim(r1[2], 0.3), a1[1].animate.set_opacity(0.3))
            self.wait_until(v, 0.45)
            self.play(FadeIn(l2), FadeIn(r2), FadeIn(a2))
            self.play(LaggedStart(*[FadeIn(check(26).next_to(b, DOWN, buff=0.12)) for b in r2], lag_ratio=0.3))
            self.wait_until(v, 0.8)
            mw = chip("web middleware", C_SEND, 20, mono=False).next_to(r2, DOWN, buff=0.7)
            self.play(FadeIn(mw, shift=LEFT * 0.1))

        with self.voice("s7_g") as v:
            wipe(self, 0.5)
            warn = T("You can't see the path in the code any more.", 28, C_BAD, weight=BOLD).to_edge(UP, buff=0.8)
            self.play(FadeIn(warn))
            self.wait_until(v, 0.4)
            log = VGroup(C("FraudCheck  pass", 20, DIM), C("TravelDesk  pass", 20, DIM), C("TeamLead    pass", 20, DIM),
                         C("Manager     handled", 20, C_MGR)).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
            pnl = SurroundingRectangle(log, buff=0.3, corner_radius=0.12).set_fill(CODE_BG, 1).set_stroke(CODE_STROKE, 2)
            lg = VGroup(pnl, log).move_to(LEFT * 2.2 + DOWN * 0.4)
            self.play(FadeIn(pnl), LaggedStart(*[FadeIn(l, shift=RIGHT * 0.1) for l in log], lag_ratio=0.25), run_time=1.2)
            tips = VGroup(T("log each hop", 26, OK, weight=BOLD), T("keep chains short", 26, OK, weight=BOLD))
            tips.arrange(DOWN, aligned_edge=LEFT, buff=0.35).next_to(lg, RIGHT, buff=1.0)
            self.play(FadeIn(tips[0]))
            self.wait_until(v, 0.8)
            self.play(FadeIn(tips[1]))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 8: Servlet filters (HTTP middleware)
# ═════════════════════════════════════════════════════════════════════
def packet(text, color=C_REQ, size=18):
    return chip(text, color, size, fill=0.15)


class S8Filters(VoiceScene):
    def construct(self):
        specs = [("TimingFilter", "", C_SEND), ("AuthFilter", "", C_FRAUD), ("ReportServlet", "", C_MGR)]
        boxes, arrows = chain_row(specs, y=-0.2, w=2.8, gap=0.9, x=0.9, size=20)
        with self.voice("s8_a") as v:
            head = T("Every Java web request passes a chain of filters", 28, FG, weight=BOLD).to_edge(UP, buff=0.6)
            self.play(FadeIn(head))
            self.wait_until(v, 0.5)
            self.play(LaggedStart(*[FadeIn(b, shift=UP * 0.2) for b in boxes], lag_ratio=0.25), FadeIn(arrows), run_time=1.2)

        p = packet("GET /reports").move_to([-5.6, 1.2, 0])
        nos = T("no session", 16, C_BAD).next_to(p, DOWN, buff=0.08)
        with self.voice("s8_b") as v:
            self.wait_until(v, 0.55)
            self.play(FadeIn(p, shift=RIGHT * 0.2), FadeIn(nos))
            self.play(over(p, boxes[0]), FadeOut(nos), run_time=0.7)
            self.play(over(p, boxes[1]), run_time=0.7)

        with self.voice("s8_c") as v:
            stop = VGroup(cross(26), T("stop", 18, C_BAD)).arrange(RIGHT, buff=0.08).next_to(boxes[1], DOWN, buff=0.15)
            self.play(FadeIn(stop), boxes[1].box.animate.set_fill(C_FRAUD, 0.4))
            r401 = packet("401 Unauthorized", C_BAD).move_to(p)
            self.play(ReplacementTransform(p, r401))
            self.play(r401.animate.move_to([-5.4, 1.2, 0]), run_time=0.9)
            self.wait_until(v, 0.7)
            nr = note(boxes[2], "never runs", DIM, 18)
            self.play(*dim(boxes[2], 0.35), FadeIn(nr))

        code = CodeBlock(CODE_AUTH, 14).move_to(UP * 0.6)
        with self.voice("s8_d") as v:
            wipe(self, 0.5)
            self.play(FadeIn(code), run_time=0.8)
            self.bring_to_back(code)
            self.play(FadeIn(tok_box(code, 1, "ServletRequest req", C_REQ)), FadeIn(tok_box(code, 1, "FilterChain chain", C_SEND)))
            self.wait_until(v, 0.5)
            self.play(FadeIn(code.line_box(3, color=C_MGR, opacity=0.2, j=5)))
            h = T("handle it: stop here", 24, C_MGR, weight=BOLD).next_to(code, DOWN, buff=0.35).align_to(code, LEFT)
            self.play(FadeIn(h))

        with self.voice("s8_e") as v:
            self.play(FadeIn(code.line_box(7, color=C_REQ, opacity=0.25)))
            o = T("hand it on", 24, C_REQ, weight=BOLD).next_to(h, RIGHT, buff=0.8)
            self.play(FadeIn(o))

        tcode = CodeBlock(CODE_TIMING, 14).move_to(UP * 1.2)
        with self.voice("s8_f") as v:
            wipe(self, 0.5)
            self.play(FadeIn(tcode), run_time=0.7)
            self.bring_to_back(tcode)
            labels = []
            for ln, t, c, f in [(3, "before", C_SEND, 0.2), (4, "the rest of the chain", C_REQ, 0.45), (5, "after", C_SEND, 0.75)]:
                self.wait_until(v, f)
                lb = T(t, 20, c, weight=BOLD).next_to(tcode, DOWN, buff=0.3 + 0.0)
                labels.append(lb)
                self.play(FadeIn(tcode.line_box(ln, color=c, opacity=0.2)), run_time=0.4)
            row = VGroup(*labels).arrange(RIGHT, buff=0.6).next_to(tcode, DOWN, buff=0.4)
            self.play(LaggedStart(*[FadeIn(l) for l in row], lag_ratio=0.3))

        with self.voice("s8_g") as v:
            wipe(self, 0.5)
            boxes, arrows = chain_row(specs, y=0.2, w=2.8, gap=0.9, x=0.9, size=20)
            self.play(FadeIn(boxes), FadeIn(arrows), run_time=0.6)
            p2 = packet("GET /reports").next_to(boxes[0], UP, buff=0.15)
            self.play(FadeIn(p2))
            for k in (1, 2):
                self.play(over(p2, boxes[k]), run_time=0.45)
            ok = check(26).next_to(boxes[2], DOWN, buff=0.15)
            self.play(FadeIn(ok), boxes[2].box.animate.set_fill(C_MGR, 0.4), run_time=0.4)
            self.play(over(p2, boxes[0]), run_time=0.7)
            took = T("took 42 ms", 18, C_SEND).next_to(boxes[0], DOWN, buff=0.15)
            self.play(FadeIn(took))
            self.wait_until(v, 0.35)
            nk = T("the servlet never knows the filters exist", 22, FG).to_edge(DOWN, buff=1.4)
            self.play(FadeIn(nk))
            self.wait_until(v, 0.6)
            cfg = VGroup(chip("listed in configuration", C_REQ, 20, mono=False),
                         chip("Spring Security: same idea", C_SEND, 20, mono=False)).arrange(RIGHT, buff=0.5)
            cfg.to_edge(DOWN, buff=0.5)
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.1) for c in cfg], lag_ratio=0.5))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 9: Chain of Responsibility vs Decorator (and Command)
# ═════════════════════════════════════════════════════════════════════
def nested(names, colors, w=5.6, h=3.0, step=0.55):
    g = VGroup()
    for k, (n, c) in enumerate(zip(names, colors)):
        r = RoundedRectangle(width=w - 2 * step * k, height=h - 2 * step * k * 0.9, corner_radius=0.12)
        r.set_fill(c, 0.08).set_stroke(c, 2.5)
        lab = C(n, 15, c, weight=BOLD)
        g.add(VGroup(r, lab))
    for k, item in enumerate(g):
        if k > 0:
            item[0].move_to(g[0][0])
        item[1].next_to(item[0].get_top(), DOWN, buff=0.1)
    return g


class S9VsDecorator(VoiceScene):
    def construct(self):
        div = DashedLine(UP * 2.3, DOWN * 3.4).set_stroke(DIM, 2)
        hl = T("Decorator", 30, C_SEND, weight=BOLD).move_to(LEFT * 3.6 + UP * 3.3)
        hr = T("Chain of Responsibility", 30, C_REQ, weight=BOLD).move_to(RIGHT * 3.6 + UP * 3.3)
        with self.voice("s9_a") as v:
            self.play(FadeIn(hl), FadeIn(hr), Create(div))
            self.wait_until(v, 0.55)
            both = T("both wrap an object and forward to it", 22, DIM).move_to(UP * 2.65)
            self.play(FadeIn(both))

        st = nested(["BufferedInputStream", "GZIPInputStream", "FileInputStream"], [C_SEND, C_LEAD, C_MGR], 5.0, 3.4, 0.5)
        st.move_to(LEFT * 3.3 + DOWN * 0.2)
        dec = CodeBlock(CODE_DECORATOR, 11).next_to(st, DOWN, buff=0.25)
        with self.voice("s9_b") as v:
            self.play(FadeOut(both), FadeIn(dec), run_time=0.6)
            self.wait_until(v, 0.12)
            self.play(LaggedStart(*[FadeIn(s) for s in st], lag_ratio=0.3), run_time=1.2)
            self.wait_until(v, 0.5)
            rd = Arrow(st[0][0].get_left() + LEFT * 0.6 + DOWN * 0.3, st[2][0].get_center() + DOWN * 0.3, buff=0,
                       stroke_width=4, color=C_REQ, tip_length=0.2)
            rl = C("read()", 16, C_REQ).next_to(rd.get_start(), UP, buff=0.08).shift(RIGHT * 0.3)
            self.play(GrowArrow(rd), FadeIn(rl), run_time=0.9)
            self.wait_until(v, 0.75)
            al = T("always forwards, adds behavior", 20, C_SEND, weight=BOLD).next_to(dec, DOWN, buff=0.2)
            self.play(FadeIn(al))

        with self.voice("s9_c") as v:
            col = VGroup(*[handler_box(n, r, c, 2.6, 18, 14) for n, r, c in (LEAD, MGR, DIRR)]).arrange(DOWN, buff=0.5)
            col.move_to(RIGHT * 3.6 + DOWN * 0.2)
            ars = VGroup(*[arrow(a.get_bottom(), b.get_top(), GREY_B, 3, buff=0.05) for a, b in zip(col[:-1], col[1:])])
            self.play(FadeIn(col), FadeIn(ars), run_time=0.7)
            card = expense("flight", "3,000", 1.4).scale(0.85).next_to(col[0], LEFT, buff=0.15)
            self.play(FadeIn(card))
            self.play(card.animate.next_to(col[1], LEFT, buff=0.15), run_time=0.6)
            self.play(FadeIn(check(26).next_to(col[1], RIGHT, buff=0.12)), col[1].box.animate.set_fill(C_MGR, 0.4))
            self.wait_until(v, 0.6)
            self.play(*dim(col[2], 0.35), ars[1].animate.set_opacity(0.3))
            ar = T("any link may stop it", 20, C_REQ, weight=BOLD).move_to([3.6, dec.get_center()[1] - 0.2, 0])
            self.play(FadeIn(ar))

        with self.voice("s9_d") as v:
            wipe(self, 0.5)
            cmd = role_card("Command", "the request\nas an object", C_FRAUD, 2.8, 26, 18).move_to(LEFT * 4.4 + UP * 1.2)
            cor = role_card("Chain of Responsibility", "who handles it", C_REQ, 3.6, 26, 18).move_to(RIGHT * 3.4 + UP * 1.2)
            self.play(FadeIn(cmd, shift=UP * 0.2))
            self.wait_until(v, 0.35)
            self.play(FadeIn(cor, shift=UP * 0.2))
            self.wait_until(v, 0.62)
            boxes, arrows = chain_row([LEAD, MGR, DIRR], y=-1.8, w=2.2, gap=0.7, x=0.9, size=18, rule_size=14)
            self.play(FadeIn(boxes), FadeIn(arrows), run_time=0.5)
            obj = chip("ApproveCommand", C_FRAUD, 18).next_to(boxes[0], LEFT, buff=0.4)
            self.play(FadeIn(obj, shift=RIGHT * 0.2))
            self.play(obj.animate.next_to(boxes[1], UP, buff=0.15), run_time=0.9)
            tog = T("they work well together", 22, OK).next_to(obj, UP, buff=0.2)
            self.play(FadeIn(tog))

        with self.voice("s9_e") as v:
            wipe(self, 0.4)
            cp = VGroup(T("A decorator always passes it on.", 40, FG, weight=BOLD, t2c={"always passes it on.": C_SEND}),
                        T("A chain decides who stops it.", 40, FG, weight=BOLD, t2c={"who stops it.": C_REQ}))
            cp.arrange(DOWN, buff=0.35)
            self.play(Write(cp[0]), run_time=1.0)
            self.play(Write(cp[1]), run_time=1.0)
        self.wait(0.8)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 10: When to use it, when not, recap
# ═════════════════════════════════════════════════════════════════════
class S10Recap(VoiceScene):
    def construct(self):
        with self.voice("s10_a") as v:
            head = T("Use it when…", 34, OK, weight=BOLD).to_edge(UP, buff=0.6).to_edge(LEFT, buff=0.8)
            self.play(FadeIn(head))
            items = ["several objects might handle a request,\nand the sender shouldn't care which",
                     "the set of handlers, or their order,\nchanges by configuration",
                     "you want to test each rule on its own"]
            rows = VGroup(*[VGroup(check(30), T(t, 24, FG, line_spacing=1.0)).arrange(RIGHT, buff=0.25, aligned_edge=UP)
                            for t in items]).arrange(DOWN, aligned_edge=LEFT, buff=0.4)
            rows.next_to(head, DOWN, buff=0.45).align_to(head, LEFT)
            for k, f in enumerate([0.05, 0.4, 0.75]):
                self.wait_until(v, f)
                self.play(FadeIn(rows[k], shift=RIGHT * 0.2), run_time=0.5)

        with self.voice("s10_b") as v:
            wipe(self, 0.5)
            head = T("Skip it when…", 34, DIM, weight=BOLD).to_edge(UP, buff=0.6).to_edge(LEFT, buff=0.8)
            self.play(FadeIn(head))
            items = [("there's always one obvious receiver", "just call it"),
                     ("the rules are a simple lookup", "use a map"),
                     ("a lost request would be dangerous", "end with a link that always answers")]
            rows = VGroup(*[VGroup(cross(30, DIM), T(a, 24, FG), T("→ " + b, 22, C_REQ)).arrange(RIGHT, buff=0.25)
                            for a, b in items]).arrange(DOWN, aligned_edge=LEFT, buff=0.45)
            rows.next_to(head, DOWN, buff=0.5).align_to(head, LEFT)
            for k, f in enumerate([0.05, 0.35, 0.6]):
                self.wait_until(v, f)
                self.play(FadeIn(rows[k], shift=RIGHT * 0.2), run_time=0.5)

        with self.voice("s10_c") as v:
            wipe(self, 0.5)
            steps = [("if / else ladder: the sender knows everyone", C_BAD),
                     ("each handler: one rule, one neighbor", C_MGR),
                     ("handle it, or hand it on", C_REQ),
                     ("the chain is built from outside", C_SEND),
                     ("its end always answers", C_CFO)]
            col = VGroup(*[chip(t, c, 24, mono=False, fill=0.12) for t, c in steps]).arrange(DOWN, buff=0.38)
            col.move_to(UP * 0.1)
            ars = VGroup(*[arrow(a.get_bottom(), b.get_top(), GREY_B, 2.5, buff=0.04, tip=0.14)
                           for a, b in zip(col[:-1], col[1:])])
            self.play(FadeIn(col[0]))
            self.play(FadeIn(cross(30).next_to(col[0], RIGHT, buff=0.2)))
            for k, f in enumerate([0.3, 0.42, 0.6, 0.8]):
                self.wait_until(v, f)
                self.play(GrowArrow(ars[k]), FadeIn(col[k + 1], shift=DOWN * 0.1), run_time=0.5)

        with self.voice("s10_d") as v:
            wipe(self, 0.5)
            boxes, arrows = chain_row([LEAD, MGR, DIRR], y=1.0, w=2.4, gap=0.8, x=0)
            self.play(FadeIn(boxes), FadeIn(arrows), run_time=0.5)
            cp = T("Handle it, or hand it on.", 48, FG, weight=BOLD, t2c={"Handle it,": C_MGR, "hand it on.": C_REQ})
            cp.move_to(DOWN * 1.3)
            self.play(Write(cp), run_time=1.3)
        self.wait(1.5)
        self.clear_all()


SCENES = ["S1Hook", "S2Support", "S3Ladder", "S4Breaks", "S5Insight", "S6Build", "S7Design", "S8Filters",
          "S9VsDecorator", "S10Recap"]
