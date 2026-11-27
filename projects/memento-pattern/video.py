"""Memento: narrated explainer (ManimCE + qwen-tts voiceover).

Render one scene:   PROJECT=memento-pattern .venv/bin/manim -ql --disable_caching --media_dir media/memento-pattern \
                        projects/memento-pattern/video.py S1Hook
Render everything:  PROJECT=memento-pattern ./render.sh [l|m|h|k]

Written from script.md (writing engine): each `with self.voice(key)` block is one script clip, and
`self.nb(v)` waits for that clip's next scripted beat (its cue word), so code order == script order.
Code strings are byte-identical copies of projects/memento-pattern/outline.md. Layouts: scenes.md.
The kit (Lesson base, notes, code placement) at the top of this file is self-contained.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # repo root: components.py, project.py
from components import *  # noqa: E402,F403

# ═════════════════════════════════════════════════════════════════════
# Kit (helpers local to this project)
# ═════════════════════════════════════════════════════════════════════
X0 = -6.2          # left margin
TOP = 3.45         # heading line
MX = 2.35          # margin rule x
NX = 2.65          # margin notes x
RIGHT_EDGE = 6.6

C_BAD = C3
C_GOOD = C2
SAND = "#D9A58B"
PINK = "#D99AB8"
BLUEGREY = "#8FA0B8"


def lx(m, x=X0):
    """Left-align m at x."""
    return m.shift(RIGHT * (x - m.get_left()[0]))


def heading(text, size=38):
    h = S(text, size, FG, bold=True)
    return h.move_to([X0 + h.width / 2, TOP - h.height / 2, 0])


def note(text, y, x=NX, size=22, color=PEN):
    m = margin_note(text, size)
    if color != PEN:
        m.set_color(color)
    return m.move_to([x + m.width / 2, y, 0])


def fit(m, x0, right=6.45):
    """Keep a left-aligned label inside the frame (scale down if it would cross `right`)."""
    m.shift(RIGHT * (x0 - m.get_left()[0]))
    if m.get_right()[0] > right:
        m.scale_to_fit_width(right - x0)
    return m.shift(RIGHT * (x0 - m.get_left()[0]))


def glyphs(t, full, part, nth=0):
    """Sub-glyphs of a Text built from `full` (glyph lists skip spaces)."""
    pos = -1
    for _ in range(nth + 1):
        pos = full.index(part, pos + 1)
    a = sum(1 for ch in full[:pos] if not ch.isspace())
    n = sum(1 for ch in part if not ch.isspace())
    return VGroup(*t[a:a + n])


def code(src, x=X0, top=2.7, max_w=8.3, max_h=6.2, size=18):
    cb = CodeBlock(src, font_size=size)
    k = min(1.0, max_w / cb.width, max_h / cb.height)
    cb.scale(k)
    cb.k = k
    cb.move_to([x + cb.width / 2, top - cb.height / 2, 0])
    return cb


def line_y(cb, i):
    return cb.lines[i].get_center()[1]


def tok_line(cb, i, needle, color=PEN, nth=0, width=3):
    """Straight underline under a token (precise layer), from the glyph bounds."""
    g = tok(cb, i, needle, nth)
    y = cb.lines[i].get_bottom()[1] - 0.05
    return Line([g.get_left()[0], y, 0], [g.get_right()[0], y, 0]).set_stroke(color, width)


def obox(name, color, size=20, w=None, h=0.62, mono=True):
    t = (C if mono else T)(name, size, FG, weight=BOLD)
    r = RoundedRectangle(width=w or t.width + 0.5, height=h, corner_radius=0.12)
    r.set_fill(color, 0.16).set_stroke(color, 2.6)
    return VGroup(r, t.move_to(r))


def tag(text, color=FG, size=22):
    return T(text, size, color, weight=BOLD)


def person(color=FG, s=1.0, width=2.4):
    head = Circle(0.17).set_stroke(color, width)
    body = Arc(radius=0.32, start_angle=0, angle=PI).set_stroke(color, width)
    body.next_to(head, DOWN, buff=0.04)
    return VGroup(head, body).scale(s)


def bubble(text, color=FG, size=20, w=None, tail=LEFT):
    t = T(text, size, color)
    r = RoundedRectangle(width=w or t.width + 0.4, height=t.height + 0.32, corner_radius=0.16)
    r.set_fill(PANEL, 1).set_stroke(DIM, 2)
    t.move_to(r)
    return VGroup(r, t)


class Lesson(VoiceScene):
    """Corner mark, script-ordered beats, reading holds before exits, wipes."""
    show_mark = True

    def setup(self):
        super().setup()
        self.cm = corner_mark()
        self._bi = {}
        if self.show_mark:
            self.add(self.cm)

    def nb(self, v):
        """Wait for this clip's next scripted beat (script.md order)."""
        i = self._bi.get(v.key, 0)
        self._bi[v.key] = i + 1
        if i < len(CUES.get(v.key, [])):
            self.beat(v, i)

    def others(self):
        return [m for m in self.mobjects if m is not self.cm]

    def play(self, *anims, **kw):
        if not getattr(self, "_holding", False):
            def exits(a):
                if isinstance(a, (AnimationGroup, Succession)):
                    return [m for x in a.animations for m in exits(x)]
                return [a.mobject] if isinstance(a, Animation) and getattr(a, "remover", False) else []
            leaving = [m for a in anims for m in exits(a)]
            if leaving:
                self._holding = True
                self.hold_text(leaving)
                self._holding = False
        super().play(*anims, **kw)
        seen = self.__dict__.setdefault("_seen", {})
        for m in self.mobjects:
            for x in m.get_family():
                if isinstance(getattr(x, "text", None), str) and id(x) not in seen:
                    seen[id(x)] = self.renderer.time

    def hold_text(self, ms):
        """Before removing ms, keep any text in it on screen for 0.3 s a word (min 0.8 s)."""
        seen, now = self.__dict__.get("_seen", {}), self.renderer.time
        groups, done = {}, set()
        for m in ms:
            for x in m.get_family():
                if id(x) in done or id(x) not in seen or not isinstance(getattr(x, "text", None), str):
                    continue
                done.add(id(x))
                if getattr(x, "font", "") == FONT_CODE:
                    continue
                t0 = round(seen[id(x)], 3)
                groups[t0] = groups.get(t0, 0) + len(str(getattr(x, "original_text", None) or x.text).split())
        need = max([max(0.8, 0.3 * w) + 0.1 - (now - t0) for t0, w in groups.items()] or [0.0])
        if need > 0.05:
            self._holding = True
            self.wait(need)
            self._holding = False

    def swap(self, old, new, run_time=0.6):
        """Replace a label (rolling swap) after its reading hold."""
        self.hold_text([old])
        self.play(swap_label(old, new, run_time=run_time))

    def wipe(self, run_time=0.5, keep=()):
        keep_ids = {id(x) for k in keep for x in k.get_family()}
        ms = [m for m in self.others() if id(m) not in keep_ids]
        if not ms:
            return
        self.hold_text(ms)
        for m in ms:
            for x in m.get_family():
                x.clear_updaters()
        self._holding = True
        self.play(*[FadeOut(m, shift=LEFT * 0.3) for m in ms], run_time=run_time)
        self._holding = False
        self.remove(*ms)

    def section(self, title, sub):
        card = section_card(title, sub)
        self.play(rise_in(*card))
        self.remove(*card)
        self.add(card)          # one top-level group, so slide_out(card) removes every part
        self.wait(0.6)          # reading hold for the card happens before the first clip starts
        return card

    def quick(self, *anims, **kw):
        """play() without the reading hold (for many tiny labels first shown together)."""
        self._holding = True
        self.play(*anims, **kw)
        self._holding = False

    def fade_all(self, keep=(), run_time=0.3):
        """Fade out everything except the corner mark and `keep` (code blocks plus their gutter bars)."""
        ms = [m for m in self.others() if m not in keep]
        if not ms:
            return
        self.hold_text(ms)
        for m in ms:
            for x in m.get_family():
                x.clear_updaters()
        self._holding = True
        self.play(*[FadeOut(m) for m in ms], run_time=run_time)
        self._holding = False
        self.remove(*ms)

    def end_mark(self):
        m = brand_mark(1.3).move_to(ORIGIN)
        self.remove(self.cm)
        self.play(mark_in(m))
        self.wait(1.2)
        self.play(FadeOut(m), run_time=0.8)


