# Lesson outline: The State Pattern

- **Slug**: `state-pattern` · **Site section**: `patterns` · **Article**: `site/content/blog/patterns/state-pattern/index.md`
- **Video**: YouTube [`JjYCrzugiek`](https://youtu.be/JjYCrzugiek) (slate-theme master: `state-pattern_2160p60.mp4`; the earlier navy upload was `jCIoStb4b1I`; scenes in `lessons/state-pattern/video.py`, narration in `narration.py`, plan in `scenes.md`, all in this folder)
- **Audience**: intermediate developers (know Java, classes, interfaces, polymorphism)
- **Code language**: Java · **Video placement in article**: top
- **Catchphrases**: "Group code by state, not by event." · "Strategy is chosen. State is lived."

Code snippets are byte-identical in both formats. Their source of truth is `video.py`
(constants `NAIVE`, `CODE_INTERFACE`, `CODE_CONTEXT`, `CODE_HASCOIN`, and the inline `CodeBlock`s).

| # | Point | Analogy | Example | Code | Visual (video) | Takeaway | Narration keys |
|---|---|---|---|---|---|---|---|
| L1 | Same object + same input → different behavior | (none) | Vending machine, one button: "insert coin" / snack / refund | (none) | Machine, 3 presses, 3 side-by-side outcomes | How do we write this without a mess? | s1_a–s1_f |
| L2 | Vocabulary: state, event (= method call), transition | **Traffic light**: one event (timer), three reactions | Vending states (NoCoin, HasCoin, SoldOut) and events (insertCoin, pressButton, refill) | (none) | Light + synced state diagram, 3 vocabulary cards, vending diagram | One event, different reactions, depending on state | s2_a–s2_f |
| L3 | Naive `switch` per method works, then rots | Product manager's change requests | MAINTENANCE mode + `cancel()` | `NAIVE` v0 → v5 | Code grows case by case; 3 problems highlighted | Scattered, fragile, hidden transitions | s3_a–s3_g |
| L4 | **Aha:** every stateful object hides a states × events table. `switch` slices it by rows (events); State slices it by columns (states) | Cutting the same table the other way | Adding Maintenance: 3 edits vs 1 new class | (none) | Table, row bars, column bars → cards; side-by-side comparison | **Group code by state, not by event.** | s4_a–s4_f |
| L5 | Build it: State interface + delegating context + concrete states that pick the next state | **Game console + cartridges** | Live run: press, insert coin, press, sell out | `CODE_INTERFACE`, `CODE_CONTEXT`, `CODE_HASCOIN` | Cartridges swapping in the machine's slot, call log, synced diagram, GoF quote | The object appears to change its class; the cartridge did | s5_a–s5_k |
| L6 | Roles: Context, State, ConcreteState. Choice 1: who decides transitions (states vs context table). Choice 2: shared stateless instances | (none) | Vending machine mapped to UML | `States` singleton holder | UML morph; two panels; 6 copies → 1 shared instance | Neither choice is wrong; share stateless states | s6_a–s6_e |
| L7 | Realistic example; role `if` is fine; adding a state touches one line | (none) | CMS: Draft → Moderation → Published (+ Archived) | `ModerationState`, `PublishedState` | Workflow diagram, publish table, new Archived node; montage (TCP, orders, game hero, traffic light) | The pattern removes branching on the object's own state, not every conditional | s7_a–s7_e |
| L8 | State vs Strategy: same structure, different intent | **GPS route choice** vs **traffic light** | Navigator/RouteStrategy vs VendingMachine/State | (none) | Twin UML diagrams; 4-row comparison table | **Strategy is chosen. State is lived.** | s8_a–s8_f |
| L9 | When to use / skip; recap chain | Cartridges again | Two-state boolean, tiny logic, data-only → enum | (none) | Checklists; table → columns → classes → cartridges → machine | Group code by state, not by event. | s9_a–s9_d |
