"""Shared building blocks for manim-anything videos (ManimCE). The active project comes from project.py."""
from __future__ import annotations

import html
import json
import os
import re
from contextlib import contextmanager
from pathlib import Path

import manimpango
import numpy as np
from manim import *
from pygments import lex
from pygments.lexers import JavaLexer, get_lexer_by_name
from pygments.token import Token

from project import AUDIO, NARRATION, SLUG

ROOT = Path(__file__).parent
# Per-lesson Manim output (scene videos, text caches) unless --media_dir was given.
if Path(config.media_dir).resolve() == Path("media").resolve():
    config.media_dir = str(ROOT / "media" / SLUG)

# ── Fonts ────────────────────────────────────────────────────────────
for _f in sorted((ROOT / "fonts").glob("*.ttf")):
    manimpango.register_font(str(_f))
FONT_TEXT = "Open Sans"        # labels and body text
FONT_CODE = "JetBrains Mono"   # code only
FONT_SERIF = os.environ.get("MA_FONT_SERIF", "Charter")  # titles, headings, catchphrases, captions, margin notes (Charter ships with macOS; on Linux/Nix use "Charis SIL")
                               # (macOS system font, stand-in; Charis SIL proposed, not installed)
Text.set_default(font=FONT_TEXT)
MarkupText.set_default(font=FONT_TEXT)

# ── Palette: house style "annotated notes" (see docs/style.md) ─────────
# Flat off-black, no grid/gradient/texture. Compression test (dev/bgx2): every flat background survives
# YouTube and WhatsApp; black had the least ringing around text.
BG = os.environ.get("LESSON_BG", "#0B0B0D")  # env override only for background experiments
FG = "#EEEAE2"         # cream ink
INK = FG
DIM = "#9D9A94"
RULE = "#26262B"       # hairlines, margin rule
ACCENT = "#97A6EC"     # periwinkle: brand moments (section rule, mark dot)
PEN = "#E8BE72"        # gold: annotations and "look here" only
GRID = "#9CC3FF"
GRID_ON = os.environ.get("LESSON_GRID", "0") == "1"  # grid off (the house style never uses it)
# Concept colours: one concept keeps one colour for the whole lesson. Gold is never a concept colour.
C1, C2, C3, C4, C5 = "#97A6EC", "#7DBFA0", "#E58A78", "#C39AD8", "#6FB3C2"  # periwinkle green coral lilac teal
C_NOCOIN = C1
C_HASCOIN = C2
C_SOLDOUT = C3
C_AMBER = C5           # events role -> teal, because gold is reserved for the pen
C_MAINT = C4
HILITE = PEN           # transitions / emphasis
WARN = C3              # bad / fails (coral)
OK = C2                # good / fixed (green)
CODE_BG = "#131316"
CODE_STROKE = "#2A2A30"
PANEL = "#19191C"

STATE_COLORS = {
    "NoCoin": C_NOCOIN, "HasCoin": C_HASCOIN, "SoldOut": C_SOLDOUT, "Maintenance": C_MAINT,
}

# Code theme: types periwinkle, keywords lilac, functions gold, strings green, numbers coral
C_CONST = "#E58A78"    # constants like NO_COIN
_TOK = {
    Token.Keyword: "#C39AD8", Token.Keyword.Type: "#97A6EC", Token.Keyword.Declaration: "#97A6EC",
    Token.Name.Class: "#E8BE72", Token.Name.Function: "#E8BE72", Token.Name.Decorator: "#E8BE72",
    Token.Literal.String: "#86C4A6", Token.Literal.Number: C_CONST, Token.Comment: "#77767C",
    Token.Operator: "#C39AD8", Token.Name.Constant: C_CONST,
}


def _tok_color(ttype):
    while ttype is not None:
        if ttype in _TOK:
            return _TOK[ttype]
        ttype = ttype.parent
    return "#E6E2DA"


def T(text, size=28, color=FG, mono=False, **kw):
    """Regular text (Open Sans). mono=True switches to the code font."""
    return Text(text, font_size=size, color=color, font=FONT_CODE if mono else FONT_TEXT, **kw)


def C(text, size=28, color=FG, **kw):
    """Code-ish text: identifiers, calls, snippets (JetBrains Mono)."""
    return T(text, size, color, mono=True, **kw)


def A(text, size=28, color=FG, **kw):
    """Auto: code font if the string looks like code."""
    return T(text, size, color, mono=bool(re.search(r'[=+"();{}]', text)), **kw)


# ── Code blocks ──────────────────────────────────────────────────────
class CodeBlock(VGroup):
    """Syntax-highlighted Java rendered as one MarkupText (exact monospace layout),
    with per-line access via `.lines[i]` (VGroups of glyphs).
    """

    def __init__(self, code: str, font_size=22, bg=True, pad=0.3, upper_idents=True, language="java", **kw):
        # language: any Pygments lexer name ("java" default; e.g. "python")
        super().__init__(**kw)
        code = code.strip("\n")
        self.src_lines = code.split("\n")
        markup = []
        lexer = JavaLexer() if language == "java" else get_lexer_by_name(language)
        for ttype, val in lex(code, lexer):
            if val == "":
                continue
            color = _tok_color(ttype)
            if upper_idents and ttype in Token.Name and val.isupper() and len(val) > 1:
                color = C_CONST  # constants like NO_COIN
            parts = val.split("\n")
            for j, p in enumerate(parts):
                if p:
                    markup.append(f'<span foreground="{color}">{html.escape(p, quote=False)}</span>')
                if j < len(parts) - 1:
                    markup.append("\n")
        body = "".join(markup)
        self.text = MarkupText(
            f'<span font_features="liga=0,calt=0">{body}</span>', font_size=font_size, line_spacing=0.9,
            font=FONT_CODE,
        )
        # Split glyphs per line (MarkupText drops whitespace glyphs).
        glyphs = list(self.text.submobjects)
        counts = [sum(1 for ch in ln if not ch.isspace()) for ln in self.src_lines]
        if sum(counts) != len(glyphs):  # fallback: no per-line access
            counts = None
        self.lines = VGroup()
        idx = 0
        top = self.text.get_top()[1]
        lh = self.text.height / max(1, len(self.src_lines))
        for i, ln in enumerate(self.src_lines):
            if counts is None:
                g = VGroup()
            else:
                g = VGroup(*glyphs[idx: idx + counts[i]])
                idx += counts[i]
            if len(g) == 0:  # keep a positional anchor for blank lines
                g = VGroup(Dot(radius=0.001, fill_opacity=0).move_to(
                    [self.text.get_left()[0], top - (i + 0.5) * lh, 0]))
            self.lines.add(g)
        self.char_w = self.text.width / max(len(ln.rstrip()) for ln in self.src_lines)
        self.line_h = lh
        if bg:
            self.bg = SurroundingRectangle(
                self.text, buff=pad, corner_radius=0.15, fill_color=CODE_BG, fill_opacity=1,
                stroke_color=CODE_STROKE, stroke_width=2,
            )
            self.add(self.bg)
        else:
            self.bg = None
        self.add(self.text)

    def find(self, needle: str) -> list[int]:
        return [i for i, ln in enumerate(self.src_lines) if needle in ln]

    def line_box(self, i, color=HILITE, opacity=0.18, j=None):
        """Full-width highlight rectangle behind lines i..j (inclusive)."""
        j = i if j is None else j
        grp = VGroup(*[self.lines[k] for k in range(i, j + 1)])
        left = self.text.get_left()[0] - 0.12
        right = self.text.get_right()[0] + 0.12
        top = grp.get_top()[1] + 0.07
        bot = grp.get_bottom()[1] - 0.07
        # normalise to line grid height
        h = max(bot - top, -(j - i + 1) * self.line_h * 0.95)
        r = Rectangle(width=right - left, height=abs(top - bot) if abs(top - bot) > 0.1 else self.line_h,
                      fill_color=color, fill_opacity=opacity, stroke_width=0)
        r.move_to([(left + right) / 2, (top + bot) / 2, 0])
        return r


