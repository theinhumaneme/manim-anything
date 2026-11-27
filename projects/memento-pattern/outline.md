# Lesson outline: Memento

- **Slug**: `memento-pattern` · **Outputs**: video + article (`article.md`, video linked at the top)
- **Video**: YouTube `AYpYvPZjC1w` (https://youtu.be/AYpYvPZjC1w) · `projects/memento-pattern/video.py`, `script.md`, `scenes.md`
- **Audience**: intermediate Java developers (classes, interfaces, records; not the formal pattern), ~8.3 min
- **Code language**: Java 17+ · **Video placement in article**: top · **Narrator**: Aiden · 4K only
- **Catchphrase**: "Keep the ticket, not the coat." (L5, recap)
- **Links**: prototype-pattern (shallow vs deep, L7), command-pattern (undo, L10).
- **Running example**: a **platform game** with checkpoint campfires: `Game` (position `x`, `health`, a `List<Item> inventory`) and `SaveSlots`.
  Second example: **undo in a text editor** with snapshots, contrasted with Command-based undo.
- **Analogy**: a **coat check**: you hand over your coat and get a ticket; the attendant keeps it safe but never looks in your pockets; only the
  ticket holder gets the coat back. You = originator, coat = memento (snapshot), attendant = caretaker.
- **Roles**: Originator = `Game` (makes and restores snapshots of its own private state). Memento = the checkpoint: a **private nested
  `record Checkpoint`** that implements a **public marker interface `Game.Save`**; outside code only ever holds a `Game.Save`. Caretaker =
  `SaveSlots` (a `Deque<Game.Save>`), which stores and hands back saves and never reads inside.
- **Design note (stated precisely)**: a `private` nested type can be named only inside the top-level class `Game` (JLS 6.6.1), so the
  caretaker cannot declare a `Game.Checkpoint` variable. But `save()` is a public method, so its return type must be public: it returns the
  private record *as* the public marker interface `Save`, and the caretaker stores that. Only `Game.restore` can turn a `Save` back into a
  `Checkpoint` (`instanceof` pattern, Java 16+). Reflection can bypass this; it is encapsulation, not a security boundary.
- **Colours** (same everywhere): Game / originator C1 periwinkle; checkpoint / memento C4 lilac; SaveSlots / caretaker C5 teal; shared-list
  bug and "breaks" coral; the fix green; campfire and cheat/outsiders sand; pen gold for annotations only. Mermaid classes: `c6` Game,
  `c4` memento, `c5` caretaker, `bad`, `good`, `muted`, `hl`.

Code below is the **single source of truth** (`video.py` and the article copy it byte for byte). Snippets are excerpts. Checked by careful
reading (no JDK).

---

## L1: The campfire (hook)

- **Point**: in a platform game you reach a campfire and the game remembers; die three rooms later and you wake there with the same health,
  position and bag. The game has to save its own state and give it back later. Who should hold the saves, and how much should the holder see?
- **Analogy**: none yet.
- **Code**: none.
- **Visual**: a level strip, campfire (sand), player figure; a state card "position / health / bag"; a coral cross at the far end, the figure
  back at the fire (green); a dashed "?" box and an eye chip. Title card **Memento**, "Keep the ticket, not the coat."
- **Takeaway**: someone has to hold the saves, and the question is what it may see.

## L2: A coat check (analogy and vocabulary)

- **Point**: hand over a coat, get a ticket; the attendant keeps it safe and never looks in the pockets; only the ticket holder gets the
  coat back, as it was. Vocabulary: you = **originator**, coat = **memento**, attendant = **caretaker**; the caretaker holds something it can't read.
- **Analogy**: the coat check.
- **Code**: none.
- **Visual**: counter + rack (teal attendant box), coat (C1), ticket, a crossed-out eye, three vocabulary chips, margin note "held, never read".
- **Takeaway**: hold it, don't read it.

## L3: The obvious version (naive, shown fairly)

- **Point**: make the game's fields public so a `SaveSlots` class can copy position, health and inventory out and write them back. Short, and it works for one small game.
- **Analogy**: the attendant emptying the pockets.
- **Code** [`CODE_NAIVE_GAME`]:

```java
public class Game {
    public int x;
    public int health;
    public List<Item> inventory = new ArrayList<>();
}
```

- **Code** [`CODE_NAIVE_SLOTS`]:

```java
public class SaveSlots {
    private int x, health;
    private List<Item> inventory;

    public void save(Game game) {
        x = game.x;
        health = game.health;
        inventory = new ArrayList<>(game.inventory);
    }

    public void restore(Game game) {
        game.x = x;
        game.health = health;
        game.inventory = new ArrayList<>(inventory);
    }
}
```

- **Visual**: both snippets stacked with gutter bars on the save and restore lines; green margin note "short, and it works".
- **Takeaway**: open fields: easy now.

## L4: Why it breaks

- **Point**: rename `health`, or split it in two, and `SaveSlots` (and every other class that reached in) stops compiling. Worse, anything can write
  those fields: one line sets health to 999. The real problem: `SaveSlots` knows how `Game` stores itself, and public fields give everyone the same access.
- **Analogy**: everyone allowed behind the counter.
- **Code** [`CODE_CHEAT`]:

```java
game.health = 999;
```

- **Visual**: Game box (x, health, inventory rows), SaveSlots box reading them; `health` renames to `hp`, SaveSlots turns coral; a cheat box with an
  arrow to health and the chip; coral notes "knows how Game stores itself", "public fields: open to everyone".
- **Takeaway**: the state's shape leaked.

## L5: The key insight: let the game save itself

- **Point**: the game already knows its own fields, private or not, so it packs them into a snapshot and hands it to `SaveSlots`, which can't see
  inside and only keeps it. Later `SaveSlots` hands it back and the game unpacks it: only the game reads what the game wrote. The pattern's intent
  (paraphrased from refactoring.guru, not a quote): capture an object's state so it can be rolled back later, without breaking encapsulation.
- **Analogy**: you pack the coat; the attendant holds it; only you reclaim it.
- **Code**: none.
- **Visual**: Game with three padlocked private rows, a sealed snapshot (C4) moving to SaveSlots (C5) and back; rows turn green on restore; pen box
  around Game; catchphrase "Keep the ticket, not the coat."
- **Takeaway**: Keep the ticket, not the coat.

## L6: Building it

- **Point**: inside `Game`, a **public interface `Save` with no methods** is the name the outside world can hold. The snapshot is a **private
  record `Checkpoint`** (position, health, list of items) implementing `Save`; private means only `Game`'s own code can name it. `save()` packs the
  fields into a `Checkpoint` and returns it as a `Save`. `restore(Save)` checks `save instanceof Checkpoint c` and copies the fields back. The
  caretaker `SaveSlots` keeps a `Deque<Game.Save>`: `checkpoint` pushes (`game.save()`), `restoreLast` peeks at the front and hands it back; it never
  opens a save, because `Save` has no methods. The client calls `slots.checkpoint(game)` at a fire and `slots.restoreLast(game)` after a death.
  `Game` exposes no field, only `save()` and `restore()`. This first `save()` has a flaw on the list line, fixed in L7.
- **Analogy**: the ticket stub is the public `Save`; the coat is the private `Checkpoint`.
- **Code** [`CODE_TYPES`]:

```java
public class Game {
    public interface Save {}

    private record Checkpoint(int x, int health, List<Item> inventory)
            implements Save {}

    private int x;
    private int health;
    private List<Item> inventory = new ArrayList<>();

    // save(), restore(), moving and fighting below
}
```

- **Code** [`CODE_SAVE`]:

```java
public Save save() {
    return new Checkpoint(x, health, inventory);   // the same list!
}
```

- **Code** [`CODE_RESTORE`]:

```java
public void restore(Save save) {
    if (!(save instanceof Checkpoint c)) {
        throw new IllegalArgumentException("not a checkpoint");
    }
    x = c.x();
    health = c.health();
    inventory = new ArrayList<>(c.inventory());
}
```

- **Code** [`CODE_SLOTS`]:

```java
public class SaveSlots {
    private final Deque<Game.Save> saves = new ArrayDeque<>();

    public void checkpoint(Game game) {
        saves.push(game.save());
    }

    public void restoreLast(Game game) {
        Game.Save last = saves.peek();
        if (last != null) {
            game.restore(last);
        }
    }
}
```

- **Code** [`CODE_USE`]:

```java
slots.checkpoint(game);    // at the campfire
// ... fight, pick things up, die ...
slots.restoreLast(game);   // back at the campfire
```

- **Visual**: each snippet full-screen on the left in turn, gutter bars as narrated, green margin notes "only Game can name Checkpoint", "a Save has no methods".
- **Takeaway**: outside it's a `Save`; inside it's a `Checkpoint`.

## L7: Shallow or deep

- **Point**: the first `save()` stores the live `inventory` list in the checkpoint, so the checkpoint and the game share one list. Save at the fire with
  a sword, pick up a key, die, restore: the key is still in the bag, because the snapshot changed with the game. Fix: copy the list when you save
  (`List.copyOf`: an unmodifiable copy; later changes to the source don't show through, per the Javadoc). On restore, the game copies again into a
  fresh `ArrayList` it can change ("copy in, copy out"). This is the shallow-vs-deep trap from the Prototype article; here `Item` is an immutable
  record, so copying the list is deep enough. Rule: copy the parts that can change, share the parts that can't.
- **Analogy**: a coat whose pockets are sewn to the attendant's own coat.
- **Code** [`CODE_SAVE_FIX`]:

```java
public Save save() {
    return new Checkpoint(x, health, List.copyOf(inventory));
}
```

- **Code** [`CODE_ITEM`]:

```java
public record Item(String name) {}
```

- **Visual**: Game and Checkpoint boxes pointing at one bag (teal) with a sword; a key joins; the checkpoint turns coral, "restored: sword and key";
  the fix gives the checkpoint its own bag (green); chips "copy in" / "copy out", "see Prototype: shallow vs deep", "mutable: copy it", "immutable: share it".
- **Takeaway**: copy what can change.

## L8: Anatomy

- **Point**: three roles: originator (`Game`), memento (`Checkpoint`, seen from outside only as `Save`), caretaker (`SaveSlots`). Two views: `SaveSlots`
  sees only `Save` (narrow, nothing in it); `Game` sees the whole `Checkpoint`. A record can't change after it is built, and its list is
  unmodifiable, so a checkpoint stays as taken. To persist saves across restarts, Java serialization can write a memento to a file if everything
  inside is `Serializable` (Javadoc `ObjectOutputStream`, `Serializable`).
- **Analogy**: the ticket (narrow) vs the coat (wide).
- **Code**: none.
- **Visual**: UML: Game (C1) creates Checkpoint (C4) which implements Save (C4); SaveSlots (C5) holds Save; role tags; two notes; a dim Serializable chip.
- **Takeaway**: one memento, two views.

## L9: What it costs

- **Point**: every snapshot holds a copy of the state, so too many use lots of memory (refactoring.guru: "might consume lots of RAM if clients create
  mementos too often"). Three ways to keep it in check: limit the history (drop the oldest when there are too many); store only what changed (diffs);
  snapshot only the fields that change. The caretaker should drop saves it will never restore. Each buys memory with more code.
- **Analogy**: a coat rack with a fixed number of hooks.
- **Code** [`CODE_CAPPED`]:

```java
public void checkpoint(Game game) {
    saves.push(game.save());
    if (saves.size() > 3) {
        saves.removeLast();
    }
}
```

- **Visual**: a growing stack of checkpoint blocks that stops at three; `CODE_CAPPED` with bars; chips "store diffs", "snapshot what changes"; notes.
- **Takeaway**: bound it.

## L10: Undo in an editor (second, realistic example)

- **Point**: an `Editor` pushes a `Snapshot(text, cursor)` (a private record) before each edit; `undo()` pops and restores. The editor plays originator
  and caretaker, and only it can read a snapshot. Strings are immutable, so a snapshot can keep the old string, but every edit keeps the whole document
  again. The Command pattern solves undo another way: it stores each edit and its inverse (insert a word here, delete it again; see the Command
  article). Snapshots are simpler and work for any change; commands are smaller when the state is big. (refactoring.guru: the two can also work together.)
- **Analogy**: a stack of photos vs a list of instructions.
- **Code** [`CODE_EDITOR`]:

```java
public class Editor {
    private record Snapshot(String text, int cursor) {}

    private String text = "";
    private int cursor;
    private final Deque<Snapshot> history = new ArrayDeque<>();

    public void type(String more) {
        history.push(new Snapshot(text, cursor));
        text = text.substring(0, cursor) + more + text.substring(cursor);
        cursor += more.length();
    }

    public void undo() {
        if (!history.isEmpty()) {
            Snapshot s = history.pop();
            text = s.text();
            cursor = s.cursor();
        }
    }
}
```

- **Visual**: `CODE_EDITOR` with bars; two rows "snapshots: the whole state, per edit" / "commands: the edit and its inverse" with example chips; two green notes.
- **Takeaway**: snapshots are simpler; commands are smaller.

## L11: The mix-up

- **Point**: "a memento is just a getter for every field." That is the obvious version again with extra steps: if `SaveSlots` can read every field,
  encapsulation is gone. The point is that the originator makes the memento and the originator reads it; nobody else can.
- **Analogy**: the attendant with a key to every pocket.
- **Code**: none.
- **Visual**: struck-through chip "memento = getters for every field"; coral chip "getX, getHealth, getInventory"; green chip "Game makes it. Game reads it."
- **Takeaway**: the owner makes it, the owner reads it.

## L12: When not to use it

- **Point**: skip it when the state is huge (whole copies get expensive: use commands or diffs), when the state is already immutable (just keep the
  old reference), or when the state includes things outside the program (open files, network connections) that a snapshot can't capture.
- **Analogy**: you can't check a coat that is a live pet.
- **Code**: none.
- **Visual**: three stacked chips (coral, green, coral).
- **Takeaway**: not every state wants a snapshot.

## L13: Recap

- **Point**: the game packs its own state; only the game reads it; save slots keeps snapshots it can't read; copy what can change and keep the
  history short; skip it for huge, immutable or outside state.
- **Analogy**: the coat check.
- **Code**: none.
- **Visual**: five stacked items (size >= 22), then the catchphrase "Keep the ticket, not the coat." with a pen underline, then the mark.
- **Takeaway**: Keep the ticket, not the coat.
