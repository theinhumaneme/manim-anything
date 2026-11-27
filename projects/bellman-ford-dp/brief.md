# Brief: Bellman–Ford as Dynamic Programming

- **Slug:** `bellman-ford-dp` · outputs: video + `article.md`
- **Outputs (user):** both · video at the **top** of the article (local player until YouTube) · 4K only (no 1080p)
- **Audience:** graduate algorithms students (CS 5800) preparing for a quiz; they know graphs, Dijkstra, big-O,
  proof by contrapositive, and have seen dynamic programming.
- **Target length:** ~12 minutes
- **Code language:** pseudocode (from the problem set solutions (not included), lightly cleaned; `CodeBlock(language="text")`)
- **After watching, the viewer can:** derive the Bellman–Ford recurrence D_i(v), prove that n − 1 edges suffice
  and that one extra round detects a reachable negative cycle, and write the two-array O(n(n+m)) / O(n) pseudocode.
- **Closest existing lesson (CATALOG.md):** `kosaraju-scc` / `red-black-tree` (algorithms): trace driven by
  the real code, gold trace pointer, `pen_box` on groups, ends on a three-beat catchphrase.
- **Not available (Already taken):** streets / one-way streets (Kosaraju), roads and toll booths (red-black tree),
  recipe cards, audio guide, rulebook, etc. (see CATALOG.md).
- **Constraints / user notes:** walk through Practice Set 6, Problem 1, part by part, using the pset's own
  graph (s→a 2, s→b 5, b→a −4, a→b 5, a→t 2; distances 0/1/5/3). Pose each part as a question first, then
  "how to think about it", then the answer (quiz prep). Trace the D_i table on the example; add a small
  negative-cycle example so the extra round's drop is visible. Narration speaks maths for the ear
  ("D sub i of v"). Trace check: `check_trace.py`.
