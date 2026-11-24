# Parity table: Shotgun Surgery

Article: `site/content/blog/code-smells/shotgun-surgery/index.md` · Video: `lessons/shotgun-surgery/video.py`
YouTube `qmyfHYreYZ8` (embedded at top; master `shotgun-surgery_2160p60.mp4`)

| L# | Article heading | Video scene | Narration keys | Code identical | ✓ |
|---|---|---|---|---|---|
| L1 | (intro) + One small change, five files | S1Hook | s1_a–s1_d | (request card, five files) | ✓ |
| L2 | What it looks like | S2Looks | s2_a–s2_e | `CODE_SCATTERED`; State lesson link | ✓ |
| L3 | Why it hurts | S3Hurts | s3_a–s3_d | `CODE_PLATINUM_EDITS` | ✓ |
| L4 | How to spot it | S4Spotting | s4_a–s4_f | `CODE_GREP`; co-change table = video grid | ✓ |
| L5 | The key insight: give the knowledge a single owner | S5SingleOwner | s5_a–s5_e | `CODE_TIER`, `CODE_CALLERS` | ✓ |
| L6 | One change, one place | S6OnePlace | s6_a–s6_d | `CODE_TIER_PLATINUM`, `CODE_ENVY_AGAIN` | ✓ |
| L7 | Inline Class: when the pieces are tiny classes | S7InlineClass | s7_a–s7_d | `CODE_TINY` | ✓ |
| L8 | A second example: the date format | S8Dates | s8_a–s8_d | `CODE_DATES_BEFORE`, `CODE_DATES` | ✓ |
| L9 | The classic opposite: Divergent Change | S9Divergent | s9_a–s9_e | (none); diagram = video split screen | ✓ |
| L10 | When it's acceptable | S10Acceptable | s10_a–s10_e | (none) | ✓ |
| L11 | Recap | S11Recap | s11_a–s11_c | (none) | ✓ |

Code parity is checked mechanically: every `CODE_*` string in `video.py` appears verbatim as a fenced ```` ```java ````
/ ```` ```text ```` block in both `outline.md` and the article. Video panels are the blank-line-separated parts of those
constants; the `Tier` header shown in S6 is the first three lines of `CODE_TIER`. The S4 `switch (tier)` chips are
illustrative only (no code claim).

Catchphrases in both: "One change, one place." · "Things that change together belong together." · "Give the
knowledge a single owner." · "It isn't the edits you make. It's the one you forget."

Cross-links: State pattern (MAINTENANCE ripple, linked to its "switch in every method" section; not re-taught),
Feature Envy (both directions: consolidation can create envy, moving envious methods prevents the smell), Strategy.

**Diagrams** (11, pre-rendered; classes `hl`/`bad`/`good`/`warn`/`muted` + generic `c1` ShippingService, `c4`
PriceCalculator, `c5` LoyaltyService / Customer, `c6` InvoicePrinter, matching the video colors): request fan-out,
one-rule-four-copies, the forgotten edit, before/after single owner (two subgraphs), `Tier` class diagram, PLATINUM
after the refactoring, Inline Class merge, `Dates` owner, Shotgun Surgery vs Divergent Change (two subgraphs),
"is this spread a smell?" decision, recap chain.

**Article-only additions** (depth, not contradictions): the State lesson's fix being the State pattern; co-change
table and how to get it from git; Switch Statements link; class diagram; enum compile-time safety detail; "too many
tiny classes" note; why date formatting is behavior (zone, locale, null); Shotgun vs Divergent table; layers /
boundaries / rule-of-three details; further reading.
