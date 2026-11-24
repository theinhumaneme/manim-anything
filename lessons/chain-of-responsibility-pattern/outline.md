# Lesson outline: Chain of Responsibility Pattern

- **Slug**: `chain-of-responsibility-pattern` · **Site section**: `patterns` · **Article**: `site/content/blog/patterns/chain-of-responsibility-pattern/index.md`
- **Video**: YouTube [`B39rgYms2RY`](https://youtu.be/B39rgYms2RY) · `lessons/chain-of-responsibility-pattern/video.py` (scenes), `narration.py` (voiceover), `scenes.md` (plan); master `exports/chain-of-responsibility-pattern_2160p60.mp4`
- **Audience**: intermediate developers (know Java classes, abstract classes, interfaces; not formal patterns), ~9 min
- **Code language**: Java · **Video placement in article**: top · **Narrator**: Aiden
- **Catchphrases**: "Handle it, or hand it on." (main) · "A decorator always passes it on. A chain decides who stops
  it." (L9)
- **Running example**: approving an **expense**. A team lead signs anything up to 1,000, a manager up to 5,000, a
  director up to 25,000. The hook expense is a 3,000 conference flight. Later links: `FraudCheck` (first),
  `TravelDesk`, and a `Cfo` at the end that always answers. Second example: **servlet filters** (HTTP middleware):
  `TimingFilter`, `AuthFilter`, then the servlet.
- **Analogy**: calling **customer support**. The front desk answers what it can (a password reset) and passes the
  rest to a specialist, who passes what *they* can't solve to an engineer. You only ever dial one number; you never
  pick who answers.
- **Colors** (same everywhere): the request (expense card, ticket, HTTP request) yellow `#FFE14D`; `TeamLead` /
  front desk cyan `#58C4DD`; `Manager` / specialist green `#83C167`; `Director` / engineer amber `#F4B400`; `Cfo`
  purple `#9A72AC`; `TravelDesk` and the sender/client blue `#9CC3FF`; `FraudCheck` pink `#F28FAD`; the naive ladder
  and failures coral `#FC6255`. Mermaid classes: `c1` TeamLead, `c2` Manager, `c4` Director, `c5` Cfo, `c6`
  sender/TravelDesk, `c3` FraudCheck, `hl` request, `bad`, `good`, `warn`, `muted`.

Code below is the **single source of truth**: `video.py` copies these strings byte-for-byte (constants named in
brackets) and the article uses the same blocks.

---

## L1: Who signs this? (hook)

- **Point**: a request (an expense to approve) has several possible receivers with different powers, and the
  person who sends it shouldn't have to know which one will handle it.
- **Analogy**: (none yet; the puzzle) "who should this go to?"
- **Example**: a 3,000 conference flight; team lead (up to 1,000), manager (up to 5,000), director (up to 25,000).
- **Code**: none.
- **Visual**: an expense card "Flight to Lisbon · 3,000" (yellow) next to a "Submit" button; three desks with their
  limits; question marks between the card and each desk. "the sender shouldn't have to know". Title card
  **Chain of Responsibility**, subtitle "Handle it, or hand it on."
- **Takeaway**: a request should find its own handler.

## L2: Vocabulary: calling customer support

- **Point**: the pattern's four words. The **request** is the thing that travels; each **handler** either deals with
  it or passes it to its **next** handler (its successor); the **sender** (client) only knows the first handler.
- **Analogy**: **customer support escalation**. You dial one number; the front desk resets passwords, a specialist
  sorts out billing, an engineer fixes real bugs. A crash report passes desk to desk until someone can fix it.
- **Example**: the ticket "app crashes on login" travels front desk → specialist → engineer.
- **Code**: none.
- **Visual**: a phone, three desks in a row with their skills, a yellow ticket sliding along with a "can't fix →
  pass it on" label at each desk until the engineer stamps it ✓. Then four vocabulary chips: request · handler ·
  next · sender.
- **Takeaway**: each handler does one thing: handle it, or hand it on.

## L3: The obvious way: an if/else ladder

- **Point**: the natural first version is one method that checks the amount and calls the right approver. It works.
- **Analogy**: a receptionist with a cheat sheet of who handles what, taped to the desk.
- **Example**: `ExpenseService.approve`.
- **Code** [`CODE_NAIVE`]:

```java
class ExpenseService {
    void approve(Expense e) {
        if (e.amount() <= 1_000) {
            teamLead.approve(e);
        } else if (e.amount() <= 5_000) {
            manager.approve(e);
        } else if (e.amount() <= 25_000) {
            director.approve(e);
        } else {
            throw new IllegalStateException("nobody can approve " + e);
        }
    }
}
```

- **Visual**: the code builds branch by branch; each branch boxed in its approver's color; "✓ it works".
- **Takeaway**: the sender holds a ladder of every receiver and their rules.

## L4: Why it breaks: the ladder grows, and the sender knows everyone

- **Point**: new rules arrive: a fraud check must run **first**, trips under 2,000 go to the travel desk, and when
  the manager is on vacation the director signs. Every rule is another rung in the same method, the **order is
  hard-coded**, and the sender knows every approver, their limits and their order. A department that wants a
  different order has to copy the whole ladder. Nothing can be tested or reused alone.
- **Analogy**: the cheat sheet becomes a wall of sticky notes.
- **Example**: three new requests.
- **Code** [`CODE_NAIVE_GROWN`]:

```java
void approve(Expense e) {
    if (fraudCheck.looksSuspicious(e)) {
        fraudTeam.review(e);
    } else if (e.isTravel() && e.amount() <= 2_000) {
        travelDesk.approve(e);
    } else if (e.amount() <= 1_000) {
        teamLead.approve(e);
    } else if (e.amount() <= 5_000 && !manager.onVacation()) {
        manager.approve(e);
    } else if (e.amount() <= 25_000) {
        director.approve(e);
    } else {
        throw new IllegalStateException("nobody can approve " + e);
    }
}
```

- **Visual**: three request chips ("+ fraud check first", "+ travel desk", "+ manager on vacation") land on the
  code; it grows into `CODE_NAIVE_GROWN` with the new rungs flashing coral. Fan-out: `ExpenseService` → arrows to
  every approver ("knows them all"); cards "order is hard-coded" and "another department? copy the ladder".
- **Takeaway**: **the sender knows too much.**

## L5: The key insight: handle it, or hand it on

- **Point**: give every receiver the same small job: look at the request, **handle it, or hand it on** to the next
  handler. Each handler only knows *its own* rule and *one* neighbour. The sender only knows the **first** link.
  The chain is **built from outside**, so links can be added, removed and reordered without touching the sender or
  the other handlers. Sender and receivers are decoupled.
- **Analogy**: the support desks again: the caller dials one number, the desks pass it along.
- **Example**: TeamLead → Manager → Director as a chain of boxes; the 3,000 expense travels.
- **Code**: none.
- **Visual**: three handler boxes with "next" arrows; the sender has one arrow, to the first box. The expense card
  stops at TeamLead ("over 1,000: hand it on"), then Manager ("mine": green ✓). Then the boxes slide apart and a
  pink `FraudCheck` box drops in at the front: "the chain is built from outside". Catchphrase.
- **Takeaway**: **Handle it, or hand it on.**

## L6: Building it in Java

- **Point**: an abstract base class `ExpenseHandler` holds the `next` link, a `linkTo` method that sets it (and
  returns it, so links can be chained), and a `final handle` method with the whole rule: if I can handle it, process
  it; else if there's a next handler, pass it on; else fail loudly. Each concrete handler supplies two small methods:
  `canHandle` and `process`. The client builds the chain and sends the request to its first link.
- **Analogy**: each desk has the same two questions on a card: "is this mine?" and "what do I do with it?".
- **Example**: `TeamLead`, `Manager`, `Director`; the 3,000 flight passes TeamLead and stops at Manager.
- **Code** [`CODE_HANDLER`, `CODE_APPROVERS`, `CODE_CLIENT`]:

```java
abstract class ExpenseHandler {
    private ExpenseHandler next;

    ExpenseHandler linkTo(ExpenseHandler next) {
        this.next = next;
        return next;
    }

    final void handle(Expense e) {
        if (canHandle(e)) {
            process(e);
        } else if (next != null) {
            next.handle(e);
        } else {
            throw new IllegalStateException("nobody can approve " + e);
        }
    }

    abstract boolean canHandle(Expense e);
    abstract void process(Expense e);
}
```

```java
class TeamLead extends ExpenseHandler {
    boolean canHandle(Expense e) { return e.amount() <= 1_000; }
    void process(Expense e) { /* the team lead signs */ }
}

class Manager extends ExpenseHandler {
    boolean canHandle(Expense e) { return e.amount() <= 5_000; }
    void process(Expense e) { /* the manager signs */ }
}

class Director extends ExpenseHandler {
    boolean canHandle(Expense e) { return e.amount() <= 25_000; }
    void process(Expense e) { /* the director signs */ }
}
```

```java
ExpenseHandler chain = new TeamLead();
chain.linkTo(new Manager())
     .linkTo(new Director());

chain.handle(new Expense("flight to Lisbon", 3_000));   // the manager signs
```

- **Visual**: `CODE_HANDLER` with the `next` field, `linkTo`, and the three branches of `handle` boxed in turn
  (handle = green, hand on = yellow, fail = coral). `CODE_APPROVERS` builds class by class in the approvers' colors.
  `CODE_CLIENT` on the left; on the right the chain assembles box by box as each `linkTo` line appears; the expense
  travels it (TeamLead: "no", Manager: "yes" ✓).
- **Note** (article): `handle` is `final` so no subclass can break the passing rule; that fixed skeleton with
  overridable steps is the Template Method pattern (`/blog/patterns/template-method-pattern/`).
- **Takeaway**: one base class owns the passing; each handler owns one rule.

## L7: Anatomy and design choices

- **Point**: (1) **Reordering and inserting** is configuration: the fraud check goes first, the travel desk second,
  and no other handler or the sender changes. (2) **The end of the chain**: a request nobody handles either throws
  or, worse, silently disappears. Put a link at the end that always answers (`Cfo`), or fail loudly. (3) **Stop or
  continue**: in the classic pattern the first handler that accepts stops the request; in the *pipeline* variant
  every link may do some work and pass it on (that's how middleware works). (4) **Debugging** long chains: you
  can't see the path in the code, so log each hop and keep chains short.
- **Analogy**: the support line adds a security check before the front desk, and a manager at the end who always
  calls back.
- **Example**: the rewired chain; a 40,000 expense falls off the end of the old chain.
- **Code** [`CODE_REWIRED`, `CODE_ENDS`]:

```java
ExpenseHandler chain = new FraudCheck();
chain.linkTo(new TravelDesk())
     .linkTo(new TeamLead())
     .linkTo(new Manager())
     .linkTo(new Director())
     .linkTo(new Cfo());          // the end of the chain always decides
```

```java
class FraudCheck extends ExpenseHandler {
    boolean canHandle(Expense e) { return looksSuspicious(e); }
    void process(Expense e) { /* send it to the fraud team, and stop */ }
}

class Cfo extends ExpenseHandler {
    boolean canHandle(Expense e) { return true; }   // catches everything that's left
    void process(Expense e) { /* approve or reject, but always answer */ }
}
```

- **Visual**: the chain row grows: FraudCheck slides in at the front, TravelDesk second, Cfo at the end (the old
  boxes don't change: "unchanged"). Then the old three-box chain with a 40,000 card that runs past Director and
  falls off the edge ("nobody handled it"), fixed by the purple Cfo catching it. Then two mini-rows: "stop at the
  first handler" (one ✓) vs "pipeline: every link works, then passes" (✓ ✓ ✓). Card: "debugging: log every hop,
  keep it short".
- **Takeaway**: the chain's shape is configuration; make sure its end always answers.

## L8: A realistic example: servlet filters (HTTP middleware)

- **Point**: every Java web request passes through a chain of **filters** before it reaches your servlet. Each
  filter gets the request and a `FilterChain`; it can **stop** the request (the auth filter answers 401 for a user
  who isn't logged in) or **hand it on** with `chain.doFilter`. A filter can also work **before and after** the rest
  of the chain (a timing filter). The filters are listed in configuration; the servlet never knows they exist.
  Spring Security, and the middleware of most web frameworks, work the same way.
- **Analogy**: security at a building: reception logs you in, a guard checks your badge, then you reach the office.
- **Example**: `TimingFilter` → `AuthFilter` → `ReportServlet`; one request with a session, one without.
- **Code** [`CODE_AUTH`, `CODE_TIMING`]:

```java
class AuthFilter implements Filter {
    public void doFilter(ServletRequest req, ServletResponse res, FilterChain chain)
            throws IOException, ServletException {
        if (!isLoggedIn(req)) {
            ((HttpServletResponse) res).sendError(401);   // handled: the chain stops here
            return;
        }
        chain.doFilter(req, res);                         // not mine: hand it on
    }
}
```

```java
class TimingFilter implements Filter {
    public void doFilter(ServletRequest req, ServletResponse res, FilterChain chain)
            throws IOException, ServletException {
        long start = System.nanoTime();
        chain.doFilter(req, res);                         // the rest of the chain runs here
        log.info("took " + (System.nanoTime() - start) + " ns");
    }
}
```

- **Visual**: a row TimingFilter → AuthFilter → ReportServlet. A yellow `GET /reports` packet without a session
  stops at AuthFilter and bounces back as `401`. Then `CODE_AUTH` with the two branches boxed. Then `CODE_TIMING`
  with `chain.doFilter` boxed: a second packet (with a session) goes all the way to the servlet and comes back
  through TimingFilter, which stamps "took 42 ms".
- **Takeaway**: middleware is a chain: each filter stops the request or hands it on.

## L9: Chain of Responsibility vs Decorator (and Command)

- **Point**: a decorator also wraps another object and forwards to it, so the two look alike in code. But a
  **decorator always forwards** and adds behaviour on the way; the wrapped object always runs (Java's
  `BufferedInputStream` around a `GZIPInputStream` around a `FileInputStream`). In a **chain, any link may stop**
  the request, and usually exactly one handles it. Middleware sits in between. Command is a different axis: Command
  turns a request into an object; Chain of Responsibility decides who handles it. They combine well: a command
  object can travel down a chain (link to `/blog/patterns/command-pattern/`).
- **Analogy**: layers of wrapping paper (always unwrapped, all the way to the gift) vs desks on a support line (the
  first one who can help, keeps it).
- **Example**: Java IO streams vs the expense chain.
- **Code** [`CODE_DECORATOR`]:

```java
InputStream in = new BufferedInputStream(
                     new GZIPInputStream(
                         new FileInputStream("report.gz")));
```

- **Visual**: left, three nested stream boxes; a `read()` arrow always goes all the way in (✓ ✓ ✓, "always
  forwards, adds behaviour"). Right, the expense chain; the request stops at Manager ("any link may stop"). Then a
  small "Command: the request as an object" chip riding into the chain. Catchphrase.
- **Takeaway**: **A decorator always passes it on. A chain decides who stops it.**

## L10: When to use it, when not, and recap

- **Point**: use it when several objects may handle a request and the sender shouldn't know which, when the set or
  order of handlers changes (by configuration, per customer, per department), or when you want each rule tested on
  its own. Skip it when there's always exactly one obvious receiver (just call it), when the rules are a simple
  lookup (a map from type to handler), or when a silent unhandled request would be dangerous and you can't add a
  final link. Watch for long chains that are hard to debug.
- **Analogy**: recap: the support line.
- **Example**: recap on the expense chain.
- **Code**: none.
- **Visual**: "use it when" checks vs "skip it when" muted card; recap column: if/else ladder ✗ → one handler
  interface → each link: handle it or hand it on → chain built outside → the end always answers. Final card with
  the catchphrase.
- **Takeaway**: **Handle it, or hand it on.**