# ── extra kit (local to this project) ──
def serif_line(text, y, size=40, color=FG, x=X0, **kw):
    m = S(text, size, color, bold=True, **kw)
    return lx(m, x).set_y(y)


def tick(color=None, size=30):
    return C("✓", size, color or C_GOOD, weight=BOLD)


def qmark(color=PEN, size=30):
    return S("?", size, color, bold=True)


def bullet_item(text, y, x=X0, size=24, color=FG):
    dot = Dot(radius=0.055, color=PEN)
    t = T(text, size, color)
    g = VGroup(dot, t).arrange(RIGHT, buff=0.22)
    return lx(g, x).set_y(y)


def step_chain(labels, y, color=FG, size=20, x=X0, w=None, gap=0.55):
    boxes = VGroup()
    for lab in labels:
        t = T(lab, size, color, weight=BOLD)
        r = RoundedRectangle(width=w or t.width + 0.5, height=0.8, corner_radius=0.14).set_fill(PANEL, 1).set_stroke(DIM, 2)
        boxes.add(VGroup(r, t.move_to(r)))
    boxes.arrange(RIGHT, buff=gap)
    lx(boxes, x).set_y(y)
    arrows = VGroup(*[Arrow(a.get_right(), b.get_left(), buff=0.06, stroke_width=3, color=DIM, tip_length=0.14)
                      for a, b in zip(boxes[:-1], boxes[1:])])
    return boxes, arrows


def mono_chip(text, color=FG, size=18, fill=0.12):
    t = C(text, size, FG)
    r = RoundedRectangle(width=t.width + 0.36, height=t.height + 0.3, corner_radius=0.1).set_fill(color, fill).set_stroke(color, 2.2)
    return VGroup(r, t.move_to(r))


def fitw(m, w):
    if m.width > w:
        m.scale_to_fit_width(w)
    return m


def rough_circle(center, r, seed=1, color=FG, width=2.6):
    pts = [np.array(center) + r * np.array([np.cos(t), np.sin(t), 0]) for t in np.linspace(0, TAU, 40)[:-1]]
    return rough(pts, seed, color, width, closed=True)


def cross_out(mob, seed=9, color=C_BAD, s=0.22):
    """A rough X over the centre of mob (for crossing out an arrow or a ghost)."""
    c = mob.get_center()
    return VGroup(rough_line(c + np.array([-s, -s, 0]), c + np.array([s, s, 0]), seed, color=color, width=3.2),
                  rough_line(c + np.array([-s, s, 0]), c + np.array([s, -s, 0]), seed + 1, color=color, width=3.2))





# ═════════════════════════════════════════════════════════════════════
# Code (byte-for-byte from outline.md)
# ═════════════════════════════════════════════════════════════════════
# BEGIN CODE
CODE_NAIVE_GAME = '''public class Game {
    public int x;
    public int health;
    public List<Item> inventory = new ArrayList<>();
}'''

CODE_NAIVE_SLOTS = '''public class SaveSlots {
    private int x, health;
    private List<Item> inventory;

    public void save(Game game) {
        x = game.x;
        health = game.health;
        inventory = new ArrayList<>(game.inventory);
    }

    public void restore(Game game) {
        game.x = x;
        game.health = health;
        game.inventory = new ArrayList<>(inventory);
    }
}'''

CODE_CHEAT = '''game.health = 999;'''

CODE_TYPES = '''public class Game {
    public interface Save {}

    private record Checkpoint(int x, int health, List<Item> inventory)
            implements Save {}

    private int x;
    private int health;
    private List<Item> inventory = new ArrayList<>();

    // save(), restore(), moving and fighting below
}'''

CODE_SAVE = '''public Save save() {
    return new Checkpoint(x, health, inventory);   // the same list!
}'''

CODE_RESTORE = '''public void restore(Save save) {
    if (!(save instanceof Checkpoint c)) {
        throw new IllegalArgumentException("not a checkpoint");
    }
    x = c.x();
    health = c.health();
    inventory = new ArrayList<>(c.inventory());
}'''

CODE_SLOTS = '''public class SaveSlots {
    private final Deque<Game.Save> saves = new ArrayDeque<>();

    public void checkpoint(Game game) {
        saves.push(game.save());
    }

    public void restoreLast(Game game) {
        Game.Save last = saves.peek();
        if (last != null) {
            game.restore(last);
        }
    }
}'''

CODE_USE = '''slots.checkpoint(game);    // at the campfire
// ... fight, pick things up, die ...
slots.restoreLast(game);   // back at the campfire'''

CODE_SAVE_FIX = '''public Save save() {
    return new Checkpoint(x, health, List.copyOf(inventory));
}'''

CODE_ITEM = '''public record Item(String name) {}'''

CODE_CAPPED = '''public void checkpoint(Game game) {
    saves.push(game.save());
    if (saves.size() > 3) {
        saves.removeLast();
    }
}'''

CODE_EDITOR = '''public class Editor {
    private record Snapshot(String text, int cursor) {}

    private String text = "";
    private int cursor;
    private final Deque<Snapshot> history = new ArrayDeque<>();

    public void type(String more) {
        history.push(new Snapshot(text, cursor));
        text = text.substring(0, cursor) + more + text.substring(cursor);
        cursor += more.length();
    }

    public void undo() {
        if (!history.isEmpty()) {
            Snapshot s = history.pop();
            text = s.text();
            cursor = s.cursor();
        }
    }
}'''

