# Lesson outline: Feature Envy

- **Slug**: `feature-envy` · **Site section**: `code-smells` · **Article**: `site/content/blog/code-smells/feature-envy/index.md`
- **Video**: YouTube [`roIs9GDzz6w`](https://youtu.be/roIs9GDzz6w) · `lessons/feature-envy/video.py` (scenes), `narration.py` (voiceover), `scenes.md` (plan); master `feature-envy_2160p60.mp4`
- **Audience**: intermediate developers (know Java and OOP, not the refactoring catalog), ~9 min
- **Code language**: Java · **Video placement in article**: top
- **Catchphrases**: "Put behavior next to the data it uses." · "Tell, don't ask." · "Extract first, then move." ·
  "Don't raid the neighbor's fridge."
- **Running example**: an online shop. `ShippingService` (base rate, `isRemote()`, `cost()`) envies `Order`, `Customer`,
  `Address` and `Item`. Second example: a library's `LateFeeCalculator` envies `Loan`, `Book` and `Category`.
- **Colors** (same everywhere; Mermaid generic palette in brackets): ShippingService / the envious class blue `#9CC3FF` [`c6`],
  Order amber `#F4B400` [`c4`], Customer purple `#9A72AC` [`c5`], Address cyan `#58C4DD` [`c1`], Item green `#83C167` [`c2`],
  envy / broken coral `#FF6F61` [`bad`/`c3`], yellow `#FFE14D` = emphasis. Library: LateFeeCalculator blue [`c6`], Loan amber
  [`c4`], Book cyan [`c1`], Category purple [`c5`].

Code below is the **single source of truth**: `video.py` copies these strings byte-for-byte (constants named in brackets)
and the article uses the same blocks.

---

## L1: Three hops from home (hook)

- **Point**: a familiar line of Java reaches three objects away from where it lives. Who does this code belong to?
- **Analogy**: cooking dinner by walking into the **neighbor's kitchen**, opening their fridge, and carrying the
  ingredients home one at a time.
- **Example**: the shipping service reads a customer's zip code.
- **Code** [`CODE_CHAIN`]:

```java
String zip = order.getCustomer().getAddress().getZip();
```

- **Visual**: the line, then the hops drawn as boxes: Order → Customer → Address → zip (tokens light up in each
  class's color). A `ShippingService` chip on the left: the code lives here, the data lives over there. Two houses: a
  figure walks to the neighbor's fridge and carries items home one by one. Title card **Feature Envy**, subtitle
  "Put behavior next to the data it uses."
- **Takeaway**: code can live in one class while all its attention is on another.

## L2: What it looks like

- **Point**: **Feature Envy** (Martin Fowler, *Refactoring*): a method that is more interested in another class's data
  than in its own. Count who a method talks to.
- **Analogy**: (kitchen) count how many ingredients come from your own fridge.
- **Example**: the whole `ShippingService`. `isRemote()` uses nothing of its own class (Order 1, Customer 1, Address 2,
  own 0). `cost()` is mixed: it uses `baseRate` and `isRemote()` (own 2), but its loop reads the order's items and their
  weight and quantity (Order 1, Item 2).
- **Code** [`CODE_ENVY`]:

```java
class ShippingService {
    private final double baseRate = 4.99;

    boolean isRemote(Order order) {
        Address a = order.getCustomer().getAddress();
        return a.getCountry().equals("US")
            && a.getZip().startsWith("99");
    }

    double cost(Order order) {
        double weight = 0;
        for (Item item : order.getItems()) {
            weight += item.getWeight() * item.getQuantity();
        }
        double rate = isRemote(order) ? 2.0 : 0.5;
        return baseRate + weight * rate;
    }
}
```

- **Visual**: the code on the left, a bar chart of "who does this method talk to?" on the right (one bar per class, in
  its color). Bars for `isRemote()`: own 0, Order 1, Customer 1, Address 2. Bars morph to `cost()`: own 2, Order 1,
  Item 2. Definition card.
- **Takeaway**: a method that uses another class's data more than its own *wishes it lived somewhere else*.

## L3: Why it hurts

- **Point**: envy couples a class to another class's internals. When the data changes shape, every envious method
  breaks; the same rule gets copied, and one copy is eventually forgotten (bugs). Repeated across a codebase, this
  becomes **Shotgun Surgery** (next lesson).
- **Analogy**: if the neighbor reorganizes their fridge, everybody who raids it gets lost.
- **Example**: three envious methods read `Address`'s zip; the shop goes international (`zip` becomes `postalCode`).
- **Code** [`CODE_SCATTERED`]:

```java
// ShippingService
boolean remote = a.getZip().startsWith("99");

// InvoicePrinter
String line3 = a.getZip() + " " + a.getCity();

// TaxService
String region = a.getZip().substring(0, 2);
```

- **Visual**: the snippets on the left, the `Address` class on the right with an arrow from each snippet. The
  requirement banner "International: zip becomes postalCode"; `zip` turns into `postalCode`; every `getZip()` gets a
  red box and a cross. Three cost chips: coupling, copied rules, bugs. Then a chip pointing to Shotgun Surgery.
- **Takeaway**: envy spreads one class's knowledge into classes that have nothing to do with it.

## L4: How to spot it

- **Point**: four quick tests, plus the **Law of Demeter**.
  1. **Count references**: more calls to another object's getters than uses of its own fields.
  2. **Getter chains**: `get().get().get()`; each hop means the method knows the structure.
  3. **Ignores its own class**: uses no field or method of its class; the IDE may suggest "make static".
  4. **The same getters copied around**: one piece of logic with no home.
  Law of Demeter: a method should only talk to its friends: its own object, its parameters, its fields, and objects it
  creates. Not to the friends of its friends.
- **Analogy**: friends vs friends of friends.
- **Example**: `isRemote()` from L2 fails tests 1–3; `CODE_SCATTERED` fails test 4.
- **Code**: (none new; `isRemote()` from `CODE_ENVY`)
- **Visual**: a numbered checklist on the left; the `isRemote()` lines on the right, with the matching tokens
  highlighted per test ("could be static" chip for test 3, "×3" chip for test 4). Then a Demeter diagram: the method
  in the center, a green ring of friends (this, parameters, fields, new objects), grey strangers outside with a cross.
- **Takeaway**: a getter chain or a method that ignores its own class is a signpost to the class it really belongs to.

## L5: The key insight: tell, don't ask (Move Method)

- **Point**: **put behavior next to the data it uses.** Don't ask an object for its data and decide for it; tell it what
  you need ("Tell, Don't Ask"). The refactoring is **Move Method**: `isRemote()` uses only `Address`'s data, so it moves
  into `Address`; inside, getters become plain fields and the parameter disappears.
- **Analogy**: instead of raiding the neighbor's fridge, ask the neighbor to cook. The work happens where the
  ingredients are.
- **Example**: `isRemote()` moves from `ShippingService` to `Address`; the call site in `cost()` shrinks.
- **Code** [`CODE_ADDRESS`, `CODE_COST_V1`]:

```java
class Address {
    private String zip;
    private String country;

    boolean isRemote() {
        return country.equals("US") && zip.startsWith("99");
    }
}
```

```java
double cost(Order order) {
    double weight = 0;
    for (Item item : order.getItems()) {
        weight += item.getWeight() * item.getQuantity();
    }
    Address a = order.getCustomer().getAddress();
    double rate = a.isRemote() ? 2.0 : 0.5;
    return baseRate + weight * rate;
}
```

- **Visual**: two houses (ShippingService, Address): three "ask" round trips ("country?", "zip?") get crossed out and
  replaced by one "isRemote()?" → "true". Catchphrase. Then the `isRemote()` snippet flies from the shipping service
  into the `Address` class; `country` and `zip` light up as its own fields; the new call site appears.
- **Takeaway**: **Put behavior next to the data it uses. Tell, don't ask.**

## L6: When only part envies: Extract, then Move

- **Point**: `cost()` can't move whole: it needs `baseRate`. **Extract Method** first (pull the envious loop into
  `totalWeight(order)`), then the extracted method envies `Order` completely, so **Move Method** it into `Order`.
- **Analogy**: cut out the part that belongs to the neighbor and send it home.
- **Example**: `cost()` → `totalWeight()` → `Order.totalWeight()`.
- **Code** [`CODE_COST_EXTRACTED`, `CODE_ORDER`, `CODE_COST_AFTER`]:

```java
double cost(Order order) {
    Address a = order.getCustomer().getAddress();
    double rate = a.isRemote() ? 2.0 : 0.5;
    return baseRate + totalWeight(order) * rate;
}

double totalWeight(Order order) {
    double weight = 0;
    for (Item item : order.getItems()) {
        weight += item.getWeight() * item.getQuantity();
    }
    return weight;
}
```

```java
class Order {
    private List<Item> items;

    double totalWeight() {
        double weight = 0;
        for (Item item : items) {
            weight += item.getWeight() * item.getQuantity();
        }
        return weight;
    }
}
```

```java
double cost(Order order) {
    Address a = order.getCustomer().getAddress();
    double rate = a.isRemote() ? 2.0 : 0.5;
    return baseRate + order.totalWeight() * rate;
}
```

- **Visual**: `CODE_COST_V1`; `baseRate` glows blue (it stays), the loop glows coral (it envies). "Step 1: Extract
  Method" morph into `CODE_COST_EXTRACTED`. "Step 2: Move Method": the `totalWeight` lines fly into the `Order` class on
  the right while `cost()` morphs into `CODE_COST_AFTER`.
- **Takeaway**: **Extract first, then move.**

## L7: A second example: the library late fee

- **Point**: the same smell in a different domain, plus how a move shortens the chain: each class talks only to its
  neighbor (Loan → Book → Category). The empty calculator class disappears.
- **Analogy**: each neighbor only asks the next door.
- **Example**: a library computes the fine for a late book.
- **Code** [`CODE_LOAN_BEFORE`, `CODE_LOAN`, `CODE_BOOK`]:

```java
class LateFeeCalculator {
    double fee(Loan loan, LocalDate today) {
        LocalDate due = loan.getDueDate();
        if (!today.isAfter(due)) {
            return 0;
        }
        long days = ChronoUnit.DAYS.between(due, today);
        double daily = loan.getBook().getCategory().getDailyFee();
        return Math.min(days * daily, loan.getBook().getPrice());
    }
}
```

```java
class Loan {
    private Book book;
    private LocalDate dueDate;

    double lateFee(LocalDate today) {
        if (!today.isAfter(dueDate)) {
            return 0;
        }
        long days = ChronoUnit.DAYS.between(dueDate, today);
        return Math.min(days * book.dailyFee(), book.getPrice());
    }
}
```

```java
class Book {
    private Category category;
    private double price;

    double dailyFee() { return category.getDailyFee(); }
    double getPrice() { return price; }
}
```

- **Visual**: `CODE_LOAN_BEFORE` with its foreign tokens highlighted (Loan amber, Book cyan, Category purple) and chips
  counting them ("own class: 0"). It morphs into `CODE_LOAN`; `CODE_BOOK` appears under it; a chain Loan → Book →
  Category on the right, one hop each. The calculator chip is crossed out; caller chip `loan.lateFee(today)`.
- **Takeaway**: after the move, every class only talks to its direct neighbor.

## L8: Commonly confused: Message Chains and Inappropriate Intimacy

- **Point**: **Message Chains** = the long trail of dots itself (a caller navigating a structure); fix with **Hide
  Delegate**. Our fixed `cost()` still walks order → customer → address. Feature Envy asks *which class a method belongs
  in*; Message Chains ask *how far a caller must travel*. **Inappropriate Intimacy** = two classes reaching into each
  other's private details, in both directions; envy is one method with a crush on another class, intimacy is two classes
  that are far too close.
- **Analogy**: a crush (one-way) vs a couple who share everything (two-way).
- **Example**: Hide Delegate on `Order`.
- **Code** [`CODE_HIDE_DELEGATE`]:

```java
class Order {
    private Customer customer;

    Address shippingAddress() {
        return customer.getAddress();
    }
}

double rate = order.shippingAddress().isRemote() ? 2.0 : 0.5;
```

- **Visual**: the leftover chain `order.getCustomer().getAddress()` with its two hops; Hide Delegate code; two question
  cards ("Which class does it belong in?" vs "How far does the caller travel?"). Then two class boxes with coral arrows
  crossing into each other's private fields both ways: "Inappropriate Intimacy".
- **Takeaway**: envy is about *where* a method lives; chains are about *how far* a caller reaches; intimacy is two
  classes that are too close.

## L9: When it's acceptable

- **Point**: sometimes separating behavior from data is the point. **Strategy** objects read the order's data on purpose
  so you can swap rules; **Visitor** keeps operations outside a hierarchy on purpose; **DTO mappers / serializers** read
  every getter because that's their job. Also mind the direction: moving formatting into a domain class drags UI
  concerns into it. If the separation is deliberate, the envy is by design.
- **Analogy**: a caterer who cooks in your kitchen because that's the job.
- **Example**: an order-to-DTO mapper.
- **Code** [`CODE_MAPPER`]:

```java
class OrderMapper {
    OrderDto toDto(Order order) {
        return new OrderDto(
            order.getId(),
            order.getCustomer().getName(),
            order.totalWeight());
    }
}
```

- **Visual**: three green "by design" cards (Strategy, Visitor, Mapper) with the mapper code; then a layer diagram
  (UI above Domain) where an arrow trying to move formatting down into the domain is crossed out.
- **Takeaway**: if the separation is the point, the envy is by design.

## L10: Recap

- **Point**: definition, the tests, the fixes, the principle.
- **Analogy**: the neighbor's fridge.
- **Example**: (recap chain) spot it → Move Method (or Extract, then Move) → behavior lives with its data.
- **Code**: (none)
- **Visual**: three recap rows (Spot / Fix / Principle), then the final card: "Don't raid the neighbor's fridge. Put
  behavior next to the data it uses."
- **Takeaway**: **Put behavior next to the data it uses.**
