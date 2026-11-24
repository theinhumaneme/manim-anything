# Parity table: Large Class

Article: `site/content/blog/code-smells/large-class/index.md` · Video: `lessons/large-class/video.py`
YouTube `zpZ8paXg59g` (embedded at top; master `exports/large-class_2160p60.mp4`)

| L# | Article heading | Video scene | Narration keys | Code identical | ✓ |
|---|---|---|---|---|---|
| L1 | (intro) + Ask Dave | S1Hook | s1_a–s1_d | (Dave, UML) | ✓ |
| L2 | What it looks like | S2Looks | s2_a–s2_e | `CODE_GOD` | ✓ |
| L3 | Why it hurts | S3Hurts | s3_a–s3_e | `CODE_TEST` | ✓ |
| L4 | How to spot it | S4Spotting | s4_a–s4_g | (none new); usage table = video grid | ✓ |
| L5 | The key insight: one reason to change | S5ExtractClass | s5_a–s5_e | `CODE_EXTRACTED` | ✓ |
| L6 | What stays behind | S6Behind | s6_a–s6_d | `CODE_CONCERT`, `CODE_LEFTOVER` | ✓ |
| L7 | Fields only some objects use: Extract Subclass | S7Subclass | s7_a–s7_d | `CODE_FLAG`, `CODE_FESTIVAL` | ✓ |
| L8 | Different clients, different slices: Extract Interface | S8Interface | s8_a–s8_c | `CODE_INTERFACE` | ✓ |
| L9 | A second example: the UserService | S9UserService | s9_a–s9_d | `CODE_USER_SERVICE` | ✓ |
| L10 | Commonly confused: Long Method and Divergent Change | S10Confused | s10_a–s10_d | (none) | ✓ |
| L11 | When it's acceptable | S11Acceptable | s11_a–s11_d | `CODE_FACADE` | ✓ |
| L12 | Recap | S12Recap | s12_a–s12_c | (none) | ✓ |

Code parity is checked mechanically (`python3 dev/code_parity.py large-class site/content/blog/code-smells/large-class/index.md`):
all 10 `CODE_*` constants appear verbatim in `outline.md` and the article. UML boxes and chips are illustrative.

Catchphrases in both: "One class, one job." · "Split by reason to change." · "Group the fields, and the class falls
apart along the seams." · "Don't make every question go to Dave." · "Count jobs, not lines."

Cross-links: Shotgun Surgery (Divergent Change, linked to its section, not re-taught), Feature Envy (leftover
`revenue()`), Long Method, Refused Bequest (composition over a false is-a), Command pattern (further reading).

**Diagrams** (11, pre-rendered; `bad` God class, `c1` venue, `c4` tickets, `c5` mail, `c6` posters, plus
`hl`/`good`/`warn`): Ask Dave fan-in, four in-trays, PR collision, before/after Extract Class (two subgraphs),
`Concert` class diagram, Move Method of the leftover, `Festival` class diagram, `TicketSales` class diagram,
UserService split, "does it change for one reason?" decision, recap chain. Plus two tables (usage grid,
three-smell comparison).

**Article-only additions**: real God-class sizes, the shared venue column note, `ConcertMailer`/`Poster`
extraction, the class diagram, composition alternative, Interface Segregation, security-review bonus, comparison
table, generated code, further reading.
