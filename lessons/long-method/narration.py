"""Voiceover script for the "Long Method" video.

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
NUMBERS = {"4": "four", "5": "five", "200": "two hundred", "40": "forty"}

NARRATION = {
    # ── Scene 1: Hook ────────────────────────────────────────────────
    "s1_a": "A bug report comes in. Overtime pay is wrong. "
            "You open the payroll code and find the method that prints a payslip.",
    "s1_b": "It's two hundred lines long. You scroll, and scroll, and scroll some more, "
            "looking for the one part about overtime. Somewhere between the tax rules and the printing, it's in there.",
    "s1_c": "It feels like a book with no chapters and no table of contents. "
            "To find one thing, you have to read everything.",
    "s1_d": "This code smell is called long method. "
            "In this lesson, we'll see what it looks like, why it hurts, how to spot it, "
            "and how to break it into pieces with good names.",

    # ── Scene 2: What it looks like ─────────────────────────────────
    "s2_a": "Here's a short version of that method. Print payslip takes an employee, and does everything itself.",
    "s2_b": "First it works out the gross pay, with overtime. Then the tax. Then the pension deduction, "
            "and the net pay. And finally, it prints the payslip.",
    "s2_c": "Notice the comments. Calculate gross pay. Calculate tax. Deductions. Print. "
            "They're chapter titles, scribbled in the margin.",
    "s2_d": "And notice the temporary variables. Gross, tax, pension, and net. "
            "Each one lives for the whole method, and every section can touch it. "
            "So before you change one line, you have to check every line below it.",
    "s2_e": "Martin Fowler calls this smell long method. A method that has grown to do too much. "
            "Here, one method has four jobs, and each job is marked by a comment instead of a name.",

    # ── Scene 3: Why it hurts ───────────────────────────────────────
    "s3_a": "So why does it hurt? First, it's hard to understand. "
            "To read the last line, you have to keep every variable in your head. "
            "Where was gross set? Was it changed since? Is tax already final?",
    "s3_b": "Second, it's hard to change. To fix the overtime rule, you first have to find it, "
            "and make sure nothing below depends on the old value.",
    "s3_c": "Third, you can't reuse any of it. HR wants net pay on a dashboard. "
            "There's no method to call, so somebody copies the lines.",
    "s3_d": "Now the tax rule lives in two places. And the next change to it will be made in only one of them.",
    "s3_e": "And it's hard to test. The only thing this method produces is printed text. "
            "To test the tax rule, you'd have to read it back from the console.",

    # ── Scene 4: How to spot it ─────────────────────────────────────
    "s4_a": "How do you spot a long method? Look for five signals.",
    "s4_b": "One. You have to scroll. If a method doesn't fit on your screen, "
            "you can't see what it does all at once.",
    "s4_c": "Two. Comment headers. A comment that announces a section is a method name waiting to happen.",
    "s4_d": "Three. Lots of temporary variables, that live from the top of the method to the bottom.",
    "s4_e": "Four. Deep nesting. When the code drifts to the right, in the shape of an arrow, "
            "each level is another thing to keep in your head.",
    "s4_f": "And five. It's hard to name. If an honest name needs the word and, "
            "like calculate and tax and print, the method is doing more than one thing.",
    "s4_g": "Notice that none of these signals is a line count. "
            "The real test is the distance between what a method does, and how it does it.",

    # ── Scene 5: Extract Method ─────────────────────────────────────
    "s5_a": "So what's the fix? The most important refactoring of all: extract method.",
    "s5_b": "Take one section, move it into its own method, and name that method after what it does, "
            "not how it does it. The comment calculate gross pay becomes a method called gross pay. "
            "The comment was trying to be a name all along.",
    "s5_c": "Do the same for the tax, the pension, and the printing.",
    "s5_d": "And look at print payslip now. Four lines. It reads like a table of contents. "
            "Gross pay, tax, pension, print.",
    "s5_e": "The details didn't disappear. They moved into small methods, each with one job. "
            "And the overtime bug now has an address. It lives in gross pay. "
            "You can read it, test it on its own, and fix it without touching the printing.",
    "s5_f": "That's the key idea. Name the intent. Small methods read like a table of contents.",

    # ── Scene 6: Temps ──────────────────────────────────────────────
    "s6_a": "There's one thing left that bothers us. Print lines takes four parameters. "
            "The temporary variables are still being passed around.",
    "s6_b": "Two refactorings help. Replace temp with query turns a variable into a method you call when you need it. "
            "The pension and the net pay become small queries.",
    "s6_c": "And introduce parameter object groups values that always travel together into one object. "
            "Like stapling four loose pages into a booklet. Here, that booklet is a payslip record.",
    "s6_d": "Now print payslip passes one payslip. "
            "And remember the dashboard? It doesn't copy anything anymore. It just asks the payslip for its net pay.",

    # ── Scene 7: Parking fee ────────────────────────────────────────
    "s7_a": "Here's a second example, from a parking garage. This method works out the fee when you drive out.",
    "s7_b": "The first few minutes are free. At night, there's a flat rate. "
            "Otherwise, you pay by the hour, and less if your ticket was validated.",
    "s7_c": "See how the code drifts to the right? Every condition is another level of nesting. "
            "And you have to work out what each condition means.",
    "s7_d": "The refactoring is called decompose conditional. "
            "Extract each condition into a method whose name says what it means. Is grace period. Is night. Hourly rate.",
    "s7_e": "Then return early with guard clauses, so the main path stays flat. "
            "Now the method reads almost like the sign at the garage entrance. "
            "Grace period, free. Night, flat rate. Otherwise, hours times the rate.",

    # ── Scene 8: Method Object ──────────────────────────────────────
    "s8_a": "Sometimes the local variables are so tangled that every extraction needs five parameters. "
            "Then there's a bigger move.",
    "s8_b": "Replace method with method object. Turn the whole method into its own class. "
            "The local variables become fields.",
    "s8_c": "Now every step can read and write those fields directly. "
            "So you can extract freely, with no parameters at all.",
    "s8_d": "The caller creates a payslip printer and calls print. "
            "When a chapter grows too big, it becomes its own book.",

    # ── Scene 9: Large Class ────────────────────────────────────────
    "s9_a": "Long method is often confused with its neighbor, large class. "
            "They sound alike, but they're about different things.",
    "s9_b": "A long method is one method that does too many steps. "
            "A large class is one class that holds too many responsibilities.",
    "s9_c": "They often show up together. After extracting methods, our payroll service may own payslips, "
            "tax rules, and printing, all at once.",
    "s9_d": "That's when the next refactoring is extract class, and that's the topic of the large class lesson. "
            "And remember, lots of small methods are not a smell by themselves.",

    # ── Scene 10: When it's acceptable ──────────────────────────────
    "s10_a": "So is every long method a problem? Not always.",
    "s10_b": "A straight sequence that reads clearly can stay long. "
             "This method registers web routes. Each line says exactly what it does. "
             "Splitting it would only scatter it.",
    "s10_c": "Like a phone book. It's long, but nobody gets lost in it.",
    "s10_d": "And performance is rarely a good excuse. Modern compilers inline small methods for you. "
             "If you think a call is too slow, measure it first. "
             "Most of the time, the cost is too small to see, and the readable version wins.",
    "s10_e": "So the real test isn't length. It's whether a reader needs comments to find their way.",

    # ── Scene 11: Recap ─────────────────────────────────────────────
    "s11_a": "Let's recap. A long method does too much. "
             "Spot it by scrolling, comment headers, piles of temporary variables, deep nesting, and names with and.",
    "s11_b": "Fix it with extract method first. Then replace temps with queries, introduce parameter objects, "
             "decompose conditionals, and, when it's tangled, use a method object.",
    "s11_c": "Give every section a name. Small methods read like a table of contents. Name the intent.",
}
