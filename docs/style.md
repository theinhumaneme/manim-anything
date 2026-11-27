# House style: "annotated notes"

The look every manim-anything video shares unless a project decides otherwise. It's built into `components.py`
(the theme constants and helpers named below), so following it mostly means *using the helpers* and not
inventing new marks. Change it per project only on purpose, and record the change in that project's
`CATALOG.md` entry.


### Storytelling

Hook (a puzzle or question) → everyday analogy and vocabulary → the naive solution, shown fairly →
why it breaks → **the key insight** → building the idea step by step → anatomy and design choices →
a second, realistic example → comparison with the commonly confused idea → when to use it / when not →
recap ending on the catchphrase. Narration is written for the ear (short sentences, identifiers spoken as
words). Code is shown in the language the topic needs (Java in memento-pattern, pseudocode as `language="text"` in bellman-ford-dp); pass `language=` to `CodeBlock` for any Pygments lexer.

### Look

- **Background:** off-black `#0B0B0D`, flat (no grid, gradient or texture).
- **Text:** cream ink `#EEEAE2`, dim `#9D9A94`. Panels `#19191C`, code background `#131316`, rules `#26262B`.
- **Accent:** periwinkle `#97A6EC` (section rule, mark dot, brand moments).
- **Pen / emphasis:** gold `#E8BE72`, reserved for annotations and "look here". Nothing else is gold.
- **Concept colours:** periwinkle `#97A6EC`, green `#7DBFA0`, coral `#E58A78`, lilac `#C39AD8`,
  teal `#6FB3C2`. Coral also means "bad / fails"; green also means "good / fixed". One concept keeps one
  colour for the whole video.
- **Code theme:** types periwinkle, keywords lilac, functions gold, strings green, numbers and constants
  coral, comments `#77767C`, plain text `#E6E2DA`.
- **Type:** serif for titles, headings, catchphrases, captions and margin notes (Charter as a stand-in;
  Charis SIL proposed, not installed). Open Sans for labels and body text. JetBrains Mono only for code.
- **Layout:** left-aligned, editorial. No running header, no chapter numbers, no figure numbers.
  Section cards = title + italic subtitle under a short accent rule. Captions are unnumbered italic.
- **Mark:** a pen circle around one periwinkle dot. Drawn on the title card, faint in the bottom-right corner
  (`corner_mark()`), alone at the end. Keep every element at least 0.4 units clear of it.

### Annotation layers

- **Precise layer (code, exact figures):** straight marks only. A round-ended gold bar in the gutter beside
  the lines being discussed, and a thin straight leader line ending in a dot from a margin note to its
  target. Never squiggles on code.
- **Hand layer (diagrams, words):** Excalidraw / Rough.js style. Every stroke is drawn twice with slightly
  different, slightly bowed passes; open lines overshoot; closed shapes overlap at the start. Rough rounded
  boxes around groups of nodes, rough double ellipses only around single words or round nodes, rough
  underlines and arrows.
- **Margin notes:** serif italic in pen gold, in a column to the right of a thin rule.
- **Braces (precise layer, approved 2026-11-24):** a gold TeX brace with a serif-italic note at its tip
  (`brace_note`) groups code lines or an exact range. Not on diagrams (use the rough box there).
- **Focus:** to single something out among many, dim the rest (`focus`/`unfocus`, darkness 0.65–0.75)
  rather than adding ink; labels that cross lines get a background-coloured backstroke (`backstroke`).

### Motion

Text rises in 0.15 units over 0.6 s with a small stagger; code lines appear top to bottom; pen strokes draw
on with an ease-in-out sine (pass 1, then pass 2); highlighting an edge or street = recolour it and leave it
coloured (no sliding flash, no scaling or wiggling); sections slide out 0.3 units to the left; the mark
draws its ring, then the dot grows.

Patterns adapted from 3Blue1Brown's videos (ideas only): traces are driven by one step
counter (`step_driver`; steps jump, the pointer is gold); repeated steps speed up (`accelerating`); running
totals are counted while gold under-bars walk the items (`accumulate`); a changing name rolls out, then the
new one rolls in (`swap_label`, staggered so they never sit on top of each other); "a function" is a flat
panel box that inputs shrink into and outputs grow out of (`black_box`/`through_box`); zooming rescales the
content around a point, never the camera (`zoom_content`). No card flips.

### Hard rules (from LEARNINGS.md; each one was a real defect)

- No `Indicate`, `Circumscribe`, `Wiggle`, `Flash` or `ShowPassingFlash`: use `emphasis()` and `light()`.
- No hand-drawn marks (`pen_*`) on code or exact figures: use `code_bar`, `leader` or `brace_note`.
- No moving camera: use `zoom_content()` (ManimCE's moving camera thickens every stroke by the zoom factor).
- Focus by `focus()`/`unfocus()`, never `set_opacity(x)` then `set_opacity(1)` (fills outline-only shapes solid).
- No running headers, chapter numbers or figure numbers.
- Every row, stack, chip group and right-hand panel stays inside the frame: assert
  `m.get_right()[0] < config.frame_width/2 - 0.4` and `m.get_bottom()[1] > -config.frame_height/2 + 0.6`.
- Code operators outside `CodeBlock` go through a no-ligature `MarkupText` (`font_features="liga=0,calt=0"`),
  or `>=` renders as `≥`.
- Sizes: labels ≥ 24, UML ≥ 21, full code ≥ 12–13 (snippets ≥ 22), captions ≥ 28. If a word is hard to read on
  the 480p contact sheet, it's too small.
- Hold every piece of prose on screen for at least 0.3 s per word (min 0.8 s); `tools/check-readability.py`
  enforces it.

### Encoding and background

Flat off-black survives YouTube and messaging-app re-encodes best (tested: no gradients, vignettes or fine
low-contrast textures; they band or block). `manim.cfg` sets x264 CRF 16, preset slow, tune animation, BT.709 tags.

### Fonts

Open Sans (`T()`) and JetBrains Mono (`C()`, code only) ship in `fonts/` with their OFL licences and are registered at
import. The serif (`S()`) is Charter, a macOS system font; on Linux or under Nix the dev shell sets
`MA_FONT_SERIF="Charis SIL"`, an open-licence near-twin. Set `MA_FONT_SERIF` to use any other installed serif.