def morph_code(old: CodeBlock, new: CodeBlock, mapping: dict[int, int], new_color=WARN, run_time=1.2):
    """Animate old -> new. mapping: old line idx -> new line idx. Unmapped new lines fade in
    with a colored flash. Returns (animations, cleanup) where cleanup swaps in `new`."""
    anims = []
    if old.bg is not None and new.bg is not None:
        anims.append(Transform(old.bg, new.bg))
    for oi, ni in mapping.items():
        anims.append(Transform(old.lines[oi], new.lines[ni]))
    added = [i for i in range(len(new.lines)) if i not in mapping.values()]
    flashes = VGroup(*[new.line_box(i, color=new_color, opacity=0.35) for i in added])
    for i in added:
        anims.append(FadeIn(new.lines[i], shift=RIGHT * 0.3))
    anims.append(FadeIn(flashes))
    return AnimationGroup(*anims, run_time=run_time), flashes


def version_code(lines_with_tags, version):
    return "\n".join(t for t, tag in lines_with_tags if tag <= version)


def version_mapping(lines_with_tags, v_old, v_new):
    old_idx = [i for i, (_, tag) in enumerate(lines_with_tags) if tag <= v_old]
    new_idx = [i for i, (_, tag) in enumerate(lines_with_tags) if tag <= v_new]
    return {old_idx.index(g): new_idx.index(g) for g in old_idx}


# ── Vending machine ──────────────────────────────────────────────────
SNACK_COLORS = [C_SOLDOUT, C_AMBER, C_NOCOIN, C_HASCOIN, C_MAINT, "#F28FAD", C_AMBER, C_NOCOIN, C_SOLDOUT]


class VendingMachine(VGroup):
    def __init__(self, with_slot=False, **kw):
        super().__init__(**kw)
        self.body = RoundedRectangle(width=3.2, height=4.6, corner_radius=0.22,
                                     fill_color="#3C434E", fill_opacity=1, stroke_color="#A3ACB9", stroke_width=3)
        self.lcd = Rectangle(width=2.8, height=0.5, fill_color="#0E2219", fill_opacity=1,
                             stroke_color="#4E6B5B", stroke_width=2).move_to(self.body.get_top() + DOWN * 0.45)
        self.lcd_text = self._lcd_text("READY")
        self.glass = Rectangle(width=2.0, height=2.6, fill_color="#1F242B", fill_opacity=1,
                               stroke_color="#6C7A89", stroke_width=2)
        self.glass.next_to(self.lcd, DOWN, buff=0.2).align_to(self.lcd, LEFT)
        snacks = VGroup(*[
            RoundedRectangle(width=0.42, height=0.55, corner_radius=0.08, fill_color=c, fill_opacity=1,
                             stroke_color=WHITE, stroke_width=1) for c in SNACK_COLORS
        ]).arrange_in_grid(3, 3, buff=(0.18, 0.25)).move_to(self.glass)
        self.snacks = snacks
        right_x = (self.glass.get_right()[0] + self.body.get_right()[0]) / 2
        self.slot = RoundedRectangle(width=0.14, height=0.5, corner_radius=0.05, fill_color="#111",
                                     fill_opacity=1, stroke_color="#AAB", stroke_width=1.5)
        self.slot.move_to([right_x, self.glass.get_top()[1] - 0.45, 0])
        self.slot_label = T("COIN", 10, DIM, weight=BOLD).next_to(self.slot, DOWN, buff=0.08)
        self.button = Circle(radius=0.27, fill_color="#E0503F", fill_opacity=1, stroke_color=WHITE, stroke_width=2)
        self.button.move_to([right_x, self.glass.get_center()[1] - 0.35, 0])
        self.tray = RoundedRectangle(width=2.0, height=0.55, corner_radius=0.08, fill_color="#111",
                                     fill_opacity=1, stroke_color="#6C7A89", stroke_width=2)
        self.tray.next_to(self.glass, DOWN, buff=0.25)
        self.ret = RoundedRectangle(width=0.62, height=0.4, corner_radius=0.06, fill_color="#111",
                                    fill_opacity=1, stroke_color="#6C7A89", stroke_width=2)
        self.ret.move_to([right_x, self.tray.get_center()[1], 0])
        self.add(self.body, self.lcd, self.lcd_text, self.glass, self.snacks, self.slot, self.slot_label,
                 self.button, self.tray, self.ret)
        self.cart_slot = None
        if with_slot:
            self.cart_slot = VGroup(
                Rectangle(width=2.0, height=1.1, stroke_color="#8A93A6", stroke_width=3,
                          fill_color="#15171B", fill_opacity=1),
            )
            self.cart_slot.next_to(self.body, RIGHT, buff=0).shift(UP * 0.2)
            lbl = T("state", 18, DIM).next_to(self.cart_slot, UP, buff=0.1)
            self.cart_slot.add(lbl)
            self.add_to_back(self.cart_slot)

    def _lcd_text(self, s, color="#7CFC9A"):
        k = self.lcd.width / 2.8  # machine scale factor
        t = C(s, 20, color, weight=BOLD).scale(k)  # LCD display keeps a monospace look
        if t.width > self.lcd.width - 0.2 * k:
            t.scale_to_fit_width(self.lcd.width - 0.2 * k)
        return t.move_to(self.lcd)

    def set_lcd(self, s, color="#7CFC9A"):
        new = self._lcd_text(s, color)
        return Transform(self.lcd_text, new)

    def press(self):
        # One animation that goes there and back, so the button always ends at
        # its original size/color (chained .animate calls would compound).
        return self.button.animate(rate_func=there_and_back, run_time=0.35).scale(0.8).set_fill("#FF8A75")

    def coin_in(self, coin):
        start = coin.get_center()
        end = self.slot.get_center()
        path = ArcBetweenPoints(start, end, angle=-PI / 3)
        return Succession(MoveAlongPath(coin, path, run_time=0.9), FadeOut(coin, scale=0.3, run_time=0.25))

    def dispense(self, idx=4):
        src = self.snacks[idx]
        snack = src.copy()
        anim = Succession(
            snack.animate(run_time=0.7, rate_func=rush_into).move_to(self.tray.get_center()),
            Wiggle(snack, scale_value=1.05, run_time=0.4),
        )
        return snack, anim

    def sold_out(self):
        return self.snacks.animate.set_fill(GREY_D).set_stroke(GREY_B)

    def slot_center(self):
        return self.cart_slot[0].get_center()


