# Pipeline: architecture and data flow

This page follows one project from a topic to a finished video. It covers each stage, the files each stage
reads and writes, and the three Python environments behind them. The stages have their own pages:
[writing](writing.md), [voice](voice.md), [video code](video.md), [quality](quality.md), [export](export.md).
Every command is listed in [tools.md](tools.md).

## The big picture

```
                    projects/<slug>/
 topic ──► writing-engine skill ──► brief.md, research.md, brainstorm.md, outline.md, script.md
                                                                                    │
           python3 tools/script.py check <slug>   (quality gate)                    │
           python3 tools/script.py build <slug>   ─────────────► narration.py + cues.json   (generated)
                                                                                    │
 voice     generate_voiceover.py  (.venv-tts, Qwen3-TTS)   ─────► audio/cand/<key>.<n>.wav, audio/<key>.wav
           verify_voiceover.py --pick (.venv-asr, Qwen3-ASR + ForcedAligner) ──► audio/manifest.json, retake.txt
                                                                                    │
 video     scenes.md (manim-composer skill: layouts) ─► video.py (ManimCE, .venv) ─► media/<slug>/videos/video/<res>/<Scene>.mp4
                                                                                    │
 stitch    ffmpeg concat (render.sh) ─────────────────────────────► renders/<slug>_<res>.mp4
 export    tools/export-all.sh ──► exports/<slug>_2160p60.mp4, <slug>.srt, <slug>.vtt, <slug>-poster.jpg
 article   (optional) article.md, written from outline.md (mermaid-diagrams skill)
```

The story is fixed when `script.md` is approved. Everything after that follows it. Each `### key` in the
script becomes one narration clip and one `with self.voice(key)` block in `video.py`. Each `- @"cue": …` beat
becomes one `self.beat(v, i)` call, which waits until that cue word is actually spoken in the recorded clip.

## The three virtual environments

| Env | Requirements | Runs | Why it's separate |
|---|---|---|---|
| `.venv` | `requirements/manim.txt` (manim 0.22.1, manimpango, pycairo, Pillow, numpy, …) | Manim scenes, `components.py`, the QA tools, `tools/captions.py`, `tools/check-master.py` | Manim's own pins |
| `.venv-tts` | `requirements/tts.txt` (qwen-tts 0.1.1, torch 2.15.0, transformers 4.57.3) | `generate_voiceover.py`, `voices/clone_test.py`, `voices/denoise_ref.py` | qwen-tts pins `transformers` 4.57.3 |
| `.venv-asr` | `requirements/asr.txt` (qwen-asr 0.0.6, torch 2.15.0, transformers 4.57.6) | `verify_voiceover.py` | qwen-asr pins a different `transformers` |

The TTS and ASR packages pin conflicting versions of `transformers`, and Manim needs none of it, so they are
never merged. `tools/setup.sh` creates all three with `uv` from the pinned files (Python 3.12 by default; set
`MA_PYTHON` for another version).

Some scripts are standard library only and run with any `python3`: `tools/script.py`, `tools/voice_guard.py`,
`tools/digest-transcripts.py`, `project.py` and the example `projects/bellman-ford-dp/check_trace.py`.

## How the active project is chosen: `project.py`

`project.py` is imported by `components.py` (in `.venv`), `generate_voiceover.py` (in `.venv-tts`) and
`verify_voiceover.py` (in `.venv-asr`). That is why it uses only the standard library. On import it:

1. Reads the slug from `PROJECT`. If that is empty it reads `LESSON` (the old name, still accepted).
2. If neither is set, it scans `sys.argv` for a path containing `projects/<slug>/` whose
   `projects/<slug>/narration.py` exists. So `manim projects/memento-pattern/video.py S1Hook` works without
   `PROJECT=`.
3. Exits with an error if there is still no slug (and lists the projects that have a `narration.py`), or if
   `projects/<slug>/narration.py` does not exist ("run: python3 tools/script.py build <slug>").
4. Loads `narration.py` and exposes:

| Name | Value |
|---|---|
| `ROOT`, `PROJECTS` | repo root, `projects/` |
| `SLUG`, `PROJECT_DIR`, `AUDIO` | the slug, `projects/<slug>/`, `projects/<slug>/audio/` |
| `NARRATION` | `{clip key: narration text}`, in script order |
| `SPEAKER`, `LANGUAGE`, `INSTRUCT` | voice settings from the script's front matter |
| `NUMBERS` | extra spoken forms for the ASR check (`{}` if absent) |