# END CODE

# ═════════════════════════════════════════════════════════════════════
# Lesson colours and widgets
# ═════════════════════════════════════════════════════════════════════
C_GAME = C1          # Game: the originator
C_MEM = C4           # checkpoint: the memento (lilac)
C_CARE = C5          # SaveSlots: the caretaker (teal)
C_OUT = SAND         # campfire, outsiders
C_LIST = C5          # the shared bag


def field_card(title, rows, color, w=3.3, size=20, rsize=20):
    t = C(title, size + 2, color, weight=BOLD)
    rs = VGroup(*[C(r, rsize, FG) for r in rows]).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
    inner = VGroup(t, rs).arrange(DOWN, aligned_edge=LEFT, buff=0.22) if len(rows) else VGroup(t)
    box = RoundedRectangle(width=max(w, inner.width + 0.6), height=inner.height + 0.5, corner_radius=0.14)
    box.set_fill(PANEL, 1).set_stroke(color, 2.8)
    inner.move_to(box)
    g = VGroup(box, inner)
    g.box, g.title, g.rows = box, t, rs
    return g


def campfire(s=1.0, color=C_OUT):
    flame = Polygon([0, 0.8, 0], [0.3, 0.2, 0], [0.18, -0.2, 0], [-0.18, -0.2, 0], [-0.3, 0.2, 0])
    flame.set_stroke(color, 3).set_fill(color, 0.35)
    inner = Polygon([0, 0.35, 0], [0.12, 0.0, 0], [-0.12, 0.0, 0]).set_stroke(color, 2).set_fill(color, 0.5)
    l1 = Line([-0.45, -0.4, 0], [0.45, -0.25, 0]).set_stroke(color, 4)
    l2 = Line([-0.45, -0.25, 0], [0.45, -0.4, 0]).set_stroke(color, 4)
    return VGroup(flame, inner, l1, l2).scale(s)


def coat(color=C_GAME, s=1.0):
    body = Polygon([-0.38, 0.5, 0], [0.38, 0.5, 0], [0.5, -0.6, 0], [-0.5, -0.6, 0]).set_stroke(color, 3).set_fill(color, 0.2)
    sl = Line([-0.38, 0.5, 0], [-0.72, -0.2, 0]).set_stroke(color, 3)
    sr = Line([0.38, 0.5, 0], [0.72, -0.2, 0]).set_stroke(color, 3)
    col = Polygon([-0.14, 0.5, 0], [0, 0.2, 0], [0.14, 0.5, 0]).set_stroke(color, 2.4)
    mid = Line([0, 0.2, 0], [0, -0.6, 0]).set_stroke(color, 2)
    return VGroup(body, sl, sr, col, mid).scale(s)


def ticket(text="no. 7", color=PEN):
    t = T(text, 18, color, weight=BOLD)
    r = RoundedRectangle(width=t.width + 0.4, height=t.height + 0.3, corner_radius=0.06).set_fill(color, 0.14).set_stroke(color, 2.2)
    return VGroup(r, t.move_to(r))


def eye_icon(color=FG, s=1.0):
    a = Arc(radius=0.45, start_angle=PI / 5, angle=PI * 3 / 5).set_stroke(color, 2.6)
    b = a.copy().rotate(PI, about_point=a.get_center()).move_to(a.get_center() + DOWN * 0.02)
    pup = Circle(0.13).set_stroke(color, 2.6).set_fill(color, 0.3)
    g = VGroup(a, b, pup)
    pup.move_to(g.get_center())
    return g.scale(s)


def sealed(label, color=C_MEM, w=1.7, h=0.8, size=18):
    r = RoundedRectangle(width=w, height=h, corner_radius=0.12).set_stroke(color, 2.8).set_fill(color, 0.16)
    t = C(label, size, color, weight=BOLD).move_to(r.get_center() + LEFT * 0.18)
    lock = padlock(color, 0.9).move_to(r.get_right() + LEFT * 0.35)
    g = VGroup(r, t, lock)
    g.r = r
    return g


def padlock(color=C_BAD, s=1.0):
    body = Rectangle(width=0.34, height=0.26).set_stroke(color, 2.4).set_fill(color, 0.3)
    arc = Arc(radius=0.12, start_angle=0, angle=PI, stroke_width=2.4, color=color).next_to(body, UP, buff=0)
    return VGroup(body, arc).scale(s)


def group_box(label, color, w=1.7, h=0.8):
    r = RoundedRectangle(width=w, height=h, corner_radius=0.12).set_stroke(color, 2.8).set_fill(color, 0.1)
    t = C(label, 20, color, weight=BOLD).move_to(r)
    g = VGroup(r, t)
    g.r = r
    return g


def bag_node(items, color=C_LIST, w=2.6, label="inventory"):
    r = RoundedRectangle(width=w, height=0.8, corner_radius=0.1).set_stroke(color, 2.8).set_fill(color, 0.1)
    ks = VGroup(*[T(i, 20, FG, weight=BOLD) for i in items]).arrange(RIGHT, buff=0.3).move_to(r)
    lab = T(label, 16, color).next_to(r, UP, buff=0.06).align_to(r, LEFT)
    g = VGroup(r, ks, lab)
    g.r, g.items = r, ks
    return g


def nolig(text, color=FG, size=18, fill=0.12):
    """Code chip with ligatures off (operators stay as typed)."""
    t = MarkupText('<span font_features="liga=0,calt=0">%s</span>' % text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"),
                   font=FONT_CODE, color=FG).scale(size / 48)
    r = RoundedRectangle(width=t.width + 0.36, height=t.height + 0.3, corner_radius=0.1).set_fill(color, fill).set_stroke(color, 2.2)
    return VGroup(r, t.move_to(r))


def tab(text, cb, color):
    return T(text, 18, color, weight=BOLD).next_to(cb, UP, buff=0.08).align_to(cb, LEFT)


