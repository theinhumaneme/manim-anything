# Manim gotchas: error → cause → fix

ManimCE 0.22, Cairo renderer, `components.py` helpers. Every row was a real defect.

## Tracebacks

| Error | Cause | Fix |
|---|---|---|
| `TypeError: Only values of type VMobject can be added…` | `VGroup(*self.mobjects)`, and the scene holds plain `Mobject`s (left by `Wait`/`Succession`) | `Group(*self.mobjects)` for "everything on screen" |
| `AttributeError: … no attribute 'add_to_back'` | That's a `Mobject` method, not a `Scene` method | `self.bring_to_back(mob)` |
| `NameError: _round_caps` / `_stroke` | `from components import *` skips underscore names | `from components import _round_caps`, or `m.set_cap_style(CapStyleType.ROUND)` |
| `ImportError: cannot import name 'TipableVMobject' from manim.mobject.geometry.tips` | The class moved | `from manim import TipableVMobject` |
| `ValueError: DashedLine has no points` | Only the dash submobjects have points | Take positions from the solid path before dashing, or use `get_center()` / `get_start()` / `get_end()` |
| `tok_box(…, nth=1)` "substring not found" | The needle occurs once on that line | Check `cb.src_lines[line].count(needle)`; use `nth=0` |
| `TypeError` calling `v.remaining()` | `Tracker.remaining` is a property | `v.remaining` |
| `FileNotFoundError: media/…/texts/*.svg`, `InvalidDataError`, "does not support converting .dvi files to SVG" | Parallel renders racing on the shared Tex/text-SVG cache | Re-render the failed scene alone; never more than 3 `manim` processes; ad-hoc parallel runs each need their own `--media_dir dev/<name>` (`render.sh` staggers launches by 2 s) |
| Can't find the failing line in a traceback | Rich shortens paths (`video.py:7 │`) | `grep -n "❱" media/<slug>/log_<Scene>.txt` |
| `ModuleNotFoundError: PIL` | System `python3` has no Pillow | Use `.venv/bin/python` (or `ffmpeg -vf crop=…` / `sips`) |

## Things that look wrong on screen

| Symptom | Cause | Fix |
|---|---|---|
| Ghost copies of old code lines | `FadeIn(line)` makes submobjects top-level; `self.remove(block)` misses them | After a code morph: `self.remove(old, old.bg, old.text, *old.lines)` |
| "Hidden" glyphs visible from the start | `self.remove(*glyphs)` does nothing when they live inside `code.text` | Hide by opacity (0), reveal with `set_fill(color, opacity=1)` |
| Code indentation lost; glyph counts off by one | `Text` drops leading whitespace; glyph lists skip whitespace; ligatures merge glyphs | `CodeBlock` renders code as one MarkupText with `liga=0,calt=0` and splits glyphs per line by counting non-whitespace chars; plain-`Text` logs indent manually by char width |
| `≥` where the code says `>=` (also `==`, `!=`, `->`) | `C()` / `T(mono=True)` keep JetBrains Mono ligatures | No-ligature `MarkupText` with `font=FONT_CODE` (escape `& < >`) |
| Highlights disappeared | `self.add(code)` after the highlights put the panel on top | `self.bring_to_back(code)`, or add the panel before any highlight |
| Text vanished under its own box | Animating a sub-mobject re-adds it at the top of the scene | Animate the whole group; use `emphasis()` / `light()` |
| Outline-only shape turned solid | `set_opacity` sets fill too | `focus()`/`unfocus()` (fade per leaf + `save_state`/`Restore`); or `set_stroke(opacity=…)` and `set_fill(opacity=…)` separately; chips: `chip_alpha()` |
| Chip fill vanished | `set_opacity` on a chip | `chip_alpha(chip, opacity, fill=0.18)` |
| A shape grew on every press | Chained `.animate` steps in a `Succession` capture targets at build time | One animation with `rate_func=there_and_back` |
| Fill reset mid-animation | Two fill changes on one mobject in one `play()` | Split into two plays |
| Scene-wide `FadeOut` removed things meant to stay | After `FadeIn`, submobjects are top-level, so excluding the group missed them | `keep = {g, *g}`; `FadeOut(Group(*[m for m in self.mobjects if m not in keep]))`; before animating the group as a whole: `self.remove(*g); self.add(g)` |
| A group removed with `self.remove(group)` left a member behind | That member was also added at top level | Remove family members explicitly |
| Part of a composite stayed behind on `move_to` | Some parts weren't in its VGroup | Add every part to the group; build in place with a `center=` argument |
| Something drew at a stale position | Values cached in `__init__` or captured outside an updater | Use a `@property` or compute inside the updater; call `m.update()` right after `add_updater(...)` so frame 0 is right |
| Layout shifted when hidden bars appeared | An updater-driven group's bounding box includes hidden members | Position the frame or container before adding members that start hidden |
| A shape flashed in full before drawing | `self.add(route)` before `Create(route)` | Only play `Create(route)` |
| `set_color_by_t2c` after creation did nothing | `Text` colours are applied at construction | Pass `t2c=` when building the `Text` |
| A "travelling glow" looked like a rectangle sliding over the arrow | `ShowPassingFlash` of a thick copy (square ends run over the arrowhead) | Recolour the arrow and leave it coloured (`light()`) |
| Reversed edges swept across the graph | `Rotate(arrow, PI, about_point=mid)` | Shrink to the midpoint, grow the reversed arrow from it (two short `Transform`s) |
| A replay reset slid nodes through each other | `morph()` back to the start interpolates positions | Fade the old figure out (0.35 s), grow the start state in |
| Both labels visible mid-swap | Cross-fade with `lag_ratio=0.2` | `swap_label` uses `lag_ratio=0.6` |
| Strokes 3× heavier at 3× zoom | Moving camera scales stroke widths | `zoom_content()`; `VMobject.scale` keeps stroke widths |
| Pen ellipses around groups looked wrong | One smooth slanted ellipse cut across arrows | `pen_box` around groups, `pen_circle` only around a single word or round node |
| Recap row's last chip clipped at the right edge, QA at 0/0 | Left-anchored row shrunk around its centre (`fitw`) | Re-anchor to the left margin after scaling, or stack recap steps vertically at size ≥ 22; assert the right edge |
| Labels and chips on the corner mark | Rows laid out toward the bottom right | Keep ≥ 0.4 units clear; check the bottom-right of every last-beat frame |
| Ported scenes overran where the old ones didn't | House-style helpers animate longer | Compare with the old version's timing (`git show HEAD:<path>`); trim `run_time`s |

## MathTex

- Charter-looking maths: `TexTemplate(preamble=r"\usepackage[english]{babel}\usepackage{amsmath}\usepackage[charter]{mathdesign}")`.
  Don't add `amssymb` (it clashes with mathdesign). Use raw strings (`r"G,\ k"`).
- **The overlap and readability checks can't see MathTex.** Check every maths frame by eye.
- In narration, say the role of a symbol, not its letter (see `voice-troubleshooting`); keep the symbols on screen.

## Fonts

- Serif `S()` (`FONT_SERIF`, Charter; set `MA_FONT_SERIF` to override, e.g. "Charis SIL") for titles, headings,
  catchphrases, captions, margin notes. Open Sans `T()` for labels and body. JetBrains Mono `C()` for code only.
  `A()` picks the code font when the string looks like code.
- Fonts in `fonts/` are registered with `manimpango.register_font()` in `components.py`. Open Sans has no Medium
  weight: use Regular / SemiBold / Bold.
- `Text.text` has spaces stripped; use `Text.original_text` to count words.
