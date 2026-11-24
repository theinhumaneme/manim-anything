# Lesson outline: Command Pattern

- **Slug**: `command-pattern` · **Site section**: `patterns` · **Article**: `site/content/blog/patterns/command-pattern/index.md`
- **Video**: YouTube [`XwPxBlq8ZwE`](https://youtu.be/XwPxBlq8ZwE) · `lessons/command-pattern/video.py` (scenes), `narration.py` (voiceover), `scenes.md` (plan); master `exports/command-pattern_2160p60.mp4`
- **Audience**: intermediate developers (know Java interfaces, classes, lambdas, `Deque`; not formal patterns), ~9 min
- **Code language**: Java · **Video placement in article**: top · **Narrator**: Aiden
- **Catchphrases**: "Turn the call into an object." (main) · "Strategy is how. Command is what, and when." (L10)
- **Running example**: a **text editor**. The user types "Hello", makes a word bold, and presses Ctrl+Z. Commands:
  `InsertText`, `MakeBold`, then a `Macro`; a `History` with undo and redo stacks. Entry points (invokers): the toolbar
  button, the menu item and the keyboard shortcut. Second example: a **job queue** (`SendInvoiceEmail`).
- **Analogy**: a **to-do card**. Instead of doing a task on the spot, you write it on a card. The front says what to
  do; the back says how to take it back. A card can wait in a tray (queue), be filed (log), be done by whoever picks
  it up (the invoker doesn't know the work), be flipped to undo, or be clipped together with others (macro).
- **Colors** (same everywhere): the command / card yellow `#FFE14D`; `InsertText` cyan `#58C4DD`; `MakeBold` amber
  `#F4B400`; `Macro` purple `#9A72AC`; receiver (`Document`) green `#83C167`; invokers (button, menu, shortcut) blue
  `#9CC3FF`; history stacks pink `#F28FAD`; naive code and failures coral `#FC6255`. Mermaid classes: `hl` command,
  `c1` InsertText, `c4` MakeBold, `c5` Macro, `c2` Document, `c6` invokers, `c3` history, `bad`, `good`, `muted`.

Code below is the **single source of truth**: `video.py` copies these strings byte-for-byte (constants named in
brackets) and the article uses the same blocks.

---

## L1: Ctrl+Z (hook)

- **Point**: undo is something every editor has, and it raises a puzzle: to undo an action, the program has to
  *remember* what was done, as something it can hold on to and reverse.
- **Analogy**: (none yet; the puzzle) "what exactly is the editor undoing?"
- **Example**: type "Hello", make "Hello" bold, type " world"; press Ctrl+Z three times and watch them come off in
  reverse order.
- **Code**: none.
- **Visual**: an editor window; the three actions happen; a small history list builds on the side; Ctrl+Z keys pop
  them in reverse. "a method call is gone once it returns". Title card **Command Pattern**, subtitle "Turn the call
  into an object."
- **Takeaway**: to undo, queue or replay an action, the action has to be a *thing*.

## L2: The to-do card

- **Point**: writing a request down turns it into an object. Once it's an object you can pass it around, keep it
  for later, record it, and reverse it if it knows how.
- **Analogy**: the **to-do card**. Front: "insert 'Hello' at 0". Back: "delete 5 characters at 0". The card can
  wait in a tray, be filed, be done by anyone who picks it up, flipped over to undo, or clipped into a bundle.
- **Example**: the "insert Hello" card.
- **Code**: none.
- **Visual**: a card writes itself; it flips (front: do, back: undo); four small icons around it: tray (queue),
  folder (log), clip (bundle), arrow back (undo).
- **Takeaway**: a request written down can be stored, passed on and reversed.

## L3: The obvious way: every entry point calls the document

- **Point**: the natural first version wires each button, menu item and shortcut straight to the document. It works,
  but the same call is copied into every entry point, and undo has nowhere to look.
- **Analogy**: shouting instructions across the room: done instantly, and nobody wrote anything down.
- **Example**: bold from the toolbar, from the menu, and from Ctrl+B.
- **Code** [`CODE_NAIVE`]:

```java
class BoldButton {
    void onClick() { editor.document().bold(editor.selection()); }
}

class BoldMenuItem {
    void onSelect() { editor.document().bold(editor.selection()); }
}

class Shortcuts {
    void onKey(KeyEvent key) {
        if (key.is("Ctrl+B")) editor.document().bold(editor.selection());
        if (key.is("Ctrl+Z")) { /* undo... what? */ }
    }
}
```

- **Visual**: three invoker chips (button, menu item, Ctrl+B) each draw an arrow straight into the `Document`; the
  same call highlighted three times; the Ctrl+Z line coral with "undo… what?".
- **Takeaway**: when the call happens on the spot, nothing remembers it.

## L4: Why it breaks: undo, repeat, macros, and three copies

- **Point**: to undo bold you need to know which text was bold *before*; the click handler has already returned and
  forgotten. "Repeat last action", recording macros, and running something later all need the action as data, and
  every new feature has to be added to every entry point. The invokers are welded to the document.
- **Analogy**: you can't take back an instruction nobody wrote down.
- **Example**: four feature requests: undo, redo, repeat last, record a macro.
- **Code**: none (`CODE_NAIVE` reused).
- **Visual**: the call arrow fires and fades ("gone once it returns"); four feature chips with ✗; the three invokers
  with "copy · copy · copy"; caption.
- **Takeaway**: **a call you didn't keep is a call you can't undo.**

## L5: The key insight: turn the call into an object

- **Point**: wrap each request in an object with one small interface: `execute()` (do it) and `undo()` (take it back).
  The **command** knows the **receiver** (the document) and the arguments. The **invoker** (button, menu, shortcut)
  only knows "some command" and calls `execute`. The **client** creates the command and hands it over. Invoker and
  receiver no longer know each other.
- **Analogy**: the to-do card: front = execute, back = undo.
- **Example**: the `Command` interface.
- **Code** [`CODE_COMMAND`]:

```java
interface Command {
    void execute();
    void undo();
}
```

- **Visual**: the card turns into the interface; four role chips (client, invoker, command, receiver) and arrows:
  client → creates command → invoker calls `execute()` → command calls the document. Invoker ✗ document ("don't
  know each other").
- **Takeaway**: **Turn the call into an object.**

## L6: Building the commands

- **Point**: a command stores everything it needs: its receiver and its arguments. `InsertText` undoes by deleting
  what it inserted. `MakeBold` can't recompute the old style afterwards, so it **remembers the state before** in a
  field during `execute`, and restores it in `undo`. Each command is a small class you can test on its own.
- **Analogy**: the back of the card is filled in as you do the task ("it was italic before").
- **Example**: inserting "Hello" at position 0; making it bold when it was italic.
- **Code** [`CODE_INSERT`, `CODE_BOLD`]:

```java
class InsertText implements Command {
    private final Document doc;
    private final int position;
    private final String text;

    InsertText(Document doc, int position, String text) {
        this.doc = doc;
        this.position = position;
        this.text = text;
    }

    public void execute() { doc.insert(position, text); }
    public void undo()    { doc.delete(position, text.length()); }
}
```

```java
class MakeBold implements Command {
    private final Document doc;
    private final Range range;
    private Style before;                        // remembered for undo

    MakeBold(Document doc, Range range) { this.doc = doc; this.range = range; }

    public void execute() { before = doc.styleAt(range); doc.bold(range); }
    public void undo()    { doc.setStyle(range, before); }
}
```

- **Visual**: `CODE_INSERT` with the three fields boxed ("receiver + arguments"), then `execute` / `undo` lines boxed
  green / pink with the document text "Hello" appearing and disappearing. `CODE_BOLD`: the `before` field and its
  assignment boxed; a style chip "italic" is saved into a small box before "Hello" turns bold; undo restores italic.
- **Takeaway**: a command carries its receiver, its arguments, and whatever it needs to undo.

## L7: The invoker and the history

- **Point**: the editor keeps a **history**: two stacks. `run` executes a command, pushes it on the *done* stack and
  clears *undone*. `undo` pops from *done*, calls `undo`, pushes onto *undone*. `redo` does the reverse. The button,
  the menu item and Ctrl+B all just hand a new `MakeBold` to `history.run`: one place, any entry point. Doing
  something new after an undo clears the redo stack.
- **Analogy**: a spike of finished cards; undo takes the top card off and flips it into the "undone" tray.
- **Example**: run Insert, run Bold, undo, redo.
- **Code** [`CODE_HISTORY`, `CODE_WIRING`]:

```java
class History {
    private final Deque<Command> done = new ArrayDeque<>();
    private final Deque<Command> undone = new ArrayDeque<>();

    void run(Command c) {
        c.execute();
        done.push(c);
        undone.clear();
    }

    void undo() {
        if (done.isEmpty()) return;
        Command c = done.pop();
        c.undo();
        undone.push(c);
    }

    void redo() {
        if (undone.isEmpty()) return;
        Command c = undone.pop();
        c.execute();
        done.push(c);
    }
}
```

```java
boldButton.onClick(() -> history.run(new MakeBold(doc, editor.selection())));
boldMenuItem.onSelect(() -> history.run(new MakeBold(doc, editor.selection())));
shortcuts.bind("Ctrl+B", () -> history.run(new MakeBold(doc, editor.selection())));
shortcuts.bind("Ctrl+Z", history::undo);
shortcuts.bind("Ctrl+Y", history::redo);
```

- **Visual**: `CODE_HISTORY` with `run` / `undo` / `redo` boxed in turn; beside it two stacks (done, undone) where
  cards push and pop: Insert, Bold → undo moves Bold to undone (the document loses bold) → redo moves it back.
  Then `CODE_WIRING`: three invokers all point into `history.run`.
- **Takeaway**: one history, any number of entry points.

## L8: Macros, queues and logs

- **Point**: because commands are objects, you can **combine** them: a `Macro` is a command made of commands; it
  executes its steps in order and undoes them in **reverse** order (the last thing done is the first thing undone).
  The same objects can be put in a **queue** to run later, **logged** to replay after a crash, or sent elsewhere.
- **Analogy**: clip several cards together; undoing the bundle flips them from the back.
- **Example**: a "title" macro: insert text, make it bold, center it.
- **Code** [`CODE_MACRO`]:

```java
class Macro implements Command {
    private final List<Command> steps;

    Macro(List<Command> steps) { this.steps = List.copyOf(steps); }

    public void execute() { steps.forEach(Command::execute); }
    public void undo()    { steps.reversed().forEach(Command::undo); }
}
```

- **Visual**: three cards clip into one purple macro card; execute runs 1 → 2 → 3, undo runs 3 → 2 → 1. Then three
  chips: queue (run later), log (replay), send (another machine).
- **Takeaway**: commands compose, and they can wait.

## L9: A realistic example: a job queue

- **Point**: background job systems are the Command pattern without undo. A job like `SendInvoiceEmail` is a small
  object that holds just the data it needs (an invoice id); the web request **enqueues** it and returns at once; a
  worker runs it later, can **retry** it if the mail server is down, and the queue is a log of what was asked. The JDK
  has the simplest version: an `ExecutorService` takes `Runnable` commands. Pitfall: some actions can't be undone (a
  sent email); you **compensate** instead (send a correction), and commands that run later must carry ids, not live
  objects that may have changed.
- **Analogy**: the tray of cards at a print shop, worked through by whoever is free.
- **Example**: `SendInvoiceEmail("INV-2041")`.
- **Code** [`CODE_JOB`, `CODE_EXECUTOR`]:

```java
interface Job {
    void run(Services services);
}

record SendInvoiceEmail(String invoiceId) implements Job {
    public void run(Services services) {
        services.mailer().send(services.invoices().find(invoiceId));
    }
}

jobQueue.enqueue(new SendInvoiceEmail("INV-2041"));   // stored, run by a worker, retried on failure
```

```java
ExecutorService workers = Executors.newFixedThreadPool(4);
workers.submit(() -> mailer.send(invoice));   // a Runnable is a command: run it later, elsewhere
```

- **Visual**: a web request drops a job card into a queue (stack of cards) and returns "202 accepted" at once; two
  workers pick cards up; one fails (✗ mail server down) and the card goes back for a retry ✓. Then `CODE_JOB`
  and `CODE_EXECUTOR` with the record's single field boxed ("just an id").
- **Takeaway**: a job is a command that waits for its turn.

## L10: Command vs Strategy

- **Point**: both put behavior behind an interface, so the class diagrams look alike. A **strategy** is *how* to do
  a task the context is already doing (the comparator a sort uses; the route planner a navigator uses); you swap it
  to change the algorithm, and it's called whenever the context needs it. A **command** is *what* to do, *and when*:
  a whole request (receiver plus arguments) packed up to be run, queued, logged or undone later, usually once. Link
  to `/blog/patterns/strategy-pattern/`; don't re-teach Strategy. (Commands can also travel down a chain:
  `/blog/patterns/chain-of-responsibility-pattern/`.)
- **Analogy**: a recipe technique you choose ("whisk by hand or with a mixer") vs an order card for one dish.
- **Example**: `orders.sort(byTotal)` vs `history.run(new MakeBold(doc, range))`.
- **Code**: none.
- **Visual**: two columns: Strategy (context calls `compare` many times during one sort, swap = different algorithm)
  vs Command (one card created now, run later, can be undone); catchphrase.
- **Takeaway**: **Strategy is how. Command is what, and when.**

## L11: When to use it, when not, and recap

- **Point**: use it when you need undo/redo, queues, scheduling or retries, logs/audit trails or replay, macros, or
  when many entry points trigger the same actions. Skip it for a one-off call with none of those needs (just call the
  method; a lambda is already a tiny command), and beware: undo for actions with outside effects needs compensation,
  and unlimited history costs memory (cap it).
- **Analogy**: recap: the to-do card.
- **Example**: recap on the editor.
- **Code**: none.
- **Visual**: "use it when" checks vs "skip it when" muted card; recap column: direct calls ✗ → a `Command` with
  `execute` and `undo` → invokers only call `execute` → a history of objects: undo, redo, macros, queues. Final card
  with the catchphrase.
- **Takeaway**: **Turn the call into an object.**
