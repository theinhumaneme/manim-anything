# Brainstorm: Memento

## Hooks
| # | Hook | Score | Notes |
|---|---|---|---|
| 1 | Platform game campfire checkpoints: who holds the save, and what may it see? | 5 | concrete, everyone knows it |
| 2 | Ctrl+Z in a text editor | 3 | taken by Command; used as the second example |
| 3 | `game.health = 999` | 3 | becomes the L4 evidence |

## Analogies
| # | Analogy | Fit | Familiar | Visual | Fresh | Notes |
|---|---|---|---|---|---|---|
| 1 | **Coat check: ticket, attendant never looks in pockets** | 5 | 5 | 5 | 5 | caretaker holds what it can't read |
| 2 | Safe-deposit box | 4 | 4 | 3 | 5 | bank has an inventory of contents; fits less |
| 3 | Sealed envelope in the post | 4 | 5 | 4 | 5 | fine, but no "restore" |
| 4 | Time capsule | 3 | 4 | 4 | 5 | restore doesn't fit |

## Examples
Platform game `Game` / `SaveSlots` (main); text-editor snapshot undo vs Command undo (second).

## Catchphrases
"Keep the ticket, not the coat." (chosen) · "Save it sealed." · "The owner packs it. The owner opens it."

## Key insight
The object that owns the state makes and reads the snapshot; the holder only keeps it.