# ═════════════════════════════════════════════════════════════════════
# S1 Hook
# ═════════════════════════════════════════════════════════════════════
class S1Hook(Lesson):
    show_mark = False

    def construct(self):
        ground = Line([-6.2, -0.9, 0], [1.4, -0.9, 0]).set_stroke(DIM, 3)
        ticks = VGroup(*[Line([x, -0.9, 0], [x, -0.6, 0]).set_stroke(DIM, 3) for x in (-3.0, -0.6, 1.4)])
        fire = campfire(1.3).move_to([-5.2, -0.2, 0])
        pl = person(FG, 1.8).move_to([-4.0, -0.2, 0])
        card = field_card("state", ["position  12", "health    80", "bag       sword"], C_GAME, w=3.6)
        card.move_to([4.5, 1.4, 0])
        with self.voice("s1_a") as v:
            self.nb(v)
            self.play(Create(ground), Create(ticks), FadeIn(fire, shift=RISE), FadeIn(pl, shift=RISE), run_time=0.9)
            self.nb(v)
            self.play(FadeIn(card, shift=RISE), run_time=0.6)
            self.nb(v)
            self.play(pl.animate.move_to([0.8, -0.2, 0]), run_time=0.8)
            xx = cross(44, C_BAD).move_to([0.8, 0.55, 0])
            self.play(FadeIn(xx, shift=RISE), run_time=0.3)
            self.nb(v)
            pl2 = person(C_GOOD, 1.8).move_to([-4.0, -0.2, 0])
            self.play(FadeOut(pl), FadeOut(xx), FadeIn(pl2, shift=RISE), run_time=0.6)
        gname = chip("Game", C_GAME, 24).next_to(card, UP, buff=0.2)
        qbox = DashedVMobject(RoundedRectangle(width=1.8, height=1.1, corner_radius=0.14).move_to([3.4, -1.7, 0]), num_dashes=26).set_stroke(DIM, 2.6)
        qm = qmark(PEN, 52).move_to([3.4, -1.7, 0])
        arr = Arrow(card.get_bottom() + DOWN * 0.05, [3.4, -1.1, 0], buff=0.05, stroke_width=3, color=DIM, tip_length=0.16)
        with self.voice("s1_b") as v:
            self.nb(v)
            self.play(FadeIn(gname, shift=RISE), run_time=0.5)
            self.nb(v)
            self.play(Create(qbox), FadeIn(qm), GrowArrow(arr), run_time=0.7)
        eye = eye_icon(FG, 1.2).move_to([5.9, -1.7, 0])
        sub = T("how much may the\nholder see?", 22, DIM)
        lx(sub, 2.6).set_y(-3.0)
        with self.voice("s1_c") as v:
            self.nb(v)
            self.play(FadeIn(eye, shift=RISE), FadeIn(sub, shift=RISE), run_time=0.6)
        self.wipe(run_time=0.35)
        title = title_card("Memento", "Keep the ticket, not the coat.")
        with self.voice("s1_d") as v:
            self.nb(v)
            self.play(Write(title[0]), run_time=0.8)
            self.play(FadeIn(title[1], shift=RISE), run_time=0.4)
        self.wait(1.2)
        self.play(slide_out(title))
        self.remove(title)


# ═════════════════════════════════════════════════════════════════════
# S2 Coat check
# ═════════════════════════════════════════════════════════════════════
class S2CoatCheck(Lesson):
    def construct(self):
        me = person(C_GAME, 3.0).move_to([-5.3, 0.3, 0])
        cm = coat(C_MEM, 1.5).move_to([-3.3, 0.6, 0])
        counter = RoundedRectangle(width=4.6, height=0.55, corner_radius=0.1).set_fill(PANEL, 1).set_stroke(DIM, 2.6).move_to([0.5, -0.9, 0])
        att = obox("attendant", C_CARE, 26, mono=False, h=0.8).move_to([2.3, 0.55, 0])
        rack = VGroup(Line([2.9, 2.0, 0], [6.1, 2.0, 0]).set_stroke(DIM, 3),
                      *[Line([x, 2.0, 0], [x, 1.6, 0]).set_stroke(DIM, 3) for x in (3.4, 4.5, 5.6)])
        tk = ticket("no. 7").scale(1.3).move_to([-3.3, -1.9, 0])
        card = self.section("A coat check", "keep the ticket, not the coat")
        self.wait(1.0)
        with self.voice("s2_a") as v:
            self.nb(v)
            self.play(slide_out(card), FadeIn(me, shift=RISE), FadeIn(cm, shift=RISE), Create(counter), FadeIn(att, shift=RISE), Create(rack), run_time=0.6)
            self.nb(v)
            self.play(cm.animate.move_to([-0.4, -0.1, 0]), run_time=0.5)
            self.nb(v)
            self.play(FadeIn(tk, shift=RISE), run_time=0.5)
        eye = eye_icon(C_BAD, 1.5).move_to([0.9, 1.9, 0])
        with self.voice("s2_b") as v:
            self.nb(v)
            self.play(FadeIn(eye, shift=RISE), run_time=0.4)
            self.play(Create(strike(eye, C_BAD, 4)), run_time=0.4)
            self.nb(v)
            self.play(cm.animate.move_to([4.5, 1.15, 0]).scale(0.75), run_time=0.8)
        n1 = T("no need to know what's inside", 26, DIM)
        lx(n1, -6.2).set_y(-2.9)
        with self.voice("s2_c") as v:
            self.nb(v)
            self.play(cm.animate.move_to([-3.3, 0.6, 0]).scale(1.33).set_color(C_GOOD), run_time=0.8)
            self.nb(v)
            self.play(FadeIn(n1, shift=RISE))
        maps = [("you → originator", C_GAME), ("coat → memento", C_MEM), ("attendant → caretaker", C_CARE)]
        with self.voice("s2_d") as v:
            chips = VGroup()
            for k, (t, c) in enumerate(maps):
                self.nb(v)
                ch = mono_chip(t, c, 21)
                if k == 0:
                    lx(ch).set_y(-3.6)
                else:
                    ch.next_to(chips[-1], RIGHT, buff=0.25)
                chips.add(ch)
                self.play(FadeIn(ch, shift=RISE), run_time=0.4)
        with self.voice("s2_e") as v:
            self.nb(v)
            ns = note("held, never read", 3.0, x=-6.2, size=30)
            self.play(FadeIn(ns, shift=RISE))
        self.wait(1.0)
        self.wipe()


# ═════════════════════════════════════════════════════════════════════
# S3 Naive
# ═════════════════════════════════════════════════════════════════════
class S3Naive(Lesson):
    def construct(self):
        cg = code(CODE_NAIVE_GAME, top=2.4, size=24, max_w=12.0, max_h=3.0)
        cs = code(CODE_NAIVE_SLOTS, top=3.1, size=20, max_w=12.0, max_h=6.2)
        card = self.section("The obvious version", "open the fields, copy them out")
        self.wait(1.0)
        with self.voice("s3_a") as v:
            self.nb(v)
            self.play(slide_out(card))
            self.nb(v)
            self.play(reveal_code(cg, 0.9))
        self.fade_all(keep=())
        with self.voice("s3_b") as v:
            self.nb(v)
            self.play(reveal_code(cs, 1.0))
            self.play(Create(code_bar(cs, 5, 7, color=C_CARE)), run_time=0.4)
            self.nb(v)
            self.play(Create(code_bar(cs, 11, 13, color=C_CARE)), run_time=0.4)
        with self.voice("s3_c") as v:
            self.nb(v)
            n1 = note("short, and it works", 3.2, x=1.8, color=C_GOOD, size=26)
            self.play(FadeIn(n1, shift=RISE))
        self.wait(1.0)
        self.wipe()


