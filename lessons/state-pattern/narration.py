"""Voiceover script for "The State Pattern" video.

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

NARRATION = {
    # ── Scene 1: Hook ────────────────────────────────────────────────
    "s1_a": "Here's a vending machine. It has exactly one button. Let's press it.",
    "s1_b": "Nothing happens. The screen just says: insert coin. Fair enough.",
    "s1_c": "So we drop in a coin, and press the very same button. This time, out comes a snack.",
    "s1_d": "Now imagine the machine is sold out. We insert a coin, press that same button again, "
            "and the machine hands our money right back.",
    "s1_e": "Same machine. Same button. Three completely different behaviors. "
            "So how would you actually write the code for this?",
    "s1_f": "The answer is surprisingly elegant, and it has a name: the State pattern.",

    # ── Scene 2: Traffic light vocabulary ────────────────────────────
    "s2_a": "Before we touch any code, let's study an even simpler machine. A traffic light.",
    "s2_b": "It's green, then yellow, then red, and back to green again. Forever.",
    "s2_c": "We can draw that as a diagram. Each circle is a state the light can be in. "
            "And the arrows show how it moves from one to the next.",
    "s2_d": "Notice something. Every arrow is labeled with the same thing: the timer. "
            "The light only ever receives one kind of event. But what it does in response "
            "depends entirely on which state it's in right now.",
    "s2_e": "That gives us three words we'll use for the rest of the video. "
            "A state is the situation an object is in right now. "
            "An event is something that happens to it. In code, that's just a method call. "
            "And a transition is the move from one state to another, in response to an event.",
    "s2_f": "Our vending machine works exactly the same way. It has three states: "
            "no coin, has coin, and sold out. And three events: insert coin, press button, and refill.",

    # ── Scene 3: The naive switch ────────────────────────────────────
    "s3_a": "So here's how most of us would write it the first time. "
            "We store the state as a number, and every method switches on it.",
    "s3_b": "Look at press button. If there's no coin, ask for one. If there's a coin, "
            "dispense a snack, lower the stock, and pick the next state. If we're sold out, "
            "refund the money. Insert coin and refill each have their own switch too.",
    "s3_c": "And honestly? For now, this is fine. It works. It's readable. "
            "Then the product manager shows up.",
    "s3_d": "New requirement: a maintenance mode. While a technician is working, "
            "every button should say: out of service.",
    "s3_e": "So we add a constant. Then a new case in press button. Another in insert coin. "
            "Another in refill. And oh, they'd also like a cancel button. "
            "That's a whole new method, with a case for every single state.",
    "s3_f": "Step back and look at what's happening. The logic for any one state is scattered "
            "across every method. Forget a single case, and you get a silent bug. "
            "And the transitions, the moments the machine changes state, are buried deep "
            "inside the branches, where they're hard to see.",
    "s3_g": "The problem isn't the switch statement itself. It's how the code is organized. "
            "So what if we organized it the other way around?",

    # ── Scene 4: The behavior table (aha) ────────────────────────────
    "s4_a": "Here's the key idea. Every object with states secretly contains a table like this. "
            "Events down the side. States across the top. And each cell says what to do "
            "when that event happens in that state.",
    "s4_b": "Our switch-based code slices this table into rows. Each method is one row, "
            "and the switch statement walks across the columns.",
    "s4_c": "Look at the colors. Every row is a rainbow. Every single method mixes together "
            "the logic of every single state.",
    "s4_d": "But we could slice the very same table the other way. Into columns. "
            "Now each slice holds everything about one state, and nothing else. "
            "And each column becomes a class: a no coin state, a has coin state, "
            "and a sold out state.",
    "s4_e": "Now watch what happens when we add maintenance mode. In the row view, we have to "
            "squeeze a new cell into every single method. In the column view, we just add "
            "one new class. Nothing else changes.",
    "s4_f": "Same information. Same table. We just cut it the other way. "
            "Group your code by state, not by event.",

    # ── Scene 5: Building the pattern (cartridges) ──────────────────
    "s5_a": "To turn those columns into real code, here's an analogy. Think of an old game console. "
            "The console itself doesn't know how to play any particular game. "
            "It just runs whatever cartridge is plugged in.",
    "s5_b": "Our vending machine becomes the console. Each state becomes a cartridge. "
            "And the machine has one slot, holding the current state.",
    "s5_c": "First, every cartridge has to fit the slot. That's an interface. "
            "A state must know how to handle every event: insert coin, press button, and refill. "
            "Each method receives the machine, so the state can work with it.",
    "s5_d": "Now the machine itself shrinks to almost nothing. It holds a reference to the "
            "current state, and every method is a single line that forwards the call. "
            "No ifs. No switches. It just delegates.",
    "s5_e": "And here's one cartridge: the has coin state. Pressing the button dispenses a snack "
            "and lowers the stock. And then, this is the important part, the state itself "
            "tells the machine which state comes next.",
    "s5_f": "Let's run it. The no coin cartridge is plugged in. Press the button, and the call "
            "is forwarded to the cartridge, which just asks for a coin.",
    "s5_g": "Insert a coin. The no coin state handles it, and swaps itself out for the has coin state.",
    "s5_h": "Press the button again. Same method on the machine, but a different cartridge answers. "
            "Snack out, and back to no coin.",
    "s5_i": "Keep selling, and when the stock hits zero, the sold out cartridge slides in.",
    "s5_j": "The original definition, from the Gang of Four book, says it perfectly. "
            "Allow an object to alter its behavior when its internal state changes. "
            "The object will appear to change its class.",
    "s5_k": "And that's exactly what we just saw. The machine never changed. Its cartridge did.",

    # ── Scene 6: Anatomy ─────────────────────────────────────────────
    "s6_a": "Let's zoom out and give these pieces their official names.",
    "s6_b": "The context is the object clients actually talk to. It holds the current state, "
            "and delegates to it. The state is the interface every state agrees on. "
            "And each concrete state contains one state's behavior, plus the transitions leading out of it.",
    "s6_c": "There are two design choices worth knowing. First: who decides the transitions? "
            "In our version, the states decide. That's flexible, but it means states know about each other.",
    "s6_d": "Alternatively, the context can decide, using something like a transition table. "
            "The states stay independent, and all the rules live in one place. "
            "Neither is wrong. Pick based on how complex your transition rules are.",
    "s6_e": "Second: do we need a brand new object on every transition? If a state has no fields "
            "of its own, no. It can be a single shared instance, created once and reused forever.",

    # ── Scene 7: Document workflow ──────────────────────────────────
    "s7_a": "Vending machines are cute. So here's what this looks like at work. "
            "A publishing system, where documents move from draft, to moderation, to published.",
    "s7_b": "The same publish method means different things. From a draft, an author sends it to "
            "moderation. In moderation, only an admin can publish it. "
            "And once it's published, publishing again does nothing.",
    "s7_c": "Here's the moderation state. Notice that it still has an if statement, on the user's role. "
            "That's fine. The State pattern removes branching on the object's own state, "
            "not every conditional in your program.",
    "s7_d": "Now a new requirement arrives: published documents expire after thirty days, "
            "and become archived. We add one new class, one new arrow, and change a single "
            "line in the published state. Everything else stays untouched.",
    "s7_e": "Once you see this shape, you'll find it everywhere. Network connections. "
            "Order lifecycles. Characters in games. And of course, traffic lights.",

    # ── Scene 8: State vs Strategy ──────────────────────────────────
    "s8_a": "Now, if you've seen the Strategy pattern, you might be thinking: wait, "
            "isn't this the same thing? Structurally, you're right. The diagrams are identical. "
            "But the intent is completely different.",
    "s8_b": "With Strategy, the client picks the behavior from the outside. "
            "With State, the object switches by itself, as things happen.",
    "s8_c": "Strategies are independent, and don't know about each other. "
            "States often do, because they trigger transitions.",
    "s8_d": "A strategy is usually set once. A state changes constantly. "
            "One answers: how should I do this task? The other answers: what situation am I in?",
    "s8_e": "Think of a GPS. You choose avoid tolls, and it stays that way. That's a strategy. "
            "A traffic light changes on its own, and you never get a say. That's state.",
    "s8_f": "Strategy is chosen. State is lived.",

    # ── Scene 9: When to use + recap ────────────────────────────────
    "s9_a": "So when should you reach for the State pattern? When an object's behavior changes "
            "a lot depending on its state. When you see the same switch on state repeated across "
            "many methods. And when you expect new states to keep arriving.",
    "s9_b": "And when should you skip it? If you only have two states and a boolean, "
            "a class per state is overkill. Same if the logic is tiny, or the states are mostly data. "
            "A simple enum may be all you need.",
    "s9_c": "Let's put it all together. Every stateful object hides a behavior table. "
            "Slice it by state, and each column becomes a class. Each class becomes a cartridge. "
            "And the object just runs whichever one is plugged in.",
    "s9_d": "One object. One button. Whichever state is plugged in decides what happens. "
            "Group your code by state, not by event.",
}
