# Parity table: Dynamic Dispatch

Article: `site/content/blog/fundamentals/dynamic-dispatch/index.md` · Video: `lessons/dynamic-dispatch/video.py`
YouTube `t8uxep65UAo` (embedded at top; master `dynamic-dispatch_2160p60.mp4`)

| L# | Article heading | Video scene | Narration keys | Code identical | ✓ |
|---|---|---|---|---|---|
| L1 | (intro) + One line, three behaviors | S1Hook | s1_a–s1_d | `CODE_CLASSES`, `CODE_BAND` | ✓ |
| L2 | The label and the contents | S2Label | s2_a–s2_f | `CODE_LABEL` | ✓ |
| L3 | The obvious way: ask what it is | S3Instanceof | s3_a–s3_e | `CODE_NAIVE`, `CODE_NAIVE_V2` | ✓ |
| L4 | The key insight: tell, don't ask | S4TellDontAsk | s4_a–s4_d | `CODE_CLASSES` (per class), `CODE_PERFORM` | ✓ |
| L5 | Under the hood: one table per class | S5MethodTables | s5_a–s5_g | `CODE_BYTECODE`; slot table matches the video's tables | ✓ |
| L6 | Old code calls new code | S6OldCallsNew | s6_a–s6_e | `CODE_VIOLIN`, `CODE_TOSTRING`; call chain matches | ✓ |
| L7 | What is *not* dispatched | S7NotDispatched | s7_a–s7_e | `CODE_NOT_DISPATCHED` | ✓ |
| L8 | Overloading vs overriding | S8Overloading | s8_a–s8_g | `CODE_OVERLOAD`, `CODE_DOUBLE` | ✓ |
| L9 | When to lean on it, and when not + Recap | S9Recap | s9_a–s9_e | `CODE_SEALED` | ✓ |

Code parity is checked mechanically: every `CODE_*` string in `video.py` appears verbatim as a fenced block in
both `outline.md` and the article (script in the session notes: extract ```` ```java ````/```` ```text ```` blocks, `in` test).

**Diagrams** (Mermaid, pre-rendered, lesson classes `guitar`/`drum`/`piano`/`violin`/`compile`/`runtime`): 12 total:
one-call-site fan-out (L1), compile-time vs run-time box (L2), Violin change ripple (L3), ask vs tell comparison +
Instrument class diagram (L4), call-path chain (L5), println → toString sequence (L6), "label or contents?" decision
(L7), overload compile/run comparison + double-dispatch sequence (L8), when-to-use decision + recap chain (L9).

**Article-only additions** (depth, not contradictions): static vs dynamic type table; "late binding / virtual"
terminology and C++/C# `virtual` note; full slot table; JVM caveats (`Object` methods first, `invokeinterface` /
itables, vtables as an implementation choice); framework examples (`doGet`, `compareTo`) and a link to the State
pattern; IDE warning for static calls through instances; overriding-vs-overloading table; expression problem and why
the sealed `switch` fails at compile time; megamorphic call sites; recap bullets; external link to the Switch
Statements smell.
