# Extending the pipeline

How to add a new kind of visual, a QA rule, another code language, another voice or another output
resolution, and how to record the change so the next project benefits. The shared files (`components.py`,
`project.py`, `render.sh`, the voice scripts, `manim.cfg`, `tools/`, `docs/`) belong to whoever maintains the
pipeline. In multi-agent work, workers ask the supervisor for changes there instead of making them
([worker-rules.md](worker-rules.md)).

## A new kind of visual

**Start lesson-local.** Write the helper at the top of the project's `video.py`. Both examples do this:
`memento-pattern` has `obox()`, `person()`, `bubble()` and `code()`, and `bellman-ford-dp` has the `Strip`
table class, `wavy()` and `M()` for maths. A project-local helper can change freely without touching other
videos.

Make it fit the house style ([style.md](style.md)):
- Build from the theme constants (`FG`, `DIM`, `PANEL`, `C1`…`C5`). Gold `PEN` is for annotations only.
- Use the right annotation layer: straight marks on code and exact figures, hand-drawn (`rough`, `pen_*`) on
  diagrams and words.
- Return a `VGroup` with named parts (`self.box`, `self.label`), so scenes can animate pieces.
- Give hand-drawn marks a `seed`, so renders are reproducible.
- Enter with `rise_in`/`draw`, exit with `slide_out`. Never use `Indicate`/`Circumscribe`/`Wiggle`/`Flash`/
  `ShowPassingFlash`.
- To fade a stroke-only shape, set the stroke opacity (`set_stroke(opacity=…)`), not `set_opacity`.
- Private helpers from `components.py` need an explicit import (`from components import _round_caps`).

**Promote it when a second project needs it.** Move it into `components.py` under the matching section
(text, code, annotation, motion, focus/trace, diagram parts). Give it a docstring that says when to use it,
keep its name and defaults, then:
1. Re-render one scene of each project that uses it at 480p, and look at the frames.
2. Add it to the API reference in [video.md](video.md).
3. If it's a new kind of mark or motion, add a line to [style.md](style.md).

A project that defines a helper of the same name after `from components import *` keeps its own version, so
promotion doesn't break older projects.

## A new QA rule

The timeline tools record everything a rule needs without rendering. Build on `tools/scene_timeline.py`:

```python
# tools/check-<rule>.py (run with .venv/bin/python)
import importlib.util, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("scene_timeline", ROOT / "tools" / "scene_timeline.py")
tl = importlib.util.module_from_spec(spec); spec.loader.exec_module(tl)

slug, scenes = sys.argv[1], sys.argv[2:]
for s in scenes or tl.scene_names(slug):
    d = tl.load(slug, s, 60)          # cached timeline: plays, texts, overlaps
    for t in d["texts"]:
        ...                           # e.g. flag texts that stay on screen across a scene cut
```

Each timeline holds `plays` (`t0`, `t1`, `kind`, `anims`, `exits`, `enters`, `key`), `texts` (`text`,
`words`, `start`, `end`, `key`, `via`, `cut`) and `overlaps` (`a`, `b`, `a_code`, `b_code`, `start`, `end`,
`frac`, `box_a`, `box_b`, `key`). If the rule needs data that isn't recorded (shape boxes, colours), extend
`record()` in `scene_timeline.py`, which wraps `Scene.play` at run time.

Rules for a rule:
- **Positive control first.** Rebuild the bug in a scratch scene and make sure the check catches it. A check
  that reports 0 may simply be blind.
- Print one line per hit, with the time, the clip key and the text, so the fix is easy to find, and end with
  a count. Exit 0 by default, and 1 with `--strict`, like the existing checks.
- Document it in [quality.md](quality.md) and [tools.md](tools.md), including what it can't see.

A rule about the **script** (a banned phrase, a narration pattern that keeps failing ASR) goes into
`check()` in `tools/script.py`. Add an error only for things that are always wrong, and a warning for things to
review. Document it in [writing.md](writing.md).

## Another code language

`CodeBlock` takes any Pygments lexer name:

