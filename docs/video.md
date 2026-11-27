# Video: writing `video.py`

Each project has one `projects/<slug>/video.py`. It holds one ManimCE scene class per `## Scene` in
`script.md`, a `SCENES` list, and any helpers only this project needs. The shared building blocks (theme,
text, code, annotation marks, motion, and the narration-synced base class `VoiceScene`) come from
`components.py`. The visual rules behind them are in [style.md](style.md). Before writing a scene, the
`manim-composer` skill turns the script's beats into `scenes.md` (layouts only), and `manimce-best-practices`
covers the ManimCE API itself.

## The required header

```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # repo root: components.py, project.py
from components import *  # noqa: E402,F403
```

`from components import *` gives you everything in ManimCE (`components.py` does `from manim import *`), every
helper below, `np` (numpy), and the active project's `NARRATION`, `AUDIO`, `SLUG` and `CUES`. Names starting
with an underscore are not star-exported, so if you need one, import it explicitly:
`from components import _round_caps`.

Importing `components` also does three things:
- registers every font in `fonts/` with manimpango;
- sets `Text` and `MarkupText` to Open Sans by default;
- moves Manim's output to `media/<slug>/` (unless you passed your own `--media_dir`).

## Scenes and `SCENES`

```python
class S1Hook(VoiceScene):          # the name matches "## S1Hook · …" in script.md
    def construct(self):
        ...

SCENES = ["S1Hook", "S2CoatCheck", "S3Naive", ...]   # render and stitch order
```

`render.sh`, `tools/export-all.sh`, `tools/restitch.sh` and every QA tool read `SCENES` (with `runpy`). A scene
that isn't listed is never rendered or checked.

Render one scene at 480p while you work:

```bash
.venv/bin/manim -ql --disable_caching projects/memento-pattern/video.py S1Hook
# -> media/memento-pattern/videos/video/480p15/S1Hook.mp4
```

The slug is inferred from the path. `PROJECT=memento-pattern` in front does the same thing explicitly.

## `VoiceScene`: syncing animation to narration

```python
class S3Naive(VoiceScene):
    def construct(self):
        with self.voice("s3_b") as v:       # one block per script clip; starts the clip's audio
            self.beat(v, 0)                 # wait for beat 0's cue word (from cues.json)
            self.play(reveal_code(cs, 1.0))
            self.beat(v, 1)                 # wait for beat 1's cue word
            self.play(Create(code_bar(cs, 11, 13)))
        # leaving the block waits for the rest of the clip + 0.45 s
```

| Method | What it does |
|---|---|
| `setup()` | Sets the camera background to `BG` with a flat background image, and loads `audio/manifest.json` into `VoiceScene.manifest` (`{}` if missing). If you override it, call `super().setup()`. |
| `voice(key, pad=0.45)` | Context manager for one clip. On entry: reads the clip's `duration` from the manifest and starts its WAV (`add_sound`), then yields a `Tracker`. On exit: waits `duration + pad − elapsed` if that is more than 0.02 s. **Without a manifest entry** the duration is estimated as `words / 2.6` seconds and no sound is added, so you can render silent drafts before the voice exists. |
| `beat(tracker, i, lead=0.12)` | Waits for the clip's `i`-th scripted beat (0-based, in `cues.json` order). For `@start` it returns at once. For `@end` it waits until `duration − lead`. For a cue word it calls `wait_word` with the beat's `nth`. |
| `wait_word(tracker, phrase, nth=1, at="start", lead=0.12)` | Waits until the `nth` (1-based) occurrence of `phrase` is spoken in this clip, minus `lead`, so the next animation lands on the word. `at="end"` uses the end of the phrase. It always waits at least 0.05 s, even when the moment has passed. |
| `wait_until(tracker, frac)` | Waits until `frac` (0–1) of the clip has played. Older style; prefer beats. |
| `clear_all(run_time=0.8)` | Fades out every mobject on screen, including a corner mark. |

**`Tracker`** (the `v` in `with self.voice(key) as v`):

