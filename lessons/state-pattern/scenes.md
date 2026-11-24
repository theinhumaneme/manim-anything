# The State Pattern: When an Object Changes Its Mind

## Overview
- **Topic**: The State design pattern (GoF behavioral pattern)
- **Hook**: A vending machine has one button. Press it and you get a snack, an "insert coin" message, or your money back. How does *one* object behave like three different ones without a mess of `if` statements?
- **Target Audience**: Intermediate developers. They know Java, classes, interfaces and polymorphism, but haven't formally studied design patterns.
- **Estimated Length**: ~11 minutes
- **Key Insight**: Every stateful object hides a **behavior table** (states × events). `switch`-based code slices that table **by event**, so one state's logic is spread across every method. The State pattern slices it **by state**, so each state's logic lives in one class. Adding a state then means adding a column, not editing every row.

## Narrative Arc
We start with a vending machine whose single button does different things depending on its situation, and use a traffic light to name the parts: states, events, transitions. We write the obvious `switch` version and watch it fall apart when we add one new state. Then the key visual: the same behavior table, rotated 90°. That turns into the pattern. A "cartridge slot" metaphor makes delegation concrete. A second example (document publishing) shows it scales, and a side-by-side with Strategy clears up the most common confusion.

**Narrative pattern used**: Wrong → Less Wrong → Right, then Specific → General.

---

## Scene 1: One Button, Three Behaviors (Hook)
**Duration**: ~45 seconds
**Purpose**: Make the viewer feel the puzzle: identical input, different output.

### Visual Elements
- Stylized vending machine (rounded `RoundedRectangle` body, glass panel with 3×3 grid of colored snack squares, coin slot, one big round button, a small LCD `Text` display)
- Coin (`Circle` with gold fill + "¢")
- Snack (small rounded rectangle) that drops into the tray
- Three "replays" laid side by side at the end, each labeled with its situation

### Content
1. Machine fades in. Hand cursor (simple arrow/triangle) presses the button. LCD reads **"Insert coin"**. Nothing else happens.
2. Coin flies into the slot (`MoveAlongPath` on an arc). Press the same button. Snack drops (`animate.shift(DOWN)` with `rate_func=rush_into`). LCD: **"Enjoy!"**
3. Snacks all grayed out (sold out). Coin goes in. Press button. Coin pops back out into the return tray. LCD: **"Sold out: refunded"**
4. Shrink the machine and make three copies side by side (`ReplacementTransform` into a 3-column `VGroup`), each frozen at its outcome. Above all three: the same button icon with `=` signs between them.
5. Question appears: *"Same object. Same button. Different behavior. How should we write this?"*

### Narration Notes
Playful, curious. "You've used this machine. You've never thought about its code. Let's fix that." Pause on the three-way comparison before the question.

### Technical Notes
- Build the machine as a reusable `VendingMachine(VGroup)` helper with `.lcd`, `.button`, `.slot`, `.tray`, `.snacks` attributes. It's reused in Scenes 3, 5 and 6.
- LCD text updates: `Transform(machine.lcd_text, new_text)` with a monospace font.
- Button press: `button.animate.scale(0.85)` then back, `run_time=0.2` each.

---

## Scene 2: The Traffic Light Analogy (Vocabulary)
**Duration**: ~70 seconds
**Purpose**: Give clean words for states, events and transitions using the simplest possible state machine.

### Visual Elements
- Traffic light (vertical rounded rectangle, three circles: red/yellow/green with dim/bright fills)
- State diagram: three labeled circles **GREEN → YELLOW → RED → GREEN**, curved `CurvedArrow`s labeled `timer`
- A glowing dot "token" that travels the diagram in sync with the physical light
- Vocabulary cards: **State**, **Event**, **Transition**

