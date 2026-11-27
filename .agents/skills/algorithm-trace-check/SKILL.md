---
name: algorithm-trace-check
description: Make every on-screen value in an algorithm or maths video provably correct: run the exact code shown on the exact input shown, find examples by search, and keep design facts consistent. Load when a project shows a step-by-step trace, a table of values, a data structure changing state, or any computed number (e.g. projects/bellman-ford-dp/check_trace.py), before writing its script, and after any edit to its code, input or animation states.
---

# Algorithm trace check

The risk unique to algorithm videos is a wrong value on screen: hand-written states drift from what the code
actually does. The fix is mechanical: the script and the scenes are built **from** a program that runs the shown
code, never from a hand trace. Worked example: `projects/bellman-ford-dp/check_trace.py`
(`python3 projects/bellman-ford-dp/check_trace.py`).

## Checklist

1. **Write and run the real code first** (writing-engine phase 2), in the language shown on screen. The on-screen code
   is a byte-identical copy from `outline.md`, and the checker runs that same code (transcribed line for line, or
   imported).
2. **Run it on the exact input shown** (same graph, same edge order, same keys, same start vertex) and print every
   value the video and article show: orders, stacks, tables, distances, times, counts, the final result.
3. **Assert them** and end with one all-OK line, so "done" is a command output. Re-run it after every change to the
   code, the input or the animation states.
4. **Compare every on-screen value with the output**, scene by scene: labels, table cells, margin notes, narration
   numbers, article tables.
5. **Record the design facts** (the input, the expected outputs, the key orderings) in `projects/<slug>/progress.md`
   (or the supervisor's `dev/<slug>-facts.md`) so later edits keep them consistent.

## Techniques that worked

| Need | Technique |
|---|---|
| Animation states that match the shown code exactly | Run the real implementation under `sys.settrace`: snapshot the structure after each line that changed it, label each step from the code's own `# case …` comments, read locals (`z`, `uncle`, `x`, `w`) for role tags, and check the invariants after every operation. The shown code needs no logging calls, and every render re-verifies |
| Examples that hit every case (all rotations, mirrors, delete cases) | Random search over input sequences until every case label appears, then over subsets for the remaining cases. Guessing misses mirror cases |
| An example that proves the key claim | Choose the input so the claim is visible (Kosaraju: pass 1 starts at a vertex chosen so the last-finishing vertex visibly lies in the source component) |
| Keys the voice can say | Remap keys to single-word numbers (10…80): order is all that matters, and two-word numbers fail the ASR check |
| Sentinel nodes (NIL) with stale parent pointers | Derive a NIL's on-screen position from its real neighbours (e.g. the grandparent); draw NIL boxes only where the step needs them |
| Recursion limits | Show an iterative version in Python, or call out the limit: recursive DFS breaks on large graphs |
| Tool reports you counted by hand | Label them "simplified" on screen and in the article; never present them as real output |

## Script and length

- A full trace plus "why it works" runs long: a two-pass algorithm with a full trace came to 11.4 min against an
  8–10 min target. Budget 2–3 extra minutes, or ask the user up front whether a shorter cut is preferred.
- Narrate symbols by role ("the distance from the source"), keep the notation on screen; single letters, "sub i" and
  decimals fail the ASR check (`voice-troubleshooting`).
- MathTex isn't seen by the overlap and readability checks: check every maths frame by eye (`render-qa`).
- For a supervisor: solve or source the algorithm yourself and give the worker the results (`supervising-workers`).
  The projects that came with solved traces needed no fact fixes.
