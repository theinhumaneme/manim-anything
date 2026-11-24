"""Voiceover script for the "Chain of Responsibility Pattern" video.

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
# Extra spoken forms for verify_voiceover.py (ASR may write digits: "$3,000" -> "3 000").
NUMBERS = {"000": "thousand", "1000": "one thousand", "3000": "three thousand", "5000": "five thousand",
           "25000": "twenty five thousand", "40000": "forty thousand", "2000": "two thousand",
           "5": "five", "25": "twenty five", "40": "forty", "401": "four oh one", "42": "forty two",
           "4": "four"}

NARRATION = {
    # ── Scene 1: Hook ────────────────────────────────────────────────
    "s1_a": "You've just booked a flight to a conference in Lisbon. It cost three thousand, "
            "and now you need someone to approve the expense.",
    "s1_b": "But who? Your team lead can sign anything up to one thousand. "
            "Your manager, up to five thousand. The director, up to twenty five thousand.",
    "s1_c": "You shouldn't have to know any of that. You just want to press submit, "
            "and have the request find the right person on its own.",
    "s1_d": "That's exactly what the chain of responsibility pattern does. "
            "And its whole idea fits in five words: handle it, or hand it on.",

    # ── Scene 2: Support line ───────────────────────────────────────
    "s2_a": "You already know this pattern from calling customer support. "
            "You dial one number, and the front desk picks up.",
    "s2_b": "Your app crashes on login. The front desk can reset passwords, but not this. "
            "So they pass you on to a specialist.",
    "s2_c": "The specialist handles billing, but this is a real bug, so it goes one step further, to an engineer. "
            "And the engineer fixes it.",
    "s2_d": "Notice what you did. You dialed one number. You never chose who would answer.",
    "s2_e": "That gives us four words. The request is the thing that travels. "
            "Each handler deals with it, or passes it to its next handler. "
            "And the sender only knows the first one.",

    # ── Scene 3: The ladder ─────────────────────────────────────────
    "s3_a": "Back to expenses. The obvious first version is one method in an expense service, "
            "with a ladder of if and else.",
    "s3_b": "Up to one thousand? Call the team lead. Up to five thousand? The manager. "
            "Up to twenty five thousand? The director.",
    "s3_c": "And if it's bigger than that, throw an exception, because nobody can approve it.",
    "s3_d": "It's short, it's readable, and it works. For now.",

    # ── Scene 4: Why it breaks ──────────────────────────────────────
    "s4_a": "Then the rules start arriving. Finance wants a fraud check that runs before anyone signs. "
            "Trips under two thousand should go to the travel desk. "
            "And when the manager is on vacation, the director signs instead.",
    "s4_b": "Each rule is another rung on the same ladder, in the same method. "
            "And the order of the rungs matters. Move the fraud check down one line, "
            "and suspicious trips get approved.",
    "s4_c": "Look at what the sender knows now. Every approver, every limit, and the exact order to ask them in.",
    "s4_d": "And when another department wants a different order? You copy the whole ladder, "
            "and now two copies drift apart. None of these rules can be tested on its own, either.",
    "s4_e": "The problem isn't the if statements. The sender knows too much.",

    # ── Scene 5: Key insight ────────────────────────────────────────
    "s5_a": "Here's the key insight. Give every approver the same small job. "
            "Look at the request. Handle it, or hand it on to the next one.",
    "s5_b": "Each handler knows only its own rule, and one neighbor. "
            "And the sender knows only the first link in the chain.",
    "s5_c": "Watch the flight travel. The team lead looks at three thousand. Too big for me, so it goes on. "
            "The manager looks. That's mine. Signed, and the request stops there.",
    "s5_d": "And because the chain is built from the outside, you can change its shape. "
            "Put a fraud check at the front, and nobody else changes. "
            "Not the sender, and not the other handlers.",
    "s5_e": "Handle it, or hand it on.",

    # ── Scene 6: Building it ────────────────────────────────────────
    "s6_a": "Let's build it in Java. We start with an abstract class, expense handler. "
            "It holds one field: the next handler in the chain.",
    "s6_b": "A method called link to sets that field. It returns the handler you just linked, "
            "so you can chain the calls.",
    "s6_c": "Then the heart of the pattern, the handle method. If I can handle it, I process it. "
            "Otherwise, if there is a next handler, I pass it on. "
            "And if there's nobody left, fail loudly.",
    "s6_d": "Handle is final, so no subclass can break the passing rule. "
            "Each handler only fills in two small methods: can handle, and process.",
    "s6_e": "The team lead can handle anything up to one thousand. The manager, up to five thousand. "
            "The director, up to twenty five thousand. Each class is two lines, and knows nothing about the others.",
    "s6_f": "Now the client builds the chain. A team lead, linked to a manager, linked to a director.",
    "s6_g": "Then it sends the flight to the first link. The team lead says no, and passes it on. "
            "The manager says yes, and signs. The director never even sees it.",

    # ── Scene 7: Design choices ─────────────────────────────────────
    "s7_a": "Now the new rules are easy. The fraud check becomes a handler, and goes first. "
            "The travel desk goes second. The existing handlers don't change at all.",
    "s7_b": "The order of the chain is now configuration. "
            "A different department can build a different chain, from the same pieces.",
    "s7_c": "But watch the end of the chain. Send forty thousand down the old chain, "
            "and it runs past the director, and off the end.",
    "s7_d": "Our base class throws. But a careless version would simply do nothing, "
            "and the request would vanish without a trace. That's the classic pitfall: the request nobody handles.",
    "s7_e": "The fix is a last link that always answers. Here, the CFO catches everything that's left, "
            "and either approves it, or rejects it. But it always answers.",
    "s7_f": "Another design choice: does the request stop at the first handler? In the classic pattern, it does. "
            "In the pipeline variant, every link does a bit of work, and then passes it on. "
            "That's how web middleware works.",
    "s7_g": "And one warning. You can't see the path in the code any more. "
            "So log each hop, and keep your chains short.",

    # ── Scene 8: Servlet filters ────────────────────────────────────
    "s8_a": "You use this pattern every time a Java web app handles a request. "
            "Before the request reaches your servlet, it passes through a chain of filters.",
    "s8_b": "Here, a timing filter, then an auth filter, then the reports servlet. "
            "A request comes in from someone who isn't logged in.",
    "s8_c": "The auth filter stops it right there, and sends back an unauthorized error. The servlet never runs.",
    "s8_d": "In code, each filter gets the request, and the filter chain. "
            "If the user isn't logged in, it sends the error, and returns. That's handling it.",
    "s8_e": "Otherwise, it calls do filter on the chain. That's handing it on.",
    "s8_f": "A filter can even work on both sides. The timing filter notes the start time, "
            "lets the rest of the chain run, and then logs how long it took.",
    "s8_g": "And the servlet never knows that the filters exist. They're listed in configuration, "
            "and you can add or reorder them without touching it. Spring Security works the same way.",

    # ── Scene 9: vs Decorator ───────────────────────────────────────
    "s9_a": "Chain of responsibility is often confused with the decorator pattern. "
            "Both wrap another object, and forward calls to it.",
    "s9_b": "Here are Java's input streams. A buffered stream, around a zip stream, around a file stream. "
            "Every read goes all the way through. Each layer adds something, but it always forwards.",
    "s9_c": "In a chain, any link can stop the request. Usually, exactly one of them handles it, "
            "and the rest never see it.",
    "s9_d": "And the command pattern? That's a different question. Command turns a request into an object. "
            "Chain of responsibility decides who handles it. They work well together: "
            "a command object can travel down a chain.",
    "s9_e": "A decorator always passes it on. A chain decides who stops it.",

    # ── Scene 10: When + recap ──────────────────────────────────────
    "s10_a": "So when should you use it? When several objects might handle a request, "
             "and the sender shouldn't care which. When the set of handlers, or their order, "
             "changes by configuration. And when you want to test each rule on its own.",
    "s10_b": "And when should you skip it? If there's always exactly one obvious receiver, just call it. "
             "If the rules are a simple lookup, use a map. And if a lost request would be dangerous, "
             "make sure the chain always ends with a handler that answers.",
    "s10_c": "Let's recap. An if and else ladder makes the sender know every receiver. "
             "Instead, give every handler one job, and one neighbor. "
             "Build the chain from outside, and make sure its end always answers.",
    "s10_d": "Handle it, or hand it on.",
}
