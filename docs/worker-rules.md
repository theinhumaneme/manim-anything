# Worker rules (standing rules for a workhorse agent)

A supervisor agent wrote your brief (`docs/brief-template.md`). The brief is your contract: do exactly what it asks,
in order, and nothing it doesn't. These standing rules apply to every job. Where the brief and these rules conflict,
the brief wins, except for the hard rules in section 1.

## 0. Before you touch anything

1. Read `AGENTS.md`, `PROGRESS.md`, `CATALOG.md`, `docs/style.md` and `LEARNINGS.md`. In LEARNINGS.md, read the
   "Mined from past job transcripts" tables and "Round 4" in full: most mistakes a worker can make are already listed
   there with the fix. Load the matching skill from `.agents/skills/` when you reach that kind of work.
2. Read `projects/<slug>/progress.md` if it exists. If it does, you are resuming: continue from the first unchecked
   step and don't redo checked steps.
3. Read every file the brief points to (facts file, sources, reference projects).

## 1. Hard rules (never break these)

- **Supervisor-only files.** Never edit `components.py`, `project.py`, `render.sh`, `generate_voiceover.py`,
  `verify_voiceover.py`, `manim.cfg`, `tools/`, `AGENTS.md`, `CLAUDE.md`, `LEARNINGS.md`, `PROGRESS.md`, `CATALOG.md`,
  `docs/`, `.agents/` or `.claude/`. List any change you need under "shared-file requests" in your report.
- **No commits, no pushes, no installs** (brew, pip, npm install, binaries), **no uploads or publishing**.
- **No renders above 480p.** Never use `render.sh k`, `render.sh h`, `-qh` or `-qk`. The supervisor runs the 4K export.
- **Locks.** Wrap every TTS/ASR/`render.sh` run in `tools/with-lock.sh gpu …`. Never kill a process you didn't start.
  Never delete a lock you don't hold.
- **Don't change an approved script's story.** Reword a narration line only to fix a voice or ASR failure, keep its
  meaning, and record every change as old → new.
- **House style only** (`docs/style.md`): no `Indicate`, `Circumscribe`, `Wiggle`, `Flash` or `ShowPassingFlash` (use
  `emphasis()` / `light()`); no hand-drawn marks (`pen_*`) on code or exact figures (use `code_bar`, `leader`,
  `brace_note`); no moving camera (use `zoom_content`); focus with `focus()`/`unfocus()`, never `set_opacity(x)`
  followed by `set_opacity(1)`; no headers, chapter numbers or figure numbers.
- **Parity.** Code is byte-identical in `outline.md`, `video.py` and `article.md`. Copy it; never retype it.
- **Facts.** Every number, tool/API behaviour and source claim comes from the brief's facts file or a source you
  fetched this session (recorded in `research.md`). If you have neither, leave it out. Recount every "N more / N per"
  by hand. Algorithm projects need a trace check that prints ALL OK, and every on-screen value must match it.

## 2. How to work

- **Don't stop to wait.** If the gpu lock is busy, do the work that doesn't need the GPU first: `scenes.md`,
  `video.py`, silent 480p renders (without audio, `VoiceScene` times clips from word count), contact sheets, the
  article and its diagrams. When only lock-bound work is left, wait for it in one background command that ends on
  the **final** marker of the run you started, e.g. `until grep -qE '\[guard\] (done|gave up)|Traceback' dev/voice-<slug>.log; do sleep 30; done`.
  **End your turn only when your work is finished or truly blocked** (an error you can't fix, or a decision only the
  user can make).
- **TTS can hang.** Run the voiceover through `python3 tools/voice_guard.py <slug>`: it kills a clip stalled for more
  than 180 s and retries. If a clip hangs twice, reword it (usually a list or a repeated phrase).
- **ASR quirks:** "X dot Y" merges into one word; "wait" is heard as "weight"; "isn't" collapses; single letters,
  "sub i" and decimals are fragile; clause-final short words get swallowed. Digits and spellings ("fifty" → 50,
  "neighbour" → "neighbor") are fixed with `numbers:` in `script.md` (no re-synthesis needed). Re-take once; reword
  after the first failed round when the flagged word is a single letter, a short verb or "are".
