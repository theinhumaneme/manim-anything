# Writing: from a topic to an approved script

Every video starts as writing. The **writing-engine** skill (`.agents/skills/writing-engine/SKILL.md`) takes a
topic through seven phases and leaves a checked `script.md`. `tools/script.py` then turns that script into the
two files the video side reads (`narration.py` and `cues.json`). This page covers the phases, the exact script
format, every check the gate runs, and what `build` writes.

## The phases and their files

All files live in `projects/<slug>/`. Templates are in `.agents/skills/writing-engine/templates/`.

| Phase | File | What it holds |
|---|---|---|
| 1 Brief | `brief.md` | the user's decisions (outputs, audience, length, code language, resolution), the closest existing project in `CATALOG.md`, the analogies that are **Already taken**, and one sentence: what the viewer can do afterwards |
| 2 Research | `research.md` | a claims table (`Claim`, `Where it's used (L#)`, `Source`): every factual statement with a source; misconceptions; the commonly confused neighbour concept; the real code and how it was run |
| 3 Brainstorm | `brainstorm.md` | 3+ hooks, 3+ analogies scored (fit, familiarity, visual potential, freshness), 2+ running examples, 2–3 catchphrases, the key insight; the choice and why. Rejected options stay. |
| 4 Outline | `outline.md` | **the single source of truth**: sections `L1 … Ln`, each with Point, Analogy, Example, Code, Visual, Takeaway. Code here is exact; everything else copies it. |
| 5 Script | `script.md` | scenes → clips → beats (format below) |
| 6 Gate | (none) | `python3 tools/script.py check <slug>`: 0 errors; warnings reviewed. Then the manual list in `references/quality-gate.md`. |
| 7 Approval | (none) | one message to the user: hook, analogy, examples, catchphrase (with runners-up), the scene list with estimated durations, doubtful claims, the path to `script.md`. Then `build`. |

Story shapes per topic type (design pattern, code smell, algorithm, language fundamental, …) are in
`references/story-shapes.md`. The narration voice is in `references/voice.md`, and the kinds of visual a beat
can name are in `references/visual-vocabulary.md`. The two examples show finished files for every phase:
`projects/memento-pattern/` (a design pattern) and `projects/bellman-ford-dp/` (an algorithm with a trace).

You can also write the files by hand. Only `script.md` (and `research.md`, if present) is machine-read.

## `script.md` format

````markdown
---
slug: memento-pattern
title: Memento
target_minutes: 8.25
speaker: aiden
language: English
instruct: A friendly, clear tech educator explaining a programming idea. Warm and curious, moderate pace, natural pauses between sentences. Enunciate every word clearly and fully; do not swallow or skip words.
numbers: {"999": "nine hundred ninety nine"}
---

## S1Hook · The campfire
L: L1

### s1_a
> In a platform game, you reach a campfire, and the game remembers. Die three rooms later, and you wake up at
> the campfire, with the same health, the same spot, the same bag of items.
- @"campfire": a level strip with a campfire (sand) and the player figure beside it
- @"remembers": a state card "position · health · bag" appears (periwinkle)
- @"Die": the figure at the far end of the strip gets a coral cross
- @"wake up": the figure is back at the campfire (green)
on-screen: position · health · bag
````

(The example wraps the `>` line for this page. In the real file it is one line, but several `>` lines are
also fine: they are joined with spaces.)

### Front matter

The file must start with `---`, then simple `key: value` lines, then `---`. Everything after the first colon
is the value, so `instruct` may contain colons. Lines starting with `#` are ignored.

