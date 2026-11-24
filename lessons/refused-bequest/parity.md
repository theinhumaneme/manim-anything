# Parity table: Refused Bequest

Article: `site/content/blog/code-smells/refused-bequest/index.md` · Video: `lessons/refused-bequest/video.py`
YouTube `GU_5eqpEYCg` (embedded at top; master `exports/refused-bequest_2160p60.mp4`)

| L# | Article heading | Video scene | Narration keys | Code identical | ✓ |
|---|---|---|---|---|---|
| L1 | (intro) + The sailboat you didn't want | S1Hook | s1_a–s1_d | (sailboat, UML) | ✓ |
| L2 | What it looks like | S2Looks | s2_a–s2_e | `CODE_CAR`, `CODE_REFUSED` | ✓ |
| L3 | Why it hurts | S3Hurts | s3_a–s3_e | `CODE_SERVICE`, `CODE_INSTANCEOF` | ✓ |
| L4 | The principle: Liskov substitution | S4Liskov | s4_a–s4_f | `CODE_SQUARE`, `CODE_RESIZE` | ✓ |
| L5 | How to spot it | S5Spotting | s5_a–s5_g | (none new) | ✓ |
| L6 | The key insight: inherit a promise, not just code | S6PushDown | s6_a–s6_d | `CODE_HIERARCHY` | ✓ |
| L7 | Callers ask for what they need | S7Interface | s7_a–s7_d | `CODE_SERVICEABLE` | ✓ |
| L8 | A real example: java.util.Stack | S8Stack | s8_a–s8_e | `CODE_STACK`, `CODE_DELEGATION` | ✓ |
| L9 | Commonly confused: refusing code vs refusing the interface | S9Strengths | s9_a–s9_d | (none) | ✓ |
| L10 | When it's acceptable | S10Acceptable | s10_a–s10_e | `CODE_OPTIONAL` (+ the `onStart()` hook line, quoted in the article) | ✓ |
| L11 | Recap | S11Recap | s11_a–s11_c | (none) | ✓ |

Code parity is checked mechanically (`python3 dev/code_parity.py refused-bequest site/content/blog/code-smells/refused-bequest/index.md`):
all 12 `CODE_*` constants appear verbatim in `outline.md` and the article. UML boxes, the Template Method chips and
the hook line are illustrative.

Catchphrases in both: "Inherit a promise, not just code." · "If you'd refuse it, don't inherit it." · "A subclass
must keep every promise its parent makes." · "If the is-a is false, use has-a." · "Depend on the capability, not on
the family tree."

Cross-links: Template Method pattern (fighting the skeleton), Large Class (Extract Subclass only for a true is-a),
Long Method, Feature Envy, Command and Chain of Responsibility patterns (further reading).

**Diagrams** (12, pre-rendered; `c6` Car, `c4` fuel / Vector, `c1` electric, `c5` shapes, `bad`/`good`/`hl`/`warn`/
`muted`/`amber`): analogy mapping, `ElectricCar` class diagram, crash sequence diagram, `instanceof` fan-out,
Square vs Rectangle flowchart, "is the is-a real?" decision, after-hierarchy class diagram, `Serviceable` class
diagram, Stack before/after (two subgraphs), Template Method skeleton, acceptable decision, recap. Plus two tables
(costs, two strengths).

**Article-only additions**: costs table, Liskov citation, Square/Rectangle alternatives, more throw/dummy variants,
composition over inheritance, `ArrayDeque` recommendation, strengths table, `List` optional operations, further
reading.
