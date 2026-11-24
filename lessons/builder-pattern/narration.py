"""Voiceover script for the "Builder Pattern" video.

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
NUMBERS = {"30": "thirty", "20": "twenty", "45": "forty five", "60": "sixty", "11": "eleven", "10": "ten",
           "4": "four"}

NARRATION = {
    # ── Scene 1: Hook ────────────────────────────────────────────────
    "s1_a": "Here's a line of Java you've probably seen in some form. We're ordering a pizza. "
            "Thirty centimeters, thin crust, and then: true, false, true, true, true.",
    "s1_b": "Quick question. Does this pizza have olives? Is it gluten free? "
            "You can't tell without opening the class and counting the parameters.",
    "s1_c": "And it gets worse. Swap two of those booleans by accident, and the code still compiles. "
            "You just get the wrong pizza, and nobody notices until it's delivered.",
    "s1_d": "Objects with many optional parts are everywhere. Pizzas, HTTP requests, database connections, reports. "
            "So how do you create them without this mess? The answer has a name: the builder pattern.",

    # ── Scene 2: Telescoping constructors ───────────────────────────
    "s2_a": "The first fix most of us reach for is overloading. A short constructor for the common case, "
            "and longer ones for more options.",
    "s2_b": "Each constructor passes a default to the next, longer one. That's why it's called a telescoping "
            "constructor. It slides out, one parameter at a time.",
    "s2_c": "It works for the simple cases. But say you want mushrooms, and nothing else special. "
            "Mushrooms come fifth, so you still have to pass cheese and pepperoni first, in the right order.",
    "s2_d": "With seven options, that's already six constructors. And none of them fixes the real problem: "
            "a row of booleans that all look the same.",

    # ── Scene 3: JavaBeans setters ──────────────────────────────────
    "s3_a": "So let's try the opposite. Give the pizza an empty constructor, and a setter for every field. "
            "Now every line says exactly what it sets. Much more readable.",
    "s3_b": "But look at what happens between those lines. After the first two, the object already exists, "
            "and it's only half built. There's no crust yet, and nothing stops someone from using it right now.",
    "s3_c": "And because the setters stay around, the pizza is never really finished. "
            "Long after it's baked and shared with the rest of the program, anyone can still call set pepperoni, "
            "and change it for everybody.",
    "s3_d": "There's also no good place to check the order. Is the size allowed? Is the combination possible? "
            "With setters, there's no single moment when the object is complete.",
    "s3_e": "So we have two bad options. One is unreadable. "
            "The other is readable, but it leaves the object half built, and mutable.",

    # ── Scene 4: The order slip ─────────────────────────────────────
    "s4_a": "Think about how a real pizza counter works. You don't hand the cook a row of trues and falses. "
            "And the cook doesn't put a half made pizza on the counter while you're still thinking.",
    "s4_b": "Instead, you give your order step by step. Thirty centimeters. Thin crust. Mushrooms. Olives. "
            "Gluten free. Each choice goes onto an order slip.",
    "s4_c": "The slip is allowed to change. You can add olives, or change your mind about them. "
            "Nothing has been baked yet.",
    "s4_d": "When you say, that's it, the cook checks the slip, and bakes the pizza once. "
            "And a baked pizza doesn't change anymore.",
    "s4_e": "That's the key insight. Separate the construction, which happens step by step, "
            "from the finished product, which is complete and immutable. The order slip is the builder.",
    "s4_f": "In code, it reads just like the order. New pizza dot builder, thirty, thin. "
            "Then mushrooms, olives, gluten free. And finally, build. "
            "Order step by step. Bake once.",

    # ── Scene 5: Building it ────────────────────────────────────────
    "s5_a": "Let's build it. Start with the product. The pizza's fields are all final, and its constructor "
            "is private. The only way to get a pizza is through the builder.",
    "s5_b": "The private constructor takes the builder, and copies every choice from it. "
            "After that, there are getters, but no setters. Once it's made, it stays made.",
    "s5_c": "Now the builder itself. It lives inside the pizza class, as a static nested class. "
            "The required parts, size and crust, go into its constructor, so you can't forget them.",
    "s5_d": "Every optional part gets a default, and a method with a meaningful name. "
            "Each method records the choice, and then returns this, the builder itself.",
    "s5_e": "Returning this is what lets you chain the calls. Each step hands the same builder to the next step. "
            "That's the fluent style.",
    "s5_f": "And finally, build. This is the one moment when the order is complete, so it's the perfect place "
            "to validate it. Is the size between twenty and forty five centimeters? Is the combination possible? "
            "A sixty centimeter order fails right here, before a broken pizza ever exists.",
    "s5_g": "If everything checks out, build calls the private constructor, "
            "and hands you a finished, immutable pizza.",

    # ── Scene 6: GoF Director vs fluent builder ─────────────────────
    "s6_a": "What we just built is the modern style, made popular by Joshua Bloch's book, Effective Java. "
            "The original Gang of Four version looks a little different.",
    "s6_b": "In the Gang of Four version, the builder is an interface of construction steps: size, crust, topping. "
            "And there's a new role, the director. It knows the recipe, the order of the steps, "
            "but not what's being built.",
    "s6_c": "Here, the kitchen is the director. Its margherita method calls the same steps every time. "
            "Size thirty, thin crust, tomato, mozzarella, basil.",
    "s6_d": "Now hand it different builders. A pizza maker assembles a real pizza. "
            "A menu card writes the description for the menu. "
            "Same recipe, same steps, completely different products.",
    "s6_e": "So the two styles solve different problems. The Gang of Four builder reuses one construction process "
            "for different products. The fluent builder makes one object with many options readable and safe. "
            "In modern Java, you'll mostly meet the second one.",

    # ── Scene 7: HttpRequest ────────────────────────────────────────
    "s7_a": "Here's a builder you might already use. Since Java eleven, "
            "the built in HTTP client creates its requests with one.",
    "s7_b": "New builder. Then the address, a content type header, a ten second timeout, and a post body. "
            "Every part has a name, and you only mention the parts you need.",
    "s7_c": "And build checks the order, just like our pizza. Forget the address, "
            "and build throws an illegal state exception, instead of sending a request to nowhere.",
    "s7_d": "The finished request is immutable, so you can share it between threads, "
            "and send it again and again.",
    "s7_e": "And a half filled builder makes a great template. Put the shared header and timeout "
            "into a base builder. Then copy it, and add the address for each request.",
    "s7_f": "You'll find builders all over Java. String builder, stream dot builder, locale dot builder, "
            "and Lombok's builder annotation, which writes all of this code for you.",

    # ── Scene 8: Builder vs factories ───────────────────────────────
    "s8_a": "Builder is often confused with the factory patterns. They're all creational patterns, "
            "but they answer different questions.",
    "s8_b": "A factory answers: which kind? You ask for a margherita, and it decides which class to create. "
            "One call, and you're done.",
    "s8_c": "An abstract factory answers: which family? An Italian menu gives you an Italian pizza "
            "and an Italian drink, that belong together.",
    "s8_d": "A builder answers: how? It assembles one complex object, step by step, "
            "and you control every step.",
    "s8_e": "A factory picks the kind. A builder assembles the parts.",

    # ── Scene 9: When not to use it + recap ─────────────────────────
    "s9_a": "So when should you skip it? If an object has two or three parameters, and they're all required, "
            "a plain constructor is clearer. A builder would only add a second class to maintain.",
    "s9_b": "And if you just need data with a few defaults, a Java record with one extra constructor "
            "does the job, in five lines.",
    "s9_c": "Here's a common misconception: a builder doesn't make anything immutable by itself. "
            "The product still needs final fields, no setters, and its own copies of any lists it receives.",
    "s9_d": "Reach for a builder when there are many optional parts, several parameters of the same type, "
            "or rules that must be checked before the object exists.",
    "s9_e": "Let's recap. Long constructors are unreadable, and setters leave objects half built. "
            "A builder collects the choices step by step, validates them in build, "
            "and returns one complete, immutable object.",
    "s9_f": "Order step by step. Bake once.",
}