# ═════════════════════════════════════════════════════════════════════
# S4 Why it breaks
# ═════════════════════════════════════════════════════════════════════
class S4WhyItBreaks(Lesson):
    def construct(self):
        game = field_card("Game", ["x", "health", "inventory"], C_GAME, w=3.8, size=26, rsize=26).move_to([-4.0, 0.9, 0])
        slots = field_card("SaveSlots", ["copies x, health,", "inventory out"], C_CARE, w=4.4, size=24, rsize=22).move_to([3.9, 2.4, 0])
        cheat = field_card("anyone", [], C_OUT, w=2.6, size=26).move_to([3.9, -0.6, 0])
        a1 = Arrow(slots.box.get_left(), game.box.get_right() + UP * 0.4, buff=0.1, stroke_width=3, color=C_CARE, tip_length=0.16)
        a2 = Arrow(cheat.box.get_left(), game.box.get_right() + DOWN * 0.4, buff=0.1, stroke_width=3, color=C_OUT, tip_length=0.16)
        card = self.section("Why it breaks", "everyone knows how the game stores itself")
        self.wait(2.0)
        with self.voice("s4_a") as v:
            self.nb(v)
            self.play(slide_out(card), FadeIn(game, shift=RISE), FadeIn(slots, shift=RISE), GrowArrow(a1), run_time=0.5)
            self.nb(v)
            hp = C("hp", 26, FG)
            hp.move_to(game.rows[1].get_left() + RIGHT * hp.width / 2)
            self.hold_text([game.rows[1]])
            self.play(swap_label(game.rows[1], hp, run_time=0.6))
            self.nb(v)
            self.play(slots.box.animate.set_stroke(C_BAD), slots.title.animate.set_color(C_BAD), a1.animate.set_color(C_BAD), run_time=0.5)
        with self.voice("s4_b") as v:
            self.nb(v)
            ch = nolig("game.health = 999;", C_OUT, 26)
            ch.move_to([3.9, -1.9, 0])
            self.play(FadeIn(cheat, shift=RISE), GrowArrow(a2), FadeIn(ch, shift=RISE), run_time=0.8)
        n1 = T("knows how Game stores itself", 26, C_BAD)
        lx(n1, 1.5).set_y(1.1)
        with self.voice("s4_c") as v:
            self.nb(v)
            self.play(FadeIn(n1, shift=RISE))
        c3 = mono_chip("public fields: open to everyone", C_BAD, 24)
        lx(c3).set_y(-3.3)
        with self.voice("s4_d") as v:
            self.nb(v)
            self.play(FadeIn(c3, shift=RISE))
        self.wait(1.0)
        self.wipe()


# ═════════════════════════════════════════════════════════════════════
# S5 Insight
# ═════════════════════════════════════════════════════════════════════
class S5Insight(Lesson):
    def construct(self):
        game = field_card("Game", ["x", "health", "inventory"], C_GAME, w=3.9, size=26, rsize=26).move_to([-4.4, 0.5, 0])
        locks = VGroup(*[padlock(C_GAME, 0.95).move_to([game.box.get_right()[0] - 0.45, r.get_center()[1], 0]) for r in game.rows])
        slots_box = RoundedRectangle(width=3.6, height=2.0, corner_radius=0.14).set_fill(PANEL, 1).set_stroke(C_CARE, 2.8)
        slots_t = C("SaveSlots", 26, C_CARE, weight=BOLD).move_to(slots_box.get_top() + DOWN * 0.4)
        slots = VGroup(slots_box, slots_t).move_to([4.5, 0.5, 0])
        snap = sealed("snapshot", C_MEM, 2.4, 0.9, 22).move_to(game.box.get_center())
        card = self.section("The key idea", "the owner packs it")
        self.wait(1.0)
        with self.voice("s5_a") as v:
            self.nb(v)
            self.play(slide_out(card))
            self.nb(v)
            self.play(FadeIn(game, shift=RISE), FadeIn(locks), run_time=0.7)
            self.nb(v)
            self.play(FadeIn(snap), FadeIn(slots, shift=RISE), run_time=0.4)
            self.bring_to_front(snap)
            self.play(snap.animate.move_to([-0.3, 0.5, 0]), run_time=0.8)
        no = T("can't look inside", 26, DIM).next_to(slots, DOWN, buff=0.35)
        with self.voice("s5_b") as v:
            self.nb(v)
            self.play(snap.animate.move_to(slots_box.get_center() + DOWN * 0.3), run_time=0.8)
            self.nb(v)
            self.play(FadeIn(no, shift=RISE))
        pb = pen_box(game, seed=33, pad=0.2)
        with self.voice("s5_c") as v:
            self.nb(v)
            self.play(snap.animate.move_to([-0.3, 0.5, 0]), FadeOut(no), run_time=0.7)
            self.nb(v)
            self.play(snap.animate.move_to(game.box.get_center()).set_opacity(0), *[r.animate.set_color(C_GOOD) for r in game.rows], run_time=0.8)
            self.nb(v)
            self.play(draw(pb, 0.7))
        cap = S("capture the state, roll it back, keep encapsulation", 34, FG, italic=True)
        fitw(cap, 12.4)
        lx(cap).set_y(-2.4)
        with self.voice("s5_d") as v:
            self.nb(v)
            self.play(FadeIn(cap, shift=RISE), run_time=0.6)
        self.wipe(run_time=0.4)
        l1 = "Keep the ticket, not the coat."
        a = S(l1, 52, FG, bold=True)
        lx(a).set_y(0.3)
        ul = pen_underline(glyphs(a, l1, "ticket"), seed=44)
        with self.voice("s5_e") as v:
            self.play(FadeIn(a, shift=RISE), run_time=0.25)
            self.nb(v)
            self.play(draw(ul, 0.3), run_time=0.3)
        self.wait(1.4)
        self.wipe()

