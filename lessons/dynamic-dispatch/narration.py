"""Voiceover script for the "Dynamic Dispatch" video.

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
NUMBERS = {"4": "four", "10": "ten"}

NARRATION = {
    # ── Scene 1: Hook ────────────────────────────────────────────────
    "s1_a": "Here's a band. A guitar, a drum, and a piano. "
            "We want all of them to play, and in Java, that takes just a few lines.",
    "s1_b": "We loop over the band, and call play on each one. "
            "The guitar strums. The drum booms. The piano plinks.",
    "s1_c": "But look closely. There's only one call here. I dot play. "
            "The compiler turned that line into a single instruction. "
            "And yet, it ran three different methods.",
    "s1_d": "So who decides which play actually runs? And when? "
            "That decision has a name: dynamic dispatch.",

    # ── Scene 2: The label and the contents ─────────────────────────
    "s2_a": "Let's slow down and look at one line. Instrument i equals new guitar. "
            "This single line mentions two different types.",
    "s2_b": "Think of it as a shipping box. The label on the outside says instrument. "
            "But inside the box, there's a guitar.",
    "s2_c": "The type on the label is called the static type. It's the declared type of the variable, "
            "and it's all the compiler can see. The type of what's inside is the dynamic type. "
            "It only exists at run time, once the object has actually been created.",
    "s2_d": "When you write i dot play, the compiler checks the label. "
            "Does every instrument have a play method? Yes. So the code compiles.",
    "s2_e": "Now try i dot strum. Even if guitars can strum, it doesn't matter. "
            "The label says instrument, and instruments don't strum. That's a compile error.",
    "s2_f": "But when i dot play actually runs, nobody reads the label anymore. "
            "The runtime opens the box, finds a guitar, and runs the guitar's play method. "
            "The compiler reads the label. The runtime opens the box.",

    # ── Scene 3: The instanceof chain ───────────────────────────────
    "s3_a": "To see why this matters, imagine a language without it. "
            "How would you make the band play? You'd have to ask each object what it is.",
    "s3_b": "If it's a guitar, strum. If it's a drum, hit it. If it's a piano, press the keys. "
            "It's like a band leader who has to ask every musician what they play, before every single song.",
    "s3_c": "And it works. Until a violinist joins the band. Now the chain needs another branch.",
    "s3_d": "And this isn't the only place. Tuning, pricing, packing for the tour. "
            "Every method that asks, what are you, needs a new branch. "
            "Miss just one, and the violin silently does nothing.",
    "s3_e": "Everything the program knows about violins ends up scattered across every method.",

    # ── Scene 4: Tell, don't ask ────────────────────────────────────
    "s4_a": "So let's flip it around. Instead of asking the object what it is, "
            "we tell it what to do.",
    "s4_b": "Each class brings its own play method. The guitar's version strums. "
            "The drum's version booms. And the piano's version plinks.",
    "s4_c": "And perform shrinks to a single line: i dot play. "
            "The band leader just counts in, one, two, three, four, and every musician already knows their part.",
    "s4_d": "That's dynamic dispatch. The method that runs is chosen by the object's class, "
            "not by the variable's type.",

    # ── Scene 5: Method tables ──────────────────────────────────────
    "s5_a": "But how does the runtime open the box so quickly, millions of times a second? "
            "Let's look inside the Java virtual machine.",
    "s5_b": "When the compiler sees i dot play, it writes this instruction: invoke virtual, "
            "instrument dot play. Notice that it names the method from the label. "
            "It has no idea a guitar is coming.",
    "s5_c": "At run time, every class gets a method table, with one numbered slot "
            "for each method that can be overridden. For instrument, slot zero is tune, "
            "and slot one is play.",
    "s5_d": "A subclass starts with a copy of its parent's table. Guitar doesn't override tune, "
            "so slot zero still points to the instrument's code. But it does override play, "
            "so slot one now points to the guitar's play. The drum works the same way. "
            "And the piano overrides both.",
    "s5_e": "Every object also carries a hidden pointer to its class. So a call works like this. "
            "Follow the variable to the object. Follow the object's pointer to its class. "
            "Take slot one. And jump.",
    "s5_f": "Now run the whole band, and watch. The same slot, in three different tables, "
            "gives three different methods.",
    "s5_g": "So the work is split in two. The compiler picks the slot, from the label. "
            "The object picks the table, from its class.",

    # ── Scene 6: Old code calls new code ────────────────────────────
    "s6_a": "Here's why this matters so much in real code. A violin joins the band, "
            "so we write one new class.",
    "s6_b": "Now look at the loop from the very beginning. We didn't touch it. "
            "We didn't even recompile it. And yet, it plays the violin.",
    "s6_c": "You're on the other side of this all the time. "
            "Give the guitar a to string method, print it with system dot out dot print line, "
            "and out comes the word guitar.",
    "s6_d": "Print line calls string dot value of, which calls to string on your object. "
            "That code was written years before your guitar class existed. "
            "Dispatch finds your method anyway.",
    "s6_e": "Old code, calling new code. Frameworks, plugins and libraries are all built on this. "
            "You add a new type, and nobody else has to change.",

    # ── Scene 7: What is not dispatched ─────────────────────────────
    "s7_a": "Now, a classic trap. Not everything you reach through a variable is dispatched.",
    "s7_b": "Both classes declare a field called name, and a static method called family. "
            "We create a guitar, put an instrument label on it, and print both.",
    "s7_c": "You might expect guitar, and strings. Instead, you get instrument, and generic.",
    "s7_d": "Fields and static methods are picked by the compiler, straight off the label. "
            "The same goes for private methods, constructors, and calls through super. "
            "Only methods that can be overridden ever open the box.",
    "s7_e": "A field in a subclass doesn't override the parent's field. It hides it. "
            "If something should change from class to class, make it a method.",

    # ── Scene 8: Overloading vs overriding ──────────────────────────
    "s8_a": "One more trap, and it's the one that catches almost everyone: overloading.",
    "s8_b": "This tuner has two check methods with the same name. One takes any instrument. "
            "The other takes a guitar. We pass it a guitar. Which one runs?",
    "s8_c": "Generic check. Surprised? Choosing between overloads happens at compile time. "
            "The compiler reads the argument's label, sees instrument, and locks in that version.",
    "s8_d": "Overriding picks a method by the receiver, the object before the dot, at run time. "
            "Overloading picks by the arguments, at compile time. "
            "Java only dispatches dynamically on one thing: the receiver. That's called single dispatch.",
    "s8_e": "So how do we get the guitar check? We let the guitar call the tuner itself.",
    "s8_f": "First hop: i dot accept is dispatched on the instrument, so we land inside the guitar's accept. "
            "Second hop: inside the guitar, this is labeled guitar, so the compiler picks check guitar. "
            "Two hops, so it's called double dispatch. It's the trick behind the visitor pattern.",
    "s8_g": "The receiver is dynamic. The arguments are static.",

    # ── Scene 9: When to use + recap ────────────────────────────────
    "s9_a": "So when should you lean on dynamic dispatch? When new types keep arriving, "
            "and the operations stay the same. Like new instruments joining the band. "
            "Each new type is just one new class.",
    "s9_b": "Sometimes it's the other way around. The list of types stays fixed, and you keep adding operations, "
            "like insurance, shipping, or pricing. Then a sealed class with a switch can be clearer, "
            "because the compiler checks that you've covered every case.",
    "s9_c": "And a common worry: aren't these calls slow? Rarely. The just in time compiler watches "
            "which classes actually show up at each call. If it only ever sees guitars, "
            "it skips the table and calls the guitar's play directly.",
    "s9_d": "Let's put it all together. The label is the static type. It tells the compiler what you may call. "
            "The contents are the dynamic type. At run time, the object points to its class, "
            "the class's table gives the slot, and the slot gives the code.",
    "s9_e": "One line of code, many behaviors. "
            "The compiler reads the label. The runtime opens the box.",
}
