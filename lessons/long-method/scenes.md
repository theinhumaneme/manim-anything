# Long Method: Name the Intent

## Overview
- **Topic**: the Long Method code smell in Java: what it looks like, why it hurts, five signals, Extract Method
  (the key fix), Replace Temp with Query + Introduce Parameter Object, Decompose Conditional with guard clauses,
  Replace Method with Method Object, the Large Class confusion, and when long is fine.
- **Hook**: "Overtime pay is wrong." A two-hundred-line `printPayslip`, scrolled from line 1 to line 200.
- **Target Audience**: intermediate developers who know OOP but not the refactoring catalog.
- **Estimated Length**: ~8.5 minutes (11 scenes, 52 clips)
- **Key Insight**: a comment header is a method name waiting to happen. Name the intent; small methods read like a
  table of contents.

## Narrative Arc
A bug report sends us scrolling through a payslip method; the book-without-chapters analogy names the feeling. We
map its four jobs and the comment headers, feel the costs (memory, change, copy-paste to a dashboard, testing),
learn five signals, then extract each section into a named method so the original reads like a table of contents.
Temps give way to a `Payslip` record, a parking fee shows Decompose Conditional, a method object handles tangled
locals. We separate it from Large Class, accept flat sequences and measured hot paths, and recap.

**Narrative pattern**: Hook → Definition → Cost → Signals → Insight → Cleanup → Second example → Variant →
Confusion → Exceptions → Recap.

**Recurring motif**: the book and its table of contents; one color per section (gross amber, tax cyan, deductions
purple, printing blue); named methods green; pain coral.

---

## Scene 1: The Method You Have to Scroll — `S1Hook`
`s1_a`–`s1_d`. Bug card; a code window `printPayslip(Employee e)` whose faint lines scroll (wrap-around updater),
scrollbar thumb, counter "line 1 of 200" → "line 200 of 200"; "where is overtime?". Closed book "no chapters" +
contents card of question marks; "to find one thing, read everything". Title card + agenda chips.

## Scene 2: What It Looks Like — `S2Looks`
`s2_a`–`s2_e`. `CODE_LONG` (size 15) left; colored section boxes + brackets/labels (gross pay, tax, deductions,
printing); comment lines boxed yellow ("chapter titles, scribbled in the margin"); temps boxed coral and their uses
underlined ("alive for the whole method"); definition card + "1 method, 4 jobs" chips.

## Scene 3: Why It Hurts — `S3Hurts`
`s3_a`–`s3_e`. Small `CODE_LONG`; a yellow scan line fills an "in your head" panel with temp chips and questions;
overtime lines boxed with the dependent `gross` uses underlined; HR request card and `CODE_COPIED` copied out; the
tax rule boxed in both, one copy's rate changes ("still 0.3"); a console window "the only output: text". Cost chips
accumulate along the bottom.

## Scene 4: How to Spot It — `S4Spotting`
`s4_a`–`s4_g`. Five-item checklist left (earlier items dim); mini `CODE_LONG` right with per-signal highlights:
dashed "your screen" frame, comment boxes + "a method name waiting to happen", temp boxes + lifetime bars, an
arrow-shaped silhouette of nested code, `calculateAndTaxAndPrint()` with each "And" underlined; finally "not a line
count" and a double arrow between "what it does" and "how it does it".

## Scene 5: Name the Intent — `S5Extract`
`s5_a`–`s5_f`. `CODE_LONG` with section boxes; "Extract Method" tag; each comment becomes a green method chip; chips
become the lines of `CODE_EXTRACTED`, next to a table-of-contents card; then `CODE_HELPERS` with the overtime lines
boxed ("the overtime bug lives here", read / test / fix it alone). Catchphrase card.

## Scene 6: Temps in the Way — `S6Temps`
`s6_a`–`s6_d`. `CODE_EXTRACTED`; the four parameters as chips; Replace Temp with Query turns `pension` into
`pension()` and adds `net()`; Introduce Parameter Object staples them into a `Payslip` booklet; `CODE_PAYSLIP`;
morph to `CODE_FINAL`; "copied lines" struck out, `DashboardService` calls `slip.net()`.

## Scene 7: The Parking Fee — `S7Parking`
`s7_a`–`s7_e`. `CODE_FEE_BEFORE`; a blue garage RATES sign; coral indentation bars show the drift right; the three
conditions boxed in their colors with "?"; "Decompose Conditional" and name chips; morph into `CODE_FEE_AFTER`, the
flat body boxed green ("guard clauses"), sign rows and body lines flash together.

## Scene 8: Method Object — `S8MethodObject`
`s8_a`–`s8_d`. Mini `CODE_LONG` with temps boxed and tangled arrows ("each extraction: 5 parameters"); a
`PayslipPrinter` UML box receives the locals as fields, then no-arg methods; becomes `CODE_METHOD_OBJECT`; caller
`new PayslipPrinter(e).print();`; a small book "its own book".

## Scene 9: Large Class — `S9LargeClass`
`s9_a`–`s9_d`. Split screen: a tall method bar ("too many steps") vs a `PayrollService` UML with rows colored by
responsibility; legend chips; Extract Class splits it into `TaxRules`, `PayrollService`, `PayslipFormatter`;
"many small methods: not a smell".

## Scene 10: When It's Acceptable — `S10Acceptable`
`s10_a`–`s10_e`. Question + "Not always."; `CODE_ROUTES` with a check; a phone book with tabs; a profiler with equal
inline/extracted bars, "the JIT inlines small methods", "measure first"; closing contrast line.

## Scene 11: Recap — `S11Recap`
`s11_a`–`s11_c`. Rows Spot / Fix; final card: contents page, "Small methods read like a table of contents." and
"Name the intent."

---

## Technical Notes
- Shared helpers from `components.py` (`tok`, `tok_box`, `tok_underline`, `show_lines`, `morph`, `chip`, `card`,
  `arrow`, `strike`, `check`, `UMLClass`, `CodeBlock`); lesson-only helpers in `video.py`: `bracket`, `scroller`,
  `book`, `toc_card`, `checklist`, `row_alpha`, `section_boxes`, `nest_outline`.
- The scroller positions its frame first, then the bars (the bars' bounding box includes hidden ones).