### Content
1. Traffic light on the left cycles once. Each lamp brightens in turn.
2. On the right, state diagram nodes appear one by one in sync with the lamp.
3. Run the cycle again: the token moves along the arrows *as* the lamp changes. Both representations move together.
4. Key observation: the event is **always the same** ("timer fired"), but what happens depends on the current state. Highlight all three arrow labels: `timer`, `timer`, `timer` (`Indicate`).
5. Vocabulary cards slide in:
   - **State**: the situation the object is in right now
   - **Event**: something that happens to it (a method call)
   - **Transition**: moving from one state to another in response to an event
6. Map back: the vending machine's states are `NoCoin`, `HasCoin`, `SoldOut`. Its events are `insertCoin()`, `pressButton()`, `refill()`. Draw the vending machine's state diagram beneath, faded. It will come back.

### Narration Notes
"A traffic light only knows one event: the timer. Yet it does three different things. That's the whole idea in miniature." Stress that *event = method call* in code, because that bridges to Java.

### Technical Notes
- `LabeledDot` or `Circle` + `Text` for nodes; `CurvedArrow` with `angle=-TAU/6`.
- Token: small `Dot` with `MoveAlongPath(token, arrow)` and a `Flash` on arrival.
- Keep the vending-machine diagram as a mobject to pass forward. Rebuild it identically in Scene 4.

**Vending machine state diagram (used here and in Scenes 4–6):**
```
NoCoin  --insertCoin-->  HasCoin
HasCoin --pressButton--> NoCoin    (dispense, stock--)
HasCoin --pressButton--> SoldOut   (dispense, stock hits 0)
SoldOut --refill-->      NoCoin
```

---

## Scene 3: The Obvious Way (and Why It Rots)
**Duration**: ~110 seconds
**Purpose**: Show the naive `switch` implementation and let the viewer *see* it degrade.

### Visual Elements
- Java code block (`Code` mobject), Monokai-like style
- Red highlight rectangles (`SurroundingRectangle`) on `case` branches
- A "change request" sticky note that slides in from the right

### Content
1. Type out the naive implementation (show `pressButton` fully; `insertCoin` and `refill` collapsed to their signatures with `...` bodies at first):

```java
class VendingMachine {
    static final int NO_COIN = 0, HAS_COIN = 1, SOLD_OUT = 2;
    int state = NO_COIN;
    int stock = 5;

    void pressButton() {
        switch (state) {
            case NO_COIN  -> show("Insert coin");
            case HAS_COIN -> {
                dispense();
                stock--;
                state = (stock == 0) ? SOLD_OUT : NO_COIN;
            }
            case SOLD_OUT -> { refund(); show("Sold out"); }
        }
    }

    void insertCoin() { switch (state) { /* 3 cases */ } }
    void refill()     { switch (state) { /* 3 cases */ } }
}
```

2. Narrate: "Honestly, this is fine for now." Brief beat of fairness.
3. Sticky note slides in: **"New requirement: MAINTENANCE mode. Every button shows 'Out of service'. Technicians can unlock it."**
4. Animate the cost: a new constant appears at the top, then a red `+ case MAINTENANCE` line pops into **every** method, one after another, each with a red flash. Then a second sticky: **"Also add `cancel()`"**, and a whole new method with four cases appears.
5. Zoom out to the shrunk code and overlay three labels with arrows:
   - **Scattered**: one state's logic is spread across every method
   - **Fragile**: one forgotten `case` is a silent bug (show `stock--` running in the wrong state, red ✗)
   - **Transitions hidden**: `state = ...` assignments are buried inside the branches (highlight each in yellow)
6. End with a question: *"What if the code were organized the other way around?"*

### Narration Notes
Don't mock the naive version. Every developer has written it. Build mild tension with each added `case`, speeding up slightly the way the codebase grows. The final question sets up Scene 4.