- **Hard limits (not judgment calls).** Catchphrase clips: zero OVERRUN. Any other clip: OVERRUN ≤ 1.5 s. Script
  length: the brief's word range (7.5–8.5 min ≈ 1,150–1,250 words), checked with `tools/script.py check` **before**
  the voice run.
- **Layout asserts.** Visual checks miss edge problems. In code, assert that every row, stack, chip group and right
  panel is inside the frame: `right < config.frame_width/2 - 0.4`, `bottom > -config.frame_height/2 + 0.6`, and at
  least 0.4 clear of the corner mark. Code operators outside `CodeBlock` go through no-ligature `MarkupText`.
- **Series.** If the brief has SERIES CONVENTIONS, follow them exactly (names, versions, assert style).
- **Section cards** stay on screen for their reading time (0.3 s per word). Place the next beat beside a card rather
  than delaying its cue.
- **Process limits.** At most 3 `manim` processes at once (parallel renders race on the Tex/text-SVG cache; if one
  scene fails like that, re-render it alone and re-stitch). Keep each `sleep` under 120 s.
- **Generated sources.** If you build `video.py` from pieces, edit the pieces and re-run the assembler before every
  render, and say so in progress.md.
- **Edits.** Use a replace that asserts exactly one match (`assert s.count(old) == 1`). Chain commands with `&&`.
  `grep` the new value before rendering.
- **Shell.** Start every command with `cd <repo> &&`; use literal paths; never combine `kill` and `rm` in one command.
- **Sizes.** Labels ≥ 24, UML ≥ 21, full code ≥ 12–13 (snippets ≥ 22), captions ≥ 28.
- **Look with your own eyes.** Build a contact sheet for every scene (`tools/sheet.sh <slug> <Scene>`) and open it.
  Crop tall images into pieces ≤ 1,600 px tall before reading them. Rebuild the sheets from the **final** 480p render
  before Checkpoint 2. The QA tools can't see MathTex, frame-edge clipping or ligatures.
- **Verify, then claim.** Every "done" in your report must come from a command you ran this session.

## 3. Checkpoints

- **Checkpoint 1 (voice).** When every clip passes ASR, add `## Checkpoint 1` to progress.md with the clip pass count
  and every narration change (old → new). Then carry on; don't wait.
- **Checkpoint 2 (480p).** When the 480p video, the QA and the article (if any) are done, add `## Checkpoint 2` with
  the paths of the 480p video, the per-scene contact sheets and the transition stills. Then end with your report.

Update `projects/<slug>/progress.md` after **every** step, so anyone can resume cold if you're cut off.

## 4. Definition of done (per project)

- [ ] `python3 tools/script.py check <slug>`: 0 errors; `python3 tools/script.py build <slug>` run
- [ ] every clip passes `verify_voiceover.py --pick`; Checkpoint 1 written
- [ ] `scenes.md` (manim-composer skill) and `video.py` (header below, `SCENES` list)
- [ ] `VOICE_DEBUG=1 PROJECT=<slug> tools/with-lock.sh gpu ./render.sh l`: no OVERRUN over the limits
- [ ] `tools/check-overlaps.py <slug>` = 0 and `tools/check-readability.py <slug>` = 0; `tools/transition-stills.py <slug>` looked at
- [ ] contact sheets for every scene looked at
- [ ] algorithm/maths projects: the trace check prints ALL OK, and every on-screen value matches it
- [ ] article (if requested): `article.md` with front matter (`title`, `description` ≤ 160 chars), headings from `##`,
      fenced code with a language, Mermaid diagrams per the mermaid-diagrams skill, each checked by rendering
- [ ] `parity.md` (if there's an article): `L# | article heading | video scene + narration keys | ✓`
- [ ] Checkpoint 2 written; progress.md says READY (480p)

`video.py` header:

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # repo root: components.py, project.py
from components import *
```

## 5. Final report (about 30 lines)

```
STATUS: READY (480p) | PARTIAL | BLOCKED: <reason>
<slug>:
  480p: <path> (<duration>)
  QA: overlaps <n>, readability <n>, OVERRUN <n>; trace check <ALL OK|n/a>
  article: <path, n diagrams checked> | none
  sheets: <dir>
  narration changes: <key: old → new> | none
  open issues: <list> | none
shared-file requests: <list> | none
```
