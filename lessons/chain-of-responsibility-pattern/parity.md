# Parity table: Chain of Responsibility Pattern

Article: `site/content/blog/patterns/chain-of-responsibility-pattern/index.md` · Video:
`lessons/chain-of-responsibility-pattern/video.py` · YouTube `B39rgYms2RY` (embedded at top; master
`exports/chain-of-responsibility-pattern_2160p60.mp4`)

| L# | Article heading | Video scene | Narration keys | Code identical | ✓ |
|---|---|---|---|---|---|
| L1 | (intro) + Who signs this? | S1Hook | s1_a–s1_d | (no code) | ✓ |
| L2 | Vocabulary: calling customer support | S2Support | s2_a–s2_e | (no code) | ✓ |
| L3 | The obvious way: an if/else ladder | S3Ladder | s3_a–s3_d | `CODE_NAIVE` | ✓ |
| L4 | Why it breaks: the ladder grows, and the sender knows everyone | S4Breaks | s4_a–s4_e | `CODE_NAIVE_GROWN` | ✓ |
| L5 | The key insight: handle it, or hand it on | S5Insight | s5_a–s5_e | (no code) | ✓ |
| L6 | Building it in Java | S6Build | s6_a–s6_g | `CODE_HANDLER`, `CODE_APPROVERS`, `CODE_CLIENT` | ✓ |
| L7 | Anatomy and design choices (reordering, the end of the chain, stop or pass on, debugging) | S7Design | s7_a–s7_g | `CODE_ENDS`, `CODE_REWIRED` | ✓ |
| L8 | A realistic example: servlet filters | S8Filters | s8_a–s8_g | `CODE_AUTH`, `CODE_TIMING` | ✓ |
| L9 | Chain of Responsibility vs Decorator (and Command) | S9VsDecorator | s9_a–s9_e | `CODE_DECORATOR` | ✓ |
| L10 | When to use it (and when not to) + Recap | S10Recap | s10_a–s10_d | (no code) | ✓ |

Code parity is checked mechanically (`dev/code_parity.py chain-of-responsibility-pattern …`): every `CODE_*` string
in `video.py` appears verbatim as a fenced block in both `outline.md` and the article (10/10, "all identical").

Catchphrases in both: "Handle it, or hand it on." (title card, S5, S10; article intro, L5, Recap) and "A decorator
always passes it on. A chain decides who stops it." (S9; article L9 + Recap).

**Diagrams** (Mermaid, pre-rendered; `c1` TeamLead, `c2` Manager, `c4` Director, `c5` Cfo, `c6` sender/TravelDesk,
`c3` FraudCheck, `hl` request, `good`/`bad`/`muted`): 15 total: who-signs fan-out (L1), support sequence (L2),
if/else decision ladder (L3), sender-knows-everyone fan-out (L4), chain walk + before/after insertion (L5), class
diagram + handle sequence (L6), rewired chain, unhandled-request comparison, classic vs pipeline (L7), servlet filter
sequence with `alt` (L8), Decorator vs Chain comparison (L9), when-to-use decision + recap chain (L10).

**Article-only additions** (depth, not contradictions): vocabulary and roles tables; interface-based variant where
each handler forwards itself; Template Method link for the `final handle` skeleton; unit-testing a single rule;
links to Shotgun Surgery, Long Method, Command; `web.xml` / `@WebFilter` / Spring Security `SecurityFilterChain`;
other chains (GUI event bubbling, `java.util.logging`, exception propagation); Decorator vs Chain table; complete
compilable listing with hop logging.
