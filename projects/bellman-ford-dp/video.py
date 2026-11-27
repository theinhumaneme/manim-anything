"""Bellman–Ford as Dynamic Programming: narrated explainer (ManimCE + qwen-tts).

Render one scene:   PROJECT=bellman-ford-dp .venv/bin/manim -ql --disable_caching projects/bellman-ford-dp/video.py S1Hook
Render everything:  PROJECT=bellman-ford-dp ./render.sh [l|m|h|k]
Written from script.md: each `with self.voice(key)` is one clip; `self.nb(v)` waits for the clip's next
scripted beat. Numbers are checked by check_trace.py (in this folder). Pseudocode is byte-identical to outline.md.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # repo root: components.py, project.py
from components import *  # noqa: E402

# ═════════════════════════════════════════════════════════════════════
# Lesson-local kit (shared text between bellman-ford-dp and currency-arbitrage video.py)
# ═════════════════════════════════════════════════════════════════════
BLUEGREY = "#8FA0B8"
SAND = "#D9A58B"
INF = "∞"
EDGE = "#77757A"
X0 = -6.2


def M(*tex, size=38, color=FG, **kw):
    return MathTex(*tex, font_size=size, color=color, **kw)


def left(m, y, x=X0):
    return m.move_to([0, y, 0]).set_x(x + m.width / 2)


def note(text, x, y, size=22, maxw=None):
    n = margin_note(text, size).move_to([x, y, 0], aligned_edge=LEFT)
    lim = (maxw if maxw else 6.9 - x)
    if n.width > lim:
        n.scale_to_fit_width(lim).move_to([x, y, 0], aligned_edge=LEFT)
    return n


def chipt(text, color, size=22, **kw):
    return chip(text, color, size, mono=False, **kw)


def tip(text, size=34):
    t = S(text, size, FG)
    lab = T("QUIZ HABIT", 14, DIM, weight=BOLD)
    box = RoundedRectangle(width=t.width + 1.0, height=t.height + 1.1, corner_radius=0.2).set_fill(PANEL, 1).set_stroke(RULE, 2)
    lab.move_to(box.get_corner(UL) + np.array([lab.width / 2 + 0.3, -0.35, 0]))
    t.move_to(box.get_center() + DOWN * 0.18)
    return VGroup(box, lab, t, pen_underline(t))


def wavy(a, b, color=C5, amp=0.13, waves=3, width=3.5):
    a, b = np.array(a, dtype=float), np.array(b, dtype=float)
    d = b - a
    u = d / np.linalg.norm(d)
    n = np.array([-u[1], u[0], 0])
    f = lambda t: a + d * t + n * amp * np.sin(t * waves * 2 * PI) * np.sin(t * PI) ** 0.5
    return ParametricFunction(f, t_range=[0, 1, 0.02], color=color, stroke_width=width)


class Lesson(VoiceScene):
    """Corner mark, script-ordered beats (nb), reading holds, wipes."""

    def setup(self):
        super().setup()
        self.cm = corner_mark()
        self._bi = {}

    def nb(self, v):
        i = self._bi.get(v.key, 0)
        self._bi[v.key] = i + 1
        if i < len(CUES.get(v.key, [])):
            self.beat(v, i)

    def others(self):
        return [m for m in self.mobjects if m is not self.cm]

    def play(self, *anims, **kw):
        if not getattr(self, "_holding", False):
            def exits(a):
                if isinstance(a, AnimationGroup):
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
        seen, now, need = self.__dict__.get("_seen", {}), self.renderer.time, 0.0
        blocks, done = {}, set()
        for m in ms:
            for x in m.get_family():
                if id(x) in done or id(x) not in seen:
                    continue
                if isinstance(getattr(x, "text", None), str) and getattr(x, "font", "") != FONT_CODE:
                    done.add(id(x))
                    t = seen[id(x)]
                    blocks[t] = blocks.get(t, 0) + len(str(getattr(x, "original_text", None) or x.text).split())
        for t, words in blocks.items():
            need = max(need, max(0.8, 0.3 * words) + 0.1 - (now - t))
        if need > 0.05:
            self.wait(need)

    def wipe(self, run_time=0.5, keep=()):
        keep_ids = {id(k) for k in keep}
        ms = [m for m in self.others() if id(m) not in keep_ids]
        self.hold_text(ms)
        for m in ms:
            for x in m.get_family():
                x.clear_updaters()
        if ms:
            self.play(*[FadeOut(m, shift=LEFT * 0.3) for m in ms], run_time=run_time)
        for m in ms:
            self.remove(m)

    def clear_all(self, run_time=0.6):
        self.wipe(run_time)

    def gone(self, *ms, run_time=0.5, shift=LEFT * 0.3):
        """Fade out and remove the given mobjects (holds their text long enough to read)."""
        ms = [m for m in ms if m is not None]
        self.play(*[FadeOut(m, shift=shift) for m in ms], run_time=run_time)
        for m in ms:
            self.remove(m)

    def card(self, title, sub=None, until=0.8):
        c = section_card(title, sub)
        self.play(rise_in(*c))
        return c


class Net(VGroup):
    """Directed graph: circle nodes, arrows, weight labels. pos in screen coordinates."""

    def __init__(self, pos, edges, side=None, r=0.36, nfont=26, lfont=22, pair=0.13, lab_off=0.3, node_colors=None):
        super().__init__()
        side = side or {}
        self.pos = {k: np.array([p[0], p[1], 0.0]) for k, p in pos.items()}
        self.r, self.nfont, self.lfont = r, nfont, lfont
        self.arrows, self.labs, self.nodes, self.edges_w = {}, {}, {}, dict(edges)
        for (u, v), w in edges.items():
            pu, pv = self.pos[u], self.pos[v]
            d = (pv - pu) / np.linalg.norm(pv - pu)
            n = np.array([d[1], -d[0], 0])
            rev = (v, u) in edges
            off = n * pair if rev else np.zeros(3)
            a, b = pu + off + d * (r + 0.02), pv + off - d * (r + 0.02)
            ar = Arrow(a, b, buff=0, stroke_width=3.2, color=EDGE, tip_length=max(0.14, 0.2 * r / 0.36),
                       max_tip_length_to_length_ratio=0.35, max_stroke_width_to_length_ratio=12)
            sg = 1 if rev else side.get((u, v), -1)
            lab = backstroke(T(w, lfont, FG))
            lab.move_to((pu + pv) / 2 + off + n * sg * lab_off)
            self.arrows[(u, v)], self.labs[(u, v)] = ar, lab
        for k, p in self.pos.items():
            c = (node_colors or {}).get(k, DIM)
            circ = Circle(radius=r).set_fill(PANEL, 1).set_stroke(c, 2.4).move_to(p)
            lab = T(k, nfont, FG).move_to(p)
            self.nodes[k] = VGroup(circ, lab)
        self.add(*self.arrows.values(), *self.labs.values(), *self.nodes.values())

    def lit(self, es, color=PEN, run_time=0.5):
        return AnimationGroup(*[self.arrows[e].animate.set_color(color) for e in es], run_time=run_time)

    def reset(self, run_time=0.4):
        return AnimationGroup(*[a.animate.set_color(EDGE) for a in self.arrows.values()], run_time=run_time)

    def tag(self, name, text, color=C2, direction=UP, size=None, buff=0.12):
        t = T(text, size or self.nfont, color, weight=BOLD)
        return t.next_to(self.nodes[name], direction, buff=buff)

    def edge_pair(self, es):
        return VGroup(*[self.arrows[e] for e in es])


class DTable(VGroup):
    """Rows D_0..D_k under column headers."""

    def __init__(self, cols, x0, y_top, cw=1.0, rh=0.62, lw=0.9, size=26, head_size=26, head_colors=None, prefix="D"):
        super().__init__()
        self.cols, self.x0, self.y_top, self.cw, self.rh, self.lw, self.size = cols, x0, y_top, cw, rh, lw, size
        self.prefix = prefix
        self.rows = {}
        self.header = VGroup(*[T(c, head_size, (head_colors or {}).get(c, DIM), weight=BOLD).move_to([self.cx(j), y_top, 0])
                               for j, c in enumerate(cols)])
        self.rule = Line([x0 - 0.1, y_top - rh / 2, 0], [x0 + lw + len(cols) * cw, y_top - rh / 2, 0]).set_stroke(RULE, 1.5)
        self.add(self.header, self.rule)

    def cx(self, j):
        return self.x0 + self.lw + (j + 0.5) * self.cw

    def ry(self, i):
        return self.y_top - (i + 1) * self.rh

    def make_row(self, i, vals, colors=None):
        lab = M(f"{self.prefix}_{i}", size=28, color=DIM).move_to([self.x0 + 0.35, self.ry(i), 0])
        cells = [T(str(v), self.size, (colors or {}).get(j, FG), weight=BOLD).move_to([self.cx(j), self.ry(i), 0])
                 for j, v in enumerate(vals)]
        g = VGroup(lab, *cells)
        self.rows[i] = g
        return g

    def cell(self, i, j):
        return self.rows[i][1 + j]

    def new_cell(self, i, j, val, color):
        return T(str(val), self.size, color, weight=BOLD).move_to([self.cx(j), self.ry(i), 0])

    def pointer(self, i):
        p = Triangle(fill_color=PEN, fill_opacity=1, stroke_width=0).scale(0.11).rotate(-PI / 2)
        return p.move_to([self.x0 - 0.2, self.ry(i), 0])

    def row_box(self, i, color=C2, pad=0.1):
        g = VGroup(self.rows[i])
        return pen_box(VGroup(*[Dot(radius=0.01).move_to(p) for p in
                                [[self.x0 - 0.1, self.ry(i) + self.rh / 2 - 0.12, 0],
                                 [self.x0 + self.lw + len(self.cols) * self.cw, self.ry(i) - self.rh / 2 + 0.12, 0]]]),
                       seed=5, pad=pad, color=color)


class Strip(VGroup):
    """An array strip: name + cells."""

    def __init__(self, name, color, vals, cw=0.78, ch=0.55, size=22):
        super().__init__()
        self.nm = T(name, size, color, weight=BOLD)
        self.cells = []
        for j, v in enumerate(vals):
            r = Rectangle(width=cw, height=ch).set_fill(color, 0.12).set_stroke(color, 2)
            t = T(str(v), size, FG, weight=BOLD).move_to(r)
            g = VGroup(r, t)
            g.move_to([j * cw, 0, 0])
            self.cells.append(g)
        body = VGroup(*self.cells)
        self.nm.next_to(body, LEFT, buff=0.25)
        self.add(self.nm, body)
        self.body = body

    def set(self, j, val, color=FG):
        new = T(str(val), self.cells[j][1].font_size, color, weight=BOLD).move_to(self.cells[j][0])
        return Transform(self.cells[j][1], new)

C_PREV, C_CUR, C_DEF, C_BAD, C_GOOD = C5, C4, C1, C3, C2

CODE_BF = '''BellmanFord(G = (V, E), w, s):
    prev[v] = +∞ for every v in V       // prev = D_0
    prev[s] = 0
    for i = 1 to n:
        cur = copy of prev              // the D_{i-1}(v) term
        for each u in V:
            if prev[u] ≠ +∞:
                for each edge (u, v) in Adj[u]:
                    if prev[u] + w(u, v) < cur[v]:
                        cur[v] = prev[u] + w(u, v)
        // now cur = D_i and prev = D_{i-1}
        if i == n:
            for each v in V:
                if cur[v] < prev[v]:
                    return NEGATIVE_CYCLE
            return prev                 // D_{n-1}: the distances
        prev = cur'''

BF_BASE = {"s": (-2.5, 0.0), "a": (0.0, 1.4), "b": (0.0, -1.4), "t": (2.5, 0.0)}
BF_W = {("s", "a"): "2", ("s", "b"): "5", ("b", "a"): "−4", ("a", "b"): "5", ("a", "t"): "2"}
BF_SIDE = {("s", "a"): -1, ("s", "b"): 1, ("a", "t"): -1}
D_ROWS = {0: ["0", INF, INF, INF], 1: ["0", "2", "5", INF], 2: ["0", "1", "5", "4"], 3: ["0", "1", "5", "3"], 4: ["0", "1", "5", "3"]}
D_ROWS_V = {0: ["0", INF, INF, INF], 1: ["0", "2", "5", INF], 2: ["0", "1", "5", "4"], 3: ["0", "1", "4", "3"], 4: ["0", "0", "4", "3"]}
VERTS = ["s", "a", "b", "t"]


def bf_net(scale=1.0, center=(0, 0), w=None):
    pos = {k: (center[0] + x * scale, center[1] + y * scale) for k, (x, y) in BF_BASE.items()}
    return Net(pos, w or BF_W, side=BF_SIDE, r=max(0.26, 0.36 * scale), nfont=max(18, int(26 * scale)),
               lfont=max(16, int(22 * scale)), lab_off=0.3 * max(0.8, scale))


def punch_card(n=4, filled=0):
    box = RoundedRectangle(width=2.6, height=1.5, corner_radius=0.15).set_fill(PANEL, 1).set_stroke(C_PREV, 2.4)
    holes = VGroup(*[Circle(radius=0.17).set_stroke(DIM, 2).set_fill(BG, 1) for _ in range(n)]).arrange(RIGHT, buff=0.22)
    holes.move_to(box).shift(DOWN * 0.2)
    lab = T("rail pass", 18, C_PREV, weight=BOLD).move_to(box.get_top() + DOWN * 0.32)
    return VGroup(box, holes, lab)


def stair_loop(size=2.6):
    """Penrose-stair style sketch: a square loop with steps that always go down."""
    h = size / 2
    corners = [np.array(p, dtype=float) for p in ([-h, h, 0], [h, h, 0], [h, -h, 0], [-h, -h, 0])]
    sides = VGroup()
    steps = VGroup()
    for k in range(4):
        a, b = corners[k], corners[(k + 1) % 4]
        sides.add(Line(a, b).set_stroke(DIM, 2.6))
        d = (b - a)
        n = np.array([d[1], -d[0], 0]) / np.linalg.norm(d)
        for j in range(1, 4):
            p = a + d * j / 4
            steps.add(Line(p - n * 0.14, p + n * 0.14).set_stroke(DIM, 2.6))
    path = VMobject().set_points_as_corners(corners + [corners[0]])
    return VGroup(sides, steps), path


# ═════════════════════════════════════════════════════════════════════
class S1Hook(Lesson):
    def construct(self):
        self.add(self.cm)
        G = bf_net(1.2, (-2.4, 0.2))
        with self.voice("s1_a") as v:
            self.nb(v)
            self.play(LaggedStart(*[FadeIn(n, shift=RISE) for n in G.nodes.values()], lag_ratio=0.15, run_time=1.2))
            self.play(LaggedStart(*[Create(a) for a in G.arrows.values()], lag_ratio=0.12, run_time=1.2),
                      LaggedStart(*[FadeIn(l) for l in G.labs.values()], lag_ratio=0.12, run_time=1.2))
            self.nb(v)
            pc = pen_circle(G.labs[("b", "a")], pad=0.16)
            self.play(draw(pc))
        run = T("2", 30, PEN, weight=BOLD).move_to(G.nodes["a"].get_center() + RIGHT * 1.0 + UP * 0.1)
        with self.voice("s1_b") as v:
            self.nb(v)
            self.play(G.lit([("s", "a")]), FadeIn(run, shift=RISE))
            self.nb(v)
            self.play(G.reset(0.3))
            self.play(G.lit([("s", "b"), ("b", "a")]), Transform(run, T("5 − 4", 30, PEN, weight=BOLD).move_to(run)))
            self.nb(v)
            self.play(Transform(run, T("5 − 4 = 1", 30, C_GOOD, weight=BOLD).move_to(run, aligned_edge=LEFT)))
        R = 2.3
        chips = [chipt("Dijkstra", BLUEGREY, 24), chipt("a = 2", BLUEGREY, 24), chipt("t = 4", BLUEGREY, 24)]
        for i, c in enumerate(chips):
            c.move_to([R + 0.9, 2.5 - i * 0.95, 0])
            c.align_to([R, 0, 0], LEFT)
        with self.voice("s1_c") as v:
            self.nb(v)
            self.play(G.reset(0.3), FadeOut(run), FadeIn(chips[0], shift=RISE))
            self.nb(v)
            self.play(FadeIn(chips[1], shift=RISE))
            self.nb(v)
            self.play(FadeIn(chips[2], shift=RISE))
            x = strike(chips[2], WARN, 4)
            x = Line(chips[2].get_left() + RIGHT * 0.1, chips[2].get_right() + LEFT * 0.1).set_stroke(WARN, 4)
            self.play(Create(x))
            self.nb(v)
            nt = note("true d(t) = 3", R, -0.3, 26)
            self.play(FadeIn(nt, shift=RISE))
        dist = VGroup(G.tag("s", "0", C_GOOD, DOWN), G.tag("a", "1", C_GOOD, UP), G.tag("b", "5", C_GOOD, DOWN), G.tag("t", "3", C_GOOD, DOWN))
        cap = left(S("s → b → a → t: 5 − 4 + 2 = 3", 30, FG), -3.2)
        with self.voice("s1_d") as v:
            self.nb(v)
            self.play(FadeOut(VGroup(*chips, x, nt)), LaggedStart(*[FadeIn(d, shift=RISE) for d in dist], lag_ratio=0.2, run_time=1.4))
            self.nb(v)
            self.play(G.lit([("s", "b"), ("b", "a"), ("a", "t")]), FadeIn(cap, shift=RISE))
        q = S("distances, or\nNEGATIVE_CYCLE?", 32, FG, line_spacing=0.9)
        q.move_to([R + 2.0, 1.2, 0]).align_to([R, 0, 0], LEFT)
        with self.voice("s1_e") as v:
            self.nb(v)
            self.play(G.reset(0.3), FadeOut(cap), FadeIn(q, shift=RISE))
        with self.voice("s1_f") as v:
            self.nb(v)
            self.wipe(0.6)
            title = title_card("Bellman–Ford as dynamic programming", "One more edge per round. One more round to check.")
            title.scale_to_fit_width(11.2).set_x(-5.6 + title.width / 2)
            self.play(Write(title[0]), run_time=1.4)
            self.play(FadeIn(title[1], shift=RISE))
        with self.voice("s1_g") as v:
            self.nb(v)
            self.play(slide_out(title))
            parts = VGroup(*[chipt(t, c, 24) for t, c in (("(a) recurrence", C1), ("(b) n − 1 edges", C2),
                                                           ("(c) negative cycles", C3), ("(d) pseudocode", C4))])
            parts.arrange(RIGHT, buff=0.3).move_to([0, 0, 0]).set_x(-0.2)
            self.play(rise_in(*parts))
            self.nb(v)
            u = pen_underline(parts, buff=0.25)
            self.play(draw(u))
        self.wait(0.5)


# ═════════════════════════════════════════════════════════════════════
class S2Subproblem(Lesson):
    def construct(self):
        self.add(self.cm)
        with self.voice("s2_a") as v:
            self.nb(v)
            c = self.card("The subproblem", "the best walk on an edge budget")
            self.wait(v.until(0.85))
            self.gone(*c)
        d1 = M("D_i(v)", "=\\min\\text{ weight of an }s\\to v\\text{ walk with }\\le i\\text{ edges}", size=40, color=C_DEF)
        left(d1, 2.7)
        d2 = left(M("+\\infty\\text{ if no such walk}", size=34, color=C_DEF), 1.9)
        with self.voice("s2_b") as v:
            self.nb(v)
            self.play(Write(d1), run_time=1.6)
            self.nb(v)
            self.play(FadeIn(d2, shift=RISE))
        card = punch_card().move_to([-4.6, -0.7, 0])
        G = bf_net(0.6, (4.6, -0.9))
        lab = T("i punches", 20, DIM).next_to(card, DOWN, buff=0.25)
        with self.voice("s2_c") as v:
            self.nb(v)
            self.play(FadeIn(card, shift=RISE), FadeIn(G, shift=RISE), FadeIn(lab), run_time=0.5)
            self.nb(v)
            holes = card[1]
            self.play(holes[0].animate.set_fill(PEN, 1).set_stroke(PEN), G.lit([("s", "a")]))
            self.nb(v)
            self.play(G.lit([("a", "t")]), holes[1].animate.set_fill(PEN, 1).set_stroke(PEN))
            self.play(LaggedStart(*[h.animate.set_fill(PEN, 1).set_stroke(PEN) for h in holes[2:]], lag_ratio=0.3, run_time=0.5))
            used = T("pass used up", 20, C_BAD).move_to(lab)
            self.play(Transform(lab, used))
        tb = DTable(VERTS, -2.9, 0.0, cw=0.85, lw=0.8, size=24, head_size=22)
        with self.voice("s2_d") as v:
            self.nb(v)
            self.play(*[h.animate.set_fill(BG, 1).set_stroke(DIM) for h in card[1]], G.reset(0.4),
                      Transform(lab, T("zero punches", 20, DIM).move_to(lab)))
            self.nb(v)
            r0 = tb.make_row(0, D_ROWS[0])
            self.play(FadeIn(tb.header), FadeIn(tb.rule), FadeIn(r0[0]), FadeIn(r0[1]))
            self.nb(v)
            self.play(LaggedStart(*[FadeIn(c, shift=RISE) for c in r0[2:]], lag_ratio=0.25, run_time=0.9))
        c1 = left(M("+\\infty + c = +\\infty", size=34), -2.75)
        c2 = left(M("\\min\\varnothing = +\\infty", size=34), -3.4)
        with self.voice("s2_e") as v:
            self.nb(v)
            self.play(FadeIn(c1, shift=RISE))
            self.nb(v)
            self.play(FadeIn(c2, shift=RISE))
        with self.voice("s2_f") as v:
            self.nb(v)
            G2 = G
            a, b = G2.nodes["a"].get_center(), G2.nodes["b"].get_center()
            loop = pen_arrow(a + RIGHT * 0.5 + UP * 0.2, b + RIGHT * 0.5 + DOWN * 0.2, seed=4, bend=-1.2)
            self.play(draw(loop))
            self.nb(v)
            n = note("walks may repeat vertices", 2.6, -2.6, 24)
            self.play(FadeIn(n, shift=RISE))
        self.wait(1.0)


# ═════════════════════════════════════════════════════════════════════
class S3Recurrence(Lesson):
    def construct(self):
        self.add(self.cm)
        q = left(S("How does the best walk end?", 38, FG), 3.2)
        with self.voice("s3_a") as v:
            self.nb(v)
            c = self.card("Part (a): the recurrence", "how does the best walk end?")
            self.wait(v.until(0.62))
            self.gone(*c)
            self.nb(v)
            self.play(rise_in(q))
        # branch rows
        def walk_row(y, with_edge):
            s = T("s", 24, FG, weight=BOLD).move_to([-5.3, y, 0])
            if with_edge:
                u = T("u", 24, FG, weight=BOLD).move_to([-2.9, y, 0])
                vv = T("v", 24, FG, weight=BOLD).move_to([-1.7, y, 0])
                w = wavy([-5.05, y, 0], [-3.15, y, 0])
                e = Arrow([-2.65, y, 0], [-1.95, y, 0], buff=0, stroke_width=4, color=PEN, tip_length=0.18)
                lab = T("≤ i − 1 edges", 20, C_PREV).next_to(w, UP, buff=0.12)
                return VGroup(s, w, u, e, vv), lab
            vv = T("v", 24, FG, weight=BOLD).move_to([-1.7, y, 0])
            w = wavy([-5.05, y, 0], [-1.95, y, 0])
            lab = T("≤ i − 1 edges", 20, C_PREV).next_to(w, UP, buff=0.12)
            return VGroup(s, w, vv), lab
        r1, l1 = walk_row(1.7, False)
        r2, l2 = walk_row(0.3, True)
        c1 = T("case 1", 18, DIM).move_to([-6.8, 1.95, 0], aligned_edge=LEFT)
        c2 = T("case 2", 18, DIM).move_to([-6.8, 0.55, 0], aligned_edge=LEFT)
        m1 = M("D_{i-1}(v)", size=36, color=C_PREV).move_to([0.2, 1.7, 0], aligned_edge=LEFT)
        m2 = M("D_{i-1}(u)", "+w(u,v)", size=36, color=C_PREV).move_to([0.2, 0.3, 0], aligned_edge=LEFT)
        with self.voice("s3_b") as v:
            self.nb(v)
            self.play(FadeIn(c1), FadeIn(c2))
            self.nb(v)
            self.play(FadeIn(r1), FadeIn(l1))
            self.play(FadeIn(m1, shift=RISE))
        with self.voice("s3_c") as v:
            self.nb(v)
            self.play(FadeIn(r2[2:]), FadeIn(r2[0]), FadeIn(r2[4]))
            self.nb(v)
            self.play(FadeIn(r2[1]), FadeIn(l2), FadeIn(m2, shift=RISE))
        rec = M("D_i(v)=\\min\\Big(", "D_{i-1}(v)", ",\\ \\min_{(u,v)\\in E}\\big(D_{i-1}(u)+w(u,v)\\big)\\Big)", size=38, color=C_DEF)
        left(rec, 0.4)
        with self.voice("s3_d") as v:
            self.nb(v)
            self.play(FadeOut(VGroup(r1, l1, r2, l2, c1, c2)), m1.animate.move_to([-4.0, 0.4, 0]), m2.animate.move_to([-0.5, 0.4, 0]),
                      run_time=0.9)
            self.nb(v)
            self.play(ReplacementTransform(VGroup(m1, m2), rec), run_time=1.1)
            bx = pen_box(rec, pad=0.2, color=C_DEF)
            self.play(draw(bx))
        n1 = left(margin_note("≥ : every walk is in a case", 24), -0.9, -5.4)
        n2 = left(margin_note("≤ : every term is a real walk", 24), -1.45, -5.4)
        n3 = left(margin_note("+∞ never wins", 24), -2.0, -5.4)
        mr = margin_rule(-5.7, -0.65, -2.3)
        with self.voice("s3_e") as v:
            self.nb(v)
            self.play(Create(mr), FadeIn(n1, shift=RISE))
        with self.voice("s3_f") as v:
            self.nb(v)
            self.play(FadeIn(n2, shift=RISE))
            self.nb(v)
            self.play(FadeIn(n3, shift=RISE))
        fact = M("D_i(v)\\le D_{i-1}(v)", size=36, color=C_PREV).move_to([2.8, -1.4, 0])
        with self.voice("s3_g") as v:
            self.nb(v)
            self.play(FadeIn(fact, shift=RISE))
            ld = leader(fact.get_top() + UP * 0.05, rec[1].get_bottom() + DOWN * 0.1)
            self.play(Create(ld))
        tp = tip("Name the last edge.")
        tp.move_to([0.8, -2.8, 0])
        with self.voice("s3_h") as v:
            self.nb(v)
            self.gone(n1, n2, n3, mr, fact, ld)
            tp.move_to([-1.0, -1.6, 0])
            self.nb(v)
            self.play(FadeIn(tp[:3], shift=RISE))
            self.play(draw(tp[3]))
        self.wait(1.0)


# ═════════════════════════════════════════════════════════════════════
class S4Trace(Lesson):
    def construct(self):
        self.add(self.cm)
        G = bf_net(0.85, (-4.0, 0.3))
        tb = DTable(VERTS, 0.3, 2.5, cw=1.0, rh=0.68, lw=0.95, size=28)
        for i in range(5):
            tb.make_row(i, D_ROWS[i])
        ptr = tb.pointer(0)
        with self.voice("s4_a") as v:
            self.nb(v)
            self.play(FadeIn(G), FadeIn(tb.header), FadeIn(tb.rule), FadeIn(tb.rows[0]))
            self.nb(v)
            self.play(FadeIn(ptr))
        def row_in(i, changed, copy_anim=True):
            """row i appears as a copy of row i-1 (lilac only on changed cells later)."""
            g = tb.rows[i]
            for j in range(4):
                g[1 + j].set_color(FG)
            return g
        # row 1
        prev_g = tb.rows[0]
        r1 = tb.rows[1]
        r1[1 + 1].set_color(FG); r1[1 + 2].set_color(FG)
        r1c = tb.make_row(1, D_ROWS[0])  # copy of D_0 first
        with self.voice("s4_b") as v:
            self.nb(v)
            self.play(FadeIn(r1c, shift=RISE), ptr.animate.move_to([tb.x0 - 0.2, tb.ry(1), 0]))
            self.nb(v)
            new_a = tb.new_cell(1, 1, "2", C_CUR)
            self.play(G.lit([("s", "a")]), Transform(r1c[2], new_a))
            self.nb(v)
            new_b = tb.new_cell(1, 2, "5", C_CUR)
            self.play(G.lit([("s", "b")]), Transform(r1c[3], new_b))
            self.nb(v)
            self.play(r1c[4].animate.set_color(DIM))
        tb.rows[1] = r1c
        # row 2
        r2c = tb.make_row(2, D_ROWS[1])
        old = VGroup()
        with self.voice("s4_c") as v:
            self.nb(v)
            self.play(G.reset(0.3), *[r1c[k].animate.set_color(FG) for k in (2, 3)], FadeIn(r2c, shift=RISE),
                      ptr.animate.move_to([tb.x0 - 0.2, tb.ry(2), 0]))
            self.nb(v)
            old = T("2", 16, DIM).move_to(tb.cell(2, 1).get_center() + np.array([0.3, 0.2, 0]))
            old_x = Line(old.get_left(), old.get_right()).set_stroke(DIM, 2)
            self.play(G.lit([("b", "a")]), Transform(r2c[2], tb.new_cell(2, 1, "1", C_CUR)), FadeIn(old), Create(old_x))
            self.nb(v)
            self.play(G.reset(0.2), G.lit([("a", "t")]), Transform(r2c[4], tb.new_cell(2, 3, "4", C_CUR)))
        tb.rows[2] = r2c
        # row 3
        r3c = tb.make_row(3, D_ROWS[2])
        with self.voice("s4_d") as v:
            self.nb(v)
            self.play(G.reset(0.3), *[r2c[k].animate.set_color(FG) for k in (2, 4)], FadeOut(VGroup(old, old_x)),
                      FadeIn(r3c, shift=RISE), ptr.animate.move_to([tb.x0 - 0.2, tb.ry(3), 0]))
            self.nb(v)
            self.play(G.lit([("a", "t")]), Transform(r3c[4], tb.new_cell(3, 3, "3", C_CUR)))
            self.nb(v)
            self.play(G.reset(0.4), r3c[4].animate.set_color(FG))
        tb.rows[3] = r3c
        r4c = tb.make_row(4, D_ROWS[3])
        ticks = VGroup(*[C("✓", 20, C_GOOD, weight=BOLD).move_to(tb.cell(4, j).get_center() + np.array([0.38, 0.2, 0])) for j in range(4)])
        with self.voice("s4_e") as v:
            self.nb(v)
            self.play(FadeIn(r4c, shift=RISE), ptr.animate.move_to([tb.x0 - 0.2, tb.ry(4), 0]), run_time=0.4)
            self.play(LaggedStart(*[FadeIn(t) for t in ticks], lag_ratio=0.15, run_time=0.4))
            self.nb(v)
            bx = tb.row_box(3, C_GOOD)
            self.play(draw(bx))
        with self.voice("s4_f") as v:
            self.nb(v)
            pa = pen_arrow([tb.x0 + 4.9, tb.ry(2), 0], [tb.x0 + 4.9, tb.ry(3) + 0.12, 0], seed=2, bend=-0.6)
            self.play(draw(pa))
            self.nb(v)
            n = note("each row reads only the row above", 0.3, -2.2, 26)
            self.play(FadeIn(n, shift=RISE))
        self.wait(1.0)


# ═════════════════════════════════════════════════════════════════════
class S5CutTheLoop(Lesson):
    def construct(self):
        self.add(self.cm)
        with self.voice("s5_a") as v:
            self.nb(v)
            c = self.card("Part (b): n − 1 edges are enough", "cut the loop")
            self.wait(v.until(0.85))
            self.gone(*c)
        goal = left(M("\\text{Show: }D_{n-1}(v)=d(v)", size=38, color=FG), 3.2)
        with self.voice("s5_b") as v:
            self.nb(v)
            self.play(FadeIn(goal, shift=RISE))
        form = left(M("k\\ge n\\text{ edges}\\ \\to\\ k+1\\ge n+1\\text{ vertices}", size=30, color=FG), 1.9)
        slots = VGroup(*[Circle(radius=0.28).set_fill(PANEL, 1).set_stroke(C_PREV, 2.2) for _ in range(5)]).arrange(RIGHT, buff=0.9)
        for k, sl in enumerate(slots):
            sl.add(T(str(k + 1), 22, FG).move_to(sl))
        slots.move_to([-2.5, 0.7, 0])
        boxes = VGroup(*[RoundedRectangle(width=0.9, height=0.6, corner_radius=0.1).set_fill(PANEL, 1).set_stroke(DIM, 2) for _ in range(4)]).arrange(RIGHT, buff=1.15)
        for nm, bx in zip(VERTS, boxes):
            bx.add(T(nm, 24, FG, weight=BOLD).move_to(bx))
        boxes.move_to([-2.5, -1.2, 0])
        mapping = [0, 1, 2, 1, 3]
        links = VGroup(*[Line(slots[k].get_bottom(), boxes[mapping[k]].get_top(), stroke_width=2).set_color(DIM) for k in range(5)])
        with self.voice("s5_c") as v:
            self.nb(v)
            pg = left(margin_note("pigeonhole", 28), 2.7, -3.0)
            pg.move_to([-0.5, 2.5, 0])
            self.play(FadeIn(pg, shift=RISE))
            self.nb(v)
            self.play(FadeIn(form, shift=RISE), FadeIn(slots), FadeIn(boxes))
            self.play(Create(links), run_time=1.0)
            pb = pen_box(boxes[1], pad=0.15)
            self.play(draw(pb))
        # example walk
        G = bf_net(0.8, (3.9, -0.6))
        chips = VGroup(*[chipt(n, FG if n != "a" else C_DEF, 24) for n in ["s", "a", "b", "a", "t"]])
        chips.arrange(RIGHT, buff=0.45)
        chips.move_to([0, 0, 0]).set_x(X0 + chips.width / 2 + 0.2).set_y(2.4)
        with self.voice("s5_d") as v:
            self.nb(v)
            self.gone(form, slots, boxes, links, pb, pg)
            self.play(FadeIn(chips, shift=RISE), FadeIn(G))
            self.play(G.lit([("s", "a"), ("a", "b"), ("b", "a"), ("a", "t")]))
            self.nb(v)
            wl = T("4 edges · weight 5", 26, FG).next_to(chips, DOWN, buff=1.45).align_to(chips, LEFT)
            self.play(FadeIn(wl, shift=RISE))
            self.nb(v)
            ca = VGroup(chips[1], chips[3])
            pcs = VGroup(pen_circle(chips[1], seed=3, pad=0.12), pen_circle(chips[3], seed=4, pad=0.12))
            self.play(draw(pcs))
        cyc_lab = T("w(C) = 5 − 4 = 1", 30, C_BAD, weight=BOLD)
        with self.voice("s5_e") as v:
            self.nb(v)
            cb = pen_box(VGroup(chips[1], chips[2], chips[3]), pad=0.2, color=C_BAD, seed=6)
            self.play(FadeOut(pcs), draw(cb), G.reset(0.2))
            self.play(G.lit([("a", "b"), ("b", "a")], C_BAD))
            self.nb(v)
            cyc_lab.next_to(wl, DOWN, buff=0.3).align_to(wl, LEFT)
            self.play(FadeIn(cyc_lab, shift=RISE))
        cut_lab = T("weight 5 − 1 = 4", 28, C_GOOD, weight=BOLD).move_to(wl, aligned_edge=LEFT)
        with self.voice("s5_f") as v:
            self.nb(v)
            self.play(chips[2].animate.fade(0.7), chips[3].animate.fade(0.7), FadeOut(cb), run_time=0.5)
            self.play(chips[4].animate.next_to(chips[1], RIGHT, buff=0.45), FadeOut(VGroup(chips[2], chips[3])), G.reset(0.2), run_time=0.7)
            self.play(G.lit([("s", "a"), ("a", "t")], C_GOOD))
            self.nb(v)
            self.play(Transform(wl, cut_lab), FadeOut(cyc_lab))
        short = VGroup(chips[0], chips[1], chips[4])
        with self.voice("s5_g") as v:
            self.nb(v)
            ln = leader([-1.9, 2.4, 0], [chips[2].get_left()[0] - 0.18, 2.4, 0])
            nt = note("reachable C ⇒ w(C) ≥ 0 ⇒ cutting never hurts", -1.8, 2.45, 26, maxw=6.2)
            self.play(Create(ln))
            self.nb(v)
            self.play(FadeIn(nt, shift=RISE))
        with self.voice("s5_h") as v:
            self.nb(v)
            ghost = chips[1].copy().set_opacity(0.0)
            self.play(FadeOut(ln), run_time=0.3)
            self.nb(v)
            br = brace_note(short, "≤ n − 1 edges", DOWN, size=26)
            self.play(Create(br[0]), FadeIn(br[1]))
        w1 = left(M("w(W)\\ge D_{n-1}(v)", size=38, color=C_DEF), -0.9)
        n2 = note("finitely many short walks: the min is attained", -6.2, -1.8, 26, maxw=7.5)
        with self.voice("s5_i") as v:
            self.nb(v)
            self.wipe(0.5, keep=(goal,))
            self.add(self.cm) if self.cm not in self.mobjects else None
            w1.move_to([0, 1.2, 0]).set_x(X0 + w1.width / 2)
            self.play(FadeIn(w1, shift=RISE))
            self.nb(v)
            n2.move_to([X0 + n2.width / 2, 0.2, 0])
            self.play(FadeIn(n2, shift=RISE))
        res = left(M("D_{n-1}(v)=d(v)", size=44, color=C_GOOD), -1.2)
        inf = left(T("+∞ if unreachable", 22, DIM), -2.0)
        with self.voice("s5_j") as v:
            self.nb(v)
            self.play(FadeIn(res, shift=RISE), FadeIn(inf, shift=RISE))
            gb = pen_box(res, pad=0.2, color=C_GOOD)
            self.play(draw(gb))
        tp = tip("Pigeonhole, then cut the loop.")
        with self.voice("s5_k") as v:
            self.nb(v)
            self.wipe(0.5, keep=(goal,))
            tp.move_to([-0.8, -0.4, 0])
            self.play(FadeIn(tp[:3], shift=RISE))
            self.play(draw(tp[3]))
        self.wait(1.0)


# ═════════════════════════════════════════════════════════════════════
class S6NegCycle(Lesson):
    def construct(self):
        self.add(self.cm)
        stmt = M("\\text{negative cycle reachable}\\iff D_n(v)<D_{n-1}(v)\\text{ for some }v", size=34, color=C_DEF)
        left(stmt, 3.3)
        with self.voice("s6_a") as v:
            self.nb(v)
            c = self.card("Part (c): one more round", "the negative-cycle detector")
            self.wait(v.until(0.5))
            self.gone(*c)
            self.nb(v)
            self.play(Write(stmt), run_time=1.6)
        stair, path = stair_loop(2.6)
        stair.move_to([-3.6, -0.4, 0])
        path.move_to(stair[0].get_center())
        dot = Dot(radius=0.13, color=PEN).move_to(path.get_start())
        cnt = DecimalNumber(0, num_decimal_places=0, include_sign=False, font_size=60, color=FG)
        cnt.add_updater(lambda m: None)
        cnt_t = T("0", 60, FG, weight=BOLD).move_to([0.5, -0.4, 0])
        sk = T("an Escher staircase", 22, DIM).next_to(stair, DOWN, buff=0.3)
        with self.voice("s6_b") as v:
            self.nb(v)
            self.play(FadeIn(stair), FadeIn(dot), FadeIn(cnt_t), FadeIn(sk))
            self.nb(v)
            vals = [0, -1, -2, -3, -4]
            for k in range(1, 5):
                seg = Line(path.point_from_proportion((k - 1) / 4), path.point_from_proportion(k / 4))
                self.play(dot.animate.move_to(path.point_from_proportion(k / 4)), Transform(cnt_t, T(f"−{k}", 60, FG, weight=BOLD).move_to(cnt_t, aligned_edge=LEFT)), run_time=0.5, rate_func=linear)
            self.nb(v)
            for k in range(5, 9):
                self.play(dot.animate.move_to(path.point_from_proportion((k % 4) / 4 if k % 4 else 0.0)),
                          Transform(cnt_t, T(f"−{k}", 60, C_BAD, weight=BOLD).move_to(cnt_t, aligned_edge=LEFT)), run_time=0.4, rate_func=linear)
        nf = T("no floor", 26, C_BAD).next_to(cnt_t, DOWN, buff=0.3).align_to(cnt_t, LEFT)
        ar = VGroup(M("\\Leftarrow", size=44, color=DIM), M("\\Rightarrow", size=44, color=DIM)).arrange(RIGHT, buff=0.8)
        left(ar, 2.3)
        with self.voice("s6_c") as v:
            self.nb(v)
            self.play(FadeIn(nf, shift=RISE))
            self.nb(v)
            self.play(rise_in(*ar))
        h1 = left(S("no reachable negative cycle ⇒ nothing drops", 30, FG), 1.4)
        e1 = left(M("D_{n-1}(v)=d(v)=\\min\\text{ over all walks}", size=34, color=C_DEF), 0.5)
        with self.voice("s6_d") as v:
            self.nb(v)
            self.play(FadeOut(VGroup(stair, dot, cnt_t, nf, sk)), ar[0].animate.set_color(PEN), FadeIn(h1, shift=RISE))
            self.nb(v)
            self.play(FadeIn(e1, shift=RISE))
        t1 = left(M("D_n(v)\\ge D_{n-1}(v)", size=36), -0.5)
        t2 = left(M("D_n(v)\\le D_{n-1}(v)", size=36), -1.3)
        t3 = left(M("D_n=D_{n-1}", size=44, color=C_GOOD), -2.4)
        a1 = note("(a smaller set of walks)", -1.3, -0.5, 22)
        a2 = note("(from part a)", -1.3, -1.3, 22)
        with self.voice("s6_e") as v:
            self.nb(v)
            self.play(FadeIn(t1, shift=RISE), FadeIn(a1))
            self.nb(v)
            self.play(FadeIn(t2, shift=RISE), FadeIn(a2))
            self.nb(v)
            self.play(ReplacementTransform(VGroup(t1.copy(), t2.copy()), t3))
        h2 = left(S("nothing drops ⇒ no reachable negative cycle", 30, FG), 1.4)
        e2 = left(M("D_{n-1}(v)=D_n(v)\\le D_{n-1}(u)+w(u,v)", size=36, color=C_DEF), 0.5)
        with self.voice("s6_f") as v:
            self.nb(v)
            self.play(FadeOut(VGroup(h1, e1, t1, t2, t3, a1, a2)), ar[0].animate.set_color(DIM), ar[1].animate.set_color(PEN),
                      FadeIn(h2, shift=RISE))
            self.nb(v)
            self.play(FadeIn(e2, shift=RISE))
        n3 = left(margin_note("reachable ⇒ finite (no ∞ − ∞)", 26), -0.5)
        with self.voice("s6_g") as v:
            self.nb(v)
            self.play(FadeIn(n3, shift=RISE))
        G = bf_net(0.62, (4.5, 0.1))
        h3 = left(S("sum around a cycle", 30, FG), 1.4)
        with self.voice("s6_h") as v:
            self.nb(v)
            self.play(FadeOut(VGroup(h2, e2, n3)), FadeIn(h3, shift=RISE))
            self.nb(v)
            tg = VGroup(G.tag("a", "1", C_PREV, UP, 20), G.tag("b", "5", C_PREV, DOWN, 20))
            self.play(FadeIn(G), FadeIn(tg))
            self.play(G.lit([("a", "b"), ("b", "a")]))
        i1 = left(M("5\\le 1+5", size=38), 0.4)
        i2 = left(M("1\\le 5-4", size=38), -0.4)
        k1 = note("into b, via a → b", -3.7, 0.4, 22)
        k2 = note("into a, via b → a", -3.7, -0.4, 22)
        with self.voice("s6_i") as v:
            self.nb(v)
            self.play(FadeIn(i1, shift=RISE), FadeIn(k1))
            self.nb(v)
            self.play(FadeIn(i2, shift=RISE), FadeIn(k2))
        sm = left(M("6\\le 6+1", size=40, color=C_DEF), -1.5)
        sm2 = left(T("6 = 5 + 1       6 = 1 + 5", 20, DIM), -2.0)
        gen = M("\\sum D_{n-1}(v_j)", "\\le", "\\sum D_{n-1}(v_{j-1})", "+\\,w(C)", size=34, color=C_DEF)
        left(gen, -2.8)
        with self.voice("s6_j") as v:
            self.nb(v)
            self.play(FadeIn(sm, shift=RISE), FadeIn(sm2, shift=RISE), FadeIn(gen, shift=RISE))
            self.nb(v)
            st = VGroup(rough_line(gen[0].get_left() + LEFT * 0.05, gen[0].get_right() + RIGHT * 0.05, seed=3, color=C_BAD, width=3.5),
                        rough_line(gen[2].get_left() + LEFT * 0.05, gen[2].get_right() + RIGHT * 0.05, seed=4, color=C_BAD, width=3.5))
            self.play(draw(st))
        fin = left(M("0\\le w(C)", size=46, color=C_GOOD), -3.55)
        with self.voice("s6_k") as v:
            self.nb(v)
            self.play(FadeIn(fin, shift=RISE))
            fb = pen_box(fin, pad=0.15, color=C_GOOD)
            self.play(draw(fb))
        tp = tip("Sum around the cycle. The D's cancel.")
        with self.voice("s6_l") as v:
            self.nb(v)
            self.wipe(0.5, keep=(stmt,))
            tp.move_to([-0.8, -0.4, 0])
            self.play(FadeIn(tp[:3], shift=RISE))
            self.play(draw(tp[3]))
        self.wait(1.0)


# ═════════════════════════════════════════════════════════════════════
class S7SeeTheDrop(Lesson):
    def construct(self):
        self.add(self.cm)
        Gv_w = dict(BF_W)
        Gv_w[("a", "b")] = "3"
        G = bf_net(1.0, (0.0, 0.3), Gv_w)
        # start with the original 5 label, then swap to 3
        old5 = T("5", G.lfont, FG)
        three = G.labs[("a", "b")]
        five = backstroke(T("5", G.lfont, FG)).move_to(three)
        G.remove(three)
        G.add(five)
        cl = left(M("w(C)=3-4=-1", size=38, color=C_BAD), -3.2)
        with self.voice("s7_a") as v:
            self.nb(v)
            self.play(FadeIn(G))
            self.nb(v)
            three.move_to(five)
            self.play(swap_label(five, three))
            G.remove(five)
            self.remove(five)
            pc = pen_circle(three, pad=0.14)
            self.play(draw(pc))
            self.nb(v)
            G.add(three)
            self.play(G.lit([("a", "b"), ("b", "a")], C_BAD), FadeIn(cl, shift=RISE))
        tb = DTable(VERTS, 0.3, 2.5, cw=1.0, rh=0.68, lw=0.95, size=28)
        for i in range(5):
            tb.make_row(i, D_ROWS_V[i])
        ptr = tb.pointer(0)
        with self.voice("s7_b") as v:
            self.nb(v)
            self.play(VGroup(G, pc).animate.scale(0.85).move_to([-3.9, 0.2, 0]), cl.animate.move_to([-6.2 + cl.width / 2, -2.2, 0]), run_time=0.9)
            self.play(FadeIn(tb.header), FadeIn(tb.rule), LaggedStart(*[FadeIn(tb.rows[i], shift=RISE) for i in range(3)], lag_ratio=0.3, run_time=1.4))
            self.nb(v)
            for k in (2,):
                pass
            self.play(FadeIn(ptr))
            r3 = tb.make_row(3, D_ROWS_V[2])
            self.play(FadeIn(r3, shift=RISE), ptr.animate.move_to([tb.x0 - 0.2, tb.ry(3), 0]))
            self.play(G.reset(0.2), G.lit([("a", "b"), ("a", "t")], PEN), Transform(r3[3], tb.new_cell(3, 2, "4", C_CUR)),
                      Transform(r3[4], tb.new_cell(3, 3, "3", C_CUR)))
            tb.rows[3] = r3
        r4 = tb.make_row(4, D_ROWS_V[3])
        with self.voice("s7_c") as v:
            self.nb(v)
            self.play(FadeIn(r4, shift=RISE), ptr.animate.move_to([tb.x0 - 0.2, tb.ry(4), 0]), G.reset(0.2))
            self.nb(v)
            self.play(G.lit([("b", "a")], C_BAD), Transform(r4[2], tb.new_cell(4, 1, "0", C_BAD)))
            pc2 = pen_circle(r4[2], pad=0.18, color=C_BAD)
            self.play(draw(pc2))
        stair, _ = stair_loop(2.6)
        stair.scale(0.4).move_to([4.9, -3.3, 0])
        with self.voice("s7_d") as v:
            self.nb(v)
            ret = left(T("return NEGATIVE_CYCLE", 28, C_BAD, weight=BOLD), -2.2, 0.3)
            self.play(FadeIn(ret, shift=RISE))
            self.nb(v)
            self.play(FadeIn(stair))
        self.wait(1.0)


# ═════════════════════════════════════════════════════════════════════
class S8Pseudocode(Lesson):
    def construct(self):
        self.add(self.cm)
        with self.voice("s8_a") as v:
            self.nb(v)
            c = self.card("Part (d): bottom-up, two rows", "O(n(n + m)) time · O(n) extra space")
            self.wait(v.until(0.85))
            self.gone(*c)
        ghost = VGroup(*[VGroup(*[Rectangle(width=0.78, height=0.5).set_stroke(DIM, 1.5) for _ in range(4)]).arrange(RIGHT, buff=0) for _ in range(3)]).arrange(DOWN, buff=0.12)
        ghost.move_to([-2.0, 0.2, 0])
        gl = VGroup(*[M(f"D_{{i{s}}}", size=26, color=DIM).next_to(ghost[k], LEFT, buff=0.3) for k, s in enumerate(["-2", "-1", ""])])
        prev = Strip("prev", C_PREV, ["0", INF, INF, INF])
        cur = Strip("cur", C_CUR, ["0", INF, INF, INF])
        with self.voice("s8_b") as v:
            self.nb(v)
            self.play(FadeIn(ghost), FadeIn(gl))
            self.play(ghost[1].animate.set_stroke(C_PREV, 3), ghost[2].animate.set_stroke(C_CUR, 3))
            self.nb(v)
            for s_, y in ((prev, 0.9), (cur, -0.3)):
                s_.move_to([0, y, 0]).set_x(-2.6 + s_.width / 2)
            self.play(FadeOut(ghost), FadeOut(gl), FadeIn(prev), FadeIn(cur))
        cb = CodeBlock(CODE_BF, font_size=16, language="text")
        cb.move_to([-6.9 + cb.width / 2, 0, 0]).set_y(-0.1)
        strips = VGroup(prev, cur)
        with self.voice("s8_c") as v:
            self.nb(v)
            self.play(strips.animate.scale(0.8).move_to([4.2, 3.0, 0]).set_x(7.0 - strips.width * 0.8 / 2 - 0.0) if False else strips.animate.scale(0.7).move_to([5.0, 3.1, 0]),
                      run_time=0.5)
            self.play(reveal_code(cb, 1.3))
            self.nb(v)
            b1 = code_bar(cb, 1, 2)
            self.play(Create(b1))
        nt = None
        def swap_note(old, text, y=1.3):
            n = note(text, 2.95, y, 22, maxw=4.0)
            return n
        with self.voice("s8_d") as v:
            self.nb(v)
            b2 = code_bar(cb, 4)
            self.play(ReplacementTransform(b1, b2))
            self.nb(v)
            nt = swap_note(None, "copy = D_{i−1}(v) term")
            self.play(FadeIn(nt, shift=RISE))
        with self.voice("s8_e") as v:
            self.nb(v)
            b3 = code_bar(cb, 5, 9)
            self.play(ReplacementTransform(b2, b3), FadeOut(nt))
            self.nb(v)
            nt2 = swap_note(None, "each edge once, via its tail")
            self.play(FadeIn(nt2, shift=RISE))
        with self.voice("s8_f") as v:
            self.nb(v)
            pu = tok(cb, 8, "prev[u]")
            ld = leader([2.95, 0.2, 0], [cb.bg.get_right()[0], pu.get_center()[1], 0])
            mk = code_bar(cb, 8).shift(RIGHT * 0.16)
            nt3 = note("read prev, not cur", 2.95, 0.4, 24, maxw=4.0)
            self.play(FadeOut(nt2), FadeIn(nt3, shift=RISE), Create(ld), Create(mk))
            self.nb(v)
            bad_a = Transform(cur.cells[1][1], T("2", 22, C_BAD, weight=BOLD).move_to(cur.cells[1][0]))
            bad_t = Transform(cur.cells[3][1], T("4", 22, C_BAD, weight=BOLD).move_to(cur.cells[3][0]))
            wr = T("s → a → t in one round", 18, C_BAD).next_to(cur, DOWN, buff=0.3)
            self.play(bad_a, bad_t, FadeIn(wr))
        with self.voice("s8_g") as v:
            self.nb(v)
            nt4 = note("the test needs exact rows", 2.95, -1.2, 24, maxw=4.0)
            self.play(FadeOut(VGroup(ld, nt3, mk)), FadeOut(wr), FadeIn(nt4, shift=RISE),
                      Transform(cur.cells[1][1], T(INF, 22, FG, weight=BOLD).move_to(cur.cells[1][0])),
                      Transform(cur.cells[3][1], T(INF, 22, FG, weight=BOLD).move_to(cur.cells[3][0])))
        with self.voice("s8_h") as v:
            self.nb(v)
            b4 = code_bar(cb, 6)
            self.play(ReplacementTransform(b3, b4), FadeOut(nt4))
        with self.voice("s8_i") as v:
            self.nb(v)
            b5 = code_bar(cb, 11, 15)
            self.play(ReplacementTransform(b4, b5))
            self.nb(v)
            nt5 = note("round n = part (c)", 2.95, 0.4, 24, maxw=4.0)
            self.play(FadeIn(nt5, shift=RISE))
        self.wait(1.0)


# ═════════════════════════════════════════════════════════════════════
class S9Cost(Lesson):
    def construct(self):
        self.add(self.cm)
        rounds = left(T("rounds: n", 34, FG, weight=BOLD), 3.0)
        copy_b = Rectangle(width=2.0, height=0.7).set_fill(C_CUR, 0.25).set_stroke(C_CUR, 2.4)
        edge_b = Rectangle(width=3.4, height=0.7).set_fill(C_PREV, 0.25).set_stroke(C_PREV, 2.4)
        bar = VGroup(copy_b, edge_b).arrange(RIGHT, buff=0).move_to([0, 0.7, 0]).set_x(X0 + 5.4 / 2 + 0.2)
        lc = T("copy: n", 24, FG).move_to(copy_b)
        le = T("edges: m", 24, FG).move_to(edge_b)
        with self.voice("s9_a") as v:
            self.nb(v)
            self.play(FadeIn(rounds, shift=RISE))
            self.nb(v)
            self.play(FadeIn(copy_b), FadeIn(lc))
            self.nb(v)
            self.play(FadeIn(edge_b), FadeIn(le))
            self.nb(v)
            br = brace_note(bar, "O(n + m) per round", UP, size=28)
            self.play(Create(br[0]), FadeIn(br[1]))
        big = left(M("O\\big(n(n+m)\\big)", size=64, color=C_DEF), -1.2)
        with self.voice("s9_b") as v:
            self.nb(v)
            self.play(FadeIn(big, shift=RISE))
            bx = pen_box(big, pad=0.2, color=C_DEF)
            self.play(draw(bx))
            self.nb(v)
            nt = note("m < n: the copy dominates", 1.2, -1.2, 26, maxw=5.5)
            self.play(FadeIn(nt, shift=RISE))
        s_prev = Strip("prev", C_PREV, ["·"] * 4)
        s_cur = Strip("cur", C_CUR, ["·"] * 4)
        sg = VGroup(s_prev, s_cur).arrange(DOWN, buff=0.2, aligned_edge=RIGHT)
        sg.move_to([-3.2, 1.4, 0])
        gt = VGroup(*[VGroup(*[Rectangle(width=0.5, height=0.4).set_stroke(DIM, 1.5) for _ in range(4)]).arrange(RIGHT, buff=0) for _ in range(5)]).arrange(DOWN, buff=0)
        gt.move_to([3.3, 1.2, 0])
        with self.voice("s9_c") as v:
            self.nb(v)
            self.wipe(0.3, keep=())
            self.play(FadeIn(sg), run_time=0.4)
            ol = T("O(n)", 40, C_GOOD, weight=BOLD).next_to(sg, DOWN, buff=0.5)
            self.play(FadeIn(ol, shift=RISE))
            self.nb(v)
            self.play(FadeIn(gt))
            xg = Line(gt.get_corner(UL), gt.get_corner(DR)).set_stroke(C_BAD, 5)
            og = T("O(n²)", 40, C_BAD, weight=BOLD).next_to(gt, DOWN, buff=0.5)
            self.play(Create(xg), FadeIn(og, shift=RISE))
        with self.voice("s9_d") as v:
            self.nb(v)
            self.wipe(0.5)
            ck = chipt("Dijkstra: O(m + n log n), w ≥ 0", BLUEGREY, 26).move_to([0, 1.0, 0])
            ck.set_x(X0 + ck.width / 2)
            self.play(rise_in(ck))
            self.nb(v)
            cb_ = chipt("Bellman–Ford: O(n(n + m)), any w", C_DEF, 26).next_to(ck, DOWN, buff=0.4).align_to(ck, LEFT)
            self.play(rise_in(cb_))
        self.wait(1.0)


# ═════════════════════════════════════════════════════════════════════
class S10Recap(Lesson):
    def construct(self):
        self.add(self.cm)
        head = left(S("Four moves", 44, FG, bold=True), 2.8)
        lines = [left(S(t, 32, FG), y) for t, y in (("(a) Name the last edge.", 1.6), ("(b) Pigeonhole, then cut the loop.", 0.8),
                                                 ("(c) Sum around the cycle. The D's cancel.", 0.0), ("(d) Each row reads one row: keep two.", -0.8))]
        with self.voice("s10_a") as v:
            self.nb(v)
            self.play(rise_in(head))
        with self.voice("s10_b") as v:
            self.nb(v)
            self.play(FadeIn(lines[0], shift=RISE))
            self.nb(v)
            self.play(FadeIn(lines[1], shift=RISE))
        with self.voice("s10_c") as v:
            self.nb(v)
            self.play(FadeIn(lines[2], shift=RISE))
            self.nb(v)
            self.play(FadeIn(lines[3], shift=RISE))
        n1 = note("negative edge: fine", -6.2, -2.0, 28).set_color(C_GOOD)
        n2 = note("reachable negative cycle: no answer", -6.2, -2.7, 28).set_color(C_BAD)
        with self.voice("s10_d") as v:
            self.nb(v)
            self.play(FadeIn(n1, shift=RISE))
            self.nb(v)
            self.play(FadeIn(n2, shift=RISE))
        nx = chipt("next: currency arbitrage", C_DEF, 24).move_to([4.2, -3.2, 0])
        nx.set_x(5.3 - nx.width / 2 - 0.2)
        with self.voice("s10_e") as v:
            self.nb(v)
            self.play(rise_in(nx))
        l1 = left(S("n − 1 rounds to answer.", 52, FG), 0.5)
        l2 = left(S("One more round to check.", 52, FG), -0.4)
        self.wipe(0.5)
        with self.voice("s10_f") as v:
            self.nb(v)
            self.nb(v)
            self.play(FadeIn(l1, shift=RISE), run_time=0.5)
            self.nb(v)
            self.play(FadeIn(l2, shift=RISE), draw(pen_underline(l2[-5:], buff=0.12)), run_time=0.6)
        self.wait(1.2)


SCENES = ["S1Hook", "S2Subproblem", "S3Recurrence", "S4Trace", "S5CutTheLoop", "S6NegCycle", "S7SeeTheDrop",
          "S8Pseudocode", "S9Cost", "S10Recap"]