Because every pipeline script imports `project.py`, **nothing runs until `narration.py` exists**. On a fresh
clone, run `python3 tools/script.py build <slug>` first.

## Files in a project folder

| File | Written by | Read by | Tracked |
|---|---|---|---|
| `brief.md` | writing-engine, phase 1 | you, the supervisor | yes |
| `research.md` | writing-engine, phase 2 | `tools/script.py check` (claims table: every row needs a source) | yes |
| `brainstorm.md` | writing-engine, phase 3 | you (rejected options stay for later projects) | yes |
| `outline.md` | writing-engine, phase 4 | `script.md`, `video.py` and `article.md` (code is copied from it byte for byte) | yes |
| `script.md` | writing-engine, phase 5 | `tools/script.py` | yes |
| `narration.py` | `tools/script.py build` | `project.py`, and through it every pipeline script; `tools/captions.py` | **no** (generated) |
| `cues.json` | `tools/script.py build` | `components.py` (`CUES`, used by `VoiceScene.beat`) | **no** (generated) |
| `audio/cand/<key>.<n>.wav` | `generate_voiceover.py` | `verify_voiceover.py --pick` | **no** |
| `audio/<key>.wav` | `generate_voiceover.py` (take 0, provisional), then `verify_voiceover.py --pick` (best take) | `VoiceScene.voice` (`add_sound`), `tools/captions.py` | **no** |
| `audio/manifest.json` | both voice scripts | `VoiceScene` (durations, word timings), export staleness checks | **no** |
| `audio/retake.txt` | `verify_voiceover.py --pick` | `generate_voiceover.py --add-take`, `tools/voice.sh` | **no** |
| `scenes.md` | manim-composer skill | you, while writing `video.py` | yes |
| `video.py` | you | `manim`, `render.sh` (the `SCENES` list), the QA tools, the export tools | yes |
| `article.md` | you (optional) | your publishing step | yes |
| `check_trace.py` | you (algorithm projects) | you: it must print `ALL OK` | yes |
| `progress.md` | a worker agent | whoever resumes the job | yes |

Outside the project folder:

| Path | Contents | Written by |
|---|---|---|
| `media/<slug>/videos/video/<res>/<Scene>.mp4` | one rendered scene (`<res>` is `480p15`, `720p30`, `1080p60` or `2160p60`) | `manim` |
| `media/<slug>/log_<Scene>.txt` | that scene's render log (also holds `VOICE_DEBUG` output) | `render.sh` |
| `media/<slug>/concat_<res>.txt` | the ffmpeg concat list | `render.sh` |
| `media/<slug>/texts/`, `media/<slug>/Tex/` | Manim's text and LaTeX caches | `manim` |
| `media/bg_blueprint_flat_<bg>_<grid>_<w>x<h>.png` | the flat background image at the render's pixel size | `components.blueprint_background` |
| `renders/<slug>_<res>.mp4` | the stitched video | `render.sh` |
| `exports/<slug>_2160p60.mp4`, `.srt`, `.vtt`, `-poster.jpg` | final master, captions, poster | `tools/export-all.sh`, `tools/restitch.sh`, `tools/captions.py` |
| `dev/qa/<slug>/<Scene>.<fps>fps.timeline.json` | recorded scene timelines | `tools/scene_timeline.py` |
| `dev/qa/<slug>/stills/<Scene>_NN.png` | transition stills | `tools/transition-stills.py` |
| `dev/sheets/<slug>/<Scene>.png` | contact sheets | `tools/sheet.sh` |
| `dev/voice-<slug>.log` | voice log | `tools/voice_guard.py` |

`components.py` sets Manim's `media_dir` to `media/<slug>/` whenever you leave it at the default `media`, so a
plain `manim … video.py Scene` writes to the same place `render.sh` does.

## `render.sh` step by step

```bash
PROJECT=<slug> tools/with-lock.sh gpu ./render.sh [l|m|h|k]     # default k (4K)
```

1. **Resolve the project.** It reads `PROJECT` (or `LESSON`), exports it, and checks that
   `projects/<slug>/video.py` and `narration.py` exist. Otherwise it exits 1.
2. **Pick the quality.** `l` = 480p15, `m` = 720p30, `h` = 1080p60, `k` = 2160p60. Anything else prints
   "bad quality" and exits 1.
3. **Voiceover** (`tools/voice.sh`). It synthesizes new or changed clips, then picks the best take and
   re-takes failures for up to 2 rounds. Clips are cached by a hash of their text and voice settings, so
   unchanged clips cost nothing. Details: [voice.md](voice.md).
