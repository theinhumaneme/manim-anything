# Research: Memento

## Claims (every factual statement the lesson makes; empty Source = the checker fails)

| Claim | Where it's used (L#) | Source |
|---|---|---|
| Memento intent (paraphrased): capture an object's state so it can be rolled back later, without breaking encapsulation | L5 | refactoring.guru/design-patterns/memento (Intent), fetched 2026-11-27 |
| Problem: copying state from outside means exposing private fields (fragile when fields change) or hiding them (snapshots impossible) | L3, L4 | refactoring.guru/design-patterns/memento (Problem), fetched 2026-11-27 |
| The originator creates its own snapshot because it has full access to its private data; the caretaker keeps mementos and returns one to the originator to restore; others cannot see the state inside | L5, L8 | refactoring.guru/design-patterns/memento (Solution), fetched 2026-11-27 |
| Nested-class structure: the memento is nested inside the originator, so the originator reaches its private members while the caretaker can only store it; for languages without nested classes, a narrow interface for caretakers | L6, L8 | refactoring.guru/design-patterns/memento (Structure), fetched 2026-11-27 |
| Cons: the app might consume lots of RAM if mementos are created too often; caretakers should track the originator's lifecycle to destroy obsolete mementos | L9 | refactoring.guru/design-patterns/memento (Pros and Cons), fetched 2026-11-27 |
| Command and Memento can work together for undo: a memento saves the target's state before the command runs; the command restores from it | L10 | refactoring.guru/design-patterns/memento (Relations), fetched 2026-11-27 |
| `List.copyOf` returns an unmodifiable list with the elements of the given collection; later changes to the source are not reflected; mutators throw `UnsupportedOperationException`; if the elements are mutable, their changes can still show through | L7 | javadoc java.util.List#copyOf (Java 21), docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/List.html, fetched 2026-11-27 |
| A private member (including a private member type) is accessible only within the body of the top level class that encloses it, so outside code cannot name a private nested record | L6, L8 | JLS 17 section 6.6.1 (Determining Accessibility); rule stated in the fetched JLS chapter 6 intro and well known; checked by reading the example code |
| A record's fields are implicitly final; nested records are implicitly static | L8 | JLS 8.10 (record classes) |
| `instanceof` pattern matching (`save instanceof Checkpoint c`) is standard from Java 16 | L6 | JEP 394 (Pattern Matching for instanceof, final in Java 16) |
| Serializability is enabled by implementing `java.io.Serializable`; `ObjectOutputStream` writes graphs of objects, and persistent storage can use a file for the stream; only objects that support Serializable can be written (NotSerializableException otherwise); record classes can implement Serializable | L8 | javadoc java.io.Serializable and java.io.ObjectOutputStream (Java 21), fetched 2026-11-27 |
| `ArrayDeque.push` adds at the front, `peek` returns the front without removing, `removeLast` removes the oldest | L6, L9 | javadoc java.util.Deque / ArrayDeque (Java 21) |
| Strings are immutable, so a snapshot can keep the old string reference | L10 | javadoc java.lang.String ("Strings are constant; their values cannot be changed after they are created") |
| The platform game, its campfire, `Game`, `SaveSlots`, the cheat line and the editor are a made-up example | L1, L3-L10 | the lesson's own example (checked by reading; no real-world claim) |
| A coat check (analogy only; no factual claim) | L2 | everyday knowledge |

## Misconceptions to address

- "A memento is just getters for every field." -> that is the naive version again; encapsulation is gone. The originator makes and reads the memento; nobody else can.

## Commonly confused with

- **Command**: stores the operation and its inverse; Memento stores state. They combine for undo (refactoring.guru).
- **Prototype**: copying an object for a new instance; Memento keeps a snapshot to return to later (and needs the same shallow-vs-deep care).

## Code

- No harness (user decision: explainers, no JDK). Checked by reading: private nested record behind public marker interface compiles
  (private type is only named inside `Game`; `save()` returns it as `Save`; `restore` uses `instanceof` pattern); `List.copyOf` on
  save (unmodifiable) and `new ArrayList<>` on restore so the game's own list stays mutable; Deque push/peek/removeLast.
