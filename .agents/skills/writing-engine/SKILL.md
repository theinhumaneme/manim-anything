---
name: writing-engine
description: Entry point for every new video project (explainer, lesson, walkthrough, anything narrated). Brainstorms the angle, researches and fact-checks, writes the outline and a beat-by-beat script (narration lines with cue-word visual beats), runs the quality gate (tools/script.py), gets one user approval, then hands off to voice + video. Use whenever the user wants a new video or article, or wants to rework a project's story or script, before any scenes.md or video.py work.
---

# Writing engine

Good videos come from good writing, not from an idea pushed straight into animation. This skill owns
everything from "here's a topic" to an approved, checked script. Video generation then follows the script:
narration is built from it, and every visual beat is tied to a spoken cue word, so audio and visuals stay
in sync by construction.

```
topic ─► 1 brief ─► 2 research ─► 3 brainstorm ─► 4 outline ─► 5 script ─► 6 quality gate ─► 7 approval
                                                                                              │
          video side: tools/script.py build ─► narration.py + cues.json ─► voiceover ─► manim-composer
          (scenes.md: layouts only) ─► video.py (self.beat(v, i) per beat) ─► render.sh
```

All files live in `projects/<slug>/`. Work through the phases **on your own**; the user approves **once**,
at the end (unless they pre-approved the script). Ask earlier only for the AGENTS.md "Before you start" decisions
(outputs, audience, length, language, resolution) if they're missing, or if research shows the topic can't be done as asked.

## Phase 1: brief (`brief.md`, template in `templates/brief.md`)

- The user's decisions (AGENTS.md, "Before you start"), the audience's starting point, target length, code language.
- Read `CATALOG.md`: the house style, the closest existing project, and the **Already taken** list
  (analogies, examples, catchphrases that are not available).
- One sentence: what the viewer can do after watching that they couldn't do before.

## Phase 2: research (`research.md`, template in `templates/research.md`)

- Collect every factual claim the video will make (definitions, complexities, "used by X", history, numbers)
  in the claims table, **each with a source**: a primary doc, a textbook section, the code you run. A claim
  with no source is cut or softened. `tools/script.py` fails a script whose research table has empty sources.
- Note the common misconceptions and the commonly confused neighbour concept (needed for the "X vs Y" section).
- Algorithms: write the real code first and run it. Every on-screen state must come from running it
  (see `projects/bellman-ford-dp/check_trace.py`), and the examples are found by search, not by guessing.

## Phase 3: brainstorm (`brainstorm.md`, template in `templates/brainstorm.md`)

Generate options before choosing:
- **3+ hooks** (a concrete puzzle in the second person, a surprising number, a failing line of code).
- **3+ analogies**: score each on fit (does it map every part, including the failure?), familiarity,
  visual potential, and freshness (not in **Already taken**). Pick one to carry the whole video.
- **2+ running examples** and a realistic second example.
- **2–3 catchphrase candidates**: short, rhythmic, true (e.g. "Red can't stack. Black must match.").
- The **key insight** in one sentence, and where the viewer hits it.
Record the choice and the reasons. Rejected options stay in the file, so the next project can reuse them.

## Phase 4: outline (`outline.md`)

The single source of truth (AGENTS.md, "Outline and parity"): `L1 … Ln`, each with **Point, Analogy, Example, Code, Visual,
Takeaway**. Follow the story shape for the topic type (`references/story-shapes.md`). Code blocks are the
exact code (cut from the real implementation when one exists).

## Phase 5: script (`script.md`, template in `templates/script.md`)

The detailed delivery structure: scenes → clips → beats.

```markdown
## S8InsertCase1 · Insertion case 1: red uncle
L: L8
### s8_b
> The fix is just paint. The parent and the uncle turn black, and the grandparent turns red.
- @start: heading stays; tags z / uncle visible
- @"black": parent and uncle recolor to black (TreeView.morph to the case-1 beat)
- @"grandparent turns red": margin note "parent, uncle: black / grandparent: red"
on-screen: parent, uncle: black · grandparent: red
```

- `## SceneClass · title` = one Manim scene; `L:` = the outline sections it delivers (every `L#` must be delivered).
- `### key` = one narration clip (`s<scene>_<letter>`); `>` = the line, written for the ear (`references/voice.md`).
- `- @"cue": beat` = what appears, and on which spoken word. Cues are words/phrases from that line
  (`"word"#2` = its 2nd occurrence), or `@start` / `@end`. Beats are listed in spoken order. Each beat names
  something buildable (`references/visual-vocabulary.md`).
- `on-screen:` = every label, note or caption the viewer has to read (kept short; ~0.3 s per word on screen).
- Front matter: slug, title, target_minutes, speaker, language, instruct, numbers (see the template).

## Phase 6: quality gate

```bash
python3 tools/script.py check <slug>
```
Fix every **ERROR** (missing cue words, beats out of order, banned phrases, digits or symbols in spoken lines,
claims without sources, duplicate keys). Treat **warnings** as review items (length vs target, long
sentences or clips, two-word numbers, filler words, long on-screen text). Then go through
`references/quality-gate.md` by hand (story, parity, misconception, when-not-to-use, freshness).

## Phase 7: approval and hand-off

Show the user, in one message: the chosen hook, analogy, examples and catchphrase (with the runners-up
in one line each), the scene list with estimated durations (from `check`), the claims needing a source
they might doubt, and the path to `script.md`. On approval:

```bash
python3 tools/script.py build <slug>       # writes narration.py (generated) + cues.json
PROJECT=<slug> tools/with-lock.sh gpu tools/voice.sh   # or ./render.sh l: voiceover + verify (+ word timings)
```

Then the video side: `manim-composer` turns the approved beats into `scenes.md` (layouts, positions, which
helpers; it doesn't change the story), and `video.py` follows the script beat by beat:

```python
with self.voice("s8_b") as v:      # clip from the script
    self.beat(v, 0)                # @start
    self.play(*tree.morph(case1))  # beat 0
    self.beat(v, 1)                # waits for the spoken word "black" (aligner timings in the manifest)
    self.play(...)
```

`self.wait_word(v, "phrase", nth=1)` is the direct form. After any script change: re-run `build`, then
regenerate only the changed clips (the voiceover caches by text). Finally, add the project's entry to
`CATALOG.md`.

## Rules

- Never invent facts, credibility or evidence. If you can't source it, cut it.
- Proof instead of adjectives: show the number, the trace, the failing line.
- Every section adds something new; no padding, no throat-clearing, no engagement-bait closing question.
- Keep the house voice: warm, curious, concrete (`references/voice.md`), not a generic "operator" voice.
- Analogies, examples and catchphrases must not repeat **Already taken** in `CATALOG.md`.
- If there is an article, narration and article stay in parity: both derive from `outline.md` (AGENTS.md).
