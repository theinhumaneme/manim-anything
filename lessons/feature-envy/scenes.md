# Feature Envy: Put Behavior Next to the Data It Uses

## Overview
- **Topic**: the Feature Envy code smell in Java: what it looks like, why it hurts, how to spot it, Move Method and
  Extract-then-Move, the Law of Demeter / Tell-Don't-Ask connection, the smells it's confused with, and when it's fine.
- **Hook**: `order.getCustomer().getAddress().getZip()`. Three hops from home. Whose code is this, really?
- **Target Audience**: intermediate developers who know OOP but not the refactoring catalog.
- **Estimated Length**: ~8.5 minutes (10 scenes, 46 clips)
- **Key Insight**: a method belongs with the data it uses. Count who a method talks to; if it's mostly another class,
  move it there (or extract the envious part first, then move it).

## Narrative Arc
A familiar getter chain opens the puzzle; the neighbor's-kitchen analogy names the feeling. We count references in a
realistic `ShippingService`, show how one change to `Address` breaks every envious method, and give four tests (plus
Demeter). The insight (tell, don't ask) leads to Move Method, then Extract-then-Move for a partly envious method. A
library late-fee example repeats the move and shortens a chain. We separate envy from Message Chains and Inappropriate
Intimacy, list the legitimate exceptions, and recap.

**Narrative pattern**: Hook → Definition by counting → Cost → Heuristics → Insight → Fix → Fix variant → Second
example → Confusions → Exceptions → Recap.

**Recurring motif**: the two houses (ShippingService / Address with a fridge). One color per class everywhere.

---

## Scene 1: Three Hops from Home (Hook) — `S1Hook`
**Duration**: ~45 s · **Narration**: `s1_a`–`s1_d`
- `CODE_CHAIN` at the top; tokens light up in the color of the class they talk to.
- Hop row: `order` (amber) → `customer` (purple) → `address` (cyan) → `zip` (yellow), arrows labeled hop 1–3, brace
  "three hops away from home".
- A `ShippingService` chip below-left ("the code lives here"), a dashed coral frame around the hops ("the data lives
  here").
- Two houses: a stick figure makes three trips to the neighbor's fridge, carrying one ingredient each time.
- Title card **Feature Envy** / "Put behavior next to the data it uses."

## Scene 2: Who Does It Talk To? — `S2Counting`
**Duration**: ~60 s · **Narration**: `s2_a`–`s2_e`
- `CODE_ENVY` (size 15) on the left; a bar chart on the right, one row per class.
- `isRemote()`: token boxes colored by receiver class; bars own 0, Order 1, Customer 1, Address 2; the own row's "0"
  flashes coral.
- `cost()`: bars morph to own 2, Order 1, Item 2; loop lines get a coral box.
- Definition card bottom-right.

## Scene 3: Why It Hurts — `S3WhyItHurts`
**Duration**: ~65 s · **Narration**: `s3_a`–`s3_e`
- `CODE_SCATTERED` on the left, `Address` UML on the right; an arrow from each snippet to the `zip` field.
- Banner "International: zip becomes postalCode"; the field morphs; each `getZip()` boxed red with a cross.
- Cost chips: coupling · copied rules · bugs. Then a chip "Shotgun Surgery: the next lesson".

## Scene 4: How to Spot It — `S4Spotting`
**Duration**: ~75 s · **Narration**: `s4_a`–`s4_f`
- Numbered checklist on the left; the `isRemote()` excerpt on the right with per-test highlights
  (getters / the chain / "could be static" / "getZip() in 3 places").
- Law of Demeter: method in the center, green ring of friends (this, parameters, fields, new objects), grey
  "friend of a friend" chips with crosses.

## Scene 5: Tell, Don't Ask — `S5MoveMethod`
**Duration**: ~70 s · **Narration**: `s5_a`–`s5_e`
- Two houses; ask round trips ("country?" / "US", "zip?" / "99501") crossed out, replaced by "isRemote()?" / "true".
- Catchphrase: "Put behavior next to the data it uses." + "Tell, don't ask."
- `isRemote()` excerpt flies into `CODE_ADDRESS`; `country`, `zip` light up green; chip "no getters · no parameter";
  the call-site excerpt from `CODE_COST_V1` with `a.isRemote()` boxed.

## Scene 6: Extract, Then Move — `S6ExtractMove`
**Duration**: ~60 s · **Narration**: `s6_a`–`s6_e`
- `CODE_COST_V1`: `baseRate` boxed blue ("stays"), loop boxed coral ("envies Order & Item").
- Step 1 chip; morph to `CODE_COST_EXTRACTED`. Step 2 chip; `totalWeight` lines fly into `CODE_ORDER` (amber frame)
  while `cost()` morphs into `CODE_COST_AFTER`. Caption "Extract first, then move."

## Scene 7: The Library Late Fee — `S7Library`
**Duration**: ~55 s · **Narration**: `s7_a`–`s7_e`
- `CODE_LOAN_BEFORE`; token boxes by receiver; count chips (Loan ×3, Book ×2, Category ×1, own class 0).
- Morph into `CODE_LOAN`; `CODE_BOOK` below; chain Loan → Book → Category on the right.
- Crossed-out `LateFeeCalculator` chip and the caller chip `loan.lateFee(today)`.

## Scene 8: Commonly Confused — `S8Confused`
**Duration**: ~60 s · **Narration**: `s8_a`–`s8_d`
- Three smell chips. Message Chains: the leftover chain excerpt with two hops, `CODE_HIDE_DELEGATE`.
- Two question cards (which class? / how far?). Inappropriate Intimacy: two classes with coral arrows into each
  other's private fields, both ways; "one-way crush" vs "two-way".

## Scene 9: When It's Acceptable — `S9Acceptable`
**Duration**: ~50 s · **Narration**: `s9_a`–`s9_d`
- Green "by design" cards (Strategy, Visitor, Mapper) + `CODE_MAPPER`.
- Layer diagram UI over Domain; "move formatting into the domain" arrow crossed out. Caption.

## Scene 10: Recap — `S10Recap`
**Duration**: ~30 s · **Narration**: `s10_a`–`s10_c`
- Rows Spot / Fix / Principle; final card with the catchphrase.

---

## Color Palette
- ShippingService / envious class: `#9CC3FF` · Order `#F4B400` · Customer `#9A72AC` · Address `#58C4DD` · Item
  `#83C167` · envy/broken `#FF6F61` · emphasis `#FFE14D` · background slate `#2A2F37` (shared theme).

## Technical Notes
- Code morphs go through `morph()` in `video.py`, which fades unmapped old lines and removes both blocks' line groups
  afterwards (no ghosts, LEARNINGS).
- Never `Indicate` a background shape; never chain undoing `.animate` steps.
- Excerpts (e.g. `isRemote()` alone) are sliced from the `CODE_*` constants at run time and dedented, so the text is
  always the same as the outline.
