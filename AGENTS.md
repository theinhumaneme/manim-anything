# AGENTS.md: working on manim-anything

This file is for **any coding agent** (Claude Code, Codex, Cursor, Gemini CLI, OpenCode, Copilot, …) picking this
repository up. It says what the project is, how to run it, and the rules that keep results consistent. Humans should
start with `README.md`; the details behind every section here are in `docs/`.

## What this project is

**manim-anything** turns a topic into a narrated, animated video: an explainer, a lesson, a walkthrough, a product
demo, anything that can be told with diagrams, text, code and maths. One shared outline produces:

1. a **video** (required): ManimCE animation, voiced by Qwen3-TTS, every clip checked by Qwen3-ASR, captions included;
2. an optional **article** (`article.md`, plain Markdown with Mermaid diagrams) that tells the same story, for
   readers. How it gets published (a website, a wiki, a PDF) is the user's business; nothing here assumes one.

Each video is a **project** in `projects/<slug>/`. Two finished examples ship with the repo:
`projects/memento-pattern/` (a design-pattern explainer, Java code) and `projects/bellman-ford-dp/` (an algorithm
walkthrough with maths, a step-by-step trace and a trace-correctness script).

## Read first, every session

| File | Why |
|---|---|
| `PROGRESS.md` | the handover log: what's in flight, what's next, what's waiting on the user. Keep it current. |
| `CATALOG.md` | every project made so far: house storytelling shape, colours, and the **Already taken** analogies. Read before a new outline. |
| `LEARNINGS.md` | every error already hit (TTS, ASR, Manim, encoding, agents) and the fix that stuck. Read before changing the pipeline. |
| `docs/style.md` | the visual house style and its hard rules. |
| `projects/<slug>/progress.md` | if it exists, you are resuming: continue from the first unchecked step. |

## Models

| Role | Model | Where | Notes |
|---|---|---|---|
| Narration (TTS) | **Qwen3-TTS 1.7B CustomVoice**: `Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice` | `generate_voiceover.py`, `.venv-tts` | speaker `aiden` by default; override the model with `QWEN_TTS_MODEL`. One take per new or changed clip, cached by text. |
| Speech check (ASR) | **Qwen3-ASR 1.7B**: `Qwen/Qwen3-ASR-1.7B` | `verify_voiceover.py`, `.venv-asr` | transcribes every take; the best take is picked; failures get re-takes. |
| Word timing | **Qwen3-ForcedAligner 0.6B**: `Qwen/Qwen3-ForcedAligner-0.6B` | `verify_voiceover.py`, `.venv-asr` | word start/end times, so animations land on spoken cue words. |

The models load from the local Hugging Face cache, and the voice step runs with `HF_HUB_OFFLINE=1`. On a new
machine, download the three models once before the first voice run (for example `.venv-tts/bin/hf download <id>`).
They run on Apple Silicon (MPS), CUDA or CPU. Only one model fits in memory at a time on a 24 GB machine, so
every voice or render run goes through the `gpu` lock (see "Locks").

## Setup

```bash
nix develop                 # optional: Python 3.12, uv, ffmpeg, LaTeX, Node, fonts (flake.nix); or install them yourself
tools/setup.sh              # creates .venv / .venv-tts / .venv-asr from requirements/*.txt (pinned)
tools/setup.sh --skills     # also installs the third-party agent skills from skills-lock.json (npx skills)
tools/setup.sh --check      # report what's missing, change nothing
```

**A TeX distribution is required** (`latex` and `dvisvgm` on `PATH`): Manim renders every `Tex`/`MathTex`, brace
and maths label through it. `nix develop` provides one; otherwise install TeX Live, MacTeX/BasicTeX or MiKTeX. If
`tools/setup.sh --check` says `MISSING latex` on macOS, try `export PATH="/Library/TeX/texbin:$PATH"` first.

Three separate virtual environments, never merged: `.venv` (Manim and the QA tools), `.venv-tts` (qwen-tts),
`.venv-asr` (qwen-asr). Their transformers/torch pins conflict. `project.py` is standard-library only so all three
can import it.

## The pipeline (one project)

```
topic ─► writing-engine skill: brief.md → research.md → brainstorm.md → outline.md → script.md
      ─► python3 tools/script.py check <slug>      quality gate: 0 errors
      ─► python3 tools/script.py build <slug>      narration.py + cues.json (generated; never edit them)
      ─► voice:  PROJECT=<slug> tools/with-lock.sh gpu tools/voice.sh     (or tools/voice_guard.py <slug>)
      ─► manim-composer skill: scenes.md (layouts only; the story is fixed by the script)
      ─► video.py: one `with self.voice(key) as v:` per clip, `self.beat(v, i)` per scripted beat
      ─► check at 480p:  PROJECT=<slug> tools/with-lock.sh gpu ./render.sh l      → renders/<slug>_480p15.mp4
         QA: tools/check-overlaps.py, tools/check-readability.py (both must print 0), tools/transition-stills.py,
             tools/sheet.sh <slug> <Scene> for every scene (look at every sheet)
      ─► final:  tools/export-all.sh <slug>      → exports/<slug>_2160p60.mp4 + .srt + .vtt + -poster.jpg
      ─► optional article.md (mermaid-diagrams skill), then add the project to CATALOG.md
```

