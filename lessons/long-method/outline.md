# Lesson outline: Long Method

- **Slug**: `long-method` · **Site section**: `code-smells` · **Article**: `site/content/blog/code-smells/long-method/index.md`
- **Video**: YouTube [`ljsj31KlQo4`](https://youtu.be/ljsj31KlQo4) · `lessons/long-method/video.py` (scenes), `narration.py` (voiceover), `scenes.md` (plan); master `exports/long-method_2160p60.mp4`
- **Audience**: intermediate developers (know Java and OOP, not the refactoring catalog), ~9 min
- **Code language**: Java · **Video placement in article**: top
- **Catchphrases**: "Name the intent." · "Small methods read like a table of contents." ·
  "A comment header is a method name waiting to happen."
- **Running example**: a payroll app. `printPayslip(Employee e)` computes gross pay (with overtime), tax, pension and
  net pay, then prints the payslip, all in one method. Second example: a parking garage's `fee(Ticket, LocalDateTime)`
  with nested conditionals.
- **Analogy**: a book with no chapters and no table of contents. To find one thing, you read everything.
- **Colors** (same everywhere; Mermaid class in brackets): gross pay amber `#F4B400` [`c4`], tax cyan `#58C4DD` [`c1`],
  pension / deductions purple `#9A72AC` [`c5`], printing blue `#9CC3FF` [`c6`], extracted / named methods green
  `#83C167` [`good`/`c2`], pain / the smell coral `#FF6F61` [`bad`/`c3`], yellow `#FFE14D` = emphasis [`hl`].
  Parking: grace period cyan [`c1`], night purple [`c5`], hourly rate amber [`c4`].

Code below is the **single source of truth**: `video.py` copies these strings byte-for-byte (constants named in brackets)
and the article uses the same blocks.

---

## L1: The method you have to scroll (hook)

- **Point**: a bug report ("overtime is wrong") sends you into a method so long you scroll and scroll to find the
  part that matters. Long methods hide where things are.
- **Analogy**: a book with no chapters and no table of contents: to find one recipe, you read the whole book.
- **Example**: `printPayslip`, the real version is two hundred lines long.
- **Code**: (none yet; a tall stack of grey code lines scrolls past)
- **Visual**: a bug ticket "Overtime pay is wrong"; a column of faint code lines scrolls upward inside a window
  named `printPayslip(Employee e)`; a scrollbar thumb moves and a counter runs "line 1 of 200" to "line 200 of 200".
  Then a closed book ("no chapters") next to a contents page full of question marks. Title
  card **Long Method**, subtitle "Name the intent."
- **Takeaway**: when you have to read everything to find anything, the method is too long.

## L2: What it looks like

- **Point**: **Long Method** (Fowler, *Refactoring*): a method that does too much. Four tell-tale shapes: you have to
  scroll, comment headers mark its sections, many temporary variables, deep nesting. Here: one method, four jobs
  (gross pay, tax, deductions, printing).
- **Analogy**: the comment headers are chapter titles scribbled in the margin.
- **Example**: a short version of `printPayslip`.
- **Code** [`CODE_LONG`]:

```java
void printPayslip(Employee e) {
    // calculate gross pay
    double gross = e.getHourlyRate() * Math.min(e.getHours(), 40);
    if (e.getHours() > 40) {
        gross += (e.getHours() - 40) * e.getHourlyRate() * 1.5;
    }
    // calculate tax
    double tax;
    if (gross > 1000) {
        tax = gross * 0.3;
    } else {
        tax = gross * 0.2;
    }
    // deductions
    double pension = gross * 0.05;
    double net = gross - tax - pension;
    // print the payslip
    System.out.println("Payslip for " + e.getName());
    System.out.println("Gross:   " + gross);
    System.out.println("Tax:     " + tax);
    System.out.println("Pension: " + pension);
    System.out.println("Net:     " + net);
}
```

- **Visual**: the code on the left; each section gets a colored bracket on the right (gross amber, tax cyan,
  deductions purple, print blue) and a label. The four comment headers glow yellow ("chapter titles in the margin").
  The temps `gross`, `tax`, `pension`, `net` get boxed. Definition card.
- **Takeaway**: one method, four jobs, each marked by a comment instead of a name.

## L3: Why it hurts

- **Point**: long methods are hard to understand (you juggle every temp in your head), hard to change (where is the
  overtime rule?), impossible to reuse (HR wants net pay on a dashboard, so the lines get copied), hard to test (the
  only output is printed text), and bugs hide in the middle.
- **Analogy**: reading the whole book to find one recipe, then photocopying the page.
- **Example**: the HR dashboard request; the copied net-pay lines.
- **Code** [`CODE_COPIED`]:

```java
// DashboardService: copied from printPayslip
double gross = e.getHourlyRate() * Math.min(e.getHours(), 40);
if (e.getHours() > 40) {
    gross += (e.getHours() - 40) * e.getHourlyRate() * 1.5;
}
double tax = gross > 1000 ? gross * 0.3 : gross * 0.2;
double net = gross - tax - gross * 0.05;
```

- **Visual**: a "working memory" panel where `gross`, `tax`, `pension`, `net` stack up as chips while a reader scans;
  then the request card "Show net pay on the HR dashboard"; `CODE_COPIED` appears beside the original with a coral
  "copy" link. Cost chips: hard to read · hard to change · can't reuse · hard to test.
- **Takeaway**: what can't be named can't be reused or tested.

## L4: How to spot it

- **Point**: five signals. 1. **You scroll**: it doesn't fit on one screen. 2. **Comment headers** mark sections.
  3. **Many temps** that live for the whole method. 4. **Deep nesting** (arrow-shaped code). 5. **Hard to name**: the
  honest name needs an "and" (`calculateAndTaxAndPrint`). Rule of thumb: it's not the line count, it's the distance
  between *what* the method does and *how* it does it.
- **Analogy**: a chapter title in the margin means the chapter is missing.
- **Example**: `CODE_LONG` passes all five tests.
- **Code**: (none new)
- **Visual**: a numbered checklist on the left; a miniature of `CODE_LONG` on the right with a highlight per test
  (a dashed "your screen" frame, comment boxes with the caption "a method name waiting to happen", temp boxes with
  lifetime bars, an arrow-shaped silhouette of nested code, a name chip `calculateAndTaxAndPrint()` with each "And"
  underlined). Then "not a line count": a double arrow between "what it does" and "how it does it".
- **Takeaway**: **a comment header is a method name waiting to happen.**

## L5: The key insight: name the intent (Extract Method)

- **Point**: **Extract Method**: take a section, move it into its own method, and name the method after *what* it does,
  not *how*. Each comment header becomes a method name. The original method now reads like a table of contents.
- **Analogy**: give the book chapters and a table of contents.
- **Example**: `printPayslip` becomes four calls; `grossPay` and `tax` are shown extracted.
- **Code** [`CODE_EXTRACTED`, `CODE_HELPERS`]:

```java
void printPayslip(Employee e) {
    double gross = grossPay(e);
    double tax = tax(gross);
    double pension = pension(gross);
    printLines(e, gross, tax, pension);
}
```

```java
double grossPay(Employee e) {
    double gross = e.getHourlyRate() * Math.min(e.getHours(), 40);
    if (e.getHours() > 40) {
        gross += (e.getHours() - 40) * e.getHourlyRate() * 1.5;
    }
    return gross;
}

double tax(double gross) {
    return gross > 1000 ? gross * 0.3 : gross * 0.2;
}
```

- **Visual**: the colored sections of `CODE_LONG` fly out into green method chips named after their comments
  (`grossPay`, `tax`, `pension`, `printLines`); the method collapses into `CODE_EXTRACTED`, beside a table-of-contents
  card (Chapter 1 gross pay … Chapter 4 print). Then `CODE_HELPERS`. The overtime bug now has an address:
  `grossPay`. Catchphrase.
- **Takeaway**: **Name the intent. Small methods read like a table of contents.**

## L6: Temps in the way: Replace Temp with Query, Introduce Parameter Object

- **Point**: temporary variables make extraction hard: every extracted piece needs them passed in, so parameter lists
  grow (`printLines` takes four). **Replace Temp with Query** turns a temp into a method you call when needed
  (`pension()`, `net()`). **Introduce Parameter Object** groups values that travel together into one object
  (`Payslip`). The dashboard now reuses `slip.net()` instead of copying lines.
- **Analogy**: instead of passing four loose pages around, staple them into one booklet.
- **Example**: `gross`, `tax`, `pension`, `net` become a `Payslip` record.
- **Code** [`CODE_PAYSLIP`, `CODE_FINAL`]:

```java
record Payslip(double gross, double tax) {
    double pension() { return gross * 0.05; }
    double net()     { return gross - tax - pension(); }
}
```

```java
void printPayslip(Employee e) {
    double gross = grossPay(e);
    Payslip slip = new Payslip(gross, tax(gross));
    print(e.getName(), slip);
}
```

- **Visual**: `printLines(e, gross, tax, pension)` with four parameter chips; the chips staple together into a
  `Payslip` box; `pension` and `net` turn from temp boxes into `()` query chips; `CODE_PAYSLIP` and `CODE_FINAL`; the
  dashboard chip now calls `slip.net()` (green), the copied lines are crossed out.
- **Takeaway**: fewer temps, shorter parameter lists, and logic you can reuse.

## L7: A second example: the parking fee (Decompose Conditional)

- **Point**: deep nesting is long-method code turned sideways. **Decompose Conditional**: extract each condition and
  each branch into a method whose name says what it means (`isNight`, `hourlyRate`). Pair it with **guard clauses**
  that return early, so the happy path is flat.
- **Analogy**: a road sign that says "Night rate" instead of the formula for the hour.
- **Example**: a parking garage computes the exit fee: a free grace period, a flat night rate, an hourly rate that is
  cheaper with a validated ticket.
- **Code** [`CODE_FEE_BEFORE`, `CODE_FEE_AFTER`]:

```java
double fee(Ticket t, LocalDateTime exit) {
    long minutes = Duration.between(t.entry(), exit).toMinutes();
    if (minutes > 15) {
        if (exit.getHour() >= 22 || exit.getHour() < 6) {
            return 8.0;
        } else {
            if (t.isValidated()) {
                return Math.ceil(minutes / 60.0) * 1.5;
            } else {
                return Math.ceil(minutes / 60.0) * 3.0;
            }
        }
    }
    return 0;
}
```

```java
double fee(Ticket t, LocalDateTime exit) {
    long minutes = Duration.between(t.entry(), exit).toMinutes();
    if (isGracePeriod(minutes)) return 0;
    if (isNight(exit)) return NIGHT_FLAT_RATE;
    return hoursStarted(minutes) * hourlyRate(t);
}

boolean isNight(LocalDateTime time) {
    return time.getHour() >= 22 || time.getHour() < 6;
}

double hourlyRate(Ticket t) {
    return t.isValidated() ? 1.5 : 3.0;
}
```

- **Visual**: `CODE_FEE_BEFORE` with an indentation wedge (arrow shape) and the three conditions boxed in their colors;
  each condition gets a name chip (grace period / night / validated); morph into `CODE_FEE_AFTER`: the body is four
  flat lines that read like a sentence.
- **Takeaway**: name the condition, not just the block.

## L8: When the temps are tangled: Replace Method with Method Object

- **Point**: sometimes the locals are so tangled that every extraction needs five parameters. **Replace Method with
  Method Object**: turn the method into its own class; the locals become fields, so every extracted step can use them
  without parameters. Then extract freely.
- **Analogy**: when a chapter grows too big, it becomes its own book.
- **Example**: `printPayslip` as a `PayslipPrinter` object.
- **Code** [`CODE_METHOD_OBJECT`]:

```java
class PayslipPrinter {
    private final Employee e;
    private double gross, tax, pension;

    PayslipPrinter(Employee e) { this.e = e; }

    void print() {
        computeGross();
        computeTax();
        computePension();
        printLines();
    }
}
```

- **Visual**: the temp boxes from `CODE_LONG` lift up and become fields of a new `PayslipPrinter` class box; the steps
  appear as no-argument calls; the caller chip `new PayslipPrinter(e).print()`.
- **Takeaway**: when locals block extraction, give them a class of their own.

## L9: Commonly confused: Large Class

- **Point**: **Long Method** is one method doing too many *steps*; **Large Class** is one class holding too many
  *responsibilities*. They often travel together, and fixing one can reveal the other: after extracting methods,
  `PayrollService` may own payslips, tax rules and printing. Then the next move is **Extract Class** (the Large Class
  lesson). Many small methods are not a smell in themselves.
- **Analogy**: a book with no chapters vs a library with everything on one shelf.
- **Example**: the extracted methods regroup into `TaxRules` and `PayslipFormatter`.
- **Code**: (none)
- **Visual**: left "Long Method": one tall method bar; right "Large Class": one class box with many method rows in
  several colors; after Extract Method the rows regroup by color into two smaller classes. Chips: "too many steps" vs
  "too many responsibilities".
- **Takeaway**: long method: too many steps; large class: too many jobs.

## L10: When it's acceptable

- **Point**: length alone isn't the smell. A **straight-line sequence that reads clearly** (route tables, setup code,
  a mapping of fields) can stay long: each line says what it does, and splitting it only scatters it.
  **Performance-critical code** is sometimes kept inline, but **measure first**: modern JIT compilers inline small
  methods anyway. The test is whether a reader needs comments to find their way.
