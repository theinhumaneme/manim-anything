# Lesson outline: Dynamic Dispatch

- **Slug**: `dynamic-dispatch` · **Site section**: `fundamentals` · **Article**: `site/content/blog/fundamentals/dynamic-dispatch/index.md`
- **Video**: YouTube [`t8uxep65UAo`](https://youtu.be/t8uxep65UAo) · `lessons/dynamic-dispatch/video.py` (scenes), `narration.py` (voiceover), `scenes.md` (plan); master `dynamic-dispatch_2160p60.mp4`
- **Audience**: intermediate developers (know Java, classes, inheritance, `@Override`), ~10 min
- **Code language**: Java · **Video placement in article**: top
- **Catchphrases**: "The compiler reads the label. The runtime opens the box." · "The receiver is dynamic; the arguments are static."
- **Running example**: a band of instruments. `Instrument` (abstract), `Guitar`, `Drum`, `Piano`; `Violin` arrives later.
- **Colors** (same everywhere): Guitar amber `#F4B400`, Drum coral `#FF6F61`, Piano cyan `#58C4DD`, Violin purple `#9A72AC`,
  Instrument/base grey-blue `#8FA3BF`; **compile time** (label, static type) light blue `#9CC3FF`; **run time** (contents,
  dynamic type) green `#83C167`; yellow `#FFE14D` = the dispatch step / emphasis.
  Mermaid classes: `guitar`/`drum`/`piano`/`violin`, `compile`, `runtime`, `hl`, `bad`, `good`, `muted`.

Code below is the **single source of truth**: `video.py` copies these strings byte-for-byte (constants named
in brackets) and the article uses the same blocks.

---

## L1: One line, three behaviors (hook)

- **Point**: one call site, compiled once, runs different methods depending on the object.
- **Analogy**: (none yet; the puzzle)
- **Example**: the band plays: `strum!`, `boom!`, `plink!`
- **Code** [`CODE_CLASSES`, `CODE_BAND`]:

```java
abstract class Instrument {
    void tune() { System.out.println("tuning..."); }
    abstract void play();
}

class Guitar extends Instrument {
    void play() { System.out.println("strum!"); }
}

class Drum extends Instrument {
    void play() { System.out.println("boom!"); }
}

class Piano extends Instrument {
    void play() { System.out.println("plink!"); }
    void tune() { System.out.println("call a technician"); }
}
```

```java
List<Instrument> band = List.of(new Guitar(), new Drum(), new Piano());
for (Instrument i : band) {
    i.play();
}
```

- **Visual**: the loop; a cursor walks the list; the single `i.play()` line lights up three times and each time a
  different instrument sounds (icon pulses, output line appears). Question: "The compiler turned `i.play()` into one
  instruction. Who decides which `play()` runs?"
- **Takeaway**: which method runs is decided while the program runs, not when it compiles. That is **dynamic dispatch**.

## L2: The label and the contents (static vs dynamic type)

- **Point**: every reference has two types. The **static type** (declared type of the variable) is known at compile
  time; the **dynamic type** (class of the object it points to) is known only at run time.
- **Analogy**: **a shipping box**. The label says `Instrument`; inside is a guitar. The compiler only reads the label;
  the runtime opens the box.
- **Example**: `Instrument i = new Guitar();` and a call the label doesn't allow.
- **Code** [`CODE_LABEL`]:

```java
Instrument i = new Guitar();
i.play();     // compiles: Instrument declares play()
i.strum();    // error: Instrument has no strum()
```

- **Visual**: box with a light-blue label "Instrument" (left side of `=`) and a green guitar inside (right side).
  The compiler (light blue magnifier) checks `play()` against the label: ✓. `strum()`: ✗, even though the contents
  could strum. Then the runtime (green) opens the box and runs `Guitar.play`.
- **Takeaway**: **The compiler reads the label. The runtime opens the box.** The label decides *what you may call*;
  the contents decide *what actually runs*.

## L3: The obvious way: ask what it is

- **Point**: without dispatch, you'd check the type yourself. It works, then rots: every new type means editing every
  such method.
- **Analogy**: a band leader who has to ask each musician "what do you play?" before every song.
- **Example**: `perform()` with an `instanceof` chain; adding `Violin`.
- **Code** [`CODE_NAIVE`]:

```java
void perform(Instrument i) {
    if (i instanceof Guitar g)      g.strum();
    else if (i instanceof Drum d)   d.hit();
    else if (i instanceof Piano p)  p.press();
}
```

  After the violinist joins [`CODE_NAIVE_V2`]:

```java
void perform(Instrument i) {
    if (i instanceof Guitar g)      g.strum();
    else if (i instanceof Drum d)   d.hit();
    else if (i instanceof Piano p)  p.press();
    else if (i instanceof Violin v) v.bow();
}
```

- **Visual**: chain grows a `Violin` branch; then a fan-out: `perform()`, `tuneAll()`, `price()`, `pack()` all need
  the same new branch (red flashes). One missing branch = silent no-op.
- **Takeaway**: asking "what are you?" spreads one type's knowledge across every method.

## L4: The key insight: tell, don't ask

- **Point**: flip it. Each class brings its own `play()`. The caller just says `i.play()`; the object's class supplies
  the code. That is overriding + dynamic dispatch.
- **Analogy**: the band leader just counts in: "one, two, three, four". Every musician already knows their part.
- **Example**: `perform()` collapses from a chain to one line.
- **Code**: `CODE_CLASSES` (from L1), and `perform()` after the flip [`CODE_PERFORM`]:

```java
void perform(Instrument i) {
    i.play();
}
```

- **Visual**: the `instanceof` chain morphs into `i.play();`; the branches fly into their classes as `play()` methods.
- **Takeaway**: **dynamic dispatch = the method is chosen by the object's class, not by the variable's type.**

## L5: Under the hood: one table per class

- **Point**: how the runtime "opens the box" fast. Each class has a **method table** (vtable): one numbered slot per
  overridable method. Each object carries a hidden pointer to its class. A call is: follow the reference, follow the
  object's class pointer, take slot *n*, jump. The compiler fixes the slot number from the label; the object decides
  the table.
- **Analogy**: the box has a packing slip pointing to its manual; `play()` is always "page 1", but each manual's
  page 1 says something different.
- **Example**: tables for Instrument / Guitar / Drum / Piano. Inherited slots point to the parent's code
  (`Guitar.tune` → `Instrument.tune`); overridden slots point to the subclass (`Piano.tune`).
- **Code** [`CODE_BYTECODE`] (what `javac` emits for `i.play()`):

```text
aload_1
invokevirtual Instrument.play:()V
```

- **Visual**: heap objects with arrows to class tables; the four tables side by side (slot 0 `tune`, slot 1 `play`);
  the call travels variable → object → class → slot 1 → code, three times for the band. Subclass table builds by
  copying the parent's and overwriting.
- **Takeaway**: the compiler picks the **slot** (from the label), the object picks the **table** (from its class).

## L6: Old code calls new code (realistic example)

- **Point**: the real payoff: code written long ago calls methods written today, without being recompiled.
- **Analogy**: (box again) a new kind of box arrives and the old warehouse handles it, because it never looks inside.
- **Example 1**: add `Violin`: the L1 loop plays it untouched. **Example 2**: `System.out.println(guitar)` in the JDK
  calls your `toString()`.
- **Code** [`CODE_VIOLIN`, `CODE_TOSTRING`]:

```java
class Violin extends Instrument {
    void play() { System.out.println("vibrato!"); }
}
```

```java
class Guitar extends Instrument {
    void play() { System.out.println("strum!"); }

    @Override
    public String toString() { return "Guitar"; }
}

System.out.println(new Guitar());   // prints: Guitar
```

- **Visual**: Violin joins the band, the loop runs four times, nothing in the loop changes. Then the call chain
  `println(Object x)` → `String.valueOf(x)` → `x.toString()` → `Guitar.toString` (JDK code in grey, your code in amber).
- **Takeaway**: dispatch lets you **add new types without touching old callers**. Frameworks are built on this.

## L7: What is *not* dispatched

- **Point** (misconception): only overridable instance methods are dispatched. **Fields, static methods, private
  methods, constructors, and `super.m()` calls** are resolved at compile time from the label.
- **Analogy**: things written on the label itself are read off the label.
- **Example**: a stripped-down `Instrument`/`Guitar` with a field and a static method of the same name in both.
- **Code** [`CODE_NOT_DISPATCHED`]:

```java
class Instrument {
    String name = "instrument";
    static String family() { return "generic"; }
}

class Guitar extends Instrument {
    String name = "guitar";
    static String family() { return "strings"; }
}

Instrument i = new Guitar();
System.out.println(i.name);       // instrument
System.out.println(i.family());   // generic
```

- **Visual**: the box; arrows for `i.name` and `i.family()` stop at the label (light blue), not the contents. A list
  card: dispatched (overridable instance methods) vs fixed at compile time (fields, static, private, constructors,
  `super.`).
- **Takeaway**: fields and static methods hide; they don't override. If you want it to vary, make it a method.

## L8: Overloading vs overriding

- **Point** (biggest misconception): **overloading** (same name, different parameter types) is chosen at compile time
  from the **static types of the arguments**. **Overriding** is chosen at run time from the **dynamic type of the
  receiver**. Java is **single dispatch**: only the receiver is dynamic.
- **Analogy**: the box label again: the compiler picks the overload by reading the argument's label.
- **Example**: a `Tuner` with `check(Instrument)` and `check(Guitar)`; then the double-dispatch fix (`accept`, the
  idea behind the Visitor pattern).
- **Code** [`CODE_OVERLOAD`, `CODE_DOUBLE`]:

```java
class Tuner {
    void check(Instrument i) { System.out.println("generic check"); }
    void check(Guitar g)     { System.out.println("guitar check"); }
}

Instrument i = new Guitar();
new Tuner().check(i);   // generic check
```

```java
abstract class Instrument {
    abstract void accept(Tuner t);
}

class Guitar extends Instrument {
    void accept(Tuner t) { t.check(this); }   // here, this is a Guitar
}

i.accept(new Tuner());   // guitar check
```

- **Visual**: two-stage pipeline: compile time (light blue) picks the signature `check(Instrument)` from the label;
  run time (green) only looks at the receiver. Then `accept`: first hop dispatches on the instrument (run time),
  second hop's overload is picked inside `Guitar`, where `this` is labeled `Guitar`. "Two hops = double dispatch."
- **Takeaway**: **The receiver is dynamic; the arguments are static.**

## L9: When to lean on it, when not, and recap

- **Point**: use dispatch when new **types** keep arriving and the operations are stable. When the set of types is
  closed and new **operations** keep arriving, a `sealed` hierarchy + pattern-matching `switch` is clearer (the
  compiler checks you covered every case). Misconception: "virtual calls are slow": the JIT sees which classes
  actually show up at a call site and inlines them; the cost is almost always negligible.
- **Analogy**: recap chain: label → compiler; contents → runtime.
- **Example**: an `insurance()` operation over a sealed band.
- **Code** [`CODE_SEALED`]:

```java
sealed abstract class Instrument permits Guitar, Drum, Piano { }

String insurance(Instrument i) {
    return switch (i) {
        case Guitar g -> "low";
        case Drum d   -> "medium";
        case Piano p  -> "high";
    };
}
```

- **Visual**: 2×2: "new types often" → override; "new operations often, types fixed" → sealed + switch; a JIT note
  ("one class seen here? inline it"). Recap chain: `Instrument i = new Guitar()` → label (compiler checks) → contents
  (runtime) → class table → slot → `Guitar.play`. Final card with catchphrase.
- **Takeaway**: **The compiler reads the label. The runtime opens the box.**
