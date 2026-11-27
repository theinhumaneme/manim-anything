---
slug: bellman-ford-dp
title: Bellman–Ford as Dynamic Programming
target_minutes: 12
speaker: aiden
language: English
instruct: A friendly, clear tutor walking graduate students through an algorithms problem set. Warm and curious, moderate pace, natural pauses between sentences. Enunciate every word clearly and fully; do not swallow or skip words.
numbers: {"0": "zero", "1": "one", "2": "two", "3": "three", "4": "four", "5": "five", "6": "six"}
---

## S1Hook · A negative edge
L: L1

### s1_a
> Here's the graph from the practice set. Four vertices, five edges, and one edge with a negative weight. Going from b to a costs minus four.
- @start: the graph draws in: s left, a top, b bottom, t right; weight labels on the five edges
- @"negative weight": pen_circle around the label −4 on edge b→a
on-screen: s · a · b · t · 2 · 5 · −4
on-screen: 5 · 2

### s1_b
> What's the cheapest way from s to a? The direct edge costs two. But going through b costs five, then minus four. That's one.
- @"direct edge": light(s→a), label "2"
- @"through b": light(s→b) then light(b→a); running label "5 − 4"
- @"That's one": the label resolves to "= 1" beside a
on-screen: 2 · 5 − 4 = 1

### s1_c
> A greedy rule that settles the closest vertex first goes wrong here. Dijkstra's algorithm settles a at two, then t at four. The true distance to t is three.
- @"settles the closest vertex": blue-grey chip "Dijkstra" beside the graph
- @"a at two": chip "a = 2" under it (blue-grey)
- @"t at four": chip "t = 4", struck through coral
- @"three": margin note "true d(t) = 3"
on-screen: Dijkstra · a = 2 · t = 4 · true d(t) = 3

### s1_d
> The true distances are zero, one, five, and three. The walk s, b, a, t weighs five, minus four, plus two.
- @"zero, one, five, and three": green distance labels 0 / 1 / 5 / 3 next to the vertices
- @"The walk": light(s→b, b→a, a→t) in gold; caption "s → b → a → t: 5 − 4 + 2 = 3"
on-screen: 0 · 1 · 5 · 3
on-screen: s → b → a → t: 5 − 4 + 2 = 3

### s1_e
> The task is to compute those distances, or to report a negative cycle when one is reachable, and then no answer exists.
- @"negative cycle": serif question "distances, or NEGATIVE_CYCLE?"
on-screen: distances, or NEGATIVE_CYCLE?

### s1_f
> We'll build the Bellman Ford algorithm from scratch, as dynamic programming, one part of the problem at a time.
- @"Bellman Ford": title card "Bellman–Ford as dynamic programming", subtitle "One more edge per round. One more round to check.", with the mark
on-screen: Bellman–Ford as dynamic programming
on-screen: One more edge per round. One more round to check.

### s1_g
> For each part, we'll pose the question first. Then we'll ask how to think about it. Only then do we write the answer.
- @"pose the question": four part chips rise in: "(a) recurrence", "(b) n − 1 edges", "(c) negative cycles", "(d) pseudocode"
- @"how to think": a gold underline under the four chips
on-screen: (a) recurrence · (b) n − 1 edges · (c) negative cycles
on-screen: (d) pseudocode

## S2Subproblem · The subproblem
L: L2

### s2_a
> Every dynamic program starts with the right subproblem. Here, the practice set hands it to us.
- @start: section card "The subproblem", subtitle "the best walk on an edge budget"
on-screen: The subproblem · the best walk on an edge budget

### s2_b
> D sub i of v is the lightest walk from s to v that uses at most i edges. If no such walk exists, it's infinity.
- @"D sub i of v": MathTex "D_i(v) = min weight of an s→v walk with ≤ i edges" (C1)
- @"infinity": second line "+∞ if no such walk"
on-screen: D_i(v) = min weight of an s→v walk with ≤ i edges
on-screen: +∞ if no such walk

### s2_c
> Think of a rail pass with i punches. Every edge you ride uses one punch. D sub i of v is the cheapest trip to v before the pass runs out.
- @"rail pass": new: a punch card with four empty holes, label "i punches"
- @"uses one punch": one hole fills while an edge of the graph lights gold
- @"before the pass runs out": the remaining holes fill; label "pass used up"
on-screen: i punches · pass used up