| Member | Meaning |
|---|---|
| `key`, `duration`, `start` | the clip key, its length, the scene time it started at |
| `elapsed`, `remaining` | seconds since the clip started; seconds left (≥ 0) |
| `until(frac)` | seconds until `frac` of the clip has played (min 0.05) |
| `word_time(phrase, nth=1, at="start")` | seconds from clip start to the phrase. It uses the aligner's word timings in the manifest (`words`). Without them, or if the phrase isn't among the aligned words, it uses the phrase's position in the text × duration. It raises `ValueError` if the phrase isn't in the narration at all. |

Phrases are matched like the script gate matches cues: lowercase, keeping only letters, digits and
apostrophes, word by word.

**Debug sync.** Set `VOICE_DEBUG=1` and every clip and cue prints a line:

```
VOICE s3_b: start=  12.40 clip=  7.85 anim=  8.10 OVERRUN
CUE s3_b: 'getters'#1 at   3.42s  LATE 0.31s
```

`OVERRUN` means the block's animations ran past the clip plus its 0.45 s pad, so the next clip starts late
(nothing is cut).
`LATE` means an earlier play in the block ran past this cue. Under 0.1 s late is fine. Shorten or move the play
before it. With `render.sh` the lines go to `media/<slug>/log_<Scene>.txt`:

```bash
VOICE_DEBUG=1 .venv/bin/manim -ql --disable_caching projects/memento-pattern/video.py S3Naive | grep -E 'VOICE|CUE'
VOICE_DEBUG=1 PROJECT=memento-pattern tools/with-lock.sh gpu ./render.sh l && grep -h OVERRUN media/memento-pattern/log_*.txt
```

### A project base class (both examples use one)

Both examples subclass `VoiceScene` as `Lesson` at the top of `video.py`, with conveniences that stay local to
the project:
- `nb(v)` waits for the clip's *next* beat, so the code reads in script order without beat numbers;
- a `play()` override that holds prose on screen for 0.3 s per word (min 0.8 s) before anything leaves;
- `wipe()`, `section()` and `end_mark()`;
- adding `corner_mark()` in `setup`.

```python
class Lesson(VoiceScene):
    def setup(self):
        super().setup()
        self.cm = corner_mark()
        self._bi = {}

    def nb(self, v):
        """Wait for this clip's next scripted beat (script.md order)."""
        i = self._bi.get(v.key, 0)
        self._bi[v.key] = i + 1
        if i < len(CUES.get(v.key, [])):
            self.beat(v, i)
```

Copy it from `projects/memento-pattern/video.py` when you start a new project.

## Theme constants

| Name | Value | Use |
|---|---|---|
| `BG` | `#0B0B0D` (env `LESSON_BG` overrides) | flat off-black background |
| `FG` = `INK` | `#EEEAE2` | cream ink (default text) |
| `DIM` | `#9D9A94` | secondary text, captions |
| `RULE` | `#26262B` | hairlines, the margin rule |
| `ACCENT` | `#97A6EC` | brand moments: section rule, mark dot |
| `PEN` = `HILITE` | `#E8BE72` | gold: annotations and emphasis only |
| `C1 … C5` | `#97A6EC` `#7DBFA0` `#E58A78` `#C39AD8` `#6FB3C2` | concept colours: periwinkle, green, coral, lilac, teal |
| `WARN` | = `C3` coral | bad / fails |
| `OK` | = `C2` green | good / fixed |
| `PANEL` | `#19191C` | boxes, cards |
| `CODE_BG`, `CODE_STROKE` | `#131316`, `#2A2A30` | code panel fill and border |
| `C_CONST` | `#E58A78` | constants and numbers in code |
| `FONT_TEXT`, `FONT_CODE`, `FONT_SERIF` | `"Open Sans"`, `"JetBrains Mono"`, `MA_FONT_SERIF` or `"Charter"` | font names |
| `RISE` | `UP * 0.15` | the standard rise distance |
| `GRID`, `GRID_ON` | `#9CC3FF`, env `LESSON_GRID=1` | optional drafting grid (off in the house style) |
| `ROOT` | repo root (`Path`) | |
| `CUES` | contents of `projects/<slug>/cues.json` (`{}` if missing) | read by `beat()` |
| `C_NOCOIN`, `C_HASCOIN`, `C_SOLDOUT`, `C_AMBER`, `C_MAINT`, `STATE_COLORS`, `SNACK_COLORS` | aliases of the concept colours | legacy names used by the legacy widgets |

