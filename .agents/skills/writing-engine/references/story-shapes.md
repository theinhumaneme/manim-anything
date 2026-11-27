# Story shapes

Pick the shape for the topic type; every section gets one job. The video ends on the catchphrase; the
article ends with actionable takeaways (when to use, a checklist), not a soft recap.

## Design pattern

Hook (a concrete puzzle) → everyday analogy and vocabulary → the naive solution, shown fairly → why it
breaks (a change request makes it worse) → **the key insight** (catchphrase) → building the pattern step by
step → anatomy and design choices → a second, realistic example → "X vs the commonly confused pattern" →
when to use it / when not → recap → catchphrase.

## Code smell

Hook → what it looks like → why it hurts (a change ripples) → how to spot it (a checklist) → the fix
(named refactoring, step by step) → a second example → confused with (a neighbouring smell) → when it's
acceptable → recap → catchphrase.

## Algorithm / data structure (beginners)

Hook (the failure the algorithm prevents, shown concretely) → the prerequisite, from scratch → why the
naive approach costs too much (numbers) → the rules or invariant (analogy carries it) → **why the rules
work** (a short, visual proof) → the core operation(s), one case at a time on tiny examples → a full trace
on one example that hits every case (states from running the real code) → the code, case by case → cost →
compared with the main alternative → real uses / when not → recap → catchphrase.

Each case: state the condition → show it on a tiny tree/array → apply the move → check the invariant →
replay with narration of the example. Mirrored cases: show one, then say "mirrored".

## Fundamental (language concept)

Hook (one line of code, surprising behaviour) → mental model (analogy) → what the compiler sees vs what
runs → the mechanism (tables, memory) → old code calling new code → what it does NOT apply to → the
commonly confused neighbour → recap → catchphrase.

## Pacing

- A typical lesson: 9–12 scenes, 45–60 clips, 1,150–1,300 words, ~8–9 minutes. Beginner-level algorithm
  videos run longer (one 18-scene tree walkthrough had 136 clips, ~3,060 words, ~20 minutes).
- Section cards between acts: title + subtitle (no numbers), held ≥ 0.3 s per word.
- One "aha" per act; give it a beat of silence or a slow reveal.
