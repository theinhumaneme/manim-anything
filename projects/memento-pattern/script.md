---
slug: memento-pattern
title: Memento
target_minutes: 8.25
speaker: aiden
language: English
instruct: A friendly, clear tech educator explaining a programming idea. Warm and curious, moderate pace, natural pauses between sentences. Enunciate every word clearly and fully; do not swallow or skip words.
numbers: {"999": "nine hundred ninety nine"}
---

## S1Hook · The campfire
L: L1

### s1_a
> In a platform game, you reach a campfire, and the game remembers. Die three rooms later, and you wake up at the campfire, with the same health, the same spot, the same bag of items.
- @"campfire": a level strip with a campfire (sand) and the player figure beside it
- @"remembers": a state card "position · health · bag" appears (periwinkle)
- @"Die": the figure at the far end of the strip gets a coral cross
- @"wake up": the figure is back at the campfire (green)
on-screen: position · health · bag

### s1_b
> So the game has to save its own state, and give it back later. Something has to hold on to those saves.
- @"its own state": chip "Game" (C1) on the state card
- @"hold on": a dashed box with a question mark
on-screen: Game · ?

### s1_c
> Who should hold them, and how much should that holder be allowed to see?
- @"how much": the question mark grows beside an eye chip
on-screen: how much may the holder see?

### s1_d
> There's a pattern for exactly this, and it's called memento.
- @"memento": title card "Memento", subtitle "Keep the ticket, not the coat.", with the mark
on-screen: Memento · Keep the ticket, not the coat.

## S2CoatCheck · A coat check
L: L2

### s2_a
> Think of a coat check. You hand over your coat, and you get a ticket. The attendant hangs it up somewhere safe.
- @start: section card "A coat check", subtitle "keep the ticket, not the coat"
- @"hand over your coat": a coat (C1) slides to a counter with an attendant box (C5)
- @"ticket": a ticket chip appears
on-screen: A coat check · keep the ticket, not the coat

### s2_b
> The attendant never looks in your pockets. All they do is keep the coat, and hand it back to whoever shows the ticket.
- @"never looks": a crossed-out eye over the coat
- @"keep the coat": the coat moves onto the rack
on-screen: never looks in the pockets

### s2_c
> Only you, with the ticket, get your own coat back, just as you left it. And the attendant never needed to know what was inside.
- @"get your own coat back": the coat returns to you (green)
- @"never needed to know": dim note "no need to know what's inside"
on-screen: no need to know what's inside

### s2_d
> In code, you are the originator, the object whose state matters. The coat is the memento, a snapshot of that state. The attendant is the caretaker.
- @"originator": chip "you → originator" (C1)
- @"memento": chip "coat → memento" (C4)
- @"caretaker": chip "attendant → caretaker" (C5)
on-screen: you → originator · coat → memento · attendant → caretaker

### s2_e
> The caretaker holds something it can't read. That's the whole trick.
- @"can't read": margin note "held, never read" (gold)
on-screen: held, never read

## S3Naive · The obvious version
L: L3

### s3_a
> Here's the obvious version. Make the game's fields public, so a save slots class can reach them.
- @start: section card "The obvious version", subtitle "open the fields, copy them out"
- @"public": CODE_NAIVE_GAME reveals
on-screen: The obvious version · open the fields, copy them out

### s3_b
> Save slots copies the position, the health and the items out. To restore, it writes them straight back.
- @"copies": CODE_NAIVE_SLOTS reveals; code_bar on the three save lines
- @"writes them straight back": code_bar on the three restore lines
on-screen: (none)

### s3_c
> It's short, and it works. For one small game, that's fair.
- @"it works": margin note "short, and it works" (green)
on-screen: short, and it works

## S4WhyItBreaks · Why it breaks
L: L4

### s4_a
> Then the team renames health, or splits it in two. Save slots stops compiling, and so does every other class that reached into the game.
- @start: section card "Why it breaks", subtitle "everyone knows how the game stores itself"
- @"renames": diagram: Game box with x, health, inventory rows; SaveSlots box (teal) reading them; health row swaps to "hp"
- @"stops compiling": SaveSlots turns coral
on-screen: Why it breaks · everyone knows how the game stores itself