The code theme: keywords and operators lilac `#C39AD8`; types and declarations periwinkle `#97A6EC`;
classes, functions and decorators gold `#E8BE72`; strings `#86C4A6`; numbers and constants coral; comments
`#77767C`; everything else `#E6E2DA`.

## API reference: `components.py`

This list was generated from `components.py` with Python's `ast` and covers every public name. Names
starting with `_` are internal. Arguments are shown with their defaults.

### Text

| Signature | What it's for / when to use it |
|---|---|
| `S(text, size=40, color=FG, italic=False, bold=False, **kw)` | Serif `Text` (Charter, or `MA_FONT_SERIF`): titles, headings, catchphrases, captions, margin notes |
| `T(text, size=28, color=FG, mono=False, **kw)` | Open Sans `Text`: labels and body text. `mono=True` switches to JetBrains Mono. |
| `C(text, size=28, color=FG, **kw)` | JetBrains Mono `Text` for identifiers and short code. Ligatures stay **on** here (`>=` shows as `≥`); for code operators use a `CodeBlock` or a no-ligature `MarkupText`. |
| `A(text, size=28, color=FG, **kw)` | Picks the code font if the string contains any of `= + " ( ) ; { }`, otherwise Open Sans |
| `eyebrow(text, color=DIM)` | Small, letter-spaced, uppercase bold kicker above a title (size 17) |
| `caption(text, size=18)` | Unnumbered figure caption: serif italic, `DIM` |
| `margin_note(text, size=22)` | Margin note: serif italic in pen gold, `line_spacing=0.9`. Put it right of a `margin_rule`. |
| `margin_rule(x, top=3.2, bottom=-3.2)` | Thin vertical hairline (`RULE`, 1.5) at `x`, the left edge of the margin-note column |
| `title_card(text, sub=None, x0=-5.6)` | Left-aligned title card: `[0]` = mark + bold serif title (size 66), `[1]` = italic subtitle. Write `[0]` on, fade `[1]` in. |
| `section_card(title, sub=None, x0=-5.6)` | Section card: short accent rule, bold serif title (58), optional italic subtitle. No numbers. |
| `brand_mark(scale=1.0, opacity=1.0)` | The mark: a pen circle around one periwinkle dot (`VGroup(ring, dot)`) |
| `corner_mark()` | The faint mark (scale 0.5, opacity 0.6) in the bottom-right corner, for every frame after the title. Keep everything 0.4 units clear of it. |
| `backstroke(m, width=8)` | Gives `m` a background-coloured stroke behind it, so a label stays readable where it crosses a line. Returns `m`. |

### Code

| Signature | What it's for / when to use it |
|---|---|
| `CodeBlock(code, font_size=22, bg=True, pad=0.3, upper_idents=True, language="java", **kw)` | Syntax-highlighted code as one `MarkupText` in JetBrains Mono with ligatures off, so the layout is exact. `language` is any Pygments lexer name (`"python"`, `"text"` for pseudocode, …). `upper_idents` colours ALL-CAPS names coral. See the attributes below. |
| `CodeBlock.find(needle)` | Indices of the source lines that contain `needle` |
| `CodeBlock.line_box(i, color=HILITE, opacity=0.18, j=None)` | Full-width tinted rectangle behind lines `i..j` |
| `tok(cb, line, needle, nth=0)` | The glyphs of `needle` on line `line` (`nth` is **0-based** here). Use it to point at a token. |
| `tok_box(cb, line, needle, color=HILITE, nth=0, opacity=0.22, buff=0.04)` | Tinted rounded box around a token |
| `tok_underline(cb, line, needle, color, nth=0, width=5)` | Straight underline under a token, on the line grid |
| `show_lines(cb, idx, shift=RIGHT * 0.2, lag=0.15)` | `LaggedStart` fading in the given line indices |
| `reveal_code(cb, run_time=1.2)` | The house reveal: panel first, then the lines top to bottom |
| `morph(scene, old, targets, run_time=1.4, extra=())` | **Plays** `old` → one or more new blocks. `targets = [(new, {old_line: new_line})]`. Unmapped old lines fade out and unmapped new lines fade in. Afterwards it removes the loose line groups, so no ghost lines remain. `extra` adds animations to the same play. |
| `morph_code(old, new, mapping, new_color=WARN, run_time=1.2)` | Older variant: returns `(animation, flashes)`; added lines get a coloured box. You do the clean-up yourself. |
| `version_code(lines_with_tags, version)` | From `[(line, tag), …]`, the code of every line with `tag <= version`. One listing that grows by version. |
| `version_mapping(lines_with_tags, v_old, v_new)` | The `{old_idx: new_idx}` mapping between two versions, for `morph_code` / `morph` |
| `framed(cb, color)` | Tints a code panel's border (`cb.bg`) with a concept colour; returns `cb` |

