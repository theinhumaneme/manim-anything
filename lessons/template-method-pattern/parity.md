# Parity table: Template Method Pattern

Article: `site/content/blog/patterns/template-method-pattern/index.md` · Video:
`lessons/template-method-pattern/video.py` · YouTube `zQ2Ttf9i6Es` (embedded at top; master
`exports/template-method-pattern_2160p60.mp4`)

| L# | Article heading | Video scene | Narration keys | Code identical | ✓ |
|---|---|---|---|---|---|
| L1 | (intro) + Same report, two answers | S1Hook | s1_a–s1_d | (no code) | ✓ |
| L2 | The fill-in form | S2Form | s2_a–s2_e | (no code) | ✓ |
| L3 | The obvious way: two exporters, each with the whole algorithm | S3Naive | s3_a–s3_d | `CODE_NAIVE` | ✓ |
| L4 | Why it breaks: drift, and every new format is another copy | S4Drift | s4_a–s4_d | (`CODE_NAIVE` reused) | ✓ |
| L5 | The key insight: the base class owns the skeleton | S5Insight | s5_a–s5_f | (no code) | ✓ |
| L6 | Building it in Java | S6Build | s6_a–s6_g | `CODE_TEMPLATE`, `CODE_SUBCLASSES`, `CODE_CLIENT` | ✓ |
| L7 | Anatomy: final, abstract steps, hooks, and the Hollywood Principle | S7Anatomy | s7_a–s7_d | (no code) | ✓ |
| L8 | You already use it: AbstractList | S8AbstractList | s8_a–s8_e | `CODE_ABSTRACTLIST` | ✓ |
| L9 | Pitfalls: fragile base classes and subclasses that fight the skeleton | S9Pitfalls | s9_a–s9_e | `CODE_FIGHT` | ✓ |
| L10 | Template Method vs Strategy | S10VsStrategy | s10_a–s10_f | `CODE_STRATEGY` | ✓ |
| L11 | When to use it (and when not to) + Recap | S11Recap | s11_a–s11_d | (no code) | ✓ |

Code parity is checked on evaluated values (`dev/code_parity_values.py template-method-pattern …`, because two blocks
contain the Java escape `"\n"`): every `CODE_*` string in `video.py` appears verbatim as a fenced block in both
`outline.md` and the article (7/7, "all identical").

Catchphrases in both: "Fix the skeleton. Fill in the steps." (title card, S5, S11; article intro, L5, Recap), "Don't
call us, we'll call you." (S5, S7; article L5, L7, Recap) and "Template Method inherits the steps. Strategy plugs them
in." (S10; article L10 + Recap). Strategy is linked (`/blog/patterns/strategy-pattern/`), not re-taught; Refused
Bequest is linked (`/blog/code-smells/refused-bequest/`).

**Diagrams** (Mermaid, pre-rendered; `c6` skeleton, `hl` steps, `c2` hooks, `c1` Csv, `c4` Pdf, `c5` Strategy,
`bad`/`warn`/`good`/`muted`): 12 total: two-answers fan-out (L1), the form (L2), drift fan-out (L4), skeleton vs PDF
fill-ins (L5), class diagram + export sequence (L6), Hollywood flow (L7), `contains(3)` sequence (L8), fragile base
class ripple (L9), Template Method vs Strategy comparison (L10), when-to-use decision + recap chain (L11).

**Article-only additions**: vocabulary, anatomy and comparison tables; Shotgun Surgery and Long Method links; one
exporter per export (stateful fields); JUnit lifecycle and `InputStream.read` examples; single inheritance as a reason
to skip; complete compilable listing with stand-in `Row`, `Report`, `PdfDoc`.
