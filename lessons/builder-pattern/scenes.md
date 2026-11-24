# Builder Pattern: Order Step by Step, Bake Once

## Overview
- **Topic**: the Builder pattern in Java: why long constructors and setters fail, separating step-by-step
  construction from an immutable product, the fluent (Bloch) builder with validation in `build()`, the GoF
  Director/Builder structure, the JDK's `HttpRequest` builder, Builder vs Factory / Abstract Factory, when not to use it.
- **Hook**: `new Pizza(30, "thin", true, false, true, true, true)`. Does this pizza have olives? Swap two booleans
  and it still compiles: wrong pizza, no error.
- **Target Audience**: intermediate developers who know Java classes, constructors, `final`, overloading; not
  formal patterns.
- **Estimated Length**: ~9 minutes (9 scenes, 48 clips)
- **Key Insight**: separate the **construction** (a mutable order slip that collects choices step by step) from the
  **product** (complete, validated once in `build()`, immutable). "Order step by step. Bake once."

## Narrative Arc
A puzzling constructor call (which boolean is which?) opens the lesson. We try the two obvious fixes fairly:
telescoping overloads (still positional) and JavaBeans setters (readable, but half built, mutable, unvalidated).
The pizza counter's **order slip** gives the insight, which becomes the fluent builder in code: private
constructor, nested builder, `return this`, validation in `build()`. We then contrast it with the original GoF
Director/Builder, meet a builder readers already use (`HttpRequest`), separate it from the factories, and finish
with when not to use it and the recap.

**Narrative pattern used**: Puzzle → naive fix 1 → naive fix 2 → analogy + insight → build it → anatomy/variant →
real example → comparison → when not → recap.

**Recurring motif**: the **order slip** (amber paper, the builder, still changing) and the **pizza with a lock**
(green, the finished immutable product). `build()` is always a yellow chip between them.

---

## Scene 1: Thirty, thin, true, false… (Hook): `S1Hook`
**Duration**: ~45 s · **Narration**: `s1_a`–`s1_d` · **Outline**: L1
### Visual Elements
- `CODE_HOOK` (size 21) at the top; yellow boxes on the five booleans; `?` marks above them.
- `PizzaArt` (dashed outline first, then cheese + mushrooms + olives + GF badge).
- Argument names (cheese, pepperoni, mushrooms, olives, gluten-free) under the booleans, staggered in two rows.
- `CODE_SWAPPED`: the `false` and second `true` arc-swap places; "✓ still compiles"; mushrooms vanish, pepperoni
  appears; red "wrong pizza".
- Chips (pizzas, HTTP requests, database connections, reports) → title card "Builder Pattern" + catchphrase.
### Technical Notes
- Swap: glyph groups of the two tokens move with `path_arc`; the rest of the line `ReplacementTransform`s into
  `CODE_SWAPPED` (glyph counts match).
- Toppings are pre-built and toggled by opacity (no new mobjects mid-scene).

## Scene 2: Telescoping constructors: `S2Telescoping`
**Duration**: ~45 s · **Narration**: `s2_a`–`s2_d` · **Outline**: L2
### Visual Elements
- `CODE_TELESCOPE` (size 17); curved yellow `this(...)` arrows in the left margin from each body to the next
  constructor; the passed defaults boxed.
- A three-segment telescope bar growing left to right + label "telescoping constructor".
- `CODE_MUSHROOMS` at the bottom: `true` (mushrooms) green, `true, false` red "forced to pass these first".
- Chip "7 options → 6 constructors"; red underline "a row of look-alike booleans".

## Scene 3: JavaBeans setters: `S3Setters`
**Duration**: ~60 s · **Narration**: `s3_a`–`s3_e` · **Outline**: L3
### Visual Elements
- `CODE_SETTERS` (left) line by line while the pizza builds up on the right (outline → full size → dough/sauce/
  cheese → mushrooms → olives → GF).
- `CODE_SETTERS_BUG` (size 16, left): lines 0–1 amber + dashed "half built" pizza; line 2 red "no crust yet!".
- A shared "menu.featured" pizza with three users (menu, orders, kitchen) pointing at it; a pepperoni drops in.
- "size allowed? / combination possible?" and a setter-call timeline with "“complete” here? ✗".
- Two cards: Telescoping constructors ✗ / JavaBeans setters ✗.