def make_coin():
    c = Circle(radius=0.17, fill_color="#E8B931", fill_opacity=1, stroke_color="#FFE28A", stroke_width=2)
    return VGroup(c, T("¢", 18, "#6B4E00", weight=BOLD).move_to(c))


# ── Cartridges ───────────────────────────────────────────────────────
class Cartridge(VGroup):
    def __init__(self, label, color, width=1.9, height=0.95, size=18, mono=True, **kw):
        super().__init__(**kw)
        self.color = color
        self.shell = RoundedRectangle(width=width, height=height, corner_radius=0.12, fill_color=color,
                                      fill_opacity=0.25, stroke_color=color, stroke_width=3)
        pins = VGroup(*[Rectangle(width=0.06, height=0.14, fill_color="#C9A227", fill_opacity=1, stroke_width=0)
                        for _ in range(6)]).arrange(DOWN, buff=0.03)
        pins.scale_to_fit_height(height * 0.7).next_to(self.shell.get_left(), RIGHT, buff=0.08)
        self.label = T(label, size, color, mono=mono, weight=BOLD)
        if self.label.width > width - 0.45:
            self.label.scale_to_fit_width(width - 0.45)
        self.label.move_to(self.shell).shift(RIGHT * 0.1)
        self.add(self.shell, pins, self.label)


# ── State diagrams ───────────────────────────────────────────────────
def _rot(v, a):
    c, s = np.cos(a), np.sin(a)
    return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1], 0])


class StateDiagram(VGroup):
    """nodes: {name: (pos, color, label)}, edges: [(src, dst, label, angle)]"""

    def __init__(self, nodes, edges, r=0.6, node_size=18, edge_size=16, label_buff=0.28, **kw):
        super().__init__(**kw)
        self.r = r
        self.nodes = {}
        self.node_group = VGroup()
        for name, (pos, color, label) in nodes.items():
            c = Circle(radius=r, stroke_color=color, stroke_width=4, fill_color=color, fill_opacity=0.12)
            t = T(label, node_size, color, weight=BOLD)
            if t.width > 2 * r * 0.9:
                t.scale_to_fit_width(2 * r * 0.9)
            g = VGroup(c, t).move_to(np.array(pos))
            g.color_ = color
            self.nodes[name] = g
            self.node_group.add(g)
        self.edges = {}
        self.edge_labels = {}
        self.edge_group = VGroup()
        for src, dst, label, angle in edges:
            a = self.nodes[src][0].get_center()
            b = self.nodes[dst][0].get_center()
            u = (b - a) / np.linalg.norm(b - a)
            start = a + r * _rot(u, -angle / 2)
            end = b - r * _rot(u, angle / 2)
            if abs(angle) < 1e-3:
                arr = Arrow(start, end, buff=0, stroke_width=3, color=GREY_B, max_tip_length_to_length_ratio=0.12)
            else:
                arr = CurvedArrow(start, end, angle=angle, stroke_width=3, color=GREY_B, tip_length=0.2)
            mid = arr.point_from_proportion(0.5)
            normal = _rot(u, -PI / 2) if angle >= 0 else _rot(u, PI / 2)
            if abs(angle) < 1e-3:
                normal = _rot(u, PI / 2)
            lbl = T(label, edge_size, GREY_A, mono="(" in label) if label else VGroup()
            if label:
                lbl.move_to(mid + normal * (label_buff + 0.5 * max(lbl.height, lbl.width * abs(normal[0]) * 0.5)))
            key = (src, dst, label)
            self.edges[key] = arr
            self.edge_labels[key] = lbl
            self.edge_group.add(VGroup(arr, lbl))
        self.ring = Circle(radius=r + 0.12, stroke_color=HILITE, stroke_width=5)
        self.add(self.edge_group, self.node_group)
        self.current = None

    def edge(self, src, dst, label=None):
        for (s, d, l), arr in self.edges.items():
            if s == src and d == dst and (label is None or l == label):
                return arr, self.edge_labels[(s, d, l)]
        raise KeyError((src, dst, label))

    def enter(self, name):
        """Place the highlight ring on a node (returns animation)."""
        self.current = name
        self.ring.move_to(self.nodes[name])
        return AnimationGroup(Create(self.ring), self.nodes[name][0].animate.set_fill(opacity=0.35))

    def goto(self, dst, label=None, run_time=1.0):
        src = self.current
        arr, _ = self.edge(src, dst, label)
        flash = arr.copy().set_stroke(HILITE, width=7)
        if hasattr(flash, "tip"):
            flash.tip.set_fill(HILITE)
        anims = AnimationGroup(
            ShowPassingFlash(flash, time_width=0.8, run_time=run_time * 0.8),
            self.ring.animate(run_time=run_time).move_to(self.nodes[dst]),
            self.nodes[src][0].animate(run_time=run_time).set_fill(opacity=0.12),
            self.nodes[dst][0].animate(run_time=run_time).set_fill(opacity=0.35),
        )
        self.current = dst
        return anims


