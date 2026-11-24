# Lesson outline: Shotgun Surgery

- **Slug**: `shotgun-surgery` · **Site section**: `code-smells` · **Article**: `site/content/blog/code-smells/shotgun-surgery/index.md`
- **Video**: YouTube [`qmyfHYreYZ8`](https://youtu.be/qmyfHYreYZ8) · `lessons/shotgun-surgery/video.py` (scenes), `narration.py` (voiceover), `scenes.md` (plan); master `shotgun-surgery_2160p60.mp4`
- **Audience**: intermediate developers (know Java and OOP, not the refactoring catalog), ~9 min
- **Code language**: Java · **Video placement in article**: top
- **Catchphrases**: "One change, one place." · "Things that change together belong together." ·
  "Give the knowledge a single owner."
- **Running example**: an online shop with membership tiers. The rule "what does GOLD get?" is copied into
  `PriceCalculator`, `ShippingService`, `LoyaltyService` and `InvoicePrinter`; the business adds PLATINUM. Second
  example: a display date format copied into many pages.
- **Builds on**: the State lesson's MAINTENANCE ripple (`/blog/patterns/state-pattern/`) and Feature Envy
  (`/blog/code-smells/feature-envy/`).
- **Colors** (same everywhere; Mermaid classes in brackets): the change / requirement yellow `#FFE14D` [`hl`/`warn`],
  edits / wounds coral `#FF6F61` [`bad`], the single owner (`Tier`, `Dates`) green `#83C167` [`good`/`c2`],
  PriceCalculator amber `#F4B400` [`c4`], ShippingService cyan `#58C4DD` [`c1`], LoyaltyService purple `#9A72AC` [`c5`],
  InvoicePrinter blue `#9CC3FF` [`c6`]. Divergent Change purple `#9A72AC` [`c5`].

Code below is the **single source of truth**: `video.py` copies these strings byte-for-byte (constants named in brackets)
and the article uses the same blocks.

---

## L1: One small change, five files (hook)

- **Point**: a one-sentence business request ("add a Platinum tier") turns into many small edits spread over many
  classes. That's **Shotgun Surgery**.
- **Analogy**: a shotgun: one pull of the trigger, many small holes in many places.
- **Example**: the product manager asks for PLATINUM; the developer opens five files.
- **Code**: (none; the request card)
- **Visual**: a request card "Add a Platinum tier"; a shotgun spread of yellow lines from it to five file tiles
  (PriceCalculator, ShippingService, LoyaltyService, InvoicePrinter, Tier constants), each getting a small coral "+1
  edit" mark. Title card **Shotgun Surgery**, subtitle "One change, one place."
- **Takeaway**: when one change means many small edits in many classes, the code is telling you something.

## L2: What it looks like

- **Point**: the same piece of knowledge ("what does a GOLD customer get?") is copied into many classes. Each copy is
  tiny and harmless; together they form the smell. Fowler: *every time you make a change, you have to make a lot of
  little edits to a lot of different classes.* The State lesson showed the same shape inside one class: adding
  MAINTENANCE touched every method's `switch`.
- **Analogy**: a family recipe copied onto index cards in four kitchens. Change the salt, update every card.
- **Example**: four classes, four `tier.equals("GOLD")` checks.
- **Code** [`CODE_SCATTERED`]:

```java
// PriceCalculator
if (tier.equals("GOLD")) price = price * 0.90;

// ShippingService
if (tier.equals("GOLD")) return 0.0;

// LoyaltyService
int points = tier.equals("GOLD") ? base * 3 : base;

// InvoicePrinter
String badge = tier.equals("GOLD") ? "Gold member" : "";
```

- **Visual**: the four snippets as four class panels (each in its color); every `"GOLD"` gets a yellow box; a
  "recipe card" icon is copied into each. Then a small callback panel: the State lesson's vending machine methods each
  gaining `+ case MAINTENANCE` (link shown in the article).
- **Takeaway**: one rule, many copies.

## L3: Why it hurts

- **Point**: PLATINUM must be added in four places. Miss one and nothing fails to compile: Platinum customers quietly
  pay for shipping. It hurts because (1) it's **easy to miss a spot** (bugs), (2) every change is **slow** (find, edit,
  review, test N files), (3) **merge conflicts** grow, and (4) the rule **lives nowhere**: nobody can read "what
  Platinum gets" in one place.
- **Analogy**: you updated three recipe cards; the fourth kitchen still uses too much salt.
- **Example**: three edits made, `ShippingService` forgotten.
- **Code** [`CODE_PLATINUM_EDITS`]:

```java
// PriceCalculator
if (tier.equals("GOLD")) price = price * 0.90;
if (tier.equals("PLATINUM")) price = price * 0.85;

// LoyaltyService
int points = tier.equals("GOLD") ? base * 3
           : tier.equals("PLATINUM") ? base * 5 : base;
```

