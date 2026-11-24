# Command Pattern: Turn the Call into an Object

## Overview
- **Topic**: the Command pattern in Java: wrap a request in an object with `execute()` and `undo()`, so invokers
  (buttons, menus, shortcuts, queues) are decoupled from receivers, and actions can be undone, redone, combined,
  queued, logged and retried. Text editor as the running example, a job queue as the realistic one, Strategy as the
  confusion.
- **Hook**: type Hello, bold it, type world, press Ctrl+Z three times. A method call is gone once it returns, so what
  is the editor undoing?
- **Target Audience**: intermediate developers who know Java interfaces, lambdas and `Deque`.
- **Estimated Length**: ~9 minutes (11 scenes, 54 clips)
- **Key Insight**: once a call is an object (receiver + arguments + undo state), it can be stored, passed, reversed.

## Narrative Arc
The Ctrl+Z puzzle → the to-do card (front: do, back: undo; tray, file, anyone, clip) → the honest direct-call
version → why it breaks (undo has nothing to undo, every feature copied into three entry points) → the `Command`
interface and its four roles → `InsertText` and `MakeBold` (remembering the style before) → `History` with two stacks
and the wiring → macros (reverse undo), queues and logs → a background job queue (ids not objects, retries, no undo:
compensate) → Command vs Strategy → when to use / skip → recap.

**Recurring motif**: the **yellow to-do card / mini command cards** that move between stacks, macros and queues;
the small **editor window** whose text changes as commands run and undo.

---

## Scene 1: Ctrl+Z (Hook): `S1Hook`
**Narration**: `s1_a`–`s1_d` · **Outline**: L1
- `Editor` window; "Hello" typed, turned bold, " world" typed; a "what happened" list of three mini cards; a
  Ctrl+Z key pressed three times pops them in reverse; `doc.bold(range);` fades ("gone once it returns"); title card.

## Scene 2: The to-do card: `S2Card`
**Narration**: `s2_a`–`s2_d` · **Outline**: L2
- A DO card writes itself, flips (squash/unsquash) to its UNDO back; four use boxes (tray → queue, filed → log,
  picked up by anyone → invoker, clipped together → macro) each receiving a mini card; caption.

## Scene 3: Direct calls: `S3Direct`
**Narration**: `s3_a`–`s3_d` · **Outline**: L3
- `CODE_NAIVE` (size 15) + `Document` box; the same call boxed on three lines with arrows from the panel edge; the
  Ctrl+Z line coral, "undo… what?", "nothing was written down"; "✓ it works", "same call, three places".

## Scene 4: Why it breaks: `S4Breaks`
**Narration**: `s4_a`–`s4_d` · **Outline**: L4
- Italic "Hello" bolded by a click whose arrow fades ("how did it look before? forgotten"); four ✗ features; three
  invokers welded to the Document with "copy" tags; caption.

## Scene 5: The key insight: `S5Insight`
**Narration**: `s5_a`–`s5_f` · **Outline**: L5
- The card becomes `CODE_COMMAND` (execute = front, undo = back); roles appear one by one: Document (receiver),
  MakeBold (command) → `doc.bold(range)`, Button (invoker) → `execute()`, client creates and hands over; dashed ✗
  arc "don't know each other"; catchphrase.

## Scene 6: Building the commands: `S6Commands`
**Narration**: `s6_a`–`s6_e` · **Outline**: L6
- `CODE_INSERT` (size 15): fields boxed (receiver + arguments); execute types "Hello", undo deletes it.
- `CODE_BOLD` (size 15): the `before` field; an "italic" chip is saved into a "before" box, Hello turns bold, undo
  restores italic. Then two cards: "small · one thing · testable on its own".

## Scene 7: The history: `S7History`
**Narration**: `s7_a`–`s7_g` · **Outline**: L7
- `CODE_HISTORY` (size 14, left), done / undone bins, an editor. run pushes InsertText + MakeBold; undo moves
  MakeBold to undone (bold off); redo moves it back; undo again, then a new InsertText clears undone
  (`undone.clear()` boxed, "redo cleared").
- `CODE_WIRING` (size 14): Button / Menu item / Ctrl+B → `history.run(…)` → Document; "no invoker knows the document".

## Scene 8: Macros: `S8Macro`
**Narration**: `s8_a`–`s8_d` · **Outline**: L8
- `CODE_MACRO` (size 16); InsertText, MakeBold, Center framed as "Macro: a command made of commands"; execute
  numbers 1 2 3, undo numbers 3 2 1 ("last done, first undone"); queue / log / send boxes.

## Scene 9: Job queue: `S9Jobs`
**Narration**: `s9_a`–`s9_g` · **Outline**: L9
- POST /orders drops a SendInvoiceEmail card into the job queue and "returns at once"; worker 1 fails (mail server
  down), the card returns ("retry later"), worker 2 sends it ✓.
- `CODE_JOB` (size 13): `String invoiceId` boxed "just an id, not the invoice"; `CODE_EXECUTOR`: the lambda boxed "a
  Runnable is a command"; ✗ unsend / ✓ compensate; a log panel "the queue is a record".

## Scene 10: vs Strategy: `S10VsStrategy`
**Narration**: `s10_a`–`s10_e` · **Outline**: L10
- Strategy column: `orders.sort(…)` calls `byTotal` many times; "swap it: a different algorithm". Command column: a
  MakeBold card packed now, moves along a time arrow, "run later, once", "maybe undone". ExportReport command holding a
  CsvFormat strategy; two-line catchphrase.

## Scene 11: When + recap: `S11Recap`
**Narration**: `s11_a`–`s11_d` · **Outline**: L11
- Use-it checks, skip-it rows, recap column, the DO card + catchphrase.

---

## Color Palette
- Command / card yellow `#FFE14D` · InsertText cyan `#58C4DD` · MakeBold amber `#F4B400` · Macro purple `#9A72AC` ·
  Document green `#83C167` · invokers blue `#9CC3FF` · history pink `#F28FAD` · failures coral `#FC6255`

## Technical Notes
- `Editor.origin` is a property (computed from the window's current position); a value computed in `__init__` went
  stale once the window was moved.
- Card flips use two `stretch_to_fit_width` animations on two different objects (front squashes, back unsquashes),
  never chained `.animate` calls on one object.