### Technical Notes
- ManimCE `Code(code_string=..., language="java", ...)`. Check the constructor signature for the installed version, since it changed in v0.19 (`code_string` vs older `code`).
- For inserting new lines, it's easier to pre-render two `Code` objects (before/after) and `TransformMatchingShapes`, or build code as a `VGroup` of `Text` lines (monospace) so individual lines can be inserted with `FadeIn(shift=RIGHT)`.
- As built: `components.CodeBlock` renders the whole snippet as one `MarkupText` in JetBrains Mono (ligatures off) and exposes per-line glyph groups; `morph_code()` animates version-to-version line insertions.

---

## Scene 4: The Behavior Table, Rotated (The Aha Moment)
**Duration**: ~90 seconds
**Purpose**: The central insight. Both designs encode the same table and differ only in how they slice it.

### Visual Elements
- A 3×3 `Table`: rows = events (`insertCoin`, `pressButton`, `refill`), columns = states (`NoCoin`, `HasCoin`, `SoldOut`)
- Cell contents are short behaviors, color-coded **by state column**:

| | **NoCoin** (blue) | **HasCoin** (green) | **SoldOut** (red) |
|---|---|---|---|
| `insertCoin()` | accept → HasCoin | "Already paid" | refund |
| `pressButton()` | "Insert coin" | dispense → NoCoin/SoldOut | refund |
| `refill()` | stock += n | stock += n | stock += n → NoCoin |

- Translucent horizontal "slices" (rows) and vertical "slices" (columns) as `Rectangle`s

### Content
1. Build the table cell by cell. "Every stateful object secretly contains a table like this."
2. **Switch view**: highlight each *row* with a horizontal bar labeled with its method name. "Each method is a row. The `switch` walks across the columns." Morph the `pressButton` row into a miniature of the Scene 3 `switch` code to prove it's the same thing.
3. Notice the colors: each row is a **rainbow**. Every method mixes all three states' logic.
4. **The rotation**: fade the row bars and sweep in vertical bars, one per column. Each column becomes a card labeled `class NoCoinState`, `class HasCoinState`, `class SoldOutState`. Each card is a single color.
5. Add MAINTENANCE in both views, side by side:
   - Row view: a new cell squeezes into *every* row (three red flashes)
   - Column view: one new grey card slides in at the end. Nothing else moves. Green ✓.
6. Text appears, centered, held for a beat:
   **"Group code by state, not by event."**

### Narration Notes
This is the "aha." Slow down. Let the rotation breathe (~3s animation). "Same information. Same table. We just cut it the other way." Hold on the final statement for 2–3 seconds of silence.

### Technical Notes
- ManimCE `Table` or a manual grid of `Rectangle` + `Text` (manual gives finer control over coloring individual cells; recommended).
- The column→card transform: `ReplacementTransform(column_group, card)` where `card` is a `RoundedRectangle` + title `Text` + the same three cell texts restacked vertically.
- Don't literally rotate the table 90° (text would turn sideways). The "rotation" is the slicing direction changing from horizontal bars to vertical bars. Optionally add a quick `Rotate` on a small icon of a knife/slicer to sell the metaphor.

---

## Scene 5: Building the Pattern (The Cartridge Slot)
**Duration**: ~120 seconds
**Purpose**: Turn the column cards into real Java and make delegation intuitive.

### Visual Elements
- The vending machine from Scene 1, now with a visible **cartridge slot** on its side labeled `state`
- Three color-coded cartridges (the state cards from Scene 4, restyled as plug-in cartridges with a notch)
- Java code panel on the right
- Call-flow arrows