### s2_d
> With zero punches, you can't leave s. So D zero of s is zero, the empty walk, and every other vertex starts at infinity.
- @"zero punches": the card empties
- @"D zero of s": the table header s a b t and row D_0 appear: 0 ∞ ∞ ∞ (cell s first)
- @"infinity": the three ∞ cells rise in
on-screen: D_0 · 0 · ∞ · ∞ · ∞

### s2_e
> Two conventions keep the algebra honest. Infinity plus any number is still infinity. And the minimum of an empty set is infinity.
- @"Infinity plus any number": MathTex "+∞ + c = +∞"
- @"minimum of an empty set": MathTex "min ∅ = +∞"
on-screen: +∞ + c = +∞ · min ∅ = +∞

### s2_f
> One more detail. A walk may repeat vertices. That freedom matters later, because a walk around a negative cycle keeps getting cheaper.
- @"repeat vertices": pen_arrow looping a → b → a on the graph
- @"negative cycle": margin note "walks may repeat vertices"
on-screen: walks may repeat vertices

## S3Recurrence · Part (a): the recurrence
L: L3

### s3_a
> Part a asks for a recurrence for D sub i of v. Before writing anything, ask one question. How does the best walk end?
- @start: section card "Part (a): the recurrence", subtitle "how does the best walk end?"
- @"How does the best walk end": serif question "How does the best walk end?" top-left
on-screen: Part (a): the recurrence · how does the best walk end?
on-screen: How does the best walk end?

### s3_b
> There are two cases. In the first, the walk uses at most i minus one edges. Then the smaller budget already covers it.
- @"two cases": a fork: two branches from the question
- @"at most i minus one edges": branch one: a wavy walk s ⇝ v labelled "≤ i − 1 edges" and MathTex "D_{i−1}(v)" (C5)
on-screen: ≤ i − 1 edges · D_{i−1}(v)

### s3_c
> In the second, it uses all i edges, so it ends with some edge from u to v. Everything before that edge is a walk to u with at most i minus one edges.
- @"edge from u to v": branch two: last edge u → v drawn in gold
- @"Everything before": wavy walk s ⇝ u labelled "≤ i − 1 edges" and MathTex "D_{i−1}(u) + w(u,v)"
on-screen: D_{i−1}(u) + w(u,v)

### s3_d
> Take the better of the two cases, over every edge into v. So D sub i of v is the minimum of two things. D sub i minus one of v, and D sub i minus one of u, plus w of u v.
- @"Take the better": the two branch labels slide together
- @"minimum": they assemble into the recurrence MathTex (C1), pen_box around it
on-screen: D_i(v) = min( D_{i−1}(v), min over (u,v) ∈ E of D_{i−1}(u) + w(u,v) )

### s3_e
> Why is it correct? Two inequalities. Every walk with at most i edges falls into one of the two cases, so the minimum is at least the right side.
- @"Two inequalities": margin rule; note "≥ : every walk is in a case"
on-screen: ≥ : every walk is in a case

### s3_f
> And every term on the right is the weight of a real walk with at most i edges. So the right side can't beat the true minimum. Infinite terms never win.
- @"real walk": second note "≤ : every term is a real walk"
- @"Infinite terms": third note "+∞ never wins"
on-screen: ≤ : every term is a real walk · +∞ never wins

### s3_g
> A useful fact comes for free. D sub i of v never increases as i grows, because a bigger budget only adds walks.
- @"never increases": MathTex "D_i(v) ≤ D_{i−1}(v)" under the recurrence, gold leader to the first term
on-screen: D_i(v) ≤ D_{i−1}(v)

### s3_h
> How to think about it, for the quiz: name the last edge. Most path recurrences come from asking what the final step was.
- @"name the last edge": quiz tip card (serif, pen underline) "Name the last edge."
on-screen: Name the last edge.

## S4Trace · The table on the example
L: L4

### s4_a
> Let's fill the table for our graph. Row zero is zero, then infinity three times.
- @start: graph left, table right with columns s a b t; row D_0 present
- @"Row zero": gold pointer at row D_0
on-screen: D_0 · 0 · ∞ · ∞ · ∞

### s4_b
> Round one. From s, the two edges give a two and b five. And t is still out of reach.
- @"Round one": row D_1 starts as a copy of D_0 (lilac); pointer steps down
- @"a two": light(s→a); cell a = 2
- @"b five": light(s→b); cell b = 5
- @"out of reach": cell t stays ∞ (dim)
on-screen: D_1 · 0 · 2 · 5 · ∞

