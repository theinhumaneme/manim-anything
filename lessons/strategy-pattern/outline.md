# Lesson outline: Strategy Pattern

- **Slug**: `strategy-pattern` · **Site section**: `patterns` · **Article**: `site/content/blog/patterns/strategy-pattern/index.md`
- **Video**: YouTube [`p30WR-jIPUI`](https://youtu.be/p30WR-jIPUI) · `lessons/strategy-pattern/video.py` (scenes), `narration.py` (voiceover), `scenes.md` (plan); master `strategy-pattern_2160p60.mp4`
- **Audience**: intermediate developers (know Java interfaces, classes, `switch`; not formal patterns), ~9 min
- **Code language**: Java · **Video placement in article**: top · **Narrator**: Aiden
- **Catchphrases**: "Keep the what. Swap the how." (main) · "Strategy is chosen. State is lived." (L8, same wording as
  the State pattern lesson, `/blog/patterns/state-pattern/`)
- **Running example**: a GPS `Navigator` that plans a route from home to the airport. Strategies: `Fastest`,
  `AvoidTolls`, `Walking`; `Cycling` arrives later. (Same Navigator / AvoidTolls example the State lesson uses for its
  Strategy contrast.) Second example: paying at a checkout (`PaymentMethod`: `CardPayment`, `GiftCard`).
- **Analogy**: a **drill with interchangeable bits**. The drill (context) does the same job (turn, drill a hole); you
  (the client) pick the bit for the material and swap it from the outside. The drill never asks which bit is in.
- **Colors** (same everywhere): `Fastest` amber `#F4B400`, `AvoidTolls` cyan `#58C4DD`, `Walking` green `#83C167`,
  `Cycling` purple `#9A72AC`; the strategy slot / interface yellow `#FFE14D`; the context (`Navigator`, `Checkout`)
  blue `#9CC3FF`; the naive switch / bugs coral `#FC6255`; lambdas pink `#F28FAD`.
  Mermaid classes: `c4` Fastest, `c1` AvoidTolls, `c2` Walking, `c5` Cycling, `c6` context, `hl` interface/slot,
  `bad`, `good`, `muted`; the State side of L8 uses `nocoin`/`hascoin`/`soldout` like the State article.

Code below is the **single source of truth**: `video.py` copies these strings byte-for-byte (constants named in
brackets) and the article uses the same blocks.

---

## L1: One trip, three routes (hook)

- **Point**: the same job (plan a route from A to B) can be done by several different algorithms, and the right one
  depends on a choice made by the **user**, not by the navigator.
- **Analogy**: (none yet; the puzzle) "which route is *the* route?"
- **Example**: home → airport: fastest (highway with a toll, 25 min), avoid tolls (back roads, 34 min), walking
  (paths, 2 h 10 min).
- **Code**: none.
- **Visual**: a small map: home and airport pins; three routes draw in their colors with time labels; a mode picker
  (three chips) with the user's finger choosing one. Question: "How do you write a navigator that can do all three,
  and more later?" Title card **Strategy Pattern**, subtitle "Keep the what. Swap the how."
- **Takeaway**: one job, many interchangeable ways to do it, chosen from outside.

## L2: The obvious way: a switch on the mode

- **Point**: the natural first version passes a `Mode` enum and switches on it inside the navigator. It works, and
  it's fine for a while.
- **Analogy**: a drill with every bit welded on, and a dial to pick one.
- **Example**: `Navigator.route(from, to, mode)`.
- **Code** [`CODE_NAIVE`]:

```java
enum Mode { FASTEST, AVOID_TOLLS, WALKING }

class Navigator {
    Route route(Point from, Point to, Mode mode) {
        switch (mode) {
            case FASTEST:     return fastestRoute(from, to);
            case AVOID_TOLLS: return noTollRoute(from, to);
            case WALKING:     return walkingRoute(from, to);
            default: throw new IllegalArgumentException("mode: " + mode);
        }
    }

    private Route fastestRoute(Point from, Point to) { /* 40 lines */ }
    private Route noTollRoute(Point from, Point to)  { /* 35 lines */ }
    private Route walkingRoute(Point from, Point to) { /* 30 lines */ }
}
```

- **Visual**: the code builds; the three helper lines grow into tall colored bars (40/35/30 lines) that make the
  `Navigator` box swell. Label: "Navigator knows every algorithm".
- **Takeaway**: the context contains every algorithm and picks one with a switch.

## L3: Why it breaks: every new mode touches everything

- **Point**: adding `CYCLING` means editing the enum, the `route()` switch, every *other* switch on the mode (like
  `eta()`), and adding another private helper, all inside one growing class. Algorithms can't be tested alone, and
  nobody outside can add one without editing `Navigator`.
- **Analogy**: to add a new bit, you have to take the whole drill apart.
- **Example**: the cycling request; `eta()` has its own switch.
- **Code** [`CODE_NAIVE_ETA`]:

```java
Duration eta(Route r, Mode mode) {
    switch (mode) {
        case FASTEST:     return r.driveTime();
        case AVOID_TOLLS: return r.driveTime();
        case WALKING:     return r.walkTime();
        case CYCLING:     return r.bikeTime();   // easy to forget
        default: throw new IllegalArgumentException("mode: " + mode);
    }
}
```

- **Visual**: a "+ CYCLING" request card; fan-out arrows to `enum Mode`, `route() switch`, `eta() switch`,
  `new private helper`, `NavigatorTest` (red flashes); one of them dashed "forgot one? runtime exception".
- **Takeaway**: when the *how* lives inside the context, every new *how* is surgery on the context.

## L4: The key insight: pull each algorithm out behind one interface

- **Point**: encapsulate each algorithm in its own class behind **one interface**. The context holds a reference to
  "some strategy" and delegates to it; it no longer knows which one. The **client chooses** the strategy and can
  **swap** it from outside.
- **Analogy**: the **drill and its bits**. The drill does the turning; every bit fits the same chuck; you pick the
  bit for the job and swap it without opening the drill.
- **Example**: `RouteStrategy` with `Fastest`, `AvoidTolls`, `Walking`.
- **Code** [`CODE_INTERFACE`, `CODE_STRATEGIES`]:

```java
interface RouteStrategy {
    Route plan(Point from, Point to);
}
```

```java
class Fastest implements RouteStrategy {
    public Route plan(Point from, Point to) { /* highways, live traffic */ }
}

class AvoidTolls implements RouteStrategy {
    public Route plan(Point from, Point to) { /* skip toll roads */ }
}

class Walking implements RouteStrategy {
    public Route plan(Point from, Point to) { /* paths, stairs, shortcuts */ }
}
```

- **Visual**: the drill with an empty chuck (yellow); three bits (amber, cyan, green) slide in and out. Then the
  switch's three branches fly out of the Navigator into three separate class cards, each with the same `plan()`
  shape that fits the yellow `RouteStrategy` socket.
- **Note**: the strategies don't know each other or the navigator; each is small, focused and readable alone.
- **Takeaway**: **Keep the what. Swap the how.**

## L5: Building it: context, client, and swapping

- **Point**: the context (`Navigator`) stores a `RouteStrategy`, gets it in its constructor, can have it replaced with
  `setStrategy`, and its `route()` is one line of delegation. The client picks the strategy, and swaps it when the
  user changes their mind. Adding `Cycling` is one new class; `Navigator` doesn't change. Each strategy can be tested
  on its own. Design choices: (1) what data the strategy sees (here just the two points; pass more, such as live
  traffic, or give the strategy its own source); (2) set once in the constructor or swappable with a setter (keep it
  if users change their minds); stateless strategies can be **shared** by every navigator.
- **Analogy**: snap in a different bit; the drill is untouched.
- **Example**: route home → airport with `Fastest`, then the user taps "avoid tolls"; later `Cycling` arrives.
- **Code** [`CODE_CONTEXT`, `CODE_CLIENT`, `CODE_CYCLING`]:

```java
class Navigator {
    private RouteStrategy strategy;

    Navigator(RouteStrategy strategy) { this.strategy = strategy; }

    void setStrategy(RouteStrategy strategy) { this.strategy = strategy; }

    Route route(Point from, Point to) {
        return strategy.plan(from, to);
    }
}
```

```java
Navigator nav = new Navigator(new Fastest());
nav.route(home, airport);           // highway, 25 min

nav.setStrategy(new AvoidTolls());  // the user taps "avoid tolls"
nav.route(home, airport);           // back roads, 34 min
```

```java
class Cycling implements RouteStrategy {
    public Route plan(Point from, Point to) { /* bike lanes, no highways */ }
}
```

- **Visual**: `CODE_CONTEXT` with the field and the delegating line highlighted; the map from L1 redraws the route
  when the client swaps the strategy (amber highway → cyan back roads). Then a UML: `Client` → `Navigator` o→
  `RouteStrategy` «interface» ← four concrete classes; `Cycling` joins with a purple flash while `Navigator` stays
  grey ("unchanged").
- **Takeaway**: the context delegates, the client chooses, new algorithms are new classes.

## L6: Strategies as lambdas (Java 8+)

- **Point**: an interface with one abstract method is a **functional interface**, so a strategy can be a lambda or a
  method reference: no class needed for small algorithms. The JDK uses this everywhere: a `Comparator` is the
  sorting strategy you hand to `List.sort`. Keep a class when the strategy has state, several methods, or a name you
  want to see in logs and config.
- **Analogy**: a quick custom bit you file on the spot, instead of buying a boxed one.
- **Example**: a shortest-path lambda, a method reference, and sorting orders two ways.
- **Code** [`CODE_LAMBDA`, `CODE_COMPARATOR`]:

```java
@FunctionalInterface
interface RouteStrategy {
    Route plan(Point from, Point to);
}

Navigator nav = new Navigator((from, to) -> map.shortestPath(from, to));
nav.setStrategy(Planners::scenic);   // a method reference works too
```

```java
List<Order> orders = loadOrders();
orders.sort(Comparator.comparing(Order::total));              // cheapest first
orders.sort(Comparator.comparing(Order::placedAt).reversed()); // newest first
```

- **Visual**: the `Fastest` class card shrinks into a one-line lambda chip (pink) that plugs into the same yellow
  socket. Then `orders.sort(...)`: a list of order cards re-sorts by total, then by date, as the comparator chip
  changes. Small card: "keep a class when: state · several methods · a name".
- **Takeaway**: in modern Java, a strategy is often just a function.

## L7: A realistic example: paying at checkout

- **Point**: the customer picks how to pay; `Checkout` just calls `method.pay(total)` and never asks which method
  it is. The choice (one `switch` on the form field) moves to **the edge**, where the client makes it, once.
  Strategies can carry their own data (a card number, a gift-card balance). Misconception: Strategy doesn't remove
  every conditional; it moves the choice to one place.
- **Analogy**: the cashier holds out the card reader; whatever you tap, the register does the same thing.
- **Example**: `CardPayment` and `GiftCard`; the web form's choice.
- **Code** [`CODE_PAYMENT`, `CODE_CHECKOUT`]:

```java
interface PaymentMethod {
    Receipt pay(Money amount);
}

class CardPayment implements PaymentMethod {
    private final String cardNumber;
    CardPayment(String cardNumber) { this.cardNumber = cardNumber; }
    public Receipt pay(Money amount) { /* charge the card */ }
}

class GiftCard implements PaymentMethod {
    private Money balance;
    GiftCard(Money balance) { this.balance = balance; }
    public Receipt pay(Money amount) { /* subtract from the balance */ }
}
```

```java
class Checkout {
    Receipt complete(Cart cart, PaymentMethod method) {
        return method.pay(cart.total());   // never asks which method it is
    }
}

PaymentMethod chosen = switch (form.choice()) {   // the client picks, once
    case "card" -> new CardPayment(form.cardNumber());
    case "gift" -> new GiftCard(account.giftBalance());
    default     -> throw new IllegalArgumentException(form.choice());
};
checkout.complete(cart, chosen);
```

- **Visual**: a checkout panel with two payment buttons; the customer taps one; the matching strategy card (with its
  data: "•••• 4242" / "balance €20") slides into the `Checkout` socket; `pay(total)` runs, receipt pops out. The
  `switch` is boxed "the one choice, at the edge".
- **Takeaway**: the choice happens once, at the edge; the context just delegates.

## L8: Strategy vs State

- **Point**: the class diagrams of Strategy and State are identical (context → interface ← implementations). The
  difference is **who changes it**: a strategy is **chosen from outside** by the client and usually stays put; the
  implementations don't know each other. A state is **changed from inside** by the object as events happen, and
  states often trigger each other. (Not re-teaching State: link to the State pattern lesson.)
- **Analogy**: a GPS route mode you choose ("avoid tolls") vs a traffic light that changes on its own.
- **Example**: `Navigator` + `AvoidTolls` vs the vending machine's `NoCoinState → HasCoinState → SoldOutState`.
- **Code**: none.
- **Visual**: two identical skeleton diagrams side by side; then the left one gets a client hand choosing once
  (Strategy); the right one's states hand off to each other with arrows (State). Catchphrase.
- **Takeaway**: **Strategy is chosen. State is lived.**

## L9: When to use it, when not, and recap

- **Point**: use it when there are several algorithms for the same job, chosen by the user or by config, when the
  same `switch` on an algorithm type keeps appearing, or when you want to test or add algorithms without touching the
  context. Skip it for two tiny variants that never change (an `if` is fine), or when there's only ever one way;
  and for one-liners prefer a lambda over a class hierarchy.
- **Analogy**: recap: drill + bits.
- **Example**: recap chain on the navigator.
- **Code**: none (recap of `CODE_CONTEXT`'s delegating line).
- **Visual**: "use it when" checks vs "skip it when" muted card; recap chain: switch on mode ✗ → one interface →
  one class (or lambda) per algorithm → client chooses, context delegates. Final card with both catchphrases.
- **Takeaway**: **Keep the what. Swap the how.**
