"""Voiceover script for the "Strategy Pattern" video.

Each key is one narration clip. Scenes play their animations inside
`with self.voice("<key>") as v:` blocks, so each block lasts as long as
its clip. Edit text here, then re-run generate_voiceover.py (only changed
clips are re-synthesized).
"""

SPEAKER = "aiden"
LANGUAGE = "English"
INSTRUCT = (
    "A friendly, clear tech educator explaining a programming idea. "
    "Warm and curious, moderate pace, natural pauses between sentences. "
    "Enunciate every word clearly and fully; do not swallow or skip words."
)
# Extra spoken forms for verify_voiceover.py (ASR may write digits).
NUMBERS = {"25": "twenty five", "34": "thirty four", "40": "forty", "35": "thirty five", "30": "thirty",
           "8": "eight", "2": "two", "10": "ten"}

NARRATION = {
    # ── Scene 1: Hook ────────────────────────────────────────────────
    "s1_a": "You're at home, and you need to get to the airport. You open your navigation app, "
            "and ask it for a route.",
    "s1_b": "But which route? The fastest one takes the highway, with a toll. Twenty five minutes. "
            "If you avoid tolls, it's back roads, thirty four minutes. And if you're walking, it's a completely "
            "different path.",
    "s1_c": "Same question, from here to there. Three completely different algorithms. "
            "And the app doesn't decide which one is right. You do.",
    "s1_d": "So how do you write a navigator that can do all three, and more later, "
            "without turning into a mess? The answer has a name: the strategy pattern.",

    # ── Scene 2: The switch ─────────────────────────────────────────
    "s2_a": "The obvious first version is a mode. An enum with fastest, avoid tolls, and walking, "
            "passed into the route method.",
    "s2_b": "Inside, a switch picks the algorithm. Fastest calls the fastest route helper. "
            "Avoid tolls calls the no toll helper. Walking calls the walking helper.",
    "s2_c": "And each of those helpers is a real algorithm. Forty lines here, thirty five there, thirty more. "
            "All of them living inside the navigator.",
    "s2_d": "It works. And honestly, for a while, it's fine. "
            "But the navigator now knows every single way of planning a route.",

    # ── Scene 3: Why it breaks ──────────────────────────────────────
    "s3_a": "Then the product team asks for cycling. Simple, right? It's just one more way to plan a route. "
            "Let's count what we have to touch.",
    "s3_b": "A new value in the enum. A new case in the route switch. A new private helper. "
            "And the tests for the whole navigator.",
    "s3_c": "But that's not the only switch. The arrival time calculation switches on the mode too. "
            "Forget the new case there, and cycling throws an exception, at run time, in front of a user.",
    "s3_d": "And there's a deeper problem. You can't test the walking algorithm on its own, "
            "and nobody outside can add a new mode without editing the navigator itself.",
    "s3_e": "When the how lives inside the class, every new how is surgery on that class.",

    # ── Scene 4: The key insight ────────────────────────────────────
    "s4_a": "Think about a drill. The drill does one job. It turns. "
            "But you don't buy a new drill for wood, metal, and concrete.",
    "s4_b": "You swap the bit. Every bit fits the same chuck. You pick the right one for the job, "
            "and you change it from the outside, without opening the drill.",
    "s4_c": "That's the key insight. Pull each algorithm out into its own class, "
            "behind one shared interface. Here, it's called route strategy, with a single method: plan.",
    "s4_d": "Fastest becomes a class. Avoid tolls becomes a class. Walking becomes a class. "
            "Each one fits the same socket.",
    "s4_f": "Notice that the strategies don't know about each other, or about the navigator. "
            "Each one is a small, focused piece of code that does exactly one thing, "
            "and you can read it without scrolling past the other two.",
    "s4_e": "The navigator keeps the what: plan a route. The strategy supplies the how. "
            "Keep the what. Swap the how.",

    # ── Scene 5: Building it ────────────────────────────────────────
    "s5_a": "Now the navigator itself. It holds one field: some route strategy. It doesn't know which.",
    "s5_b": "It gets a strategy in its constructor, and a setter lets you replace it. "
            "And the route method shrinks to one line: ask the strategy to plan.",
    "s5_c": "The client is the one who chooses. Start with fastest, and you get the highway, twenty five minutes.",
    "s5_d": "Then the user taps avoid tolls. The client swaps the strategy, asks again, "
            "and gets the back roads, thirty four minutes. The navigator didn't change at all.",
    "s5_e": "Here's the whole structure. The client creates a strategy, and hands it to the navigator. "
            "The navigator only knows the interface. Each concrete strategy implements it.",
    "s5_f": "And when cycling arrives, it's one new class. No enum, no switches, "
            "and not a single line changed in the navigator. And each strategy can be tested on its own.",
    "s5_g": "Two design choices come up in practice. First, what does a strategy get to see? Here, just the two points. "
            "If it needs more, like live traffic, pass that in too, or give the strategy its own source.",
    "s5_h": "Second, set it once, or allow swapping? If users can change their minds, keep the setter. "
            "And since these strategies hold no state, one instance can be shared by every navigator in the app.",

    # ── Scene 6: Lambdas ────────────────────────────────────────────
    "s6_a": "Since Java eight, there's a shortcut. Route strategy has exactly one abstract method, "
            "so it's a functional interface.",
    "s6_b": "That means a strategy can simply be a lambda. A shortest path algorithm, in one line, "
            "with no class at all. Or a method reference, like planners, scenic. "
            "The navigator can't tell the difference. It still just calls plan.",
    "s6_c": "In fact, you use strategies every day. When you sort a list, the comparator is the strategy. "
            "Sort by total, and the cheapest order comes first.",
    "s6_d": "Swap the comparator, and the same sort method puts the newest orders first. "
            "The sorting algorithm stays. The rule for comparing is what you swap.",
    "s6_e": "Keep a full class when the strategy has its own state, several methods, "
            "or a name you want to see in your logs and settings.",

    # ── Scene 7: Payment ────────────────────────────────────────────
    "s7_a": "Here's a realistic example: paying at a checkout. The customer decides how to pay, "
            "with a card, or with a gift card.",
    "s7_b": "Each payment method is a strategy with one method, pay. And each one carries its own data. "
            "The card payment knows the card number. The gift card knows its balance.",
    "s7_c": "The checkout just calls pay, with the cart's total. It never asks which method it's holding.",
    "s7_d": "So where did the decision go? There's still one switch, but it lives at the edge, "
            "where the customer's choice comes in, and it runs once.",
    "s7_e": "That's a common misconception: the strategy pattern doesn't remove every conditional. "
            "It moves the choice to one place, so the rest of the code can stop asking.",

    # ── Scene 8: Strategy vs State ──────────────────────────────────
    "s8_a": "If you've seen the state pattern, this might look familiar. "
            "The class diagrams are identical. A context, an interface, and several implementations.",
    "s8_b": "The difference is who changes it. A strategy is chosen from outside, by the client. "
            "You pick avoid tolls, and it stays that way.",
    "s8_c": "A state is changed from inside. The vending machine moves from no coin, to has coin, "
            "to sold out, on its own, as things happen. And the states know about each other.",
    "s8_d": "Think of a GPS. You choose avoid tolls, and it stays that way. That's a strategy. "
            "A traffic light changes on its own, and you never get a say. That's state.",
    "s8_e": "Strategy is chosen. State is lived.",

    # ── Scene 9: When to use + recap ────────────────────────────────
    "s9_a": "So when should you use it? When there are several ways to do the same job, "
            "chosen by the user or by configuration. When the same switch on an algorithm type keeps appearing. "
            "Or when you want to test and add algorithms without touching the context.",
    "s9_b": "And when should you skip it? If you only have two tiny variants that never change, "
            "a plain if is fine. And for a one line algorithm, use a lambda, not a class hierarchy.",
    "s9_c": "Let's recap. A switch on the mode puts every algorithm inside the context. "
            "Instead, put each algorithm behind one interface. The client chooses it, "
            "and the context just delegates. New algorithms become new classes, or even lambdas, "
            "and the context never has to change.",
    "s9_d": "Keep the what. Swap the how.",
}
