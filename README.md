# manim-anything

Turn any topic into a narrated, animated video. You write (or let an agent write) a beat-by-beat script, and
the pipeline does the rest:
- animates it with **ManimCE**;
- voices it with **Qwen3-TTS**;
- checks every narration clip with **Qwen3-ASR** and a **forced aligner**, so each animation lands on the
  spoken word it belongs to;
- exports a 4K master with captions and a poster frame.

An optional Markdown article with Mermaid diagrams tells the same story for readers.

```
topic ─► writing-engine skill: brief → research → brainstorm → outline → script.md
      ─► tools/script.py check / build            quality gate → narration.py + cues.json
      ─► voice: Qwen3-TTS → Qwen3-ASR + ForcedAligner (best take, word timings, auto re-takes)
      ─► video.py: ManimCE scenes, one block per clip, one beat per cue word
      ─► 480p checks: sync report, overlap + readability checks, transition stills, contact sheets
      ─► tools/export-all.sh: 4K master + SRT/VTT captions + poster        (optional: article.md)
```

Two finished examples ship with the repo:

| Project | What it is |
|---|---|
| `projects/memento-pattern/` | a design-pattern explainer with Java code (13 scenes, 60 clips, 8:16) |
| `projects/bellman-ford-dp/` | an algorithm walkthrough with maths, a step-by-step trace and a trace-correctness script (10 scenes, 73 clips, 11:48) |

## Examples: built with manim-anything

Two live sites whose narrated videos and companion articles were made with this pipeline:

