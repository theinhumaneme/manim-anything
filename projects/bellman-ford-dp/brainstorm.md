# Brainstorm: Bellman–Ford as Dynamic Programming

Score 1–5: fit (maps every part, including the failure), familiar, visual, fresh (not in Already taken).

## Hooks

| # | Hook | Score | Notes |
|---|---|---|---|
| 1 | The pset graph: the direct edge to a costs 2, the detour through b costs 1; Dijkstra finishes t at 4, the truth is 3 | 5 | uses the pset's own example (user ask); concrete failing answer |
| 2 | "Your shortest-path code returned 4. The answer is 3." (no graph first) | 3 | punchy but abstract until the graph appears |
| 3 | A loop that gets cheaper every lap: what is the shortest path now? | 3 | better kept for part (c) |

## Analogies

| # | Analogy | Fit | Familiar | Visual | Fresh | Notes |
|---|---|---|---|---|---|---|
| 1 | Rail pass with i punches (D_i = cheapest trip before the pass runs out) + Penrose/Escher staircase for a negative cycle | 4 | 4 | 5 | 5 | punches = edge budget; the staircase maps "every step down, back at the start" exactly |
| 2 | Rumour spreading one hop per round | 3 | 4 | 3 | 4 | explains rounds, not the min or the cycle |
| 3 | Elevation hiking (weight = climb, downhill = negative) | 3 | 4 | 4 | 4 | cycles of pure downhill are impossible on real terrain, which weakens it |
| 4 | Road trip with tolls and rebates | 4 | 5 | 4 | 1 | roads/tolls taken (red-black tree, Kosaraju) |

## Running examples

| # | Example | Why |
|---|---|---|
| 1 | The pset graph s, a, b, t (d = 0, 1, 5, 3) | user decision; tiny, has a negative edge, needs 3 rounds |
| 2 (second) | Same graph with a→b changed 5 → 3 (cycle a,b,a = −1); the drop appears in round 4 | one changed number keeps the picture familiar; check_trace.py confirms the only drop is a: 1 → 0 |

## Catchphrases

1. "n minus one rounds to answer. One more round to check."
2. "Name the last edge. Cut the loop. Sum the cycle."
3. "Every walk ends somewhere."

## Key insight

D_i only reads D_{i−1}, a cheapest walk never needs a loop unless the loop is negative, and so one extra
round is both enough and a detector. The viewer hits it at the end of part (c) and in the visible drop (L7).

## Decision

- **Hook:** #1, because the user asked for the pset's own example and it produces a wrong number from a known algorithm.
- **Analogy:** #1, the punch card for the budget and the Escher staircase for the negative cycle; fresh and visual.
- **Examples:** #1 + #2: the same graph keeps the viewer oriented; one edited weight shows the detector firing.
- **Catchphrase:** #1 ("…One more round to check."); #2 becomes the recap's quiz moves.
