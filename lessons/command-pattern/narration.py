"""Voiceover script for the "Command Pattern" video.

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
# Extra spoken forms for verify_voiceover.py (ASR may write "Ctrl+Z" or digits).
NUMBERS = {"ctrl": "control", "4": "four"}

NARRATION = {
    # ── Scene 1: Hook ────────────────────────────────────────────────
    "s1_a": "Open any text editor. Type hello. Make it bold. Then type world.",
    "s1_b": "Now press control Z. World disappears. Press it again, and the bold is gone. "
            "Once more, and you're back to an empty page.",
    "s1_c": "Here's the puzzle. A method call is gone the moment it returns. "
            "So what exactly is the editor undoing? It must have kept each action as something it can hold on to.",
    "s1_d": "That something has a name: the command pattern. "
            "And its whole idea is one sentence: turn the call into an object.",

    # ── Scene 2: The to-do card ─────────────────────────────────────
    "s2_a": "Think of a to-do card. Instead of doing a task on the spot, you write it down. "
            "On the front: insert hello, at the start.",
    "s2_b": "And on the back, how to take it back: delete those five letters again.",
    "s2_c": "Now the task is a thing. The card can wait in a tray until someone is free. "
            "It can be filed, so you know what happened. Whoever picks it up can do it, "
            "without knowing why. And you can clip several cards together into one bigger job.",
    "s2_d": "A request that's written down can be stored, passed on, and reversed.",

    # ── Scene 3: Naive ──────────────────────────────────────────────
    "s3_a": "Back to the editor. The obvious first version wires every entry point straight to the document.",
    "s3_b": "The bold button calls bold on the document. The bold menu item does exactly the same. "
            "And so does the keyboard shortcut, control B.",
    "s3_c": "Then you get to control Z. Undo... what? Nothing was written down. "
            "Each call happened, and was forgotten.",
    "s3_d": "And to be fair, it works. For a small app, it's fine. "
            "But notice that the same call already lives in three places.",

    # ── Scene 4: Why it breaks ──────────────────────────────────────
    "s4_a": "Look at what undo actually needs. To undo bold, you must know how that text looked before. "
            "But the click handler has already returned, and that knowledge is gone.",
    "s4_b": "And undo isn't the only request. Redo. Repeat the last action. Record a macro. "
            "Run something later. Every one of them needs the action as data, not as a call that already happened.",
    "s4_c": "Meanwhile, every new feature has to be added to the button, the menu, and the shortcut. Three copies. "
            "The entry points are welded to the document.",
    "s4_d": "A call you didn't keep is a call you can't undo.",

    # ── Scene 5: Key insight ────────────────────────────────────────
    "s5_a": "Here's the key insight. Wrap each request in an object, behind one tiny interface, "
            "with two methods. Execute does it. Undo takes it back.",
    "s5_b": "That gives us four roles. The receiver is the object that does the real work: the document.",
    "s5_c": "The command holds the receiver, and the arguments. Everything needed to run the request later.",
    "s5_d": "The invoker is whatever triggers it: a button, a menu item, a shortcut. "
            "It only knows some command, and calls execute.",
    "s5_e": "And the client creates the command, and hands it to the invoker. "
            "Now the button and the document don't know each other at all.",
    "s5_f": "Turn the call into an object.",

    # ── Scene 6: Commands ───────────────────────────────────────────
    "s6_a": "Let's build the first command: insert text. It stores the document, the position, and the text. "
            "Its receiver, and its arguments.",
    "s6_b": "Execute inserts the text at that position. "
            "And undo deletes exactly that many characters, from the same spot.",
    "s6_c": "Make bold is trickier. Once the text is bold, you can't tell how it looked before. "
            "So the command remembers.",
    "s6_d": "In execute, it first saves the current style in a field, and then applies bold. "
            "Undo puts the saved style back. Italic again, exactly as it was.",
    "s6_e": "Each command is a small class that does one thing, and you can test it on its own.",

    # ── Scene 7: History ────────────────────────────────────────────
    "s7_a": "Now, where do the commands go? Into a history with two stacks: done, and undone.",
    "s7_b": "Run executes a command, and pushes it onto the done stack. "
            "We run insert text, and then make bold.",
    "s7_c": "Undo pops the top command, calls its undo, and moves it to the undone stack. The bold comes off.",
    "s7_d": "Redo does the reverse. It pops from undone, executes again, and the bold is back.",
    "s7_e": "And if you do something new after an undo, run clears the redo stack, "
            "because that old future no longer exists.",
    "s7_f": "Look at the wiring. The button, the menu item, and the shortcut all do the same thing: "
            "create a make bold command, and hand it to the history. "
            "Control Z and control Y just call undo and redo.",
    "s7_g": "One history, any number of entry points. And none of them knows about the document.",

    # ── Scene 8: Macros ─────────────────────────────────────────────
    "s8_a": "Because commands are objects, you can combine them. A macro is a command made of commands.",
    "s8_b": "A title macro inserts some text, makes it bold, and centers it. Execute runs the steps in order.",
    "s8_c": "And undo runs them in reverse. The last thing done is the first thing undone.",
    "s8_d": "And the same objects can do more. Put them in a queue, to run later. "
            "Write them to a log, and replay them after a crash. Or send them to another machine.",

    # ── Scene 9: Job queue ──────────────────────────────────────────
    "s9_a": "Here's a realistic example: a background job queue. "
            "A customer finishes an order, and the app has to email an invoice.",
    "s9_b": "Instead of sending it during the web request, the app writes a job, send invoice email, "
            "and drops it into a queue. The request returns at once.",
    "s9_c": "A worker picks the job up when it's free. If the mail server is down, the job fails, "
            "goes back into the queue, and is retried later.",
    "s9_d": "In code, the job is a tiny record. It holds just the invoice id, not the invoice itself, "
            "because by the time it runs, the data may have changed.",
    "s9_e": "Java has the simplest version built in. An executor service takes runnables, "
            "and a runnable is a command: something to run later, somewhere else.",
    "s9_f": "Notice what's missing: undo. You can't unsend an email. "
            "For actions with outside effects, you compensate instead, for example by sending a correction.",
    "s9_g": "And because every job is just data, the queue doubles as a record "
            "of everything the app was asked to do.",

    # ── Scene 10: vs Strategy ───────────────────────────────────────
    "s10_a": "Command often gets confused with the strategy pattern. "
             "Both put behavior behind an interface, and the class diagrams look alike.",
    "s10_b": "A strategy is how to do a task the object is already doing. "
             "A sort calls its comparator again and again. Swap the comparator, and you change the algorithm.",
    "s10_c": "A command is what to do, and when. It's one whole request, packed up now, "
             "run later, usually once, and maybe undone.",
    "s10_d": "They even work together. A command can use a strategy inside, to decide how to do its job. "
             "But the command is the request, and the strategy is just one of its tools.",
    "s10_e": "Strategy is how. Command is what, and when.",

    # ── Scene 11: When + recap ──────────────────────────────────────
    "s11_a": "So when should you use it? When you need undo and redo. When actions should be queued, "
             "scheduled, or retried. When you want a log to audit or replay. "
             "Or when many entry points trigger the same actions.",
    "s11_b": "And when should you skip it? For a one off call with none of those needs, just call the method. "
             "A lambda is already a tiny command. And keep an eye on your history: "
             "cap its size, because every command in it stays in memory.",
    "s11_c": "Let's recap. Direct calls are done and forgotten. Instead, wrap each request in a command, "
             "with execute and undo. Invokers only call execute. And a history of objects gives you undo, redo, "
             "macros, and queues.",
    "s11_d": "Turn the call into an object.",
}
