"""Voiceover script for the "Shotgun Surgery" video.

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
NUMBERS = {"1": "one", "2": "two", "3": "three", "4": "four", "5": "five"}

NARRATION = {
    # ── Scene 1: Hook ────────────────────────────────────────────────
    "s1_a": "The product manager has a small request. Customers love the gold membership. "
            "Let's add a platinum tier. One sentence. How hard can it be?",
    "s1_b": "You open the price calculator, and add a case. Then the shipping service. "
            "Then the loyalty points. Then the invoice printer. And then the list of tier names.",
    "s1_c": "One pull of the trigger, and small holes everywhere. "
            "That's why this code smell is called shotgun surgery.",
    "s1_d": "In this lesson, we'll see what it looks like, why it hurts, how to spot it, "
            "and how to give each piece of knowledge a single home.",

    # ── Scene 2: What it looks like ─────────────────────────────────
    "s2_a": "Here's how the code got that way. Four classes, each with one small line about gold customers.",
    "s2_b": "Gold customers get a tenth off the price. Gold customers ship for free. "
            "Gold customers earn triple points. And gold customers get a badge on their invoice.",
    "s2_c": "Each line is tiny and harmless. But together, they're one piece of knowledge, "
            "what a gold customer gets, copied into four places. "
            "Like a family recipe copied onto cards in four different kitchens.",
    "s2_d": "Martin Fowler describes it like this. Every time you make a change, "
            "you have to make a lot of little edits to a lot of different classes.",
    "s2_e": "If you watched the state pattern lesson, you've seen this shape before. "
            "Adding maintenance mode meant a new case in every single method. "
            "Same smell, just inside one class.",

    # ── Scene 3: Why it hurts ───────────────────────────────────────
    "s3_a": "So let's add platinum. The price calculator gets a new line. "
            "The loyalty service gets a new branch. The invoice printer gets a new badge.",
    "s3_b": "But we forgot the shipping service. Nothing fails to compile. No test goes red. "
            "Platinum customers, your very best customers, quietly pay for shipping.",
    "s3_c": "That's the real danger. It isn't the edits you make. It's the one you forget.",
    "s3_d": "And even when you remember everything, every change is slow. "
            "You find, edit, review, and test four files. Merge conflicts pile up. "
            "And worst of all, the rule lives nowhere. Nobody can open one file and read what platinum gets.",

    # ── Scene 4: How to spot it ─────────────────────────────────────
    "s4_a": "How do you spot shotgun surgery before it bites? Look for four signals.",
    "s4_b": "One. Search for the same literal, or the same condition. "
            "If a search for gold lights up files all over the project, that's a trail.",
    "s4_c": "Two. Check your version history. If the same group of files changes together, "
            "commit after commit, they share a secret.",
    "s4_d": "Three. Parallel conditionals. The same switch, on the same type code, in several classes.",
    "s4_e": "And four. Checklists. A wiki page or a comment that says, "
            "when you add a tier, remember to also update these five places. "
            "That checklist is the smell, written down.",
    "s4_f": "Put the signals together, and you get a simple rule of thumb. "
            "If files always change together, the knowledge they share wants to live together.",

    # ── Scene 5: Single owner ───────────────────────────────────────
    "s5_a": "So what's the fix? The opposite of scattering. Consolidate. "
            "Give the knowledge a single owner. One master recipe card, that every kitchen reads from.",
    "s5_b": "Here, the owner is a tier enum. We use move field to bring each number into it. "
            "The discount, the free shipping flag, the points multiplier, and the badge.",
    "s5_c": "And we use move method to bring the behavior with the data. "
            "The tier knows how to price, how many points to award, and which badge to show.",
    "s5_d": "Now the four callers shrink to one-liners. None of them knows what gold means anymore. "
            "They just ask their tier.",
    "s5_e": "This is the reverse of the move we made in the feature envy lesson. "
            "There, one method moved to its data. Here, many copies of a rule move into one place.",

    # ── Scene 6: One change, one place ──────────────────────────────
    "s6_a": "Now the product manager comes back. Add platinum. "
            "This time, it's one line, in one file.",
    "s6_b": "The callers don't change at all. And because the tier is an enum, "
            "the compiler checks every use. There's no fourth file to forget.",
    "s6_c": "One warning, though. Moving the data isn't enough. If callers keep asking the tier for numbers, "
            "and doing the math themselves, that's feature envy, and the scattering creeps back.",
    "s6_d": "Keep the behavior with its owner. Moving envious methods home is exactly "
            "how you prevent shotgun surgery in the first place. One change, one place.",

    # ── Scene 7: Inline Class ───────────────────────────────────────
    "s7_a": "Sometimes the scattered pieces are already classes. Just tiny ones. "
            "A tier discount class, a tier shipping class, and a tier points class.",
    "s7_b": "They look tidy. But every new tier still means editing all three. "
            "They always change together.",
    "s7_c": "The refactoring here is inline class. We fold the tiny classes into one owner. "
            "Like three drawers that each hold one spoon. Put the spoons in one drawer.",
    "s7_d": "After inlining, the tier enum owns pricing, shipping, and points. "
            "And a new tier is, once again, a single line.",

    # ── Scene 8: Date format ────────────────────────────────────────
    "s8_a": "Here's an everyday example. The order page shows a date, day, month, year. "
            "So does the invoice. So does the reminder email. Each one builds the same formatter.",
    "s8_b": "Then the company switches to international dates. Year first. "
            "And you go hunting for every copy of that pattern.",
    "s8_c": "Same fix. Extract the formatting into a method, and move it to one owner, a small dates class. "
            "Every page just calls dates dot display.",
    "s8_d": "Notice that a shared constant alone wouldn't be enough. The formatting itself is behavior, "
            "and behavior needs a home too. Now the switch to international dates is one edit.",

    # ── Scene 9: Divergent change ───────────────────────────────────
    "s9_a": "Shotgun surgery has a famous mirror image, called divergent change.",
    "s9_b": "With shotgun surgery, one change hits many classes. "
            "Adding platinum touched four of them.",
    "s9_c": "With divergent change, one class gets hit by many different changes. "
            "This customer class changes when tax rules change, when the email templates change, "
            "and when the database schema changes.",
    "s9_d": "So the fixes point in opposite directions. For shotgun surgery, you consolidate, "
            "with move method, move field, and inline class. For divergent change, you split, with extract class.",
    "s9_e": "Both are aiming for the same thing. Things that change together belong together. "
            "That's the heart of the single responsibility principle: one reason to change.",

    # ── Scene 10: When it's acceptable ──────────────────────────────
    "s10_a": "Is every multi-file change a smell? No. Some spread is the price of a good structure.",
    "s10_b": "Add a phone number to a customer, and it travels through the layers. "
             "The database, the domain, the API, and the form. That's one edit per layer, by design.",
    "s10_c": "Across team or service boundaries, a little duplication can be cheaper than a shared dependency.",
    "s10_d": "And don't consolidate on the first repeat. Ask whether the copies are really the same knowledge, "
             "or just code that happens to look alike.",
    "s10_e": "So the real test isn't how many files you touch. "
             "It's whether you're editing one rule that was copied, or several genuinely different things.",

    # ── Scene 11: Recap ─────────────────────────────────────────────
    "s11_a": "Let's recap. Shotgun surgery is when one change forces many small edits across many classes. "
             "Spot it with searches, version history, parallel conditionals, and checklists.",
    "s11_b": "Fix it by giving the knowledge a single owner, with move method, move field, and inline class. "
             "And remember its mirror image, divergent change, which you fix by splitting.",
    "s11_c": "Things that change together belong together. One change, one place.",
}
