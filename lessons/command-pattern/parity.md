# Parity table: Command Pattern

Article: `site/content/blog/patterns/command-pattern/index.md` · Video: `lessons/command-pattern/video.py` · YouTube
`XwPxBlq8ZwE` (embedded at top; master `exports/command-pattern_2160p60.mp4`)

| L# | Article heading | Video scene | Narration keys | Code identical | ✓ |
|---|---|---|---|---|---|
| L1 | (intro) + Ctrl+Z | S1Hook | s1_a–s1_d | (no code) | ✓ |
| L2 | The to-do card | S2Card | s2_a–s2_d | (no code) | ✓ |
| L3 | The obvious way: every entry point calls the document | S3Direct | s3_a–s3_d | `CODE_NAIVE` | ✓ |
| L4 | Why it breaks: undo, repeat, macros, and three copies | S4Breaks | s4_a–s4_d | (`CODE_NAIVE` reused) | ✓ |
| L5 | The key insight: turn the call into an object | S5Insight | s5_a–s5_f | `CODE_COMMAND` | ✓ |
| L6 | Building the commands | S6Commands | s6_a–s6_e | `CODE_INSERT`, `CODE_BOLD` | ✓ |
| L7 | The invoker and the history | S7History | s7_a–s7_g | `CODE_HISTORY`, `CODE_WIRING` | ✓ |
| L8 | Macros, queues and logs | S8Macro | s8_a–s8_d | `CODE_MACRO` | ✓ |
| L9 | A realistic example: a job queue | S9Jobs | s9_a–s9_g | `CODE_JOB`, `CODE_EXECUTOR` | ✓ |
| L10 | Command vs Strategy | S10VsStrategy | s10_a–s10_e | (no code) | ✓ |
| L11 | When to use it (and when not to) + Recap | S11Recap | s11_a–s11_d | (no code) | ✓ |

Code parity is checked mechanically (`dev/code_parity.py command-pattern …`): every `CODE_*` string in `video.py`
appears verbatim as a fenced block in both `outline.md` and the article (9/9, "all identical").

Catchphrases in both: "Turn the call into an object." (title card, S5, S11; article intro, L5, Recap) and "Strategy is
how. Command is what, and when." (S10; article L10 + Recap). Strategy is linked (`/blog/patterns/strategy-pattern/`),
not re-taught.

**Diagrams** (Mermaid, pre-rendered; `hl` command, `c1` InsertText, `c4` MakeBold, `c5` Macro/Center, `c2` Document,
`c6` invokers, `c3` history/undo, `good`/`bad`/`muted`): 13 total: Ctrl+Z state diagram (L1), to-do card fan-out (L2),
direct-call fan-in (L3), features-need-data fan-in (L4), roles class diagram + create/trigger sequence (L5), MakeBold
execute/undo sequence (L6), two-stack history flow (L7), macro execute vs undo comparison (L8), job queue sequence with
retry (L9), Strategy vs Command comparison (L10), when-to-use decision + recap chain (L11).

**Article-only additions**: roles table; Memento alternative for undo; a shared action/factory for the three bindings;
`List.reversed()` is Java 21; Composite note on macros; databases/collaborative editors replay logs; idempotent jobs;
Strategy vs Command table; ExportReport/CsvFormat example (also shown in S10); Chain of Responsibility link; complete
compilable editor listing.