- **Visual**: the four panels; three get a green "+ PLATINUM" line, `ShippingService` stays unchanged and gets a dashed
  coral "forgotten" ring; a customer chip "Platinum customer pays shipping" appears. Four cost chips: missed spots ·
  slow changes · merge conflicts · the rule lives nowhere.
- **Takeaway**: the danger isn't the edits you make; it's the one you forget.

## L4: How to spot it

- **Point**: four signals.
  1. **Search hits**: the same literal or condition in many files (`grep "GOLD"`).
  2. **Co-change**: version control shows the same files changing together, commit after commit.
  3. **Parallel conditionals**: the same `switch`/`if` chain on the same type code in several classes.
  4. **Checklists**: a wiki page or comment that says "when you add a tier, also update…".
- **Analogy**: the trail the shotgun leaves.
- **Example**: grep output for `"GOLD"`.
- **Code** [`CODE_GREP`]:

```text
$ grep -rn '"GOLD"' src/
src/pricing/PriceCalculator.java:41:   if (tier.equals("GOLD")) ...
src/shipping/ShippingService.java:27:  if (tier.equals("GOLD")) ...
src/loyalty/LoyaltyService.java:63:    tier.equals("GOLD") ? ...
src/billing/InvoicePrinter.java:88:    tier.equals("GOLD") ? ...
```

- **Visual**: checklist on the left (numbered); right: the grep output types in, then a co-change grid (commits ×
  files, dots where a file changed; the four tier files light up together in every tier commit), then a sticky note
  "When adding a tier, also update: …".
- **Takeaway**: if the files always change together, the knowledge wants to live together.

## L5: The key insight: give the knowledge a single owner

- **Point**: the fix is the opposite of scattering: **consolidate**. Pick one owner for the knowledge and use **Move
  Method** and **Move Field** to bring every copy there. Here the owner is a `Tier` enum that knows each tier's price
  factor, free shipping, points multiplier and badge, and exposes behavior (not just data).
- **Analogy**: one master recipe card in one place; every kitchen reads from it.
- **Example**: `Tier` enum; the four callers become one-liners.
- **Code** [`CODE_TIER`, `CODE_CALLERS`]:

```java
enum Tier {
    STANDARD(1.00, false, 1, ""),
    GOLD    (0.90, true,  3, "Gold member");

    private final double priceFactor;
    private final boolean freeShipping;
    private final int pointsMultiplier;
    private final String badge;

    Tier(double priceFactor, boolean freeShipping,
         int pointsMultiplier, String badge) {
        this.priceFactor = priceFactor;
        this.freeShipping = freeShipping;
        this.pointsMultiplier = pointsMultiplier;
        this.badge = badge;
    }

    double price(double base) { return base * priceFactor; }
    boolean freeShipping()    { return freeShipping; }
    int points(int base)      { return base * pointsMultiplier; }
    String badge()            { return badge; }
}
```

```java
// PriceCalculator
price = tier.price(price);

// ShippingService
if (tier.freeShipping()) return 0.0;

// LoyaltyService
int points = tier.points(base);

// InvoicePrinter
String badge = tier.badge();
```

- **Visual**: the four class panels; from each, the GOLD rule (value) flies into one green `Tier` card (Move Field /
  Move Method labels); the panels morph into `CODE_CALLERS`. Then `CODE_TIER` in full.
- **Takeaway**: **Give the knowledge a single owner.**

## L6: One change, one place (and the Feature Envy link)

- **Point**: now PLATINUM is **one line**, in one file, and the compiler checks every use. Link to Feature Envy:
  consolidating data alone can *create* envy (callers asking `Tier` for numbers and doing the math themselves). Keep
  the behavior on the owner (`tier.price(price)`, not `price * tier.getPriceFactor()`). Moving envious methods home is
  how you prevent shotgun surgery in the first place.
- **Analogy**: change the master card; every kitchen gets it.
- **Example**: adding PLATINUM after the refactoring.
- **Code** [`CODE_TIER_PLATINUM`, `CODE_ENVY_AGAIN`]:

```java
enum Tier {
    STANDARD(1.00, false, 1, ""),
    GOLD    (0.90, true,  3, "Gold member"),
    PLATINUM(0.85, true,  5, "Platinum member");
```

```java
// envy again: the caller does Tier's math
price = price * tier.getPriceFactor();

// behavior stays with the owner
price = tier.price(price);
```

- **Visual**: the request card from L1 returns; this time one yellow line goes to `Tier`, the PLATINUM line slides in
  (green flash); the four callers stay grey ("unchanged"). Then the envy snippet: the first line boxed coral with a
  link chip "Feature Envy", the second boxed green.
- **Takeaway**: **One change, one place.**

## L7: Inline Class: when the pieces are tiny classes