Every command takes the project from `PROJECT=<slug>` (`LESSON=<slug>` still works as an alias). Full reference:
`docs/pipeline.md`; script format: `docs/writing.md`; voice: `docs/voice.md`; video code: `docs/video.md`;
checks: `docs/quality.md`; export: `docs/export.md`.

## Before you start (ask the user, once)

Ask only what you can't infer, one question per decision:
- **Outputs:** video only, or video + article.
- **Audience** and their starting point, **target length**, **language** of any code (Java, Python, …, or none).
- **Resolution:** the final export is 4K (2160p60) by default; ask whether a 1080p copy is also wanted.
- **Examples or analogies** the user wants (otherwise the writing engine proposes them).

Then work through the writing engine on your own. The user approves the script **once** at the end, unless they said
it's pre-approved. Confirm before anything outward-facing or hard to undo: installing tools, committing, pushing,
uploading or publishing.

## Outline and parity (non-negotiable when there's an article)

`projects/<slug>/outline.md` is the single source of truth: sections `L1 … Ln`, each with Point, Analogy, Example,
Code, Visual, Takeaway. The video and the article both derive from it:
- same section order, analogies, examples, names and catchphrases;
- **byte-identical code**: copy it from the outline, never retype it;
- the article may add depth (full listing, FAQ, references) but never contradicts or drops a point.

## Hard rules

- **Iterate at 480p only** (`./render.sh l` or `manim -ql`). Render 4K once, at the end (`tools/export-all.sh`). 4K costs
  ~8× the time and holds the gpu lock for 10–20 minutes.
- **Locks:** wrap every TTS/ASR/`render.sh` run in `tools/with-lock.sh gpu …`. Never kill a process you didn't start;
  never delete a lock you don't hold (stale locks break themselves).
- **At most 3 `manim` processes at once**: parallel renders race on the Tex/text-SVG cache. If one scene fails with
  `FileNotFoundError …/texts/*.svg` or "does not support converting .dvi files to SVG", re-render it alone.
- **Don't change an approved script's story.** Reword a line only to fix a voice/ASR failure, keep its meaning,
  and record the change (old → new) in progress.md.
- **Facts come from sources.** Every number, API behaviour and claim in the script is in `research.md` with a source
  (`tools/script.py` fails empty sources). If you can't source it, cut it. Paraphrase quotes unless fetched verbatim.
- **Algorithms need a trace check**: run the exact code shown on the exact input shown, and match every on-screen
  value to its output (see `projects/bellman-ford-dp/check_trace.py`).
- **House style** (`docs/style.md`): no `Indicate`/`Circumscribe`/`Wiggle`/`Flash`/`ShowPassingFlash`; straight marks on
  code; no moving camera; `focus()`/`unfocus()` for dimming; everything inside the frame and clear of the corner mark.
- **Look with your own eyes.** The QA tools can't see MathTex, frame-edge clipping or ligatures. Build a contact sheet
  for every scene and open it; crop tall images into pieces ≤ 1,600 px before judging them.
- **Verify, then claim.** Every "done" must come from a command run this session (`ls`, `ffprobe`, QA output).
- **The user watches the finished video.** Their watch-through of the 4K master is the final gate before anything is
  published. Hand it over with what you checked and anything you're unsure about (a clip that only passed on its
  best take, a borderline overrun), so they know where to look.
- **Shell hygiene:** start commands with `cd <repo> &&`; use literal paths (no variable `rm -rf`); keep each `sleep`
  under 120 s and wait for long jobs with a background `until grep -q 'VOICE DONE' log` loop.

## Supervisor and workhorse models (multi-agent work)

Bulk work (writing a script, voice, scenes, 480p renders, QA, the article) goes to a cheaper, capable **workhorse**
model. A stronger **supervisor** model settles the facts first, writes a complete brief, reviews at the checkpoints
and runs the final 4K export. This keeps token use down without losing quality.

| If the supervisor is | Use as the workhorse |
|---|---|
| Claude Opus | Claude Sonnet (`.claude/agents/project-worker.md` sets `model: sonnet`) |
| Sol | **Terra** |
| any other vendor's top model | that vendor's mid-tier coding model |

