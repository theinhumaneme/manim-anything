# Dynamic Dispatch: The Compiler Reads the Label, the Runtime Opens the Box

## Overview
- **Topic**: Dynamic dispatch (late binding / virtual method calls) in Java: static vs dynamic type, how the JVM
  picks the method (vtables), what is *not* dispatched, overloading vs overriding, single vs double dispatch.
- **Hook**: `for (Instrument i : band) i.play();` One line, compiled into **one** instruction, yet it strums, booms
  and plinks. Who decides which `play()` runs, and when?
- **Target Audience**: intermediate developers. They know Java, classes, inheritance and `@Override`, but have never
  thought about *how* a call finds its method.
- **Estimated Length**: ~10 minutes (9 scenes)
- **Key Insight**: every reference has two types. The **label** (static type) is all the compiler sees: it decides
  *what you may call* and fixes the **slot**. The **contents** (dynamic type) exist only at run time: the object's
  class decides the **table**, and therefore *what actually runs*. Everything else (fields, statics, overloads) is
  read off the label.

## Narrative Arc
A band plays through one line of code; the puzzle is who picks the method. A shipping-box analogy separates the label
(static type) from the contents (dynamic type). The `instanceof` chain shows what life without dispatch looks like
and why it rots; flipping it ("tell, don't ask") gives dispatch. We then open the JVM: method tables and slots. The
payoff is old code calling new code (a new `Violin`, the JDK's `println` calling your `toString`). Two traps follow
(fields/statics and overloading), each explained by the same label/contents rule, ending at double dispatch. We close
with when to prefer a sealed `switch`, the "virtual calls are slow" myth, and a recap chain.

**Narrative pattern used**: Mystery → Analogy → Wrong way → Insight → Mechanism → Payoff → Traps → Recap.

**Recurring motif**: the **box**: light-blue label (compile time) on the outside, green-outlined instrument (run time)
inside. Every trap is explained by asking "label or contents?".

---

## Scene 1: One Line, Three Behaviors (Hook) — `S1Hook`
**Duration**: ~45 s · **Narration**: `s1_a`–`s1_d`
**Purpose**: make the viewer feel the puzzle: one call site, three methods.

### Visual Elements
- Three instrument icons (`InstrumentIcon`: guitar amber, drum coral, piano cyan) in a row at the top.
- `CODE_BAND` code block (center-left) and a small **console** panel (right) for printed output.
- Yellow line highlight on `i.play();`, a yellow cursor dot under the current icon.

### Content
1. Icons pop in one by one; the code types in (`AddTextLetterByLetter` feel via line-by-line `FadeIn`).
2. The loop runs three times: the cursor moves to icon *k*, the `i.play();` line flashes, the icon pulses
   (`Indicate` on the whole icon group) and the console prints `strum!` / `boom!` / `plink!` in that icon's color.
3. Everything except `i.play();` dims. A brace under it: "one call site → one instruction". Three arrows fan out from
   it to `Guitar.play` / `Drum.play` / `Piano.play`.
4. Question: "Who decides which `play()` runs?" → title card **Dynamic Dispatch** with subtitle
   "The compiler reads the label. The runtime opens the box."

### Narration Notes
Curious, playful. Pause on the three arrows before the question.

### Technical Notes
- `Indicate(VGroup(icon))`, never on a background shape (LEARNINGS).
- The console is a `Console` helper: panel + `add_line(text, color)` returning an animation.

---

## Scene 2: The Label and the Contents — `S2Label`
**Duration**: ~80 s · **Narration**: `s2_a`–`s2_f`
**Purpose**: static type vs dynamic type, via the shipping box.

### Visual Elements
- `CODE_LABEL` line 1 large at top; underlines: `Instrument` (light blue), `new Guitar()` (green).
- `ShippingBox`: kraft-colored box, lid, light-blue label sticker "Instrument"; guitar icon inside (hidden behind the
  front until opened).
- Two cards: **Static type**: "declared type of the variable · known at compile time · the label" (light blue);
  **Dynamic type**: "class of the actual object · known at run time · the contents" (green).
- A compiler badge (light-blue "javac" chip with a magnifier ring) and a runtime badge (green "JVM" chip).

### Content
1. Line 1 appears; the two types get underlined in their colors.
2. The box slides in under the code; the label text morphs from the code's `Instrument`; the guitar icon morphs from
   `new Guitar()` and drops into the box.
3. The two cards appear left/right of the box.
4. Lines 2–3 of `CODE_LABEL` appear. The compiler badge moves to the label: `play()` → green check next to line 2.
   `strum()` → red cross + red underline on line 3, the guitar inside wiggles ("could strum, doesn't matter").
5. The runtime badge opens the lid (`Rotate` lid about its hinge), the guitar rises, `Guitar.play` runs; console
   prints `strum!`.
6. Catchphrase card at the bottom: "The compiler reads the **label**. The runtime opens the **box**."

### Narration Notes
Slow down on the two definitions. "Static" = written in the source; "dynamic" = only exists when the program runs.

### Technical Notes
- Lid: a `Polygon` rotated with `Rotate(lid, angle=…, about_point=hinge)` (single animation, no undo chains).
- Keep the box as a reusable builder: it returns in Scenes 6–9.

---

## Scene 3: The Obvious Way: Ask What It Is — `S3Instanceof`
**Duration**: ~60 s · **Narration**: `s3_a`–`s3_e`
**Purpose**: show manual dispatch and why it doesn't scale.

### Visual Elements
- `CODE_NAIVE` → `CODE_NAIVE_V2` (adds the Violin branch, flashed red via `morph_code`).
- A band-leader stick figure with a speech bubble "What do you play?" pointing at each icon in turn.
- Fan-out: `new Violin` box on the left; four method cards `perform()`, `tuneAll()`, `price()`, `pack()`; each gets a
  red `+ instanceof Violin` tag; one tag is missing → a grey violin with "silently does nothing".

### Content
1. Code appears; each branch highlights in its instrument's color as the leader asks the matching icon.
2. A violin icon (purple) arrives; the chain grows a branch (red flash).
3. Code shrinks to the left; fan-out appears; red tags drop in one by one; the fourth tag fails to appear and the
   violin goes grey.
4. Caption: "Asking *what are you?* spreads one type's knowledge across every method."

### Technical Notes
- Use `morph_code(old, new, mapping)` from `components.py`; clean up with `self.remove(old, old.bg, old.text, *old.lines)`.

---

## Scene 4: Tell, Don't Ask — `S4TellDontAsk`
**Duration**: ~45 s · **Narration**: `s4_a`–`s4_d`
**Purpose**: the flip: each class brings its own `play()`.

### Visual Elements
- `CODE_NAIVE` (left) and four class cards built from `CODE_CLASSES` (right: `Guitar`, `Drum`, `Piano` code blocks).
- `perform()` body morphing into `i.play();`.
- Definition card.

### Content
1. Each branch body (`g.strum()`, `d.hit()`, `p.press()`) copies and flies to its class card, where it lands as the
   `play()` line (amber/coral/cyan flash).
2. The `if`/`else if` chain collapses into one line: `void perform(Instrument i) { i.play(); }`.
3. The band leader now just counts "1 2 3 4" (small text pops); all three icons pulse together.
4. Definition card: "**Dynamic dispatch**: the method that runs is chosen by the **object's class**, not by the
   variable's type."

---

## Scene 5: Under the Hood: One Table per Class — `S5MethodTables`
**Duration**: ~105 s · **Narration**: `s5_a`–`s5_g`
**Purpose**: vtables: the compiler fixes the slot, the object picks the table.

### Visual Elements
- `CODE_BYTECODE` panel (text, top-left).
- Four `MethodTable`s (header = class name in its color; rows `0 tune → …`, `1 play → …`).
- Left: a stack frame with variable `i`; middle: heap objects (`HeapObject` with a header cell "class ●").
- Arrows: variable → object → table; yellow highlight on slot 1; final arrow to a code chip `Guitar.play`.

### Content
1. Bytecode panel appears; `Instrument.play` underlined in light blue: "named from the label".
2. `Instrument` table builds: slot 0 `tune → Instrument.tune`, slot 1 `play → (abstract)`.
3. `Guitar` table: copy of Instrument's table slides right, slot 1 is overwritten (amber flash) with `Guitar.play`;
   slot 0 stays (dim "inherited"). `Drum` same (coral). `Piano`: both slots overwritten (cyan).
4. Stack + heap appear: `i` → Guitar object → Guitar table; yellow ring walks: object header → table → slot 1 →
   `Guitar.play`. Each hop is labeled 1–4 ("follow i", "follow class pointer", "take slot 1", "jump").
5. Fast replay for the Drum and Piano objects (same slot lights in each table).
6. Split card: **compiler** (light blue): "picks the slot (from the label)" · **object** (green): "picks the table (from
   its class)".

