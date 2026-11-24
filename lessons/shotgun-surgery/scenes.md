# Shotgun Surgery: One Change, One Place

## Overview
- **Topic**: the Shotgun Surgery code smell in Java: one change forcing many small edits in many classes; why it
  hurts, how to spot it, consolidating with Move Method / Move Field / Inline Class into a single owner, the link to
  Feature Envy, and its mirror image Divergent Change.
- **Hook**: "Add a Platinum tier." One sentence, five files.
- **Target Audience**: intermediate developers who know OOP but not the refactoring catalog.
- **Estimated Length**: ~8.5 minutes (11 scenes, 49 clips)
- **Key Insight**: scattered copies of one rule need a single owner. Things that change together belong together.

## Narrative Arc
A tiny request turns into a shotgun blast of edits. We show the scattered GOLD rule (and recall the State lesson's
MAINTENANCE ripple), forget one spot to feel the pain, then learn four signals. Consolidating into a `Tier` enum makes
PLATINUM a one-line change; a warning about Feature Envy keeps behavior with the owner. Inline Class handles tiny
classes; a date-format example repeats the fix. Divergent Change is the mirror image (diagram). We close with
legitimate spread (layers, boundaries, rule of three) and a recap.

**Narrative pattern**: Hook → Definition → Cost → Signals → Insight → Payoff → Variant → Second example → Opposite →
Exceptions → Recap.

**Recurring motif**: the request card (yellow) and the file tiles; coral "+1 edit" marks; the green single owner.

---

## Scene 1: One Small Change, Five Files — `S1Hook`
`s1_a`–`s1_d`. Request card; five file tiles; yellow spread lines + coral "+1 edit" marks one by one; all flash
together ("shotgun"); title card; agenda chips.

## Scene 2: What It Looks Like — `S2Looks`
`s2_a`–`s2_e`. The four `CODE_SCATTERED` snippets as four framed panels (class colors); each `"GOLD"` boxed with a
plain-language label (10% off, free shipping, 3× points, badge); a recipe card copied next to each panel; Fowler quote
card; State lesson callback (four methods each gaining `+ case MAINTENANCE`).

## Scene 3: Why It Hurts — `S3Hurts`
`s3_a`–`s3_d`. PriceCalculator and LoyaltyService panels morph into the `CODE_PLATINUM_EDITS` versions; InvoicePrinter
gets a "+ PLATINUM" chip; ShippingService gets a dashed coral "forgotten" ring and the "Platinum customer pays
shipping" chip. "It's the one you forget." Cost chips.

## Scene 4: How to Spot It — `S4Spotting`
`s4_a`–`s4_f`. Numbered checklist; `CODE_GREP`; a commits × files co-change grid; three parallel `switch (tier)`
chips; a sticky-note checklist; rule-of-thumb caption.

## Scene 5: Give the Knowledge a Single Owner — `S5SingleOwner`
`s5_a`–`s5_e`. Master recipe card; values fly from the four panels into a green `Tier` box (Move Field), then methods
(Move Method); the panels morph into `CODE_CALLERS`; `CODE_TIER` in full with the "reverse of Feature Envy" note.

## Scene 6: One Change, One Place — `S6OnePlace`
`s6_a`–`s6_d`. Request card again; `CODE_TIER` header morphs into `CODE_TIER_PLATINUM` (green flash); callers grey
"unchanged"; compiler chip. `CODE_ENVY_AGAIN`: first line coral (Feature Envy chip), last line green; catchphrase.

## Scene 7: Inline Class — `S7InlineClass`
`s7_a`–`s7_d`. The three `CODE_TINY` classes as panels, `"GOLD"` boxed; "+ edit" ×3 for PLATINUM; they merge into one
green `Tier` box; "new tier = one line".

## Scene 8: The Date Format — `S8Dates`
`s8_a`–`s8_d`. `CODE_DATES_BEFORE`, patterns boxed; ISO request; patterns fly into `CODE_DATES`; caller chips
`Dates.display(...)`; the pattern inside `Dates` changes once ("one edit").

## Scene 9: Divergent Change — `S9Divergent`
`s9_a`–`s9_e`. Left: one change fans out to four classes. Right: three changes (tax, email, database) converge on
`Customer`. Fixes under each (consolidate / split). Catchphrase + SRP.

## Scene 10: When It's Acceptable — `S10Acceptable`
`s10_a`–`s10_e`. Layer stack with "+ phone" per layer ("by design"); two services with their own copy ("deliberate
duplication"); "same knowledge?" question; caption.

## Scene 11: Recap — `S11Recap`
`s11_a`–`s11_c`. Rows Spot / Fix / Opposite; final card.

---

## Color Palette
Change `#FFE14D` · edits/wounds `#FF6F61` · single owner `#83C167` · PriceCalculator `#F4B400` · ShippingService
`#58C4DD` · LoyaltyService `#9A72AC` · InvoicePrinter `#9CC3FF` · Divergent Change / Customer `#9A72AC`.

## Technical Notes
- Panels are `CodeBlock`s of the `\n\n`-separated parts of each `CODE_*` constant (same text).
- `morph()` fades unmapped old lines and removes loose line groups (no ghosts). Chips are dimmed with `chip_alpha()`
  (never `set_opacity` on filled shapes).
