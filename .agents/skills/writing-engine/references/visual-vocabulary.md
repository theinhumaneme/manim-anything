# Visual vocabulary (house style)

Write beats in these terms, so every beat maps to something that already exists. If a beat needs a new
illustration, say so in the beat ("new: a vending machine side view"); the video side builds it in the
lesson's `video.py`.

| Beat wording | Helper (components.py unless noted) |
|---|---|
| title card with the mark | `title_card(title, sub)` (write `[0]`, fade `[1]`) |
| section card | `Lesson.section(title, sub)` / `section_card()`: accent rule, no numbers |
| heading (case name) | serif heading top-left (`S(text, 34, bold=True)`) |
| caption under a figure | `caption(text)`: serif italic, unnumbered |
| margin note (+ leader to code) | `margin_rule(x)`, `margin_note(text)`, `leader(start, end)` |
| highlight code line(s) | `code_bar(cb, i, j)`: straight gutter bar, never squiggles on code |
| show code | `CodeBlock(src, language=…)` + `reveal_code(cb)` |
| circle a word / round node | `pen_circle(mob)` (Excalidraw double stroke) |
| box a group of nodes | `pen_box(group)` |
| underline words | `pen_underline(mob)` |
| hand arrow between diagram parts | `pen_arrow(a, b)` |
| "look here" on any object | `emphasis(mob)`: transient, by type |
| highlight an edge / street | `light(edge)`: recolour and keep |
| text rises in | `rise_in(*mobs)` |
| section leaves | `slide_out(*mobs)` |
| mark at the end | `mark_in(brand_mark())` |
| focus one part, dim the rest | `focus(keep, among)` / `unfocus(dimmed)` (no camera moves) |
| brace with a note (code, exact figures) | `brace_note(mob, text)` |
| step a value or counter | `step_driver(n_tracker, render)`, `accumulate(items, values, counter)` |
| swap one label for another | `swap_label(old, new)` |
| black box / data passing through it | `black_box(label)`, `through_box(...)` |
| outline text so it reads over lines | `backstroke(m)` |
| zoom into part of a diagram | `zoom_content(diagram, about, k)` (rescale, never move the camera) |

See `docs/style.md` for when braces, focus and zoom are allowed.

Rules: one concept keeps one colour (`C1`…`C5`), gold `PEN` only for annotations, coral = bad, green = good.
Left-aligned layouts, no running header, no chapter or figure numbers.
