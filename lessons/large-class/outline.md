# Lesson outline: Large Class

- **Slug**: `large-class` · **Site section**: `code-smells` · **Article**: `site/content/blog/code-smells/large-class/index.md`
- **Video**: YouTube [`zpZ8paXg59g`](https://youtu.be/zpZ8paXg59g) · `lessons/large-class/video.py` (scenes), `narration.py` (voiceover), `scenes.md` (plan); master `exports/large-class_2160p60.mp4`
- **Audience**: intermediate developers (know Java and OOP, not the refactoring catalog), ~9 min
- **Code language**: Java · **Video placement in article**: top
- **Catchphrases**: "One class, one job." · "Split by reason to change." · "Group the fields, and the class falls
  apart along the seams." · "Don't make every question go to Dave."
- **Running example**: a small concert venue's app. `ConcertManager` holds the venue, ticket sales, reminder emails
  and posters. Second example: a web app's `UserService` (sign-up and login, avatars, newsletter, data export).
- **Analogy**: Dave, the one employee at a small venue who runs the box office, the mailing list, the posters and
  knows the building. Every question goes to Dave; when Dave is on holiday, nothing moves.
- **Colors** (same everywhere; Mermaid class in brackets): the God class coral `#FF6F61` [`bad`], venue cyan
  `#58C4DD` [`c1`], tickets / box office amber `#F4B400` [`c4`], mail purple `#9A72AC` [`c5`], posters / export blue
  `#9CC3FF` [`c6`], festival green `#83C167` [`c2`], done / well-shaped green [`good`], yellow `#FFE14D` = emphasis
  [`hl`]. UserService: auth amber [`c4`], avatars cyan [`c1`], newsletter purple [`c5`], data export blue [`c6`].

Code below is the **single source of truth**: `video.py` copies these strings byte-for-byte (constants named in brackets)
and the article uses the same blocks.

---

## L1: Ask Dave (hook)

- **Point**: every project has one class that everybody edits and nobody fully understands. It started small and
  kept absorbing jobs.
- **Analogy**: Dave runs the box office, the mailing list, the posters, and he's the only one who knows the building.
  Every question goes to Dave; when Dave is on holiday, nothing moves.
- **Example**: `ConcertManager`, the class every pull request touches.
- **Code**: (none yet)
- **Visual**: a stick figure "Dave" in the middle; job chips (box office, mailing list, posters, the building) fly in
  around him; question bubbles from four sides all point at him; a "on holiday" sign and the chips grey out. Then a
  class box `ConcertManager` with a growing member list. Title card **Large Class**, subtitle "One class, one job."
- **Takeaway**: a class that does everybody's job becomes everybody's bottleneck.

## L2: What it looks like

- **Point**: **Large Class** (Fowler, *Refactoring*): a class trying to do too much, usually visible as too many fields,
  too many methods, and too many responsibilities. Also called a **God class**. Look at the fields: they fall into
  groups.
- **Analogy**: Dave's desk, with four in-trays.
- **Example**: `ConcertManager`.
- **Code** [`CODE_GOD`]:

```java
class ConcertManager {
    private String venueName;
    private String venueAddress;
    private int venueCapacity;
    private double ticketPrice;
    private int ticketsSold;
    private String mailHost;
    private String mailSender;
    private String posterTemplate;

    void sellTicket(String buyer) { ... }
    void refund(String buyer) { ... }
    boolean isSoldOut() { ... }
    double revenue() { ... }
    void sendReminders() { ... }
    void sendNewsletter() { ... }
    String renderPoster() { ... }
    String directions() { ... }
}
```

- **Visual**: the code on the left; the fields get colored by prefix (venue cyan, ticket amber, mail purple, poster
  blue), then the methods by the fields they use. Four in-tray chips on the right fill with the matching members.
  Definition card.
- **Takeaway**: one class, four jobs; the field names already tell you the groups.

## L3: Why it hurts

- **Point**: a large class is hard to understand (you can't hold it in your head), hard to change safely (a change to
  mail settings risks ticket sales), a merge-conflict magnet (every feature touches it), hard to test (each test
  builds the whole world: a mail server to test a refund), and hard to reuse (you can't take the box office without
  the posters). Changes for unrelated reasons all land in the same file.
- **Analogy**: every request queues at Dave's desk.
- **Example**: three pull requests (ticket refunds, a new mail provider, a poster redesign) collide in one file.
- **Code** [`CODE_TEST`]:

```java
@Test
void refundGivesMoneyBack() {
    ConcertManager m = new ConcertManager(
        "Blue Hall", "12 Dock Road", 300,
        25.0, "smtp.example.com", "noreply@example.com",
        "poster.html");
    m.sellTicket("ana");
    m.refund("ana");
    assertEquals(0.0, m.revenue());
}
```

- **Visual**: three PR cards (refunds amber, mail provider purple, poster redesign blue) slide into one file tile and
  a coral "merge conflict" flash. Then `CODE_TEST` with the mail and poster arguments boxed coral: "a mail server to
  test a refund". Cost chips: hard to read · risky changes · merge conflicts · heavy tests · no reuse.
- **Takeaway**: when unrelated changes share one file, they share every risk.

## L4: How to spot it

- **Point**: five signals. 1. **Field groups**: fields that share a prefix (`venue…`, `ticket…`, `mail…`) or are
  always used together. 2. **Methods that use only some fields**: draw who uses what, and you see islands. 3. **A vague
  name**: `Manager`, `Processor`, `Helper`, or a description that needs "and". 4. **Many reasons to change**: tax
  rules, email and the database all edit the same class (that's
  [Divergent Change](/blog/code-smells/shotgun-surgery/), covered in the Shotgun Surgery lesson). 5. **Heavy tests**:
  huge setup, many mocks.
- **Analogy**: Dave's four in-trays never mix.
- **Example**: the usage grid of `ConcertManager`: methods × fields, filled cells form four islands.
- **Code**: (none new)
- **Visual**: numbered checklist; a methods × fields grid where dots appear, then four colored rectangles show the
  islands; a `ConcertManager` name chip with "Manager" boxed; a "+ reason to change" fan into the class.
- **Takeaway**: **group the fields, and the class falls apart along the seams.**

## L5: The key insight: one reason to change (Extract Class)

- **Point**: the **Single Responsibility Principle**: a class should have one reason to change. The main refactoring is
  **Extract Class**: take a group of fields and the methods that use them, and move them into a new class with a good
  name. The old class keeps a reference and delegates.
- **Analogy**: hire a box-office clerk, a mail person and a poster designer; Dave coordinates.
- **Example**: the venue fields become a `Venue` record; the ticket fields and methods become `BoxOffice`.
- **Code** [`CODE_EXTRACTED`]:

```java
record Venue(String name, String address, int capacity) {}

class BoxOffice {
    private final Venue venue;
    private final double price;
    private int sold;

    BoxOffice(Venue venue, double price) {
        this.venue = venue;
        this.price = price;
    }

    void sell(String buyer) { ... }
    boolean isSoldOut() { return sold >= venue.capacity(); }
    double revenue() { return sold * price; }
}
```

- **Visual**: the cyan venue members fly out of `ConcertManager` into a `Venue` box; the amber ticket members into a
  `BoxOffice` box; `CODE_EXTRACTED`. The SRP card "one reason to change".
- **Takeaway**: **one class, one job.** Split by reason to change.

## L6: What stays behind (delegate, then move behavior home)

- **Point**: after extracting, the original class becomes a small coordinator that holds the parts and delegates. Watch
  for leftovers that only use one part's data: they envy it, so move them into that part
  ([Feature Envy](/blog/code-smells/feature-envy/)): behavior goes where its data is.
- **Analogy**: Dave stops doing everyone's work and starts introducing people.
- **Example**: `Concert` coordinates the box office and the mailer; a leftover `revenue()` that reads the box office's
  numbers moves into `BoxOffice`.
- **Code** [`CODE_CONCERT`, `CODE_LEFTOVER`]:

```java
class Concert {
    private final Venue venue;
    private final BoxOffice boxOffice;
    private final ConcertMailer mailer;

    void sellTicket(String buyer) {
        boxOffice.sell(buyer);
        mailer.sendConfirmation(buyer);
    }
}
```

```java
// left behind in Concert: it only reads BoxOffice's data
double revenue() {
    return boxOffice.getSold() * boxOffice.getPrice();
}
```

- **Visual**: `CODE_CONCERT` with arrows to `Venue`, `BoxOffice` and `ConcertMailer` boxes; then `CODE_LEFTOVER` with
  the `boxOffice.get…` calls boxed amber, and the method flying into the `BoxOffice` box (where `revenue()` already
  lives in `CODE_EXTRACTED`).
- **Takeaway**: extract the data, then move the behavior home.

## L7: Fields only some objects use: Extract Subclass

- **Point**: some fields are only used by *some* instances, guarded by a flag. Festivals have stages and camping spots;
  ordinary concerts don't. **Extract Subclass**: move the variant-only fields and behavior into a subclass, and the
  flag disappears. (Prefer composition when the variation isn't a true "is a"; the Refused Bequest lesson shows what
  goes wrong otherwise.)
- **Analogy**: a festival is a concert with extras, not a concert with a "maybe extras" checkbox.
- **Example**: `isFestival`, `stages`, `campingSpots`.
- **Code** [`CODE_FLAG`, `CODE_FESTIVAL`]:

```java
class Concert {
    private boolean isFestival;
    private List<String> stages;    // festivals only
    private int campingSpots;       // festivals only

    double ticketPrice() {
        return isFestival ? basePrice + campingFee() : basePrice;
    }
}
```

```java
class Festival extends Concert {
    private List<String> stages;
    private int campingSpots;

    @Override
    double ticketPrice() {
        return super.ticketPrice() + campingFee();
    }
}
```

- **Visual**: `CODE_FLAG` with the "festivals only" fields greyed for ordinary concerts and the flag boxed coral; a
  `Festival` box grows under `Concert` with an inheritance arrow; `CODE_FESTIVAL`; the flag is struck out.
- **Takeaway**: a field that's empty for most objects is asking for its own class.

## L8: Different clients, different slices: Extract Interface

- **Point**: when different clients use different parts of a large class, give each client an interface with only
  the methods it needs (**Extract Interface**). It doesn't shrink the class yet, but it limits what each client depends
  on, and it marks the seam where the class can be split later.
- **Analogy**: the checkout counter only needs Dave's ticket drawer, not his whole desk.
- **Example**: the checkout page only sells tickets and checks for sold-out.
- **Code** [`CODE_INTERFACE`]:

```java
interface TicketSales {
    void sellTicket(String buyer);
    boolean isSoldOut();
}

class CheckoutPage {
    private final TicketSales sales;
}
```

- **Visual**: the big class with three clients (checkout, reports, marketing) each drawing lines to different methods;
  an interface box `TicketSales` slides between checkout and the class; the checkout's lines now stop at the
  interface.
- **Takeaway**: depend on the slice you use; the interface marks the next seam.

## L9: A second example: the UserService

- **Point**: the same smell in a typical web app. `UserService` started with sign-up and login, then gained avatars,
  the newsletter and a personal-data export. Its methods form four groups with different reasons to change (security,
  image processing, marketing, privacy law). Split it into four classes.
- **Analogy**: four departments sharing one phone number.
- **Example**: `UserService`.
- **Code** [`CODE_USER_SERVICE`]:

```java
class UserService {
    User register(String email, String password) { ... }
    Session login(String email, String password) { ... }
    void resetPassword(String email) { ... }
    void uploadAvatar(User user, byte[] image) { ... }
    byte[] resizeImage(byte[] image, int size) { ... }
    void sendNewsletter(List<User> users) { ... }
    String exportPersonalData(User user) { ... }
}
```

- **Visual**: `CODE_USER_SERVICE`; lines colored by group, each with a "reason to change" chip (security, images,
  marketing, privacy law); then four classes `Authentication`, `AvatarStore`, `Newsletter`, `PersonalDataExport`
  appear and the lines fly into them.
- **Takeaway**: name each group by its reason to change, and you've named the new classes.

## L10: Commonly confused: Long Method and Divergent Change

- **Point**: **Long Method** is one method with too many *steps*; **Large Class** is one class with too many *jobs*
  (see the [Long Method lesson](/blog/code-smells/long-method/)). They often come together, and extracting methods
  can make a class even bigger, which is when Extract Class comes next. **Divergent Change** is how a large class
  *feels* over time: one class edited for many different reasons. Many lines alone don't make a large class;
  many responsibilities do.
- **Analogy**: a long speech vs a person with too many jobs.
- **Example**: (none new)
- **Code**: (none)
- **Visual**: three cards: Long Method "too many steps" (a tall method bar), Large Class "too many jobs" (a class with
  colored rows), Divergent Change "many reasons to change" (arrows converging on one class). Caption "size is a
  symptom; responsibilities are the cause".
- **Takeaway**: count jobs, not lines.

## L11: When it's acceptable

- **Point**: **cohesive data holders**: a record with many fields that all describe one thing (a flight booking: 12
  fields, one job) is fine. **Facades**: a deliberately wide class that offers a simple front door to a subsystem, but
  holds no logic itself, only delegation. And generated code. The test: does it change for one reason?
- **Analogy**: a receptionist who points you to the right office is wide, but not busy.
- **Example**: a `TicketingFacade`.
- **Code** [`CODE_FACADE`]:

```java
class TicketingFacade {
    private final BoxOffice boxOffice;
    private final ConcertMailer mailer;
    private final Poster poster;

    void sell(String buyer) { boxOffice.sell(buyer); }
    void remind()           { mailer.sendReminders(); }
    String poster()         { return poster.render(); }
}
```

- **Visual**: a `FlightBooking` box with many fields, all in one color, with a green check "one thing"; `CODE_FACADE`
  with every body boxed as a one-line delegation ("wide, but thin"); the question "Does it change for one reason?".
- **Takeaway**: wide is fine when it's one thing, or only a front door.

## L12: Recap

- **Point**: definition, the signals, the fixes, the principle.
- **Analogy**: Dave, now with a team.
- **Example**: (recap chain) group the fields → Extract Class → move behavior home → one class, one job.
- **Code**: (none)
- **Visual**: three recap rows (Spot / Fix / Principle); Dave with three helpers; final card: "Split by reason to
  change. One class, one job."
- **Takeaway**: **One class, one job.**
