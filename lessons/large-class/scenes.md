# Large Class: One Class, One Job

## Overview
- **Topic**: the Large Class (God class) code smell in Java: what it looks like, why it hurts, five signals, the
  Single Responsibility Principle and Extract Class, delegating and moving leftovers home, Extract Subclass, Extract
  Interface, a UserService example, the Long Method / Divergent Change confusion, and when big is fine.
- **Hook**: Dave, the one person at a small venue every question goes to.
- **Target Audience**: intermediate developers who know OOP but not the refactoring catalog.
- **Estimated Length**: ~8.5 minutes (12 scenes, 52 clips)
- **Key Insight**: group the fields, and the class falls apart along the seams. One reason to change per class.

## Narrative Arc
Dave's overload maps onto `ConcertManager`. Its fields fall into four in-trays; we feel the costs (scrolling,
colliding pull requests, a test that needs a mail server, no reuse), learn five signals (prefixes, method islands,
vague names, many reasons to change, heavy tests), then apply SRP with Extract Class (`Venue`, `BoxOffice`). The old
class becomes a coordinator and a leftover envious method moves home. Extract Subclass removes a festival flag,
Extract Interface gives checkout a slice, a UserService repeats the split. We separate it from Long Method and
Divergent Change, accept data holders and facades, and recap.

**Narrative pattern**: Hook → Definition → Cost → Signals → Insight → Cleanup → Variants → Second example →
Confusions → Exceptions → Recap.

**Recurring motif**: Dave and his team; one color per responsibility (venue cyan, tickets amber, mail purple,
posters blue); the God class coral.

---

## Scene 1: Ask Dave — `S1Hook`
`s1_a`–`s1_d`. Stick figure Dave; four job chips; three question cards with arrows; "on holiday" sign, chips dim,
"nothing moves". A `ConcertManager` UML box fills up and morphs into the full colored member list. Title + agenda.

## Scene 2: What It Looks Like — `S2Looks`
`s2_a`–`s2_e`. `CODE_GOD` (size 17) left; the `{ ... }` bodies boxed; field groups boxed by color while four
in-trays fill with the field names, then the methods; "Dave's desk: four in-trays"; definition card + "a.k.a. God
class".

## Scene 3: Why It Hurts — `S3Hurts`
`s3_a`–`s3_e`. A window scrolls down `CODE_GOD`; three pull-request cards converge on `ConcertManager.java`, "merge
conflict" flash; `CODE_TEST` with the mail and poster arguments boxed coral and the real check boxed green; a box
office chip chained to posters moves toward a second venue. Cost chips accumulate.

## Scene 4: How to Spot It — `S4Spotting`
`s4_a`–`s4_g`. Five-item checklist; prefix-grouped field names with underlined prefixes; a methods × fields dot grid
with island outlines; `ConcertManager` with "Manager" boxed plus other vague names; three change chips into one
class ("Divergent Change"); a long test setup with mock chips; the rule of thumb.

## Scene 5: One Reason to Change — `S5ExtractClass`
`s5_a`–`s5_e`. SRP card; the colored `ConcertManager` UML; "Extract Class"; venue members fly into a `Venue` record,
ticket members into `BoxOffice` (with a reference arrow to `Venue`), extracted members dim; `CODE_EXTRACTED`; Dave
with three helpers; "One class, one job."

## Scene 6: What Stays Behind — `S6Behind`
`s6_a`–`s6_d`. `CODE_CONCERT` with arrows to `Venue`, `BoxOffice`, `ConcertMailer` chips ("a small coordinator");
the two-line `sellTicket` highlighted; `CODE_LEFTOVER` with the `boxOffice.get…` calls boxed; "Feature Envy"; the
method flies into a `BoxOffice` UML as `revenue()`; caption.

## Scene 7: Extract Subclass — `S7Subclass`
`s7_a`–`s7_d`. `CODE_FLAG` with the festival-only fields boxed and the flag boxed coral; "empty for most concerts";
`Concert` / `Festival` UML with an inheritance arrow; morph into `CODE_FESTIVAL`; `isFestival` struck; "only for a
true is-a", "otherwise: composition (see Refused Bequest)".

## Scene 8: Extract Interface — `S8Interface`
`s8_a`–`s8_c`. A `ConcertManager` UML with three clients drawing lines to the methods they use; a `TicketSales`
interface takes over the checkout lines (dashed implements line); `CODE_INTERFACE`; "still big"; a dashed "next seam".

## Scene 9: The UserService — `S9UserService`
`s9_a`–`s9_d`. `CODE_USER_SERVICE` builds group by group with colored boxes; reason chips (security, images,
marketing, privacy law) linked to the groups; four UML classes receive the methods; caption.

## Scene 10: Commonly Confused — `S10Confused`
`s10_a`–`s10_d`. Three columns: Long Method (tall method bar), Large Class (UML), Divergent Change (three changes into
one class); "Extract Method makes it bigger" arrow, "then: Extract Class"; caption "Count jobs, not lines."

## Scene 11: When It's Acceptable — `S11Acceptable`
`s11_a`–`s11_d`. Question + "No."; a 12-field `FlightBooking` record with a check; `CODE_FACADE` with each delegation
boxed green, "wide, but thin"; the question chip "Does it change for one reason?".

## Scene 12: Recap — `S12Recap`
`s12_a`–`s12_c`. Rows Spot / Fix; Dave with his team; "Split by reason to change." / "One class, one job."

## Technical Notes
- Shared helpers from `components.py`; lesson-only helpers in `video.py`: `person`, `checklist`, `row_alpha`, `tray`,
  `color_members`, `file_tile`, `tok_underline_text`.
- Line boxes are re-added after `self.add(code)` (the opaque code background otherwise covers them).