How to supervise well (measured over 28 projects; details in `LEARNINGS.md`, "Round 4"):
- Write a **facts file** (`dev/<slug>-facts.md`: every number, count and API behaviour, with sources) before the brief.
  The only factual errors workers made were in projects without one.
- Use `docs/brief-template.md` (it also has fix, pause and resume message templates). Name the analogy and the running example yourself (checked against
  `CATALOG.md` "Already taken"). For a series built in parallel, paste the same **series conventions** into each brief.
- Workers follow exact fixes reliably but miss things they have to *see*: frame-edge clipping, the corner mark,
  ligatures, catchphrase overruns. Brief geometric asserts, and open every contact sheet yourself at the review.
- Send fixes in one message: file, scene, clip key, the exact new value, the minimal re-render and the proof.
- Workers follow `docs/worker-rules.md` (standing rules + definition of done + report format).
- One agent per task by default; run parallel jobs only at the count the user sets. Final 4K exports go **last**,
  in one batch, when no job needs the gpu lock.

## Skills

Skills live in `.agents/skills/` (the shared location most agents read). Claude Code reads them through symlinks in
`.claude/skills/`.

| Skill | Source | Use it for |
|---|---|---|
| `writing-engine` | this repo | every new project: brief → research → brainstorm → outline → script → gate |
| `mermaid-diagrams` | this repo | diagrams in an optional `article.md` |
| `voice-troubleshooting` | this repo (from LEARNINGS) | BAD/collapsed clips, TTS hangs, ASR digit flags, rewording |
| `manim-scene-craft` | this repo (from LEARNINGS) | writing or fixing `video.py`: house-style helpers, sync, clipping, ligatures, tracebacks |
| `render-qa` | this repo (from LEARNINGS) | the 480p check loop, contact sheets, what the QA tools can't see, "done" |
| `export-and-delivery` | this repo (from LEARNINGS) | 4K export, restitch, check-master, captions, posters, encoding |
| `supervising-workers` | this repo (from LEARNINGS) | briefing, reviewing and resuming workhorse agents |
| `publishing-articles` | this repo (from LEARNINGS) | putting `article.md` and the video on any site (CSP, embeds, drafts, cross-links) |
| `algorithm-trace-check` | this repo (from LEARNINGS) | any project with a trace, table or computed values |
| `manim-composer` | `adithya-s-k/manim_skill` (third-party) | turning the script's beats into `scenes.md` layouts |
| `manimce-best-practices` | `adithya-s-k/manim_skill` | writing `video.py` (ManimCE APIs) |
| `manimgl-best-practices` | `adithya-s-k/manim_skill` | reference only (this repo uses ManimCE) |
| `article-writing` | `affaan-m/ECC` (third-party) | prose quality for `article.md` |

The learnings skills are condensed from `LEARNINGS.md`: load the one that matches the problem instead of reading the
whole file. Third-party skills are **not committed**. They're pinned in `skills-lock.json` and installed by the user:

```bash
npx skills experimental_install                        # restore everything in skills-lock.json (or: tools/setup.sh --skills)
npx skills experimental_install -a codex -a cursor     # also link them for specific agents
npx skills add adithya-s-k/manim_skill --skill manim-composer --skill manimce-best-practices   # add or re-add by hand
npx skills list                                        # what's installed vs the lock
```

If your agent can't load skills, open the `SKILL.md` files directly and follow them as instructions.

## Repository map

```
AGENTS.md  CLAUDE.md  README.md      agent onboarding / Claude-specific notes / human overview
PROGRESS.md  CATALOG.md  LEARNINGS.md handover log / project registry + taken analogies / errors and fixes
project.py                           resolves PROJECT=<slug> (stdlib only; imported by all three venvs)
components.py                        theme, VoiceScene (clip/beat sync), CodeBlock, house-style helpers
generate_voiceover.py  verify_voiceover.py    TTS / ASR + aligner
render.sh                            voice → parallel scene renders → stitch (PROJECT=<slug> ./render.sh l|m|h|k)
manim.cfg                            x264 CRF 16, preset slow, tune animation, BT.709
tools/                               script gate/build, voice, locks, QA, export, captions, setup (docs/tools.md)
projects/<slug>/                     one video: brief, research, brainstorm, outline, script, scenes, video.py, article.md
requirements/                        pinned packages for .venv / .venv-tts / .venv-asr
flake.nix  flake.lock  .envrc        Nix dev shell (`nix develop`, or direnv `use flake`)
fonts/                               Open Sans + JetBrains Mono with OFL licences
voices/                              optional voice-clone guide and test scripts (recordings are gitignored)
.agents/skills/  .claude/            skills (own + installed) / Claude Code agent definition and skill links
docs/                                full documentation
Generated, gitignored: media/ renders/ exports/ dev/ projects/*/{narration.py,cues.json,audio/} and the venvs
```
