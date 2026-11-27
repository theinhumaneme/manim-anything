# Voice: writing for the ear

House voice: **warm, curious, concrete**. Intermediate developers by default; beginners
when the brief says so. Acknowledge the "obvious" naive solution fairly before showing why it breaks.
Pose the question before the answer.

## Lines

- Short sentences (≤ 20 words is comfortable; the checker warns above 28). One idea per sentence.
- One clip = one animation block: 1–3 sentences, ~10–40 words (warning above 48: TTS drifts on long takes).
- Lead with the concrete thing (the tree, the number, the failing call), then explain it.
- Identifiers as words: "has coin state", "insert fix up", never `HasCoinState()`.
- Numbers as words, and prefer single-word numbers in examples (ten, twenty … ninety, a hundred):
  two-word numbers ("ninety five") often come back from ASR as digits and fail the check. Only the order
  of keys matters in most examples, so pick single-word keys.
- No symbols in spoken lines: "C plus plus" not "C++", "less than" not "<". Put symbols on screen instead.
- Name the cue word on purpose: the word where the visual should land ("the grandparent turns **red**")
  should be in the line exactly once, or use `#2`.

## Proof, not adjectives

- Replace "a powerful idea" with what it does: "two rules, and the height can never pass forty".
- Replace "surprisingly simple" with the simple thing itself.
- Filler (just, simply, really, basically, actually, very) is fine once; the checker warns at two per clip.

## Banned (the checker fails these)

"rapidly evolving", "game-changer", "cutting-edge", "revolutionary", "here's why this matters" as a bridge,
"let's dive (in)", "in today's world", "unlock", "supercharge", "seamless", "leverage" as a verb ("leverage your…"; the finance term is fine), "delve", "tapestry",
"it's worth noting", "in conclusion", calls to like or subscribe, a closing question added for engagement.
Also avoid: fake vulnerability arcs, biography padding, throat-clearing before the point.

## Known TTS / ASR traps (from LEARNINGS.md)

- Short verbs and nouns at the end of a clause get swallowed ("overrides", "writes", "home"): give them a
  following word or restructure.
- "If there are only two…" failed three takes on "are": "If you only have two…".
- "root" is heard as "route", "C++" is written as a symbol: expected false positives, accept them.
