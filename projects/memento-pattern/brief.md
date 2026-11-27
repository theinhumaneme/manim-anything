# Brief: Memento

- **Slug:** `memento-pattern` · design-pattern explainer (title "Memento")
- **Outputs (user, final):** video + article (`article.md`, video linked at the top) · 4K only (supervisor exports)
- **Audience:** intermediate Java developers; Java 17+; narrator aiden
- **Target length:** 8-8.5 minutes (1,150-1,250 narration words)
- **After watching, the viewer can:** save and restore an object's state through a snapshot only the object can read, hold it in a
  caretaker that never looks inside, copy mutable parts so a snapshot doesn't change later, bound the memory cost, compare snapshot
  undo with command undo, and say when not to use it.
- **Closest lessons:** `prototype-pattern` (shallow vs deep; link), `command-pattern` (undo; link).
- **Not available (Already taken):** photocopied form, camera and lenses, translator, wedding planner, plug adapters, chess sets,
  recipe cards, audio guide, expediter, assistant on the phone, inspector's binder, sign-up sheet, mascots, whiteboard.
- **Constraints:** hook = platform game campfire checkpoints; analogy = coat check (ticket, attendant never looks in pockets);
  roles Originator `Game`, Memento (private record `Checkpoint` seen outside only as `Game.Save`), Caretaker `SaveSlots`.
  Misconception "a memento is just getters for every field". Catchphrase "Keep the ticket, not the coat."