### Content
1. **Analogy**: "Think of an old game console. The console doesn't know how to play Mario or Zelda. It just runs whatever cartridge is plugged in." The machine is the console. Each state is a cartridge. Cartridges slide into the slot.
2. **The interface** (the cartridge's "pin layout"). Code fades in:

```java
interface State {
    void insertCoin(VendingMachine m);
    void pressButton(VendingMachine m);
    void refill(VendingMachine m, int n);
}
```

3. **The context** shrinks to almost nothing:

```java
class VendingMachine {
    private State state = new NoCoinState();
    int stock = 5;

    void setState(State s) { this.state = s; }

    void insertCoin()  { state.insertCoin(this); }
    void pressButton() { state.pressButton(this); }
    void refill(int n) { state.refill(this, n); }
}
```

   Highlight the three one-line delegations. "The machine has no `if`s left. It just forwards."

4. **A concrete state** (the green cartridge opens up to reveal its code):

```java
class HasCoinState implements State {
    public void insertCoin(VendingMachine m) { m.show("Already paid"); }

    public void pressButton(VendingMachine m) {
        m.dispense();
        m.stock--;
        m.setState(m.stock == 0 ? new SoldOutState() : new NoCoinState());
    }

    public void refill(VendingMachine m, int n) { m.stock += n; }
}
```

5. **Live run** (the core animation). Replay Scene 1, now showing internals:
   - Blue `NoCoin` cartridge in slot. `pressButton()` arrow travels machine → cartridge. Cartridge glows, LCD says "Insert coin".
   - `insertCoin()` → cartridge calls `m.setState(new HasCoinState())`. **Blue cartridge ejects, green slides in** (the visual payoff of "an object changing its class").
   - `pressButton()` → green cartridge dispenses, swaps itself for blue.
   - Fast-forward: stock hits 0, red cartridge slides in.
   - In sync, a mini state diagram (from Scene 2) in the corner moves its token.
6. Show the GoF intent as a quote card:
   > *"Allow an object to alter its behavior when its internal state changes. The object will appear to change its class."*

   Underline "appear to change its class" and replay the cartridge swap once.

### Narration Notes
Cartridges are the memorable image. Return to it often. Point out the inversion: the **state** decides the next state (`m.setState(...)`). The machine is just a host. Note why `this` (the context) is passed in: the state needs to reach the machine's data and trigger transitions.

### Technical Notes
- Cartridge: `RoundedRectangle` + small notch `Polygon`, plus a label. Slot: an open rectangle on the machine.
- Eject/insert: `cart.animate.shift(RIGHT*2).set_opacity(0.3)` then the new one `shift(LEFT*2)` into position; `Succession` for rhythm.
- Call-flow arrow: `Arrow` + `ShowPassingFlash` (or `Create` then `FadeOut`) to look like a signal pulse.
- Keep the code panel and the machine on screen simultaneously. Use `scale(0.55)` on code and highlight the active line with a moving `SurroundingRectangle` as the animation runs.

---

## Scene 6: The Pattern's Anatomy (UML + Design Choices)
**Duration**: ~80 seconds
**Purpose**: Generalize from the vending machine to the abstract structure, then cover two practical decisions.

### Visual Elements
- UML class diagram: `Context` box (with `state: State`, `request()`), `«interface» State`, three `ConcreteState` boxes, hollow-triangle inheritance arrows, a diamond-tailed aggregation arrow from Context to State
- Two small "decision" panels

### Content
1. Morph the vending machine → `Context` box, the interface code → `State` box, cartridges → `ConcreteStateA/B/C`. (`ReplacementTransform` from concrete visuals into the UML boxes keeps continuity.)
2. Label the three roles in one line each:
   - **Context**: what clients talk to; holds the current state and delegates
   - **State**: the interface every state agrees on
   - **ConcreteState**: one state's behavior and its outgoing transitions
3. **Decision 1: Who triggers transitions?**
   - *States decide* (our version): flexible, but states know about each other (draw coupling arrows between concrete boxes)
   - *Context decides*: states stay independent, transitions centralized in one place (like a lookup table)
   - "Neither is wrong. Pick based on whether the transition rules are simple and fixed."
4. **Decision 2: New object per transition?**
   - States with no fields can be **shared singletons** (`static final State NO_COIN = new NoCoinState();`). Show three `new` calls collapse into three shared instances.
   - States holding per-context data need fresh instances.

### Narration Notes
Brisk and structural. This is the "now you can recognize it anywhere" moment. Keep the decisions concrete with short code fragments, not essays.

### Technical Notes
- Build UML boxes as a helper `UMLClass(name, fields, methods)` returning a `VGroup` (title + `Line` divider + members).
- Inheritance arrow: `Arrow` with a custom hollow `Triangle` tip (or `Arrow(..., tip_shape=ArrowTriangleTip)` with `fill_opacity=0`).

---

## Scene 7: Example 2: The Document Workflow
**Duration**: ~100 seconds
**Purpose**: Show the pattern in realistic business code and prove the "add a column" benefit.

### Visual Elements
- A document icon (page with folded corner) that changes badge/color with its state
- State diagram: **Draft → Moderation → Published**, with `reject` back from Moderation → Draft
- Two users: **Author** and **Admin** icons (simple circle-head figures)
- Code panel

### Content
1. Introduce: a CMS where `publish()` means different things in different states:

| State | `publish()` by Author | `publish()` by Admin |
|---|---|---|
| Draft | → Moderation | → Published |
| Moderation | "Waiting for review" | → Published |
| Published | no-op | no-op |

2. Document icon moves through states; its badge changes color (grey Draft → amber Moderation → green Published). The state diagram highlights in sync.
3. Show one state class:

```java
class ModerationState implements DocState {
    public void publish(Document d, User u) {
        if (u.isAdmin()) d.setState(new PublishedState());
        else d.notify("Waiting for review");
    }
    public void reject(Document d) { d.setState(new DraftState()); }
}
```

   Note: an `if` on **user role** is fine. The pattern removes branching on *the object's own state*, not every conditional.
4. **New requirement**: "Published docs expire after 30 days → Archived." A new purple `ArchivedState` card slides in. One new arrow on the diagram: `Published --expire--> Archived`. Only `PublishedState` gets one line changed (highlight it). Everything else stays dimmed and untouched, the column story from Scene 4 playing out in practice.
5. Quick montage of where else this shape shows up (icons + labels, ~2s each): TCP connection (`Listen`, `Established`, `Closed`), order lifecycle (`Placed`, `Paid`, `Shipped`), game character (`Idle`, `Running`, `Jumping`), and the traffic light from Scene 2 returning.

### Narration Notes
"Vending machines are cute. Here's what this looks like at work." Emphasize the realistic detail (roles) and the clarification about which `if`s go away. Montage is upbeat and fast.

### Technical Notes
- Badge color change: `doc.badge.animate.set_fill(new_color)`, plus `Transform` on its label.
- Reuse `StateDiagram` helper from Scene 2 (nodes + arrows + token) with a different node list.

---

## Scene 8: State vs. Strategy (Clearing the Confusion)
**Duration**: ~70 seconds
**Purpose**: Address the #1 misconception: "Isn't this just Strategy?"

### Visual Elements
- Two identical-looking UML diagrams side by side, labeled **State** and **Strategy**
- Analogy icons: a **traffic light** (State) vs. a **GPS route picker** with "fastest / shortest / avoid tolls" (Strategy)

### Content
1. Put the two UML diagrams side by side. They're structurally identical (`Indicate` both). "Same shape. Different intent."
2. Comparison rows reveal one at a time:

| | **State** | **Strategy** |
|---|---|---|
| Who picks it? | The object itself, as things happen | The client, from outside |
| Do they know each other? | Often yes: states trigger transitions | No: strategies are independent |
| Changes over time? | Constantly, automatically | Usually set once |
| Question it answers | "What situation am I in?" | "How should I do this task?" |

3. Analogy: the traffic light changes *itself* on a timer. You never choose. With GPS, *you* pick "avoid tolls" and it stays that way. Animate: traffic light cycling on its own vs. a hand tapping one GPS option that stays highlighted.

### Narration Notes
Short, crisp, confident. The phrase to land: **"Strategy is chosen. State is lived."**

### Technical Notes
- Reuse `UMLClass` helper; build once and `copy()` for the second diagram.
- Table rows: `FadeIn(row, shift=UP*0.2)` with `lag_ratio`.

---

## Scene 9: When to Use It and Recap
**Duration**: ~60 seconds
**Purpose**: Practical guidance, then close the loop on the hook.

### Visual Elements
- Two columns: **Use it when** (green ✓) and **Skip it when** (red ✗)
- The behavior table from Scene 4 (returning)
- The vending machine from Scene 1 (returning)

### Content
1. Guidance:
   - ✓ Behavior changes a lot depending on state
   - ✓ The same `switch(state)` shows up in many methods
   - ✓ You expect new states to be added over time
   - ✗ Only two states and one boolean (`isOpen`): a class per state is overkill
   - ✗ State rarely changes and the logic is tiny
   - ✗ Mostly data, little behavior (an `enum` with fields may be enough)
2. Recap: the behavior table returns, slices into columns once more → columns become cartridges → cartridges slide into the vending machine.
3. Final callback: the three side-by-side machines from Scene 1, now each with its colored cartridge visible. Question from the hook is answered: *"One object. One button. Whichever state is plugged in decides."*
4. Closing line: **"Group code by state, not by event."** Fade out.

### Narration Notes
Warm, wrapping up. Being honest about when *not* to use it builds credibility. End on the visual callback with a beat of silence.

### Technical Notes
- Reuse mobjects/helpers from Scenes 1, 4 and 5. If rendering scenes separately, rebuild identically from shared helpers so the callback matches pixel for pixel.

---

## Transitions & Flow

### Scene Connections
- **1 → 2**: Three machines shrink to a corner; the traffic light enters ("Let's study a simpler machine first").
- **2 → 3**: Vending-machine state diagram fades to the background; code types over it ("Here's how most of us would write it").
- **3 → 4**: The bloated code collapses into the behavior table. Each `case` flies to its cell.
- **4 → 5**: The column cards become cartridges and fly into the machine's slot.
- **5 → 6**: Concrete visuals morph into UML boxes.
- **6 → 7**: UML stays; names swap (`Context → Document`, `ConcreteStates → Draft/Moderation/Published`).
- **7 → 8**: Document diagram slides left and its UML is duplicated on the right as "Strategy".
- **8 → 9**: Clear to the checklist; finale pulls back Scenes 4, 5 and 1 visuals in reverse.

### Recurring Visual Motifs
- **State colors**: each state keeps its color everywhere (table column, cartridge, diagram node, document badge).
- **The cartridge**: the visual stand-in for "a state object". Always shown sliding in and out of a slot.
- **The token on the state diagram**: a small glowing dot showing the current state, synced with whatever is animating.
- **The behavior table**: introduced in Scene 4, returns in Scenes 7 and 9.
- **The catchphrase**: "Group code by state, not by event."

---

## Color Palette

| Role | Color | Hex | Usage |
|------|-------|-----|-------|
| Background | Flat blueprint navy + faint grid | #0E1A2B | Scene background (no gradient/vignette) |
| Primary text | Off-white | #EEF2F7 | Labels (Open Sans); code in JetBrains Mono |
| Dim text | Blue-grey | #8FA3BF | Captions, secondary labels |
| State: NoCoin / Draft | Blue | #58C4DD | State color |
| State: HasCoin / Published | Green | #83C167 | State color, success ✓ |
| State: SoldOut | Red-coral | #FF6F61 | State color |
| State: Moderation | Amber | #F4B400 | State color |
| State: Maintenance / Archived | Purple-grey | #9A72AC | The "new state" that gets added |
| Accent / highlight | Yellow | #FFE14D | Transitions (`setState`), active line, emphasis |
| Warning | Red | #FC6255 | Errors, scattered `case` flashes, ✗ |
| Code background | Deep navy | #0A1322 | Code panels (cards/UML boxes: #17263C) |

Rule: transitions (`setState`, state-diagram arrows when active) are always **yellow**, so viewers learn "yellow = state change".

---

## Code & Diagram Content

### Java Snippets to Render
1. Naive `switch` VendingMachine (Scene 3), plus "after MAINTENANCE" variant
2. `State` interface (Scene 5)
3. Delegating `VendingMachine` context (Scene 5)
4. `HasCoinState` (Scene 5)
5. Shared singleton states fragment (Scene 6)
6. `ModerationState` (Scene 7)

### Diagrams
1. Traffic light FSM: GREEN → YELLOW → RED → GREEN (`timer`)
2. Vending machine FSM (see Scene 2 table)
3. Document FSM: Draft → Moderation → Published → Archived, plus Moderation → Draft (`reject`)
4. GoF UML: Context ◇→ State ◁— ConcreteStateA/B/C
5. Behavior table 3×3 (+ MAINTENANCE column)

### Text Cards
- GoF intent quote (Scene 5)
- "Group code by state, not by event." (Scenes 4, 9)
- "Strategy is chosen. State is lived." (Scene 8)

---

## Implementation Order

Recommended engine: **ManimCE** (built-in `Code`, `Table`, easy `Text` with custom fonts).

1. **Shared helpers module** (`components.py`), built first:
   - `VendingMachine(VGroup)`: body, snacks, LCD, button, coin slot, cartridge slot, tray
   - `Cartridge(label, color)`
   - `StateDiagram(nodes, edges)` with a `.move_token_to(state)` animation method
   - `UMLClass(name, fields, methods)`
   - `CodeLines(lines)`: monospace `Text` per line, for line-level animation
   - `STATE_COLORS` dict and palette constants
2. **Scene 2** (traffic light): simplest, validates `StateDiagram`.
3. **Scene 1** (hook): validates `VendingMachine`.
4. **Scene 4** (behavior table): the centerpiece; get timing right early.
5. **Scene 3** (naive code): depends on `CodeLines`.
6. **Scene 5** (cartridges + code): the most complex animation; depends on 1, 3 and 4 components.
7. **Scene 6** (UML), **Scene 8** (State vs Strategy): share `UMLClass`.
8. **Scene 7** (document workflow): reuses `StateDiagram` + `Cartridge`.
9. **Scene 9** (recap): assembled from earlier components last.

### Shared Components
- `VendingMachine`: Scenes 1, 2 (small), 3 (background), 5, 9
- `Cartridge`: Scenes 4, 5, 7, 9
- `StateDiagram`: Scenes 2, 5, 7, 8
- `UMLClass`: Scenes 6, 8
- `CodeLines`: Scenes 3, 5, 6, 7

---

## Open Questions / Decisions Needed

- [x] Voiceover: **qwen-tts** (Qwen3-TTS 1.7B CustomVoice, `aiden`) via `generate_voiceover.py`, verified with **qwen-asr** + forced aligner; animations sync through `VoiceScene.voice()` (no manim-voiceover).
- [x] One `Scene` class per section (`S1Hook` … `S9Recap`), rendered in parallel and concatenated by `render.sh`.
- [x] Fonts bundled in `fonts/`: **Open Sans** (regular text) and **JetBrains Mono** (code only).
- [x] Output: test at 480p, final export **4K 2160p60**; 1080p only on request.

---

## Reference Material

- Gamma, Helm, Johnson, Vlissides, *Design Patterns: Elements of Reusable Object-Oriented Software* (1994), "State" chapter
- Freeman & Robson, *Head First Design Patterns*, Ch. 10 (the classic gumball machine example)
- Refactoring.Guru, "State" (document workflow example and State vs. Strategy discussion)
