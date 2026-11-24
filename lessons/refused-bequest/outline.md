# Lesson outline: Refused Bequest

- **Slug**: `refused-bequest` · **Site section**: `code-smells` · **Article**: `site/content/blog/code-smells/refused-bequest/index.md`
- **Video**: YouTube [`GU_5eqpEYCg`](https://youtu.be/GU_5eqpEYCg) · `lessons/refused-bequest/video.py` (scenes), `narration.py` (voiceover), `scenes.md` (plan); master `exports/refused-bequest_2160p60.mp4`
- **Audience**: intermediate developers (know Java and OOP, not the refactoring catalog), ~9 min
- **Code language**: Java · **Video placement in article**: top
- **Catchphrases**: "Inherit a promise, not just code." · "If you'd refuse it, don't inherit it." ·
  "A subclass must keep every promise its parent makes."
- **Running example**: a car-sharing fleet app. `Car` has `drive`, `refuel` and `changeOil`; `ElectricCar extends Car`
  throws on `refuel` and leaves `changeOil` empty. The nightly service job loops over the fleet. Second (real) example:
  `java.util.Stack extends Vector`. LSP example: `Square extends Rectangle`.
- **Analogy**: you inherit your aunt's sailboat, but you get seasick. You don't sell it; you tape a note to it: "Do not
  sail." Everyone who reads the will still expects a sailor.
- **Colors** (same everywhere; Mermaid class in brackets): `Car` / the base class blue `#9CC3FF` [`c6`], fuel cars
  amber `#F4B400` [`c4`], `ElectricCar` cyan `#58C4DD` [`c1`], refusals / crashes coral `#FF6F61` [`bad`],
  the fix green `#83C167` [`good`], `Rectangle` / `Square` purple `#9A72AC` [`c5`], `Vector` amber [`c4`],
  `Stack` / `History` cyan [`c1`], yellow `#FFE14D` = emphasis [`hl`].

Code below is the **single source of truth**: `video.py` copies these strings byte-for-byte (constants named in brackets)
and the article uses the same blocks.

---

## L1: The sailboat you didn't want (hook)

- **Point**: inheritance hands a subclass everything the parent has, wanted or not. Sometimes the subclass refuses part
  of it.
- **Analogy**: the aunt's sailboat, the seasick heir, the "Do not sail" note. Everyone reading the will still expects
  a sailor.
- **Example**: an electric car that inherits `refuel()`.
- **Code**: (none yet)
- **Visual**: a will scroll "To my nephew: my sailboat"; a sailboat with a note taped on it "DO NOT SAIL"; a crowd of
  "expects a sailor" chips. Then a `Car` class box with `refuel()` and an `ElectricCar` box below it with an
  inheritance arrow; `refuel()` flows down and gets a coral "no!". Title card **Refused Bequest**, subtitle "Inherit a
  promise, not just code."
- **Takeaway**: a subclass that refuses its inheritance is still advertised as having it.

## L2: What it looks like

- **Point**: **Refused Bequest** (Fowler, *Refactoring*): a subclass uses only some of what it inherits, and refuses
  the rest. Three shapes: an override that throws `UnsupportedOperationException`, an empty override that does
  nothing, and inherited fields that are never used.
- **Analogy**: the note on the sailboat.
- **Example**: `ElectricCar extends Car`.
- **Code** [`CODE_CAR`, `CODE_REFUSED`]:

```java
class Car {
    protected double fuelLevel;

    void drive(double km) { ... }
    void refuel(double liters) { fuelLevel += liters; }
    void changeOil() { ... }
}
```

```java
class ElectricCar extends Car {
    private double batteryLevel;

    @Override
    void refuel(double liters) {
        throw new UnsupportedOperationException("no fuel tank");
    }

    @Override
    void changeOil() { }   // nothing to change
}
```

- **Visual**: `CODE_CAR` on the left, `CODE_REFUSED` on the right, an inheritance arrow between them; the throw boxed
  coral ("refuses loudly"), the empty `changeOil` boxed coral ("refuses quietly"), and `fuelLevel` greyed ("inherited,
  always 0"). Definition card.
- **Takeaway**: one of three things is happening: it throws, it does nothing, or it carries fields it never uses.

## L3: Why it hurts

- **Point**: code written against `Car` trusts `Car`'s promises. The nightly service job refuels every car and crashes
  at the first electric one, at runtime, not at compile time. The empty `changeOil()` is worse: it "succeeds" and the
  service log says the oil was changed. Then callers start checking `instanceof`, and every new subclass means
  editing them all.
- **Analogy**: the will still says "sailor"; everyone who trusted it is surprised.
- **Example**: `nightlyService`.
- **Code** [`CODE_SERVICE`, `CODE_INSTANCEOF`]:

```java
void nightlyService(List<Car> fleet) {
    for (Car car : fleet) {
        car.refuel(40);
        car.changeOil();
    }
}
```

```java
for (Car car : fleet) {
    if (!(car instanceof ElectricCar)) {
        car.refuel(40);
        car.changeOil();
    }
}
```

- **Visual**: a row of car icons (amber, amber, cyan, amber) passing a service station; the cyan one explodes with an
  `UnsupportedOperationException` chip; a log line "oil changed ✓" with a coral question mark for the empty override.
  Then `CODE_INSTANCEOF` with the check boxed coral and a "+1 check per new subclass" chip. Cost chips: runtime
  crashes · silent lies · instanceof checks.
- **Takeaway**: a refused method breaks every caller that trusted the parent.

## L4: The principle: Liskov Substitution

- **Point**: the **Liskov Substitution Principle**: anywhere the program expects a parent, a child must work without
  surprises. A subclass must keep every promise its parent makes. The classic puzzle: is a square a rectangle? In
  geometry, yes. In code, `Square` refuses the rectangle's promise that width and height change independently.
- **Analogy**: a substitute teacher who refuses to teach maths isn't a substitute.
- **Example**: `Square extends Rectangle`.
- **Code** [`CODE_SQUARE`, `CODE_RESIZE`]:

```java
class Square extends Rectangle {
    @Override
    void setWidth(int w)  { this.width = w; this.height = w; }

    @Override
    void setHeight(int h) { this.width = h; this.height = h; }
}
```

```java
void stretch(Rectangle r) {
    r.setWidth(5);
    r.setHeight(4);
    assert r.area() == 20;   // a Square gives 16
}
```

- **Visual**: an LSP card; a rectangle 5 × 4 being set (area 20, green); the same calls on a square: setting the
  height drags the width with it, area 16, coral. "In geometry: is-a. In behavior: not."
- **Takeaway**: **a subclass must keep every promise its parent makes.**

## L5: How to spot it

- **Point**: five signals. 1. **Overrides that throw** `UnsupportedOperationException`. 2. **Empty overrides** (or
  ones that return a dummy value). 3. **Inherited fields that are never used** (or always default). 4. **`instanceof`
  checks** in callers. 5. **"Is-a" only by name**: you inherited to reuse code, not because the child really is a
  kind of parent ("it's kind of like a car").
- **Analogy**: notes taped onto inherited things.
- **Example**: `ElectricCar` shows signals 1–3; `CODE_INSTANCEOF` shows 4.
- **Code**: (none new)
- **Visual**: checklist; small panels highlight each signal in `CODE_REFUSED` / `CODE_INSTANCEOF`; for signal 5 two
  chips "reuse the code?" vs "really a kind of?", only the second gets a check.
- **Takeaway**: a note that says "don't use this" is the smell, written down.

## L6: The key insight: inherit a promise, not just code (Push Down, Extract Superclass)

- **Point**: inheritance is a promise to callers, not a way to copy code. When the is-a is real but the parent
  promises too much, reshape the hierarchy: **Push Down Method / Push Down Field** moves `refuel`, `changeOil` and
  `fuelLevel` to the subclass that needs them (a new `FuelCar`), and **Extract Superclass** leaves only what every car
  truly shares (`drive`) in `Car`. Now `ElectricCar` has nothing to refuse.
- **Analogy**: the will gives the sailboat to the cousin who sails.
- **Example**: `Car` / `FuelCar` / `ElectricCar`.
- **Code** [`CODE_HIERARCHY`]:

```java
abstract class Car {
    void drive(double km) { ... }
}

class FuelCar extends Car {
    private double fuelLevel;
    void refuel(double liters) { fuelLevel += liters; }
    void changeOil() { ... }
}

class ElectricCar extends Car {
    private double batteryLevel;
    void charge(double kWh) { batteryLevel += kWh; }
}
```

- **Visual**: the `Car` UML box with `fuelLevel`, `drive`, `refuel`, `changeOil`; `refuel`, `changeOil` and `fuelLevel`
  slide down into a new amber `FuelCar` box ("Push Down"); `Car` keeps `drive` ("Extract Superclass"); `ElectricCar`
  gains `charge()` and its refusals are crossed out. `CODE_HIERARCHY`. Catchphrase.
- **Takeaway**: **Inherit a promise, not just code.** If you'd refuse it, don't inherit it.

## L7: Callers ask for what they need (Extract Interface)

- **Point**: the nightly job doesn't care what a car is; it needs "something that can be serviced". **Extract
  Interface**: `Serviceable` with one method, `service()`. Each car services itself its own way (a fuel car refuels and
  changes oil, an electric car charges). No refusals, no `instanceof`, and new kinds of vehicle plug in without
  touching the job.
- **Analogy**: the mechanic asks "do you need a service?", not "are you a petrol car?".
- **Example**: `nightlyService` over `Serviceable`.
- **Code** [`CODE_SERVICEABLE`]:

```java
interface Serviceable {
    void service();
}

void nightlyService(List<Serviceable> fleet) {
    for (Serviceable s : fleet) {
        s.service();
    }
}
```

- **Visual**: the service station again: the row of cars passes, each runs its own `service()` (amber: refuel + oil,
  cyan: charge), all green. `CODE_SERVICEABLE`; the `instanceof` chip is struck out.
- **Takeaway**: depend on the capability, not the family tree.

## L8: A real example: java.util.Stack (Replace Inheritance with Delegation)

- **Point**: the famous real case: in Java, `Stack extends Vector`. A stack should only push, pop and peek, but it
  inherits every list operation: insert at any index, remove from the middle. The stack refuses its own rules by
  accepting them. When the is-a is false, the main fix is **Replace Inheritance with Delegation**: hold the other
  class in a field and expose only what you mean (composition, "has-a"). The JDK itself now recommends `Deque`.
- **Analogy**: you don't have to inherit the boat to borrow it for a day.
- **Example**: a browser-style `History` stack.
- **Code** [`CODE_STACK`, `CODE_DELEGATION`]:

```java
Stack<String> history = new Stack<>();
history.push("home");
history.push("search");
history.add(0, "sneaky");   // inherited from Vector
history.remove(1);          // so is this
```

```java
class History {
    private final Deque<String> pages = new ArrayDeque<>();

    void push(String page) { pages.push(page); }
    String pop()           { return pages.pop(); }
    String peek()          { return pages.peek(); }
}
```

- **Visual**: a stack of page cards; `push` adds to the top; then `add(0, …)` slides a coral card into the bottom and
  `remove(1)` pulls one from the middle ("not a stack anymore"). The `Stack ▷ Vector` inheritance arrow turns into a
  `History ◆→ Deque` has-a arrow; `CODE_DELEGATION`; only push / pop / peek are exposed.
- **Takeaway**: if the is-a is false, use has-a.

## L9: Commonly confused: refusing code vs refusing the interface

- **Point**: Fowler separates two strengths. Not using a protected helper you inherited (refusing *implementation*) is
  mild and often fine. Refusing the *interface*, so callers can't trust the type, is the real smell. A related shape
  appears in the [Template Method pattern](/blog/patterns/template-method-pattern/): when subclasses fight the base
  class's skeleton with empty or throwing hooks, the skeleton is wrong for them.
- **Analogy**: not using grandma's recipes vs telling guests the kitchen is closed.
- **Example**: an unused protected helper vs `refuel()` throwing.
- **Code**: (none)
- **Visual**: a scale: left pan "refuses implementation: unused helper", grey, light; right pan "refuses the
  interface: throws, empty overrides", coral, heavy. Then a Template Method skeleton (three steps) where a subclass
  overrides one step with an empty body and another with a throw, coral: "fighting the skeleton".
- **Takeaway**: refusing code is a hint; refusing the promise is the smell.

## L10: When it's acceptable

- **Point**: an inherited method a subclass simply doesn't need, that does no harm and that no caller relies on, is
  fine; don't build a new hierarchy for it. **Optional hooks** that a base class documents as optional (an empty
  default `onStart()`) are fine. And documented **optional operations** (Java's unmodifiable lists throw on `add`, and
  the `List` contract says so up front) are a deliberate, documented trade-off, though still a surprise if callers
  don't expect it.
- **Analogy**: the old armchair in the inherited house: nobody sits in it, nobody trips over it.
- **Example**: `Collections.unmodifiableList`.
- **Code** [`CODE_OPTIONAL`]:

```java
List<String> days = Collections.unmodifiableList(all);
days.get(0);          // fine
days.add("Funday");   // throws UnsupportedOperationException
```

- **Visual**: a green "harmless" card (unused helper) and a green "documented optional hook" card; `CODE_OPTIONAL` with
  `get` green and `add` amber ("documented, but still a surprise"); the question "Can every caller trust the parent's
  promise?".
- **Takeaway**: harmless and documented is fine; surprising is the smell.

## L11: Recap

- **Point**: definition, the principle, the signals, the fixes.
- **Analogy**: the sailboat goes to the cousin who sails.
- **Example**: (recap chain) spot the refusal → is the is-a real? yes: push down / extract superclass / extract
  interface; no: replace inheritance with delegation → every subtype keeps its promises.
- **Code**: (none)
- **Visual**: three recap rows (Spot / Fix / Principle), then the final card: "If you'd refuse it, don't inherit it.
  Inherit a promise, not just code."
- **Takeaway**: **Inherit a promise, not just code.**