# ── UML ──────────────────────────────────────────────────────────────
class UMLClass(VGroup):
    def __init__(self, name, members=(), color=FG, stereotype=None, width=None, size=20, **kw):
        super().__init__(**kw)
        title = VGroup()
        if stereotype:
            title.add(C(f"«{stereotype}»", size - 6, DIM))
        title.add(C(name, size, color, weight=BOLD))
        title.arrange(DOWN, buff=0.06)
        mems = VGroup(*[C(m, size - 5, GREY_A) for m in members]).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        w = width or max(title.width, mems.width if len(mems) else 0) + 0.5
        top_h = title.height + 0.3
        bot_h = (mems.height + 0.3) if len(mems) else 0.25
        box = Rectangle(width=w, height=top_h + bot_h, stroke_color=color, stroke_width=3,
                        fill_color=PANEL, fill_opacity=1)
        title.move_to(box.get_top() + DOWN * top_h / 2)
        div = Line(box.get_left() + DOWN * top_h + UP * box.height / 2,
                   box.get_right() + DOWN * top_h + UP * box.height / 2, stroke_color=color, stroke_width=2)
        if len(mems):
            mems.next_to(div, DOWN, buff=0.15).align_to(box, LEFT).shift(RIGHT * 0.22)
        self.box, self.title, self.members = box, title, mems
        self.add(box, div, title, mems)


def inherit_arrow(child, parent, color=GREY_B, dashed=True):
    start = child.get_top()
    end = parent.get_bottom()
    tri_h = 0.25
    direction = (end - start) / np.linalg.norm(end - start)
    base = end - direction * tri_h
    line_cls = DashedLine if dashed else Line
    line = line_cls(start, base, stroke_color=color, stroke_width=3)
    perp = _rot(direction, PI / 2) * 0.15
    tri = Polygon(end, base + perp, base - perp, stroke_color=color, stroke_width=3,
                  fill_color=BG, fill_opacity=1)
    return VGroup(line, tri)


def has_arrow(owner, target, color=GREY_B):
    start = owner.get_right()
    end = target.get_left()
    d = (end - start) / np.linalg.norm(end - start)
    diamond = Square(side_length=0.22, stroke_color=color, stroke_width=3, fill_color=BG,
                     fill_opacity=1).rotate(PI / 4).move_to(start + d * 0.16)
    arr = Arrow(start + d * 0.31, end, buff=0, stroke_width=3, color=color, tip_length=0.2)
    return VGroup(arr, diamond)


# ── Traffic light ────────────────────────────────────────────────────
class TrafficLight(VGroup):
    COLORS = {"red": "#FF4D4D", "yellow": "#FFD23F", "green": "#3DDC84"}

    def __init__(self, **kw):
        super().__init__(**kw)
        self.housing = RoundedRectangle(width=1.3, height=3.4, corner_radius=0.3, fill_color="#1F242B",
                                        fill_opacity=1, stroke_color="#777", stroke_width=3)
        self.pole = Rectangle(width=0.22, height=1.6, fill_color="#555", fill_opacity=1, stroke_width=0)
        self.pole.next_to(self.housing, DOWN, buff=0)
        self.lamps = {}
        lamps = VGroup()
        for name in ["red", "yellow", "green"]:
            c = Circle(radius=0.42, fill_color=self.COLORS[name], fill_opacity=0.15,
                       stroke_color=self.COLORS[name], stroke_width=2)
            self.lamps[name] = c
            lamps.add(c)
        lamps.arrange(DOWN, buff=0.18).move_to(self.housing)
        self.add(self.pole, self.housing, lamps)
        self.on = None

    def turn_on(self, name, run_time=0.4):
        anims = [self.lamps[name].animate.set_fill(opacity=1)]
        if self.on and self.on != name:
            anims.append(self.lamps[self.on].animate.set_fill(opacity=0.15))
        self.on = name
        return AnimationGroup(*anims, run_time=run_time)


# ── Narrated scene base ──────────────────────────────────────────────
def _cue_norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


_CUES_PATH = AUDIO.parent / "cues.json"
CUES = json.loads(_CUES_PATH.read_text()) if _CUES_PATH.exists() else {}   # written by tools/script.py


class Tracker:
    def __init__(self, scene, duration, start, key=None):
        self.scene, self.duration, self.start, self.key = scene, duration, start, key

    def word_time(self, phrase, nth=1, at="start"):
        """Seconds from clip start when the nth (1-based) occurrence of `phrase` is spoken.
        Uses the aligner's word timings saved in the manifest; without them, the phrase's position in the text."""
        target = [t for t in (_cue_norm(w) for w in phrase.split()) if t]
        info = (self.scene.manifest or {}).get(self.key) or {}
        words = info.get("words")
        if words:
            toks = [_cue_norm(w[0]) for w in words]
            hits = [i for i in range(len(toks) - len(target) + 1) if toks[i:i + len(target)] == target]
            if len(hits) >= nth:
                i = hits[nth - 1]
                return words[i][1] if at == "start" else words[i + len(target) - 1][2]
        toks = [t for t in (_cue_norm(w) for w in NARRATION[self.key].split()) if t]
        hits = [i for i in range(len(toks) - len(target) + 1) if toks[i:i + len(target)] == target]
        if len(hits) < nth:
            raise ValueError(f"cue {phrase!r} #{nth} not in narration {self.key!r}")
        i = hits[nth - 1] + (0 if at == "start" else len(target))
        return self.duration * i / max(len(toks), 1)

    @property
    def elapsed(self):
        return self.scene.renderer.time - self.start

    @property
    def remaining(self):
        return max(0.0, self.duration - self.elapsed)

    def until(self, frac):
        """Seconds left until `frac` of the clip has played (min 0.05)."""
        return max(0.05, frac * self.duration - self.elapsed)


def blueprint_background(w, h):
    """Flat navy background PNG with a faint drafting grid (0.5u minor / 2u major).
    No vignette/gradient: smooth gradients band into visible rings after 8-bit + H.264.
    Baked into the camera background so FadeOut(self.mobjects) never touches it."""
    from PIL import Image
    out = ROOT / "media" / f"bg_blueprint_flat_{BG[1:]}_{GRID[1:] if GRID_ON else "nogrid"}_{w}x{h}.png"
    if out.exists():
        return out
    out.parent.mkdir(exist_ok=True)
    hexrgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], dtype=np.float32)
    base, grid = hexrgb(BG), hexrgb(GRID)
    ppu = w / config.frame_width
    xs = (np.arange(w) + 0.5 - w / 2) / ppu
    ys = (np.arange(h) + 0.5 - h / 2) / ppu

    def lines(coords, step, px):
        d = np.abs(((coords + step / 2) % step) - step / 2) * ppu
        return np.clip(px / 2 + 0.5 - d, 0, 1)  # anti-aliased line coverage

    k = w / 1920
    minor = np.maximum(lines(xs, 0.5, 1.0 * k)[None, :], lines(ys, 0.5, 1.0 * k)[:, None])
    major = np.maximum(lines(xs, 2.0, 1.6 * k)[None, :], lines(ys, 2.0, 1.6 * k)[:, None])
    alpha = np.maximum(minor * 0.035, major * 0.07)[..., None] * (1.0 if GRID_ON else 0.0)
    img = base * (1 - alpha) + grid * alpha
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB").save(out)
    return out


