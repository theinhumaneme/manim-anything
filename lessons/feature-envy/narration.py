"""Voiceover script for the "Feature Envy" video.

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
NUMBERS = {"1": "one", "2": "two", "3": "three", "4": "four"}

NARRATION = {
    # ── Scene 1: Hook ────────────────────────────────────────────────
    "s1_a": "Here's a line of Java you've probably written, or at least reviewed. "
            "It starts at the order, gets its customer, then the address, and then the zip code.",
    "s1_b": "Follow the dots. We start at the order, hop to its customer, hop to the customer's address, "
            "and finally pull out the zip code. That's three hops away from where the code lives.",
    "s1_c": "Now ask a strange question. Whose code is this? It lives in a shipping service. "
            "But almost everything it touches belongs to somebody else.",
    "s1_d": "It's like cooking dinner by walking into your neighbor's kitchen, opening their fridge, "
            "and carrying the ingredients home, one at a time. This habit has a name: feature envy.",

    # ── Scene 2: What it looks like ─────────────────────────────────
    "s2_a": "Here's the whole shipping service. It has one field of its own, a base rate, "
            "and two methods: is remote, and cost.",
    "s2_b": "Let's count who each method talks to. Is remote asks the order for its customer, "
            "the customer for an address, and the address for a country and a zip code.",
    "s2_c": "And how many times does it use its own class? Zero. Not one field, not one method. "
            "Every bit of data it needs lives somewhere else.",
    "s2_d": "Cost is more mixed. It does use the base rate, and it calls is remote. "
            "But the loop in the middle asks each item for its weight and its quantity, "
            "and does math that only items care about.",
    "s2_e": "That's the smell. A method that is more interested in another class's data than in its own. "
            "Martin Fowler named it feature envy. The method wishes it lived somewhere else.",

    # ── Scene 3: Why it hurts ───────────────────────────────────────
    "s3_a": "So what's the harm? The code works. The trouble starts when the data changes.",
    "s3_b": "Feature envy rarely comes alone. The invoice printer formats the zip code. "
            "The tax service reads its first two digits. Each one knows exactly how an address is shaped.",
    "s3_c": "Now the shop goes international. Outside the US, there's no zip code, just a postal code. "
            "One change inside the address, and every envious method breaks.",
    "s3_d": "That's coupling. The address can't change its own insides without breaking classes "
            "that have nothing to do with addresses. And the rules get copied. "
            "Sooner or later, one copy misses an update, and you ship a bug.",
    "s3_e": "Repeat this across a codebase, and every small change turns into edits in many files. "
            "That has its own name, shotgun surgery, and it's the subject of the next lesson.",

    # ── Scene 4: How to spot it ─────────────────────────────────────
    "s4_a": "So how do you spot feature envy in a code review? Here are four quick tests.",
    "s4_b": "One. Count the references. If a method uses another object's getters "
            "more than its own fields, it's envious.",
    "s4_c": "Two. Look for getter chains. Dot get, dot get, dot get. "
            "Every hop means the method knows more about the structure than it should.",
    "s4_d": "Three. The method uses nothing from its own class. Your IDE might even suggest making it static. "
            "That's a strong hint it lives in the wrong place.",
    "s4_e": "Four. The same group of getters shows up in several places. "
            "That's one piece of logic, copied around, with no home.",
    "s4_f": "Test two has a famous rule behind it, the law of Demeter. A method should only talk to its friends. "
            "Its own object, its parameters, its fields, and the objects it creates. "
            "Not the friends of its friends.",

    # ── Scene 5: Tell, don't ask + Move Method ──────────────────────
    "s5_a": "So what's the fix? Back to the kitchen. Instead of raiding your neighbor's fridge, "
            "you ask your neighbor to cook. The work happens where the ingredients are.",
    "s5_b": "In code, that's the core principle. Put behavior next to the data it uses. "
            "Some people call it tell, don't ask. Don't ask an object for its data and decide for it. "
            "Tell it what you need.",
    "s5_c": "The refactoring is called move method. Is remote only uses the address's data, "
            "so we move it into the address class.",
    "s5_d": "Inside the address, the getters disappear. It simply reads its own country and zip fields, "
            "and is remote no longer needs a parameter.",
    "s5_e": "Back in the shipping service, the call site shrinks. We get the address, and simply ask: "
            "are you remote? What remote means now lives in exactly one place.",

    # ── Scene 6: Extract, then move ─────────────────────────────────
    "s6_a": "But cost is different. Only part of it is envious. It still needs the base rate, "
            "which belongs to the shipping service. So we can't move the whole method.",
    "s6_b": "The answer is two steps. Step one: extract method. "
            "We pull the envious loop out into its own method, called total weight.",
    "s6_c": "Now look at total weight. It uses nothing but the order's items. "
            "That's pure envy, so step two is the same move as before.",
    "s6_d": "We move it into the order, where it loops over its own items. "
            "And cost now reads cleanly. Base rate, plus the order's total weight, times the rate.",
    "s6_e": "Extract first, then move. When only part of a method envies another class, "
            "cut out that part, and send it home.",

    # ── Scene 7: Library late fee ───────────────────────────────────
    "s7_a": "Here's a second example, from a library system. "
            "A late fee calculator works out the fine for a book that comes back late.",
    "s7_b": "Look at what it touches. The loan's due date. The loan's book, the book's category, "
            "the category's daily fee, and the book's price. Its own class contributes nothing.",
    "s7_c": "So we move it. The fee becomes a method on the loan, called late fee, "
            "and it reads the loan's own due date directly.",
    "s7_d": "The chain through the book gets shorter too. The loan asks the book for its daily fee, "
            "and the book asks its own category. Each class only talks to its neighbor.",
    "s7_e": "The calculator has nothing left to do, so it disappears. "
            "Now any caller simply asks the loan for its late fee.",

    # ── Scene 8: Commonly confused ──────────────────────────────────
    "s8_a": "Two other smells look a lot like feature envy, and people mix them up all the time.",
    "s8_b": "The first is message chains. That's the long trail of dots itself. "
            "Even after our fix, cost still walks from the order, to the customer, to the address. "
            "The cure there is hide delegate. Give the order a method that hands over the shipping address.",
    "s8_c": "Feature envy asks which class a method belongs in. Message chains ask how far a caller has to travel. "
            "You often fix them together, but they're different problems.",
    "s8_d": "The second is inappropriate intimacy. Two classes keep reaching into each other's private details, "
            "in both directions. Envy is one method with a crush on another class. "
            "Intimacy is two classes that are far too close.",

    # ── Scene 9: When it's acceptable ───────────────────────────────
    "s9_a": "So, should every envious method move? No. "
            "Sometimes keeping behavior apart from the data is exactly the point.",
    "s9_b": "The strategy pattern puts pricing rules in separate objects, so you can swap them at run time. "
            "Those strategies read the order's data on purpose.",
    "s9_c": "The visitor pattern does the same, keeping operations outside a class hierarchy. "
            "And a mapper that turns an order into a data transfer object reads every getter. "
            "That's its whole job.",
    "s9_d": "Also, think about direction. Moving formatting code into your domain class "
            "would drag user interface concerns into it. If the separation is deliberate, "
            "the envy is by design.",

    # ── Scene 10: Recap ─────────────────────────────────────────────
    "s10_a": "Let's recap. Feature envy is a method more interested in another class's data than its own. "
             "Spot it by counting references, following getter chains, "
             "and noticing methods that ignore their own class.",
    "s10_b": "Fix it with move method. When only part of a method envies, extract method first, then move. "
             "Tell, don't ask.",
    "s10_c": "Don't raid the neighbor's fridge. Put behavior next to the data it uses.",
}