### s4_c
> Round two. Now a can arrive from b. Five minus four is one, which beats two. And t gets two plus two, which is four.
- @"Round two": row D_2 copies D_1; pointer steps down
- @"Five minus four": light(b→a); cell a = 1 (old 2 dims beside it)
- @"two plus two": light(a→t); cell t = 4
on-screen: D_2 · 0 · 1 · 5 · 4

### s4_d
> Round three. Now t uses the new value of a. One plus two is three. Nothing else improves.
- @"Round three": row D_3; pointer steps down
- @"One plus two": light(a→t); cell t = 3
- @"Nothing else": cells s, a, b settle cream
on-screen: D_3 · 0 · 1 · 5 · 3

### s4_e
> Round four is round n, and it changes nothing. The row for three edges is the answer. Zero, one, five, three.
- @"changes nothing": row D_4 = D_3; green ticks on each cell
- @"The row for three edges": pen_box around row D_3 (green)
on-screen: D_4 · 0 · 1 · 5 · 3

### s4_f
> Notice that each row reads only the row above it. That's the reason two arrays will be enough later.
- @"each row reads": pen_arrow from row D_2 to row D_3
- @"two arrays": margin note "each row reads only the row above"
on-screen: each row reads only the row above

## S5CutTheLoop · Part (b): n − 1 edges are enough
L: L5

### s5_a
> Part b. If no negative cycle is reachable from s, show that every reachable vertex has a shortest walk with at most n minus one edges.
- @start: section card "Part (b): n − 1 edges are enough", subtitle "cut the loop"
on-screen: Part (b): n − 1 edges are enough · cut the loop

### s5_b
> Then conclude that D sub n minus one gives every shortest distance.
- @"D sub n minus one": serif goal "Show: D_{n−1}(v) = d(v)" top-left
on-screen: Show: D_{n−1}(v) = d(v)

### s5_c
> How to think about it: a long walk must repeat a vertex. A walk with n or more edges lists at least n plus one vertices. There are only n, so one appears twice.
- @"repeat a vertex": margin note "pigeonhole"
- @"at least n plus one vertices": a row of n + 1 vertex slots over n labelled boxes; two slots share a box (pen_box)
on-screen: pigeonhole
on-screen: k ≥ n edges → k + 1 ≥ n + 1 vertices

### s5_d
> Here's one in our graph. The walk s, a, b, a, t has four edges and weighs five. And a appears twice.
- @"s, a, b, a, t": the walk as a row of five vertex chips; the path lights on the graph
- @"weighs five": label "4 edges · weight 5"
- @"a appears twice": pen_circle around both a chips
on-screen: s a b a t · 4 edges · weight 5

### s5_e
> Between the two visits sits a cycle, a to b and back. Its weight is five minus four, which is one.
- @"a cycle": pen_box around chips a b a; on the graph, light(a→b, b→a)
- @"which is one": label "w(C) = 5 − 4 = 1"
on-screen: w(C) = 5 − 4 = 1

### s5_f
> Cut it out. What's left, s then a then t, is still a walk to t, with fewer edges. Its weight drops by the cycle's weight. Five minus one is four.
- @"Cut it out": the boxed chips b a slide out (muted); the row closes to s a t
- @"Five minus one": label "weight 5 − 1 = 4"
on-screen: s a t · weight 5 − 1 = 4

### s5_g
> Here's the key step. Every vertex on that cycle is reachable, since the walk passed through it. So the cycle isn't negative, and cutting it never makes a walk heavier.
- @"key step": gold leader to the cut
- @"never makes a walk heavier": margin note "reachable C ⇒ w(C) ≥ 0 ⇒ cutting never hurts"
on-screen: reachable C ⇒ w(C) ≥ 0 ⇒ cutting never hurts

### s5_h
> Each cut removes at least one edge, so repeating it must stop. It stops at a walk with at most n minus one edges, and no heavier than where we began.
- @"repeating it": the chip row shortens once more (ghost) and stops
- @"at most n minus one edges": brace_note under the row "≤ n − 1 edges"
on-screen: ≤ n − 1 edges