| Key | Required | Meaning |
|---|---|---|
| `slug` | yes | the project folder name (kebab-case) |
| `title` | yes | the video's title |
| `target_minutes` | yes | target length; the gate warns outside ±15 % |
| `speaker` | yes | the Qwen3-TTS CustomVoice speaker (`aiden` in both examples) |
| `language` | yes | TTS language (`English`) |
| `instruct` | yes | the TTS style instruction (one line) |
| `numbers` | no | one-line JSON object of spoken forms, e.g. `{"0": "zero", "1": "one"}`. It allows those digit strings in narration (the gate's digit check), and the ASR check uses it to match what the recognizer writes against what was said (`"15th": "fifteenth"`). |

### Body

| Line | Meaning |
|---|---|
| `## <SceneClass> · <title>` | a scene. The text before `·` is the Manim class name in `video.py`. **Every line starting with `## ` starts a scene**, so don't use `##` headings for anything else. |
| `L: L4, L5` | the outline sections this scene delivers |
| `### <key>` | one narration clip. Keys follow `s<scene>_<letter>` (`s1_a`, `s1_b`, …) and must be unique. |
| `> text` | the narration, written for the ear. Several `>` lines are joined with spaces. |
| `- @start: <beat>` | what is on screen as the clip begins |
| `- @"<cue>": <beat>` | what appears or changes when `<cue>` is spoken. The cue is a word or a phrase from this clip's line. |
| `- @"<cue>"#2: <beat>` | the same, on the cue's 2nd occurrence in the line |
| `- @end: <beat>` | a beat just before the clip ends |
| `on-screen: <text>` | text the viewer has to read (labels, notes, captions). Repeat the line for more. |

Any other line (blank lines, prose, `- ` bullets without `@`) is ignored. A line that starts with `- @` but
doesn't match the beat syntax is an error.

**Cue matching.** Words are compared lowercase with everything except letters, digits and apostrophes removed.
`"Die"` matches `Die`, and `"its own state"` matches `its own state,`. A hyphenated word becomes one token
(`plain-text` → `plaintext`), so a cue `"plain text"` won't match it. List beats in the order their cues are
spoken; `@start` and `@end` can go anywhere.

## The gate: `tools/script.py check`

```bash
python3 tools/script.py check memento-pattern
```

It prints one line per scene (clips, words, estimated seconds, `L:` sections), then every `ERROR` and `warn`,
then `N errors, M warnings`. Exit code 1 if there are errors. It writes nothing.

### Errors (must be 0)

| Check | Message |
|---|---|
| Front matter block missing | `…/script.md: missing front matter` (stops at once) |
| A required key missing or empty (`slug`, `title`, `target_minutes`, `speaker`, `language`, `instruct`) | `front matter: missing <key>` |
| No `## ` scene | `no scenes (## SceneName · title)` |
| A scene with no clips | `scene <S>: no clips` |
| The same `### key` twice | `<key> (script.md:<line>): duplicate key` |
| A clip with no `>` line | `… no narration (> line)` |
| A `- @…` line that doesn't parse | `… unreadable beat line: …` |
| A cue (or its `#n`-th occurrence) not in the line | `… cue "<cue>"#<n> is not spoken in this line` |
| Cues listed out of spoken order | `… beats are not in spoken order` |
| A banned phrase in the narration | `… banned phrase /<regex>/` |
| Digits in the narration that aren't keys of `numbers` | `… digits in narration [...]: write numbers as words (or add NUMBERS)` |
| A symbol in the narration (the list is below the table) | `… symbol in narration (spoken lines are read aloud; write it in words)` |
| A `research.md` table row whose last cell is empty | `research.md:<line>: claim without a source: …` |

Symbols that fail the check: `+`, `#`, `/`, `=`, `%`, `&`, `*`, `@`, `<`, `>`, `{`, `}`, `[`, `]`, `|`, `\`,
`^`, `~`, the backtick and `$`. Say them in words ("minus four", "plus", "percent"). Typographic characters
such as `−`, `→` or `·` aren't in the list, but keep them out of spoken lines too.

Banned phrases (regexes, case-insensitive): `rapidly evolving`, `game-changer`, `cutting-edge`,
`revolutionary`, `here's why this/it matters`, `let's dive`, `dive deep/into`, `in today's world`, `unlock`,
`supercharge`, `seamless(ly)`, `leverage/leverages/leveraging` followed by
`our|your|the|this|these|its|existing`, `delve`, `tapestry`, `it's worth noting`, `in conclusion`,
`smash that`, `don't forget to like/subscribe`, and a clip that ends on `what do you think?`.

The research check applies to **every** Markdown table row in `research.md`, not just the claims table. It
skips separator rows (`|---|`) and any row containing the word `Claim` (the header). A row with an empty last
cell fails. An invalid `numbers` value (not JSON) stops the check with a Python traceback.

### Warnings (review each one)

| Check | Message |
|---|---|
| A scene without an `L:` line | `scene <S>: no 'L:' line …` |
| A clip without beats | `… no visual beats (what does the viewer see?)` |
| A two-word number such as `ninety nine` | `… two-word number …: ASR may write digits; prefer single-word numbers` |
| A sentence over 28 words | `… long sentence (N words); write for the ear` |
| A clip over 48 words | `… long clip (N words); split it (TTS drifts on long takes)` |
| Two or more filler words (`just`, `simply`, `basically`, `actually`, `really`, `very`) | `… N filler words …` |
| An `on-screen:` line over 14 words | `… on-screen text '…' is N words; keep labels short` |
| Estimated length outside ±15 % of `target_minutes` | `length: about X min estimated vs target Y min (±15 %)` |
| No `research.md` | `research.md missing: factual claims are unchecked` |

The gate checks form, not truth. A script can pass with 0 errors and still be wrong, so read every line
against `research.md` before the voice run.

### Length estimate

```
minutes ≈ (words / WPS + CLIP_PAD × clips) × VIDEO_FACTOR / 60
WPS = 2.57           the default speaker's measured words per second
CLIP_PAD = 0.45      the pause VoiceScene adds after every clip (seconds)
VIDEO_FACTOR = 1.08  the video runs ~8 % longer than its narration (section cards, transitions)
```

Per-scene seconds in the report use the same formula. For `memento-pattern`: 1,167 words in 60 clips gives
about 8.7 minutes, and the real master is 8:16. If you aim for a length range, budget against its lower end.

## `tools/script.py build`

```bash
python3 tools/script.py build memento-pattern
```

`build` runs the same checks and prints the same report. If there are errors, it stops with
`build refused: fix the errors above`. Otherwise it writes two generated files. Never edit them by hand: edit
`script.md` and build again.

**`narration.py`**:

```python
"""GENERATED by tools/script.py from script.md: edit script.md, then run
`python3 tools/script.py build memento-pattern`."""

SPEAKER = 'aiden'
LANGUAGE = 'English'
INSTRUCT = 'A friendly, clear tech educator …'
NUMBERS = {'999': 'nine hundred ninety nine'}

NARRATION = {
    # ── S1Hook: The campfire (L1)
    's1_a': 'In a platform game, you reach a campfire, …',
    's1_b': 'So the game has to save its own state, …',
    …
}
```

**`cues.json`**: every clip's beats in script order, plus the scene → clips map:

```json
{
 "s1_a": [
  {"cue": "campfire", "nth": 1, "beat": "a level strip with a campfire (sand) and the player figure beside it"},
  {"cue": "remembers", "nth": 1, "beat": "a state card \"position · health · bag\" appears (periwinkle)"}
 ],
 "_scenes": {"S1Hook": ["s1_a", "s1_b", "s1_c", "s1_d"], "…": []}
}
```

`cue` is the phrase, or `"start"` / `"end"`. `VoiceScene.beat(v, i)` reads entry `i` of the clip's list
(0-based, counting `@start` and `@end` entries too). Keys starting with `_` are metadata.

## After a script change

1. Edit `script.md`, then run `python3 tools/script.py build <slug>`.
2. Run the voice step again. Only clips whose text (or voice settings) changed are re-synthesized:
   `PROJECT=<slug> tools/with-lock.sh gpu tools/voice.sh`.
3. Update the matching `with self.voice(key)` block in `video.py` if beats were added or removed.

If only `numbers` changed, nothing is re-synthesized. Re-check the affected clips instead (see
[voice.md](voice.md), "NUMBERS").

Rewording an approved line is allowed only to fix a voice or ASR failure. Keep its meaning, and record the
change (old → new) in the project's `progress.md`.

## Parity with the article

If the project has an `article.md`, the outline feeds both formats: same section order, analogies, examples,
names and catchphrases, and code copied byte for byte from `outline.md`. The article may add depth but never
contradicts or drops a point. See [articles.md](articles.md).