```python
cb = CodeBlock(PY_CODE, font_size=20, language="python")
cb = CodeBlock(PSEUDO, font_size=16, language="text")       # pseudocode, as in bellman-ford-dp
```

- Colours come from Pygments token types: `_TOK` in `components.py` maps keywords, types, functions, strings,
  numbers, comments and operators to the code theme. A token type without an entry falls back to its parent
  type, then to plain text.
- `upper_idents=True` colours ALL-CAPS names as constants. Turn it off for languages where caps mean something
  else.
- Ligatures are off inside `CodeBlock`. Check `len(cb.lines)` and a few `cb.lines[i]` after creating a block
  in a new language: if the glyph count doesn't match the source, `lines` falls back to empty groups and
  per-line marks (`code_bar`, `tok`) won't work.
- In the article, fence the code with the same language name (```` ```python ````).
- In the narration, say identifiers as words ("has coin state", not `HasCoinState`). Symbols fail the script
  gate.

## Another voice

| Change | How | Notes |
|---|---|---|
| Another CustomVoice speaker | `speaker:` in the script's front matter, then `build` | Every clip regenerates (the speaker is in the hash). `WPS = 2.57` in `tools/script.py` was measured for `aiden`: measure the new speaker on a few clips (words ÷ `duration` in the manifest) and adjust it, or length estimates will be off. |
| Another style | `instruct:` in the front matter | regenerates every clip; keep "Enunciate every word clearly and fully" |
| Another TTS checkpoint | `QWEN_TTS_MODEL=<id or path>` | must support `generate_custom_voice(text, language, speaker, instruct, …)` |
| A cloned voice | code change in `generate_voiceover.py` | Load `Qwen/Qwen3-TTS-12Hz-1.7B-Base`, build `create_voice_clone_prompt(ref_audio, ref_text)` once, and call `generate_voice_clone` instead of `generate_custom_voice` (`voices/clone_test.py` shows the calls). Add the reference file and text to `clip_hash`, so a new recording regenerates the clips. See `voices/voice-clone-guide.md`. |
| Another language | `language:` in the front matter | `verify_voiceover.py` passes `"English"` to the ASR and the aligner, and its normalization and `FUNCTION_WORDS` are English. Both need changing for another language. |

Any voice change needs a fresh voice run and a 480p re-render, because clip durations change and the beat
timings move with them.

## Another output resolution

`render.sh` maps one letter to one Manim quality:

```bash
case "$Q" in l) RES=480p15;; m) RES=720p30;; h) RES=1080p60;; k) RES=2160p60;; *) echo "bad quality"; exit 1;; esac
```

To add a preset Manim already has (for example `p`, 1440p60), add a branch such as `p) RES=1440p60;;`. The
letter is passed through as `-q<letter>`, and the scene files land in `media/<slug>/videos/video/<RES>/`.

The export side assumes 4K: `tools/export-all.sh` and `tools/captions.py` use `exports/<slug>_2160p60.mp4`,
and `tools/restitch.sh` has `RES=2160p60`. For a new final format, parameterize those, or caption the other
file with `tools/captions.py <slug> --video <file>`, and check it with
`tools/check-master.py <slug> <file> --res <RES>`.

A different aspect ratio (vertical video) is a bigger change. Layouts are written for the 16:9 frame (the left
margin at `x = −6.2`, the corner mark, frame-edge asserts), so each scene needs new positions.

## Recording the change

| Where | What to write |
|---|---|
| `CATALOG.md` | For a finished project: its row, its per-project block (hook, analogy, examples, catchphrase, colours, visuals, arc), and its analogies under **Already taken**. Note any helper that should become shared. |
| `LEARNINGS.md` | Every error you hit and the fix that stuck, as a `Problem / Cause / Fix` row in the matching section. Add one when a change was needed because something went wrong. |
| `docs/` | The reference pages your change touches: [video.md](video.md) for a helper, [quality.md](quality.md) and [tools.md](tools.md) for a tool, [voice.md](voice.md) for voice settings, [configuration.md](configuration.md) for a new variable. |
| `docs/style.md` | A new mark, motion or rule in the house style |
| `PROGRESS.md` | The milestone, so the next session knows it happened |
