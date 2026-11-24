# Lesson outline: Builder Pattern

- **Slug**: `builder-pattern` · **Site section**: `patterns` · **Article**: `site/content/blog/patterns/builder-pattern/index.md`
- **Video**: YouTube [`DwHn8n3iSKE`](https://youtu.be/DwHn8n3iSKE) · `lessons/builder-pattern/video.py` (scenes), `narration.py` (voiceover), `scenes.md` (plan); master `builder-pattern_2160p60.mp4`
- **Audience**: intermediate developers (know Java classes, constructors, `final`, overloading; not formal patterns), ~9 min
- **Code language**: Java · **Video placement in article**: top · **Narrator**: Aiden
- **Catchphrases**: "Order step by step. Bake once." (main) · "A factory picks the kind. A builder assembles the parts." (L8)
- **Running example**: ordering a pizza. `Pizza` has two required parts (`size` in cm, `crust`) and five optional ones
  (`cheese` default on, `pepperoni`, `mushrooms`, `olives`, `glutenFree`). Second example: the JDK's `HttpRequest`.
- **Analogy**: the **pizza counter and its order slip**. You give your order step by step, the choices go onto a slip
  that may still change, and when you say "that's it" the cook checks the slip and bakes the pizza **once**. A baked
  pizza doesn't change. Slip = builder, baking = `build()`, pizza = product.
- **Colors** (same everywhere): builder / order slip / "still changing" amber `#F4B400`; finished product / immutable
  green `#83C167`; `build()` / validation / emphasis yellow `#FFE14D`; bugs and failures coral `#FC6255`;
  Director (GoF) purple `#9A72AC`; factories cyan `#58C4DD`; second concrete builder (MenuCard) blue `#9CC3FF`.
  Mermaid classes: builder `c4`, product `c2`, director `c5`, factory `c1`, MenuCard `c6`, `hl`, `bad`, `good`, `muted`.

Code below is the **single source of truth**: `video.py` copies these strings byte-for-byte (constants named in
brackets) and the article uses the same blocks.

---

## L1: Thirty, thin, true, false, true, true, true (hook)

- **Point**: a constructor with many optional parameters is unreadable at the call site, and same-typed parameters
  can be swapped without any compiler error.
- **Analogy**: (none yet; the puzzle) "does this pizza have olives?"
- **Example**: ordering a pizza with one long constructor call.
- **Code** [`CODE_HOOK`, then `CODE_SWAPPED` with two booleans swapped]:

```java
Pizza p = new Pizza(30, "thin", true, false, true, true, true);
```

```java
Pizza p = new Pizza(30, "thin", true, true, false, true, true);
```

- **Visual**: the call, large. Question marks pop over each boolean. A pizza illustration appears; labels slide in
  under the arguments (cheese, pepperoni, mushrooms, olives, gluten-free). Then two booleans swap places: the code
  still compiles (green check), but the pizza grows pepperoni and loses its mushrooms (red). Title card
  **Builder Pattern**, subtitle "Order step by step. Bake once."
- **Takeaway**: objects with many optional parts need a better way to be created.

## L2: The first fix: telescoping constructors

- **Point**: overloads that call each other with defaults ("telescoping constructors") cover the common cases, but
  their number grows with every option, you still have to pass every earlier parameter in order, and the row of
  look-alike booleans remains.
- **Analogy**: a telescope sliding out one segment (parameter) at a time.
- **Example**: three of the overloads; asking for "just mushrooms".
- **Code** [`CODE_TELESCOPE`, `CODE_MUSHROOMS`]:

```java
public Pizza(int size, String crust) {
    this(size, crust, true);
}

public Pizza(int size, String crust, boolean cheese) {
    this(size, crust, cheese, false);
}

public Pizza(int size, String crust, boolean cheese, boolean pepperoni) {
    this(size, crust, cheese, pepperoni, false);
}

// ...three more, up to all seven parameters
```

```java
Pizza p = new Pizza(30, "thin", true, false, true);   // just mushrooms
```

- **Visual**: the overloads appear one below the other, each longer than the last (telescope segments), with
  `this(...)` arrows chaining them. Then the "just mushrooms" call: `true, false` light up red as "forced to
  pass these first".
- **Takeaway**: telescoping constructors multiply, and still hide meaning in positions.

## L3: The second fix: JavaBeans setters

- **Point**: an empty constructor plus setters is readable, but (1) the object exists **half built** between the
  lines, (2) it can never be **immutable** (anyone can still call a setter after it's shared), and (3) there's no
  single moment to **validate** it.
- **Analogy**: a pizza handed over the counter while it's still being topped, and that strangers can still top later.
- **Example**: setting the pizza field by field; using it too early; changing a shared pizza.
- **Code** [`CODE_SETTERS`, `CODE_SETTERS_BUG`]:

```java
Pizza p = new Pizza();
p.setSize(30);
p.setCrust("thin");
p.setMushrooms(true);
p.setOlives(true);
p.setGlutenFree(true);
```

```java
Pizza p = new Pizza();
p.setSize(30);
oven.bake(p);           // no crust yet!
p.setCrust("thin");

menu.featured = p;
p.setPepperoni(true);   // changes the pizza everyone shares
```

- **Visual**: the setter lines appear one by one; the pizza fills in alongside (size, crust, toppings). Then the bug
  version: after two lines the pizza is a dashed, crust-less outline labeled "half built"; later a pepperoni lands on
  the "featured" pizza that three other users point at. Final card: telescoping = unreadable ✗, setters = half built
  and mutable ✗.
- **Takeaway**: one option is unreadable; the other is readable but leaves the object half built and mutable.

## L4: The key insight: an order slip (separate the steps from the product)

- **Point**: separate **step-by-step construction** (a mutable helper that collects choices) from the **finished
  product** (complete, validated, immutable). The helper is the **builder**; it makes the product in one final step.
- **Analogy**: the **order slip**. You give your order step by step; the slip may still change; when you say
  "that's it", the cook checks the slip and bakes once. A baked pizza doesn't change.
- **Example**: the same pizza as in L1, ordered with a builder.
- **Code** [`CODE_CLIENT`]:

```java
Pizza p = new Pizza.Builder(30, "thin")
        .mushrooms()
        .olives()
        .glutenFree()
        .build();
```

- **Visual**: an amber order slip fills line by line (30 cm, thin crust, mushrooms, olives, gluten-free), one line is
  crossed out and rewritten ("may change"), then "that's it": the slip goes into an oven, a green pizza comes out
  with a lock badge. Diagram: Builder (amber, step by step, mutable) → `build()` (yellow) → Pizza (green, complete,
  immutable). Finally `CODE_CLIENT` types in, each line next to its slip line.
- **Takeaway**: **Order step by step. Bake once.**

## L5: Building it: the fluent (Bloch) builder

- **Point**: the product has `final` fields and a **private constructor that takes the builder**; the builder is a
  `static` nested class with the **required parts in its constructor**, defaults for the optional parts, one named
  method per option that **returns `this`** (so calls chain: the fluent API), and a `build()` method that
  **validates** the whole order and then calls the private constructor.
- **Analogy**: the slip (builder) is handed from step to step; the oven (build) checks it once.
- **Example**: the complete `Pizza` + `Pizza.Builder`, a valid order and an invalid one (60 cm).
- **Code** [`CODE_PRODUCT`, `CODE_STEPS`, `CODE_BUILD`]:

```java
public final class Pizza {
    private final int size;
    private final String crust;
    private final boolean cheese, pepperoni, mushrooms, olives, glutenFree;

    private Pizza(Builder b) {
        this.size = b.size;
        this.crust = b.crust;
        this.cheese = b.cheese;
        this.pepperoni = b.pepperoni;
        this.mushrooms = b.mushrooms;
        this.olives = b.olives;
        this.glutenFree = b.glutenFree;
    }

    // getters only, no setters
    // public static class Builder { ... } lives in here
}
```

```java
public static class Builder {
    private final int size;
    private final String crust;
    private boolean cheese = true;
    private boolean pepperoni, mushrooms, olives, glutenFree;

    public Builder(int size, String crust) {
        this.size = size;
        this.crust = crust;
    }

    public Builder noCheese()   { cheese = false;    return this; }
    public Builder pepperoni()  { pepperoni = true;  return this; }
    public Builder mushrooms()  { mushrooms = true;  return this; }
    public Builder olives()     { olives = true;     return this; }
    public Builder glutenFree() { glutenFree = true; return this; }
```

```java
    public Pizza build() {
        if (size < 20 || size > 45)
            throw new IllegalStateException("size must be 20 to 45 cm");
        if (glutenFree && crust.equals("stuffed"))
            throw new IllegalStateException("no gluten-free stuffed crust");
        return new Pizza(this);
    }
}
```

- **Visual**: `CODE_PRODUCT` with `final` and `private` boxed (green); `CODE_STEPS`: constructor = required parts,
  defaults, `return this;` column boxed (amber). A builder token hops along `.mushrooms()` → `.olives()` →
  `.glutenFree()` (same object each time). `CODE_BUILD`: a 60 cm order hits the size check → red
  `IllegalStateException` chip; the valid order passes both checks → green pizza with a lock.
- **Takeaway**: required parts in the builder's constructor, options as named methods that return `this`, all checks
  in `build()`.

## L6: Anatomy: the GoF builder (Director) vs the fluent builder

- **Point**: the original Gang of Four Builder has a **Builder interface** of construction steps, **concrete
  builders** that each produce a different representation (`getResult()`), and a **Director** that knows the recipe
  (the order of steps) but not the product. It reuses one construction process for different products. The fluent
  (Joshua Bloch, *Effective Java*) style solves a different problem: one object with many options, readable and
  safe. In modern Java you mostly meet the fluent one.
- **Analogy**: the kitchen (Director) knows the margherita recipe; a pizza maker turns it into a pizza, a menu card
  turns the same steps into the menu text.
- **Example**: `Kitchen.margherita(builder)` with `PizzaMaker` and `MenuCard`.
- **Code** [`CODE_GOF`, `CODE_GOF_USE`]:

```java
interface PizzaBuilder {
    void size(int cm);
    void crust(String type);
    void topping(String name);
}

class Kitchen {   // the Director: knows the recipe
    void margherita(PizzaBuilder b) {
        b.size(30);
        b.crust("thin");
        b.topping("tomato");
        b.topping("mozzarella");
        b.topping("basil");
    }
}
```

```java
Kitchen kitchen = new Kitchen();

PizzaMaker maker = new PizzaMaker();
kitchen.margherita(maker);
Pizza pizza = maker.getResult();

MenuCard card = new MenuCard();
kitchen.margherita(card);
String text = card.getResult();   // same recipe, menu text
```

- **Visual**: UML: `Kitchen` (purple, Director) → `PizzaBuilder` «interface» ← `PizzaMaker` (amber) and `MenuCard`
  (blue); `getResult()` arrows to a pizza and to a menu card text. The recipe steps flow from the kitchen into both
  builders at once. Then a two-panel comparison: GoF = "same steps, different products" vs Bloch = "many options,
  one immutable product".
- **Takeaway**: GoF Builder = one process, many representations; fluent Builder = many options, one safe object.

## L7: A realistic example: the JDK's `HttpRequest`

- **Point**: Java 11's `java.net.http.HttpRequest` is built with a builder: named parts, only the ones you need,
  `build()` validates (no URI → `IllegalStateException`), the result is immutable (shareable, re-sendable), and a
  half-filled builder works as a **template** (`copy()`). Builders are all over Java: `StringBuilder`,
  `Stream.builder()`, `Locale.Builder`, Lombok's `@Builder`.
- **Analogy**: the order slip again: a request slip filled field by field, then sealed.
- **Example**: POST an order; a base builder with shared headers, copied per request.
- **Code** [`CODE_HTTP`, `CODE_HTTP_TEMPLATE`]:

```java
HttpRequest request = HttpRequest.newBuilder()
        .uri(URI.create("https://api.example.com/orders"))
        .header("Content-Type", "application/json")
        .timeout(Duration.ofSeconds(10))
        .POST(HttpRequest.BodyPublishers.ofString(orderJson))
        .build();
```

```java
HttpRequest.Builder base = HttpRequest.newBuilder()
        .header("Authorization", "Bearer " + token)
        .timeout(Duration.ofSeconds(10));

HttpRequest orders = base.copy().uri(URI.create(API + "/orders")).build();
HttpRequest stock  = base.copy().uri(URI.create(API + "/stock")).build();
```

- **Visual**: `CODE_HTTP`, each step lights up while a request card on the right gains the matching field. Then the
  `.uri(...)` line is struck out → `build()` → red `IllegalStateException: no URI`. The finished card gets a lock.
  `CODE_HTTP_TEMPLATE`: a base card (amber) is copied twice into two sealed requests (green). Chips: `StringBuilder`,
  `Stream.builder()`, `Locale.Builder`, `@Builder (Lombok)`.
- **Takeaway**: you already use builders; the same rules (named steps, validate in `build()`, immutable result)
  apply.

## L8: Builder vs Factory vs Abstract Factory

- **Point**: all three are creational patterns, but a **Factory** decides *which class* to create in one call, an
  **Abstract Factory** creates a *family* of matching objects, and a **Builder** controls *how* one complex object is
  assembled, step by step.
- **Analogy**: ask for "a margherita" (factory), pick "the Italian menu" (abstract factory), dictate your own order
  (builder).
- **Example**: the pizza world in all three styles.
- **Code** [`CODE_VS`]:

```java
// Factory: which kind of pizza?
Pizza a = PizzaFactory.create("margherita");

// Abstract Factory: a matching family of products
MenuFactory menu = new ItalianMenu();
Pizza b = menu.createPizza();
Drink d = menu.createDrink();

// Builder: how to assemble one pizza, step by step
Pizza c = new Pizza.Builder(30, "thin").mushrooms().olives().build();
```

- **Visual**: three cards side by side, each with its question: **Which kind?** (cyan, one call → one of several
  classes), **Which family?** (purple, one factory → matching pizza + drink), **How?** (amber, steps → one object).
  Catchphrase at the bottom.
- **Takeaway**: **A factory picks the kind. A builder assembles the parts.**

## L9: When not to use it (and a misconception)

- **Point**: skip the builder when there are only two or three parameters, all required (a constructor is clearer),
  or when you just need data with a few defaults (a `record` with an extra constructor). Misconception: a builder
  doesn't make the product immutable by itself; the product still needs `final` fields, no setters, and defensive
  copies of collections. Use it for many optional parts, several same-typed parameters, or rules that must be checked
  before the object exists.
- **Analogy**: you don't fill out an order slip for a glass of water.
- **Example**: a small pizza as a record.
- **Code** [`CODE_RECORD`]:

```java
public record Pizza(int size, String crust, boolean cheese) {
    public Pizza(int size, String crust) {
        this(size, crust, true);
    }
}
```

- **Visual**: "skip it" panel (muted) with `CODE_RECORD`; a misconception card ("a builder doesn't make it
  immutable": final fields, no setters, copy lists); a "use it when" checklist (green).
- **Takeaway**: a builder earns its extra class only when there are many options or rules to check.

## L10: Recap

- **Point**: long constructors are unreadable, setters leave objects half built and mutable; a builder collects the
  choices step by step, validates them in `build()`, and returns one complete, immutable object.
- **Analogy**: order slip → oven → baked pizza.
- **Example**: (recap of the pizza)
- **Code**: `CODE_CLIENT` (from L4)
- **Visual**: chain: telescoping ✗ / setters ✗ → order slip (builder, amber) → `build()` checks (yellow) → pizza with
  lock (green). Final card with the catchphrase.
- **Takeaway**: **Order step by step. Bake once.**
