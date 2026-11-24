# Refused Bequest: Inherit a Promise, Not Just Code

## Overview
- **Topic**: the Refused Bequest code smell in Java: subclasses that throw, do nothing or carry unused fields; why it
  hurts callers; the Liskov Substitution Principle (Square / Rectangle); five signals; Push Down + Extract
  Superclass; Extract Interface; Replace Inheritance with Delegation (`java.util.Stack extends Vector`); refusing
  implementation vs interface and the Template Method link; when it's acceptable.
- **Hook**: an inherited sailboat, a seasick heir, a "Do not sail" note.
- **Target Audience**: intermediate developers who know OOP but not the refactoring catalog.
- **Estimated Length**: ~8 minutes (11 scenes, 52 clips)
- **Key Insight**: inheritance is a promise to callers. If you'd refuse it, don't inherit it.

## Narrative Arc
The sailboat maps onto `ElectricCar.refuel()`. We show the three shapes of refusal, the nightly job crashing (and the
empty override lying), the `instanceof` defence, then name the principle (Liskov) with Square/Rectangle. Five
signals lead to the key question "is the is-a real?": reshape the tree (Push Down, Extract Superclass), let callers
depend on `Serviceable`, or, for `Stack`/`Vector`, delegate. We grade refusals, link Template Method, accept
harmless or documented cases, and recap.

**Narrative pattern**: Hook → Definition → Cost → Principle → Signals → Insight → Variant → Real example →
Confusion → Exceptions → Recap.

**Recurring motif**: the sailboat and its note; car icons (fuel amber, electric cyan); refusals coral; fixes green.

---

## Scene 1: The Sailboat — `S1Hook`
`s1_a`–`s1_d`. Will card; sailboat; "you get seasick"; a "DO NOT SAIL" sticky note; "expects a sailor" chips. `Car`
and `ElectricCar` UML with an inheritance arrow, members copied down, `refuel()` turns coral, "no!"; "the type still
promises". Title + agenda.

## Scene 2: What It Looks Like — `S2Looks`
`s2_a`–`s2_e`. `CODE_CAR` top, `CODE_REFUSED` below, built in steps; "is a Car… right?"; the throw boxed ("refuses
loudly"), the empty override boxed ("refuses quietly"), `fuelLevel` boxed grey ("inherited, always 0"); definition.

## Scene 3: Why It Hurts — `S3Hurts`
`s3_a`–`s3_e`. `CODE_SERVICE`; four car icons in a "nightly service" frame; ticks on the first two, a coral burst and
`UnsupportedOperationException` on the electric car; a log terminal "oil changed ✓" with "?" ("it did nothing");
`CODE_INSTANCEOF` with the guard boxed, "skip"; a grey hydrogen car and "find every check". Cost chips.

## Scene 4: Liskov — `S4Liskov`
`s4_a`–`s4_f`. LSP card + `Car → ElectricCar`; the promise sentence; "Is a square a rectangle?"; `CODE_SQUARE` and
`CODE_RESIZE`; a 5 × 4 rectangle (20, green) becomes a square whose height drags the width (4 × 4 = 16, coral);
"Geometry: is-a ✓ / Behavior: is-a ✗".

## Scene 5: How to Spot It — `S5Spotting`
`s5_a`–`s5_g`. Checklist; highlights in mini `CODE_REFUSED` / `CODE_CAR`, then `CODE_INSTANCEOF`; "reuse its code ✗"
vs "really a kind of ✓"; a "Don't use this!" note, "the smell, written down", a small sailboat.

## Scene 6: Inherit a Promise — `S6PushDown`
`s6_a`–`s6_d`. UML `Car` + `ElectricCar` (with ✗ members); the promise card and catchphrase; "Push Down Method /
Field": members flow into a new `FuelCar`; "Extract Superclass": `Car` becomes abstract with `drive()`;
`ElectricCar` gains `charge()` ("nothing to refuse"); `CODE_HIERARCHY`.

## Scene 7: Extract Interface — `S7Interface`
`s7_a`–`s7_d`. Car icons; "What kind of car are you?" → "Can you be serviced?"; `CODE_SERVICEABLE`; each car labeled
`service()` with its own job, ticks; `instanceof` struck; a hydrogen car joins, "the job doesn't change ✓"; caption.

## Scene 8: java.util.Stack — `S8Stack`
`s8_a`–`s8_e`. `Vector` and `Stack` UML; "last in, first out"; inherited list methods copy into the stack (coral);
`CODE_STACK` line by line with page cards (sneaky card at the bottom, middle card removed), "not a stack anymore";
"Stack is a Vector" struck, "Replace Inheritance with Delegation"; `CODE_DELEGATION`, `History ◆→ Deque` has-a,
push/pop/peek boxed; "If the is-a is false, use has-a."; "JDK docs: prefer Deque".

## Scene 9: Two Strengths — `S9Strengths`
`s9_a`–`s9_d`. A beam scale: "Refuses implementation" (grey, mild) vs "Refuses the interface" (coral, the real
smell), the beam tips; then a Template Method skeleton (open / process / close) with an empty and a throwing
override, "the skeleton is wrong for them".

## Scene 10: When It's Acceptable — `S10Acceptable`
`s10_a`–`s10_e`. An armchair + "Harmless" card; `void onStart() { }   // optional` + "Documented hook"; `CODE_OPTIONAL`
with `get` green and `add` amber; the question chip.

## Scene 11: Recap — `S11Recap`
`s11_a`–`s11_c`. Rows Spot / is-a real / is-a false; sailboat; "If you'd refuse it, don't inherit it." / "Inherit a
promise, not just code."

## Technical Notes
- Lesson-only helpers in `video.py`: `sailboat`, `note`, `car_icon`, `checklist`, `row_alpha`, `page_card`.
- Inheritance arrows are re-targeted with `Transform` when UML boxes change size.
