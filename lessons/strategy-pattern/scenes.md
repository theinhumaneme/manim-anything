# Strategy Pattern: Keep the What, Swap the How

## Overview
- **Topic**: the Strategy pattern in Java: one context, interchangeable algorithms behind one interface, chosen and
  swapped by the client; why a `switch` on an algorithm type rots; lambdas and `Comparator` as strategies; a payment
  checkout; Strategy vs State; when to use it.
- **Hook**: home → airport. Fastest (highway, toll, 25 min), avoid tolls (34 min), walking. Same question, three
  algorithms, and *you* pick.
- **Target Audience**: intermediate developers who know Java interfaces and `switch`; not formal patterns.
- **Estimated Length**: ~8.5 minutes (9 scenes, 46 clips)
- **Key Insight**: the context keeps the *what* (plan a route); each algorithm becomes a class (or lambda) behind one
  interface that supplies the *how*; the client chooses it from outside. "Keep the what. Swap the how."

## Narrative Arc
A map with three routes poses the puzzle. The honest first version (a `Mode` enum + `switch`) works, then a cycling
request shows every switch and helper that must change. A drill with interchangeable bits gives the insight; the
switch's branches become classes behind `RouteStrategy`. We build the context and client (swapping at run time),
add `Cycling` without touching `Navigator`, cover design choices, shrink strategies to lambdas (and spot
`Comparator`), apply it to checkout payments, contrast it with State using the State lesson's catchphrase, and close
with when to use it and the recap.

**Narrative pattern used**: Puzzle → naive → why it breaks → analogy + insight → build → modern Java → real example →
commonly confused pattern → when / when not → recap.

**Recurring motif**: the **yellow dashed socket** (the strategy interface) that every strategy cartridge, bit, lambda
or payment card fits; the **map** whose route redraws when the strategy is swapped.

---

## Scene 1: One trip, three routes (Hook): `S1Hook`
**Duration**: ~40 s · **Narration**: `s1_a`–`s1_d` · **Outline**: L1
- `MapView` (panel, street grid, home and airport pins); routes draw in their colors with time chips (25 min with a `$`
  toll, 34 min, 2 h 10); a mode picker (three chips) and a finger tapping "avoid tolls" (other routes dim by stroke
  opacity, not `set_opacity`, which would fill the paths); title card "Strategy Pattern" + catchphrase.

## Scene 2: The switch on the mode: `S2Switch`
**Duration**: ~40 s · **Narration**: `s2_a`–`s2_d` · **Outline**: L2
- `CODE_NAIVE` (size 16, left): `enum Mode` and `Mode mode` boxed; the `switch` line coral; each case and its helper
  boxed in the strategy's color. Right: a `Navigator` box swelling as three bars (40/35/30 lines) grow inside it;
  "✓ it works" then "knows every algorithm".

## Scene 3: Why it breaks: `S3Ripple`
**Duration**: ~50 s · **Narration**: `s3_a`–`s3_e` · **Outline**: L3
- "+ CYCLING" chip and a small map with the purple cycling route; fan-out arrows to `enum Mode`, `route() switch`,
  `new private helper`, `NavigatorTest` (turn coral).
- `CODE_NAIVE_ETA` (size 19): the `CYCLING` line purple, then struck out → `IllegalArgumentException: mode: CYCLING`,
  "at run time, in front of a user".
- Two cards (can't test it alone / can't extend from outside); caption.

## Scene 4: The key insight: `S4Insight`
**Duration**: ~65 s · **Narration**: `s4_a`, `s4_b`, `s4_c`, `s4_d`, `s4_f`, `s4_e` (in that order) · **Outline**: L4
- A drill (yellow chuck) and material chips; three colored bits drop in and out of the chuck.
- `CODE_INTERFACE` (size 26), `plan(...)` boxed; it shrinks to the top while `CODE_STRATEGIES` (size 15) builds class
  by class, `implements RouteStrategy` boxed yellow; "each one fits the same socket".
- Three cartridges with ✗ between them: "they don't know each other, or the navigator".
- Navigator (the what) → socket; an AvoidTolls cartridge (the how) plugs in; catchphrase.

