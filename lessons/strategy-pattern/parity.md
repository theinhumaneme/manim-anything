# Parity table: Strategy Pattern

Article: `site/content/blog/patterns/strategy-pattern/index.md` · Video: `lessons/strategy-pattern/video.py`
YouTube `p30WR-jIPUI` (embedded at top; master `strategy-pattern_2160p60.mp4`)

| L# | Article heading | Video scene | Narration keys | Code identical | ✓ |
|---|---|---|---|---|---|
| L1 | (intro) + One trip, three routes | S1Hook | s1_a–s1_d | (no code) | ✓ |
| L2 | The obvious way: a switch on the mode | S2Switch | s2_a–s2_d | `CODE_NAIVE` | ✓ |
| L3 | Why it breaks: every new mode touches everything | S3Ripple | s3_a–s3_e | `CODE_NAIVE_ETA` | ✓ |
| L4 | The key insight: one interface, many algorithms | S4Insight | s4_a–s4_d, s4_f, s4_e (played in this order) | `CODE_INTERFACE`, `CODE_STRATEGIES` | ✓ |
| L5 | Building it: context, client, and swapping (+ Two design choices) | S5Build | s5_a–s5_h | `CODE_CONTEXT`, `CODE_CLIENT`, `CODE_CYCLING` | ✓ |
| L6 | Strategies as lambdas (Java 8+) | S6Lambdas | s6_a–s6_e | `CODE_LAMBDA`, `CODE_COMPARATOR` | ✓ |
| L7 | A realistic example: paying at checkout | S7Payment | s7_a–s7_e | `CODE_PAYMENT`, `CODE_CHECKOUT` | ✓ |
| L8 | Strategy vs State | S8VsState | s8_a–s8_e | (no code) | ✓ |
| L9 | When to use it (and when not to) + Recap | S9Recap | s9_a–s9_d | (no code) | ✓ |

Code parity is checked mechanically (`dev/code_parity.py strategy-pattern …`): every `CODE_*` string in `video.py`
appears verbatim as a fenced block in both `outline.md` and the article (11/11).

Catchphrases in both: "Keep the what. Swap the how." (title card, S4, S9; article L4 + Recap) and "Strategy is chosen.
State is lived." (S8; article L8 + Recap), worded exactly as in the State pattern lesson, which the article links
(`/blog/patterns/state-pattern/`) instead of re-teaching. The GPS / traffic-light comparison and the Navigator +
AvoidTolls example match the State article's own Strategy contrast.

**Diagrams** (Mermaid, pre-rendered, `c1`–`c6` + `hl`/`good`/`bad`/`muted`/`warn`, State side `nocoin`/`hascoin`/
`soldout`): 11 total: route-choice fan-out (L1), switch inside Navigator (L2), CYCLING ripple (L3), drill ↔ code
comparison (L4), swap sequence + Strategy class diagram (L5), comparator decision (L6), checkout sequence (L7),
Strategy vs State comparison (L8), when-to-use decision + recap chain (L9).

**Article-only additions** (depth, not contradictions): link to Shotgun Surgery and Dynamic Dispatch; why passing the
whole context couples strategies; `final` field for fixed strategies and shared constants; roles table;
`@FunctionalInterface` is optional; other JDK strategies (`Runnable`, `Predicate`, `ThreadFactory`,
`RejectedExecutionHandler`); lambdas' unreadable `toString()`; a `Map<String, Supplier<…>>` registry instead of the edge
switch; Strategy vs State table; Template Method contrast; complete compilable navigator listing.
