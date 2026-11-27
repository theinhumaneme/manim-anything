# Onboarding: from a fresh clone to your first video

Welcome to **manim-anything**. This guide is the hands-on path: what to do first, second and third, what you
should see after each step, and what to do when you don't. It's written for a person, or for a coding agent
working for one. Budget one sitting: about an hour to set up and render the example, then an afternoon for
your own first video.

`README.md` and `docs/` are the reference. This guide points to them wherever a topic gets deep.

**Contents**

1. [Orientation (5 minutes)](#1-orientation-5-minutes)
2. [Set up your machine](#2-set-up-your-machine)
3. [Your first render: the Memento example](#3-your-first-render-the-memento-example)
4. [Anatomy of a project](#4-anatomy-of-a-project)
5. [Make your own first video](#5-make-your-own-first-video)
6. [Working with AI agents](#6-working-with-ai-agents)
7. [The ten mistakes everyone makes first](#7-the-ten-mistakes-everyone-makes-first)
8. [Daily workflow cheat-sheet](#8-daily-workflow-cheat-sheet)
9. [Where to go next](#9-where-to-go-next)

---

## 1. Orientation (5 minutes)

### What you'll be able to make

A narrated, animated explainer on almost any topic you can tell with diagrams, text, code and maths. The two
examples that ship with the repo show the range:

| Example | What it is | Length |
|---|---|---|
| `projects/memento-pattern/` | a design-pattern explainer with Java code, an analogy (a coat check) and a running example (a platform game) | 8:16, 13 scenes, 60 clips |
| `projects/bellman-ford-dp/` | an algorithm walkthrough with maths (MathTex), a step-by-step table and a script that checks the trace | 11:48, 10 scenes, 73 clips |

Every video comes out as a 4K master with SRT and WebVTT captions and a poster frame. If you want one, you also
get an article (`article.md`, plain Markdown with Mermaid diagrams) that tells the same story.

### The mental model

One idea flows through six stages. Each stage reads the previous stage's file, so you always know where to make
a change:

```
 outline.md ──► script.md ──► voice ──► scenes.md + video.py ──► 480p checks ──► 4K export
 (the story,    (narration    (Qwen3-TTS  (layouts, then Manim     (contact sheets,  (master, captions,
  sections       lines + cue   speaks,     code that waits for     overlap and       poster)
  L1…Ln)         words for     Qwen3-ASR   each cue word)          readability
                 each visual)  checks)                             checks)
```

The key idea is the **cue word**. In `script.md`, every visual beat is tied to a word in the narration line
(`- @"campfire": a campfire appears`). After the voice step, a forced aligner knows exactly when each word is
spoken. `video.py` calls `self.beat(v, i)`, which waits until that word plays, so the picture lands on the word.
You never time anything by hand.

### Where things live

```
AGENTS.md            the rules for any agent working here (read it once even if you're a person)
PROGRESS.md          handover log: what's in flight; CATALOG.md: every finished project + "Already taken" analogies
LEARNINGS.md         every error already hit, and the fix that stuck
docs/style.md        the visual house style ("annotated notes") and its hard rules
components.py        theme + VoiceScene (clip and beat sync) + CodeBlock + all the style helpers
project.py           picks the active project from PROJECT=<slug>
render.sh            voice → render every scene in parallel → stitch      (PROJECT=<slug> ./render.sh l|m|h|k)
generate_voiceover.py / verify_voiceover.py    TTS / ASR + aligner
tools/               script gate, voice wrapper, locks, QA tools, contact sheets, export, captions, setup
projects/<slug>/     one video: brief, research, brainstorm, outline, script, scenes, video.py, article
.agents/skills/      skills for agents (writing-engine is the entry point for a new project)

Generated (gitignored): media/ (scene renders + logs), renders/ (stitched videos), exports/ (4K masters,
captions, posters), dev/ (contact sheets, QA stills, logs), projects/*/narration.py, cues.json, audio/
```

Three Python environments, never merged, because Manim, Qwen3-TTS and Qwen3-ASR pin conflicting versions of
torch and transformers:

| venv | Runs | Needs the gpu lock? |
|---|---|---|
| `.venv` | Manim, the QA tools, captions | only when called through `render.sh` |
| `.venv-tts` | `generate_voiceover.py` (Qwen3-TTS) | yes |
| `.venv-asr` | `verify_voiceover.py` (Qwen3-ASR + forced aligner) | yes |

`tools/script.py` and `project.py` use only the standard library, so plain `python3` runs them.

---


**See it in action first.** [patternsmith.pages.dev](https://patternsmith.pages.dev/) and
[cs5010.pages.dev](https://cs5010.pages.dev/) are two live sites whose videos and articles were made with this
pipeline. Watch one or two to see what a finished project looks like before you build your own.

## 2. Set up your machine

Get the code first:

```bash
git clone https://github.com/theinhumaneme/manim-anything.git
cd manim-anything
```

You need: Python 3.12, [uv](https://docs.astral.sh/uv/), ffmpeg/ffprobe, **a TeX distribution with `latex` and
`dvisvgm`**, and optionally Node.js (to install the third-party agent skills) and `sox` (it silences a harmless
qwen-tts warning). Pick **Path A** (Nix) or **Path B** (manual).

> **Required: a TeX distribution (LaTeX).** manim-anything won't run without one. Manim compiles every `Tex`,
> `MathTex`, brace and maths label through `latex` and converts it with `dvisvgm`, so you need both commands on
> your `PATH`. Any of these works:
> - **Nix:** `nix develop` provides it (TeX Live with the packages Manim needs).
> - **macOS:** MacTeX (`brew install --cask mactex-no-gui`), or the smaller BasicTeX plus the packages listed below.
> - **Debian/Ubuntu:** `texlive-latex-extra`, `texlive-fonts-extra` and `dvisvgm`.
> - **Windows/other:** TeX Live or MiKTeX, as long as `latex` and `dvisvgm` run from your shell.
>
> Check it with `latex --version && dvisvgm --version`. `tools/setup.sh --check` reports `MISSING latex` or
> `MISSING dvisvgm` until both are found.


### Path A: Nix

1. Enter the dev shell. It provides Python 3.12, uv, ffmpeg, LaTeX, Node and the fonts (`flake.nix`):

   ```bash
   cd manim-anything            # your clone
   nix develop                  # or, with direnv: `direnv allow` once (.envrc contains `use flake`)
   ```

   You should see: `manim-anything dev shell: python 3.12.x, uv 0.x, ffmpeg, LaTeX, node`, followed on a first
   visit by `first time here? run: tools/setup.sh`.

2. Create the three environments from the pinned requirements:

   ```bash
   tools/setup.sh
   ```

   You should see `create .venv (Python 3.12)` and then `synced .venv <- requirements/manim.txt`, and the same for
   `.venv-tts` and `.venv-asr`, ending with `== Done`. Inside the Nix shell, uv uses Nix's Python and never
   downloads its own (`UV_PYTHON_DOWNLOADS=never`).

On Linux the shell also sets `LD_LIBRARY_PATH` for the PyPI wheels, a fontconfig file that includes the repo
fonts and Charis SIL, and `MA_FONT_SERIF="Charis SIL"`.

### Path B: manual, macOS

```bash
brew install uv ffmpeg
brew install --cask mactex-no-gui        # full TeX (large); or BasicTeX + tlmgr, see below
brew install node sox                    # optional: node for --skills, sox to silence a warning
tools/setup.sh
```

- MacTeX installs into `/Library/TeX/texbin`. New terminal windows pick that up. In an old shell, or in an
  agent's shell that never ran your profile, `tools/setup.sh --check` can still report `MISSING latex`. Fix it with
  `export PATH="/Library/TeX/texbin:$PATH"`.
- BasicTeX is smaller, but you then add the packages Manim's templates use. The list in `flake.nix` is the
  reference: `sudo tlmgr install standalone preview doublestroke relsize everysel setspace rsfs calligra wasysym
  ragged2e physics mathastext dvisvgm babel-english`.
- The serif font is **Charter**, which ships with macOS. Nothing to do.

### Path B: manual, Debian/Ubuntu

```bash
sudo apt install ffmpeg texlive-latex-extra texlive-fonts-extra dvisvgm libcairo2-dev libpango1.0-dev
# uv: see https://docs.astral.sh/uv/ ; optional: sudo apt install nodejs npm sox
sudo apt install fonts-sil-charis        # the open-licence near-twin of Charter
export MA_FONT_SERIF="Charis SIL"        # put this in your shell profile
tools/setup.sh
```

`components.py` reads `MA_FONT_SERIF` for every serif title, heading, caption and margin note (the default is
`Charter`). Set it to any installed serif if you want another one.

> The pins were frozen on macOS. The two macOS-only packages (`pyobjc-core`, `pyobjc-framework-cocoa`) carry a
> `sys_platform == "darwin"` marker, so Linux installs skip them. If another pin has no wheel for your platform,
> install the file without that line and tell the maintainer.

### Confirm the setup

```bash
tools/setup.sh --check
```

This only reports and changes nothing. You should see `ok` for `uv`, `ffmpeg`, `ffprobe`, `latex`, `dvisvgm`
and the three venvs:

```
== System tools
  ok      uv
  ok      ffmpeg
  ok      ffprobe
  ok      latex
  ok      dvisvgm
  ...
== Python environments
  ok      .venv (Python 3.12.x)
  ok      .venv-tts (Python 3.12.x)
  ok      .venv-asr (Python 3.12.x)
```

`absent npx` and `absent sox` are fine (both optional). `MISSING latex` or `MISSING dvisvgm` is not: install a TeX
distribution (see the box above) before going further.

### Download the three models (once)

The voice step runs **offline** (`HF_HUB_OFFLINE=1`) from your local Hugging Face cache, so download the models
once, on a network:

```bash
.venv-tts/bin/hf download Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice   # narration (speaker "aiden")
.venv-asr/bin/hf download Qwen/Qwen3-ASR-1.7B                    # speech check
.venv-asr/bin/hf download Qwen/Qwen3-ForcedAligner-0.6B          # word timings for cue words
```

They land in `~/.cache/huggingface/hub/` (about 4.2 GB, 4.4 GB and 1.7 GB). They run on Apple Silicon (MPS),
CUDA or CPU. `QWEN_TTS_MODEL` overrides the TTS model id if you want to try another one.

### Agent skills (optional, for agents)

The repo's own skills (`writing-engine`, `mermaid-diagrams` and the troubleshooting skills) are committed in
`.agents/skills/`. Four third-party skills are pinned in `skills-lock.json`, but they aren't committed:
`manim-composer`, `manimce-best-practices`, `manimgl-best-practices` and `article-writing`. Install them with
Node:

```bash
tools/setup.sh --skills          # runs: npx --yes skills experimental_install
# or directly:
npx skills experimental_install
npx skills experimental_install -a codex -a cursor    # also link them for specific agents
npx skills list                                        # installed vs the lock
```

### Disk and memory

- **Disk:** about 10 GB of models, about 3 GB of venvs (`.venv` ~0.3 GB, `.venv-tts` ~1.4 GB, `.venv-asr`
  ~1.3 GB), a full LaTeX install, and renders. A project's 4K scene files plus its master can run to several
  hundred MB.
- **Memory:** only one Qwen model fits at a time on a 24 GB machine. That's why every TTS, ASR and `render.sh`
  run goes through the **gpu lock**:

  ```bash
  tools/with-lock.sh gpu <command…>     # waits for the lock, runs, releases; a stale lock breaks itself
  cat /tmp/manim-anything-lock-gpu/*    # who holds it right now (pid, command)
  ```

  While someone else holds the lock you'll see
  `[with-lock] waiting for 'gpu' (held by pid …)` every 15 s. That's normal: wait. Never kill a process you
  didn't start, and never delete a lock you don't hold.

---

## 3. Your first render: the Memento example

You'll build the example's narration, voice it, render one scene, then the whole video at 480p, and check it
the way a reviewer would. Commands run from the repo root.

**What needs what:**

| Step | Models? | gpu lock? | Typical time |
|---|---|---|---|
| 1. `tools/script.py check` / `build` | no | no | instant |
| 2. silent 480p scene render (optional) | no | no | seconds |
| 3. voice step | yes (TTS, ASR, aligner) | yes | a fresh clone synthesizes all 60 clips: roughly real time for TTS (≈ 8 min of speech) plus a few minutes of ASR |
| 4. one scene at 480p | no | no | seconds |
| 5. `render.sh l` | yes (it runs the voice step first; cached clips are skipped) | yes | about a minute once the voice is cached |
| 6. contact sheets + QA | no | no | seconds |

### Step 1: build the narration from the script

```bash
python3 tools/script.py check memento-pattern
```

You should see the scene table and a clean result:

```
memento-pattern: 13 scenes, 60 clips, 1167 words, about 8.x min of video
  S1Hook                   4 clips  ...
  ...
  S13Recap                 4 clips    54 words  ~   25s  L13
warn  s4_b (script.md:102): two-word number 'ninety nine': ASR may write digits; prefer single-word numbers
0 errors, 1 warnings
```

That one warning is expected: the script already maps `999` in its `numbers:` front matter. Now build:

```bash
python3 tools/script.py build memento-pattern
```

You should see `wrote projects/memento-pattern/narration.py (60 clips) and cues.json`. Both files are
**generated**: never edit them. Edit `script.md` and rebuild.

*If this fails:* `build refused: fix the errors above` means `check` found an error; the message names the
clip and the `script.md` line.

### Step 2 (optional): a silent render, before any models

`VoiceScene` doesn't need audio. With no `audio/manifest.json` it estimates each clip from its word count
(2.6 words per second), so you can check layouts while the models download or the gpu lock is busy:

```bash
.venv/bin/manim -ql --disable_caching --media_dir media/memento-pattern projects/memento-pattern/video.py S1Hook
```

The timing is approximate and there's no sound, but the layout is real.

### Step 3: the voice step (models + gpu lock)

```bash
PROJECT=memento-pattern tools/with-lock.sh gpu tools/voice.sh
```

Or use the guarded version, which restarts the run if TTS stalls (recommended; see mistake 10):

```bash
python3 tools/voice_guard.py memento-pattern        # log: dev/voice-memento-pattern.log
```

What happens: `generate_voiceover.py` synthesizes every new or changed clip (one take each, cached by a hash of
the text and voice settings). Then `verify_voiceover.py --pick` transcribes each take with Qwen3-ASR, aligns
it with the forced aligner, and copies the best take to `projects/memento-pattern/audio/<key>.wav`. Failing
clips get up to two re-take rounds.

You should see, in order:

```
60 clips x 1 take(s)
Loading Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice on mps ...
[1/60] s1_a: takes [...] in ...s
...
[60/60] s13_d: takes [...] in ...s
Done. Total narration (provisional): 7.x min
60/60 clips match the script (threshold ...).
VOICE DONE
```

`voice.sh` shows only the summary from the ASR pass, plus `BAD` lines and their details if any clip fails. On a
second run with nothing changed, the first line is `All clips up to date.`

*If this fails:*
- `OfflineModeIsEnabled` or a "not found" error for a model means it isn't downloaded yet (see section 2).
- A `BAD` line with `replace: '…' -> '…'` is an ASR disagreement. Section 7, mistake 9, explains how to read it.
- `WARNING: still flagged after re-takes, using best take: …` means the run finished, but the clips listed need
  a look. Load the `voice-troubleshooting` skill, or see `docs/voice.md`.
- No new `[n/N]` line for minutes: TTS hung. `voice_guard.py` handles this; see mistake 10.

### Step 4: render one scene at 480p

```bash
.venv/bin/manim -ql --disable_caching --media_dir media/memento-pattern projects/memento-pattern/video.py S1Hook
```

You should see Manim's progress, then `File ready at '…/media/memento-pattern/videos/video/480p15/S1Hook.mp4'`
and `Rendered S1Hook / Played 25 animations`. The project is inferred from the path, so `PROJECT=` is optional
here. To see sync timings, prefix it with `VOICE_DEBUG=1`. Each clip then prints a line like
`VOICE s1_a: start=… clip=… anim=…`, plus `OVERRUN` if the animation runs past the clip, and each cue prints
`CUE s1_a: 'campfire'#1 at …s` (with `LATE x.xxs` if it fired late).

### Step 5: the whole video at 480p

```bash
VOICE_DEBUG=1 PROJECT=memento-pattern tools/with-lock.sh gpu ./render.sh l
```

`render.sh` runs the voice step (everything cached now), renders every scene in `SCENES` in parallel (staggered
by 2 s), logs each one to `media/memento-pattern/log_<Scene>.txt`, and stitches them. You should end on:

```
Wrote renders/memento-pattern_480p15.mp4 (49x.xxs)
```

That's about 8 minutes 16 seconds. Open it and watch a minute.

Then check sync across all scenes:

```bash
grep -h OVERRUN media/memento-pattern/log_*.txt       # ideally prints nothing
```

*If this fails:* `A scene failed - see media/memento-pattern/log_*.txt`. Find the failing scene and line:

```bash
for f in media/memento-pattern/log_*.txt; do grep -q "File ready" $f || { echo "== $f"; grep -B3 Error $f; }; done
grep -n "❱" media/memento-pattern/log_S7ShallowDeep.txt      # the failing source line (example scene name)
```

If the error is `FileNotFoundError …/texts/*.svg` or "does not support converting .dvi files to SVG", that's the
parallel-render cache race. Re-render that scene alone with `manim -ql` and run `render.sh l` again.

### Step 6: look at it, then run the QA checks

**Contact sheets first.** One per scene: 20 frames spread evenly over the scene, tiled 4 across and 5 down.

```bash
tools/sheet.sh memento-pattern S1Hook
# -> dev/sheets/memento-pattern/S1Hook.png (30.39…s, one frame every 1.49…s)
for s in S1Hook S2CoatCheck S3Naive S4WhyItBreaks S5Insight S6Build S7ShallowDeep S8Anatomy S9Cost \
         S10Editor S11MixUp S12WhenNot S13Recap; do tools/sheet.sh memento-pattern $s; done
```

Open every sheet. For S1Hook you should see the campfire and the player on the level strip, the state card
top right, the `Game` chip, the dashed `?` box with the eye, and finally the title card "Memento / *Keep the
ticket, not the coat.*" on flat off-black. **What good looks like:**

- everything inside the frame, with a visible margin on the right and bottom edges;
- nothing sitting on the faint corner mark (bottom right);
- no text on top of other text, every word readable at this small size;
- gold used only for annotations; coral means "bad", green means "fixed";
- code shows `>=` and `->`, never `≥` or `→` ligatures.

**Then the two automated checks** (no rendering; they replay the scene logic in Manim's skip mode). Both must
print 0:

```bash
.venv/bin/python tools/check-overlaps.py memento-pattern      # text on text/code held >= 0.3 s
.venv/bin/python tools/check-readability.py memento-pattern   # prose shown < 0.3 s per word (min 0.8 s)
```

You should see `0 overlap(s) across 13 scene(s) (held >= 0.3s)` and
`0 text block(s) flagged across 13 scene(s) (rule: 0.3s/word, min 0.8s)`. You can name scenes to check only
some: `… check-overlaps.py memento-pattern S1Hook`.

**Transition stills** catch one- or two-frame collisions that evenly spaced sheets miss:

```bash
.venv/bin/python tools/transition-stills.py memento-pattern S1Hook
# -> S1Hook: 33 stills from 12 plays -> 2 sheet(s) in dev/qa/memento-pattern/stills/
```

Each tile is labelled with its time, play number, animations and narration key. Look for double exposures and
exits that haven't cleared before the next entry.

> The tools can't see `MathTex`, frame-edge clipping or ligatures. A 0/0 result is necessary, not sufficient:
> the sheets are the real check.

You've now done the whole check loop. The 4K export (`tools/export-all.sh`) is covered in section 5, step 13.

---

## 4. Anatomy of a project

Here's `projects/memento-pattern/`, file by file, in the order the files get written:

| File | What it's for | Who writes it | You edit it? |
|---|---|---|---|
| `brief.md` | audience, length, outputs, what the viewer can do afterwards, "Already taken" analogies to avoid | writing engine, phase 1 | yes |
| `research.md` | every factual claim, **each with a source**; misconceptions; the commonly confused neighbour idea | phase 2 | yes |
| `brainstorm.md` | 3+ hooks, 3+ analogies (scored), examples, catchphrase candidates, the key insight, and the choice | phase 3 | yes |
| `outline.md` | **the single source of truth**: sections `L1…Ln`, each with Point, Analogy, Example, Code, Visual, Takeaway; the exact code | phase 4 | yes |
| `script.md` | scenes → clips → beats: the narration lines and the cue word for every visual | phase 5 | **yes: this is where narration changes happen** |
| `narration.py` | `NARRATION = {key: text}`, speaker, instruct, `NUMBERS` | `tools/script.py build` | **no (generated)** |
| `cues.json` | the beats per clip, plus `_scenes` | `tools/script.py build` | **no (generated)** |
| `audio/` | picked clips `<key>.wav`, `manifest.json` (durations, scores, word timings), `cand/` (every take), `retake.txt` | voice step | no |
| `scenes.md` | layouts only: positions, sizes, colours, which helpers. The story is fixed by the script | manim-composer skill | yes |
| `video.py` | the Manim scenes: one `with self.voice(key)` per clip, one beat call per scripted beat; `SCENES` sets the order | you / an agent | yes |
| `article.md` | optional article with front matter (`title`, `description`), the same story and byte-identical code | mermaid-diagrams + article-writing skills | yes |
| `check_trace.py` | (bellman-ford-dp only) runs the exact code on the exact input shown and asserts every on-screen value | you | yes |

### How a clip looks in `script.md`

The front matter sets the voice. Each `##` is a Manim scene (class name · title), `L:` says which outline
sections it delivers, each `###` is one narration clip, `>` is the spoken line, and each `- @"cue":` line is a
visual beat. From `projects/memento-pattern/script.md`:

```markdown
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
> In a platform game, you reach a campfire, and the game remembers. Die three rooms later, and you wake up at the campfire, with the same health, the same spot, the same bag of items.
- @"campfire": a level strip with a campfire (sand) and the player figure beside it
- @"remembers": a state card "position · health · bag" appears (periwinkle)
- @"Die": the figure at the far end of the strip gets a coral cross
- @"wake up": the figure is back at the campfire (green)
on-screen: position · health · bag
```

The cue is a word or phrase from that line, or `@start` / `@end`. `"word"#2` means its second occurrence.
`on-screen:` lists every label the viewer has to read, so the readability budget can be checked.

### How the same clip looks in `video.py`

Memento's scenes subclass a project-local `Lesson(VoiceScene)` whose `self.nb(v)` ("next beat") calls
`self.beat(v, i)` with an automatic counter, so the code order matches the script order. Here's the clip
above, from `projects/memento-pattern/video.py`:

```python
class S1Hook(Lesson):
    show_mark = False

    def construct(self):
        ground = Line([-6.2, -0.9, 0], [1.4, -0.9, 0]).set_stroke(DIM, 3)
        ticks = VGroup(*[Line([x, -0.9, 0], [x, -0.6, 0]).set_stroke(DIM, 3) for x in (-3.0, -0.6, 1.4)])
        fire = campfire(1.3).move_to([-5.2, -0.2, 0])
        pl = person(FG, 1.8).move_to([-4.0, -0.2, 0])
        card = field_card("state", ["position  12", "health    80", "bag       sword"], C_GAME, w=3.6)
        card.move_to([4.5, 1.4, 0])
        with self.voice("s1_a") as v:
            self.nb(v)
            self.play(Create(ground), Create(ticks), FadeIn(fire, shift=RISE), FadeIn(pl, shift=RISE), run_time=0.9)
            self.nb(v)
            self.play(FadeIn(card, shift=RISE), run_time=0.6)
            self.nb(v)
            self.play(pl.animate.move_to([0.8, -0.2, 0]), run_time=0.8)
            xx = cross(44, C_BAD).move_to([0.8, 0.55, 0])
            self.play(FadeIn(xx, shift=RISE), run_time=0.3)
            self.nb(v)
            pl2 = person(C_GOOD, 1.8).move_to([-4.0, -0.2, 0])
            self.play(FadeOut(pl), FadeOut(xx), FadeIn(pl2, shift=RISE), run_time=0.6)
```

Four beats in the script, four `self.nb(v)` calls in the code. Build objects first, then animate them inside
the voice block. The block waits out the rest of the clip (plus a 0.45 s pad) on its own.

What `VoiceScene` gives you (`components.py`):

- `with self.voice(key) as v:` plays `audio/<key>.wav`, or estimates the length from the word count if there's no
  audio yet;
- `self.beat(v, i)` waits for the i-th scripted beat of this clip (0-based, from `cues.json`);
- `self.wait_word(v, "phrase", nth=1)` is the direct form;
- `VOICE_DEBUG=1` prints `VOICE …`/`CUE …` lines, including `OVERRUN` and `LATE`.

### Other things worth noticing in the examples

- Code strings are module constants (`CODE_SAVE`, `CODE_RESTORE`, …) copied **byte for byte** from
  `outline.md`. The article copies them too. Never retype code.
- `memento-pattern/scenes.md` is a one-table layout plan per scene, plus the colour roles (Game C1, memento C4
  lilac, SaveSlots C5 teal, bug coral, fix green).
- `python3 projects/bellman-ford-dp/check_trace.py` runs the algorithm on the on-screen graph and ends with
  `ALL OK`. Every algorithm project needs one (the `algorithm-trace-check` skill).

---

## 5. Make your own first video

We'll walk through a small made-up project, **"The Fencepost Error"**, end to end. It's two scenes and about
30 seconds long. The starter `script.md` and `video.py` below were verified against `tools/script.py check`
and the QA tools, so copy them as a starting point.

With an agent, most of steps 1–6 are one instruction: *"Use the writing-engine skill to make a 30-second video on
the fencepost error, video only, Python code, audience: beginners."* The agent works through the phases on its
own and asks you for one approval at the end. By hand, follow the same phases with the templates in
`.agents/skills/writing-engine/templates/`.

### Step 0: decide, and check what exists

Answer the "Before you start" questions in `AGENTS.md`: outputs (video only, or video + article), audience,
target length, code language, whether you also want a 1080p copy, and any examples or analogies you insist on.
Then:

```bash
ls projects/ && grep -n "Already taken" -A8 CATALOG.md
mkdir -p projects/fencepost-error
```

Your analogy, example and catchphrase must not appear in **Already taken**.

### Step 1: brief (`brief.md`)

Copy `.agents/skills/writing-engine/templates/brief.md` and fill it in. The most important line is "After
watching, the viewer can: …". For us: *count the items in a range correctly, and spot `range(1, 10)` stopping
at 9.*

### Step 2: research (`research.md`), with sources

Every factual statement the narration makes goes in the claims table, **with a source**. An empty Source cell
fails the gate. If you can't source a claim, cut it.

```markdown
# Research: The Fencepost Error

## Claims (every factual statement the lesson makes; empty Source = the checker fails)

| Claim | Where it's used (L#) | Source |
|---|---|---|
| A straight fence of ten sections needs eleven posts (one more post than gaps) | L1 | counted on the drawing: posts at 0, 1, ..., 10 |
| `range(1, 10)` yields 1 to 9: the stop value is excluded | L2 | docs.python.org/3/library/stdtypes.html#range ("r[i] < stop"); ran `python3 -c "print(list(range(1, 10)))"` → `[1, ..., 9]` |

## Misconceptions to address

- "Ten sections, ten posts." → count the posts, not the gaps.

## Commonly confused with

- Off-by-one in general: the fencepost error is the case where you count the gaps but need the posts.
```

Notice what's *not* in the script: "most people say ten". That would be a claim about people that needs a
source, so the script says "the quick answer is ten" instead.

### Step 3: brainstorm (`brainstorm.md`)

Write at least three hooks, three analogies scored for fit, familiarity, visual potential and freshness, two
running examples, two or three catchphrases and the key insight, then record your choice. Here: the hook is a
fence with ten sections; the insight is "the ends need a post too"; the catchphrase is *"Count the posts, not
the gaps."*

### Step 4: outline (`outline.md`)

One section per idea, each with the six fields. The code lives here, and everything else copies it:

````markdown
## L2: The same mistake in code

- **Point**: `range(stop)` excludes `stop`, so counting "one to ten" with `range(1, 10)` misses the last post.
- **Analogy**: the fence from L1.
- **Example**: planting posts one to ten.
- **Code**:
  ```python
  for post in range(1, 10):
      plant(post)
  for post in range(1, 11):
      plant(post)
  ```
- **Visual**: the code reveals; a margin note "stops before ten"; a green gutter bar on the fixed loop.
- **Takeaway**: Count the posts, not the gaps.
````

For longer topics, follow the house story shape in `docs/style.md`: hook, analogy, naive version, why it breaks,
key insight, build-up, a realistic second example, the commonly confused neighbour, when (not) to use it, recap.

### Step 5: script (`script.md`)

This minimal two-scene script passes the gate with 0 errors and 0 warnings:

```markdown
---
slug: fencepost-error
title: The Fencepost Error
target_minutes: 0.5
speaker: aiden
language: English
instruct: A friendly, clear tech educator explaining a programming idea. Warm and curious, moderate pace, natural pauses between sentences. Enunciate every word clearly and fully; do not swallow or skip words.
numbers: {"10": "ten", "11": "eleven"}
---

## S1Hook · Ten sections, how many posts?
L: L1

### s1_a
> You are building a fence with ten sections. How many posts do you need?
- @start: a ground line
- @"ten sections": ten sections marked along the line
- @"posts": a gold question mark above the line
on-screen: ?

### s1_b
> The quick answer is ten. The right answer is eleven, because the fence needs a post at both ends.
- @"ten": chip "10" in coral
- @"eleven": eleven posts rise in; chip "11" in green
- @"both ends": pen circles around the first and the last post
on-screen: 10 · 11

## S2Code · The same mistake in code
L: L2

### s2_a
> Code makes the same mistake. In Python, a range from one to ten stops at nine.
- @start: section card "The same mistake in code"
- @"range": the code block CODE_RANGE reveals
- @"nine": margin note "stops before ten"
on-screen: The same mistake in code · stops before ten

### s2_b
> Count the posts, not the gaps. That is the whole fix.
- @"posts": gold gutter bar beside the corrected line
- @"whole fix": catchphrase "Count the posts, not the gaps." in serif
on-screen: Count the posts, not the gaps.
```

Writing rules the gate enforces: numbers are spelled out in spoken lines (`numbers:` maps the digits the ASR
may write back); no symbols such as `+ # / = % < >` in spoken lines; cue words must be spoken, in order; no
banned buzzwords ("let's dive", "game-changer", …). It warns about sentences over 28 words, clips over 48 words,
filler words, two-word numbers and a length more than 15 % off the target. See
`.agents/skills/writing-engine/references/voice.md` for writing for the ear.

### Step 6: the gate, then build

```bash
python3 tools/script.py check fencepost-error
```

You should see:

```
fencepost-error: 2 scenes, 4 clips, 60 words, about 0.5 min of video
  S1Hook                   2 clips    33 words  ~   15s  L1
  S2Code                   2 clips    27 words  ~   12s  L2
0 errors, 0 warnings
```

Fix every `ERROR`. Read every `warn`. When you're happy (this is the one approval point), build:

```bash
python3 tools/script.py build fencepost-error
# wrote projects/fencepost-error/narration.py (4 clips) and cues.json
```

### Step 7: voice

```bash
python3 tools/voice_guard.py fencepost-error
tail -5 dev/voice-fencepost-error.log           # ends with "4/4 clips match the script" and "VOICE DONE"
```

Do this as soon as the script is built, and write `scenes.md` and `video.py` while it runs (or while you wait
for the lock). An agent waits with one background loop:
`until grep -qE 'VOICE DONE|Traceback|STALL' dev/voice-fencepost-error.log; do sleep 30; done`.

### Step 8: `scenes.md`

Layouts only: where each thing sits, its size and colour, and which helper draws it. Agents use the
`manim-composer` skill. A starter:

```markdown
# The Fencepost Error: scenes (layouts only; the story and beats are fixed by script.md)

| Scene | Layout |
|---|---|
| S1Hook | ground line y = -1 from x = -6.2; 11 posts 1.04 apart; "?" gold above; chips "10" (coral) / "11" (green) stacked top right |
| S2Code | section card; CODE_RANGE left at x = -6.2, size 30; margin note right of line 0; green code_bar on lines 2-3; catchphrase serif 44 at y = -2.2 |

Colours: wrong count C3 coral, right count / fix C2 green, gold for the question mark and notes only.
```

### Step 9: `video.py`

This skeleton matches the script above beat for beat. It runs with the gate's cues, contains the layout guard
from `docs/style.md`, and passes both QA checks at 0:

```python
"""The Fencepost Error: a two-scene starter project (layouts in scenes.md, story in script.md)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # repo root: components.py, project.py
from components import *

X0 = -6.2                                   # left margin: the house layout is left-aligned
FW, FH = config.frame_width, config.frame_height

CODE_RANGE = """for post in range(1, 10):
    plant(post)
for post in range(1, 11):
    plant(post)"""                          # copied byte for byte from outline.md


def inside(m):
    """Layout guard from docs/style.md: inside the frame and clear of the corner mark."""
    assert m.get_right()[0] < FW / 2 - 0.4 and m.get_bottom()[1] > -FH / 2 + 0.6, m


class S1Hook(VoiceScene):
    def construct(self):
        ground = Line([X0, -1, 0], [4.2, -1, 0]).set_stroke(DIM, 3)
        xs = [X0 + i * 1.04 for i in range(11)]
        posts = VGroup(*[Line([x, -1, 0], [x, 0.2, 0]).set_stroke(FG, 4) for x in xs])
        with self.voice("s1_a") as v:
            self.beat(v, 0)                 # @start
            self.play(Create(ground), run_time=0.6)
            self.beat(v, 1)                 # @"ten sections"
            ticks = VGroup(*[Dot([x, -1, 0], radius=0.04, color=DIM) for x in xs])
            self.play(FadeIn(ticks, lag_ratio=0.1), run_time=0.8)
            self.beat(v, 2)                 # @"posts"
            q = S("?", 60, PEN).move_to([-1, 1.4, 0])
            self.play(FadeIn(q, shift=RISE), run_time=0.4)
        with self.voice("s1_b") as v:
            self.beat(v, 0)                 # @"ten"
            wrong = chip("10", C3, 30).move_to([5.3, 1.4, 0])
            inside(wrong)
            self.play(FadeOut(q), FadeIn(wrong, shift=RISE), run_time=0.5)
            self.beat(v, 1)                 # @"eleven"
            right = chip("11", C2, 30).next_to(wrong, DOWN, buff=0.3)
            inside(right)
            self.play(rise_in(*posts, run_time=0.8), FadeIn(right, shift=RISE))
            self.beat(v, 2)                 # @"both ends"
            self.play(draw(pen_circle(posts[0])), draw(pen_circle(posts[-1])))
        self.wait(0.5)
        self.play(slide_out(*self.mobjects))


class S2Code(VoiceScene):
    def construct(self):
        mark = corner_mark()
        self.add(mark)
        card = section_card("The same mistake in code")
        cb = CodeBlock(CODE_RANGE, font_size=30, language="python")
        cb.move_to([X0 + cb.width / 2, 0.8, 0])
        inside(cb)
        with self.voice("s2_a") as v:
            self.beat(v, 0)                 # @start
            self.play(rise_in(*card))
            self.wait(1.6)                  # reading hold: 0.3 s per word
            self.beat(v, 1)                 # @"range"
            self.play(slide_out(*card), reveal_code(cb))
            self.beat(v, 2)                 # @"nine"
            n = margin_note("stops before ten", 30).next_to(cb.lines[0], RIGHT, buff=0.6)
            inside(n)
            self.play(FadeIn(n, shift=RISE))
        with self.voice("s2_b") as v:
            self.beat(v, 0)                 # @"posts"
            self.play(draw(code_bar(cb, 2, 3, color=C2)))
            self.beat(v, 1)                 # @"whole fix"
            cp = S("Count the posts, not the gaps.", 44, FG, bold=True)
            cp.move_to([X0 + cp.width / 2, -2.2, 0])
            inside(cp)
            self.play(Write(cp), run_time=0.8)
        self.wait(2.0)                      # the catchphrase stays up for its reading time


SCENES = ["S1Hook", "S2Code"]
```

Things to notice:

- The header block (the `sys.path` line and `from components import *`) is the same in every project.
- Straight marks on code (`code_bar`), hand-drawn marks on the diagram (`pen_circle`). That's the house rule.
- `CodeBlock(..., language="python")` takes any Pygments lexer; it turns ligatures off for you.
- A real lesson from writing this skeleton: with `self.wait(1.2)` at the end, `check-readability` flagged the
  catchphrase (`shown 1.73s < 1.80s needed (6 words)`). Six words need 1.8 s on screen, so the hold became 2.0 s.
- For bigger projects, copy the `Lesson` base class from `projects/memento-pattern/video.py` (`nb()`,
  `wipe()`, `section()`, automatic reading holds and the corner mark). The `manim-scene-craft` skill has the
  full helper catalogue.

### Step 10: check at 480p (repeat until clean)

```bash
.venv/bin/manim -ql --disable_caching --media_dir media/fencepost-error projects/fencepost-error/video.py S1Hook
VOICE_DEBUG=1 PROJECT=fencepost-error tools/with-lock.sh gpu ./render.sh l
grep -h OVERRUN media/fencepost-error/log_*.txt
tools/sheet.sh fencepost-error S1Hook && tools/sheet.sh fencepost-error S2Code
.venv/bin/python tools/check-overlaps.py fencepost-error
.venv/bin/python tools/check-readability.py fencepost-error
.venv/bin/python tools/transition-stills.py fencepost-error
```

Done means: the 480p video is in `renders/fencepost-error_480p15.mp4`; there's no `OVERRUN` on the catchphrase
clip (`s2_b`) and none over 1.5 s elsewhere; both checks print 0; and you've opened every sheet and the
transition stills. The `render-qa` skill has the full loop.

### Step 11: algorithm or maths project? Add a trace check

If your video shows computed values, write `projects/<slug>/check_trace.py` that runs the exact code shown on
the exact input shown and asserts every on-screen value (model: `projects/bellman-ford-dp/check_trace.py`,
which ends with `ALL OK`).

### Step 12: optional article

`projects/fencepost-error/article.md` with front matter (`title`, a `description` of at most 160 characters),
headings from `##`, fenced code with a language, the same story and byte-identical code, plus Mermaid diagrams
chosen with the `mermaid-diagrams` skill. Publishing it anywhere is up to you (the `publishing-articles` skill
helps).

### Step 13: the 4K export (once, at the end)

```bash
tools/export-all.sh fencepost-error
```

This renders 4K (`render.sh k` under the gpu lock), or reuses a fresh `renders/fencepost-error_2160p60.mp4`, and
then writes:

- `exports/fencepost-error_2160p60.mp4`: the master;
- `exports/fencepost-error.srt` and `.vtt`: captions, from `tools/captions.py`. The exact script text is
  placed by cross-correlating each clip with the master;
- `exports/fencepost-error-poster.jpg`: a frame 1.2 s before the end of the first scene (normally the title
  card).

Then check the master and look at the poster:

```bash
.venv/bin/python tools/check-master.py fencepost-error exports/fencepost-error_2160p60.mp4
```

Finally, **watch the whole 4K master yourself**, start to finish, with sound. You are the last check: the QA tools
and an agent's review catch a lot, but they can't hear a mispronounced word that ASR accepted, or judge whether the
story lands. Fix what you find at 480p, then export again.

Want a 1080p copy too? `PROJECT=fencepost-error tools/with-lock.sh gpu ./render.sh h` gives
`renders/fencepost-error_1080p60.mp4`. If a master ever goes missing but its 4K scenes still exist, rebuild it
in seconds with `tools/restitch.sh fencepost-error`, without re-rendering. The `export-and-delivery` skill
covers uploading, captions and posters.

### Step 14: record it

Add the project to `CATALOG.md`: a row in the **Projects** table, a block under **Per-project taste** (hook,
analogy, example, catchphrase, colours, arc), and its analogies and catchphrase under **Already taken**. If you
work with others, log the milestone in `PROGRESS.md`.

---

## 6. Working with AI agents

### How an agent should pick the project up

Point any agent (Claude Code, Codex, Cursor, Gemini CLI, …) at **`AGENTS.md`**. It's written for them: the models,
setup, pipeline, hard rules and skills. Claude Code also reads `CLAUDE.md`, which adds the Claude-specific parts.
Every session starts by reading `PROGRESS.md`, and if `projects/<slug>/progress.md` exists, the agent resumes
from its first unchecked step instead of starting over. If your agent can't load skills, tell it to open the
`SKILL.md` files in `.agents/skills/` and follow them as instructions.

Good first prompts:

- *"Read AGENTS.md. Then use the writing-engine skill to make a video on <topic> for <audience>, about <N>
  minutes, video only, code in <language>."*
- *"Resume projects/<slug>/ from its progress.md. Finish it, don't restart it. Stop at 480p."*

### Supervisor and workhorse

For anything bigger than one small video, split the work. A strong **supervisor** model settles the facts, writes
the brief, reviews at checkpoints and runs the final 4K export. A cheaper **workhorse** model does the bulk work:
script, voice, scenes, 480p renders, QA and the article.

| If the supervisor is | Use as the workhorse |
|---|---|
| Claude Opus | Claude Sonnet: `Agent(subagent_type="project-worker")` (`.claude/agents/project-worker.md`, `model: sonnet`) |
| Sol | Terra |
| another vendor's top model | that vendor's mid-tier coding model |

With an agent other than Claude Code, start the worker with *"Follow `docs/worker-rules.md` as your standing
rules."* and paste the brief.

### Writing a brief

Use **`docs/brief-template.md`**: copy the block, fill it in, delete nothing. The habits that matter most (from
28 projects, `LEARNINGS.md` "Round 4"):

1. **Write the facts file first**, `dev/<slug>-facts.md`: every number, count and API behaviour, with a source. The
   only factual errors workers made were in projects without one.
2. **Name the analogy and the running example yourself**, checked against `CATALOG.md` "Already taken".
3. **State hard limits as numbers**: the word range (for example 1,150–1,250 words for 7.5–8.5 minutes), zero
   OVERRUN on catchphrase clips, ≤ 1.5 s elsewhere, and the geometric layout asserts.
4. One agent per task by default. Run parallel jobs only at the count the user sets, and do 4K exports last,
   in one batch.

The worker's standing rules, definition of done and report format are in **`docs/worker-rules.md`**. Point to it;
don't paste it.

### Checkpoints and review

- **Checkpoint 1 (voice):** every clip passes ASR. The worker lists every narration change (old → new). Check
  that each one keeps the meaning.
- **Checkpoint 2 (480p):** the 480p video, QA and article are done. Now **open every contact sheet yourself**.
  Workers follow precise instructions well but miss what they have to *see*: the right edge, the bottom-right
  corner mark, ligatures in code chips, leader lines near code. Also check that the sheets are newer than the
  last render (`ls -lt dev/sheets/<slug>/`), re-run both QA checks, `grep -h OVERRUN media/<slug>/log_*.txt`, and
  read every narration line against the facts file.
- **Fixes:** one message, with file, scene, clip key, the exact new value, the minimal re-render and the proof.
  The fix-message, pause and resume templates are at the end of `docs/brief-template.md`. The
  `supervising-workers` skill covers the whole loop.

A relayed "the user said yes" from a sub-agent isn't the user's approval. Commits, installs, pushes, uploads and
publishing always need the user's own yes.

---

## 7. The ten mistakes everyone makes first

Each one cost a real project time (details in `LEARNINGS.md`).

1. **Rendering 4K (or 1080p) to check a change.** 4K takes about 8 times as long and holds the gpu lock for 10–20
   minutes, blocking everyone's voice runs.
   **Fix:** iterate with `manim -ql` and `./render.sh l` only. Run `tools/export-all.sh` once, at the end.

2. **Skipping the gpu lock, or running too many renders.** Two TTS/ASR models at once don't fit in 24 GB, and more
   than three parallel `manim` processes race on the text-SVG cache (`FileNotFoundError …/texts/*.svg`).
   **Fix:** wrap every `voice.sh` and `render.sh` run in `tools/with-lock.sh gpu …` (`voice_guard.py` does it for
   you). Keep at most 3 `manim` processes. Re-render a cache-race failure alone.

3. **Editing `narration.py` instead of `script.md`.** The next `build` overwrites your change, and `cues.json` drifts
   from the narration.
   **Fix:** edit `script.md`, run `python3 tools/script.py build <slug>`, then the voice step. Only changed clips are
   re-synthesized.

4. **Trusting QA at 0/0 without opening the sheets.** The tools can't see `MathTex`, frame-edge clipping, the corner
   mark or ligatures. Ten of twenty review fixes were visual, and every one of those projects had QA at 0/0.
   **Fix:** run `tools/sheet.sh <slug> <Scene>` for every scene and open each sheet. Rebuild the sheets after the
   *final* render. Crop images taller than 1,600 px into pieces before judging them.

5. **Unsourced facts.** Plausible-sounding claims written from memory were the only factual errors in reviewed
   projects.
   **Fix:** every claim goes in `research.md` with a source (the gate fails empty sources), and algorithms get a
   `check_trace.py`. If you can't source it, cut it.

6. **Overrunning the catchphrase.** A `FadeIn(card)` plus a slow `Write(...)` ran 2.9 s inside a 1.8–2.4 s clip, so
   the punchline arrived late.
   **Fix:** play them together (`self.play(FadeIn(card), Write(cp), run_time=1.2)`) and check
   `VOICE_DEBUG=1 … ./render.sh l` then `grep -h OVERRUN media/<slug>/log_*.txt`. Catchphrase clips: zero OVERRUN.
   Other clips: ≤ 1.5 s.

7. **Clipping at the frame edge.** Recaps and right-hand panels were cut off at the right edge in six projects.
   **Fix:** assert it in code for every row, stack, chip group and right panel:
   `assert m.get_right()[0] < config.frame_width/2 - 0.4` and
   `assert m.get_bottom()[1] > -config.frame_height/2 + 0.6`. Stay at least 0.4 units clear of the corner mark.
   For recaps, use a vertical stack.

8. **Ligatures in code chips.** `C()` and `chip(...)` use JetBrains Mono with ligatures on, so `>=` shows as `≥`
   (also `==`, `!=`, `->`). Only `CodeBlock` turns them off.
   **Fix:** for code operators outside a `CodeBlock`, use
   `MarkupText('<span font_features="liga=0,calt=0">…</span>', font=FONT_CODE)` (escape `& < >`). Memento's
   `nolig()` helper does exactly this.

9. **Fighting ASR digit flags with re-takes.** The clip sounds fine, but it scores 0.85–0.96 on every take because
   the ASR writes `15th`, `90s` or `10` where the script says the words.
   **Fix:** read the diff (`BAD` lines show `replace: 'x' -> 'y'`) and add the spoken form to `numbers:` in
   `script.md` (`{"15th": "fifteenth", "90s": "nineties"}`). `build` again, then re-check the clip with
   `PROJECT=<slug> HF_HUB_OFFLINE=1 tools/with-lock.sh gpu .venv-asr/bin/python verify_voiceover.py <key>`. No
   re-synthesis is needed, because `NUMBERS` isn't part of the audio cache key. Stop re-taking after three
   identical scores. Spoken maths ("S sub i", single letters) is fragile: say the role ("the distance from the
   source") and keep the symbol on screen.

10. **Letting a TTS hang hold the lock.** A clip occasionally runs away and never finishes: no new `[n/N]` line for
    minutes, while the gpu lock blocks everyone.
    **Fix:** run the voice step through `python3 tools/voice_guard.py <slug>`. It kills a stall after 180 s and
    re-runs (finished clips are cached). If the same clip hangs twice, reword it. The culprit is usually a long
    list or a repeated phrase.

A bonus eleventh: **don't stitch videos by hand** with your own `ffmpeg -f concat`. `render.sh` (480p) and
`tools/restitch.sh` (4K) add an audio gap fill (`aresample=async=1`) that iPhones need, or the audio cuts out at
scene changes.

---

## 8. Daily workflow cheat-sheet

```bash
# ── session start ──
cat PROGRESS.md; ls projects/; cat projects/<slug>/progress.md 2>/dev/null
tools/setup.sh --check                                   # tools + venvs (changes nothing)

# ── writing ──
python3 tools/script.py check <slug>                     # gate: 0 errors (read the warnings)
python3 tools/script.py build <slug>                     # -> narration.py + cues.json (never edit those)

# ── voice (models + gpu lock) ──
python3 tools/voice_guard.py <slug>                      # guarded; log: dev/voice-<slug>.log, ends "VOICE DONE"
PROJECT=<slug> tools/with-lock.sh gpu tools/voice.sh     # the same, unguarded
PROJECT=<slug> HF_HUB_OFFLINE=1 tools/with-lock.sh gpu .venv-asr/bin/python verify_voiceover.py <key>   # re-check one clip
PROJECT=<slug> HF_HUB_OFFLINE=1 tools/with-lock.sh gpu .venv-asr/bin/python verify_voiceover.py --words  # refresh word timings

# ── 480p iteration ──
.venv/bin/manim -ql --disable_caching --media_dir media/<slug> projects/<slug>/video.py <Scene>   # one scene
VOICE_DEBUG=1 .venv/bin/manim -ql --disable_caching --media_dir media/<slug> projects/<slug>/video.py <Scene>
VOICE_DEBUG=1 PROJECT=<slug> tools/with-lock.sh gpu ./render.sh l        # whole video -> renders/<slug>_480p15.mp4
grep -h OVERRUN media/<slug>/log_*.txt                   # sync problems
grep -n "❱" media/<slug>/log_<Scene>.txt                 # the failing source line of a crashed scene

# ── QA ──
tools/sheet.sh <slug> <Scene>                            # -> dev/sheets/<slug>/<Scene>.png (open it!)
.venv/bin/python tools/check-overlaps.py <slug>          # must print 0
.venv/bin/python tools/check-readability.py <slug>       # must print 0
.venv/bin/python tools/transition-stills.py <slug>       # -> dev/qa/<slug>/stills/
python3 projects/<slug>/check_trace.py                   # algorithm projects: ALL OK

# ── final (once) ──
tools/export-all.sh <slug>                               # 4K master + .srt/.vtt + poster in exports/
.venv/bin/python tools/check-master.py <slug> exports/<slug>_2160p60.mp4
PROJECT=<slug> tools/with-lock.sh gpu ./render.sh h      # optional 1080p copy -> renders/<slug>_1080p60.mp4
tools/restitch.sh <slug>                                 # rebuild a lost master from existing 4K scenes

# ── locks ──
cat /tmp/manim-anything-lock-gpu/*                       # who holds the gpu lock
```

---

## 9. Where to go next

- **`README.md`**: the project overview for humans.
- **`docs/`**: the reference manual. Start at [`docs/README.md`](docs/README.md), then:
  - [`docs/pipeline.md`](docs/pipeline.md): every stage end to end
  - [`docs/writing.md`](docs/writing.md): the `script.md` format and the gate
  - [`docs/voice.md`](docs/voice.md): TTS, ASR, the aligner, re-takes, `numbers:`
  - [`docs/video.md`](docs/video.md): `VoiceScene`, beats and `components.py` helpers
  - [`docs/quality.md`](docs/quality.md): the 480p checks and what they miss
  - [`docs/export.md`](docs/export.md): 4K masters, captions and posters
  - [`docs/tools.md`](docs/tools.md): every script in `tools/`
  - [`docs/articles.md`](docs/articles.md): the optional article
  - [`docs/configuration.md`](docs/configuration.md): environment variables, `manim.cfg`, fonts
  - [`docs/extending.md`](docs/extending.md): new helpers, voices and project types
  - [`docs/style.md`](docs/style.md), [`docs/worker-rules.md`](docs/worker-rules.md) and
    [`docs/brief-template.md`](docs/brief-template.md)
- **`LEARNINGS.md`**: read the section that matches your problem before changing anything in the pipeline.
- **`CATALOG.md`**: the finished projects, their taste and the "Already taken" list.
- **Skills** in `.agents/skills/`: `writing-engine` (start here for every new project), `manim-scene-craft`
  (video.py), `render-qa` (the 480p loop), `voice-troubleshooting`, `algorithm-trace-check`,
  `export-and-delivery`, `supervising-workers`, `mermaid-diagrams`, `publishing-articles`, and the third-party
  `manim-composer`, `manimce-best-practices` and `article-writing`.

Have fun, and look at every sheet.
