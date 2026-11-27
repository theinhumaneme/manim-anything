# Configuration

Every setting the pipeline reads, where it's read, and its default. These are all of them: the list comes from
grepping every `.py` and `.sh` file for environment reads, plus the config files.

## Environment variables

| Variable | Default | Read by | Effect |
|---|---|---|---|
| `PROJECT` | (none) | `project.py`, `render.sh`, `tools/voice.sh`; set by `tools/export-all.sh`, `tools/restitch.sh`, `tools/voice_guard.py`, `tools/scene_timeline.py` | the active project slug (`projects/<slug>/`). Without it, `project.py` infers the slug from a `projects/<slug>/` path on the command line. |
| `LESSON` | (none) | same places as `PROJECT` | old alias for `PROJECT`, used when `PROJECT` is unset |
| `VOICE_DEBUG` | unset | `components.py` (`VoiceScene.voice`, `wait_word`) | any non-empty value prints a `VOICE …` line per clip (with `OVERRUN`) and a `CUE …` line per cue (with `LATE`) |
| `HF_HUB_OFFLINE` | unset; `tools/voice.sh` sets `1` | Hugging Face libraries in `.venv-tts` / `.venv-asr` | no network access; models load from the local cache |
| `QWEN_TTS_MODEL` | `Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice` | `generate_voiceover.py` | the TTS model id or a local path. It's part of the clip hash, so changing it regenerates every clip. |
| `MA_FONT_SERIF` | `Charter`; the Nix shell sets `Charis SIL` on Linux | `components.py` (`FONT_SERIF`) | the serif face for `S()`, titles, captions and margin notes |
| `MA_PYTHON` | `3.12` | `tools/setup.sh` | the Python version `uv venv --python` uses for new venvs |
| `LESSON_BG` | `#0B0B0D` | `components.py` (`BG`) | background colour, for experiments only; the house style is `#0B0B0D` |
| `LESSON_GRID` | `0` | `components.py` (`GRID_ON`) | `1` draws the faint drafting grid into the background image (not used by the house style) |

The background image is cached as `media/bg_blueprint_flat_<bg>_<grid|nogrid>_<w>x<h>.png`, so changing
`LESSON_BG` or `LESSON_GRID` makes a new one.

The model ids for ASR (`Qwen/Qwen3-ASR-1.7B`) and the aligner (`Qwen/Qwen3-ForcedAligner-0.6B`) are constants
in `verify_voiceover.py` (`MODEL_ID`, `ALIGNER_ID`), not environment variables.

Constants worth knowing, all in code:

| Constant | Where | Value |
|---|---|---|
| `GEN_KWARGS`, `TARGET_RMS_DB`, `SILENCE_DB`, `HEAD_MARGIN`, `TAIL_MARGIN` | `generate_voiceover.py` | sampling (see [voice.md](voice.md)); -20 dB, -55 dB, 0.08 s, 0.15 s |
| `THRESHOLD`, `RUSHED_LPS`, `FUNCTION_WORDS`, `NUMBERS`, `BATCH` | `verify_voiceover.py` | 0.97, 30 letters/s, the function-word list, built-in spoken forms, 8 |
| `WPS`, `VIDEO_FACTOR`, `CLIP_PAD`, `BANNED`, `FILLER` | `tools/script.py` | 2.57, 1.08, 0.45, the banned and filler patterns |
| `pad=0.45`, words/2.6 | `components.VoiceScene.voice` | pause after each clip; silent-draft duration estimate |
| `MAX_LINE`, `MAX_LINES`, `MIN_SCORE`, `SEARCH_AHEAD`, `PAUSE_DB`, `MIN_PAUSE`, `SNAP` | `tools/captions.py` | 42, 2, 0.8, 120 s, -45 dB, 0.15 s, 0.6 s |

## `manim.cfg`

