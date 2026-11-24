# Lesson outline: Template Method Pattern

- **Slug**: `template-method-pattern` · **Site section**: `patterns` · **Article**: `site/content/blog/patterns/template-method-pattern/index.md`
- **Video**: YouTube [`zQ2Ttf9i6Es`](https://youtu.be/zQ2Ttf9i6Es) · `lessons/template-method-pattern/video.py` (scenes), `narration.py` (voiceover), `scenes.md` (plan); master `exports/template-method-pattern_2160p60.mp4`
- **Audience**: intermediate developers (know Java classes, abstract classes, `protected`, `final`; not formal
  patterns), ~9 min
- **Code language**: Java · **Video placement in article**: top · **Narrator**: Aiden
- **Catchphrases**: "Fix the skeleton. Fill in the steps." (main) · "Don't call us, we'll call you." (the Hollywood
  Principle, L5/L7) · "Template Method inherits the steps. Strategy plugs them in." (L10)
- **Running example**: exporting a **sales report** to CSV and PDF. The algorithm: load the rows, drop cancelled
  orders, write a header, write every row, optionally write totals, save. Second example: the JDK's `AbstractList`
  (write `get` and `size`, inherit `contains`, `indexOf`, iteration…). Pitfall example: a `JsonExporter` that fights
  the skeleton.
- **Analogy**: a **fill-in form** (an application form). The office fixes the sections and their order; you only fill
  in the blanks. Some boxes are optional ("anything else?"): those are hooks. You never decide the order, and the
  office calls you when it's your turn.
- **Colors** (same everywhere): the skeleton / base class / `final` method blue `#9CC3FF`; abstract steps (the blanks)
  yellow `#FFE14D`; hooks green `#83C167`; `CsvExporter` cyan `#58C4DD`; `PdfExporter` amber `#F4B400`;
  `JsonExporter` and pitfalls coral `#FC6255`; Strategy side purple `#9A72AC`. Mermaid classes: `c6` skeleton, `hl`
  abstract steps, `c2` hooks, `c1` Csv, `c4` Pdf, `bad`/`c3` Json and drift, `c5` strategy, `good`, `muted`.

Code below is the **single source of truth**: `video.py` copies these strings byte-for-byte (constants named in
brackets) and the article uses the same blocks.

---

## L1: Same report, two answers (hook)

- **Point**: two exporters of the same sales report disagree (the CSV has 41 orders, the PDF 43), because they
  repeat the same steps in two places and a fix landed in only one of them.
- **Analogy**: (none yet; the puzzle) "which one is right?"
- **Example**: the November sales report, exported to CSV and to PDF.
- **Code**: none.
- **Visual**: one report card splits into two files, CSV (cyan) and PDF (amber); their order counts tick up to 41
  and 43; a red "≠". Two step lists side by side: the same six steps, but "drop cancelled orders" is missing from the
  PDF list. Title card **Template Method Pattern**, subtitle "Fix the skeleton. Fill in the steps."
- **Takeaway**: the same algorithm written twice drifts apart.

## L2: The fill-in form

- **Point**: when several variants share the same steps in the same order, the order itself is the thing to share.
  Vocabulary: the **template method** (the fixed sequence), the **steps** each variant must fill in (abstract
  methods), and **hooks** (optional steps with a default).
- **Analogy**: a **fill-in form**. The office prints the sections in a fixed order; you fill in the blanks; some
  boxes are optional. You don't choose the order, and you can't skip the signature.
- **Example**: an application form with four sections.
- **Code**: none.
- **Visual**: a form with printed section titles (blue) and blank lines (yellow); one optional box (green,
  "optional"); two people fill the same form differently. Three vocabulary chips: template method · steps · hooks.
- **Takeaway**: share the order; let each variant fill in the blanks.

## L3: The obvious way: two exporters, each with the whole algorithm

- **Point**: the natural first version is one class per format, each with its own complete `export` method. It's
  straightforward and each class reads top to bottom.
- **Analogy**: two people each copying the whole form by hand.
- **Example**: `CsvExporter` and `PdfExporter`.
- **Code** [`CODE_NAIVE`]:

```java
class CsvExporter {
    void export(Report report, Path file) throws IOException {
        List<Row> rows = report.load();
        rows.removeIf(Row::isCancelled);                  // fixed last month
        StringBuilder out = new StringBuilder("date,customer,total\n");
        for (Row row : rows) out.append(row.toCsv()).append("\n");
        Files.writeString(file, out);
    }
}

class PdfExporter {
    void export(Report report, Path file) throws IOException {
        List<Row> rows = report.load();                   // cancelled orders still in
        PdfDoc pdf = new PdfDoc();
        pdf.addTitle("Sales report");
        for (Row row : rows) pdf.addLine(row.date(), row.customer(), row.total());
        pdf.save(file);
    }
}
```

- **Visual**: the code builds; matching steps in both classes get the same colored box (load, header, rows, save);
  the `removeIf` line glows in the CSV class and its missing twin is a dashed coral gap in the PDF class.
- **Takeaway**: two copies of one algorithm, already different.

## L4: Why it breaks: drift, and every new format is another copy

- **Point**: the algorithm's order lives in every copy. A fix (drop cancelled orders) must be applied everywhere and
  wasn't. Adding Excel and JSON means two more copies. Nothing enforces that every format runs the same steps in the
  same order.
- **Analogy**: four hand-copied forms, each with a slightly different set of questions.
- **Example**: the cancelled-orders bug; requests for Excel and JSON.
- **Code**: none (`CODE_NAIVE` reused).
- **Visual**: four exporter boxes, each with its own six-step strip; one strip has a step missing, one has two steps
  swapped; a "fix: drop cancelled" chip lands on only one of them. Caption.
- **Takeaway**: **the order is duplicated, so it drifts.**

## L5: The key insight: the base class owns the skeleton

- **Point**: move the sequence into one method in an abstract base class, mark it `final`, and have it call
  **abstract steps** that each subclass fills in. The shared steps (load, drop cancelled) are written once, in the
  base. The base class calls the subclass, never the other way around: the **Hollywood Principle**, "don't call us,
  we'll call you".
- **Analogy**: the office prints the form; you fill in the blanks; the office calls you when it's your turn.
- **Example**: `ReportExporter.export` with `writeHeader`, `writeRow`, `save`.
- **Code**: none (the structure; code in L6).
- **Visual**: the six-step strip becomes one blue skeleton column; three of its steps turn into yellow blanks; a CSV
  card and a PDF card each slot their own pieces into the blanks. Arrows from the skeleton down into the subclass
  pieces, labelled "we'll call you". Catchphrases.
- **Takeaway**: **Fix the skeleton. Fill in the steps.**

## L6: Building it in Java

- **Point**: `ReportExporter` has a `public final void export(...)`: the template method. It does the shared steps
  itself, calls three `protected abstract` steps, and two **hooks**: `wantsTotals()` (returns `false` by default) and
  `writeTotals(rows)` (does nothing by default). `CsvExporter` fills in three steps; `PdfExporter` fills in the same
  three and also turns on totals. The client just calls `export`. The cancelled-orders rule now lives in exactly one
  place, for every format.
- **Analogy**: the blanks are mandatory; the "anything else?" box is optional.
- **Example**: CSV without totals, PDF with totals.
- **Code** [`CODE_TEMPLATE`, `CODE_SUBCLASSES`, `CODE_CLIENT`]:

```java
abstract class ReportExporter {
    public final void export(Report report, Path file) throws IOException {
        List<Row> rows = report.load();
        rows.removeIf(Row::isCancelled);
        writeHeader();
        for (Row row : rows) {
            writeRow(row);
        }
        if (wantsTotals()) {
            writeTotals(rows);
        }
        save(file);
    }

    protected abstract void writeHeader();
    protected abstract void writeRow(Row row);
    protected abstract void save(Path file) throws IOException;

    protected boolean wantsTotals() { return false; }      // a hook: override if you like
    protected void writeTotals(List<Row> rows) { }         // a hook with an empty default
}
```

```java
class CsvExporter extends ReportExporter {
    private final StringBuilder out = new StringBuilder();

    protected void writeHeader()     { out.append("date,customer,total\n"); }
    protected void writeRow(Row row) { out.append(row.toCsv()).append("\n"); }
    protected void save(Path file) throws IOException { Files.writeString(file, out); }
}

class PdfExporter extends ReportExporter {
    private final PdfDoc pdf = new PdfDoc();

    protected void writeHeader()     { pdf.addTitle("Sales report"); }
    protected void writeRow(Row row) { pdf.addLine(row.date(), row.customer(), row.total()); }
    protected boolean wantsTotals()  { return true; }
    protected void writeTotals(List<Row> rows) { pdf.addTotal(Row.sum(rows)); }
    protected void save(Path file) throws IOException { pdf.save(file); }
}
```

```java
new CsvExporter().export(november, Path.of("sales.csv"));
new PdfExporter().export(november, Path.of("sales.pdf"));   // same steps: 41 orders in both
```

- **Visual**: `CODE_TEMPLATE` (left): `final` boxed blue, shared lines blue, the three abstract calls yellow, the
  hook lines green. `CODE_SUBCLASSES`: each method boxed in its class color, PDF's two hook overrides green. Then a
  trace: the skeleton column steps down one by one; at each yellow step a cyan (CSV) or amber (PDF) piece lights up;
  the counts now both read 41 with a green "=".
- **Takeaway**: one skeleton, many fillings; the shared rule lives once.

## L7: Anatomy: final, abstract steps, hooks, and the Hollywood Principle

- **Point**: three kinds of method. The **template method** is `final` so no subclass can reorder or skip steps.
  **Abstract steps** must be filled in (the compiler enforces it). **Hooks** have a default and may be overridden
  (an empty body or a `false` flag). Steps are `protected`: they're for subclasses, not for callers. The
  **Hollywood Principle**: the high-level class decides *when*, the subclass only supplies *what*; subclasses never
  call `export` from inside a step. Keep the number of steps and hooks small.
- **Analogy**: printed sections (final), blanks (abstract), optional boxes (hooks); the office calls you.
- **Example**: the three kinds in `ReportExporter`.
- **Code**: none (`CODE_TEMPLATE` reused with highlights).
- **Visual**: a three-row legend: blue "template method: final, fixed order", yellow "abstract step: must fill
  in", green "hook: may override". A call arrow from base down to subclass ("we call you") and a crossed-out arrow
  from subclass up to `export` ("you don't call us").
- **Takeaway**: **Don't call us, we'll call you.**

## L8: You already use it: AbstractList

- **Point**: the JDK is full of template methods. Extend `AbstractList`, write just `get` and `size`, and you inherit
  `contains`, `indexOf`, `iterator`, `equals`, `hashCode`, `toString`, `subList`…: they're template methods that call
  your two steps. (`HttpServlet.service()` calling your `doGet` / `doPost` is another.)
- **Analogy**: a long form where you only fill in two boxes and the office does the rest.
- **Example**: a `NumberRange` list of the numbers 1 to 5.
- **Code** [`CODE_ABSTRACTLIST`]:

```java
class NumberRange extends AbstractList<Integer> {
    private final int from, to;

    NumberRange(int from, int to) { this.from = from; this.to = to; }

    public Integer get(int i) { return from + i; }
    public int size()         { return to - from; }
}

List<Integer> range = new NumberRange(1, 6);   // 1, 2, 3, 4, 5
range.contains(3);    // true: AbstractList's contains() calls your get() and size()
range.indexOf(5);     // 4
```

- **Visual**: `CODE_ABSTRACTLIST`; the two methods boxed yellow "you write 2"; a cloud of inherited method chips
  (contains, indexOf, iterator, equals, toString, subList…) in blue "you inherit dozens"; `contains(3)` calls `get(0)`,
  `get(1)`, `get(2)` arrows down to the yellow methods.
- **Takeaway**: write the steps; inherit the algorithm.

## L9: Pitfalls: fragile base classes and subclasses that fight the skeleton

- **Point**: inheritance couples tightly. Change the skeleton (call `writeHeader` after the rows, add a step) and
  every subclass can break: the **fragile base class** problem. And when a subclass doesn't fit the skeleton it starts
  **fighting** it: `JsonExporter` needs commas *between* rows, so it writes a trailing comma in `writeRow` and patches
  it out in `save`; other subclasses override steps with empty bodies or throw `UnsupportedOperationException`. A
  subclass that refuses what it inherits is the **Refused Bequest** smell (`/blog/code-smells/refused-bequest/`).
  Fixes: add a better step or hook (`writeSeparator`), split the skeleton, or switch to composition.
- **Analogy**: a form that asks questions that don't apply to you, so you write "N/A" everywhere and squeeze your
  real answer into the margin.
- **Example**: `JsonExporter`.
- **Code** [`CODE_FIGHT`]:

```java
class JsonExporter extends ReportExporter {
    private final StringBuilder out = new StringBuilder();

    protected void writeHeader()     { out.append("["); }
    protected void writeRow(Row row) { out.append(row.toJson()).append(","); }  // comma after each row...
    protected void save(Path file) throws IOException {
        out.setLength(out.length() - 1);                  // ...so cut the last one off
        Files.writeString(file, out.append("]"));
    }
}
```

- **Visual**: the skeleton column; the base class changes one step (a red flash) and all three subclass cards shake
  ("fragile base class"). Then `CODE_FIGHT` with the trailing comma boxed coral and the `setLength` patch boxed coral
  ("fighting the skeleton"); an empty-body override and an `UnsupportedOperationException` chip; link chip "Refused
  Bequest".
- **Takeaway**: if subclasses fight the skeleton, the skeleton is wrong.

## L10: Template Method vs Strategy

- **Point**: both let you vary part of an algorithm. **Template Method** uses **inheritance**: the variable steps are
  methods a subclass overrides; the choice is fixed when you pick the class (compile time), and the steps share the
  object's state. **Strategy** uses **composition**: the variable part is an object you pass in; it can be swapped at
  run time and combined freely. The same exporter as a Strategy: `ReportExporter` holds a `ReportFormat`. Link to
  `/blog/patterns/strategy-pattern/`; don't re-teach Strategy.
- **Analogy**: a form you inherit and fill in vs a form handed to a specialist you choose.
- **Example**: the exporter rewritten with a `ReportFormat` strategy.
- **Code** [`CODE_STRATEGY`]:

```java
class ReportExporter {
    private final ReportFormat format;                    // composition: a strategy
    ReportExporter(ReportFormat format) { this.format = format; }

    void export(Report report, Path file) throws IOException {
        List<Row> rows = report.load();
        rows.removeIf(Row::isCancelled);
        format.writeHeader();
        for (Row row : rows) format.writeRow(row);
        format.save(file);
    }
}
```

- **Visual**: left: a UML-ish `ReportExporter` with `CsvExporter`/`PdfExporter` hanging below by inheritance
  arrows ("is a"); right: `ReportExporter` holding a `ReportFormat` slot with Csv/Pdf cards that plug in ("has a",
  swappable). Then `CODE_STRATEGY` with `format.` calls boxed. Catchphrase.
- **Takeaway**: **Template Method inherits the steps. Strategy plugs them in.**

## L11: When to use it, when not, and recap

- **Point**: use it when several classes run the same steps in the same order and differ only in a few of them,
  when you must guarantee the order (setup, work, cleanup) and an invariant step (drop cancelled orders, close the
  file), or when you write a framework or base class that others extend. Skip it when the variants differ in more
  than a few steps, when the variable part should be swapped at run time or combined (use Strategy), when the class
  already needs another superclass, or when subclasses start fighting the skeleton.
- **Analogy**: recap: the fill-in form.
- **Example**: recap on the exporters.
- **Code**: none.
- **Visual**: "use it when" checks vs "skip it when" muted card; recap column: duplicated algorithms ✗ → one final
  template method → abstract steps + hooks → subclasses fill in, the base calls them → watch for fighting
  subclasses. Final card with the catchphrase.
- **Takeaway**: **Fix the skeleton. Fill in the steps.**
