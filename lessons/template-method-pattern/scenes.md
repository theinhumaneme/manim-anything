# Template Method Pattern: Fix the Skeleton, Fill in the Steps

## Overview
- **Topic**: the Template Method pattern in Java: a `final` method in an abstract base class fixes an algorithm's
  steps and order; subclasses fill in abstract steps and optional hooks; the base class calls them (the Hollywood
  Principle). Report exporters as the running example, `AbstractList` / `HttpServlet` as the JDK examples, a fighting
  `JsonExporter` as the pitfall, Strategy as the contrast.
- **Hook**: the November sales report says 41 orders as CSV and 43 as PDF: the cancelled-orders fix landed in one copy.
- **Target Audience**: intermediate developers who know abstract classes, `protected`, `final`.
- **Estimated Length**: ~9 minutes (11 scenes, 54 clips)
- **Key Insight**: the order of the steps is the thing to share; put it in one final method and leave blanks.

## Narrative Arc
Two disagreeing files → the fill-in form (fixed sections, blanks, an optional box) and three words → the honest
two-exporter version → drift as Excel and JSON copies arrive → the base class owns the skeleton, subclasses fill the
blanks, "don't call us, we'll call you" → Java code with hooks and a trace (41 = 41) → anatomy (final, abstract,
hook, protected) → `AbstractList` (write 2, inherit dozens) and `HttpServlet` → fragile base classes and a
`JsonExporter` fighting the skeleton (Refused Bequest) → vs Strategy (inheritance vs composition) → when / when not →
recap.

**Recurring motif**: the **blue skeleton column** (`ReportExporter.export()`) with blue shared steps, yellow blanks
and a dashed green hook; subclass pieces in cyan (CSV) and amber (PDF) slot in beside it.

---

## Scene 1: Same report, two answers (Hook): `S1Hook`
**Narration**: `s1_a`–`s1_d` · **Outline**: L1
- Report card → CSV and PDF file icons; "41 orders" ≠ "43 orders"; "which one is right?"; two step strips with the
  PDF's "drop cancelled" a dashed "missing" gap, "fixed in one place"; title card.

## Scene 2: The fill-in form: `S2Form`
**Narration**: `s2_a`–`s2_e` · **Outline**: L2
- A form builds section by section (blue titles, yellow blanks): "fixed order", "can't skip", "you fill in the
  blanks"; the dashed green "Anything else?" box "optional"; two filled copies (Ana, Ben) "different answers, same
  shape"; vocabulary cards: template method · steps · hooks.

## Scene 3: Two complete exporters: `S3Naive`
**Narration**: `s3_a`–`s3_d` · **Outline**: L3
- `CODE_NAIVE` (size 14) builds; matching steps boxed in the same color in both classes; "same steps, same order";
  the `removeIf` line appears green "added last month"; the PDF comment boxed coral "never got it"; "✓ easy to write…"
  and "one algorithm, written twice".

## Scene 4: Drift: `S4Drift`
**Narration**: `s4_a`–`s4_d` · **Outline**: L4
- Four exporters with step strips ("two more copies"); PDF "forgot a step", Excel "swapped two"; a "fix" chip lands on
  CSV only, "?" over the others; caption.

## Scene 5: The base class owns the skeleton: `S5Insight`
**Narration**: `s5_a`–`s5_f` · **Outline**: L5
- A grey strip becomes the skeleton column (abstract base class); "written once" brace on the shared steps; the three
  blanks pulse, "blanks: abstract"; CSV pieces slot in, then PDF pieces; arrows "we call you", "✗ never calls
  export()"; Hollywood line, then the catchphrase.

## Scene 6: Building it in Java: `S6Build`
**Narration**: `s6_a`–`s6_g` · **Outline**: L6
- `CODE_TEMPLATE` (size 14) with side labels: template method + `final`, shared steps, abstract step calls and
  declarations (yellow), hooks (green). `CODE_SUBCLASSES` (size 13): CSV's three steps, PDF's three + hook overrides.
- `CODE_CLIENT` (size 14) + skeleton column with a yellow ring stepping down; CSV and PDF files "41 orders" "=" ;
  the "drop cancelled" step ringed green "the rule lives once, for every format".

## Scene 7: Anatomy: `S7Anatomy`
**Narration**: `s7_a`–`s7_d` · **Outline**: L7
- Three-row legend (export() / writeRow(row) / wantsTotals()) with rules; "all steps: protected"; base → subclass
  arrow "we call you", dashed ✗ "you don't call us"; Hollywood line; "keep steps and hooks few".

## Scene 8: AbstractList: `S8AbstractList`
**Narration**: `s8_a`–`s8_e` · **Outline**: L8
- `CODE_ABSTRACTLIST` (size 13): `AbstractList<Integer>` boxed; `get`/`size` boxed "you write 2"; a grid of 12
  inherited method chips "you inherit dozens"; `contains(3)` line boxed, get(0) get(1) get(2) ✓; then
  `HttpServlet.service()` → `doGet()` / `doPost()`.

## Scene 9: Pitfalls: `S9Pitfalls`
**Narration**: `s9_a`–`s9_e` · **Outline**: L9
- Skeleton + three subclass boxes; one step flashes coral and the subclasses wiggle: "fragile base class".
- `CODE_FIGHT` (size 13): "needs: [ row , row , row ]"; `.append(",")` and the `setLength` line coral, "fighting the
  skeleton"; empty-override and UnsupportedOperationException chips; "code smell: Refused Bequest"; three fixes;
  caption.

## Scene 10: vs Strategy: `S10VsStrategy`
**Narration**: `s10_a`–`s10_f` · **Outline**: L10
- Left: ReportExporter (abstract) with Csv/Pdf inheritance arrows "is a · fixed when you pick the class". Right:
  ReportExporter ◇→ dashed ReportFormat slot, CsvFormat then PdfFormat plug in, "has a · swap at run time".
  `CODE_STRATEGY` (size 15) with the field and `format.` calls boxed; rule-of-thumb cards; two-line catchphrase.

## Scene 11: When + recap: `S11Recap`
**Narration**: `s11_a`–`s11_d` · **Outline**: L11
- Use-it checks, skip-it rows, recap column, skeleton + catchphrase.

---

## Color Palette
- Skeleton / base / final blue `#9CC3FF` · abstract steps yellow `#FFE14D` · hooks green `#83C167` · CsvExporter cyan
  `#58C4DD` · PdfExporter amber `#F4B400` · JsonExporter / pitfalls coral `#FC6255` · Strategy purple `#9A72AC`

## Technical Notes
- `CODE_NAIVE` and `CODE_SUBCLASSES` contain the Java escape `"\n"`; in `video.py` it is written `"\\n"` so the Python
  value is byte-identical to the outline. `dev/code_parity.py` compares source text and can't see that, so parity is
  checked with `dev/code_parity_values.py` (evaluated values).