## Scene 5: Building it: `S5Build`
**Duration**: ~90 s · **Narration**: `s5_a`–`s5_h` · **Outline**: L5
- `CODE_CONTEXT` (size 19): field, constructor, setter, delegating line boxed in turn.
- `CODE_CLIENT` (size 14, left) + map (right): Fastest draws, then the swap dims it and draws AvoidTolls;
  "✓ Navigator unchanged".
- UML: Client → Navigator ◇→ RouteStrategy «interface» ← Fastest / AvoidTolls / Walking; Cycling joins with
  `CODE_CYCLING`, a flash, "unchanged" under Navigator, and a "test" chip under every strategy.
- Design choice 1 (what the strategy sees) and 2 (set once vs `setStrategy`, three navigators sharing one stateless
  `Fastest`).

## Scene 6: Lambdas: `S6Lambdas`
**Duration**: ~55 s · **Narration**: `s6_a`–`s6_e` · **Outline**: L6
- `CODE_LAMBDA` (size 17): the single method and `@FunctionalInterface` boxed; the lambda (pink) boxed; a Fastest
  cartridge turns into a lambda chip that plugs into the socket; `Planners::scenic` boxed.
- `CODE_COMPARATOR` (size 16) + four order cards that re-sort by total, then newest first.
- Card "Keep a class when the strategy has… its own state · several methods · a name for logs and settings".

## Scene 7: Payment: `S7Payment`
**Duration**: ~50 s · **Narration**: `s7_a`–`s7_e` · **Outline**: L7
- A checkout panel (total €42.00, Card / Gift card buttons).
- `CODE_PAYMENT` (size 15) + two payment cards carrying data (•••• 4242, balance €20).
- `CODE_CHECKOUT` (size 15): `method.pay(...)` boxed; a CardPayment card plugs into the Checkout's `PaymentMethod`
  socket → Receipt, "never asks which"; the `switch` boxed "the one choice, at the edge" + "runs once".
- Misconception ✗ "Strategy removes every if and switch" → ✓ "It moves the choice to one place…".

## Scene 8: Strategy vs State: `S8VsState`
**Duration**: ~45 s · **Narration**: `s8_a`–`s8_e` · **Outline**: L8
- Two identical skeleton UMLs (Navigator / RouteStrategy / Fastest, AvoidTolls, Walking vs VendingMachine / State /
  NoCoinState, HasCoinState, SoldOutState in the State lesson's colors); "same shape".
- Left: a client arrow picks AvoidTolls ("chosen from outside, stays put"). Right: a ring hops NoCoin → HasCoin →
  SoldOut along curved arrows ("changes itself, from inside").
- GPS map ("you choose avoid tolls: strategy") vs `TrafficLight` cycling ("changes on its own: state");
  catchphrase "Strategy is chosen. State is lived."

## Scene 9: When to use it + recap: `S9Recap`
**Duration**: ~55 s · **Narration**: `s9_a`–`s9_d` · **Outline**: L9
- "Use it when…" three checks; "Skip it when…" two boxes (plain `if`; lambda instead of a hierarchy).
- Recap column: switch (mode) ✗ → one interface → one class (or lambda) per algorithm → client chooses · context
  delegates → new algorithm = new class.
- Final card: drill with a bit + "Keep the what. Swap the how."

---

## Color Palette
- Fastest amber `#F4B400` · AvoidTolls cyan `#58C4DD` · Walking green `#83C167` · Cycling purple `#9A72AC`
- Strategy interface / socket yellow `#FFE14D` · Context blue `#9CC3FF` · Lambdas pink `#F28FAD` · bugs coral `#FC6255`
- State side (S8): the State lesson's NoCoin cyan, HasCoin green, SoldOut coral
- Background: slate `#2A2F37` (shared theme)

## Technical Notes
- `MapView(s, center=…)` builds everything in place: the routes and time chips are drawn later and are not part of
  the group, so the map must never be moved after construction.
- Dim routes with `set_stroke(opacity=…)`; `set_opacity` would fill the open paths.
- `wipe()` fades every top-level mobject and clears the scene (no ghost glyphs from code blocks).