- **Analogy**: a phone book is long, but nobody gets lost in it.
- **Example**: a route registration method.
- **Code** [`CODE_ROUTES`]:

```java
void registerRoutes(Router r) {
    r.get("/payslips", payslips::list);
    r.get("/payslips/{id}", payslips::show);
    r.post("/payslips", payslips::create);
    r.get("/employees", employees::list);
    r.get("/employees/{id}", employees::show);
    r.post("/employees", employees::create);
}
```

- **Visual**: `CODE_ROUTES` with a green check "each line says what it does"; a phone book with alphabet tabs; a
  profiler bar chart where the inline and extracted versions cost the same, "the JIT inlines small methods" and a
  "measure first" chip; then "Not: how long is it? But: do you need comments to find your way?".
- **Takeaway**: long is fine when it's flat and obvious; it's a smell when it needs a map.

## L11: Recap

- **Point**: definition, the signals, the fixes, the principle.
- **Analogy**: the book that gets a table of contents.
- **Example**: (recap chain) spot the sections → Extract Method (name the intent) → clean up temps and conditions →
  a method that reads like a table of contents.
- **Code**: (none)
- **Visual**: three recap rows (Spot / Fix / Principle), then the final card: "Small methods read like a table of
  contents. Name the intent."
- **Takeaway**: **Name the intent.**