`CodeBlock` attributes:
- `src_lines`: the source lines;
- `lines[i]`: a `VGroup` of line `i`'s glyphs (whitespace has no glyphs; a blank line holds an invisible anchor
  dot);
- `text`: the `MarkupText`;
- `bg`: the panel, or `None` with `bg=False`;
- `char_w`, `line_h`: the character width and line height.

If the glyph count doesn't match the source (rare), `lines` falls back to empty groups and per-line access is
lost. `code_bar` and `reveal_code` need `bg=True`.

### Annotation layers

**Precise layer: code and exact figures.** Straight marks only.

| Signature | What it's for |
|---|---|
| `code_bar(cb, i, j=None, color=PEN, width=5)` | Round-ended gold bar in the code panel's gutter beside lines `i..j`. This is how you say "look at these lines". |
| `leader(start, end, color=PEN, width=2.0)` | Thin straight line from a margin note to its target, ending in a dot |
| `brace_note(mob, text=None, direction=DOWN, color=PEN, size=22, buff=0.08)` | Gold TeX brace along `mob` with an optional serif-italic note at its tip ("these 3 lines", a range). Returns `VGroup(brace[, note])`. Not for diagrams. |

**Hand layer: diagrams and words.** Excalidraw style: every stroke is drawn twice and slightly bowed.

| Signature | What it's for |
|---|---|
| `pen_box(mob, seed=1, pad=0.18, radius=0.25, color=PEN, width=2.6)` | Rough rounded rectangle around a group of nodes |
| `pen_circle(mob, seed=1, pad=0.2, color=PEN, width=2.6)` | Rough double ellipse, only around single words or round nodes |
| `pen_underline(mob, seed=2, color=PEN, width=2.8, buff=0.1)` | Rough underline under words (not code: use `code_bar`) |
| `pen_arrow(start, end, seed=3, bend=0.5, color=PEN, width=2.6)` | Rough curved arrow with a two-stroke head (diagrams only; on code use `leader`) |
| `rough(points, seed=1, color=PEN, width=2.6, roughness=1.0, closed=False, passes=2)` | The primitive: a rough polyline (or closed shape) through `points` |
| `rough_line(a, b, seed=1, bow=0.0, color=PEN, width=2.6, roughness=1.0)` | A rough straight-ish line from `a` to `b` with optional bow |

Change `seed` to get a different hand-drawn wobble. Draw these marks on with `draw()`.

**Emphasis and highlighting** (these replace `Indicate`, `Circumscribe`, `Wiggle`, `Flash` and
`ShowPassingFlash`, which the house style bans):

| Signature | What it's for |
|---|---|
| `emphasis(mob, run_time=1.0)` | A transient "look here": draws the right mark, holds it, fades it |
| `emphasis_mark(mob)` | The mark `emphasis` uses: a gold glow copy on lines and arrows; a straight underline (short) or gutter bar (tall) on text and code; a rough box (wide) or ellipse (compact) on shapes |
| `light(mob, color=PEN, run_time=0.5)` | Highlights an edge or arrow by recolouring it and leaving it coloured |

### Motion

| Signature | What it's for |
|---|---|
| `rise_in(*ms, run_time=0.6, lag=0.08)` | Text and objects fade in while rising 0.15 units, slightly staggered. The default entrance. |
| `draw(stroke, run_time=0.7)` | Pen strokes draw on with an ease-in-out sine, pass 1 then pass 2 |
| `slide_out(*ms, run_time=0.5)` | The default exit: fade out while sliding 0.3 units left |
| `mark_in(m)` | Brand-mark entrance: the ring draws, then the dot grows (`m` = `brand_mark()`) |
| `swap_label(old, new, shift=RISE, run_time=0.8)` | Rolling label swap: `old` rises out, then `new` rises in (lag 0.6, so the two never sit on top of each other). Place `new` where `old` is first. |

