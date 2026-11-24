"""Large Class — narrated explainer (ManimCE + qwen-tts voiceover).

Render one scene:   LESSON=large-class .venv/bin/manim -ql --disable_caching --media_dir media/large-class \
                        lessons/large-class/video.py S1Hook
Render everything:  LESSON=large-class ./render.sh [l|m|h|k]
Code strings are byte-identical copies of lessons/large-class/outline.md.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # repo root: components.py, lesson.py
from components import *

# ═════════════════════════════════════════════════════════════════════
# Lesson palette (outline.md): one color per responsibility, everywhere
# ═════════════════════════════════════════════════════════════════════
C_GOD = "#FF6F61"       # the God class / pain (bad)
C_VENUE = "#58C4DD"     # venue (c1)
C_TICKET = "#F4B400"    # tickets / box office (c4)
C_MAIL = "#9A72AC"      # mail (c5)
C_POSTER = "#9CC3FF"    # posters / export (c6)
C_FEST = "#83C167"      # festival (c2)
C_GOOD = "#83C167"      # done / well-shaped (good)
C_EMPH = HILITE         # emphasis (hl)
C_AUTH, C_AVATAR, C_NEWS, C_EXPORT = C_TICKET, C_VENUE, C_MAIL, C_POSTER
GROUP_COLORS = [C_VENUE, C_TICKET, C_MAIL, C_POSTER]

# ═════════════════════════════════════════════════════════════════════
# Code (copied byte-for-byte from outline.md)
# ═════════════════════════════════════════════════════════════════════
CODE_GOD = '''class ConcertManager {
    private String venueName;
    private String venueAddress;
    private int venueCapacity;
    private double ticketPrice;
    private int ticketsSold;
    private String mailHost;
    private String mailSender;
    private String posterTemplate;

    void sellTicket(String buyer) { ... }
    void refund(String buyer) { ... }
    boolean isSoldOut() { ... }
    double revenue() { ... }
    void sendReminders() { ... }
    void sendNewsletter() { ... }
    String renderPoster() { ... }
    String directions() { ... }
}'''

CODE_TEST = '''@Test
void refundGivesMoneyBack() {
    ConcertManager m = new ConcertManager(
        "Blue Hall", "12 Dock Road", 300,
        25.0, "smtp.example.com", "noreply@example.com",
        "poster.html");
    m.sellTicket("ana");
    m.refund("ana");
    assertEquals(0.0, m.revenue());
}'''

CODE_EXTRACTED = '''record Venue(String name, String address, int capacity) {}

class BoxOffice {
    private final Venue venue;
    private final double price;
    private int sold;

    BoxOffice(Venue venue, double price) {
        this.venue = venue;
        this.price = price;
    }

    void sell(String buyer) { ... }
    boolean isSoldOut() { return sold >= venue.capacity(); }
    double revenue() { return sold * price; }
}'''

CODE_CONCERT = '''class Concert {
    private final Venue venue;
    private final BoxOffice boxOffice;
    private final ConcertMailer mailer;

    void sellTicket(String buyer) {
        boxOffice.sell(buyer);
        mailer.sendConfirmation(buyer);
    }
}'''

CODE_LEFTOVER = '''// left behind in Concert: it only reads BoxOffice's data
double revenue() {
    return boxOffice.getSold() * boxOffice.getPrice();
}'''

CODE_FLAG = '''class Concert {
    private boolean isFestival;
    private List<String> stages;    // festivals only
    private int campingSpots;       // festivals only

    double ticketPrice() {
        return isFestival ? basePrice + campingFee() : basePrice;
    }
}'''

CODE_FESTIVAL = '''class Festival extends Concert {
    private List<String> stages;
    private int campingSpots;

    @Override
    double ticketPrice() {
        return super.ticketPrice() + campingFee();
    }
}'''

CODE_INTERFACE = '''interface TicketSales {
    void sellTicket(String buyer);
    boolean isSoldOut();
}

class CheckoutPage {
    private final TicketSales sales;
}'''

CODE_USER_SERVICE = '''class UserService {
    User register(String email, String password) { ... }
    Session login(String email, String password) { ... }
    void resetPassword(String email) { ... }
    void uploadAvatar(User user, byte[] image) { ... }
    byte[] resizeImage(byte[] image, int size) { ... }
    void sendNewsletter(List<User> users) { ... }
    String exportPersonalData(User user) { ... }
}'''

CODE_FACADE = '''class TicketingFacade {
    private final BoxOffice boxOffice;
    private final ConcertMailer mailer;
    private final Poster poster;

    void sell(String buyer) { boxOffice.sell(buyer); }
    void remind()           { mailer.sendReminders(); }
    String poster()         { return poster.render(); }
}'''

# CODE_GOD line groups: (field lines, method lines) for venue, tickets, mail, posters.
GOD_GROUPS = [([1, 2, 3], [17]), ([4, 5], [10, 11, 12, 13]), ([6, 7], [14, 15]), ([8], [16])]
GROUP_NAMES = ["venue", "tickets", "mail", "posters"]
FIELDS = ["venueName", "venueAddress", "venueCapacity", "ticketPrice", "ticketsSold", "mailHost", "mailSender",
          "posterTemplate"]
FIELD_COLORS = [C_VENUE] * 3 + [C_TICKET] * 2 + [C_MAIL] * 2 + [C_POSTER]
METHODS = ["sellTicket()", "refund()", "isSoldOut()", "revenue()", "sendReminders()", "sendNewsletter()",
           "renderPoster()", "directions()"]
METHOD_COLORS = [C_TICKET] * 4 + [C_MAIL] * 2 + [C_POSTER, C_VENUE]


# ═════════════════════════════════════════════════════════════════════
# Lesson-only helpers
# ═════════════════════════════════════════════════════════════════════
def place_top(m, x_left, top):
    return m.move_to([x_left + m.width / 2, top - m.height / 2, 0])


def person(color=FG, scale=1.0):
    head = Circle(radius=0.28).set_stroke(color, 4).set_fill(BG, 1)
    body = Line(ORIGIN, DOWN * 0.9).set_stroke(color, 4).next_to(head, DOWN, buff=0)
    arms = Line(LEFT * 0.45, RIGHT * 0.45).set_stroke(color, 4).move_to(body.get_top() + DOWN * 0.3)
    legs = VGroup(Line(body.get_bottom(), body.get_bottom() + DOWN * 0.6 + LEFT * 0.3),
                  Line(body.get_bottom(), body.get_bottom() + DOWN * 0.6 + RIGHT * 0.3)).set_stroke(color, 4)
    return VGroup(head, body, arms, legs).scale(scale)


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


def tray(title, color, w=2.9, h=2.0):
    box = RoundedRectangle(width=w, height=h, corner_radius=0.12).set_fill(color, 0.08).set_stroke(color, 2.5)
    t = T(title, 20, color, weight=BOLD).move_to(box.get_top() + DOWN * 0.28)
    g = VGroup(box, t)
    g.box, g.title = box, t
    return g


def color_members(uml, colors):
    for m, c in zip(uml.members, colors):
        m.set_color(c)
    return uml


def file_tile(name, color=C_GOD, w=3.6, h=1.0):
    r = RoundedRectangle(width=w, height=h, corner_radius=0.1).set_fill(PANEL, 1).set_stroke(color, 2.5)
    return VGroup(r, C(name, 18, color, weight=BOLD).move_to(r))


# ═════════════════════════════════════════════════════════════════════
# Scene 1 — Hook: ask Dave
# ═════════════════════════════════════════════════════════════════════
class S1Hook(VoiceScene):
    def construct(self):
        dave = person(FG).move_to([0, 0.1, 0])
        name = T("Dave", 26, FG, weight=BOLD).next_to(dave, DOWN, buff=0.2)
        jobs = VGroup(*[chip(t, c, 20, mono=False, fill=0.14) for t, c in
                        [("box office", C_TICKET), ("mailing list", C_MAIL), ("posters", C_POSTER),
                         ("the building", C_VENUE)]])
        spots = [[-3.2, 1.6, 0], [3.2, 1.6, 0], [-3.2, -1.4, 0], [3.2, -1.4, 0]]
        for j, p in zip(jobs, spots):
            j.move_to(p)

        with self.voice("s1_a") as v:
            self.play(FadeIn(dave, shift=UP * 0.2), FadeIn(name))
            for k, frac in enumerate([0.3, 0.45, 0.6, 0.78]):
                self.wait_until(v, frac)
                self.play(FadeIn(jobs[k], shift=(ORIGIN - np.array(spots[k])) * 0.05), run_time=0.45)

        with self.voice("s1_b") as v:
            self.play(jobs.animate.scale(0.85).shift(DOWN * 0.15), run_time=0.4)
            qs = ["Can I get a refund?", "Did the reminder go out?", "Where's the fire exit?"]
            qpos = [[-4.9, 3.2, 0], [4.9, 3.2, 0], [0, 3.3, 0]]
            bubbles, arrows_ = VGroup(), VGroup()
            for k, (q, p) in enumerate(zip(qs, qpos)):
                self.wait_until(v, 0.08 + 0.17 * k)
                b = card("?", [q], C_EMPH, width=2.9, size=17).move_to(p)
                a = arrow(b.get_bottom(), dave[0].get_top() + (LEFT * 0.3 if k == 0 else RIGHT * 0.3 if k == 1 else 0),
                          C_EMPH, 2.5, buff=0.12)
                bubbles.add(b)
                arrows_.add(a)
                self.play(FadeIn(b, shift=DOWN * 0.15), GrowArrow(a), run_time=0.5)
            self.wait_until(v, 0.7)
            sign = chip("on holiday", C_GOD, 22, mono=False).move_to(dave.get_center() + RIGHT * 0.05)
            self.play(FadeIn(sign, scale=1.3), *[a for j in jobs for a in chip_alpha(j, 0.3, 0.14)],
                      dave.animate.set_stroke(opacity=0.3), run_time=0.7)
            stuck = T("nothing moves", 24, C_GOD, weight=BOLD).to_edge(DOWN, buff=0.5)
            self.play(FadeIn(stuck))

        with self.voice("s1_c") as v:
            self.play(FadeOut(VGroup(dave, name, jobs, bubbles, arrows_, sign, stuck)), run_time=0.6)
            uml = UMLClass("ConcertManager", FIELDS[:4] + METHODS[:4], color=C_GOD, size=20).move_to([0, 0.2, 0])
            for m in uml.members:
                m.set_opacity(0)
            self.play(FadeIn(uml.box), FadeIn(uml.title), FadeIn(uml.submobjects[1]))
            self.add(uml)
            for k in range(len(uml.members)):
                self.play(uml.members[k].animate.set_opacity(1), run_time=0.25)
            self.wait_until(v, 0.55)
            big = UMLClass("ConcertManager", FIELDS + METHODS, color=C_GOD, size=20).move_to([0, 0.0, 0])
            color_members(big, FIELD_COLORS + METHOD_COLORS)
            self.play(ReplacementTransform(uml, big), run_time=1.2)
            dave2 = T("“the Dave of the code base”", 22, DIM).next_to(big, RIGHT, buff=0.4)
            self.play(FadeIn(dave2))

        with self.voice("s1_d") as v:
            self.play(FadeOut(VGroup(big, dave2)), run_time=0.6)
            title = title_card("Large Class", "One class, one job.")
            self.play(Write(title[0]), run_time=1.1)
            self.play(FadeIn(title[1], shift=UP * 0.2))
            agenda = VGroup(*[chip(s, DIM, 18, mono=False, fill=0.08) for s in
                              ["what it looks like", "why it hurts", "how to spot it", "one job per class"]])
            agenda.arrange(RIGHT, buff=0.3).next_to(title, DOWN, buff=0.7)
            self.wait_until(v, 0.35)
            self.play(LaggedStart(*[FadeIn(a, shift=UP * 0.15) for a in agenda], lag_ratio=0.5),
                      run_time=max(1.0, v.remaining * 0.8))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 2 — What it looks like: four in-trays on one desk
# ═════════════════════════════════════════════════════════════════════
class S2Looks(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_GOD, 17)
        place_top(code, -6.9, 3.5)
        fboxes = VGroup(*[code.line_box(f[0], color=c, opacity=0.2, j=f[-1]) for (f, _), c in zip(GOD_GROUPS, GROUP_COLORS)])
        mboxes = VGroup(*[VGroup(*[code.line_box(i, color=c, opacity=0.2) for i in m]) for (_, m), c in
                          zip(GOD_GROUPS, GROUP_COLORS)])
        trays = VGroup(*[tray(n, c, w=3.1, h=2.5) for n, c in zip(GROUP_NAMES, GROUP_COLORS)])
        trays.arrange_in_grid(2, 2, buff=(0.3, 0.35)).move_to([3.65, 0.1, 0])
        fitems, mitems = [], []
        for k, ((fl, ml), t) in enumerate(zip(GOD_GROUPS, trays)):
            names = [FIELDS[i - 1] for i in fl] + [METHODS[i - 10] for i in ml]
            g = VGroup(*[C(n, 15, GROUP_COLORS[k]) for n in names]).arrange(DOWN, buff=0.08, aligned_edge=LEFT)
            g.next_to(t.title, DOWN, buff=0.15)
            fitems.append(g[:len(fl)])
            mitems.append(g[len(fl):])

        def src(i):
            ln = CODE_GOD.split("\n")[i]
            name = ln.split("(")[0].split()[-1].rstrip(";")
            return tok(code, i, name)

        with self.voice("s2_a") as v:
            self.play(FadeIn(code.bg), show_lines(code, range(len(code.lines)), lag=0.04), run_time=1.6)
            self.remove(*code.lines)
            self.add(code)
            self.wait_until(v, 0.6)
            dots = VGroup(*[tok_box(code, i, "...", DIM, opacity=0.15) for i in range(10, 18)])
            self.play(LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.08), run_time=0.8)

        with self.voice("s2_b") as v:
            self.play(FadeOut(dots), run_time=0.3)
            for k, frac in enumerate([0.12, 0.45, 0.68, 0.86]):
                self.wait_until(v, frac)
                fl = GOD_GROUPS[k][0]
                self.play(FadeIn(fboxes[k]), FadeIn(trays[k]),
                          *[TransformFromCopy(src(i), it) for i, it in zip(fl, fitems[k])], run_time=0.6)

        with self.voice("s2_c") as v:
            for k, frac in zip([1, 2, 3, 0], [0.05, 0.45, 0.75, 0.9]):
                self.wait_until(v, frac)
                ml = GOD_GROUPS[k][1]
                self.play(FadeIn(mboxes[k]), *[TransformFromCopy(src(i), it) for i, it in zip(ml, mitems[k])],
                          run_time=0.5)

        with self.voice("s2_d") as v:
            desk = T("Dave's desk: four in-trays", 22, FG, weight=BOLD).next_to(trays, UP, buff=0.2)
            self.play(FadeIn(desk, shift=DOWN * 0.1))
            self.play(LaggedStart(*[Indicate(t, scale_factor=1.04, color=GROUP_COLORS[k]) for k, t in enumerate(trays)],
                                  lag_ratio=0.2), run_time=1.2)

        with self.voice("s2_e") as v:
            self.play(FadeOut(VGroup(trays, *fitems, *mitems, desk)), run_time=0.5)
            d = card("Large Class", ["a class that's trying", "to do too much"], C_GOD, width=4.2, size=22)
            d.move_to([3.9, 1.0, 0])
            self.play(FadeIn(d, shift=LEFT * 0.2))
            self.wait_until(v, 0.55)
            g = chip("a.k.a. God class", C_GOD, 22, mono=False).next_to(d, DOWN, buff=0.4)
            sub = T("knows everything, does everything", 20, DIM).next_to(g, DOWN, buff=0.25)
            self.play(FadeIn(g, scale=1.15), FadeIn(sub))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 3 — Why it hurts
# ═════════════════════════════════════════════════════════════════════
class S3Hurts(VoiceScene):
    def construct(self):
        costs = VGroup(*[chip(t, C_GOD, 17, mono=False) for t in
                         ["hard to read", "changes collide", "heavy tests", "no reuse"]])
        costs.arrange(RIGHT, buff=0.25).to_edge(DOWN, buff=0.35)

        with self.voice("s3_a") as v:
            code = CodeBlock(CODE_GOD, 13)
            place_top(code, -6.6, 3.5)
            self.play(FadeIn(code), FadeIn(costs[0], shift=UP * 0.15))
            win = Rectangle(width=code.width + 0.2, height=1.0).set_stroke(C_EMPH, 3).move_to(code.get_top() + DOWN * 0.6)
            cap = T("one change,\nscroll past everything", 22, C_EMPH, line_spacing=1.0).move_to([3.8, 1.0, 0])
            self.wait_until(v, 0.45)
            self.play(Create(win), FadeIn(cap))
            self.play(win.animate.move_to(code.get_bottom() + UP * 0.6), run_time=max(1.0, v.remaining - 0.6),
                      rate_func=linear)

        with self.voice("s3_b") as v:
            self.play(FadeOut(VGroup(code, win, cap)), FadeIn(costs[1], shift=UP * 0.15))
            f = file_tile("ConcertManager.java", w=4.6, h=1.1).move_to([0, -0.6, 0])
            prs = VGroup(*[card("Pull request", [t], c, width=3.4, size=18) for t, c in
                           [("add refunds", C_TICKET), ("new mail provider", C_MAIL), ("poster redesign", C_POSTER)]])
            prs.arrange(RIGHT, buff=0.4).move_to([0, 2.2, 0])
            self.play(FadeIn(f))
            for k, frac in enumerate([0.05, 0.25, 0.45]):
                self.wait_until(v, frac)
                self.play(FadeIn(prs[k], shift=DOWN * 0.2), run_time=0.45)
            self.wait_until(v, 0.6)
            ars = VGroup(*[arrow(p.get_bottom(), f.get_top(), p[0].get_stroke_color(), 3, buff=0.12) for p in prs])
            self.play(LaggedStart(*[GrowArrow(a) for a in ars], lag_ratio=0.2), run_time=0.8)
            self.wait_until(v, 0.85)
            mc = chip("merge conflict", C_GOD, 22, mono=False).next_to(f, DOWN, buff=0.35)
            self.play(Flash(f, color=C_GOD, line_length=0.4, num_lines=12), FadeIn(mc, scale=1.3))

        with self.voice("s3_c") as v:
            self.play(FadeOut(VGroup(prs, ars, f, mc)), FadeIn(costs[2], shift=UP * 0.15))
            test = CodeBlock(CODE_TEST, 17).move_to([-1.0, 0.7, 0])
            self.play(FadeIn(test.bg), show_lines(test, range(len(test.lines)), lag=0.06), run_time=1.2)
            self.remove(*test.lines)
            self.add(test)
            self.wait_until(v, 0.6)
            bad = VGroup(tok_box(test, 4, '"smtp.example.com", "noreply@example.com"', C_GOD),
                         tok_box(test, 5, '"poster.html"', C_GOD))
            lab = T("a mail server\nto test a refund", 22, C_GOD, weight=BOLD, line_spacing=1.0)
            lab.next_to(test, RIGHT, buff=0.35).set_y(test.lines[4].get_y())
            self.play(FadeIn(bad), FadeIn(lab, shift=LEFT * 0.15))

        with self.voice("s3_d") as v:
            about = test.line_box(6, color=C_GOOD, opacity=0.2, j=8)
            al = T("what the test\nis really about", 20, C_GOOD, line_spacing=1.0).next_to(test, RIGHT, buff=0.35)
            al.set_y(test.lines[7].get_y())
            self.wait_until(v, 0.15)
            self.play(FadeIn(about), FadeIn(al))
            self.wait_until(v, 0.6)
            self.play(Indicate(bad, color=C_GOD, scale_factor=1.05))

        with self.voice("s3_e") as v:
            self.play(FadeOut(VGroup(test, bad, lab, about, al)), FadeIn(costs[3], shift=UP * 0.15))
            box = chip("box office", C_TICKET, 22, mono=False).move_to([-3.4, 1.0, 0])
            post = chip("posters", C_POSTER, 22, mono=False).move_to([-3.4, -0.4, 0])
            chain = Line(box.get_bottom(), post.get_top(), stroke_color=GREY_B, stroke_width=5)
            second = card("Second venue", ["wants: box office"], C_VENUE, width=3.6, size=20).move_to([3.4, 0.6, 0])
            self.play(FadeIn(box), FadeIn(post), Create(chain), FadeIn(second))
            self.wait_until(v, 0.3)
            pair = VGroup(box, post, chain)
            self.play(pair.animate.next_to(second, LEFT, buff=0.5), run_time=1.0)
            self.wait_until(v, 0.7)
            att = T("comes with the posters attached", 22, C_GOD).next_to(pair, DOWN, buff=0.35)
            self.play(FadeIn(att), Indicate(post, color=C_GOD))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 4 — How to spot it: five signals
# ═════════════════════════════════════════════════════════════════════
class S4Spotting(VoiceScene):
    def construct(self):
        head = T("Five signals", 32, FG, weight=BOLD).to_edge(UP, buff=0.4).to_edge(LEFT, buff=0.6)
        rows = checklist(["Groups of fields:\nshared prefixes", "Methods use only\nsome fields",
                          "Vague name:\nManager, Helper", "Many reasons\nto change", "Heavy tests:\nbig setup, mocks"])
        rows.next_to(head, DOWN, buff=0.4).align_to(head, LEFT)
        cx = 3.2
        foc = VGroup()

        def focus(k):
            return [a for j in range(k) for a in row_alpha(rows[j], 0.35)]

        with self.voice("s4_a") as v:
            self.play(FadeIn(head, shift=DOWN * 0.2))

        with self.voice("s4_b") as v:
            self.play(FadeIn(rows[0], shift=RIGHT * 0.2))
            cols = VGroup()
            for k, idx in enumerate([[0, 1, 2], [3, 4], [5, 6], [7]]):
                g = VGroup(*[C(FIELDS[i], 22, FIELD_COLORS[i]) for i in idx]).arrange(DOWN, buff=0.14, aligned_edge=LEFT)
                cols.add(g)
            cols.arrange_in_grid(2, 2, buff=(0.7, 0.6), cell_alignment=LEFT).move_to([cx, 0.4, 0])
            self.wait_until(v, 0.3)
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.1) for c in cols], lag_ratio=0.25), run_time=1.2)
            pre = VGroup(*[tok_underline_text(c[0], n) for c, n in zip(cols, ["venue", "ticket", "mail", "poster"])])
            self.play(Create(pre))
            foc = VGroup(cols, pre)

        with self.voice("s4_c") as v:
            self.play(*focus(1), FadeIn(rows[1], shift=RIGHT * 0.2), FadeOut(foc))
            x0, dx, y0, dy = 2.15, 0.6, 2.1, 0.5
            mlabels = VGroup(*[C(m, 16, c).move_to([x0 - 0.35, y0 - dy * r, 0], aligned_edge=RIGHT)
                               for r, (m, c) in enumerate(zip(METHODS, METHOD_COLORS))])
            hdr = VGroup(*[Square(0.22).set_fill(c, 0.8).set_stroke(width=0).move_to([x0 + dx * k, y0 + 0.5, 0])
                           for k, c in enumerate(FIELD_COLORS)])
            ht = T("fields", 16, DIM).next_to(hdr, UP, buff=0.12)
            uses = {0: [3, 4, 2], 1: [3, 4], 2: [4, 2], 3: [3, 4], 4: [5, 6, 0], 5: [5, 6], 6: [7, 0], 7: [0, 1]}
            dots = VGroup()
            for r, cs in uses.items():
                for c in cs:
                    dots.add(Dot([x0 + dx * c, y0 - dy * r, 0], radius=0.09, color=FIELD_COLORS[c]))
            self.wait_until(v, 0.2)
            self.play(FadeIn(mlabels), FadeIn(hdr), FadeIn(ht), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(d, scale=1.5) for d in dots], lag_ratio=0.04), run_time=1.4)
            self.wait_until(v, 0.72)
            isl = VGroup()
            for (r0, r1, c0, c1), col in zip([(0, 3, 3, 4), (4, 5, 5, 6), (6, 6, 7, 7)], [C_TICKET, C_MAIL, C_POSTER]):
                w = dx * (c1 - c0) + 0.42
                h = dy * (r1 - r0) + 0.36
                isl.add(RoundedRectangle(width=w, height=h, corner_radius=0.1).set_stroke(col, 3).set_fill(opacity=0)
                        .move_to([x0 + dx * (c0 + c1) / 2, y0 - dy * (r0 + r1) / 2, 0]))
            il = T("islands", 24, C_EMPH, weight=BOLD).move_to([cx + 0.6, -2.6, 0])
            self.play(Create(isl), FadeIn(il), run_time=0.8)
            foc = VGroup(mlabels, hdr, ht, dots, isl, il)

        with self.voice("s4_d") as v:
            self.play(*focus(2), FadeIn(rows[2], shift=RIGHT * 0.2), FadeOut(foc))
            nm = C("ConcertManager", 34, C_GOD, weight=BOLD).move_to([cx, 1.0, 0])
            mb = SurroundingRectangle(VGroup(*nm[7:]), buff=0.08, color=C_EMPH, stroke_width=3)
            others = VGroup(*[C(n, 22, DIM) for n in ["OrderProcessor", "PaymentHelper", "AppUtils"]])
            others.arrange(RIGHT, buff=0.4).next_to(nm, DOWN, buff=0.5)
            desc = T("“manages concerts and tickets and mail and posters”", 18, FG).next_to(others, DOWN, buff=0.5)
            self.play(FadeIn(nm))
            self.wait_until(v, 0.25)
            self.play(Create(mb), FadeIn(others))
            self.wait_until(v, 0.6)
            self.play(FadeIn(desc))
            foc = VGroup(nm, mb, others, desc)

        with self.voice("s4_e") as v:
            self.play(*focus(3), FadeIn(rows[3], shift=RIGHT * 0.2), FadeOut(foc))
            cls = chip("ConcertManager", C_GOD, 24).move_to([cx, -0.6, 0])
            chs = VGroup(*[chip(t, c, 18, mono=False, fill=0.14) for t, c in
                           [("ticket rules", C_TICKET), ("email", C_MAIL), ("posters", C_POSTER)]])
            chs.arrange(RIGHT, buff=0.3).move_to([cx, 1.6, 0])
            ars = VGroup(*[arrow(c.get_bottom(), cls.get_top(), c[0].get_stroke_color(), 3, buff=0.1) for c in chs])
            self.play(FadeIn(cls))
            self.play(LaggedStart(*[AnimationGroup(FadeIn(c), GrowArrow(a)) for c, a in zip(chs, ars)], lag_ratio=0.3),
                      run_time=1.2)
            self.wait_until(v, 0.6)
            dc = T("Divergent Change\n(Shotgun Surgery lesson)", 20, DIM, line_spacing=1.0).next_to(cls, DOWN, buff=0.35)
            self.play(FadeIn(dc))
            foc = VGroup(cls, chs, ars, dc)

        with self.voice("s4_f") as v:
            self.play(*focus(4), FadeIn(rows[4], shift=RIGHT * 0.2), FadeOut(foc))
            setup = VGroup(*[RoundedRectangle(width=3.6 - 0.25 * (k % 3), height=0.14, corner_radius=0.05)
                             .set_fill(GREY_B, 0.6).set_stroke(width=0) for k in range(9)])
            setup.arrange(DOWN, buff=0.14, aligned_edge=LEFT).move_to([cx - 0.6, 0.8, 0])
            sl = T("setup", 18, DIM).next_to(setup, UP, buff=0.15).align_to(setup, LEFT)
            act = RoundedRectangle(width=1.6, height=0.14, corner_radius=0.05).set_fill(C_GOOD, 0.9).set_stroke(width=0)
            act.next_to(setup, DOWN, buff=0.35).align_to(setup, LEFT)
            al = T("the actual check", 18, C_GOOD).next_to(act, RIGHT, buff=0.2)
            mocks = VGroup(*[chip(t, C_GOD, 16, mono=False, fill=0.12) for t in ["mock mail", "mock poster", "mock db"]])
            mocks.arrange(DOWN, buff=0.15).next_to(setup, RIGHT, buff=0.4)
            self.play(FadeIn(sl), LaggedStart(*[GrowFromEdge(b, LEFT) for b in setup], lag_ratio=0.08), run_time=1.0)
            self.play(FadeIn(act), FadeIn(al), LaggedStart(*[FadeIn(m) for m in mocks], lag_ratio=0.2))
            foc = VGroup(setup, sl, act, al, mocks)

        with self.voice("s4_g") as v:
            self.play(*[a for j in range(5) for a in row_alpha(rows[j], 1.0)], FadeOut(foc), run_time=0.6)
            rule = T("Group the fields,\nand the class falls apart\nalong the seams.", 30, C_EMPH, weight=BOLD,
                     line_spacing=1.15).move_to([cx, 0.2, 0])
            self.wait_until(v, 0.2)
            self.play(Write(rule), run_time=2.0)
        self.wait(0.5)
        self.clear_all()


def tok_underline_text(text_mob, prefix, color=C_EMPH, width=4):
    """Underline the first len(prefix) glyphs of a Text/C mobject (no whitespace in identifiers)."""
    g = VGroup(*text_mob[:len(prefix)])
    y = text_mob.get_bottom()[1] - 0.05
    return Line([g.get_left()[0], y, 0], [g.get_right()[0], y, 0], stroke_color=color, stroke_width=width)


# ═════════════════════════════════════════════════════════════════════
# Scene 5 — The key insight: one reason to change (Extract Class)
# ═════════════════════════════════════════════════════════════════════
class S5ExtractClass(VoiceScene):
    def construct(self):
        god = UMLClass("ConcertManager", FIELDS + METHODS, color=C_GOD, size=21)
        color_members(god, FIELD_COLORS + METHOD_COLORS)
        god.move_to([-3.9, -0.2, 0])

        with self.voice("s5_a") as v:
            srp = card("Single Responsibility Principle", ["A class should have one reason to change."], C_EMPH,
                       width=7.6, size=24).move_to([0, 0.5, 0])
            self.play(FadeIn(srp, shift=UP * 0.2))
            self.wait_until(v, 0.5)
            self.play(Circumscribe(srp[1][1], color=C_EMPH), run_time=1.2)

        with self.voice("s5_b") as v:
            self.play(srp.animate.scale(0.55).to_corner(UR, buff=0.3), run_time=0.7)
            self.play(FadeIn(god, shift=RIGHT * 0.2))
            tag = chip("Extract Class", C_GOOD, 24, mono=False).move_to([2.6, 1.6, 0])
            self.wait_until(v, 0.25)
            self.play(FadeIn(tag, scale=1.2))

        with self.voice("s5_c") as v:
            venue = UMLClass("Venue", ["name", "address", "capacity"], color=C_VENUE, stereotype="record", size=22)
            venue.move_to([1.6, -0.2, 0])
            self.wait_until(v, 0.15)
            self.play(FadeIn(venue.box), FadeIn(venue.title), FadeIn(venue.submobjects[1]),
                      *[ReplacementTransform(god.members[i].copy(), venue.members[i]) for i in range(3)], run_time=1.2)
            self.add(venue)
            self.play(*[god.members[i].animate.set_opacity(0.2) for i in range(3)], run_time=0.4)

        with self.voice("s5_d") as v:
            box = UMLClass("BoxOffice", ["venue", "price", "sold", "sell()", "isSoldOut()", "revenue()"],
                           color=C_TICKET, size=22)
            box.move_to([4.9, -0.6, 0])
            color_members(box, [C_VENUE, FG, FG, C_TICKET, C_TICKET, C_TICKET])
            src = [3, 4, 8, 10, 11]  # ticketPrice, ticketsSold, sellTicket, isSoldOut, revenue (god member idx)
            dst = [1, 2, 3, 4, 5]
            self.wait_until(v, 0.1)
            self.play(FadeIn(box.box), FadeIn(box.title), FadeIn(box.submobjects[1]),
                      *[ReplacementTransform(god.members[s].copy(), box.members[d]) for s, d in zip(src, dst)],
                      run_time=1.3)
            self.play(FadeIn(box.members[0]),
                      *[god.members[i].animate.set_opacity(0.2) for i in [3, 4, 8, 10, 11]], run_time=0.5)
            self.add(box)
            ref = arrow(box.box.get_left() + UP * 0.6, venue.box.get_right() + DOWN * 0.2, C_VENUE, 2.5)
            self.play(GrowArrow(ref))
            self.wait_until(v, 0.7)
            refund = god.members[9]
            self.play(Indicate(refund, color=C_TICKET), run_time=0.8)

        with self.voice("s5_e") as v:
            self.play(FadeOut(VGroup(god, venue, box, ref, tag, srp)), run_time=0.6)
            code = CodeBlock(CODE_EXTRACTED, 14)
            place_top(code, -6.9, 3.4)
            self.play(FadeIn(code), run_time=0.8)
            dave = person(FG, 0.7).move_to([3.4, 1.4, 0])
            team = VGroup(*[VGroup(person(c, 0.6), T(t, 16, c)).arrange(DOWN, buff=0.12) for t, c in
                            [("box office", C_TICKET), ("mail", C_MAIL), ("posters", C_POSTER)]])
            team.arrange(RIGHT, buff=0.5).move_to([3.9, -0.9, 0])
            self.wait_until(v, 0.15)
            self.play(FadeIn(dave), FadeIn(T("Dave", 16, FG).next_to(dave, RIGHT, buff=0.15)))
            self.play(LaggedStart(*[FadeIn(t, shift=UP * 0.2) for t in team], lag_ratio=0.3), run_time=1.2)
            self.wait_until(v, 0.7)
            cap = T("One class, one job.", 34, C_EMPH, weight=BOLD).move_to([3.9, -3.0, 0])
            self.play(Write(cap), run_time=1.0)
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 6 — What stays behind: delegate, then move behavior home
# ═════════════════════════════════════════════════════════════════════
class S6Behind(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_CONCERT, 20)
        place_top(code, -6.8, 2.9)
        parts = VGroup(*[chip(n, c, 20, fill=0.14) for n, c in
                         [("Venue", C_VENUE), ("BoxOffice", C_TICKET), ("ConcertMailer", C_MAIL)]])
        parts.arrange(DOWN, buff=0.7, aligned_edge=LEFT).move_to([4.6, 0.6, 0])

        with self.voice("s6_a") as v:
            self.play(FadeIn(code), run_time=0.8)
            self.wait_until(v, 0.4)
            ars = VGroup(*[arrow([code.bg.get_right()[0], code.lines[i].get_y(), 0], p.get_left(),
                                 p[0].get_stroke_color(), 2.5, buff=0.12) for i, p in zip([1, 2, 3], parts)])
            self.play(LaggedStart(*[AnimationGroup(FadeIn(p), GrowArrow(a)) for p, a in zip(parts, ars)],
                                  lag_ratio=0.3), run_time=1.4)
            coord = T("a small coordinator", 22, C_GOOD).next_to(code, DOWN, buff=0.3).align_to(code, LEFT)
            self.play(FadeIn(coord))

        with self.voice("s6_b") as v:
            b = code.line_box(5, color=C_EMPH, opacity=0.2, j=8)
            self.play(FadeIn(b))
            self.wait_until(v, 0.35)
            self.play(Indicate(code.lines[6], color=C_TICKET), Indicate(parts[1], color=C_TICKET))
            self.wait_until(v, 0.65)
            self.play(Indicate(code.lines[7], color=C_MAIL), Indicate(parts[2], color=C_MAIL))

        with self.voice("s6_c") as v:
            self.play(FadeOut(VGroup(code, b, ars, coord)), parts.animate.arrange(RIGHT, buff=0.5).move_to([1.2, -2.4, 0]),
                      run_time=0.8)
            left = CodeBlock(CODE_LEFTOVER, 19)
            place_top(left, -6.8, 3.0)
            self.play(FadeIn(left.bg), show_lines(left, range(4)), run_time=0.9)
            self.remove(*left.lines)
            self.add(left)
            self.wait_until(v, 0.55)
            envy = VGroup(tok_box(left, 2, "boxOffice.getSold()", C_TICKET), tok_box(left, 2, "boxOffice.getPrice()", C_TICKET))
            self.play(FadeIn(envy))

        with self.voice("s6_d") as v:
            fe = chip("Feature Envy", C_GOD, 22, mono=False).next_to(left, DOWN, buff=0.35).align_to(left, LEFT)
            self.play(FadeIn(fe, shift=UP * 0.15))
            boxu = UMLClass("BoxOffice", ["price", "sold", "sell()", "isSoldOut()", "revenue()"], color=C_TICKET,
                            size=26).move_to([4.4, -0.2, 0])
            boxu.members[4].set_opacity(0)
            self.wait_until(v, 0.3)
            self.play(ReplacementTransform(parts[1], boxu), FadeOut(parts[0]), FadeOut(parts[2]), run_time=0.8)
            self.play(ReplacementTransform(VGroup(*left.lines[1:4]).copy(), boxu.members[4].copy().set_opacity(1)),
                      boxu.members[4].animate.set_opacity(1).set_color(C_GOOD), left.animate.set_opacity(0.3),
                      envy.animate.set_stroke(opacity=0.3).set_fill(opacity=0.05), run_time=1.2)
            self.remove(*[m for m in self.mobjects if m not in (left, envy, fe, boxu)])
            self.add(boxu)
            self.wait_until(v, 0.7)
            cap = T("Extract the data, then move the behavior home.", 28, C_EMPH, weight=BOLD).to_edge(DOWN, buff=0.5)
            self.play(Write(cap), run_time=1.2)
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 7 — Extract Subclass: fields only some objects use
# ═════════════════════════════════════════════════════════════════════
class S7Subclass(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_FLAG, 17)
        place_top(code, -6.8, 3.4)

        with self.voice("s7_a") as v:
            self.play(FadeIn(code), run_time=0.8)
            self.wait_until(v, 0.4)
            fb = code.line_box(2, color=C_FEST, opacity=0.2, j=3)
            self.play(FadeIn(fb))
            kinds = VGroup(chip("festival", C_FEST, 20, mono=False), chip("concert", GREY_B, 20, mono=False))
            kinds.arrange(RIGHT, buff=0.4).next_to(code, DOWN, buff=0.4).align_to(code, LEFT)
            self.wait_until(v, 0.7)
            self.play(FadeIn(kinds))

        with self.voice("s7_b") as v:
            flags = VGroup(tok_box(code, 1, "isFestival", C_GOD), tok_box(code, 6, "isFestival", C_GOD))
            self.wait_until(v, 0.1)
            self.play(FadeIn(flags))
            self.wait_until(v, 0.6)
            empty = T("empty for most concerts", 20, C_GOD).next_to(kinds, DOWN, buff=0.3).align_to(kinds, LEFT)
            self.play(FadeIn(empty), fb.animate.set_fill(GREY_B, 0.15))

        with self.voice("s7_c") as v:
            tag = chip("Extract Subclass", C_GOOD, 22, mono=False).move_to([4.6, 3.3, 0])
            sup = UMLClass("Concert", ["basePrice", "ticketPrice()"], color=GREY_B, size=24).move_to([4.6, 1.5, 0])
            sub = UMLClass("Festival", ["stages", "campingSpots", "ticketPrice()"], color=C_FEST, size=24)
            sub.move_to([4.6, -1.3, 0])
            inh = inherit_arrow(sub, sup, C_FEST, dashed=False)
            self.play(FadeIn(tag), FadeIn(sup))
            self.wait_until(v, 0.25)
            self.play(FadeIn(sub, shift=UP * 0.2), Create(inh))
            self.wait_until(v, 0.55)
            new = CodeBlock(CODE_FESTIVAL, 17)
            place_top(new, -6.8, 3.4)
            self.play(FadeOut(VGroup(flags, fb, kinds, empty)), run_time=0.3)
            morph(self, code, [(new, {8: 8})], run_time=1.2)
            gone = chip("isFestival", C_GOD, 18).next_to(new, DOWN, buff=0.4).align_to(new, LEFT)
            self.play(FadeIn(gone))
            self.play(Create(strike(gone)))

        with self.voice("s7_d") as v:
            isa = chip("only for a true is-a", C_EMPH, 20, mono=False).next_to(gone, RIGHT, buff=0.4)
            self.play(FadeIn(isa, shift=LEFT * 0.15))
            self.wait_until(v, 0.45)
            comp = T("otherwise: composition\n(see Refused Bequest)", 20, DIM, line_spacing=1.0)
            comp.next_to(VGroup(gone, isa), DOWN, buff=0.35).align_to(gone, LEFT)
            self.play(FadeIn(comp))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 8 — Extract Interface: different clients, different slices
# ═════════════════════════════════════════════════════════════════════
class S8Interface(VoiceScene):
    def construct(self):
        cls = UMLClass("ConcertManager", ["sellTicket()", "isSoldOut()", "revenue()", "exportCsv()",
                                          "sendNewsletter()", "renderPoster()"], color=C_GOD, size=26)
        color_members(cls, [C_TICKET, C_TICKET, C_TICKET, C_POSTER, C_MAIL, C_POSTER])
        cls.move_to([4.4, 0.2, 0])
        clients = VGroup(*[chip(n, GREY_A, 20, fill=0.08) for n in ["CheckoutPage", "Reports", "Marketing"]])
        clients.arrange(DOWN, buff=0.6, aligned_edge=LEFT).move_to([-5.3, 1.5, 0])
        uses = [[0, 1], [2, 3], [4]]
        lines = VGroup()
        for c, us in zip(clients, uses):
            for u in us:
                lines.add(Line(c.get_right(), cls.members[u].get_left() + LEFT * 0.15, stroke_color=GREY_B,
                               stroke_width=2))

        with self.voice("s8_a") as v:
            self.play(FadeIn(cls))
            for k, frac in enumerate([0.35, 0.6, 0.8]):
                self.wait_until(v, frac)
                ls = [l for l, (ci, _) in zip(lines, [(ci, u) for ci, us in enumerate(uses) for u in us]) if ci == k]
                self.play(FadeIn(clients[k]), *[Create(l) for l in ls], run_time=0.5)

        with self.voice("s8_b") as v:
            tag = chip("Extract Interface", C_GOOD, 22, mono=False).move_to([2.6, 3.4, 0])
            itf = UMLClass("TicketSales", ["sellTicket()", "isSoldOut()"], color=C_GOOD, stereotype="interface",
                           size=22).move_to([-1.2, 2.6, 0])
            self.play(FadeIn(tag))
            self.wait_until(v, 0.3)
            self.play(FadeIn(itf, shift=DOWN * 0.2), FadeOut(lines[0]), FadeOut(lines[1]))
            new_l = arrow(clients[0].get_right(), itf.box.get_left(), C_GOOD, 3)
            impl = DashedLine(cls.box.get_left() + UP * 0.9, itf.box.get_right(), stroke_color=C_GOOD, stroke_width=2.5)
            self.play(GrowArrow(new_l), Create(impl))
            self.wait_until(v, 0.65)
            code = CodeBlock(CODE_INTERFACE, 15)
            place_top(code, -6.9, -0.7)
            self.play(FadeIn(code, shift=UP * 0.2))

        with self.voice("s8_c") as v:
            self.wait_until(v, 0.1)
            big = T("still big", 20, C_GOD).next_to(cls, DOWN, buff=0.25)
            self.play(FadeIn(big))
            self.wait_until(v, 0.45)
            y = (cls.members[1].get_y() + cls.members[2].get_y()) / 2
            seam = DashedLine([cls.box.get_left()[0] - 0.3, y, 0], [cls.box.get_right()[0] + 0.3, y, 0],
                              stroke_color=C_EMPH, stroke_width=4)
            sl = T("the next seam", 20, C_EMPH, weight=BOLD).next_to(seam, LEFT, buff=0.15)
            self.play(Create(seam), FadeIn(sl))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 9 — Second example: the UserService
# ═════════════════════════════════════════════════════════════════════
class S9UserService(VoiceScene):
    def construct(self):
        code = CodeBlock(CODE_USER_SERVICE, 18)
        place_top(code, -6.9, 3.6)
        groups = [([1, 2, 3], C_AUTH, "security"), ([4, 5], C_AVATAR, "images"), ([6], C_NEWS, "marketing"),
                  ([7], C_EXPORT, "privacy law")]
        boxes = VGroup(*[code.line_box(g[0], color=c, opacity=0.2, j=g[-1]) for g, c, _ in groups])

        with self.voice("s9_a") as v:
            self.play(FadeIn(code.bg), FadeIn(code.lines[0]), FadeIn(code.lines[8]), run_time=0.6)

        with self.voice("s9_b") as v:
            for (idx, c, _), frac, b in zip(groups, [0.02, 0.32, 0.6, 0.75], boxes):
                self.wait_until(v, frac)
                self.play(show_lines(code, idx, lag=0.2), FadeIn(b), run_time=0.6)
            self.remove(*code.lines)
            self.add(code, boxes)

        with self.voice("s9_c") as v:
            reasons, links = VGroup(), VGroup()
            for k, ((idx, c, r), b) in enumerate(zip(groups, boxes)):
                ch = chip(r, c, 17, mono=False, fill=0.14).move_to([3.3, 3.0 - 0.62 * k, 0], aligned_edge=LEFT)
                reasons.add(ch)
                links.add(Line(b.get_right(), ch.get_left(), stroke_color=c, stroke_width=2.5))
            for k, frac in enumerate([0.3, 0.42, 0.52, 0.62]):
                self.wait_until(v, frac)
                self.play(FadeIn(reasons[k], shift=LEFT * 0.15), Create(links[k]), run_time=0.35)
            self.wait_until(v, 0.8)
            ppl = T("different people ask for them", 20, DIM).next_to(code, DOWN, buff=0.25).align_to(code, LEFT)
            self.play(FadeIn(ppl))

        with self.voice("s9_d") as v:
            specs = [("Authentication", ["register()", "login()", "resetPassword()"], C_AUTH),
                     ("AvatarStore", ["uploadAvatar()", "resizeImage()"], C_AVATAR),
                     ("Newsletter", ["sendNewsletter()"], C_NEWS),
                     ("PersonalDataExport", ["exportPersonalData()"], C_EXPORT)]
            umls = VGroup(*[UMLClass(n, ms, color=c, size=19) for n, ms, c in specs])
            umls.arrange(RIGHT, buff=0.25, aligned_edge=UP).move_to([0, -1.7, 0])
            self.play(FadeOut(ppl), run_time=0.3)
            for k, ((idx, _, _), u) in enumerate(zip(groups, umls)):
                self.play(FadeIn(u.box), FadeIn(u.title), FadeIn(u.submobjects[1]),
                          *[TransformFromCopy(code.lines[i], u.members[j]) for j, i in enumerate(idx)], run_time=0.7)
                self.add(u)
            self.wait_until(v, 0.65)
            cap = T("name the reason to change, and you've named the class", 22, C_EMPH, weight=BOLD)
            cap.to_edge(DOWN, buff=0.25)
            self.play(FadeIn(cap, shift=UP * 0.1))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 10 — Commonly confused: Long Method, Divergent Change
# ═════════════════════════════════════════════════════════════════════
class S10Confused(VoiceScene):
    def construct(self):
        xs = [-4.6, 0, 4.6]
        titles = [("Long Method", "too many steps", C_TICKET), ("Large Class", "too many jobs", C_GOD),
                  ("Divergent Change", "many reasons to change", C_MAIL)]
        heads = VGroup(*[VGroup(T(t, 26, c, weight=BOLD), T(s, 20, FG)).arrange(DOWN, buff=0.15).move_to([x, 2.6, 0])
                         for (t, s, c), x in zip(titles, xs)])

        with self.voice("s10_a") as v:
            self.play(FadeIn(heads[1]))
            self.wait_until(v, 0.5)
            self.play(FadeIn(heads[0]), FadeIn(heads[2]))

        with self.voice("s10_b") as v:
            meth = RoundedRectangle(width=1.4, height=3.0, corner_radius=0.1).set_fill(CODE_BG, 1).set_stroke(C_TICKET, 2.5)
            meth.move_to([xs[0], -0.3, 0])
            steps = VGroup(*[Line(LEFT * 0.45, RIGHT * 0.45, stroke_color=GREY_B, stroke_width=3) for _ in range(12)])
            steps.arrange(DOWN, buff=0.13).move_to(meth)
            cls = UMLClass("ConcertManager", ["tickets…", "mail…", "posters…", "venue…"], color=C_GOD, size=24)
            color_members(cls, [C_TICKET, C_MAIL, C_POSTER, C_VENUE]).move_to([xs[1], -0.3, 0])
            self.play(FadeIn(meth), LaggedStart(*[Create(s) for s in steps], lag_ratio=0.05), run_time=1.0)
            self.wait_until(v, 0.25)
            self.play(FadeIn(cls, shift=UP * 0.2))
            self.wait_until(v, 0.55)
            grow = arrow(meth.get_right(), cls.box.get_left(), C_EMPH, 3)
            gl = T("Extract Method\nmakes it bigger", 16, C_EMPH, line_spacing=1.0).next_to(grow, DOWN, buff=0.1)
            self.play(GrowArrow(grow), FadeIn(gl))
            self.wait_until(v, 0.8)
            ec = chip("then: Extract Class", C_GOOD, 18, mono=False).next_to(cls, DOWN, buff=0.35)
            self.play(FadeIn(ec))

        with self.voice("s10_c") as v:
            target = chip("one class", C_MAIL, 20, mono=False).move_to([xs[2], -1.2, 0])
            srcs = VGroup(*[chip(t, c, 15, mono=False, fill=0.12) for t, c in
                            [("tickets", C_TICKET), ("email", C_MAIL), ("posters", C_POSTER)]])
            srcs.arrange(RIGHT, buff=0.15).move_to([xs[2], 0.8, 0])
            ars = VGroup(*[arrow(s.get_bottom(), target.get_top(), s[0].get_stroke_color(), 2.5, buff=0.08) for s in srcs])
            self.play(FadeIn(target))
            self.wait_until(v, 0.4)
            self.play(LaggedStart(*[AnimationGroup(FadeIn(s), GrowArrow(a)) for s, a in zip(srcs, ars)], lag_ratio=0.3),
                      run_time=1.2)

        with self.voice("s10_d") as v:
            cap = T("Size is a symptom. Responsibilities are the cause.", 28, FG).to_edge(DOWN, buff=1.25)
            cap2 = T("Count jobs, not lines.", 32, C_EMPH, weight=BOLD).next_to(cap, DOWN, buff=0.25)
            self.play(FadeIn(cap))
            self.wait_until(v, 0.6)
            self.play(Write(cap2), run_time=1.0)
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 11 — When it's acceptable
# ═════════════════════════════════════════════════════════════════════
class S11Acceptable(VoiceScene):
    def construct(self):
        head = T("Is every big class a problem?", 32, FG, weight=BOLD).to_edge(UP, buff=0.4)

        with self.voice("s11_a") as v:
            self.play(FadeIn(head, shift=DOWN * 0.2))
            no = T("No.", 30, C_GOOD, weight=BOLD).next_to(head, DOWN, buff=0.2)
            self.play(FadeIn(no, scale=1.2))

        with self.voice("s11_b") as v:
            fb = UMLClass("FlightBooking", ["bookingRef", "passenger", "flightNumber", "from", "to", "departure",
                                            "arrival", "seat", "cabin", "fare", "bags", "status"],
                          color=C_VENUE, stereotype="record", size=20)
            color_members(fb, [C_VENUE] * 12)
            fb.move_to([-4.6, -0.7, 0])
            self.play(FadeIn(fb, shift=UP * 0.2), run_time=0.8)
            self.wait_until(v, 0.55)
            ok = VGroup(check(28), T("12 fields, one thing", 20, C_GOOD)).arrange(RIGHT, buff=0.15)
            ok.next_to(fb, RIGHT, buff=0.3).align_to(fb, UP)
            self.play(FadeIn(ok))

        with self.voice("s11_c") as v:
            code = CodeBlock(CODE_FACADE, 16)
            place_top(code, -1.6, 1.5)
            self.play(FadeOut(ok), FadeIn(code, shift=LEFT * 0.2), run_time=0.8)
            self.wait_until(v, 0.5)
            dl = VGroup(*[tok_box(code, i, n, C_GOOD) for i, n in
                          [(5, "boxOffice.sell(buyer);"), (6, "mailer.sendReminders();"), (7, "return poster.render();")]])
            self.play(LaggedStart(*[FadeIn(d) for d in dl], lag_ratio=0.2), run_time=0.8)
            wt = T("wide, but thin", 24, C_GOOD, weight=BOLD).next_to(code, DOWN, buff=0.3)
            self.play(FadeIn(wt))

        with self.voice("s11_d") as v:
            q = chip("Does it change for one reason?", C_EMPH, 24, mono=False).to_edge(DOWN, buff=0.4)
            self.wait_until(v, 0.5)
            self.play(FadeIn(q, shift=UP * 0.15))
        self.wait(0.5)
        self.clear_all()


# ═════════════════════════════════════════════════════════════════════
# Scene 12 — Recap
# ═════════════════════════════════════════════════════════════════════
class S12Recap(VoiceScene):
    def construct(self):
        def row(label, color, items):
            l = T(label, 28, color, weight=BOLD)
            cs = VGroup(*[chip(t, color, 18, mono=False, fill=0.12) for t in items]).arrange(RIGHT, buff=0.2)
            return VGroup(l, cs)

        spot = row("Spot it", C_GOD, ["field groups", "method islands", "vague names", "many reasons", "heavy tests"])
        fix1 = row("Fix it", C_GOOD, ["Extract Class", "move behavior home"])
        fix2 = row("", C_GOOD, ["Extract Subclass", "Extract Interface"])
        rows = VGroup(spot, fix1, fix2).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        lx = -6.6
        for r in rows:
            r[0].move_to([lx, r.get_y(), 0], aligned_edge=LEFT)
            r[1].move_to([lx + 2.2, r.get_y(), 0], aligned_edge=LEFT)
        rows.move_to(DOWN * 0.1)

        with self.voice("s12_a") as v:
            d = T("A large class tries to do too much.", 30, FG).to_edge(UP, buff=0.6)
            self.play(FadeIn(d, shift=DOWN * 0.2))
            self.wait_until(v, 0.25)
            self.play(FadeIn(spot[0]))
            for k, frac in enumerate([0.4, 0.52, 0.64, 0.76, 0.88]):
                self.wait_until(v, frac)
                self.play(FadeIn(spot[1][k], shift=RIGHT * 0.2), run_time=0.35)

        with self.voice("s12_b") as v:
            self.play(FadeIn(fix1[0]), FadeIn(fix1[1][0], shift=RIGHT * 0.2))
            for c, frac in zip([fix1[1][1], fix2[1][0], fix2[1][1]], [0.25, 0.5, 0.8]):
                self.wait_until(v, frac)
                self.play(FadeIn(c, shift=RIGHT * 0.2), run_time=0.4)

        with self.voice("s12_c") as v:
            self.play(FadeOut(VGroup(d, rows)), run_time=0.6)
            dave = person(FG, 0.6)
            team = VGroup(dave, *[person(c, 0.5) for c in [C_TICKET, C_MAIL, C_POSTER]]).arrange(RIGHT, buff=0.5)
            team.move_to(UP * 1.8)
            l1 = T("Split by reason to change.", 30, DIM)
            l2 = T("One class, one job.", 46, C_EMPH, weight=BOLD)
            VGroup(l1, l2).arrange(DOWN, buff=0.4).move_to(DOWN * 1.2)
            self.play(LaggedStart(*[FadeIn(p, shift=UP * 0.15) for p in team], lag_ratio=0.2), run_time=1.0)
            self.wait_until(v, 0.35)
            self.play(FadeIn(l1))
            self.wait_until(v, 0.65)
            self.play(Write(l2), run_time=1.2)
        self.wait(1.5)
        self.clear_all()


SCENES = ["S1Hook", "S2Looks", "S3Hurts", "S4Spotting", "S5ExtractClass", "S6Behind", "S7Subclass", "S8Interface",
          "S9UserService", "S10Confused", "S11Acceptable", "S12Recap"]
