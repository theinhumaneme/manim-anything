# Parity table: Long Method

Article: `site/content/blog/code-smells/long-method/index.md` · Video: `lessons/long-method/video.py`
YouTube `ljsj31KlQo4` (embedded at top; master `exports/long-method_2160p60.mp4`)

| L# | Article heading | Video scene | Narration keys | Code identical | ✓ |
|---|---|---|---|---|---|
| L1 | (intro) + The method you have to scroll | S1Hook | s1_a–s1_d | (scrolling window, book) | ✓ |
| L2 | What it looks like | S2Looks | s2_a–s2_e | `CODE_LONG` | ✓ |
| L3 | Why it hurts | S3Hurts | s3_a–s3_e | `CODE_COPIED` | ✓ |
| L4 | How to spot it | S4Spotting | s4_a–s4_g | (none new) | ✓ |
| L5 | The key insight: name the intent | S5Extract | s5_a–s5_f | `CODE_EXTRACTED`, `CODE_HELPERS` | ✓ |
| L6 | Temps in the way: Replace Temp with Query and Introduce Parameter Object | S6Temps | s6_a–s6_d | `CODE_PAYSLIP`, `CODE_FINAL` | ✓ |
| L7 | A second example: the parking fee | S7Parking | s7_a–s7_e | `CODE_FEE_BEFORE`, `CODE_FEE_AFTER` | ✓ |
| L8 | When the temps are tangled: Replace Method with Method Object | S8MethodObject | s8_a–s8_d | `CODE_METHOD_OBJECT` | ✓ |
| L9 | Commonly confused: Large Class | S9LargeClass | s9_a–s9_d | (none) | ✓ |
| L10 | When it's acceptable | S10Acceptable | s10_a–s10_e | `CODE_ROUTES` | ✓ |
| L11 | Recap | S11Recap | s11_a–s11_c | (none) | ✓ |

Code parity is checked mechanically (`python3 dev/code_parity.py long-method site/content/blog/code-smells/long-method/index.md`):
all 10 `CODE_*` constants in `video.py` appear verbatim in both `outline.md` and the article. The S9 UML boxes and
S6/S7 chips are illustrative (no code claim).

Catchphrases in both: "Name the intent." · "Small methods read like a table of contents." · "A comment header is a
method name waiting to happen." · "What can't be named can't be reused or tested." · "Name the condition, not just
the block."

Cross-links: Large Class (L9, not re-taught), Feature Envy (`grossPay` only talks to `Employee`), Shotgun Surgery,
Template Method pattern (further reading).

**Diagrams** (10, pre-rendered; classes `hl`/`bad`/`good`/`warn`/`muted` + `c4` gross, `c1` tax, `c5` deductions,
`c6` printing, matching the video): four jobs fan-out (flowchart TD), the drifting copy (flowchart LR), comment →
method name (flowchart LR), extracted calls (sequenceDiagram), `Payslip` (classDiagram), parking rules
(flowchart TD decision), `PayslipPrinter` (classDiagram), Long Method vs Large Class (two subgraphs), "is it a
smell?" decision (flowchart TD), recap chain.

**Article-only additions**: "real long methods share a few shapes" list, Fowler's comment advice, line-count note,
IDE automation, the Feature Envy hint, the helper bodies of `pension`/`isGracePeriod`/`hoursStarted`, method object
as a stepping stone, "cohesive small methods" note, hot-path comment advice, further reading.