### s4_b
> Worse, anything can write to those fields. One line sets health to nine hundred ninety nine, and nothing objects.
- @"One line": a cheat box (dim) with an arrow to health and the chip "game.health = 999"
on-screen: game.health = 999

### s4_c
> The real problem is where the knowledge lives. Save slots now knows exactly how the game keeps its state.
- @"knows exactly": note under SaveSlots "knows how Game stores itself" (coral)
on-screen: knows how Game stores itself

### s4_d
> Public fields give save slots what it needs. They give everyone else the same access.
- @"everyone else": chip "public fields: open to everyone" (coral)
on-screen: public fields: open to everyone

## S5Insight · The game saves itself
L: L5

### s5_a
> So let the game save itself. It already knows its own fields, private or not, so it can pack them into a snapshot.
- @start: section card "The key idea", subtitle "the owner packs it"
- @"its own fields": Game box (C1) with three private rows, each with a padlock
- @"snapshot": a sealed snapshot box (C4) with a padlock slides out of Game
on-screen: The key idea · the owner packs it

### s5_b
> The game hands that snapshot to save slots, which has no idea what's inside. All it can do is keep it.
- @"hands": the snapshot moves to SaveSlots (C5)
- @"no idea": dim note "can't look inside"
on-screen: can't look inside

### s5_c
> Later, save slots hands the snapshot back, and the game unpacks it. Only the game can read what the game wrote.
- @"hands the snapshot back": the snapshot returns to Game
- @"unpacks": the three rows flash to restored values (green)
- @"Only the game": pen_box around Game
on-screen: only the game can read what the game wrote

### s5_d
> The pattern's intent is to capture an object's state so you can roll it back, without breaking encapsulation.
- @"capture": serif caption "capture the state, roll it back, keep encapsulation"
on-screen: capture the state, roll it back, keep encapsulation

### s5_e
> Keep the ticket, not the coat.
- @"ticket": catchphrase "Keep the ticket, not the coat." (serif); pen_underline under "ticket"
on-screen: Keep the ticket, not the coat.

## S6Build · Building it
L: L6

### s6_a
> Start inside the game. A public interface called save has no methods at all. It's just a name the outside world can hold.
- @start: section card "Building it", subtitle "the game, then the holder"
- @"public interface": CODE_TYPES reveals; code_bar on the interface line
on-screen: Building it · the game, then the holder

### s6_b
> The snapshot itself is a private record called checkpoint. It holds the position, the health and a list of items, and it implements save.
- @"private record": code_bar on the record line
- @"implements save": tok_line under implements Save
on-screen: (none)

### s6_c
> Private means only the game's own code can name it. Outside code can hold a save, but it can't even write the word checkpoint.
- @"only the game's own code": margin note "only Game can name Checkpoint" (green)
- @"hold a save": dim note "outside: just a Save"
on-screen: only Game can name Checkpoint · outside: just a Save

### s6_d
> The save method packs the fields into a checkpoint, and hands it back as a save. Keep an eye on the list line.
- @start: CODE_SAVE reveals
- @"packs the fields": code_bar on the return line
- @"list line": coral underline under inventory
on-screen: (none)

### s6_e
> Restore takes a save and checks it really is a checkpoint. If it is, the game copies the fields back in.
- @start: CODE_RESTORE reveals
- @"checks": code_bar on the instanceof lines
- @"copies the fields back": code_bar on the three assignments
on-screen: (none)

### s6_f
> The caretaker is plain. Save slots keeps a stack of saves. Checkpoint pushes a new one, and restore last looks at the front and hands it back.
- @start: CODE_SLOTS reveals (teal tab "SaveSlots")
- @"pushes": code_bar on the push line
- @"looks at the front": code_bar on the peek line
on-screen: SaveSlots

### s6_g
> It never opens a save, and it couldn't. It only knows the save type, and that type has no methods.
- @"couldn't": margin note "a Save has no methods" (green)
on-screen: a Save has no methods

### s6_h
> At a campfire, call checkpoint. After a death, call restore last. The game is back at the fire.
- @start: CODE_USE reveals
- @"restore last": code_bar on the restore line
on-screen: (none)

### s6_i
> Notice what the game exposes. No field at all, only two methods, save and restore.
- @"No field": dim note "Game exposes: save(), restore()"
on-screen: Game exposes: save(), restore()

## S7ShallowDeep · Shallow or deep
L: L7