### s5_i
> So every walk to v weighs at least as much as some short walk, so at least D sub n minus one of v. And there are finitely many short walks, so that minimum belongs to a real one.
- @"at least D sub n minus one": MathTex "w(W) ≥ D_{n−1}(v)"
- @"finitely many": margin note "finitely many short walks: the min is attained"
on-screen: w(W) ≥ D_{n−1}(v) · finitely many short walks: the min is attained

### s5_j
> A lower bound that some walk achieves is the minimum. D sub n minus one of v is exactly the distance, and infinity when v is out of reach.
- @"exactly the distance": MathTex "D_{n−1}(v) = d(v)" with a green pen_box; small "+∞ if unreachable"
on-screen: D_{n−1}(v) = d(v) · +∞ if unreachable

### s5_k
> Quiz habit: when a proof needs short walks, think pigeonhole, then cut the loop.
- @"pigeonhole": quiz tip card "Pigeonhole, then cut the loop."
on-screen: Pigeonhole, then cut the loop.

## S6NegCycle · Part (c): one more round
L: L6

### s6_a
> Part c is the detector. Prove that a negative cycle is reachable from s if and only if some entry drops in one more round.
- @start: section card "Part (c): one more round", subtitle "the negative-cycle detector"
- @"if and only if": MathTex "negative cycle reachable ⇔ D_n(v) < D_{n−1}(v) for some v" (C1)
on-screen: Part (c): one more round · the negative-cycle detector
on-screen: negative cycle reachable ⇔ D_n(v) < D_{n−1}(v) for some v

### s6_b
> Picture a staircase drawn by Escher. Every step goes down, and yet the loop brings you back to where you started. Walk it again, and you're lower still.
- @"staircase": new: a square Penrose-stair loop sketch (pen strokes), a dot on one step
- @"Every step goes down": the dot walks the loop; a counter beside it drops 0, −1, −2, −3, −4
- @"lower still": the dot laps again; the counter keeps falling (coral)
on-screen: (none)

### s6_c
> A reachable negative cycle is that staircase. Distances have no floor, so the table never settles. And an if and only if needs both directions.
- @"no floor": label "no floor" beside the counter (coral)
- @"both directions": two arrows under the statement, "⇐" and "⇒"
on-screen: no floor · ⇐ · ⇒

### s6_d
> First, suppose no negative cycle is reachable. Then part b says D sub n minus one is already the minimum over every walk.
- @"First": the "⇐" arrow lights; heading "no reachable negative cycle ⇒ nothing drops"
- @"part b says": MathTex "D_{n−1}(v) = d(v) = min over all walks"
on-screen: no reachable negative cycle ⇒ nothing drops
on-screen: D_{n−1}(v) = d(v) = min over all walks

### s6_e
> D sub n is a minimum over some of those walks, so it can't be smaller. It can't be larger either, because the values never increase. So nothing drops.
- @"can't be smaller": MathTex "D_n(v) ≥ D_{n−1}(v)"
- @"can't be larger": MathTex "D_n(v) ≤ D_{n−1}(v)" (from part a)
- @"nothing drops": the two merge into "D_n = D_{n−1}" (green)
on-screen: D_n(v) ≥ D_{n−1}(v) · D_n(v) ≤ D_{n−1}(v) · D_n = D_{n−1}

### s6_f
> Second direction, also by contrapositive. Suppose nothing drops in round n. Then for every edge from u to v, the recurrence gives an inequality.
- @"Second direction": the "⇒" arrow lights; heading "nothing drops ⇒ no reachable negative cycle"
- @"the recurrence gives": MathTex "D_{n−1}(v) = D_n(v) ≤ D_{n−1}(u) + w(u,v)"
on-screen: nothing drops ⇒ no reachable negative cycle
on-screen: D_{n−1}(v) = D_n(v) ≤ D_{n−1}(u) + w(u,v)

### s6_g
> For reachable vertices, every value here is a finite number. A path to a reachable vertex with the fewest edges is simple, so it fits within n minus one edges.
- @"finite number": margin note "reachable ⇒ finite (no ∞ − ∞)"
on-screen: reachable ⇒ finite (no ∞ − ∞)

### s6_h
> Now the move to remember. Sum that inequality around a reachable cycle. Let's try it on a, b, a in our graph.
- @"Sum that inequality": serif heading "sum around a cycle"
- @"a, b, a": the graph returns small, top-right; light(a→b, b→a); D_3 values beside the nodes (a = 1, b = 5)
on-screen: sum around a cycle · a = 1 · b = 5