Read automatically by every `manim` run started from the repo root. It sets only the video encoder: libx264,
CRF 16, preset slow, tune animation, BT.709 colour tags. Why: [export.md](export.md#encoding-settings-manimcfg).
Everything else (quality, media dir, caching) comes from the command line: `render.sh` passes
`-q<l|m|h|k> --disable_caching --media_dir media/<slug>`.

## `flake.nix` and `.envrc`

`nix develop` opens a shell with the system tools the pipeline needs. It's optional: install the same tools
yourself if you don't use Nix.

| Provides | For |
|---|---|
| Python 3.12, `uv` | the venvs (`UV_PYTHON` is set to Nix's Python, and `UV_PYTHON_DOWNLOADS=never`, so uv never downloads its own) |
| `ffmpeg` | stitching, contact sheets, stills, posters, captions |
| TeX Live (medium) with `standalone preview doublestroke relsize everysel setspace rsfs calligra wasysym ragged2e physics mathastext dvisvgm babel-english` | Manim's `Tex`/`MathTex` (`latex` + `dvisvgm`) |
| `cairo`, `pango`, `pkg-config` | building `manimpango`/`pycairo` if no wheel fits |
| Node.js 22 | `npx skills experimental_install` and the Mermaid CLI |
| `sox` | optional; silences a qwen-tts warning |
| `git` | |

On Linux only, the shell hook also:
- exports `LD_LIBRARY_PATH` with the native libraries PyPI wheels expect (libstdc++, zlib, libsndfile, cairo,
  pango, glib);
- exports `FONTCONFIG_FILE` with a font config that includes Charis SIL and `./fonts`;
- sets `MA_FONT_SERIF` to `Charis SIL` unless you set it.

On macOS the serif stays Charter, a system font.

The hook prints the tool versions, and reminds you to run `tools/setup.sh` if a venv is missing.

`.envrc` contains `use flake`, so with direnv installed (`direnv allow` once) the shell loads automatically
when you `cd` into the repo.

## `requirements/*.txt`

Pinned from a working macOS arm64 setup (Python 3.12, uv 0.13) on 2026-11-27.

| File | Venv | Key pins |
|---|---|---|
| `requirements/manim.txt` | `.venv` | `manim==0.22.1`, `manimpango==0.7.1`, `pycairo==1.29.2`, `pillow==13.0.0`, `numpy==2.5.5`, `pygments==2.21.0`, `cmudict==1.1.3` |
| `requirements/tts.txt` | `.venv-tts` | `qwen-tts==0.1.1`, `torch==2.15.0`, `torchaudio==2.11.1`, `transformers==4.57.3`, `noisereduce==3.0.3`, `soundfile==0.14.0` |
| `requirements/asr.txt` | `.venv-asr` | `qwen-asr==0.0.6`, `torch==2.15.0`, `transformers==4.57.6`, `soundfile==0.14.0`, `librosa==1.0.1` |

`requirements/manim.txt` limits the macOS-only `pyobjc-core` and `pyobjc-framework-cocoa` to
`sys_platform == "darwin"`, so the same file installs on Linux. To install by hand:

```bash
uv venv --python 3.12 .venv     && uv pip install --python .venv/bin/python     -r requirements/manim.txt
uv venv --python 3.12 .venv-tts && uv pip install --python .venv-tts/bin/python -r requirements/tts.txt
uv venv --python 3.12 .venv-asr && uv pip install --python .venv-asr/bin/python -r requirements/asr.txt
```

## Other settings files

| File | Purpose |
|---|---|
| `skills-lock.json` | pins the third-party agent skills (source repo, commit, path, hash) for `npx skills experimental_install` |
| `.gitignore` | ignores everything a run generates (see the README). Comments must sit on their own line: a trailing `# …` becomes part of the pattern. |
| `.claude/agents/project-worker.md` | the Claude Code workhorse agent definition (`model: sonnet`) |
| `projects/<slug>/script.md` front matter | per-project voice settings (`speaker`, `language`, `instruct`, `numbers`); see [writing.md](writing.md) |
