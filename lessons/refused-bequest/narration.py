"""Voiceover script for the "Refused Bequest" video.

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
NUMBERS = {"4": "four", "5": "five", "16": "sixteen", "20": "twenty"}

NARRATION = {
    # ── Scene 1: Hook ────────────────────────────────────────────────
    "s1_a": "Your aunt leaves you her sailboat. It's a lovely boat. "
            "There's just one problem. You get seasick.",
    "s1_b": "So you don't sell it. You tape a note to the side. Do not sail. "
            "But everyone who reads the will still expects a sailor.",
    "s1_c": "Code does this too. An electric car inherits from car, and with it, a method to refuel. "
            "It can't refuel. So it refuses. But the type still promises that every car can be refueled.",
    "s1_d": "This code smell is called refused bequest. A bequest is what you inherit in a will. "
            "In this lesson, we'll see what it looks like, why it hurts, how to spot it, and how to fix the family tree.",

    # ── Scene 2: What it looks like ─────────────────────────────────
    "s2_a": "Here's a car sharing app. The car class can drive, refuel, and change its oil, "
            "and it keeps track of the fuel level.",
    "s2_b": "Then the company buys electric cars. An electric car is a car, right? So it extends car.",
    "s2_c": "But it has no fuel tank. So refuel throws an unsupported operation exception. That's a loud refusal.",
    "s2_d": "Change oil is overridden with an empty body. That's a quiet refusal. "
            "And the fuel level field is still there, always zero.",
    "s2_e": "Martin Fowler calls this smell refused bequest. "
            "A subclass that uses only some of what it inherits, and refuses the rest.",

    # ── Scene 3: Why it hurts ───────────────────────────────────────
    "s3_a": "So why does it hurt? Look at the nightly service job. "
            "It goes through the whole fleet, refuels every car, and changes the oil.",
    "s3_b": "It compiles. It even works, until the first electric car rolls in. "
            "Then it crashes, at runtime, in the middle of the night. "
            "The compiler couldn't warn you, because the type said every car can refuel.",
    "s3_c": "The empty override is even sneakier. It doesn't crash. It just does nothing. "
            "And the service log says the oil was changed.",
    "s3_d": "So the callers start defending themselves. "
            "If this car isn't an electric car, then refuel it.",
    "s3_e": "Now the job knows about every subclass. "
            "Add a hydrogen car next year, and you have to find every one of these checks.",

    # ── Scene 4: Liskov ─────────────────────────────────────────────
    "s4_a": "There's a principle behind this. The Liskov substitution principle. "
            "Anywhere the program expects a parent, a child must work, with no surprises.",
    "s4_b": "In other words, a subclass must keep every promise its parent makes.",
    "s4_c": "Here's the classic puzzle. Is a square a rectangle? In geometry, yes. "
            "So square extends rectangle, and setting the width also sets the height.",
    "s4_d": "Now this method stretches a rectangle. Width five, height four. The area should be twenty.",
    "s4_e": "Pass in a square, and setting the height drags the width along with it. The area is sixteen. "
            "The square refused the rectangle's promise, that width and height change independently.",
    "s4_f": "So in geometry, a square is a rectangle. In behavior, it isn't.",

    # ── Scene 5: How to spot it ─────────────────────────────────────
    "s5_a": "How do you spot a refused bequest? Look for five signals.",
    "s5_b": "One. Overrides that throw an unsupported operation exception.",
    "s5_c": "Two. Empty overrides, or ones that return a dummy value.",
    "s5_d": "Three. Inherited fields that are never used, or always stay at their default.",
    "s5_e": "Four. Instance of checks in the code that uses the class, treating one subclass differently.",
    "s5_f": "The fifth signal. The is-a only works by name. You inherited to reuse some code, "
            "not because the child really is a kind of parent.",
    "s5_g": "A note that says, don't use this, is the smell, written down. "
            "Just like the note on the sailboat.",

    # ── Scene 6: Push down / extract superclass ─────────────────────
    "s6_a": "So what's the fix? Start with the key idea. Inheritance is a promise to every caller. "
            "It's not a way to copy code. Inherit a promise, not just code.",
    "s6_b": "If the is-a is real, but the parent promises too much, reshape the family tree. "
            "Push down method and push down field move refuel, change oil, and the fuel level, "
            "into a new class, fuel car.",
    "s6_c": "That's extract superclass. Car keeps only what every car truly shares. Driving.",
    "s6_d": "And the electric car gets its own method, charge. "
            "Now it has nothing to refuse. The sailboat went to the cousin who sails. "
            "And every class in the tree keeps every promise it makes.",

    # ── Scene 7: Extract interface ──────────────────────────────────
    "s7_a": "But what about the nightly job? It doesn't really care what kind of car it has. "
            "It needs something that can be serviced.",
    "s7_b": "So extract an interface. Serviceable, with one method, service.",
    "s7_c": "Each car services itself its own way. A fuel car refuels and changes the oil. "
            "An electric car charges. No refusals, and no instance of checks.",
    "s7_d": "And when the hydrogen car arrives, the job doesn't change at all. "
            "Depend on the capability, not on the family tree.",

    # ── Scene 8: Stack / Vector ─────────────────────────────────────
    "s8_a": "Here's a real example, from Java itself. The stack class extends vector.",
    "s8_b": "A stack should only push, pop, and peek. Last in, first out. "
            "But because it extends vector, it also inherits every list operation.",
    "s8_c": "So you can insert a page at the bottom, or remove one from the middle. "
            "It's not a stack anymore. It accepted rules it should have refused.",
    "s8_d": "Here, the is-a is false. A stack is not a kind of vector. "
            "So the main fix is replace inheritance with delegation.",
    "s8_e": "Hold the other object in a field, and expose only what you mean. "
            "This history class keeps a deque inside, and offers push, pop, and peek. Nothing else. "
            "If the is-a is false, use has-a. "
            "In fact, the Java documentation itself now recommends a deque instead of the old stack class.",

    # ── Scene 9: Confused ───────────────────────────────────────────
    "s9_a": "Not every refusal is equally bad. Fowler separates two strengths.",
    "s9_b": "A subclass that simply never calls a protected helper it inherited is refusing some implementation. "
            "That's mild, and often fine.",
    "s9_c": "A subclass that breaks the parent's public promise, by throwing or doing nothing, "
            "is refusing the interface. Callers can't trust the type anymore. That's the real smell.",
    "s9_d": "You'll see a related shape in the template method pattern. "
            "When subclasses fight the base class's skeleton with empty or throwing steps, "
            "the skeleton is wrong for them.",

    # ── Scene 10: Acceptable ────────────────────────────────────────
    "s10_a": "So when is a little refusal acceptable?",
    "s10_b": "An inherited method that a subclass just doesn't need, that does no harm, "
             "and that no caller relies on, is fine. Like an old armchair in an inherited house. "
             "Nobody sits in it, and nobody trips over it.",
    "s10_c": "Optional hooks are fine too, when the base class documents them as optional, "
             "with an empty default that subclasses may fill in.",
    "s10_d": "And Java's unmodifiable lists throw when you add to them. "
             "The list contract says so up front. It's a deliberate trade-off, but it can still surprise a caller.",
    "s10_e": "So the test is simple. Can every caller trust the parent's promise?",

    # ── Scene 11: Recap ─────────────────────────────────────────────
    "s11_a": "Let's recap. A refused bequest is a subclass that doesn't want what it inherits. "
             "It throws, it does nothing, or it carries fields it never uses. "
             "That breaks the Liskov substitution principle.",
    "s11_b": "If the is-a is real, push down what doesn't belong, extract a superclass, "
             "and let callers depend on an interface. If the is-a is false, replace inheritance with delegation.",
    "s11_c": "If you'd refuse it, don't inherit it. Inherit a promise, not just code.",
}