# ═════════════════════════════════════════════════════════════════════
# S6 Build
# ═════════════════════════════════════════════════════════════════════
class S6Build(Lesson):
    def construct(self):
        ct = code(CODE_TYPES, top=3.0, size=22, max_w=12.4)
        card = self.section("Building it", "the game, then the holder")
        self.wait(1.0)
        with self.voice("s6_a") as v:
            self.nb(v)
            self.play(slide_out(card))
            self.nb(v)
            self.play(reveal_code(ct, 1.0))
            self.play(Create(code_bar(ct, 1, color=C_MEM)), run_time=0.4)
        with self.voice("s6_b") as v:
            self.nb(v)
            self.play(Create(code_bar(ct, 3, 4, color=C_MEM)), run_time=0.4)
            self.nb(v)
            self.play(Create(tok_line(ct, 4, "implements", C_MEM)), run_time=0.4)
        yb = ct.get_bottom()[1]
        with self.voice("s6_c") as v:
            self.nb(v)
            n1 = T("only Game can name Checkpoint", 26, C_GOOD)
            lx(n1).set_y(yb - 0.5)
            self.play(FadeIn(n1, shift=RISE))
            self.nb(v)
            n2 = T("outside: just a Save", 26, DIM)
            lx(n2).set_y(yb - 1.1)
            self.play(FadeIn(n2, shift=RISE))
        cv = code(CODE_SAVE, top=2.4, size=28, max_w=12.4)
        self.fade_all(keep=())
        with self.voice("s6_d") as v:
            self.nb(v)
            self.play(reveal_code(cv, 0.4))
            self.nb(v)
            self.play(Create(code_bar(cv, 1)), run_time=0.4)
            self.nb(v)
            self.play(Create(tok_line(cv, 1, "inventory", C_BAD)), run_time=0.4)
        cr = code(CODE_RESTORE, top=2.9, size=24, max_w=12.4)
        self.fade_all(keep=())
        with self.voice("s6_e") as v:
            self.nb(v)
            self.play(reveal_code(cr, 1.0))
            self.nb(v)
            self.play(Create(code_bar(cr, 1, 3, color=C_MEM)), run_time=0.4)
            self.nb(v)
            self.play(Create(code_bar(cr, 4, 6, color=C_GAME)), run_time=0.4)
        cs = code(CODE_SLOTS, top=2.8, size=21, max_w=12.4)
        framed(cs, C_CARE)
        tb = tab("SaveSlots", cs, C_CARE)
        self.fade_all(keep=())
        with self.voice("s6_f") as v:
            self.nb(v)
            self.play(FadeIn(tb, shift=RISE), reveal_code(cs, 1.0))
            self.nb(v)
            self.play(Create(code_bar(cs, 4, color=C_CARE)), run_time=0.4)
            self.nb(v)
            self.play(Create(code_bar(cs, 8, color=C_CARE)), run_time=0.4)
        with self.voice("s6_g") as v:
            self.nb(v)
            n3 = T("a Save has no methods", 26, C_GOOD)
            lx(n3).set_y(cs.get_bottom()[1] - 0.5)
            self.play(FadeIn(n3, shift=RISE))
        cu = code(CODE_USE, top=1.8, size=28, max_w=12.4)
        self.fade_all(keep=())
        with self.voice("s6_h") as v:
            self.nb(v)
            self.play(reveal_code(cu, 0.9))
            self.nb(v)
            self.play(Create(code_bar(cu, 2, color=C_CARE)), run_time=0.4)
        with self.voice("s6_i") as v:
            self.nb(v)
            n4 = T("Game exposes: save(), restore()", 28, DIM)
            lx(n4).set_y(-0.4)
            self.play(FadeIn(n4, shift=RISE))
        self.wait(1.0)
        self.wipe()


# ═════════════════════════════════════════════════════════════════════
# S7 Shallow or deep
# ═════════════════════════════════════════════════════════════════════
class S7ShallowDeep(Lesson):
    def construct(self):
        game = group_box("Game", C_GAME, 2.8, 0.9).move_to([-4.4, 2.5, 0])
        chk = group_box("Checkpoint", C_MEM, 3.2, 0.9).move_to([-4.4, 0.7, 0])
        for g_ in (game, chk):
            g_[1].scale(1.25)
        bag = bag_node(["sword"], C_LIST, 3.2).move_to([1.2, 1.6, 0])
        a1 = always_redraw(lambda: Arrow(game.r.get_right(), bag.r.get_left() + UP * 0.2, buff=0.08, stroke_width=3, color=C_GAME, tip_length=0.15))
        a2 = always_redraw(lambda: Arrow(chk.r.get_right(), bag.r.get_left() + DOWN * 0.2, buff=0.08, stroke_width=3, color=C_MEM, tip_length=0.15))
        cs = code(CODE_SAVE, top=-0.9, size=24, max_w=12.4)
        card = self.section("Shallow or deep", "what does the snapshot share?")
        self.wait(1.0)
        with self.voice("s7_a") as v:
            self.nb(v)
            self.play(slide_out(card))
            self.nb(v)
            self.play(FadeIn(game), FadeIn(chk), FadeIn(bag), FadeIn(a1), FadeIn(a2), reveal_code(cs, 0.8), run_time=0.9)
            self.play(Create(code_bar(cs, 1, color=C_BAD)), run_time=0.4)
        key = T("key", 24, FG, weight=BOLD)
        with self.voice("s7_b") as v:
            self.nb(v)
            key.next_to(bag.items, RIGHT, buff=0.3)
            self.play(FadeIn(key, shift=RISE), run_time=0.5)
            self.nb(v)
            t2 = T("restored: sword and key", 26, C_BAD)
            lx(t2, 2.9).set_y(0.4)
            fitw(t2, 3.5)
            self.play(chk.r.animate.set_stroke(C_BAD), FadeIn(t2, shift=RISE), run_time=0.6)
        fixc = code(CODE_SAVE_FIX, top=-0.9, size=24, max_w=12.4)
        tb = tab("fixed", fixc, C_GOOD)
        bag_g = bag_node(["sword"], C_GAME, 2.4).move_to([1.2, 2.5, 0])
        bag_c = bag_node(["sword"], C_GOOD, 2.4).move_to([1.2, 0.7, 0])
        b1 = Arrow(game.r.get_right(), bag_g.r.get_left(), buff=0.08, stroke_width=3, color=C_GAME, tip_length=0.15)
        b2 = Arrow(chk.r.get_right(), bag_c.r.get_left(), buff=0.08, stroke_width=3, color=C_GOOD, tip_length=0.15)
        n_un = T("unmodifiable copy", 26, C_GOOD)
        lx(n_un, 3.3).set_y(0.7)
        fitw(n_un, 3.3)
        with self.voice("s7_c") as v:
            self.nb(v)
            for m in (a1, a2):
                m.clear_updaters()
            self.play(FadeOut(VGroup(a1, a2, bag, key, t2, cs)), run_time=0.4)
            self.remove(a1, a2)
            self.play(FadeIn(bag_g), FadeIn(bag_c), Create(b1), Create(b2), chk.r.animate.set_stroke(C_MEM),
                      FadeIn(tb), reveal_code(fixc, 0.8), run_time=0.9)
            self.nb(v)
            self.play(FadeIn(n_un, shift=RISE))
        cr = code(CODE_RESTORE, top=-0.7, size=22, max_w=10.5, max_h=3.4)
        ci = chip("copy in", C_GOOD, 24, mono=False)
        co = chip("copy out", C_GOOD, 24, mono=False)
        ci.move_to([5.2, -1.2, 0])
        co.move_to([5.2, -2.3, 0])
        with self.voice("s7_d") as v:
            self.nb(v)
            self.play(FadeOut(VGroup(fixc, tb, n_un)), run_time=0.3)
            self.play(reveal_code(cr, 0.7), Create(code_bar(cr, 6, color=C_GOOD)), run_time=0.8)
            self.nb(v)
            self.play(FadeIn(ci, shift=RISE), run_time=0.4)
            self.play(FadeIn(co, shift=RISE), run_time=0.4)
        ci_chip = nolig(CODE_ITEM, C_LIST, 28)
        lx(ci_chip).set_y(1.3)
        pn = T("see Prototype: shallow vs deep", 28, DIM)
        lx(pn).set_y(0.2)
        self.fade_all(keep=())
        with self.voice("s7_e") as v:
            self.nb(v)
            self.play(FadeIn(pn, shift=RISE))
            self.nb(v)
            self.play(FadeIn(ci_chip, shift=RISE))
        m1 = mono_chip("mutable: copy it", C_GOOD, 26)
        lx(m1).set_y(-1.2)
        m2 = mono_chip("immutable: share it", DIM, 26).next_to(m1, RIGHT, buff=0.4)
        with self.voice("s7_f") as v:
            self.nb(v)
            self.play(FadeIn(m1, shift=RISE))
            self.nb(v)
            self.play(FadeIn(m2, shift=RISE))
        self.wait(1.0)
        self.wipe()