class VoiceScene(Scene):
    manifest = None

    def setup(self):
        self.camera.background_color = BG
        self.camera.background_image = str(blueprint_background(self.camera.pixel_width, self.camera.pixel_height))
        self.camera.init_background()
        mf = AUDIO / "manifest.json"
        VoiceScene.manifest = json.loads(mf.read_text()) if mf.exists() else {}

    @contextmanager
    def voice(self, key, pad=0.45):
        info = self.manifest.get(key)
        start = self.renderer.time
        if info is None:  # no audio yet: estimate from word count
            duration = len(NARRATION[key].split()) / 2.6
        else:
            duration = info["duration"]
            self.add_sound(str(AUDIO / f"{key}.wav"))
        tr = Tracker(self, duration, start, key)
        yield tr
        rest = duration + pad - (self.renderer.time - start)
        if os.environ.get("VOICE_DEBUG"):
            print(f"VOICE {key}: start={start:7.2f} clip={duration:6.2f} anim={self.renderer.time - start:6.2f} "
                  f"{'OVERRUN' if rest < 0 else ''}", flush=True)
        if rest > 0.02:
            self.wait(rest)

    def wait_until(self, tracker, frac):
        self.wait(tracker.until(frac))

    def wait_word(self, tracker, phrase, nth=1, at="start", lead=0.12):
        """Wait until `phrase` (its nth occurrence) is spoken in this clip, minus a small lead so the next
        animation lands on the word. Cue words come from the lesson's script (tools/script.py)."""
        t = tracker.word_time(phrase, nth, at) - lead
        late = tracker.elapsed - t
        if os.environ.get("VOICE_DEBUG"):
            print(f"CUE {tracker.key}: {phrase!r}#{nth} at {t + lead:6.2f}s{'  LATE %.2fs' % late if late > 0.05 else ''}",
                  flush=True)
        self.wait(max(0.05, t - tracker.elapsed))

    def beat(self, tracker, i, lead=0.12):
        """Wait for the i-th (0-based) visual beat the script lists for this clip (cues.json)."""
        cue = CUES[tracker.key][i]
        if cue["cue"] == "start":
            return
        if cue["cue"] == "end":
            self.wait(max(0.05, tracker.duration - lead - tracker.elapsed))
            return
        self.wait_word(tracker, cue["cue"], cue.get("nth", 1), lead=lead)

    def clear_all(self, run_time=0.8):
        if self.mobjects:
            self.play(*[FadeOut(m) for m in self.mobjects], run_time=run_time)


# ═════════════════════════════════════════════════════════════════════
# House-style "annotated notes" helpers (rules: docs/style.md)
# ═════════════════════════════════════════════════════════════════════
def S(text, size=40, color=FG, italic=False, bold=False, **kw):
    """Serif text: titles, headings, catchphrases, captions, margin notes."""
    return Text(text, font=FONT_SERIF, font_size=size, color=color,
                slant=ITALIC if italic else NORMAL, weight=BOLD if bold else NORMAL, **kw)


def eyebrow(text, color=DIM):
    """Small spaced uppercase kicker above a title."""
    return T("  ".join(text.upper().split(" ")).replace("", " ")[1:-1], 17, color, weight=BOLD)


def caption(text, size=18):
    """Figure caption: serif italic, unnumbered (no chapter or figure numbers)."""
    return S(text, size, DIM, italic=True)


def margin_note(text, size=22):
    """Margin note: serif italic in pen gold (put it right of a margin_rule)."""
    return S(text, size, PEN, italic=True, line_spacing=0.9)


def margin_rule(x, top=3.2, bottom=-3.2):
    return Line([x, top, 0], [x, bottom, 0]).set_stroke(RULE, 1.5)


def _round_caps(m):
    try:
        m.set_cap_style(CapStyleType.ROUND)
    except Exception:
        pass
    return m


def _smooth(points, color=PEN, width=2.6):
    m = VMobject().set_points_smoothly([np.array(p, dtype=float) for p in points])
    return _round_caps(m.set_stroke(color, width).set_fill(opacity=0))


def _resample(points, step=0.22, closed=False):
    P = [np.array(p, dtype=float) for p in points]
    if closed:
        P = P + [P[0]]
    out = [P[0]]
    for a, b in zip(P[:-1], P[1:]):
        n = max(1, int(np.linalg.norm(b - a) / step))
        out += [a + (b - a) * t for t in np.linspace(0, 1, n + 1)[1:]]
    return np.array(out)