- **Point**: sometimes the scattered knowledge already lives in classes, but tiny ones that always change together.
  **Inline Class** merges them into one owner. (Too many tiny classes are the other way to scatter.)
- **Analogy**: three drawers that each hold one spoon: put the spoons in one drawer.
- **Example**: `TierDiscount`, `TierShipping`, `TierPoints`, each with its own `"GOLD"` check, inlined into `Tier`.
- **Code** [`CODE_TINY`]:

```java
class TierDiscount {
    double factor(String t) { return t.equals("GOLD") ? 0.90 : 1.00; }
}

class TierShipping {
    boolean isFree(String t) { return t.equals("GOLD"); }
}

class TierPoints {
    int multiplier(String t) { return t.equals("GOLD") ? 3 : 1; }
}
```

- **Visual**: three small class boxes, each with a coral `"GOLD"` box; a PLATINUM request sends three edits. Inline
  Class: the three boxes slide together and merge into one green `Tier` box with `price()`, `freeShipping()`,
  `points()`.
- **Takeaway**: classes that always change together should be one class.

## L8: A second example: the date format

- **Point**: a realistic everyday case: the display date format `"dd/MM/yyyy"` copied into many pages. The business
  switches to ISO dates; every page needs an edit. Fix: one owner (`Dates.display`) via Extract Method + Move Method.
  A shared constant alone helps, but the *behavior* (formatting) belongs with it too.
- **Analogy**: one clock on the wall instead of a watch on every wrist set by hand.
- **Example**: `OrderPage`, `InvoicePdf`, `ReminderEmail`.
- **Code** [`CODE_DATES_BEFORE`, `CODE_DATES`]:

```java
// OrderPage
String shown = date.format(DateTimeFormatter.ofPattern("dd/MM/yyyy"));

// InvoicePdf
pdf.text(due.format(DateTimeFormatter.ofPattern("dd/MM/yyyy")));

// ReminderEmail
body += when.format(DateTimeFormatter.ofPattern("dd/MM/yyyy"));
```

```java
final class Dates {
    private static final DateTimeFormatter DISPLAY =
        DateTimeFormatter.ofPattern("dd/MM/yyyy");

    static String display(LocalDate date) {
        return date.format(DISPLAY);
    }
}
```

- **Visual**: the three snippets with the pattern boxed coral; the "use ISO dates" request; the patterns fly into the
  green `Dates` class; callers shrink to `Dates.display(date)`; the ISO change is now one edit inside `Dates`.
- **Takeaway**: duplicated *behavior* needs an owner, not just a shared constant.

## L9: The classic opposite: Divergent Change

- **Point**: **Divergent Change** is the mirror image. Shotgun Surgery: **one change → many classes**. Divergent
  Change: **one class → changes for many different reasons** (a `Customer` class edited for tax rules, for email
  templates, and for the database schema). Fix Shotgun Surgery by **consolidating** (Move Method/Field, Inline Class);
  fix Divergent Change by **splitting** (Extract Class), one class per reason to change. Both aim for the same thing:
  **things that change together belong together** (the Single Responsibility Principle, read as "one reason to
  change").
- **Analogy**: one blast hitting many targets vs one target hit by many blasts.
- **Example**: PLATINUM → four classes vs `Customer` ← tax, email, database.
- **Code**: (none)
- **Visual**: two diagrams side by side: left, one yellow change fanning out to four classes (coral); right, three
  differently colored changes (tax, email, database) converging on one `Customer` class (purple). Under each: the fix
  (consolidate / split).
- **Takeaway**: **Things that change together belong together.** Shotgun Surgery spreads one reason over many
  classes; Divergent Change packs many reasons into one class.

## L10: When it's acceptable

- **Point**: some spread is the price of a good structure. Adding a field that travels through layers (entity, DTO,
  form, API) touches several files by design; keep the hops few and co-located. Across service or team boundaries, a
  little duplication can be cheaper than shared coupling. And don't consolidate on the first repeat: wait until the
  copies are the same knowledge, not just similar-looking code (rule of three).
- **Analogy**: a hospital has many departments on purpose.
- **Example**: `phone` added to `CustomerEntity`, `CustomerDto`, the form and the API.
- **Code**: (none)
- **Visual**: a layer stack (UI, API, Domain, Database) with a "+ phone" edit on each, labeled "by design: one change
  per layer"; two services with their own copy, labeled "deliberate duplication"; a "same knowledge?" question.
- **Takeaway**: spread across *layers or boundaries* can be deliberate; spread of *one rule* is the smell.

## L11: Recap

- **Point**: definition, signals, fixes, the opposite.
- **Analogy**: one master recipe card.
- **Example**: (recap chain) spot the trail → pick a single owner → move the copies there → one change, one place.
- **Code**: (none)
- **Visual**: recap rows (Spot / Fix / Opposite), final card "Things that change together belong together. One
  change, one place."
- **Takeaway**: **One change, one place.**
