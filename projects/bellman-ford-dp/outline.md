# Lesson outline: Bellman–Ford as Dynamic Programming

- **Slug**: `bellman-ford-dp` · **Outputs**: video + article (`article.md`, video linked at the top)
- **Video**: YouTube `ww9MyNE16aI` (https://youtu.be/ww9MyNE16aI) · `projects/bellman-ford-dp/video.py`, `script.md`, `scenes.md`
- **Audience**: graduate algorithms students (CS 5800), quiz prep; ~12 min · **Narrator**: Aiden · 4K only
- **Source**: CS 5800 Practice Set 6, Problem 1 (optional, ungraded; AI use encouraged). Maths: the problem set solutions (not included).
  Every on-screen value is checked by `check_trace.py` (runs the pseudocode below on both graphs).
- **Code language**: pseudocode (`CodeBlock(language="text")`) · **Video placement in article**: top
- **Catchphrase**: "n minus one rounds to answer. One more round to check." (on screen: "n − 1 rounds to answer. One more round to check.")
  Quiz moves (recap): "Name the last edge." (a) · "Pigeonhole, then cut the loop." (b) · "Sum around the cycle. The D's cancel." (c) · "Each row reads one row: keep two." (d)
- **Running example**: the pset graph s→a 2, s→b 5, b→a −4, a→b 5, a→t 2 (n = 4, m = 5); d = 0, 1, 5, 3.
  Second example: the same graph with **a→b = 3** (cycle a→b→a weighs −1); round 4 drops a from 1 to 0.
- **Analogy**: **a rail pass with i punches** (each edge ridden punches one hole; D_i(v) = cheapest trip to v before the pass runs out),
  and **the Escher staircase** (Penrose stairs: every step goes down, yet the loop returns to the start) for a negative cycle.
- **Colours**: vertices cream on panel; `prev` / row i−1 C5 teal `#6FB3C2`; `cur` / row i C4 lilac `#C39AD8`; the last edge u→v and
  the trace pointer pen gold; final distances / "no drop" green `#7DBFA0`; negative cycle and drops coral `#E58A78`;
  recurrence / definitions C1 periwinkle `#97A6EC`; Dijkstra blue-grey `#8FA0B8`.
  Mermaid: `hl` last edge, `good` distances, `bad` negative cycle, `c5` prev, `c4` cur, `muted` cut parts.

Notation shown on screen (MathTex): D_i(v), w(u,v), d(v), +∞, D_{n−1}, D_n. Narration says "D sub i of v", "w of u v",
"D sub n minus one", "O of n times n plus m".

---

## L1: A negative edge (hook)

- **Point**: the pset graph has one negative edge, b→a = −4. The direct edge to a costs 2, but s→b→a costs 5 − 4 = 1. Dijkstra settles a at 2 and
  finishes t at 4; the true distances are 0, 1, 5, 3 (s→b→a→t = 5 − 4 + 2 = 3). The problem asks for the distances, or NEGATIVE_CYCLE if a negative
  cycle is reachable from s. We build Bellman–Ford (Bellman, Ford) as a dynamic program, one part at a time: question, how to think, answer.
- **Analogy**: none yet (the puzzle).
- **Example**: the pset graph.
- **Code**: none.
- **Visual**: the graph (s left, a top, b bottom, t right) with weight labels; −4 circled; direct edge vs detour lit; Dijkstra margin note
  "Dijkstra: a = 2, t = 4 ✗"; green distance labels 0/1/5/3; title card; four part chips (a) recurrence (b) n − 1 edges (c) negative cycles (d) pseudocode.
- **Takeaway**: negative edges break greedy shortcuts, not the question.

## L2: The subproblem (definition, rail-pass analogy)

- **Point**: D_i(v) = minimum weight of an s-to-v walk using at most i edges (+∞ if none). Rail pass with i punches: each edge ridden punches a hole.
  D_0(s) = 0 (empty walk), D_0(v) = +∞ otherwise. Conventions: +∞ + c = +∞; min ∅ = +∞. Walks may repeat vertices, which matters for negative cycles.
- **Analogy**: rail pass with i punches.
- **Example**: row D_0 = 0, ∞, ∞, ∞.
- **Code**: none.
- **Visual**: MathTex definition; a punch card with i holes; the table header s a b t and row D_0; conventions as two short formulas; a loop arrow a→b→a.
- **Takeaway**: the subproblem adds an edge budget to the question.

## L3: Part (a): the recurrence

- **Point**: question: give a recurrence for D_i(v), i ≥ 1. How to think: how does the best walk end? Either it uses at most i − 1 edges (D_{i−1}(v)),
  or it uses exactly i and ends with an edge u→v after a walk to u with at most i − 1 edges (D_{i−1}(u) + w(u,v)).
  $$D_i(v) = \min\Big( D_{i-1}(v),\ \min_{(u,v)\in E} \big(D_{i-1}(u) + w(u,v)\big) \Big)$$
  Proof by two inequalities: every walk with ≤ i edges is in one of the cases (≥); every term on the right is the weight of a real walk with ≤ i edges,
  and +∞ terms never win (≤). Free fact: D_i(v) ≤ D_{i−1}(v), nonincreasing in i.
- **Analogy**: the last punch on the pass.
- **Example**: none (general).
- **Code**: none.
- **Visual**: serif question; two branches; the last edge u→v in gold; recurrence assembles; "≥" and "≤" labels; margin note "D_i(v) ≤ D_{i−1}(v)";
  quiz tip card "Name the last edge."
- **Takeaway**: name the last edge.

## L4: The table on the example

- **Point**: fill D_0…D_4 on the pset graph. D_1 = 0, 2, 5, ∞; D_2 = 0, 1, 5, 4 (a from b: 5 − 4; t: 2 + 2); D_3 = 0, 1, 5, 3 (t: 1 + 2);
  D_4 = D_3 (round n changes nothing). Answer: 0, 1, 5, 3. Each row reads only the row above.
- **Analogy**: one more punch per row.
- **Example**: the pset graph.
- **Code**: none.
- **Visual**: graph left, table right (rows D_0…D_4, columns s a b t); a gold pointer walks the rows; the edge that improves a cell lights;
  changed cells lilac then settle; D_3 boxed green; pen arrow from row 2 to row 3; margin note "each row reads only the row above".
- **Takeaway**: the table settles by row n − 1, and row n only confirms it.

| | s | a | b | t |
|---|---|---|---|---|
| D_0 | 0 | ∞ | ∞ | ∞ |
| D_1 | 0 | 2 | 5 | ∞ |
| D_2 | 0 | 1 | 5 | 4 |
| D_3 | 0 | 1 | 5 | 3 |
| D_4 | 0 | 1 | 5 | 3 |

## L5: Part (b): n − 1 edges are enough (cut the loop)

- **Point**: question: if no negative cycle is reachable from s, show every reachable vertex has a shortest walk with ≤ n − 1 edges and conclude
  D_{n−1}(v) = d(v). How to think: pigeonhole: a walk with k ≥ n edges lists k + 1 ≥ n + 1 vertices, so one repeats. Example walk s, a, b, a, t
  (4 edges, weight 5): between the two a's sits the cycle a→b→a (weight 1). Cut it: s, a, t is still a walk to t, fewer edges, weight 5 − 1 = 4.
  The cycle is reachable (the walk passed through it), so w(C) ≥ 0 and cutting never makes a walk heavier. Each cut removes ≥ 1 edge, so it stops
  with ≤ n − 1 edges. So every walk to v weighs ≥ some short walk ≥ D_{n−1}(v); finitely many short walks, so the minimum is achieved by a real walk.
  A lower bound that is achieved is the minimum: D_{n−1}(v) = d(v), +∞ if unreachable.
- **Analogy**: a trip that passes the same station twice can skip the loop between the visits.
- **Example**: s, a, b, a, t → s, a, t.
- **Code**: none.
- **Visual**: walk as a row of vertex chips; pen circles on the two a's; cycle segment boxed then slid out; weights 5 → 4; brace "≤ n − 1 edges";
  MathTex D_{n−1}(v) = d(v) boxed green; quiz tip card "Pigeonhole, then cut the loop."
- **Takeaway**: with no negative cycle, loops only cost, so short walks are enough.

## L6: Part (c): one more round (the detector)

- **Point**: question: prove a negative cycle is reachable from s ⇔ D_n(v) < D_{n−1}(v) for some v. Escher staircase: every step goes down, yet the
  loop returns to the start, and the next lap is lower still: distances with no floor. Two directions.
  (⇐, contrapositive) No reachable negative cycle ⇒ by (b) D_{n−1} is the minimum over all walks; D_n is a minimum over a subset, so D_n ≥ D_{n−1};
  and D_n ≤ D_{n−1} by (a). Nothing drops.
  (⇒, contrapositive) Nothing drops ⇒ for every edge u→v, D_{n−1}(v) = D_n(v) ≤ D_{n−1}(u) + w(u,v). Reachable vertices have finite values (a
  fewest-edge path is simple, ≤ n − 1 edges), so no ∞ − ∞. Sum around any reachable cycle C: the D terms are the same vertices on both sides and
  cancel, leaving 0 ≤ w(C). On the example cycle a, b, a with D_3: 5 ≤ 1 + 5 and 1 ≤ 5 − 4; sum 6 ≤ 6 + 1, so 0 ≤ 1.
  $$\sum_{j=1}^{k} D_{n-1}(v_j) \le \sum_{j=1}^{k} D_{n-1}(v_{j-1}) + \sum_{j=1}^{k} w(v_{j-1}, v_j)$$
- **Analogy**: the Escher staircase.
- **Example**: cycle a, b, a in the pset graph.
- **Code**: none.
- **Visual**: MathTex statement; new: a Penrose-stair loop sketch with a sinking counter; two direction arrows "⇐" "⇒"; per-edge inequalities;
  their sum, D terms struck through; "0 ≤ w(C)"; margin note "reachable ⇒ finite"; quiz tip card "Sum around the cycle. The D's cancel."
- **Takeaway**: one extra round is a negative-cycle detector.

## L7: Watching the drop (second example)

- **Point**: change a→b to 3: the cycle a, b, a weighs 3 − 4 = −1. Rows 1–2 match the old table; row 3 improves b to 4 (through a: 1 + 3);
  row 4 (the extra round) drops a from 1 to 0 by going around the cycle once more. Any drop ⇒ NEGATIVE_CYCLE. More rounds keep sinking.
- **Analogy**: the staircase, in numbers.
- **Example**: variant graph.
- **Code**: none.
- **Visual**: the graph with "3" circled on a→b, cycle coral; table rows D_0…D_4 (values below); a's D_4 cell coral with a pen circle;
  label "return NEGATIVE_CYCLE"; the staircase icon beside the table.
- **Takeaway**: a drop in round n is the alarm.

| | s | a | b | t |
|---|---|---|---|---|
| D_0 | 0 | ∞ | ∞ | ∞ |
| D_1 | 0 | 2 | 5 | ∞ |
| D_2 | 0 | 1 | 5 | 4 |
| D_3 | 0 | 1 | 4 | 3 |
| D_4 | 0 | 0 | 4 | 3 |

## L8: Part (d): bottom-up pseudocode with two arrays

- **Point**: question: bottom-up pseudocode in O(n(n + m)) time and O(n) extra space. How to think about space: each row reads only the row above,
  so keep two arrays, prev (row i − 1) and cur (row i). cur starts as a copy of prev (the first term of the recurrence); every edge gets one relaxation
  read from prev, reached through its tail's outgoing list. Reading cur instead could chain two new edges in one round, so cur would no longer be
  exactly D_i, and part (c) compares exact rows. The finite check on prev[u] only skips useless work (+∞ + w never wins). In round n the code runs
  the detector: any drop → NEGATIVE_CYCLE, otherwise return prev = D_{n−1}.
- **Analogy**: two rows of the table, rolled forward.
- **Example**: none.
- **Code** (`CODE_BF`, `language="text"`; cleaned from the problem set solutions (not included), same steps):

```text
BellmanFord(G = (V, E), w, s):
    prev[v] = +∞ for every v in V       // prev = D_0
    prev[s] = 0
    for i = 1 to n:
        cur = copy of prev              // the D_{i-1}(v) term
        for each u in V:
            if prev[u] ≠ +∞:
                for each edge (u, v) in Adj[u]:
                    if prev[u] + w(u, v) < cur[v]:
                        cur[v] = prev[u] + w(u, v)
        // now cur = D_i and prev = D_{i-1}
        if i == n:
            for each v in V:
                if cur[v] < prev[v]:
                    return NEGATIVE_CYCLE
            return prev                 // D_{n-1}: the distances
        prev = cur
```

- **Visual**: two array strips (prev teal, cur lilac); the code reveals; `code_bar` on lines 2–3, 5, 6–10, 12–16; margin notes
  "copy = first term", "read prev, not cur", "round n = part (c)".
- **Takeaway**: each row reads one row: keep two.

## L9: Cost (time, space, vs Dijkstra)

- **Point**: n rounds; each copies n entries (O(n)) and touches every edge once (O(m)): O(n + m) per round, **O(n(n + m))** total. The copy is why
  n appears inside the bracket (it matters when m < n). Space: two arrays of length n, **O(n)** extra (the full table would be (n + 1) · n entries, O(n²)).
  With nonnegative weights, Dijkstra with a Fibonacci heap runs in O(m + n log n); Bellman–Ford pays for handling negative edges.
- **Analogy**: none.
- **Example**: none.
- **Code**: none.
- **Visual**: round counter × (n + m) bar; MathTex O(n(n + m)); two strips vs a crossed-out full table; Dijkstra note in blue-grey.
- **Takeaway**: O(n(n + m)) time, O(n) space.

## L10: Recap (how to think about it)

- **Point**: four quiz moves: (a) name the last edge; (b) pigeonhole, then cut the loop; (c) compare one more round, sum around the cycle so the D's
  cancel; (d) each row reads one row, keep two. Misconception: negative edges are fine; only a reachable negative cycle leaves no answer. The same
  detector finds arbitrage (next problem). Catchphrase.
- **Analogy**: pass + staircase recalled.
- **Example**: none.
- **Code**: none.
- **Visual**: left-aligned list of the four moves (serif), margin note on the misconception, catchphrase with pen underline on "check", mark.
- **Takeaway**: "n − 1 rounds to answer. One more round to check."