### s6_i
> Into b, five is at most one plus five. Into a, one is at most five minus four.
- @"Into b": MathTex "5 ≤ 1 + 5" (edge a → b)
- @"Into a": MathTex "1 ≤ 5 − 4" (edge b → a)
on-screen: 5 ≤ 1 + 5 · 1 ≤ 5 − 4

### s6_j
> Add them up. Six is at most six, plus the weight of the cycle. Each vertex appears once on each side, so the D terms cancel.
- @"Add them up": sum line "6 ≤ 6 + 1" with "6 = 5 + 1" under each side; general MathTex sum beneath
- @"cancel": the two D sums strike through (pen strokes)
on-screen: 6 ≤ 6 + 1 · Σ D_{n−1}(v_j) ≤ Σ D_{n−1}(v_{j−1}) + w(C)

### s6_k
> What's left is zero, at most the weight of the cycle. That holds for every reachable cycle, so none of them is negative.
- @"zero, at most": MathTex "0 ≤ w(C)" with a green pen_box
on-screen: 0 ≤ w(C)

### s6_l
> Quiz habit: summing around a cycle makes the D terms cancel. It's the classic way to turn edge facts into a cycle fact.
- @"Quiz habit": quiz tip card "Sum around the cycle. The D's cancel."
on-screen: Sum around the cycle. The D's cancel.

## S7SeeTheDrop · Watching the detector fire
L: L7

### s7_a
> Let's watch the detector fire. Change one weight. Going from a to b now costs three, so the cycle a, b, a weighs three minus four, which is minus one.
- @start: the graph alone, full size
- @"costs three": the label on a→b swaps 5 → 3 (swap_label), pen_circle on it
- @"minus one": light(a→b, b→a) in coral; label "w(C) = 3 − 4 = −1"
on-screen: 3 · w(C) = 3 − 4 = −1

### s7_b
> Rounds one and two match the old table. In round three, b improves to four, by going through a. So far, it looks like normal progress.
- @"Rounds one and two": table rows D_0, D_1, D_2 rise in (values 0 ∞ ∞ ∞ / 0 2 5 ∞ / 0 1 5 4)
- @"round three": row D_3; light(a→b); cell b = 4
on-screen: D_0 0 ∞ ∞ ∞ · D_1 0 2 5 ∞
on-screen: D_2 0 1 5 4 · D_3 0 1 4 3

### s7_c
> Round four is the extra round. And a drops from one to zero, by going around the cycle once more.
- @"extra round": row D_4 (pointer steps down)
- @"drops from one to zero": cell a = 0 in coral, pen_circle; light(b→a)
on-screen: D_4 0 0 4 3

### s7_d
> Any drop in round n means the answer is negative cycle. Keep running rounds, and the values keep sinking. That's the staircase, in numbers.
- @"negative cycle": label "return NEGATIVE_CYCLE" (coral) under the table
- @"keep sinking": the staircase sketch returns small beside the table
on-screen: return NEGATIVE_CYCLE

## S8Pseudocode · Part (d): two arrays
L: L8

### s8_a
> Part d. Turn the recurrence into bottom up pseudocode. It has to run in O of n times n plus m time, with O of n extra space.
- @start: section card "Part (d): bottom-up, two rows", subtitle "O(n(n + m)) time · O(n) extra space"
on-screen: Part (d): bottom-up, two rows · O(n(n + m)) time · O(n) extra space

### s8_b
> How to think about space. Each row reads only the row above. So keep two arrays: prev for row i minus one, and cur for row i.
- @"Each row reads": a three-row table ghost; two rows highlight
- @"two arrays": they turn into two array strips "prev" (C5) and "cur" (C4), cells s a b t
on-screen: prev = D_{i−1} · cur = D_i

### s8_c
> Here's the procedure. prev starts as row zero. Zero at s, and infinity everywhere else.
- @"Here's the procedure": CODE_BF reveals (left), strips shrink to the right
- @"row zero": code_bar lines 2–3
on-screen: (code)

### s8_d
> Each round starts with cur as a copy of prev. That copy is the first term of the recurrence, the walks that don't need another edge.
- @"copy of prev": code_bar line 5
- @"first term": margin note "copy = D_{i−1}(v) term"
on-screen: copy = D_{i−1}(v) term

### s8_e
> Then every edge gets one relaxation, read from prev. Scanning each vertex's outgoing list reaches every edge exactly once.
- @"one relaxation": code_bar lines 6–10
- @"outgoing list": margin note "each edge once, via its tail"
on-screen: each edge once, via its tail

