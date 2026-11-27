---
name: manim-scene-craft
description: Write or fix projects/<slug>/video.py scenes in the house style with components.py (VoiceScene, beat/wait_word, CodeBlock, pen_*/code_bar/leader, focus, zoom_content). Load before writing scene code, and when a scene shows clipped labels, text on the corner mark, ≥ instead of >=, ghost code lines, solid-filled outlines, a shape that grew on every press, an OVERRUN or "CUE … LATE" in VOICE_DEBUG output, or a traceback such as "Only values of type VMobject", "NameError: _round_caps", "no attribute 'add_to_back'" or "DashedLine has no points".
---

# Manim scene craft (ManimCE 0.22, Cairo renderer)

`video.py` follows the approved script beat by beat; `scenes.md` (from the `manim-composer` skill) fixes the
layouts; `docs/style.md` is the visual rulebook. This skill is the list of ways scene code has gone wrong, and the
form that worked. For general ManimCE APIs use `manimce-best-practices`.

## Checklist (the defects that recur)

1. **Sync:** one `with self.voice(key) as v:` per clip; `self.beat(v, i)` before each scripted beat (or
   `self.wait_word(v, "phrase", nth)`). The animation inside a block must fit the clip: no OVERRUN on a
   catchphrase clip, ≤ 1.5 s on any other. Check with `VOICE_DEBUG=1`.
2. **Frame edges, asserted in code** (looking misses them): for every row, stack, chip group and right-hand panel,
   `assert m.get_right()[0] < config.frame_width/2 - 0.4` and `assert m.get_bottom()[1] > -config.frame_height/2 + 0.6`,
   and keep everything ≥ 0.4 units left of and above the corner mark (`corner_mark()`, bottom right).
3. **Re-anchor after scaling.** A left-anchored row shrunk with `scale_to_fit_width` shrinks around its centre and its
   right end moves; shift it back to the left margin after scaling (or stack long recap rows vertically).
4. **Sizes:** labels ≥ 24 (never < 22), UML ≥ 21, full code blocks ≥ 12–13, snippets ≥ 22, captions ≥ 28.
5. **No ligatures outside `CodeBlock`:** `C()` / `T(mono=True)` keep JetBrains Mono ligatures, so `>=` shows as `≥`
   (also `==`, `!=`, `->`). Use
   `MarkupText('<span font_features="liga=0,calt=0">…</span>', font=FONT_CODE)` and escape `& < >`.
6. **House-style marks only:** `emphasis()` / `light()` instead of `Indicate`, `Circumscribe`, `Wiggle`, `Flash`,
   `ShowPassingFlash`; on code and exact figures only `code_bar`, `leader`, `brace_note`; on diagrams and words
   `pen_box` (groups), `pen_circle` (single words, round nodes), `pen_underline`, `pen_arrow`.
7. **Dim with `focus(keep, among)` / `unfocus(dimmed)`**, never `set_opacity(x)` then `set_opacity(1)`: `set_opacity`
   also sets the fill and turns outline-only shapes solid. For a single stroke shape: `set_stroke(opacity=o)`; for a
   dot: `set_fill(opacity=o)`; for chips: `chip_alpha(chip, o, fill=0.18)`.
8. **No moving camera:** `zoom_content(diagram, about, k)` rescales the content (ManimCE's moving camera thickens every
   stroke by the zoom factor).
9. **Build and `arrange` everything first, then animate.** Positions computed after earlier cards are on screen come
   out lopsided.
10. **Code strings are byte-identical copies from `outline.md`.** A Java `"\n"` must be written `"\\n"` in Python so
    the *evaluated* string matches; compare evaluated strings, not source text.

## Sync with the narration

```python
with self.voice("s8_b") as v:
    self.beat(v, 0)                          # @start: returns at once
    self.play(FadeIn(card), Write(cp), run_time=1.2)   # play together, not one after the other
    self.beat(v, 1)                          # waits for the cue word (aligner timings in audio/manifest.json)
    self.play(light(edge))
```

- Without audio (no manifest yet) `voice()` times the clip from the word count (`words / 2.6`), so scenes can be
  built and checked at 480p before the voice run.
- `CUE s8_b: 'black'#1 at 3.10s  LATE 0.67s`: an earlier play in the block ran long. Shorten or move it.
  Under 0.1 s late is fine.
- `VOICE s8_b: … OVERRUN`: the block's animations outlast the clip (the next clip starts late; nothing is cut).
  Fix any catchphrase overrun and anything over 1.5 s: play the card and its text together, cut `run_time`s,
  fade a caption in *with* its figure at the start of the block instead of after it.