## Scene 4: The order slip (key insight): `S4OrderSlip`
**Duration**: ~65 s · **Narration**: `s4_a`–`s4_f` · **Outline**: L4
### Visual Elements
- A counter line; the booleans string crossed out; a half-made pizza crossed out.
- `OrderSlip` (paper, amber border): rows written one by one; "olives" struck and rewritten ("may still change").
- "That's it!" bubble; the slip is ticked, slides into an `oven` (glow), a pizza comes out with a green lock.
- Diagram: Builder (amber) → `build()` (yellow) → Product (green, lock); "The order slip is the builder."
- `CODE_CLIENT` (size 26) typed next to a slip filling in the same order; catchphrase.

## Scene 5: Building it: `S5BuildIt`
**Duration**: ~80 s · **Narration**: `s5_a`–`s5_g` · **Outline**: L5
### Visual Elements
- `CODE_PRODUCT` (size 15, left): `final` boxed green, `private Pizza(Builder b)` boxed yellow, the copy lines
  amber, "getters only" green; right column notes + a locked pizza.
- `CODE_STEPS` (size 15): `static class Builder` boxed, constructor = required parts (green), `cheese = true`
  default, method names amber, the `return this;` column yellow.
- `CODE_CLIENT` with a `mini_slip` token hopping line to line ("the same builder") → "fluent style".
- `CODE_BUILD` (size 17, top): both checks boxed; a "60 cm" order fails (red `IllegalStateException` chip,
  "no broken pizza ever exists"); a "30 cm" order passes (checks turn green) → return line → locked pizza.

## Scene 6: GoF Director vs fluent builder: `S6GoF`
**Duration**: ~65 s · **Narration**: `s6_a`–`s6_e` · **Outline**: L6
### Visual Elements
- Two role boxes: Fluent builder (Bloch, *Effective Java*) and GoF builder (Gang of Four, 1994).
- UML: `PizzaBuilder` «interface» with three steps; `Kitchen` (purple Director) with a has-a arrow.
- `CODE_GOF` (size 16, left) with the Director lines boxed; the recipe steps appear on the right one by one.
- `CODE_GOF_USE` (size 16, bottom left); recipe → `PizzaMaker` → pizza, recipe → `MenuCard` → menu text;
  "same recipe, different products".
- Two cards: GoF (one process → different products) vs fluent (one object, many options); fluent highlighted.

## Scene 7: HttpRequest: `S7HttpRequest`
**Duration**: ~60 s · **Narration**: `s7_a`–`s7_f` · **Outline**: L7
### Visual Elements
- Chip "java.net.http · Java 11"; `CODE_HTTP` (size 16, left); a `RequestCard` (right) whose rows fill in as each
  step lights up.
- `.uri(...)` struck → `.build()` boxed → red `IllegalStateException` "instead of a request to nowhere".
- Restored and sealed: card turns green with a lock; three thread chips point at it; "send it again and again".
- `CODE_HTTP_TEMPLATE` (top): a base card (amber) is `copy()`'d into "orders" and "stock" cards (green).
- Chips: `StringBuilder`, `Stream.builder()`, `Locale.Builder`, `@Builder (Lombok)`.

## Scene 8: Builder vs factories: `S8VsFactory`
**Duration**: ~40 s · **Narration**: `s8_a`–`s8_e` · **Outline**: L8
### Visual Elements
- `CODE_VS` (size 16, top), dimmed; each part un-dims and gets a colored box as its card appears:
  Which kind? (Factory, cyan) · Which family? (Abstract Factory, purple) · How? (Builder, amber).
- Catchphrase "A factory picks the kind. A builder assembles the parts."

## Scene 9: When not to use it + recap: `S9Recap`
**Duration**: ~60 s · **Narration**: `s9_a`–`s9_f` · **Outline**: L9, L10
### Visual Elements
- "When to skip it": role box "2–3 parameters, all required"; `CODE_RECORD` with the extra constructor boxed.
- Misconception title + three checks (final fields, no setters, its own copies of lists).
- "Reach for a builder when…" three checks.
- Recap chain: red chips (long constructors, setters) → order slip → `build()` → locked pizza.
- Final card: pizza + "Order step by step. Bake once."

---

## Transitions & Flow
Every scene ends with `clear_all()`; inside scenes `wipe()` clears between beats (fades and removes every family
member, so no ghost glyphs). The slip/pizza pair recurs in S4, S5, S9.

## Color Palette
- Builder / slip / still changing: amber `#F4B400`
- Product / immutable / lock: green `#83C167`
- `build()`, validation, emphasis: yellow `#FFE14D`
- Failures: coral `#FC6255` · Director: purple `#9A72AC` · Factories: cyan `#58C4DD` · MenuCard: blue `#9CC3FF`
- Background: slate `#2A2F37` (shared theme)

## Implementation Order
Helpers (`PizzaArt`, `OrderSlip`, `oven`, `lock`, `RequestCard`, `mini_slip`) first, then scenes in order.
