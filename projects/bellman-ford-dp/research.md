# Research: Bellman–Ford as Dynamic Programming

## Claims (every factual statement the lesson makes; empty Source = the checker fails)

| Claim | Where it's used (L#) | Source |
|---|---|---|
| Example graph s→a 2, s→b 5, b→a −4, a→b 5, a→t 2 has d = 0, 1, 5, 3; walk s→b→a→t weighs 3 | L1, L4 | CS 5800 Practice Set 6, Problem 1 statement; `check_trace.py` (ALL OK) |
| Dijkstra on this graph extracts s 0, a 2, t 4, b 5, so it finishes t at 4 (true 3) | L1 | CLRS 3rd ed. §24.3 DIJKSTRA (requires w ≥ 0); simulated in `check_trace.py` |
| Definition of D_i(v), D_0, conventions +∞ + c = +∞, min ∅ = +∞ | L2 | Practice Set 6, Problem 1 statement |
| Recurrence D_i(v) = min(D_{i−1}(v), min over (u,v) of D_{i−1}(u) + w(u,v)) and its two-inequality proof; D_i nonincreasing | L3 | the problem set solutions (not included); CLRS 3rd ed. §25.1 (same "at most m edges" recurrence, all pairs) |
| D table on the example: D1 = 0,2,5,∞; D2 = 0,1,5,4; D3 = 0,1,5,3; D4 = D3 | L4 | `check_trace.py` |
| A walk with ≥ n edges repeats a vertex (pigeonhole); cutting a nonnegative cycle never increases the weight; repeat until ≤ n − 1 edges; D_{n−1}(v) = d(v) | L5 | the problem set solutions (not included); CLRS 3rd ed. Lemma 24.2 / §24.1 |
| Walk s,a,b,a,t: 4 edges, weight 5, cycle a→b→a weight 1, cut walk s,a,t weight 4 | L5 | `check_trace.py` |
| Negative cycle reachable ⇔ D_n(v) < D_{n−1}(v) for some v; proof by summing D_{n−1}(v) ≤ D_{n−1}(u) + w(u,v) around a cycle | L6 | the problem set solutions (not included); CLRS 3rd ed. Lemma 24.6/Theorem 24.4 (same telescoping sum) |
| Reachable vertices have finite D_{n−1} (fewest-edge path is simple, ≤ n − 1 edges) | L6 | the problem set solutions (not included) |
| On cycle a,b,a with D3: 5 ≤ 1 + 5 and 1 ≤ 5 − 4; sum 6 ≤ 6 + 1 | L6 | `check_trace.py` |
| Penrose stairs: an impossible staircase that keeps descending yet loops back; drawn by M. C. Escher in "Ascending and Descending" (1960) | L6 | L. S. Penrose and R. Penrose, "Impossible objects: a special type of visual illusion", British Journal of Psychology 49 (1958); Escher, Ascending and Descending, 1960 lithograph |
| Variant a→b = 3: D1 = 0,2,5,∞; D2 = 0,1,5,4; D3 = 0,1,4,3; D4 = 0,0,4,3 → NEGATIVE_CYCLE | L7 | `check_trace.py` |
| Two-array pseudocode computes exactly D_i per round; O(n(n+m)) time, O(n) extra space | L8, L9 | the problem set solutions (not included); simulated line for line in `check_trace.py` |
| In-place updates may let one round use several new edges (values still valid walks, but not exactly D_i) | L8 | CLRS 3rd ed. §24.1 (in-place RELAX; analysis bounds by path-relaxation property, not exact D_i); reasoning from the recurrence |
| Dijkstra with a Fibonacci heap runs in O(m + n log n), nonnegative weights only | L9 | CLRS 3rd ed. §24.3 |
| Named after Richard Bellman and Lester Ford Jr. | L1 | CLRS 3rd ed. Chapter 24 notes (Bellman 1958; Ford 1956) |

## Misconceptions to address

- "Negative edges make shortest paths undefined" → only a reachable negative cycle does; the example has a
  negative edge and a clean answer (L1, L10).
- "Reading the newest values (in place) is the same proof" → the proof of (c) compares exact rows D_n and
  D_{n−1}; the two-array version computes exactly those (L8).
- "∞ terms can cancel in the sum" → the sum argument needs finite values; reachable vertices are finite (L6).

## Commonly confused with

- Dijkstra: greedy, settles each vertex once, faster, but needs nonnegative weights (L1, L9).

## Code

- Pseudocode from the problem set solutions (not included), lightly cleaned in `outline.md`. Transcribed line for line
  into Python in `check_trace.py` and run on both graphs shown (output: ALL OK).
