# Chain of Responsibility: Handle It, or Hand It On

## Overview
- **Topic**: the Chain of Responsibility pattern in Java: a request travels along a chain of handlers; each one
  handles it or hands it on; the sender only knows the first link and the chain is built from outside. Expense
  approval as the running example, servlet filters as the realistic one, Decorator (and Command) as the confusions.
- **Hook**: a 3,000 conference flight needs an approval. Team lead (up to 1,000), manager (5,000), director (25,000):
  who should it go to? The sender shouldn't have to know.
- **Target Audience**: intermediate developers who know Java classes, abstract classes and interfaces.
- **Estimated Length**: ~9.5 minutes (10 scenes, 53 clips)
- **Key Insight**: every handler gets the same tiny job (handle it, or hand it on to its next handler), so the sender
  is decoupled from the receivers and the chain's shape becomes configuration.

## Narrative Arc
A request with no obvious receiver poses the puzzle. Customer-support escalation gives the vocabulary (request,
handler, next, sender). The honest if/else ladder works, then grows rung by rung (fraud check, travel desk,
vacation) until the sender knows every approver, limit and order. The insight turns each rung into a link that
handles or hands on; we build it in Java with a `final handle` in an abstract base class, rewire it from outside,
deal with the request nobody handles (a `Cfo` at the end), contrast classic vs pipeline chains, meet servlet
filters, separate it from Decorator and Command, and close with when to use it and the recap.

**Narrative pattern used**: puzzle → analogy + vocabulary → naive → why it breaks → insight → build → design choices
and pitfalls → real example → commonly confused patterns → when / when not → recap.

**Recurring motif**: the **row of colored handler boxes joined by `next` arrows**, with a **yellow request card**
hopping along the top until a box turns solid with a ✓.

---

## Scene 1: Who signs this? (Hook): `S1Hook`
**Narration**: `s1_a`–`s1_d` · **Outline**: L1
- Expense card "flight to Lisbon · 3,000" (left), three desks with limits (right), dashed "?" lines, a Submit button
  press, "the sender shouldn't have to know"; title card + "Handle it, or hand it on." (green / yellow).

## Scene 2: Calling customer support: `S2Support`
**Narration**: `s2_a`–`s2_e` · **Outline**: L2
- Phone ("one number") → Front desk (passwords) → Specialist (billing) → Engineer (real bugs); the ticket "app crashes
  on login" hops desk to desk with "pass it on" notes, ✓ fixed at the engineer; ring around the phone, "you never
  chose who would answer"; four vocabulary cards: request · handler · next · sender.

## Scene 3: The if/else ladder: `S3Ladder`
**Narration**: `s3_a`–`s3_d` · **Outline**: L3
- `CODE_NAIVE` (size 17, left) builds rung by rung; each rung boxed in its approver's color with an arrow to a
  `teamLead` / `manager` / `director` chip; the `throw` line coral; "✓ short · readable · works … for now".

## Scene 4: Why it breaks: `S4Breaks`
**Narration**: `s4_a`–`s4_e` · **Outline**: L4
- Three request chips; `morph` from `CODE_NAIVE` to `CODE_NAIVE_GROWN` (size 14), new rungs and
  `&& !manager.onVacation()` coral; "another rung, same method"; "order matters" note.
- Fan-out: `ExpenseService` → five approver chips with their order and limits.
- Two thumbnail copies ("expenses" / "sales department") drifting apart; "✗ no rule can be tested on its own";
  caption "The problem isn't the if statements. The sender knows too much."

## Scene 5: Handle it, or hand it on: `S5Insight`
**Narration**: `s5_a`–`s5_e` · **Outline**: L5
- "any handler" box: look at the request → "mine? handle it" / "not mine? hand it on".
- Chain row sender → TeamLead → Manager → Director ("its own rule", "knows only the first link"); the 3,000 card
  hops: TeamLead "too big: hand it on", Manager ✓ "mine: signed", Director dims, "stops here".
- A pink FraudCheck box drops in at the front; the others slide right; "unchanged" under each; "the chain is built
  from the outside"; catchphrase.