### s7_a
> Now look at that list line. The checkpoint holds the very same list the game is still using.
- @start: section card "Shallow or deep", subtitle "what does the snapshot share?"
- @"same list": diagram: Game and Checkpoint both point at one bag node "sword" (teal); coral bar on CODE_SAVE return line (code shown small)
on-screen: Shallow or deep · what does the snapshot share?

### s7_b
> Save at the campfire with a sword. Pick up a key, then die. Restore, and the key is still in the bag, because the snapshot's list changed along with the game's.
- @"pick up a key": a key chip joins the shared bag
- @"key is still in the bag": Checkpoint box turns coral; label "restored: sword and key"
on-screen: restored: sword and key

### s7_c
> The fix is to copy the list when you save. The list copy method makes a copy that nobody can modify, so later pickups can't touch the snapshot.
- @"copy the list": CODE_SAVE_FIX reveals (green tab "fixed"); Checkpoint gets its own bag (green)
- @"nobody can modify": margin note "unmodifiable copy" (green)
on-screen: unmodifiable copy

### s7_d
> On restore, the game copies once more, into a fresh list it is free to change. Copy in, and copy out.
- @"copies once more": CODE_RESTORE reveals with a green bar on the inventory line
- @"Copy in": chip "copy in" and "copy out" (green)
on-screen: copy in · copy out

### s7_e
> That's the shallow and deep trap from the prototype article. Here the items are immutable records, so copying the list is deep enough.
- @"prototype article": chip "see Prototype: shallow vs deep" (dim)
- @"immutable records": CODE_ITEM chip
on-screen: see Prototype: shallow vs deep

### s7_f
> A good rule: copy any part that can change, and share the parts that can't.
- @"can change": chip "mutable: copy it" (green)
- @"can't": chip "immutable: share it" (dim)
on-screen: mutable: copy it · immutable: share it

## S8Anatomy · Anatomy
L: L8

### s8_a
> Three roles. The originator is the game, which creates snapshots and restores from them. The memento is the checkpoint. The caretaker is save slots.
- @start: section card "Anatomy", subtitle "three roles, two views"
- @"originator": UML class Game (C1) with tag "originator"
- @"memento": Checkpoint (C4) and Save interface (C4) with tag "memento"
- @"caretaker": SaveSlots (C5) with tag "caretaker"
on-screen: Anatomy · three roles, two views
on-screen: Game · Checkpoint · Save · SaveSlots

### s8_b
> From outside, the memento is only the save type, a narrow view with nothing in it. Inside the game, the checkpoint is wide open.
- @"narrow view": note "SaveSlots sees: Save (narrow)" (teal)
- @"wide open": note "Game sees: Checkpoint (wide)" (periwinkle)
on-screen: SaveSlots sees: Save · Game sees: Checkpoint

### s8_c
> A record can't change after it's built, and its list is unmodifiable, so a checkpoint stays exactly as taken.
- @"can't change": margin note "a checkpoint can't change" (green)
on-screen: a checkpoint can't change

### s8_d
> To keep saves across restarts, Java serialization can write a memento to a file, as long as everything inside it is serializable.
- @"serialization": chip "Serializable: write a memento to a file" (dim)
on-screen: Serializable: write a memento to a file

## S9Cost · What it costs
L: L9

### s9_a
> Snapshots aren't free. Every checkpoint holds a copy of the state, so take them too often and memory fills up.
- @start: section card "What it costs", subtitle "every snapshot is memory"
- @"holds a copy": a growing stack of checkpoint blocks (C4)
on-screen: What it costs · every snapshot is memory

### s9_b
> Three ways to keep it in check. First, limit the history, and drop the oldest save when there are too many.
- @"limit the history": CODE_CAPPED reveals; code_bar on the removeLast lines; the stack stops at three blocks
on-screen: limit the history

### s9_c
> Second, store only what changed since the last snapshot. Third, snapshot only the fields that actually change.
- @"only what changed": chip "store diffs" (C4)
- @"actually change": chip "snapshot what changes" (C4)
on-screen: store diffs · snapshot what changes

### s9_d
> Each one buys memory with more code.
- @"more code": note "less memory, more code" (gold)
on-screen: less memory, more code