- **[patternsmith.pages.dev](https://patternsmith.pages.dev/)**: design patterns, code smells and programming
  fundamentals, each with a narrated video and an article.
- **[cs5010.pages.dev](https://cs5010.pages.dev/)**: study resources for a programming design paradigms course
  (patterns, code smells, testing with JUnit 5, JaCoCo, PIT, Mockito and TDD).

The two projects in `projects/` (`memento-pattern`, `bellman-ford-dp`) come from these lessons. The websites
themselves are separate repositories; this repo only produces the video and the Markdown article.

## Features

- **Script-first.** A script is scenes → clips → beats. Each beat names the spoken cue word it lands on, and a
  quality gate checks that every cue is spoken, in order, with no digits, symbols or buzzwords in the narration,
  and that every factual claim has a source.
- **Verified narration.** Every take is transcribed and force-aligned against the script. Swallowed words are
  caught even when the transcript looks right. Failing clips are re-taken automatically, and unchanged clips
  are cached.
- **Word-accurate sync.** `self.beat(v, i)` waits for the aligner's timing of the cue word in the recorded clip.
  Without audio, scenes still render silently from word-count estimates.
- **A house style built in.** A flat off-black theme, serif titles, straight marks on code, hand-drawn marks on
  diagrams, and motion helpers. `components.py` provides it ([style](docs/style.md), [API](docs/video.md)).
- **QA without rendering.** Timeline tools replay each scene in skip mode with frame-exact timing. They flag
  text on text and prose that leaves before it can be read, and they place stills exactly on transitions.
- **Clean delivery.** x264 CRF 16 masters with BT.709 tags, audio that survives iPhone playback, a dropped-frame
  check, captions timed against the real master, and posters.
- **Agent-ready.** Skills for writing, layouts, scene code, QA, export and supervision; `AGENTS.md` onboarding;
  a supervisor/workhorse workflow for multi-agent work.

## Requirements

- **macOS on Apple Silicon** (tested; 24 GB memory, where one Qwen model fits at a time). **Linux** works
  through the Nix dev shell (`flake.nix`), which provides the native libraries and an open-licence serif font.
  It's less tested there (see [configuration.md](docs/configuration.md)). The models also run on CUDA or CPU.
- System tools: `uv`, `ffmpeg`/`ffprobe`, and **a TeX distribution with `latex` and `dvisvgm` (required: Manim
  renders every `Tex`/`MathTex`, brace and maths label through them)**: TeX Live, MacTeX/BasicTeX or MiKTeX, or
  just `nix develop`. Optional: Node.js (agent skills, Mermaid CLI) and `sox`.
- Python 3.12, in three separate virtual environments (created by `tools/setup.sh`).
- Disk space for three models from Hugging Face: `Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice`, `Qwen/Qwen3-ASR-1.7B`
  and `Qwen/Qwen3-ForcedAligner-0.6B`.

## Quick start

```bash
git clone https://github.com/theinhumaneme/manim-anything.git && cd manim-anything

# 1. System tools: either the Nix dev shell ...
nix develop                         # Python 3.12, uv, ffmpeg, LaTeX, Node, fonts (or direnv: `use flake` in .envrc)
# ... or install them yourself, e.g. on macOS:
#   brew install uv ffmpeg && brew install --cask mactex-no-gui

# 2. The three venvs (.venv, .venv-tts, .venv-asr) from the pinned requirements
tools/setup.sh                      # --check reports what's missing; --skills also installs the agent skills

# 3. The models, once (the voice step then runs offline)
.venv-tts/bin/hf download Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice
.venv-asr/bin/hf download Qwen/Qwen3-ASR-1.7B
.venv-asr/bin/hf download Qwen/Qwen3-ForcedAligner-0.6B

# 4. Build an example and render it at 480p (voice + all scenes + stitch)
python3 tools/script.py build memento-pattern
PROJECT=memento-pattern tools/with-lock.sh gpu ./render.sh l
#   -> renders/memento-pattern_480p15.mp4

# 5. The final 4K export, once you're happy
tools/export-all.sh memento-pattern
#   -> exports/memento-pattern_2160p60.mp4, .srt, .vtt, -poster.jpg
```

The first voice run synthesizes every clip (roughly real time on an M-series Mac), then transcribes and
aligns them. After that only edited lines are redone. To see a scene before any audio exists, render it
directly: `.venv/bin/manim -ql --disable_caching projects/memento-pattern/video.py S1Hook`.

## Start a new project

**With an agent.** Ask it to use the `writing-engine` skill. It writes `brief.md`, `research.md`,
`brainstorm.md`, `outline.md` and `script.md` in `projects/<slug>/`, runs the gate, and asks you to approve
the script once. After that, the `manim-composer` skill plans the layouts (`scenes.md`) and
`manimce-best-practices` / `manim-scene-craft` guide the scene code. `AGENTS.md` has the full workflow.

**By hand.**
1. Create `projects/<slug>/` and write `outline.md` (sections `L1 … Ln`) and `script.md`. Copy the format from
   `.agents/skills/writing-engine/templates/script.md` or from an example ([writing.md](docs/writing.md)).
2. `python3 tools/script.py check <slug>` until it shows 0 errors, then `python3 tools/script.py build <slug>`.
3. Write `projects/<slug>/video.py`: one scene class per `##` scene, one `with self.voice(key) as v:` block per
   clip, `self.beat(v, i)` before each beat, and a `SCENES` list ([video.md](docs/video.md)). Starting from an
   example's `Lesson` base class saves time.
4. `PROJECT=<slug> tools/with-lock.sh gpu ./render.sh l`, then the checks in [quality.md](docs/quality.md).
5. `tools/export-all.sh <slug>` ([export.md](docs/export.md)).
6. Add the project to `CATALOG.md`.

Before writing a new outline, read `CATALOG.md`: it lists the analogies, examples and catchphrases already
taken.

## Outputs

| Path | What | Made by |
|---|---|---|
| `renders/<slug>_<res>.mp4` | the stitched video at `480p15`, `720p30`, `1080p60` or `2160p60` | `./render.sh l\|m\|h\|k` |
| `exports/<slug>_2160p60.mp4` | the final 4K master | `tools/export-all.sh`, `tools/restitch.sh` |
| `exports/<slug>.srt`, `exports/<slug>.vtt` | captions (SRT for upload, WebVTT for HTML5) | `tools/captions.py` |
| `exports/<slug>-poster.jpg` | the poster (title card), 1920 px wide | `tools/export-all.sh`, `tools/restitch.sh` |
| `media/<slug>/videos/video/<res>/<Scene>.mp4` | individual scene renders | `manim` |
| `dev/sheets/`, `dev/qa/` | contact sheets, timelines, transition stills | the QA tools |

## What's tracked and what's generated

**Tracked:** the pipeline code (`components.py`, `project.py`, `render.sh`, the voice scripts, `tools/`),
`manim.cfg`, `flake.nix`/`flake.lock`/`.envrc`, `requirements/`, `fonts/` with their licences, `voices/`
(the guide and scripts), the docs, this repo's own skills, and each project's sources (`brief.md`,
`research.md`, `brainstorm.md`, `outline.md`, `script.md`, `scenes.md`, `video.py`, `article.md`,
`check_trace.py`).

**Generated and ignored** (see `.gitignore`):
- `projects/*/narration.py` and `projects/*/cues.json`, rebuilt by `tools/script.py build`;
- `projects/*/audio/`, rebuilt by the voice step;
- `media/`, `renders/`, `exports/`, `dev/`, every video and audio file;
- the three venvs;
- the third-party skills, restored from `skills-lock.json`;
- voice recordings (`voices/*.wav`).

A fresh clone gets back to a video with `build` → `render.sh` → `export-all.sh`.

## Documentation

Start with [docs/README.md](docs/README.md), the index in reading order:

| | |
|---|---|
| [Pipeline](docs/pipeline.md) | architecture, files, data flow, `render.sh`, locks, resolutions |
| [Writing](docs/writing.md) | the writing engine, `script.md` format, the gate, `build` |
| [Voice](docs/voice.md) | TTS, ASR, scoring, takes, the manifest, cloning, troubleshooting |
| [Video](docs/video.md) | `video.py`, `VoiceScene`, the `components.py` API |
| [Style](docs/style.md) | the visual house style |
| [Quality](docs/quality.md) | the 480p check loop and the QA tools |
| [Export](docs/export.md) | 4K master, captions, posters, encoding, uploading |
| [Articles](docs/articles.md) | the optional Markdown article |
| [Tools](docs/tools.md) | a reference card for every script |
| [Configuration](docs/configuration.md) | environment variables, config files, requirements |
| [Extending](docs/extending.md) | new visuals, QA rules, languages, voices, resolutions |

Project records: `PROGRESS.md` (handover log), `CATALOG.md` (every project's creative choices),
`LEARNINGS.md` (every error hit and the fix that stuck).

## Agent support

- **`AGENTS.md`** onboards any coding agent (Claude Code, Codex, Cursor, Gemini CLI, …): models, setup, the
  pipeline, the hard rules, and a supervisor/workhorse workflow. **`CLAUDE.md`** adds the Claude Code
  specifics. The workhorse agent definition is `.claude/agents/project-worker.md`, and its standing rules are
  in `docs/worker-rules.md`.
- **Skills** live in `.agents/skills/` (Claude Code reads them through links in `.claude/skills/`):
  - this repo's own: `writing-engine` (the entry point for every new project) and `mermaid-diagrams`;
  - learnings skills, one per kind of problem: `voice-troubleshooting`, `manim-scene-craft`, `render-qa`,
    `export-and-delivery`, `algorithm-trace-check`, `publishing-articles`, `supervising-workers`;
  - third-party, **not committed**, pinned in `skills-lock.json`: `manim-composer`, `manimce-best-practices`,
    `manimgl-best-practices` (from `adithya-s-k/manim_skill`) and `article-writing` (from `affaan-m/ECC`).
    Install them with `npx skills experimental_install` (or `tools/setup.sh --skills`).

## Credits and third-party licences

| Component | Source | Licence |
|---|---|---|
| Manim Community Edition | https://github.com/ManimCommunity/manim | MIT |
| Qwen3-TTS (`qwen-tts`), Qwen3-ASR and Qwen3-ForcedAligner (`qwen-asr`) | the Qwen team, https://huggingface.co/Qwen | the `qwen-tts` and `qwen-asr` packages are Apache-2.0; the model weights carry their own licence on each model card (Qwen3-ASR-1.7B: Apache-2.0) |
| Open Sans | https://github.com/googlefonts/opensans | SIL Open Font License 1.1 (`fonts/OpenSans-OFL.txt`) |
| JetBrains Mono | https://github.com/JetBrains/JetBrainsMono | SIL Open Font License 1.1 (`fonts/JetBrainsMono-OFL.txt`) |
| Charter (serif on macOS) | ships with macOS; not bundled | system font |
| Charis SIL (serif on Linux/Nix) | SIL International, via nixpkgs; not bundled | SIL Open Font License 1.1 |
| `manim-composer`, `manimce-best-practices`, `manimgl-best-practices` skills | https://github.com/adithya-s-k/manim_skill | see each skill's `LICENSE.txt` (`manimce-best-practices`: MIT; `manimgl-best-practices`: CC BY-NC-SA 4.0, as it adapts 3Blue1Brown material) |
| `article-writing` skill | https://github.com/affaan-m/ECC | see that repository |
| Illustration ideas (`focus`, `step_driver`, `accelerating`, `swap_label`, …) | adapted from 3Blue1Brown's videos (https://github.com/3b1b/videos, CC BY-NC-SA 4.0) | ideas re-implemented; no code copied |
| FFmpeg, Pygments, Mermaid, uv, Nix | their respective projects | their own licences |

## License

manim-anything is released under the MIT License: see [`LICENSE`](LICENSE). The third-party pieces above keep
their own licences.