### Focus, zoom and trace helpers

| Signature | What it's for |
|---|---|
| `focus(keep, among, darkness=0.7, run_time=0.6)` | Dims every leaf of `among` except `keep` (a mobject or a list). Returns `(animation, dimmed)`: play the animation, later play `unfocus(dimmed)`. Keep `darkness` within 0.65–0.75, and don't move dimmed mobjects while focused. |
| `unfocus(dimmed, run_time=0.6)` | Restores every dimmed leaf to its exact saved style |
| `zoom_content(diagram, about, k, keep_size=())` | A "camera zoom" that rescales the content by `k` around the point `about` (the camera never moves). Stroke widths stay constant; mobjects in `keep_size` keep their size. Returns `MoveToTarget(diagram)`. |
| `step_driver(n_tracker, render)` | Updater for step-by-step traces: calls `render(i)` whenever `int(n_tracker)` changes, so every frame is a function of the step number. See the docstring for usage. |
| `accelerating(n, total, ratio=0.75)` | `n` run_times that shrink geometrically and add up to `total`, for fast-forwarding through repeated steps, e.g. `accelerating(6, v.until(0.8))` |
| `accumulate(items, values, counter, color=PEN, run_time=2.0)` | Walks `items` with straight gold under-bars while `counter` (a `DecimalNumber`/`Integer`) ticks through the running total of `values`. Returns `(animation, bars)`. |
| `black_box(label, width=2.6, height=1.4, color=DIM, mono=False)` | A function or interface as a flat panel box with a serif (or mono) label |
| `through_box(inp, box, out, run_time=1.2)` | A copy of `inp` shrinks into `box`, then `out` grows out of its right side |

### Diagram parts and small shapes

| Signature | What it's for |
|---|---|
| `chip(text, color, size=20, mono=True, fill=0.18, pad=0.16)` | A rounded, tinted label chip (`VGroup(box, text)`) |
| `chip_alpha(c, o, fill=0.18)` | Animations that fade a chip to opacity `o` without filling its outline solid |
| `card(title, lines, color, width=4.6, size=20, title_mono=False)` | A panel card with a bold title and body lines |
| `arrow(a, b, color=GREY_B, width=3, buff=0.1, tip=0.18)` | A plain straight arrow with house proportions |
| `cross(size=34, color=WARN)` / `check(size=34, color=OK)` | A ✗ or ✓ glyph |
| `strike(mob, color=WARN, width=5)` | Two crossing lines over `mob` (an X) |
| `UMLClass(name, members=(), color=FG, stereotype=None, width=None, size=20, **kw)` | A UML class box: optional «stereotype», bold name, member list; attributes `box`, `title`, `members` |
| `inherit_arrow(child, parent, color=GREY_B, dashed=True)` | UML generalization/realization arrow (hollow triangle) from `child` up to `parent` |
| `has_arrow(owner, target, color=GREY_B)` | UML aggregation arrow (hollow diamond at the owner) |

### Legacy widgets (kept for old examples)

These come from earlier videos and still work, but some use motions the house style now bans. Prefer the
helpers above in new projects.

| Signature | Notes |
|---|---|
| `StateDiagram(nodes, edges, r=0.6, node_size=18, edge_size=16, label_buff=0.28, **kw)` | `nodes = {name: (pos, color, label)}`, `edges = [(src, dst, label, angle)]`. Methods: `edge(src, dst, label=None)` → `(arrow, label)`; `enter(name)` places the gold ring; `goto(dst, label=None, run_time=1.0)` moves it. **`goto` uses `ShowPassingFlash`**: in new work, move the ring and use `light()` on the edge instead. |
| `VendingMachine(with_slot=False, **kw)` | Illustrated vending machine. Methods: `set_lcd(s, color)`, `press()`, `coin_in(coin)`, `dispense(idx=4)` (**uses `Wiggle`**), `sold_out()`, `slot_center()` |
| `make_coin()` | A coin for `VendingMachine.coin_in` |
| `Cartridge(label, color, width=1.9, height=0.95, size=18, mono=True, **kw)` | A game-cartridge shape with a label |
| `TrafficLight(**kw)` | A three-lamp traffic light; `turn_on(name, run_time=0.4)` with `"red"`, `"yellow"`, `"green"` |
| `blueprint_background(w, h)` | Writes the flat background PNG (optional grid) at the render's pixel size; `VoiceScene.setup` uses it |