### Technical Notes
- Real JVM tables start with `Object`'s methods (`toString`, `equals`, …); the video shows only our two slots
  (article mentions the rest, and `invokeinterface` / itables).
- Moving the ring: `ring.animate.move_to(...)` one hop per `play`, not a chained `Succession` of undoing animations.

---

## Scene 6: Old Code Calls New Code — `S6OldCallsNew`
**Duration**: ~65 s · **Narration**: `s6_a`–`s6_e`
**Purpose**: the realistic payoff: extend without editing callers.

### Visual Elements
- `CODE_VIOLIN`, then `CODE_BAND` with a "last compiled: last year" lock badge.
- Four icons + console (`vibrato!` appears in purple).
- `CODE_TOSTRING`, then a vertical call chain: `PrintStream.println(Object x)` → `String.valueOf(x)` →
  `x.toString()` → `Guitar.toString` (JDK frames grey with a "java.base" tag, the last frame amber with "your code").

### Content
1. Violin class appears; violin icon joins the band row.
2. The old loop (locked) runs four times; the fourth print is `vibrato!`.
3. `CODE_TOSTRING`; console prints `Guitar`.
4. The call chain builds top-down; the last hop flashes yellow (dispatch).
5. Caption: "Add new types. Old callers don't change."

---

## Scene 7: What Is *Not* Dispatched — `S7NotDispatched`
**Duration**: ~60 s · **Narration**: `s7_a`–`s7_e`
**Purpose**: fields and static methods follow the label.