- `Tracker.remaining` and `.elapsed` are **properties** (`v.remaining`, not `v.remaining()`).
- Keys in `cues.json` that start with `_` are metadata (`_scenes`); a loop that reuses one beat call per iteration
  is expected to differ from the beat count. Regenerate hard-coded beat maps from `cues.json`, don't edit numbers.
- `wait_until(v, frac)` exists for old code; new scenes use `beat` / `wait_word`.
- Section cards need their reading time: `hold = max(1.6, 0.3 * words)`. Place the next beat beside a card rather
  than delaying its cue.

## Layout rules

| Situation | Do this |
|---|---|
| Label near a side edge | Place it `DOWN`/`LEFT`, split into 2 lines and `align_to(node, LEFT)`, or shrink the neighbour; assert the edge |
| Value overflows its card | `if v.get_right()[0] > right - 0.15: v.scale_to_fit_width(right - 0.15 - left)` |
| Code block too wide | Shorten the trailing comments in `outline.md` first (keeps parity), then copy; a smaller font is the last resort. Measure first: JetBrains Mono at size 20 ≈ 0.17 units/char, frame = 14.2 units wide |
| Long code panel | Fit to `max_width≈10` with the margin column right next to the code; split panels over ~20 lines into two (same code) |
| Labels beside code lines | Anchor to the line: `label.move_to([x, code.lines[k].get_center()[1], 0])`, one label per gap |
| Arrow or leader from a code line | Start at the panel edge: `[code.bg.get_right()[0], line.get_center()[1], 0]`; never cross the code |
| Numbers and labels on a figure | Put them next to the figure, not on it; fade counters out before the next element joins |
| Margin notes | A new note replaces the old one (`FadeOut(old)` + `FadeIn(new, shift=RISE)`); never mix `next_to` and `to_corner` anchors for notes; keep them off the corner mark |
| Positioning a composite with a side part | Move by its body: `m.shift(target - m.body.get_center())`; give composites a `center=` argument and build in place |
| Lines from one label to several targets | Don't draw connectors across illustrations; ring each target instead |
| Brace facing the wrong way | `Brace(group, DOWN, buff=…)`, not `BraceBetweenPoints` (point order decides the side) |
| Subscripts in a serif label | Use the Unicode character (`log₂`), not Pango `<sub>` (renders raised with Charter); check the frame |

The full table of Manim errors and their fixes (tracebacks, z-order, ghost lines, updaters, transitions,
MathTex): `references/manim-gotchas.md`.

## Motion that broke before

- Never chain `.animate` steps meant to undo each other in one `Succession` (targets are captured at build time:
  `scale(0.8)` then `scale(1.25)` grows the shape 25 % per press). Use one animation with `rate_func=there_and_back`.
- Two fill changes on one mobject in one `play()` reset the fill: split them into two plays.
- Highlight an edge or path by recolouring it and leaving it coloured (`light(edge)` or
  `arrow.animate(run_time=0.5).set_color(PEN)`), never a sliding flash.
- Reversing an arrow: shrink it to its midpoint, then grow the reversed arrow from there (not `Rotate(arrow, PI)`).
- Resetting a figure to an earlier state: fade the old figure out (0.35 s) and grow the start state in; a `morph()`
  back interpolates positions and slides nodes through each other.
- Don't `self.add(path)` before `Create(path)` (it flashes in full first).
- Label swaps: `swap_label(old, new)` (lag 0.6, so the two never sit on top of each other).
- No card flips or rotations that scale things through other things (a lid rotated 110° swept through the code
  panel); lift-and-tilt within the footprint instead.

## Project files

- Header of every `video.py`: `sys.path.insert(0, str(Path(__file__).resolve().parents[2]))` then
  `from components import *`. Star imports skip `_underscore` names: import them explicitly
  (`from components import _round_caps`) or use the public API (`m.set_cap_style(CapStyleType.ROUND)`).
- `SCENES = [...]` at the end sets the render order (read by `render.sh`, `tools/export-all.sh`, the QA tools).
- Project-only helpers stay in `video.py` (see the `Lesson` base class in `projects/memento-pattern/video.py`:
  reading holds before exits, `wipe`, `section`, `fade_all`). Local definitions win over `components.py` names.
- `components.py` is shared: propose changes to it rather than editing it from a project job.
- If you generate `video.py` from pieces (an assembler script), note the generator in `progress.md`, edit the
  sources, and re-run it before every render; edits to the output get overwritten.
- Render one scene: `PROJECT=<slug> .venv/bin/manim -ql --disable_caching --media_dir media/<slug> projects/<slug>/video.py <Scene>`.
  Then check it with the `render-qa` skill.
- Stay on the Cairo renderer: `--renderer=opengl` crashes with `VoiceScene`, ignores the background colour and was
  slower in tests.