### s9_e
> And the caretaker has a chore too. It should drop saves it will never restore.
- @"drop saves": chip "drop saves nobody will restore" (dim)
on-screen: drop saves nobody will restore

## S10Editor · Undo in an editor
L: L10

### s10_a
> A second example: undo in a text editor. Before every edit, the editor pushes a snapshot of the text and the cursor.
- @start: section card "Undo in an editor", subtitle "snapshots, or commands?"
- @"pushes a snapshot": CODE_EDITOR reveals; code_bar on the push line
on-screen: Undo in an editor · snapshots, or commands?

### s10_b
> Undo pops the last snapshot and puts it back. The snapshot is a private record, so only the editor can read it.
- @"pops": code_bar on the undo body
- @"private record": tok_line under private record
on-screen: (none)

### s10_c
> Strings never change, so a snapshot can simply keep the old string. But every edit then keeps the whole document again.
- @"simply keep": margin note "immutable text: keep the old string" (green)
- @"whole document": margin note "but the whole document, every edit" (coral)
on-screen: immutable text: keep the old string · the whole document, every edit

### s10_d
> The command pattern solves the same problem another way. It stores each edit and how to reverse it, like insert this word here, and delete it again.
- @"command pattern": two rows: "snapshots: the whole state, per edit" and "commands: the edit and its inverse"
- @"reverse it": example chips "insert word at 4" and "delete word at 4"
on-screen: snapshots: the whole state, per edit · commands: the edit and its inverse

### s10_e
> Snapshots are simpler, and work for any change. Commands take less room when the document is big.
- @"simpler": note "snapshots: simpler, any change" (green)
- @"less room": note "commands: smaller for big state" (green)
on-screen: snapshots: simpler, any change · commands: smaller for big state

## S11MixUp · The mix-up
L: L11

### s11_a
> A common mix up: a memento is just a getter for every field.
- @start: section card "The mix-up", subtitle "not a getter for every field"
- @"getter for every field": chip "memento = getters for every field" struck through (coral)
on-screen: The mix-up · not a getter for every field

### s11_b
> That's the obvious version again, with extra steps. If save slots can read every field, encapsulation is gone.
- @"extra steps": chip "getX, getHealth, getInventory" (coral)
- @"encapsulation is gone": dim note "readable by everyone"
on-screen: getX, getHealth, getInventory

### s11_c
> The point is that the originator makes the memento, and the originator reads it. Nobody else can.
- @"originator makes": chip "Game makes it. Game reads it." (green)
on-screen: Game makes it. Game reads it.

## S12WhenNot · When not to use it
L: L12

### s12_a
> When should you skip it? If the state is huge, whole copies get expensive. Use commands or diffs instead.
- @start: section card "When not to", subtitle "snapshots are not always the answer"
- @"huge": chip "huge state: commands or diffs" (coral)
on-screen: When not to · snapshots are not always the answer

### s12_b
> If the state is already immutable, just keep the old reference. That's a snapshot for free.
- @"immutable": chip "immutable: keep the old reference" (green)
on-screen: immutable: keep the old reference

### s12_c
> And if the state includes things outside the program, like open files or network connections, a snapshot can't capture them.
- @"outside the program": chip "files, sockets: not in a snapshot" (coral)
on-screen: files, sockets: not in a snapshot

## S13Recap · Recap
L: L13

### s13_a
> Let's put it together. The game packs its own state into a snapshot, and only the game can read it.
- @start: recap heading "Memento" (serif)
- @"packs": item 1 "the game packs its own state"
- @"only the game": item 2 "only the game reads it"
on-screen: the game packs its own state · only the game reads it

### s13_b
> Save slots keeps snapshots it can't read. Copy whatever can change, and keep the history short.
- @"keeps snapshots": item 3 "save slots keeps them, unread"
- @"copy whatever": item 4 "copy what can change, keep history short"
on-screen: save slots keeps them, unread · copy what can change, keep history short

### s13_c
> Skip it for huge state, immutable state, or things outside the program.
- @"Skip it": item 5 "skip it: huge, immutable, outside state"
on-screen: skip it: huge, immutable, outside state

### s13_d
> Keep the ticket, not the coat.
- @"ticket": the list leaves; catchphrase "Keep the ticket, not the coat." (serif); pen_underline; then the mark alone
on-screen: Keep the ticket, not the coat.