# ═════════════════════════════════════════════════════════════════════
# S8 Anatomy
# ═════════════════════════════════════════════════════════════════════
class S8Anatomy(Lesson):
    def construct(self):
        g = UMLClass("Game", ["save(): Save", "restore(Save)"], color=C_GAME, size=24).move_to([-4.6, 2.0, 0])
        ck = UMLClass("Checkpoint", ["x, health, inventory"], color=C_MEM, stereotype="private record", size=24).move_to([0.6, 2.0, 0])
        sv = UMLClass("Save", [], color=C_MEM, stereotype="interface", size=24).move_to([0.6, -0.3, 0])
        sl = UMLClass("SaveSlots", ["saves: Deque<Save>"], color=C_CARE, size=24).move_to([4.7, -0.3, 0])
        creates = Arrow(g.get_right(), ck.get_left(), buff=0.1, stroke_width=3, color=DIM, tip_length=0.16)
        impl = Arrow(ck.get_bottom(), sv.get_top(), buff=0.1, stroke_width=3, color=DIM, tip_length=0.16)
        holds = Arrow(sl.get_left(), sv.get_right(), buff=0.1, stroke_width=3, color=DIM, tip_length=0.16)
        l1 = T("creates", 18, DIM).next_to(creates, UP, buff=0.05)
        l2 = T("implements", 18, DIM).next_to(impl, RIGHT, buff=0.1)
        l3 = T("holds", 18, DIM).next_to(holds, UP, buff=0.05)
        card = self.section("Anatomy", "three roles, two views")
        self.wait(1.0)
        with self.voice("s8_a") as v:
            self.nb(v)
            self.play(slide_out(card))
            self.nb(v)
            t1 = T("originator", 22, PEN).next_to(g, UP, buff=0.12)
            self.play(FadeIn(g, shift=RISE), FadeIn(t1), GrowArrow(creates), FadeIn(l1))
            self.nb(v)
            t2 = T("memento", 22, PEN).next_to(ck, UP, buff=0.12)
            self.play(FadeIn(ck, shift=RISE), FadeIn(sv, shift=RISE), FadeIn(t2), GrowArrow(impl), FadeIn(l2), run_time=0.9)
            self.nb(v)
            t3 = T("caretaker", 22, PEN).next_to(sl, UP, buff=0.12)
            self.play(FadeIn(sl, shift=RISE), FadeIn(t3), GrowArrow(holds), FadeIn(l3), run_time=0.8)
        n1 = T("SaveSlots sees: Save (narrow)", 24, C_CARE)
        n2 = T("Game sees: Checkpoint (wide)", 24, C_GAME)
        lx(n1).set_y(-1.6)
        lx(n2).set_y(-2.2)
        with self.voice("s8_b") as v:
            self.nb(v)
            self.play(FadeIn(n1, shift=RISE))
            self.nb(v)
            self.play(FadeIn(n2, shift=RISE))
        n3 = T("a checkpoint can't change", 24, C_GOOD)
        lx(n3).set_y(-2.8)
        with self.voice("s8_c") as v:
            self.nb(v)
            self.play(FadeIn(n3, shift=RISE))
        c4 = mono_chip("Serializable: write a memento to a file", DIM, 20)
        lx(c4).set_y(-3.5)
        with self.voice("s8_d") as v:
            self.nb(v)
            self.play(FadeIn(c4, shift=RISE))
        self.wait(1.0)
        self.wipe()


# ═════════════════════════════════════════════════════════════════════
# S9 Cost
# ═════════════════════════════════════════════════════════════════════
class S9Cost(Lesson):
    def construct(self):
        blocks = VGroup(*[VGroup(Rectangle(width=2.8, height=0.6).set_stroke(C_MEM, 2.6).set_fill(C_MEM, 0.18),
                                 T("checkpoint", 22, FG)) for _ in range(5)])
        for b in blocks:
            b[1].move_to(b[0])
        blocks.arrange(UP, buff=0.08).move_to([4.6, -0.6, 0])
        cc = code(CODE_CAPPED, top=2.9, size=24, max_w=8.6)
        card = self.section("What it costs", "every snapshot is memory")
        self.wait(1.0)
        with self.voice("s9_a") as v:
            self.nb(v)
            self.play(slide_out(card))
            self.nb(v)
            self.play(LaggedStart(*[FadeIn(b, shift=UP * 0.2) for b in blocks], lag_ratio=0.35), run_time=1.6)
        with self.voice("s9_b") as v:
            self.nb(v)
            self.play(reveal_code(cc, 0.8))
            self.play(Create(code_bar(cc, 2, 4, color=C_MEM)), run_time=0.4)
            self.play(FadeOut(blocks[0]), FadeOut(blocks[1]), run_time=0.5)
        c1 = mono_chip("store diffs", C_MEM, 26)
        c2 = mono_chip("snapshot what changes", C_MEM, 26)
        lx(c1).set_y(-0.5)
        lx(c2).set_y(-1.4)
        with self.voice("s9_c") as v:
            self.nb(v)
            self.play(FadeIn(c1, shift=RISE))
            self.nb(v)
            self.play(FadeIn(c2, shift=RISE))
        n1 = note("less memory, more code", -2.3, x=-6.2, size=30)
        with self.voice("s9_d") as v:
            self.nb(v)
            self.play(FadeIn(n1, shift=RISE))
        c3 = mono_chip("drop saves nobody will restore", DIM, 24)
        lx(c3).set_y(-3.3)
        with self.voice("s9_e") as v:
            self.nb(v)
            self.play(FadeIn(c3, shift=RISE))
        self.wait(1.0)
        self.wipe()


