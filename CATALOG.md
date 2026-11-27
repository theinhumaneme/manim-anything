# Catalog: every project made with this pipeline

**Purpose:** keep new videos consistent with each other (same storytelling shape, same visual language, same colour
meanings) and stop them repeating analogies or examples. Read it **before writing a new `outline.md`**; add an entry
**when a project is finished** (see "Adding an entry" at the end). The visual rules themselves are in `docs/style.md`.

- Each project's `outline.md` stays the single source of truth for its content; this file only records the choices
  that should carry over to the next project.
- `LEARNINGS.md` records what went wrong and how it was fixed; this file records what the result looks like.

## Projects

| Slug | Kind | Scenes | Clips | Words | Length | Published | Notes |
|---|---|---|---|---|---|---|---|
| `memento-pattern` | design pattern explainer | 13 | 60 | 1,167 | 8:16 | `AYpYvPZjC1w` | writing engine; video + article (top) |
| `bellman-ford-dp` | algorithm walkthrough | 10 | 73 | 1,750 | 11:48 | `ww9MyNE16aI` | writing engine; video + article (top) |

## Per-project taste

### memento-pattern
- **Hook:** in a platform game you reach a campfire and the game remembers: die three rooms later and you wake up with the same health, spot and bag of items.
- **Analogy:** a coat check: you hand over your coat and get a ticket; the attendant keeps it safe but never looks in your pockets, and only the ticket holder gets the coat back (you = originator, coat = memento, attendant = caretaker).
- **Example:** `Game` (`x`, `health`, `List<Item> inventory`) and `SaveSlots` (a `Deque<Game.Save>`); public fields break on a rename, then a private record `Checkpoint` seen from outside only as the public marker interface `Game.Save` (reflection can bypass this: encapsulation, not security); the shared-list bug (the checkpoint stores the live `inventory`) is fixed by copying. Second: undo in a text editor with a private `Snapshot(text, cursor)` record, contrasted with Command-based undo. Skip it for huge or immutable state.
- **Catchphrase:** "Keep the ticket, not the coat."
- **Colours:** `Game` / originator C1 periwinkle, checkpoint / memento C4 lilac, `SaveSlots` / caretaker C5 teal, shared-list bug coral, fix green, campfire and outsiders sand; gold for annotations.
- **Arc:** hook → coat check → public-fields version → breaks → marker interface + private record → shared-list bug → three roles → memory cost → editor undo vs Command → "a getter for every field" myth / when to skip → recap. **Vs:** Command undo. **Code:** Java (`Game`, `Checkpoint`, `Save`, `SaveSlots`)

### bellman-ford-dp
- **Hook:** the pset graph (s→a 2, s→b 5, b→a −4, a→b 5, a→t 2): Dijkstra settles a at 2 and t at 4; the truth is 0/1/5/3.
- **Analogy:** a rail pass with i punches (the edge budget); an Escher staircase that keeps going down (a negative cycle).
- **Example:** the D₀–D₄ table; cutting the loop a,b,a out of s,a,b,a,t (5 → 4); the cycle sum 6 ≤ 6 + 1; a variant with a→b = 3 where a drops 1 → 0 in the extra round; two-array pseudocode ("read prev, not cur").
- **Catchphrase:** "n minus one rounds to answer. One more round to check."

## Already taken

Analogies, running examples and catchphrases used by a project here. Don't reuse them in a new one.

- rail pass with punches; Escher staircase (`bellman-ford-dp`)
- coat check and ticket; platform game campfire `Game` / `SaveSlots`; text-editor undo with `Snapshot` (`memento-pattern`)
- catchphrases: "Keep the ticket, not the coat." (`memento-pattern`); "n minus one rounds to answer. One more round to check." (`bellman-ford-dp`)

## Adding an entry (after every finished project)

1. Add a row to the **Projects** table.
2. Add a block under **Per-project taste** in this shape:

   ```text
   ### <slug>
   - **Hook:** …
   - **Analogy:** …
   - **Example:** … Second: …
   - **Catchphrase:** "…"
   - **Colours:** concept → hex
   - **Visuals:** recurring visuals (helper names)
   - **Arc:** scene names in order. **Vs:** … **Code:** language (main names)
   ```
3. Add its analogies and examples to **Already taken**, and note any new helper that should become shared.
4. Before a new outline: read **House style**, **Already taken** and the closest existing project's entry.