4. **Read `SCENES`.** It runs `video.py` with `runpy` in `.venv` and takes its `SCENES` list. That list is the
   render order and the stitch order.
5. **Render the scenes in parallel**, one `manim -q<Q> --disable_caching --media_dir media/<slug>` process
   per scene, started 2 s apart (simultaneous starts race on Manim's shared text-SVG cache). Each log goes to
   `media/<slug>/log_<Scene>.txt`. If any scene fails, it prints "A scene failed - see media/<slug>/log_*.txt"
   and exits 1.
6. **Stitch.** It writes `media/<slug>/concat_<res>.txt` and runs ffmpeg concat: video stream copy, audio
   re-encoded to AAC 192 kbit/s with `-af aresample=async=1:first_pts=0`. That filter writes real silence into
   the quiet tail of each scene. Without it each gap becomes one ~2 s AAC packet, and iPhone playback drops the
   audio there.
7. Prints `Wrote renders/<slug>_<res>.mp4 (<seconds>s)`.

`render.sh` does not take the `gpu` lock itself. Wrap it in `tools/with-lock.sh gpu`, because step 3 loads the
TTS and ASR models. With more than one scene, step 5 starts one `manim` per scene at once. If you see cache
races (`FileNotFoundError …/texts/*.svg`), re-render the failed scene alone and stitch again.

## Locks

`tools/with-lock.sh <name> <command…>` runs a command while holding a machine-wide lock. The lock is an atomic
`mkdir /tmp/manim-anything-lock-<name>` that stores the holder's PID and command line. A waiting caller prints
`[with-lock] waiting for '<name>' (held by pid …)` every 15 s. If the holding PID is gone, the lock is stale
and is broken automatically. The lock is released when the command exits.

| Lock | Wrap |
|---|---|
| `gpu` | every TTS or ASR run (`tools/voice.sh`, `generate_voiceover.py`, `verify_voiceover.py`) and every `render.sh` run. One Qwen model at a time fits in memory on a 24 GB machine. |
| `export` | available for final 4K exports (CPU-saturating), if you want to serialize them |
| `diagrams` | an article step that renders diagrams into a shared folder |

Rules: never delete a lock you don't hold, and never kill a process you didn't start.

## Resolutions: when to use each

| Flag | Output | Use it for |
|---|---|---|
| `l` (`-ql`) | 480p15 | **every iteration**: layout, timing, sync, contact sheets, transition stills |
| `m` (`-qm`) | 720p30 | optional look at fine detail (thin lines, small text) |
| `h` (`-qh`) | 1080p60 | a 1080p copy, only when someone asked for one |
| `k` (`-qk`) | 2160p60 | **the final export, once** (`tools/export-all.sh`) |

4K costs roughly 8× the 480p render time and holds the `gpu` lock for 10–20 minutes. Never use it to check a
change. Timings are per frame rate (see [quality.md](quality.md)), so a 480p15 render and the 4K60 master can
differ by a frame or two per scene. That's expected.

## From a fresh clone to a video

What's tracked: sources (`script.md`, `outline.md`, `scenes.md`, `video.py`, `article.md`, `research.md`, …),
the pipeline code, fonts, docs and this repo's own skills. What's generated and ignored: `narration.py`,
`cues.json`, `audio/`, `media/`, `renders/`, `exports/`, `dev/`, the venvs, and the third-party skills.
To rebuild an example:

```bash
cd manim-anything
nix develop                                  # optional: system tools (see configuration.md)
tools/setup.sh                               # the three venvs
# download the three Qwen models once (ids in AGENTS.md, "Models"), e.g.
.venv-tts/bin/hf download Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice
.venv-asr/bin/hf download Qwen/Qwen3-ASR-1.7B
.venv-asr/bin/hf download Qwen/Qwen3-ForcedAligner-0.6B

python3 tools/script.py build memento-pattern                       # narration.py + cues.json
PROJECT=memento-pattern tools/with-lock.sh gpu ./render.sh l        # voice + 480p render + stitch
open renders/memento-pattern_480p15.mp4                             # (macOS) watch it

tools/export-all.sh memento-pattern                                 # final 4K master, captions, poster
```

The first voice run synthesizes every clip (about real time on an M-series Mac, so roughly 8 minutes of
audio for `memento-pattern`), then transcribes and aligns them. After that, only edited lines are redone.

To look at the video without any audio, skip the voice step. A scene with no `audio/manifest.json` entry
times each clip from its word count (2.6 words per second) and plays silently:

```bash
python3 tools/script.py build memento-pattern
.venv/bin/manim -ql --disable_caching projects/memento-pattern/video.py S1Hook
```