# ═════════════════════════════════════════════════════════════════════
# S10 Editor
# ═════════════════════════════════════════════════════════════════════
class S10Editor(Lesson):
    def construct(self):
        ce = code(CODE_EDITOR, top=3.2, size=18, max_w=12.4, max_h=6.4)
        card = self.section("Undo in an editor", "snapshots, or commands?")
        self.wait(1.0)
        with self.voice("s10_a") as v:
            self.nb(v)
            self.play(slide_out(card))
            self.nb(v)
            self.play(reveal_code(ce, 1.0))
            self.play(Create(code_bar(ce, 8, color=C_MEM)), run_time=0.4)
        with self.voice("s10_b") as v:
            self.nb(v)
            self.play(Create(code_bar(ce, 15, 17, color=C_MEM)), run_time=0.4)
            self.nb(v)
            self.play(Create(tok_line(ce, 1, "record", C_MEM)), run_time=0.4)
        n1 = T("immutable text:\nkeep the old string", 24, C_GOOD)
        n2 = T("but the whole document,\nevery edit", 24, C_BAD)
        lx(n1, 1.6).set_y(line_y(ce, 14))
        lx(n2, 1.6).set_y(line_y(ce, 18) + 0.1)
        with self.voice("s10_c") as v:
            self.nb(v)
            self.play(FadeIn(n1, shift=RISE))
            self.nb(v)
            self.play(FadeIn(n2, shift=RISE))
        r1 = field_card("snapshots", ["the whole state, per edit"], C_MEM, w=7.0, size=28, rsize=26).move_to([-2.6, 2.2, 0])
        r2 = field_card("commands", ["the edit and its inverse"], C_GAME, w=7.0, size=28, rsize=26).move_to([-2.6, 0.2, 0])
        e1 = nolig("insert word at 4", C_GAME, 22)
        e2 = nolig("delete word at 4", C_GAME, 22)
        e1.move_to([4.0, 0.6, 0])
        e2.move_to([4.0, -0.2, 0])
        self.fade_all(keep=())
        with self.voice("s10_d") as v:
            self.nb(v)
            self.play(FadeIn(r1, shift=RISE), FadeIn(r2, shift=RISE), run_time=0.7)
            self.nb(v)
            self.play(FadeIn(e1, shift=RISE))
            self.play(FadeIn(e2, shift=RISE))
        m1 = T("snapshots: simpler, any change", 28, C_GOOD)
        m2 = T("commands: smaller for big state", 28, C_GOOD)
        lx(m1, -6.2).set_y(-1.9)
        lx(m2, -6.2).set_y(-2.6)
        with self.voice("s10_e") as v:
            self.nb(v)
            self.play(FadeIn(m1, shift=RISE))
            self.nb(v)
            self.play(FadeIn(m2, shift=RISE))
        self.wait(1.0)
        self.wipe()


# ═════════════════════════════════════════════════════════════════════
# S11 Mix-up, S12 When not
# ═════════════════════════════════════════════════════════════════════
class S11MixUp(Lesson):
    def construct(self):
        c1 = mono_chip("memento = getters for every field", C_BAD, 28)
        lx(c1).set_y(1.6)
        c2 = mono_chip("getX, getHealth, getInventory", C_BAD, 26)
        lx(c2).set_y(0.3)
        n1 = T("readable by everyone", 26, DIM)
        lx(n1, -6.2).set_y(-0.8)
        c3 = mono_chip("Game makes it. Game reads it.", C_GOOD, 30)
        lx(c3).set_y(-2.2)
        card = self.section("The mix-up", "not a getter for every field")
        self.wait(1.0)
        with self.voice("s11_a") as v:
            self.nb(v)
            self.play(slide_out(card))
            self.nb(v)
            self.play(FadeIn(c1, shift=RISE))
            self.play(Create(strike(c1, C_BAD, 4)), run_time=0.4)
        with self.voice("s11_b") as v:
            self.nb(v)
            self.play(FadeIn(c2, shift=RISE))
            self.nb(v)
            self.play(FadeIn(n1, shift=RISE))
        with self.voice("s11_c") as v:
            self.nb(v)
            self.play(FadeIn(c3, shift=RISE))
        self.wait(1.0)
        self.wipe()


class S12WhenNot(Lesson):
    def construct(self):
        c1 = mono_chip("huge state: commands or diffs", C_BAD, 28)
        lx(c1).set_y(1.4)
        c2 = mono_chip("immutable: keep the old reference", C_GOOD, 28)
        lx(c2).set_y(0.2)
        c3 = mono_chip("files, sockets: not in a snapshot", C_BAD, 28)
        lx(c3).set_y(-1.0)
        card = self.section("When not to", "snapshots are not always the answer")
        self.wait(1.0)
        with self.voice("s12_a") as v:
            self.nb(v)
            self.play(slide_out(card))
            self.nb(v)
            self.play(FadeIn(c1, shift=RISE))
        with self.voice("s12_b") as v:
            self.nb(v)
            self.play(FadeIn(c2, shift=RISE))
        with self.voice("s12_c") as v:
            self.nb(v)
            self.play(FadeIn(c3, shift=RISE))
        self.wait(1.0)
        self.wipe()


# ═════════════════════════════════════════════════════════════════════
# S13 Recap
# ═════════════════════════════════════════════════════════════════════
class S13Recap(Lesson):
    def construct(self):
        hd = heading("Memento", 44)
        ys = [2.1, 1.2, 0.3, -0.6, -1.5]
        with self.voice("s13_a") as v:
            self.nb(v)
            self.play(FadeIn(hd, shift=RISE))
            self.nb(v)
            self.play(FadeIn(bullet_item("the game packs its own state", ys[0], size=28), shift=RISE))
            self.nb(v)
            self.play(FadeIn(bullet_item("only the game reads it", ys[1], size=28), shift=RISE))
        with self.voice("s13_b") as v:
            self.nb(v)
            self.play(FadeIn(bullet_item("save slots keeps them, unread", ys[2], size=28), shift=RISE))
            self.nb(v)
            self.play(FadeIn(bullet_item("copy what can change, keep history short", ys[3], size=28), shift=RISE))
        with self.voice("s13_c") as v:
            self.nb(v)
            self.play(FadeIn(bullet_item("skip it: huge, immutable, outside state", ys[4], size=28), shift=RISE))
        self.wipe(run_time=0.4)
        l1 = "Keep the ticket, not the coat."
        a = S(l1, 54, FG, bold=True)
        lx(a).set_y(0.4)
        ul = pen_underline(glyphs(a, l1, "ticket"), seed=45)
        with self.voice("s13_d") as v:
            self.play(FadeIn(a, shift=RISE), run_time=0.25)
            self.nb(v)
            self.play(draw(ul, 0.3), run_time=0.3)
        self.wait(1.6)
        self.wipe(run_time=0.5)
        self.end_mark()


SCENES = ["S1Hook", "S2CoatCheck", "S3Naive", "S4WhyItBreaks", "S5Insight", "S6Build", "S7ShallowDeep", "S8Anatomy",
          "S9Cost", "S10Editor", "S11MixUp", "S12WhenNot", "S13Recap"]
