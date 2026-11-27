# Scenes: Bellman–Ford as Dynamic Programming (layouts only; the story is `script.md`)

Frame 14.2 x 8 (x ±7.1, y ±4). Left margin x = −6.2; corner mark bottom-right stays clear. House style: serif headings and
captions, Open Sans labels, MathTex for formulas, JetBrains Mono only for the pseudocode. Colours: prev/row i−1 teal C5,
cur/row i lilac C4, definitions/recurrence C1, distances/no-drop green C2, negative cycle/drops coral C3, Dijkstra blue-grey
`#8FA0B8`, pen gold only for marks. Graph: s (−2.5, 0), a (0, 1.4), b (0, −1.4), t (2.5, 0) times a scale; the a↔b pair is two
offset arrows (a→b labelled on the left, b→a on the right). Numbers: `check_trace.py`.

| Scene | Layout |
|---|---|
| S1Hook | graph centre-left (scale 1.2, centre −2.4, 0.2); right panel x ≥ 2.3 for the Dijkstra chips / question; distance tags 0 1 5 3 beside the nodes; caption bottom-left; title card (scaled to 11.2 wide); four part chips in a row with a pen underline |
| S2Subproblem | definition lines top-left (MathTex, C1); punch card left (−4.6, −0.7), small graph right (scale 0.6, centre 4.6, −0.9); D table between them (x0 −2.9); two conventions bottom-left; margin note under the graph |
| S3Recurrence | question top-left; two branch rows (wavy walk s ⇝ v, and s ⇝ u → v with the last edge gold) with case tags and teal labels; recurrence centre-left with a pen box; three margin notes under a margin rule bottom-left; the monotone fact bottom-right with a gold leader; tip card |
| S4Trace | graph left (scale 0.85, centre −4.0, 0.3); table right (x0 0.3, rows D0..D4, 0.68 pitch); gold row pointer; changed cells lilac then cream; green ticks on D4; green pen box on D3 |
| S5CutTheLoop | goal top-left; pigeonhole sketch (5 slots over 4 boxes s a b t, a boxed); walk chips row top-left with the graph small bottom-right (scale 0.8, centre 3.9, −0.6); cycle boxed coral, slid out; brace "≤ n − 1 edges"; final formula with a green box; tip card |
| S6NegCycle | statement top-left; Escher stair (square loop with step ticks) left with a falling counter right; ⇐ ⇒ row; one proof direction at a time (heading, MathTex lines); small graph right (scale 0.62, centre 4.5, 0.1) for the a, b, a sum; inequalities, sum, struck D terms, green 0 ≤ w(C) |
| S7SeeTheDrop | graph left (scale 0.85) with the 3 circled, coral cycle and w(C) caption below; table right as in S4 but for the variant; D4 a-cell coral with a pen circle; "return NEGATIVE_CYCLE" under the table, small stair bottom-right |
| S8Pseudocode | ghost three-row table → prev (teal) and cur (lilac) strips top-right (scale 0.7); CODE_BF left (font 16, text lexer), margin notes right (x 2.95), `code_bar` per beat; leader from a note to `prev[u]` |
| S9Cost | rounds counter top-left; copy/edges bar with a brace; O(n(n + m)) with a pen box; strips vs struck ghost table; two chips (Dijkstra blue-grey, Bellman–Ford periwinkle) |
| S10Recap | four serif lines left; two margin notes (green / coral); "next" chip bottom-right; catchphrase on two lines with a pen underline on "check" |