## Worked snippets from the examples

**Code with gutter bars on cue** (`projects/memento-pattern/video.py`, `S3Naive`):

```python
cs = code(CODE_NAIVE_SLOTS, top=3.1, size=20, max_w=12.0, max_h=6.2)   # project helper: CodeBlock, scaled and placed
with self.voice("s3_b") as v:
    self.nb(v)
    self.play(reveal_code(cs, 1.0))
    self.play(Create(code_bar(cs, 5, 7, color=C_CARE)), run_time=0.4)
    self.nb(v)
    self.play(Create(code_bar(cs, 11, 13, color=C_CARE)), run_time=0.4)
```

The code strings (`CODE_NAIVE_SLOTS`, …) are byte-identical copies of the code blocks in `outline.md`.

**Pseudocode, a moving bar, a leader to a token** (`projects/bellman-ford-dp/video.py`, `S8Pseudocode`):

```python
cb = CodeBlock(CODE_BF, font_size=16, language="text")
...
with self.voice("s8_f") as v:
    self.nb(v)
    pu = tok(cb, 8, "prev[u]")
    ld = leader([2.95, 0.2, 0], [cb.bg.get_right()[0], pu.get_center()[1], 0])
    mk = code_bar(cb, 8).shift(RIGHT * 0.16)
    nt3 = note("read prev, not cur", 2.95, 0.4, 24, maxw=4.0)        # project helper around margin_note
    self.play(FadeOut(nt2), FadeIn(nt3, shift=RISE), Create(ld), Create(mk))
```

Earlier in the scene a bar moves from line to line with `ReplacementTransform(b1, code_bar(cb, 4))`.

**A brace on an exact range** (`S5CutTheLoop`): `br = brace_note(short, "≤ n − 1 edges", DOWN, size=26)`, then
`self.play(Create(br[0]), FadeIn(br[1]))`.

**Hand marks on a diagram** (`S1Hook`): `pc = pen_circle(G.labs[("b", "a")], pad=0.16)`, then
`self.play(draw(pc))` on the cue "negative weight".

**Maths.** The algorithm example wraps `MathTex` in a project helper,
`def M(*tex, size=38, color=FG, **kw): return MathTex(*tex, font_size=size, color=color, **kw)`. MathTex needs
LaTeX (`latex` and `dvisvgm` on `PATH`), and the QA tools can't see it, so check maths frames by eye.

## Lesson-local helpers

Put helpers that only this project needs at the top of `video.py`: layout constants (`X0 = -6.2` left margin),
`heading()`, `note()`, `code()`, figure classes such as a graph or a table strip. Move a helper into
`components.py` only when a second project needs it (see [extending.md](extending.md)).

## Rules that cause real defects

The full list is in [style.md](style.md) and `LEARNINGS.md`. These are the ones that bite most often in code:

- Never chain `.animate` steps meant to undo each other in one `Succession`: the targets are captured at build
  time. Use one animation with `rate_func=there_and_back`.
- After a code morph, remove the loose line groups (`morph()` does it), or ghost lines stay on screen.
- `VGroup(*self.mobjects)` fails when the scene holds non-VMobjects; use `Group(*self.mobjects)`.
- Dim with `focus()`/`unfocus()`, never `set_opacity(x)` then `set_opacity(1)`: that fills outline-only shapes
  solid. To fade a stroke-only ring, use `set_stroke(opacity=…)`.
- Keep every row and panel inside the frame: assert `m.get_right()[0] < config.frame_width / 2 - 0.4` and
  `m.get_bottom()[1] > -config.frame_height / 2 + 0.6`. Re-anchor after scaling a left-aligned row (scaling
  is about the centre).
- `from manim import TipableVMobject` (it moved in ManimCE 0.22).