# Hand layer (diagrams, words): Excalidraw / Rough.js style. Every stroke is drawn twice with slightly
# different, slightly bowed passes; open lines overshoot; closed shapes overlap at the start.
def rough(points, seed=1, color=PEN, width=2.6, roughness=1.0, closed=False, passes=2):
    r = np.random.default_rng(seed)
    P = _resample(points, closed=closed)
    if closed:  # start somewhere random and overlap the start a little
        k = r.integers(len(P) - 1)
        P = np.concatenate([P[k:-1], P[:k], P[k:k + max(2, len(P) // 10)]])
    out = VGroup()
    for _ in range(passes):
        shift = np.append(r.normal(0, 0.012 * roughness, 2), 0)
        jit = np.column_stack([r.normal(0, 0.007 * roughness, (len(P), 2)), np.zeros(len(P))])
        Q = P + shift + jit
        if not closed:  # overshoot both ends slightly
            for a, b, idx in ((Q[1], Q[0], 0), (Q[-2], Q[-1], -1)):
                d = (b - a) / (np.linalg.norm(b - a) + 1e-9)
                Q[idx] = b + d * r.uniform(0.0, 0.05) * roughness
        out.add(_smooth(Q, color, width))
    return out


def rough_line(a, b, seed=1, bow=0.0, color=PEN, width=2.6, roughness=1.0):
    a, b = np.array(a, dtype=float), np.array(b, dtype=float)
    L = np.linalg.norm(b - a)
    n = np.array([-(b - a)[1], (b - a)[0], 0]) / (L + 1e-9)
    bend = (bow + np.random.default_rng(seed + 99).normal(0, 0.012)) * L
    pts = [a + (b - a) * t + n * bend * 4 * t * (1 - t) for t in np.linspace(0, 1, 6)]
    return rough(pts, seed, color, width, roughness)


def pen_circle(mob, seed=1, pad=0.2, color=PEN, width=2.6):
    """Rough double ellipse: single words and round nodes only."""
    r = np.random.default_rng(seed)
    c = mob.get_center()
    a, b = mob.width / 2 + pad, mob.height / 2 + pad * 0.8
    out = VGroup()
    for _ in range(2):
        start, tilt, k = r.uniform(0, 2 * PI), r.normal(0, 0.03), r.normal(1, 0.025)
        pts = []
        for t in np.linspace(start, start + 2 * PI + r.uniform(0.25, 0.5), 40):
            x, y = a * k * np.cos(t), b * k * np.sin(t)
            pts.append(c + np.array([x * np.cos(tilt) - y * np.sin(tilt) + r.normal(0, 0.006),
                                     x * np.sin(tilt) + y * np.cos(tilt) + r.normal(0, 0.006), 0]))
        out.add(_smooth(pts, color, width))
    return out


def pen_box(mob, seed=1, pad=0.18, radius=0.25, color=PEN, width=2.6):
    """Rough rounded rectangle around a group of nodes (hugs them instead of cutting across arrows)."""
    x0, x1 = mob.get_left()[0] - pad, mob.get_right()[0] + pad
    y0, y1 = mob.get_bottom()[1] - pad, mob.get_top()[1] + pad
    rad = min(radius, (x1 - x0) / 2, (y1 - y0) / 2)
    pts = []
    for cx, cy, a0 in ((x1 - rad, y1 - rad, 0), (x0 + rad, y1 - rad, PI / 2),
                       (x0 + rad, y0 + rad, PI), (x1 - rad, y0 + rad, 3 * PI / 2)):
        pts += [[cx + rad * np.cos(t), cy + rad * np.sin(t), 0] for t in np.linspace(a0, a0 + PI / 2, 4)]
    return rough(pts, seed, color, width, closed=True)


def pen_underline(mob, seed=2, color=PEN, width=2.8, buff=0.1):
    """Rough underline under words (not code: use code_bar)."""
    x0, x1 = mob.get_left()[0] - 0.05, mob.get_right()[0] + 0.12
    y = mob.get_bottom()[1] - buff
    return rough_line([x0, y, 0], [x1, y - 0.03, 0], seed, bow=-0.01, color=color, width=width)


def pen_arrow(start, end, seed=3, bend=0.5, color=PEN, width=2.6):
    """Rough curved arrow with a rough two-stroke head (diagrams only; for code use leader)."""
    start, end = np.array(start, dtype=float), np.array(end, dtype=float)
    body = rough_line(start, end, seed, bow=bend * 0.09, color=color, width=width)
    d = end - (start + end) / 2 - np.array([-(end - start)[1], (end - start)[0], 0]) * bend * 0.09 * 2
    d /= np.linalg.norm(d)
    n = np.array([-d[1], d[0], 0])
    tip = VGroup(rough_line(end, end - 0.22 * d + 0.11 * n, seed + 1, color=color, width=width, roughness=0.6),
                 rough_line(end, end - 0.22 * d - 0.11 * n, seed + 2, color=color, width=width, roughness=0.6))
    return VGroup(body, tip)


# Precise layer (code, exact figures): straight marks only, never squiggles on code.
def code_bar(cb, i, j=None, color=PEN, width=5):
    """Straight round-ended gutter bar beside code lines i..j of a CodeBlock."""
    x = cb.bg.get_left()[0] + 0.11
    top = cb.lines[i].get_top()[1] + 0.03
    bot = cb.lines[i if j is None else j].get_bottom()[1] - 0.03
    return _round_caps(Line([x, top, 0], [x, bot, 0]).set_stroke(color, width))


def leader(start, end, color=PEN, width=2.0):
    """Thin straight leader line from a margin note to its target, ending in a dot."""
    return VGroup(_round_caps(Line(start, end).set_stroke(color, width)), Dot(end, radius=0.045, color=color))


def brand_mark(scale=1.0, opacity=1.0):
    """The mark: a pen circle around one accent dot (placeholder until the project has a name)."""
    dot = Dot(radius=0.11, color=ACCENT)
    ring = pen_circle(Square(0.62).set_opacity(0), seed=7, pad=0.0, color=FG, width=2.4)
    ring.set_stroke(opacity=opacity)       # stroke only: set_opacity() would fill the ring
    dot.set_fill(opacity=opacity)
    return VGroup(ring, dot).scale(scale)


def corner_mark():
    """Faint mark for the bottom-right corner on every frame after the title."""
    return brand_mark(0.5, 0.6).to_corner(DR, buff=0.4)


def title_card(text, sub=None, x0=-5.6):
    """Title card, left-aligned. [0] = mark + title (write it on), [1] = italic subtitle."""
    t = S(text, 66, FG, bold=True)
    m = brand_mark(0.9).next_to(t, UP, buff=0.5).align_to(t, LEFT)
    g = VGroup(VGroup(m, t))
    if sub:
        g.add(S(sub, 28, DIM, italic=True).next_to(t, DOWN, buff=0.3).align_to(t, LEFT))
    return g.move_to(ORIGIN).set_x(x0 + g.width / 2)


def section_card(title, sub=None, x0=-5.6):
    """Section card: short accent rule, serif title, italic subtitle. No chapter numbers."""
    parts = [Line(LEFT * 0.6, RIGHT * 0.6).set_stroke(ACCENT, 5), S(title, 58, FG, bold=True)]
    if sub:
        parts.append(S(sub, 28, DIM, italic=True))
    g = VGroup(*parts).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
    return g.move_to(ORIGIN).set_x(x0 + g.width / 2)


# ── Motion ─────────────────────────────────────────────────────────
RISE = UP * 0.15


def rise_in(*ms, run_time=0.6, lag=0.08):
    """Text and objects rise in 0.15 units, slightly staggered."""
    return LaggedStart(*[FadeIn(m, shift=RISE) for m in ms], lag_ratio=lag, run_time=run_time + lag * len(ms))


def draw(stroke, run_time=0.7):
    """Pen strokes draw on with a hand-like ease: pass 1, then pass 2."""
    return Create(stroke, rate_func=rate_functions.ease_in_out_sine, run_time=run_time, lag_ratio=0.35)


def slide_out(*ms, run_time=0.5):
    """Sections leave by sliding 0.3 units to the left."""
    return AnimationGroup(*[FadeOut(m, shift=LEFT * 0.3) for m in ms], run_time=run_time)


def reveal_code(cb, run_time=1.2):
    """Code panel, then its lines top to bottom."""
    return Succession(FadeIn(cb.bg, run_time=0.35),
                      LaggedStart(*[FadeIn(l, shift=RIGHT * 0.08) for l in cb.lines], lag_ratio=0.12, run_time=run_time))


def mark_in(m):
    ring, dot = m
    return Succession(draw(ring, 0.8), GrowFromCenter(dot, run_time=0.3))


def light(mob, color=PEN, run_time=0.5):
    """Highlight an edge/arrow: recolour it and leave it coloured (no sliding flash, no scaling)."""
    return mob.animate(run_time=run_time).set_color(color)


def _leaves(m):
    return [x for x in m.get_family() if not x.submobjects]


def emphasis_mark(mob):
    """The mark for 'look here': straight marks on text/code, a copy glow on lines/arrows,
    a rough box (wide or groups) or ellipse (compact) on shapes."""
    lv = _leaves(mob)
    if lv and all(isinstance(x, (TipableVMobject, Line)) for x in lv):
        return mob.copy().set_color(PEN).set_stroke(width=max(4, mob.get_stroke_width() + 1.5))
    if lv and all("SVGPath" in type(x).__name__ for x in lv):          # text or code
        if mob.height < 0.6:
            y = mob.get_bottom()[1] - 0.07
            return _round_caps(Line([mob.get_left()[0], y, 0], [mob.get_right()[0], y, 0]).set_stroke(PEN, 3.5))
        x = mob.get_left()[0] - 0.14
        return _round_caps(Line([x, mob.get_top()[1], 0], [x, mob.get_bottom()[1], 0]).set_stroke(PEN, 5))
    seed = int(abs(mob.get_x() * 97 + mob.get_y() * 31)) % 997
    if mob.width / max(mob.height, 1e-3) > 1.6 or mob.width > 2.4:
        return pen_box(mob, seed=seed, pad=0.12)
    return pen_circle(mob, seed=seed, pad=0.12)


def emphasis(mob, run_time=1.0):
    """Transient 'look here' (the house-style replacement for Indicate/Circumscribe/Wiggle/Flash): draws, holds, fades."""
    m = emphasis_mark(mob)
    return Succession(Create(m, run_time=0.45 * run_time, lag_ratio=0.35, rate_func=rate_functions.ease_in_out_sine),
                      Wait(0.3 * run_time), FadeOut(m, run_time=0.25 * run_time))


# ── Illustration helpers adapted from 3b1b/videos (ideas re-implemented, no code copied: that repo is
#    CC BY-NC-SA 4.0). Research + sources: dev/research/3b1b-learnings.md. User-approved 2026-11-24.
def focus(keep, among, darkness=0.7, run_time=0.6):
    """Dim everything in `among` except `keep` (one mobject or a list). Returns (animation, dimmed);
    play the animation, later play unfocus(dimmed). Works leaf by leaf, so `keep` may sit inside a group
    of `among`. Uses fade() + Restore: set_opacity(x) then set_opacity(1) fills outline-only shapes solid.
    Don't move dimmed mobjects while focused (Restore puts them back where they were).
    darkness 0.65-0.75: at 0.9 cream on #0B0B0D is too faint to survive YouTube's re-encode."""
    keep = keep if isinstance(keep, (list, tuple)) else [keep]
    among = among if isinstance(among, (list, tuple)) else [among]
    kept = {id(m) for k in keep for m in k.get_family()}
    dimmed = [m for a in among for m in a.get_family()
              if not m.submobjects and id(m) not in kept and len(m.points)]
    for m in dimmed:
        m.save_state()
    return AnimationGroup(*[m.animate.fade(darkness) for m in dimmed], run_time=run_time), dimmed


def unfocus(dimmed, run_time=0.6):
    """Undo focus(): every dimmed leaf returns to its exact saved style."""
    return AnimationGroup(*[Restore(m) for m in dimmed], run_time=run_time)


def step_driver(n_tracker, render):
    """Updater for traces: every frame is a pure function of the step number. render(i) moves the
    pointer, dims visited cells, relabels counters; it runs only when int(n) changes, so steps jump
    (right for a trace). Usage:
        n = ValueTracker(0); holder = VGroup(ptr, lab); holder.add_updater(step_driver(n, render))
        self.add(holder); self.play(n.animate.increment_value(1), run_time=rt, rate_func=linear)
    Check render(i) against the real algorithm's output (algorithm lessons need a trace check)."""
    state = {"n": None}

    def upd(_):
        i = int(n_tracker.get_value() + 1e-6)
        if i != state["n"]:
            state["n"] = i
            render(i)
    return upd


def accelerating(n, total, ratio=0.75):
    """run_times for n repeated steps that speed up geometrically and sum to `total` (fast-forward through
    repetition). With narration set total from the clip, e.g. accelerating(6, v.until(0.8))."""
    w = np.array([ratio ** i for i in range(n)])
    return list(total * w / w.sum())


def accumulate(items, values, counter, color=PEN, run_time=2.0):
    """Walk `items` left to right with straight gold under-bars (precise layer) while `counter`
    (DecimalNumber/Integer, ideally edge_to_fix=LEFT) ticks through the running total of `values`.
    Returns (animation, bars); the bars stay on screen after the play."""
    partial = np.cumsum([0] + list(values))
    k = len(partial)
    bars = VGroup(*[_round_caps(Line(i.get_corner(DL) + DOWN * 0.08, i.get_corner(DR) + DOWN * 0.08)
                                .set_stroke(color, 4)) for i in items])
    anim = AnimationGroup(
        ShowIncreasingSubsets(bars, rate_func=linear),
        UpdateFromAlphaFunc(counter, lambda m, a: m.set_value(partial[min(int(a * k), k - 1)])),
        run_time=run_time, rate_func=linear)
    return anim, bars


def swap_label(old, new, shift=RISE, run_time=0.8):
    """Rolling label swap: old rises out, then new rises in (pair with ChangeDecimalToValue for a metric).
    Put `new` where `old` is first, e.g. new.move_to(old, aligned_edge=LEFT). Staggered (lag 0.6): at
    lag 0.2 both labels sit on top of each other mid-swap, a muddy double exposure."""
    return LaggedStart(FadeOut(old, shift=shift), FadeIn(new, shift=shift), lag_ratio=0.6, run_time=run_time)


def black_box(label, width=2.6, height=1.4, color=DIM, mono=False):
    """A function/method/interface as a flat panel box with a serif (or mono) label."""
    box = RoundedRectangle(width=width, height=height, corner_radius=0.18).set_fill(PANEL, 1).set_stroke(color, 2)
    lab = (C(label, 24, FG) if mono else S(label, 30, FG)).move_to(box)
    return VGroup(box, lab)


def through_box(inp, box, out, run_time=1.2):
    """A copy of `inp` shrinks into `box`, then `out` grows out of its right side (input in, output out).
    `inp` itself stays; dim it afterwards if it's 'used up'."""
    return AnimationGroup(
        FadeOut(inp.copy(), target_position=box.get_center(), scale=0.5, rate_func=squish_rate_func(smooth, 0, 0.6)),
        FadeIn(out, target_position=box.get_right(), scale=0.5, rate_func=squish_rate_func(smooth, 0.4, 1.0)),
        run_time=run_time)


def backstroke(m, width=8):
    """A background-coloured stroke behind a label, so it stays readable where it crosses an edge or line."""
    m.set_stroke(BG, width, background=True)
    return m


def brace_note(mob, text=None, direction=DOWN, color=PEN, size=22, buff=0.08):
    """Precise-layer brace in pen gold for code and exact figures ("these 3 lines", a subarray range),
    with an optional serif-italic note at its tip. On diagrams use pen_box instead. Returns VGroup(brace[, note])."""
    br = Brace(mob, direction, buff=buff, sharpness=2.5).set_color(color)
    if text is None:
        return VGroup(br)
    note = S(text, size, color, italic=True)
    br.put_at_tip(note, buff=0.12)
    return VGroup(br, note)


def zoom_content(diagram, about, k, keep_size=()):
    """'Camera zoom' by rescaling the content around point `about` (VoiceScene has a fixed camera, and a
    moving camera in ManimCE thickens every stroke by the zoom factor). Stroke widths stay constant;
    mobjects in keep_size (labels inside `diagram`) keep their size. Returns MoveToTarget(diagram)."""
    fam = diagram.get_family()
    diagram.generate_target()
    tfam = diagram.target.get_family()
    diagram.target.scale(k, about_point=np.array(about))
    for m in keep_size:
        tfam[fam.index(m)].scale(1 / k)
    return MoveToTarget(diagram)


# ── Code & token animation helpers ──────────────────────────────────────────
# Shared code/token animation helpers (first written for two code-smell videos).
# Lessons that define the same names after `from components import *` keep their own versions.

def tok(cb: CodeBlock, line: int, needle: str, nth: int = 0) -> VGroup:
    """Glyphs of `needle` on `line` (whitespace-free glyph indexing)."""
    s = cb.src_lines[line]
    pos = -1
    for _ in range(nth + 1):
        pos = s.index(needle, pos + 1)
    start = sum(1 for ch in s[:pos] if not ch.isspace())
    n = sum(1 for ch in needle if not ch.isspace())
    return VGroup(*cb.lines[line][start:start + n])

def tok_box(cb, line, needle, color=HILITE, nth=0, opacity=0.22, buff=0.04):
    g = tok(cb, line, needle, nth)
    return SurroundingRectangle(g, buff=buff, corner_radius=0.05, stroke_color=color, stroke_width=2.5,
                                fill_color=color, fill_opacity=opacity)

def tok_underline(cb, line, needle, color, nth=0, width=5):
    g = tok(cb, line, needle, nth)
    y = cb.text.get_top()[1] - (line + 1) * cb.line_h + 0.02
    return Line([g.get_left()[0], y, 0], [g.get_right()[0], y, 0], stroke_color=color, stroke_width=width)

def show_lines(cb, idx, shift=RIGHT * 0.2, lag=0.15):
    return LaggedStart(*[FadeIn(cb.lines[i], shift=shift) for i in idx], lag_ratio=lag)

def morph(scene, old, targets, run_time=1.4, extra=()):
    """old CodeBlock -> one or more new blocks. targets: [(new, {old_line: new_line})].
    Unmapped old lines fade out, unmapped new lines fade in; afterwards both blocks' loose
    line groups are removed so nothing lingers as a ghost (LEARNINGS)."""
    anims = []
    used = set()
    for k, (new, mapping) in enumerate(targets):
        if k == 0:
            anims.append(Transform(old.bg, new.bg))
        else:
            anims.append(FadeIn(new.bg))
        for oi, ni in mapping.items():
            anims.append(Transform(old.lines[oi], new.lines[ni]))
            used.add(oi)
        anims += [FadeIn(new.lines[i], shift=RIGHT * 0.2) for i in range(len(new.lines)) if i not in mapping.values()]
    anims += [FadeOut(old.lines[i]) for i in range(len(old.lines)) if i not in used]
    scene.play(*anims, *extra, run_time=run_time)
    scene.remove(old, old.bg, old.text, *old.lines)
    for new, _ in targets:
        scene.remove(*new.lines)
        scene.add(new)

def chip(text, color, size=20, mono=True, fill=0.18, pad=0.16):
    t = (C if mono else T)(text, size, color, weight=BOLD)
    r = RoundedRectangle(width=t.width + 2 * pad + 0.1, height=t.height + 2 * pad, corner_radius=0.12)
    r.set_fill(color, fill).set_stroke(color, 2.5)
    return VGroup(r, t.move_to(r))

def card(title, lines, color, width=4.6, size=20, title_mono=False):
    head = (C if title_mono else T)(title, size + 4, color, weight=BOLD)
    body = VGroup(*[T(l, size, FG) for l in lines]).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
    content = VGroup(head, body).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
    box = RoundedRectangle(width=max(width, content.width + 0.6), height=content.height + 0.5, corner_radius=0.15)
    box.set_fill(PANEL, 1).set_stroke(color, 2.5)
    content.move_to(box)
    return VGroup(box, content)

def arrow(a, b, color=GREY_B, width=3, buff=0.1, tip=0.18):
    return Arrow(a, b, buff=buff, stroke_width=width, color=color, tip_length=tip, max_tip_length_to_length_ratio=0.3)

def cross(size=34, color=WARN):
    return C("✗", size, color, weight=BOLD)

def check(size=34, color=OK):
    return C("✓", size, color, weight=BOLD)

def strike(mob, color=WARN, width=5):
    return VGroup(Line(mob.get_corner(UL), mob.get_corner(DR), stroke_color=color, stroke_width=width),
                  Line(mob.get_corner(DL), mob.get_corner(UR), stroke_color=color, stroke_width=width))

def chip_alpha(c, o, fill=0.18):
    """Fade a chip in/out of focus (set_opacity would make its fill solid, LEARNINGS)."""
    return [c[0].animate.set_stroke(opacity=o).set_fill(opacity=fill * o), c[1].animate.set_opacity(o)]

def framed(cb: CodeBlock, color):
    """Tint a code panel's border with a class color."""
    cb.bg.set_stroke(color, 3)
    return cb
