# Parity table: Feature Envy

Article: `site/content/blog/code-smells/feature-envy/index.md` · Video: `lessons/feature-envy/video.py`
YouTube `roIs9GDzz6w` (embedded at top; master `feature-envy_2160p60.mp4`)

| L# | Article heading | Video scene | Narration keys | Code identical | ✓ |
|---|---|---|---|---|---|
| L1 | (intro) + Three hops from home | S1Hook | s1_a–s1_d | `CODE_CHAIN` | ✓ |
| L2 | What it looks like | S2Counting | s2_a–s2_e | `CODE_ENVY`; count table = video bar chart | ✓ |
| L3 | Why it hurts | S3WhyItHurts | s3_a–s3_e | `CODE_SCATTERED` | ✓ |
| L4 | How to spot it | S4Spotting | s4_a–s4_f | (`isRemote()` excerpt of `CODE_ENVY`) | ✓ |
| L5 | The key insight: tell, don't ask | S5MoveMethod | s5_a–s5_e | `CODE_ADDRESS`, `CODE_COST_V1` | ✓ |
| L6 | When only part envies: extract, then move | S6ExtractMove | s6_a–s6_e | `CODE_COST_EXTRACTED`, `CODE_ORDER`, `CODE_COST_AFTER` | ✓ |
| L7 | A second example: the library late fee | S7Library | s7_a–s7_e | `CODE_LOAN_BEFORE`, `CODE_LOAN`, `CODE_BOOK` | ✓ |
| L8 | Commonly confused: Message Chains and Inappropriate Intimacy | S8Confused | s8_a–s8_d | `CODE_HIDE_DELEGATE` (+ chain line excerpt of `CODE_COST_AFTER`) | ✓ |
| L9 | When it's acceptable | S9Acceptable | s9_a–s9_d | `CODE_MAPPER` | ✓ |
| L10 | Recap | S10Recap | s10_a–s10_c | (none) | ✓ |

Code parity is checked mechanically: every `CODE_*` string in `video.py` appears verbatim as a fenced ```` ```java ````
block in both `outline.md` and the article. Excerpts shown in the video (the `isRemote()` lines, the call site, the
chain line) are sliced from those constants at run time.

Catchphrases in both: "Put behavior next to the data it uses." · "Tell, don't ask." · "Extract first, then move." ·
"Don't raid the neighbor's fridge."

**Diagrams** (13, pre-rendered; generic palette `c1` Address, `c4` Order, `c5` Customer, `c6` ShippingService, matching
the video colors): hook chain (flowchart), isRemote fan-out (flowchart), Address change ripple (fan-out), "is it
envious?" decision (flowchart TD), Law of Demeter friends (flowchart), ask vs tell (2 sequence diagrams), extract-then-
move steps (chain), class diagram after the refactoring, late-fee call sequence, three-smell comparison (flowchart),
"should it move?" decision, recap chain.

**Article-only additions** (depth, not contradictions): reference-count table; IntelliJ "can be static" hint; Demeter
"one dot" caveat (fluent APIs, streams); step-by-step safe Move Method with a delegate; class diagram; `Item.weight()`
follow-up note; when late-fee rules justify a policy object; three-smell comparison table; layering explanation;
further reading (Fowler, Refactoring.Guru, TellDontAsk) and cross-links to Shotgun Surgery, Strategy, State and
Dynamic Dispatch.