### Visual Elements
- `CODE_NOT_DISPATCHED` (left) with output comments hidden at first.
- The box (label `Instrument`, contents guitar) on the right; two arrows from `i.name` and `i.family()` stopping at the
  label (light blue) instead of the contents.
- Two-column card: **Opens the box (run time)**: overridable instance methods. **Reads the label (compile time)**:
  fields · static methods · private methods · constructors · `super.m()` calls.

### Content
1. Code appears; the two `name` fields and two `family()` methods pair-highlight.
2. Viewer prediction: thought bubbles "guitar?" "strings?" over the output lines.
3. Comments appear: `// instrument`, `// generic` (light blue); arrows stop at the label.
4. Two-column card; final caption "Fields **hide**, they don't override. Want it to vary? Make it a method."

---

## Scene 8: Overloading vs Overriding — `S8Overloading`
**Duration**: ~95 s · **Narration**: `s8_a`–`s8_g`
**Purpose**: single dispatch; double dispatch as the fix.

### Visual Elements
- `CODE_OVERLOAD` (top) with the call's output comment hidden.
- Two-lane pipeline: **compile time** lane (light blue): "pick the signature from the arguments' labels" →
  `check(Instrument)`; **run time** lane (green): "pick the implementation from the receiver" → `Tuner.check`.
- `CODE_DOUBLE` with two hop arrows: hop 1 (green) `i.accept(...)` → `Guitar.accept`; hop 2 (light blue)
  `t.check(this)` → `check(Guitar)`, with a tiny box whose label reads `Guitar` next to `this`.

### Content
1. Code; question "Which one runs?" with two candidate chips.
2. Reveal `// generic check`; the argument `i` gets the box label `Instrument`; the compiler badge picks the overload.
3. Pipeline lanes animate left → right; caption: "Overriding: receiver, run time. Overloading: arguments, compile time."
   Word: **single dispatch**.
4. `CODE_DOUBLE` replaces the pipeline; hop 1, hop 2 animate; output `// guitar check`; label "double dispatch → the
   Visitor pattern".
5. Catchphrase: "The **receiver** is dynamic; the **arguments** are static."

---

## Scene 9: When to Lean on It + Recap — `S9Recap`
**Duration**: ~70 s · **Narration**: `s9_a`–`s9_e`
**Purpose**: trade-off (types vs operations), performance myth, recap chain.

### Visual Elements
- Two panels: **New types keep arriving** → override (`class Violin extends Instrument`), green;
  **New operations keep arriving, types fixed** → `CODE_SEALED`, light blue.
- JIT note: call site `i.play()` with a counter "seen: Guitar ×10,000" → arrow straight to `Guitar.play`
  ("table skipped, inlined").
- Recap chain (left → right, wraps to 2 rows): `Instrument i = new Guitar()` → label: compiler checks → contents:
  runtime → class table → slot 1 → `Guitar.play`.
- Final card: band icons + catchphrase.

### Content
1. Panel 1 with a violin joining; panel 2 with the sealed switch; "the compiler checks every case".
2. JIT note.
3. Clear; recap chain builds node by node, each in its color.
4. Final card: "One line, many behaviors. The compiler reads the label. The runtime opens the box."

---

## Transitions & Flow
- The **box** appears in S2, returns in S7 (traps), S8 (argument label) and S9 (recap).
- Instrument icons and colors never change: guitar amber, drum coral, piano cyan, violin purple.
- Compile time is always light blue, run time always green; the dispatch hop is always the yellow flash.
- Each scene ends with `clear_all()`; S1, S4, S9 end on a centered card.

## Color Palette
- Background: flat navy `#0E1A2B` + drafting grid (blueprint theme, `components.py`)
- Guitar `#F4B400` · Drum `#FF6F61` · Piano `#58C4DD` · Violin `#9A72AC` · Instrument/base `#8FA3BF`
- Compile time / label / static type: `#9CC3FF` · Run time / contents / dynamic type: `#83C167`
- Dispatch hop / emphasis: `#FFE14D` · Errors: `#FC6255`

## Code Content
All snippets are in `outline.md` (single source of truth): `CODE_BAND`, `CODE_CLASSES`, `CODE_LABEL`, `CODE_NAIVE`,
`CODE_NAIVE_V2`, `CODE_BYTECODE`, `CODE_VIOLIN`, `CODE_TOSTRING`, `CODE_NOT_DISPATCHED`, `CODE_OVERLOAD`,
`CODE_DOUBLE`, `CODE_SEALED`.

## Implementation Order
1. Helpers in `video.py`: `InstrumentIcon`, `ShippingBox`, `Console`, `MethodTable`, `HeapObject`, badges.
2. S1, S2 (establish the motif) → S5 (most complex) → S3, S4 → S6–S9.
3. Iterate at 480p with contact sheets; `VOICE_DEBUG=1` for sync.
