# Parity table: Builder Pattern

Article: `site/content/blog/patterns/builder-pattern/index.md` · Video: `lessons/builder-pattern/video.py`
YouTube `DwHn8n3iSKE` (embedded at top; master `builder-pattern_2160p60.mp4`)

| L# | Article heading | Video scene | Narration keys | Code identical | ✓ |
|---|---|---|---|---|---|
| L1 | (intro) + Thirty, thin, true, false, true, true, true | S1Hook | s1_a–s1_d | `CODE_HOOK`, `CODE_SWAPPED` | ✓ |
| L2 | The first fix: telescoping constructors | S2Telescoping | s2_a–s2_d | `CODE_TELESCOPE`, `CODE_MUSHROOMS` | ✓ |
| L3 | The second fix: JavaBeans setters | S3Setters | s3_a–s3_e | `CODE_SETTERS`, `CODE_SETTERS_BUG` | ✓ |
| L4 | The key insight: an order slip | S4OrderSlip | s4_a–s4_f | `CODE_CLIENT` | ✓ |
| L5 | Building it: the fluent builder (The product / The builder / build(): validate once) | S5BuildIt | s5_a–s5_g | `CODE_PRODUCT`, `CODE_STEPS`, `CODE_BUILD` | ✓ |
| L6 | Two kinds of builder: GoF Director vs fluent | S6GoF | s6_a–s6_e | `CODE_GOF`, `CODE_GOF_USE` | ✓ |
| L7 | A builder you already use: HttpRequest | S7HttpRequest | s7_a–s7_f | `CODE_HTTP`, `CODE_HTTP_TEMPLATE` | ✓ |
| L8 | Builder vs Factory vs Abstract Factory | S8VsFactory | s8_a–s8_e | `CODE_VS` | ✓ |
| L9 | When not to use it | S9Recap | s9_a–s9_d | `CODE_RECORD` | ✓ |
| L10 | Recap | S9Recap | s9_e–s9_f | (`CODE_CLIENT` recapped visually) | ✓ |

Code parity is checked mechanically (`dev/code_parity.py builder-pattern …`): every `CODE_*` string in `video.py`
appears verbatim as a fenced block in both `outline.md` and the article (16/16).

Catchphrases in both: "Order step by step. Bake once." (title card, S4, S9; article L4 + Recap) and "A factory picks the
kind. A builder assembles the parts." (S8; article L8).

**Diagrams** (Mermaid, pre-rendered, generic palette `c1`–`c6` + `hl`/`good`/`bad`/`muted`): 13 total: types-match
decision (L1), telescoping chain (L2), setters sequence (L3), order slip ↔ code comparison (L4), fluent-chain sequence +
builder state diagram + Pizza/Builder class diagram (L5), GoF class diagram + GoF vs fluent comparison (L6), `copy()`
template fan-out (L7), factory/abstract factory/builder decision (L8), when-to-use decision (L9), recap chain (L10).

**Article-only additions** (depth, not contradictions): telescoping vs setters comparison table; why the builder is a
`static` nested class; `getResult()` not on the GoF interface; GoF vs fluent table; GET as the default method and why
`copy()` matters; factory/builder comparison table and how they combine; `List.copyOf` for defensive copies;
complete `Pizza` listing with getters; `PizzaMaker` and `MenuCard` implementations; links to Shotgun Surgery and
Dynamic Dispatch.