### s8_f
> Why read prev, and not cur? Reading cur could chain two new edges in one round. Then cur would no longer be exactly D sub i.
- @"Why read prev": leader from a margin note "read prev, not cur" to "prev[u]" on line 9
- @"chain two new edges": the strips show s → a → t filled in one round (coral ghost)
on-screen: read prev, not cur

### s8_g
> Part c compares exactly row n with row n minus one. So every row has to be exact, or the test proves nothing.
- @"Part c compares": margin note "the test needs exact rows"
on-screen: the test needs exact rows

### s8_h
> The finite check on prev of u only skips useless work, since infinity plus a weight never wins.
- @"finite check": code_bar line 7
on-screen: (code)

### s8_i
> In round n, the code runs the detector. Any drop returns negative cycle. Otherwise it returns prev, row n minus one, which holds the distances.
- @"round n": code_bar lines 12–16
- @"returns prev": margin note "round n = part (c)"
on-screen: round n = part (c)

## S9Cost · Time and space
L: L9

### s9_a
> Now the cost. There are n rounds. Each round copies n entries and touches every edge once, so one round costs O of n plus m.
- @"n rounds": counter "rounds: n"
- @"copies n entries": bar segment "copy: n"
- @"touches every edge": bar segment "edges: m"
- @"O of n plus m": brace_note over the bar "O(n + m) per round"
on-screen: rounds: n · copy: n · edges: m · O(n + m) per round

### s9_b
> Multiply by n rounds to get O of n times n plus m. The copy is why the inner n is there, and it matters when a graph has few edges.
- @"Multiply by n rounds": MathTex "O(n(n + m))" (C1), pen_box
- @"few edges": margin note "m < n: the copy dominates"
on-screen: O(n(n + m)) · m < n: the copy dominates

### s9_c
> Space is two arrays of length n, so O of n extra, not counting the graph. The full table would need about n squared entries.
- @"two arrays": the two strips; label "O(n)"
- @"n squared": a ghost full table, struck through coral, label "O(n²)"
on-screen: O(n) · O(n²)

### s9_d
> For comparison, with no negative weights, Dijkstra's algorithm with a Fibonacci heap runs in O of m plus n log n. Bellman Ford pays more, and handles negative edges.
- @"Dijkstra's algorithm": blue-grey chip "Dijkstra: O(m + n log n), w ≥ 0"
- @"Bellman Ford pays more": C1 chip "Bellman–Ford: O(n(n + m)), any w"
on-screen: Dijkstra: O(m + n log n), w ≥ 0
on-screen: Bellman–Ford: O(n(n + m)), any w

## S10Recap · How to think about it
L: L10

### s10_a
> Here's the whole problem as four moves to remember for the quiz.
- @start: serif heading "Four moves" top-left
on-screen: Four moves

### s10_b
> Part a: name the last edge. Part b: pigeonhole, then cut the loop.
- @"Part a": line "(a) Name the last edge."
- @"Part b": line "(b) Pigeonhole, then cut the loop."
on-screen: (a) Name the last edge. · (b) Pigeonhole, then cut the loop.

### s10_c
> Part c: compare one more round, and sum around the cycle so the D terms cancel. Part d: each row reads one row, so keep two.
- @"Part c": line "(c) Sum around the cycle. The D's cancel."
- @"Part d": line "(d) Each row reads one row: keep two."
on-screen: (c) Sum around the cycle. The D's cancel.
on-screen: (d) Each row reads one row: keep two.

### s10_d
> And one misconception to drop. Negative edges are fine. Only a reachable negative cycle leaves the question without an answer.
- @"Negative edges are fine": margin note "negative edge: fine" (green)
- @"reachable negative cycle": margin note "reachable negative cycle: no answer" (coral)
on-screen: negative edge: fine · reachable negative cycle: no answer

### s10_e
> The same detector will find free money in the next problem, currency arbitrage.
- @"currency arbitrage": small chip "next: currency arbitrage"
on-screen: next: currency arbitrage

### s10_f
> n minus one rounds to answer. One more round to check.
- @start: everything slides out
- @"answer": catchphrase line 1 "n − 1 rounds to answer." (serif)
- @"check": line 2 "One more round to check." with pen_underline on "check"; then the mark
on-screen: n − 1 rounds to answer. One more round to check.
