# Tools reference

One card per script: what it's for, how to call it, what it reads and writes, its exit code, and which
environment runs it. Paths are relative to the repo root, and every script `cd`s there itself. `<slug>` is
a folder in `projects/`.

| Script | One line | Env |
|---|---|---|
| [`render.sh`](#rendersh) | voice → render all scenes → stitch | shell (+ all three venvs) |
| [`generate_voiceover.py`](#generate_voiceoverpy) | synthesize narration clips (Qwen3-TTS) | `.venv-tts` |
| [`verify_voiceover.py`](#verify_voiceoverpy) | check clips, pick takes, word timings (Qwen3-ASR + aligner) | `.venv-asr` |
| [`tools/script.py`](#toolsscriptpy) | script gate; build `narration.py` + `cues.json` | any `python3` |
| [`tools/voice.sh`](#toolsvoicesh) | the voice loop (synthesize, verify, re-take) | shell |
| [`tools/voice_guard.py`](#toolsvoice_guardpy) | the voice loop under the gpu lock, restarted on a TTS stall | any `python3` |
| [`tools/with-lock.sh`](#toolswith-locksh) | run a command under a named machine-wide lock | shell |
| [`tools/scene_timeline.py`](#toolsscene_timelinepy) | record a scene's timeline without rendering | `.venv` |
| [`tools/check-overlaps.py`](#toolscheck-overlapspy) | text sitting on text | `.venv` |
| [`tools/check-readability.py`](#toolscheck-readabilitypy) | prose that leaves too soon | `.venv` |
| [`tools/transition-stills.py`](#toolstransition-stillspy) | stills at each transition's first, middle and last frame | `.venv` |
| [`tools/sheet.sh`](#toolssheetsh) | 20-frame contact sheet of a 480p scene | shell |
| [`tools/export-all.sh`](#toolsexport-allsh) | final 4K master + captions + poster | shell |
| [`tools/restitch.sh`](#toolsrestitchsh) | rebuild a 4K master from existing scene files | shell |
| [`tools/check-master.py`](#toolscheck-masterpy) | dropped frames, audio length, poster frame | `.venv` |
| [`tools/captions.py`](#toolscaptionspy) | SRT + WebVTT from the script, timed against the master | `.venv` |
| [`tools/bake-poster.sh`](#toolsbake-postersh) | make the poster frame 0 of the first scene | shell |
| [`tools/setup.sh`](#toolssetupsh) | create the three venvs; optional skills | shell |
| [`tools/digest-transcripts.py`](#toolsdigest-transcriptspy) | shrink agent transcript JSONL for mining learnings | any `python3` |

---

## `render.sh`

Render every scene of one project and stitch them into one narrated video.

```bash
PROJECT=<slug> tools/with-lock.sh gpu ./render.sh [l|m|h|k]
```

| | |
|---|---|
| Arguments | quality: `l` 480p15, `m` 720p30, `h` 1080p60, `k` 2160p60 (default `k`) |
| Env | `PROJECT` (or `LESSON`), required; `VOICE_DEBUG=1` to log sync lines |
| Reads | `projects/<slug>/{narration.py,video.py,cues.json,audio/}` |
| Writes | audio (via `tools/voice.sh`), `media/<slug>/videos/video/<res>/<Scene>.mp4`, `media/<slug>/log_<Scene>.txt`, `media/<slug>/concat_<res>.txt`, `renders/<slug>_<res>.mp4` |
| Exit | 1 if `video.py`/`narration.py` is missing, on a bad quality letter, or if any scene fails; non-zero if the voice step or ffmpeg fails (`set -euo pipefail`) |
| Prints | `Wrote renders/<slug>_<res>.mp4 (<seconds>s)` |

Step by step: [pipeline.md](pipeline.md#rendersh-step-by-step).

## `generate_voiceover.py`

Synthesize narration clips with Qwen3-TTS 1.7B CustomVoice.

```bash
PROJECT=<slug> HF_HUB_OFFLINE=1 .venv-tts/bin/python generate_voiceover.py [--force] [--candidates N] [--seed S] [keys…]
PROJECT=<slug> HF_HUB_OFFLINE=1 .venv-tts/bin/python generate_voiceover.py --add-take [keys…]
```

| Option | Meaning |
|---|---|
| `keys…` | only these clips (default: all in `NARRATION`) |
| `--force` | re-synthesize even if the cached hash matches |
| `--candidates N` | takes per new or changed clip (default 1) |
| `--add-take` | append one take (next seed) to the named clips, or to those in `audio/retake.txt` |
| `--seed S` | base seed (default 7); take `n` uses `S + 1000 × n` |

| | |
|---|---|
| Env | `PROJECT`/`LESSON`; `QWEN_TTS_MODEL` (default `Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice`); `HF_HUB_OFFLINE=1` recommended |
| Reads | `narration.py` (via `project.py`), `audio/manifest.json`, `audio/retake.txt` (`--add-take`) |
| Writes | `audio/cand/<key>.<n>.wav`, `audio/<key>.wav` (take 0, provisional), `audio/manifest.json` (`duration`, `hash`, `takes`, `picked: null`) |
| Prints | `[i/N] <key>: takes 4.2s in 5.1s`, `re-take <key>: take n (…s)`, `All clips up to date.`, `No clips need a re-take.` |
| Exit | 0 (a Python error exits non-zero) |

Lock: `gpu`. Details: [voice.md](voice.md).

## `verify_voiceover.py`

Transcribe each clip with Qwen3-ASR-1.7B, force-align it with Qwen3-ForcedAligner-0.6B, score it, pick the
best take, and save word timings.

```bash
PROJECT=<slug> HF_HUB_OFFLINE=1 .venv-asr/bin/python verify_voiceover.py [--pick | --repick | --words] [keys…]
```

| Option | Meaning |
|---|---|
| (none) | re-check the current `audio/<key>.wav` files; refresh their word timings |
| `--pick` | for clips with `picked: null`, score unscored takes, copy the best to `audio/<key>.wav`, write `audio/retake.txt` |
| `--repick` | `--pick` for every clip with takes, re-ranking from stored scores |
| `--words` | aligner only: recompute and save word timings (no pass/fail) |
| `keys…` | only these clips (default: all) |

| | |
|---|---|
| Reads | `narration.py` (`NARRATION`, `NUMBERS`), `audio/manifest.json` (must exist), `audio/<key>.wav`, `audio/cand/*.wav` |
| Writes | `audio/manifest.json` (scores, transcripts, `collapsed`, `rushed`, `words`, `picked`), `audio/<key>.wav` (`--pick`), `audio/retake.txt` (`--pick`) |
| Prints | `OK`/`BAD` per clip, diffs, `collapsed:` words, `N/M clips match the script (threshold 0.97).` |
| Exit | 1 if any checked clip fails (score < 0.97 or a collapsed content word); 0 otherwise and with `--words` |

Lock: `gpu`.

## `tools/script.py`

The writing engine's gate and build step. Standard library only.

```bash
python3 tools/script.py check <slug>     # quality gate; writes nothing
python3 tools/script.py build <slug>     # gate, then narration.py + cues.json
```

| | |
|---|---|
| Reads | `projects/<slug>/script.md`, `projects/<slug>/research.md` (optional) |
| Writes | `build` only: `projects/<slug>/narration.py`, `projects/<slug>/cues.json` |
| Prints | per-scene clips/words/seconds, `ERROR …`, `warn …`, `N errors, M warnings` |
| Exit | `check`: 1 if there are errors. `build`: stops with `build refused: fix the errors above` (exit 1). Wrong arguments print the usage text and exit 1. |

Every check is listed in [writing.md](writing.md#the-gate-toolsscriptpy-check).

## `tools/voice.sh`

The voice step on its own: synthesize, verify, and re-take failures for up to 2 rounds.

```bash
PROJECT=<slug> tools/with-lock.sh gpu tools/voice.sh
```

| | |
|---|---|
| Env | `PROJECT`/`LESSON`, required; sets `HF_HUB_OFFLINE=1` for both scripts |
| Runs | `.venv-tts/bin/python generate_voiceover.py`; then up to 3× `.venv-asr/bin/python verify_voiceover.py --pick`, with `generate_voiceover.py --add-take` between rounds |
| Prints | `BAD` lines and their details, `N/M clips match …`, `Re-taking: <keys>`, `WARNING: still flagged after re-takes, using best take: <keys>`, finally `VOICE DONE` |
| Exit | 0 when done (flagged clips are a warning, not a failure); non-zero if a script crashes |

`render.sh` runs it as step 1.

## `tools/voice_guard.py`

Runs `tools/with-lock.sh gpu tools/voice.sh` for one project, and restarts it when the TTS stalls.

```bash
python3 tools/voice_guard.py <slug>
```

| | |
|---|---|
| Writes | appends all output to `dev/voice-<slug>.log`, plus `[guard] attempt N` and `[guard] stalled > 180 s: killed generate_voiceover.py` |
| Behaviour | Checks the log every 10 s; waiting for the lock counts as progress. After 180 s with no new output it kills the `generate_voiceover.py` child and retries. Up to 8 attempts; stops after an attempt that printed `VOICE DONE` and wasn't killed. |
| Exit | 0 (also after giving up; check the log for `VOICE DONE`) |

## `tools/with-lock.sh`

Run a command while holding a named machine-wide lock.

```bash
tools/with-lock.sh <name> <command…>
```

| | |
|---|---|
| Names in use | `gpu` (TTS, ASR, every `render.sh`), `export` (optional, final 4K exports), `diagrams` (shared diagram output) |
| Lock | the directory `/tmp/manim-anything-lock-<name>`, holding `pid` and `what` (the command line) |
| Behaviour | `mkdir` is atomic. While the lock is held it prints `[with-lock] waiting for '<name>' (held by pid …: …)` every 15 s. A lock whose PID is gone is removed automatically. The lock is released on exit. |
| Exit | the command's exit code |

## `tools/scene_timeline.py`

Record a scene's plays, on-screen prose and text overlaps by running it in skip mode with per-fps frame rounding.

```bash
.venv/bin/python tools/scene_timeline.py <slug> [Scene …] [--fps 60]
```

| | |
|---|---|
| Defaults | every scene in `SCENES`, 60 fps |
| Reads | `projects/<slug>/video.py` and what it imports (needs `narration.py`; LaTeX for MathTex) |
| Writes | `dev/qa/<slug>/<Scene>.<fps>fps.timeline.json` (`slug`, `scene`, `fps`, `duration`, `plays`, `texts`, `overlaps`) |
| Prints | `<Scene>: 30.40s, 25 plays, 3 text spans -> dev/qa/…` |
| Exit | 0 (non-zero on a scene error); with no arguments prints its help and exits 1 |

Run directly, it always re-records. The other QA tools call its `load()`, which reuses a cached JSON while it
is newer than `video.py`, `narration.py`, `cues.json`, `audio/manifest.json`, `components.py` and the tool itself.

## `tools/check-overlaps.py`

```bash
.venv/bin/python tools/check-overlaps.py <slug> [Scene …] [--min-hold 0.3] [--fps 60] [--strict]
```

| Option | Default | Meaning |
|---|---|---|
| `--min-hold` | 0.3 | report pairs overlapped at least this long (seconds) |
| `--fps` | 60 | timeline frame rate |
| `--strict` | off | exit 1 if anything is reported |

Reads the timelines. Prints each pair with its start, how long it lasts, the covered fraction, both texts and
the clip key, then `N overlap(s) across M scene(s)`. Exit 0, or 1 with `--strict` and hits.

## `tools/check-readability.py`

```bash
.venv/bin/python tools/check-readability.py <slug> [Scene …] [--per-word 0.3] [--min 0.8] [--fps 60] [--strict] [--include-numbers]
```

| Option | Default | Meaning |
|---|---|---|
| `--per-word` | 0.3 | seconds of reading time per word |
| `--min` | 0.8 | minimum seconds for any block |
| `--fps` | 60 | timeline frame rate |
| `--strict` | off | exit 1 if anything is flagged |
| `--include-numbers` | off | also judge blocks made only of digits and punctuation |

Prints each flagged block (start, shown vs needed, words, key, `[scene cuts]`), then
`N text block(s) flagged …`. Exit 0, or 1 with `--strict` and flags.

## `tools/transition-stills.py`

```bash
.venv/bin/python tools/transition-stills.py <slug> [Scene …] [--res 480p15] [--all] [--force]
```

| Option | Meaning |
|---|---|
| `--res` | which render to read (default `480p15`) |
| `--all` | sample every play, not only those that enter, exit, move or transform |
| `--force` | use a render whose length doesn't match the timeline |

| | |
|---|---|
| Reads | `media/<slug>/videos/video/<res>/<Scene>.mp4`, the timeline at the render's fps |
| Writes | `dev/qa/<slug>/stills/<Scene>_NN.png` (5 × 4 labelled tiles, 427 px wide each); old sheets of that scene are deleted first |
| Exit | 1 if a render is missing or stale (length differs by more than 1.5 frames); otherwise 0 |

Uses Pillow (labels in Open Sans from `fonts/`) and ffmpeg (frame numbers in batches of 40).

## `tools/sheet.sh`

```bash
tools/sheet.sh <slug> <Scene>
```

| | |
|---|---|
| Reads | `media/<slug>/videos/video/480p15/<Scene>.mp4` (render it at 480p first) |
| Writes | `dev/sheets/<slug>/<Scene>.png`: 20 frames spread evenly (at most one per second), 427 px wide, tiled 4 × 5 |
| Prints | the output path, the scene length and the frame interval |
| Exit | 1 if the scene file is missing |

## `tools/export-all.sh`

```bash
tools/export-all.sh [slug …]
```

| | |
|---|---|
| Default | every `projects/<slug>/` that has both `video.py` and `narration.py` |
| Runs | `PROJECT=<slug> tools/with-lock.sh gpu ./render.sh k` unless the master or a 4K render is newer than `video.py`, `narration.py` and the manifest |
| Writes | `exports/<slug>_2160p60.mp4`, `exports/<slug>-poster.jpg` (first scene end − 1.2 s, 1920 px wide), `exports/<slug>.srt`, `exports/<slug>.vtt` |
| Prints | `[<slug>] up to date, skipping` / `fresh render in renders/, reusing` / `rendering 4K ...` / `exported: Ns, poster at Ts` / `render failed`; finally `export-all done` |
| Exit | no overall failure code: read the output |

File times come from `stat -f %m` (macOS/BSD), falling back to `stat -c %Y` (GNU/Linux).

## `tools/restitch.sh`

```bash
tools/restitch.sh <slug> [slug …]
```

| | |
|---|---|
| Reads | `SCENES`, `media/<slug>/videos/video/2160p60/<Scene>.mp4` |
| Refuses | if a scene file is missing or older than `video.py`, `narration.py` or the manifest |
| Writes | `media/<slug>/concat_2160p60_restitch.txt`, `exports/<slug>_2160p60.mp4`, `exports/<slug>-poster.jpg`, captions |
| Prints | `[<slug>] restitched: Ns, <size> -> exports/… (poster at Ts)` |
| Exit | no overall failure code: read the output |

## `tools/check-master.py`

```bash
.venv/bin/python tools/check-master.py <slug> <master.mp4> [--res 2160p60] [--poster-time T]
```

| Option | Meaning |
|---|---|
| `--res` | which scene files to compare with (default `2160p60`) |
| `--poster-time T` | also check that frame 0 equals the first scene's frame at `T` (PSNR ≥ 35 dB) |

Checks: master frames = sum of scene frames; each scene = its planned length ±1 frame; audio short only by the
last scene's silent tail (±0.25 s); the optional poster frame. Exit 1 on any `FAIL`. Reading the results:
[export.md](export.md#toolscheck-masterpy-did-any-frames-go-missing).

## `tools/captions.py`

```bash
.venv/bin/python tools/captions.py <slug> [slug …]
.venv/bin/python tools/captions.py --all
.venv/bin/python tools/captions.py <slug> --video path/to/video.mp4
```

| | |
|---|---|
| Reads | `projects/<slug>/narration.py`, `projects/<slug>/audio/<key>.wav`, `exports/<slug>_2160p60.mp4` (or `--video`) |
| Writes | `exports/<slug>.srt`, `exports/<slug>.vtt` (also with `--video`) |
| `--all` | every `exports/*_2160p60.mp4` |
| Exit | 0 if every project got captions; 1 otherwise; 2 on bad arguments (`--video` needs exactly one slug) |

Needs ffmpeg and numpy. How it works: [export.md](export.md#captions-toolscaptionspy).

## `tools/bake-poster.sh`

```bash
tools/bake-poster.sh <first-scene.mp4> <poster-time-seconds> <out.mp4>
```

Re-encodes only the first scene with frame 0 replaced by the frame at the poster time. Frame count, duration
and audio (stream copy) are unchanged, and the encoder settings mirror `manim.cfg`. Exit 1 if the frame count
changed. Not called by any other script; see [export.md](export.md#toolsbake-postersh-make-the-poster-frame-0).

## `tools/setup.sh`

```bash
tools/setup.sh              # check system tools, create the 3 venvs, install requirements/*.txt
tools/setup.sh --skills     # also: npx skills experimental_install (third-party skills from skills-lock.json)
tools/setup.sh --check      # report only; change nothing (with --skills: npx skills list)
tools/setup.sh --help
```

| | |
|---|---|
| Checks | `uv`, `ffmpeg`, `ffprobe`, `latex`, `dvisvgm` (required); `npx`, `sox` (optional) |
| Creates | `.venv`, `.venv-tts`, `.venv-asr` with `uv venv --python ${MA_PYTHON:-3.12}`, then `uv pip install -r requirements/{manim,tts,asr}.txt` |
| Env | `MA_PYTHON` (Python version for new venvs, default `3.12`); in the Nix shell, `UV_PYTHON` points uv at Nix's Python |
| Exit | 1 if a required tool is missing (not with `--check`) or an install fails; 2 on an unknown option |

Safe to re-run: existing venvs are kept and re-synced. It doesn't download the Qwen models.

## `tools/digest-transcripts.py`

A maintenance helper for mining agent session transcripts into `LEARNINGS.md`.

```bash
python3 tools/digest-transcripts.py <transcript.jsonl> <digest.txt>
```

It keeps user and assistant text, one line per tool call, and tool results that look like errors
(`error`, `traceback`, `failed`, `overrun`, …). The digest is roughly 1–5 % of the original size. It prints the
file name, the line count and the output size in KB.