## Scene 6: Building it in Java: `S6Build`
**Narration**: `s6_a`–`s6_g` · **Outline**: L6
- `CODE_HANDLER` (size 15, left) with side labels: the next link; set it, return it; handle it (green) / hand it on
  (yellow) / fail loudly (coral); `final` boxed "no subclass can break it"; the two abstract methods.
- `CODE_APPROVERS` (size 17) class by class, limits boxed; "two lines each · knows nothing about the others".
- `CODE_CLIENT` (size 16, top) while the chain assembles below, one box per `linkTo` line; the card travels:
  TeamLead "no: hand it on", Manager ✓ "yes: signed", Director "never sees it".

## Scene 7: Design choices and pitfalls: `S7Design`
**Narration**: `s7_a`–`s7_g` · **Outline**: L7
- `CODE_ENDS` lines 0–3 (FraudCheck, own panel); FraudCheck and TravelDesk slide in at the front of the row;
  "unchanged" under the old links. `CODE_REWIRED` (size 17): "the order is configuration".
- The 40,000 "new office" card runs past all three links and tumbles off the dashed end; "our base class:
  IllegalStateException" vs "careless version: [ghost] vanishes"; "the request nobody handles".
- The purple Cfo link joins the end (`CODE_ENDS` lines 5–8), the card stops there ✓ "always answers".
- Classic (A → B ✓ → C dimmed) vs pipeline (✓ ✓ ✓, "web middleware"); log panel with "log each hop · keep chains
  short".

## Scene 8: Servlet filters: `S8Filters`
**Narration**: `s8_a`–`s8_g` · **Outline**: L8
- Row TimingFilter → AuthFilter → ReportServlet; a `GET /reports` packet without a session stops at AuthFilter
  (✗ stop), turns into `401 Unauthorized` and returns; the servlet dims "never runs".
- `CODE_AUTH` (size 14): parameters boxed, the error branch green "handle it: stop here", `chain.doFilter` yellow
  "hand it on". `CODE_TIMING` (size 14): before / the rest of the chain / after.
- A packet with a session goes all the way to the servlet ✓ and back through TimingFilter ("took 42 ms"); "the
  servlet never knows the filters exist"; chips "listed in configuration", "Spring Security: same idea".

## Scene 9: vs Decorator (and Command): `S9VsDecorator`
**Narration**: `s9_a`–`s9_e` · **Outline**: L9
- Two columns: nested Buffered / GZIP / File input stream boxes with `CODE_DECORATOR` and a `read()` arrow going all
  the way in ("always forwards, adds behavior") vs a vertical chain where the card stops at Manager ("any link may
  stop it").
- Command card ("the request as an object") vs Chain card ("who handles it"); an `ApproveCommand` chip rides into a
  chain ("they work well together"); two-line catchphrase.

## Scene 10: When to use it + recap: `S10Recap`
**Narration**: `s10_a`–`s10_d` · **Outline**: L10
- "Use it when…" three checks; "Skip it when…" three ✗ rows with the alternative in yellow.
- Recap column: if / else ladder ✗ → each handler: one rule, one neighbor → handle it, or hand it on → the chain is
  built from outside → its end always answers. Final chain row + catchphrase.

---

## Color Palette
- Request yellow `#FFE14D` · TeamLead / front desk cyan `#58C4DD` · Manager / specialist green `#83C167` · Director /
  engineer amber `#F4B400` · Cfo purple `#9A72AC` · sender, client, TravelDesk blue `#9CC3FF` · FraudCheck, AuthFilter,
  Command pink `#F28FAD` · ladder and failures coral `#FC6255`
- Background: slate `#2A2F37` (shared theme)

## Technical Notes
- After revealing code line by line, `self.bring_to_back(code)` registers the block *behind* any highlight boxes
  (a plain `self.add(code)` re-adds the panel on top and hides them).
- `part_bg(cb, i, j)` draws a panel around a subset of lines, so one class of `CODE_ENDS` can be shown at a time
  while the block stays byte-identical to the outline.
- Handler boxes are dimmed with `dim()` (stroke/fill opacity separately; `set_opacity` would make fills solid).
