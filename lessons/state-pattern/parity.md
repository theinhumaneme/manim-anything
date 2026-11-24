# Parity table: State Pattern

Article: `site/content/blog/patterns/state-pattern/index.md` · Video: YouTube `JjYCrzugiek` (embedded at top; master `state-pattern_2160p60.mp4`)

| L# | Article heading | Video scene | Narration keys | Code identical | ✓ |
|---|---|---|---|---|---|
| L1 | One button, three behaviors (+ intro) | S1Hook | s1_a–s1_f | (none) | ✓ |
| L2 | A simpler machine: the traffic light | S2TrafficLight | s2_a–s2_f | (none) | ✓ |
| L3 | The obvious way: a switch in every method | S3NaiveSwitch | s3_a–s3_g | `NAIVE` v0 and v5 | ✓ |
| L4 | The key insight: the hidden behavior table | S4BehaviorTable | s4_a–s4_f | (none) (table cells match `CELLS`) | ✓ |
| L5 | Building the pattern: the cartridge slot (+ Running it) | S5Cartridges | s5_a–s5_k | `CODE_INTERFACE`, `CODE_CONTEXT`, `CODE_HASCOIN`; call log matches | ✓ |
| L6 | The anatomy of the pattern (Choice 1, Choice 2) | S6Anatomy | s6_a–s6_e | `States` holder | ✓ |
| L7 | Example 2: a publishing workflow | S7DocumentWorkflow | s7_a–s7_e | `ModerationState`, `PublishedState` | ✓ |
| L8 | State vs Strategy | S8StateVsStrategy | s8_a–s8_f | (none) | ✓ |
| L9 | When to use it (and when not to) + Recap | S9Recap | s9_a–s9_d | (none) | ✓ |

**Diagrams** (Mermaid, pre-rendered, mirroring the video's visuals and state colors): 17 total: decision flowchart (L1), traffic-light + vending state diagrams (L2), change-ripple fan-out (L3), sliced-by-event vs by-state comparison (L4), cartridge-slot flowchart + class diagram + sequence diagram (L5), generic class diagram + states-decide / context-decides flowcharts + shared-instance flowchart (L6), workflow state diagrams before/after Archived (L7), Strategy-vs-State flowchart (L8), when-to-use decision flowchart + recap chain (L9).

**Article-only additions** (depth, not contradictions): the
transitions table, "when to choose which" guidance for Choice 1, the per-context caveat for
shared states, and a **Complete code** appendix with `NoCoinState` / `SoldOutState` written out
(consistent with the behavior table shown in the video).
