"""Voiceover script for the "Template Method Pattern" video.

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
NUMBERS = {"41": "forty one", "43": "forty three", "5": "five", "4": "four"}

NARRATION = {
    # ── Scene 1: Hook ────────────────────────────────────────────────
    "s1_a": "Your app exports the monthly sales report in two formats: a spreadsheet file, and a PDF.",
    "s1_b": "Same report, same month. But the spreadsheet says forty one orders, and the PDF says forty three. "
            "Which one is right?",
    "s1_c": "Look at the steps. Both exporters load the rows, write a header, write every row, and save. "
            "But only one of them drops the cancelled orders. Someone fixed a bug, in one place.",
    "s1_d": "The same steps, written twice, drift apart. The fix has a name: the template method pattern. "
            "Fix the skeleton. Fill in the steps.",

    # ── Scene 2: The fill-in form ───────────────────────────────────
    "s2_a": "Think of an application form. The office prints the sections, in a fixed order. "
            "Your name. Your address. Your details. And a signature at the end.",
    "s2_b": "You don't choose the order, and you can't skip the signature. You only fill in the blanks.",
    "s2_c": "Some boxes are optional, like: anything else you'd like to add? Leave it empty, and that's fine.",
    "s2_d": "Two people fill in the same form, and get two different results. But the shape is always the same.",
    "s2_e": "That gives us three words. The template method is the fixed sequence. "
            "The steps are the blanks each variant must fill in. And hooks are optional steps, with a default.",

    # ── Scene 3: Naive ──────────────────────────────────────────────
    "s3_a": "Back to the exporters. The obvious first version is one class per format, "
            "each with its own complete export method.",
    "s3_b": "Both load the rows. Both write a header, then every row, then save the file. "
            "The same steps, in the same order.",
    "s3_c": "But look closely. Last month, someone added a line to the spreadsheet exporter, "
            "to drop cancelled orders. The PDF exporter never got it.",
    "s3_d": "It's easy to write, and each class reads nicely from top to bottom. But it's one algorithm, written twice.",

    # ── Scene 4: Why it breaks ──────────────────────────────────────
    "s4_a": "Now the product team wants Excel, and JSON. Two more copies of the same algorithm.",
    "s4_b": "Every copy holds its own version of the order. One forgets a step. Another swaps two of them.",
    "s4_c": "And every fix has to be applied to every copy. Nothing makes sure that every format "
            "runs the same steps, in the same order.",
    "s4_d": "The order is duplicated, so it drifts.",

    # ── Scene 5: Key insight ────────────────────────────────────────
    "s5_a": "Here's the key insight. The order of the steps is the thing to share. "
            "So move it into one method, in an abstract base class.",
    "s5_b": "The steps that are the same for everyone, like loading the rows and dropping cancelled orders, "
            "are written once, right there.",
    "s5_c": "The steps that differ become blanks: abstract methods. Write the header. Write a row. Save the file.",
    "s5_d": "Each format is a subclass that fills in the blanks. The spreadsheet fills them one way. The PDF, another.",
    "s5_e": "And notice who calls whom. The base class runs the show, and calls the subclass when it's time. "
            "The subclass never calls the base class's algorithm. "
            "That's the Hollywood principle: don't call us, we'll call you.",
    "s5_f": "Fix the skeleton. Fill in the steps.",

    # ── Scene 6: Building it ────────────────────────────────────────
    "s6_a": "In Java, the base class is report exporter. Its export method is the template method. "
            "It's public, and it's final, so no subclass can change the order.",
    "s6_b": "It loads the rows and drops the cancelled orders itself. Then it calls write header, "
            "write row for every row, and save. Those three are abstract.",
    "s6_c": "And there are two hooks. Wants totals returns false by default. "
            "And write totals does nothing by default. A subclass may override them, but doesn't have to.",
    "s6_d": "The spreadsheet exporter fills in the three steps. That's all it has to write.",
    "s6_e": "The PDF exporter fills in the same three, and also turns on the totals hook.",
    "s6_f": "The client just calls export. Watch the skeleton run. Load, drop cancelled, header, rows, totals if wanted, save. "
            "And now both files say forty one.",
    "s6_g": "The cancelled orders rule now lives in exactly one place. Fix it there, "
            "and every format gets the fix, including the formats nobody has written yet.",

    # ── Scene 7: Anatomy ────────────────────────────────────────────
    "s7_a": "So there are three kinds of method. The template method is final, and fixes the order.",
    "s7_b": "Abstract steps must be filled in. The compiler won't let a subclass forget one.",
    "s7_c": "And hooks have a default, and may be overridden. "
            "All the steps are protected, because they're meant for subclasses, not for callers.",
    "s7_d": "The base class decides when. The subclass only supplies what. "
            "Don't call us, we'll call you. And keep the number of steps and hooks small.",

    # ── Scene 8: AbstractList ───────────────────────────────────────
    "s8_a": "You already use this pattern. Java's abstract list is full of template methods.",
    "s8_b": "Here's a list of the numbers from one to five. You write just two methods: get, and size.",
    "s8_c": "And you inherit dozens. Contains, index of, iteration, equals, to string, sub list. "
            "Each one is a template method that calls your get and size.",
    "s8_d": "Ask it whether it contains three, and abstract list calls your get, again and again, until it finds it. "
            "You wrote the steps. You inherited the algorithm.",
    "s8_e": "Servlets work the same way. The servlet's service method is the template, "
            "and it calls your do get, or your do post, when a request arrives.",

    # ── Scene 9: Pitfalls ───────────────────────────────────────────
    "s9_a": "But inheritance couples tightly. Change the skeleton in the base class, "
            "and every subclass can break. That's the fragile base class problem.",
    "s9_b": "And sometimes a subclass doesn't fit the skeleton. A JSON exporter needs commas between the rows.",
    "s9_c": "The skeleton has no step for that. So it writes a comma after every row, "
            "and then cuts the last one off when it saves. It's fighting the skeleton.",
    "s9_d": "Other subclasses override steps with empty bodies, or throw an exception that says: not supported. "
            "A subclass that refuses what it inherits is a code smell called refused bequest.",
    "s9_e": "The fix is to change the skeleton. Add a better step, like a separator hook, "
            "split the algorithm, or switch to composition. If subclasses fight the skeleton, the skeleton is wrong.",

    # ── Scene 10: vs Strategy ───────────────────────────────────────
    "s10_a": "Template method is often compared with the strategy pattern. "
             "Both let you vary part of an algorithm.",
    "s10_b": "Template method uses inheritance. Each subclass writes its own version of the steps. "
             "You pick the behavior when you pick the class, and it can't change later.",
    "s10_c": "Strategy uses composition. The varying part is an object you pass in. "
             "You can swap it at run time, and mix and match.",
    "s10_d": "Here's the same exporter, with a strategy. It holds a report format object, and calls it for each step.",
    "s10_e": "A good rule of thumb. If the steps need the object's own state, and never change at run time, "
             "template method is simple, and fine. If they vary on their own, or need swapping, prefer composition.",
    "s10_f": "Template method inherits the steps. Strategy plugs them in.",

    # ── Scene 11: When + recap ──────────────────────────────────────
    "s11_a": "So when should you use it? When several classes run the same steps in the same order, "
             "and differ in only a few of them. When you must guarantee the order, and a step that always runs. "
             "Or when you're writing a base class for others to extend.",
    "s11_b": "And when should you skip it? When the variants differ in more than a few steps. "
             "When the behavior should be swapped at run time: that's a strategy. "
             "And when subclasses start fighting the skeleton.",
    "s11_c": "Let's recap. Duplicated algorithms drift apart. Instead, put the order in one final template method. "
             "Turn the parts that differ into abstract steps and hooks. Subclasses fill them in, "
             "and the base class calls them.",
    "s11_d": "Fix the skeleton. Fill in the steps.",
}
