"""Voiceover script for the "Large Class" video.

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
NUMBERS = {"4": "four", "5": "five", "12": "twelve"}

NARRATION = {
    # ── Scene 1: Hook ────────────────────────────────────────────────
    "s1_a": "Meet Dave. Dave works at a small concert venue. "
            "He runs the box office, the mailing list, and the posters. "
            "And he's the only one who knows how the building works.",
    "s1_b": "So every question goes to Dave. Can I get a refund? Did the reminder email go out? "
            "Where's the fire exit? And when Dave goes on holiday, nothing moves.",
    "s1_c": "Most code bases have a Dave. A class that started small, and kept taking on jobs, "
            "until every change had to go through it. Nobody planned it. "
            "It just always seemed easier to add one more method to the class that already knew everything.",
    "s1_d": "This code smell is called large class. In this lesson, we'll see what it looks like, "
            "why it hurts, how to spot it, and how to give each job its own class.",

    # ── Scene 2: What it looks like ─────────────────────────────────
    "s2_a": "Here's the venue's app. The concert manager class. Eight fields and eight methods, "
            "with the bodies left out.",
    "s2_b": "Look at the field names. Venue name, venue address, venue capacity. "
            "Ticket price and tickets sold. Mail host and mail sender. And a poster template.",
    "s2_c": "The methods fall into the same groups. Selling, refunds, and revenue use the ticket fields. "
            "The reminders and the newsletter use the mail fields. The poster uses the template.",
    "s2_d": "It's Dave's desk, with four in-trays that never mix.",
    "s2_e": "Martin Fowler calls this smell large class. A class that's trying to do too much. "
            "You'll also hear it called a god class, because it knows everything and does everything.",

    # ── Scene 3: Why it hurts ───────────────────────────────────────
    "s3_a": "So why does it hurt? First, you can't hold it in your head. "
            "To change one thing, you scroll past everything else.",
    "s3_b": "Second, changes collide. One developer adds refunds. Another switches the mail provider. "
            "A third redesigns the poster. Three unrelated tasks, one file. Merge conflict.",
    "s3_c": "Third, it's hard to test. To check that a refund gives the money back, "
            "this test has to build the whole concert manager. Including a mail server and a poster template.",
    "s3_d": "None of that has anything to do with refunds. But the class needs it, so every test needs it. "
            "When a test needs a mail server to check some arithmetic, the class is too big.",
    "s3_e": "And you can't reuse any part on its own. Want the box office for a second venue? "
            "It comes with the posters attached.",

    # ── Scene 4: How to spot it ─────────────────────────────────────
    "s4_a": "How do you spot a large class? Look for five signals.",
    "s4_b": "One. Groups of fields. Fields that share a prefix, like venue, ticket, and mail, "
            "or that are always used together.",
    "s4_c": "Two. Methods that only use some of the fields. Draw a grid of which method uses which field, "
            "and you'll see islands.",
    "s4_d": "Three. A vague name. Manager, processor, helper. Or a description that needs the word and.",
    "s4_e": "Four. Many reasons to change. If ticket rules, email, and posters all edit the same class, "
            "that's divergent change, from the shotgun surgery lesson.",
    "s4_f": "And five. Heavy tests, with a long setup and lots of mocks.",
    "s4_g": "Here's the rule of thumb. Group the fields, and the class falls apart along the seams.",

    # ── Scene 5: Extract Class ──────────────────────────────────────
    "s5_a": "So what's the fix? It starts with a principle. "
            "The single responsibility principle says a class should have one reason to change.",
    "s5_b": "The main refactoring is extract class. Take a group of fields, and the methods that use them, "
            "and move them into a new class with a good name. "
            "The old class keeps a reference to the new one, and delegates to it.",
    "s5_c": "The venue fields become a venue record. A name, an address, and a capacity.",
    "s5_d": "The ticket fields and their methods become a box office. "
            "It sells tickets, knows when the show is sold out, and adds up the revenue.",
    "s5_e": "It's like Dave hiring a team. A box office clerk, a mail person, and a poster designer. "
            "One class, one job.",

    # ── Scene 6: What stays behind ──────────────────────────────────
    "s6_a": "What's left of the old class? A small coordinator. "
            "The concert holds a venue, a box office, and a mailer, and it delegates to them.",
    "s6_b": "Selling a ticket is now two lines. The box office sells, and the mailer sends a confirmation.",
    "s6_c": "But watch for leftovers. This revenue method stayed behind in the concert. "
            "It only reads the box office's numbers.",
    "s6_d": "That's feature envy. So move it home, into the box office, where the data lives. "
            "Extract the data, then move the behavior next to it.",

    # ── Scene 7: Extract Subclass ───────────────────────────────────
    "s7_a": "Here's another shape. Some fields are only used by some of the objects. "
            "Festivals have stages and camping spots. Ordinary concerts don't.",
    "s7_b": "So the class carries a flag, is festival, and checks it everywhere. "
            "For most concerts, those fields just sit there, empty.",
    "s7_c": "The refactoring is extract subclass. Move the festival fields and behavior into a festival class. "
            "The flag disappears, because the type itself tells you.",
    "s7_d": "Only use this when it's a true is-a relationship. "
            "Otherwise, prefer composition. The refused bequest lesson shows what goes wrong.",

    # ── Scene 8: Extract Interface ──────────────────────────────────
    "s8_a": "Sometimes you can't split the class yet. But different clients use different parts of it. "
            "The checkout page sells tickets. Reports read the revenue. Marketing sends newsletters.",
    "s8_b": "Extract interface gives each client a small interface with only the methods it needs. "
            "The checkout page depends on ticket sales, and nothing else.",
    "s8_c": "The class is still big. But each client now sees a small slice, "
            "and the interface marks exactly where the class can be split later.",

    # ── Scene 9: UserService ────────────────────────────────────────
    "s9_a": "Here's a second example, from almost every web app. The user service.",
    "s9_b": "It started with sign up and login. Then someone added avatar uploads, and image resizing. "
            "Then the newsletter. Then an export of personal data, for privacy requests.",
    "s9_c": "Each group has a different reason to change. Security, images, marketing, and privacy law. "
            "Different people ask for those changes.",
    "s9_d": "So split it along those lines. Authentication, an avatar store, a newsletter, and a personal data export. "
            "Name each group by its reason to change, and you've named the new classes.",

    # ── Scene 10: Confused ──────────────────────────────────────────
    "s10_a": "Large class is often confused with two neighbors.",
    "s10_b": "Long method is one method with too many steps. Large class is one class with too many jobs. "
             "They often show up together, and extracting methods can make a class even bigger. "
             "That's when extract class comes next.",
    "s10_c": "And divergent change is how a large class feels over time. "
             "One class, edited again and again, for many different reasons.",
    "s10_d": "So size is a symptom. Responsibilities are the cause. Count jobs, not lines.",

    # ── Scene 11: Acceptable ────────────────────────────────────────
    "s11_a": "Is every big class a problem? No.",
    "s11_b": "A data holder can have many fields, if they all describe one thing. "
             "A flight booking might have twelve fields, and still have one job.",
    "s11_c": "And a facade is wide on purpose. It gives a simple front door to a whole subsystem. "
             "But every method is a one-line delegation. Wide, but thin.",
    "s11_d": "Like a receptionist who points you to the right office. "
             "So the real question isn't how big it is. It's whether it changes for one reason.",

    # ── Scene 12: Recap ─────────────────────────────────────────────
    "s12_a": "Let's recap. A large class tries to do too much. "
             "Spot it by groups of fields, islands of methods, vague names, many reasons to change, and heavy tests.",
    "s12_b": "Fix it with extract class, then move the behavior next to its data. "
             "Use extract subclass for fields only some objects need, and extract interface to separate the clients.",
    "s12_c": "Don't make every question go to Dave. Split by reason to change. One class, one job.",
}
