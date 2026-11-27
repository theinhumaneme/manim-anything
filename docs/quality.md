# Quality: the 480p check loop

Every check happens at 480p (15 fps). That's about an eighth of the 4K render time, and it shows layout,
timing and sync just as well. The loop:

1. Render the scenes you changed (or the whole video) at 480p.
2. Read the sync report (`VOICE_DEBUG`): no `OVERRUN` over 1.5 s, none at all on catchphrase clips.
3. Run the timeline checks: `check-overlaps` and `check-readability` must both report 0.
4. Make the transition stills and a contact sheet for every scene, and **look at every image**.
5. Algorithm projects: the trace check prints `ALL OK`, and every on-screen value matches it.
6. Fix, re-render only the changed scenes, repeat. Then watch the stitched 480p preview end to end.

Only then go to the final export ([export.md](export.md)).

## Rendering at 480p

```bash
# one scene (seconds to a minute); no lock needed when the voice is already done
.venv/bin/manim -ql --disable_caching projects/<slug>/video.py S3Naive
# the whole video: voice step + all scenes in parallel + stitch -> renders/<slug>_480p15.mp4
PROJECT=<slug> tools/with-lock.sh gpu ./render.sh l
```

Scene files land in `media/<slug>/videos/video/480p15/<Scene>.mp4`. Run at most 3 `manim` processes at once:
parallel renders race on the Tex and text-SVG caches. If a scene fails with `FileNotFoundError …/texts/*.svg`
or "does not support converting .dvi files to SVG", render it alone and stitch again.

When `render.sh` says "A scene failed", find the scene first:

```bash
for f in media/<slug>/log_*.txt; do grep -q "File ready" "$f" || { echo "== $f"; grep -B3 Error "$f"; }; done
```

## Sync: `VOICE_DEBUG`

```bash
VOICE_DEBUG=1 .venv/bin/manim -ql --disable_caching projects/<slug>/video.py S3Naive | grep -E '^(VOICE|CUE)'
VOICE_DEBUG=1 PROJECT=<slug> tools/with-lock.sh gpu ./render.sh l
grep -hE 'OVERRUN|LATE' media/<slug>/log_*.txt
```

| Line | Meaning | Act when |
|---|---|---|
| `VOICE <key>: start=… clip=… anim=… OVERRUN` | the block's animations outlasted the clip plus its 0.45 s pad; the next clip starts late (nothing is cut) | over about 1.5 s, or on a catchphrase clip: trim run times |
| `CUE <key>: '<phrase>'#n at X.XXs  LATE 0.31s` | a cue's animation started after its word, because an earlier play in the block ran long | over 0.1 s: shorten or move the play before it |

## The timeline tools (no rendering)

`tools/scene_timeline.py` runs a scene in Manim's skip-animations mode, so every `play()` jumps to its end
state. It advances the clock exactly as a real render at a given frame rate would:
- an animated play lasts as many frames as `np.arange(0, run_time, 1/fps)` has, i.e. `ceil(run_time × fps)`;
- a frozen wait lasts `floor(duration × fps)` frames.

That rounding feeds back into the beat waits, so timelines are per frame rate: a 480p15 timeline is not a 4K60
one. The tool wraps `Scene.play`, the Cairo renderer and `VoiceScene.voice` at run time, so no project code
changes are needed. It records:

| Key | Contents |
|---|---|
| `plays` | one entry per `play()`/`wait()`: `t0`, `t1`, `kind` (`play`/`wait`), animation class names, how many exit (`remover`) and enter (`introducer`), the clip key |
| `texts` | every prose `Text`/`MarkupText` shown: text, word count, when it was fully on screen, when it began to leave, the clip key, and `cut` if the scene ended with it still showing. Code-font text is excluded. |
| `overlaps` | pairs of settled texts whose boxes intersect (prose against prose and against code; code against code is skipped), with the span and the covered fraction |

```bash
.venv/bin/python tools/scene_timeline.py <slug> [Scene …] [--fps 60]
# -> dev/qa/<slug>/<Scene>.<fps>fps.timeline.json   (default: every scene in SCENES, 60 fps)
```

Run directly, it always records afresh. The other tools reuse a cached timeline while it is newer than the
project sources (`video.py`, `narration.py`, `cues.json`, `audio/manifest.json`), `components.py` and the tool
itself. It needs `narration.py` (and LaTeX if the project uses MathTex).

### `tools/check-overlaps.py`: text on text

```bash
.venv/bin/python tools/check-overlaps.py <slug> [Scene …] [--min-hold 0.3] [--fps 60] [--strict]
```

It reports every pair of settled texts that stays overlapped for at least `--min-hold` seconds (shorter
overlaps are passing through during a move). Boxes are glyph bounds shrunk by 0.03 units, so letters that
merely touch don't count. Each hit looks like:

```
S6Build  (1)
    41.20s  for  3.10s   26% covered  "copy the bag" x "Checkpoint keeps the l..." [code]  key=s6_e
```

It ends with `N overlap(s) across M scene(s)`. **N must be 0.** The exit code is 0 unless `--strict` is given
and something was found.

### `tools/check-readability.py`: text that leaves too soon

```bash
.venv/bin/python tools/check-readability.py <slug> [Scene …] [--per-word 0.3] [--min 0.8] [--fps 60] [--strict] [--include-numbers]
```

Prose must stay fully visible for `max(--min, --per-word × words)` seconds, counted from the end of the play
that brought it in to the start of the play that removes it. Texts that appear and leave together are judged
as one block, so a three-line caption needs the reading time of all three lines. Code-font text is ignored,
and so are blocks made only of digits and punctuation (node keys, counters), unless you pass
`--include-numbers`. It allows 1.5 frames of slack for frame rounding. A flagged block shows its start, how long
it was shown, how long it needed, the clip key and `[scene cuts]` if the scene ended under it. It ends with
`N text block(s) flagged …`. **N must be 0.**

### `tools/transition-stills.py`: frames between the stills

```bash
.venv/bin/python tools/transition-stills.py <slug> [Scene …] [--res 480p15] [--all] [--force]
# -> dev/qa/<slug>/stills/<Scene>_NN.png
```

Evenly spaced contact sheets miss collisions that last a frame or two. For every play that brings something in,
takes something out, or moves or transforms something, this tool grabs three frames from the rendered scene:
the first frame after the play starts, the midpoint, and the last frame before it ends. The frames are tiled
5 × 4 per sheet, and each tile is labelled with its time, play number, `in`/`mid`/`out`, the clip key and the
animation names. `--all` samples every play.

It reads `media/<slug>/videos/video/<res>/<Scene>.mp4`. If the render's length differs from the timeline by
more than 1.5 frames, the render is stale: it skips the scene with a message and exits 1 (`--force` uses it
anyway). It also exits 1 when a render is missing. Look for crossfade double exposures, an exit that hasn't
cleared before the next entry, and labels sliding through each other.

## Contact sheets: `tools/sheet.sh`

```bash
tools/sheet.sh <slug> <Scene>      # -> dev/sheets/<slug>/<Scene>.png
for s in $(PROJECT=<slug> .venv/bin/python -c "import runpy; print(' '.join(runpy.run_path('projects/<slug>/video.py')['SCENES']))"); do
  tools/sheet.sh <slug> "$s"
done
```

It takes 20 frames spread evenly over the rendered 480p scene (at most one per second), each 427 px wide,
tiled 4 × 5, so a sheet is 1708 × 1200 px. It needs the 480p render first.

### How to review a sheet

Open every sheet. A tool reporting 0 doesn't mean the frame is right. For each tile, check:

- **Frame edges:** nothing clipped on the right or bottom (recap rows and right-hand panels are the usual
  suspects).
- **The corner mark:** nothing within 0.4 units of the faint mark in the bottom-right corner.
- **Code:** operators look right (`>=`, `==`, `!=`, `->` are not ligatures); the gutter bars sit beside the
  intended lines.
- **Maths:** every MathTex frame, by eye.
- **Size:** if a word is hard to read at 480p, it's too small (labels ≥ 24, captions ≥ 28, snippets ≥ 22).
- **Colour meaning:** one concept, one colour, and gold only on annotations.
- **Leftovers:** ghost code lines after a morph, outlines turned solid after dimming.

Images taller than about 1,600 px get shrunk when an agent views them. Crop first:

```bash
ffmpeg -y -loglevel error -i tall.png -vf "crop=iw:1600:0:0" part1.png
ffmpeg -y -loglevel error -i tall.png -vf "crop=iw:1600:0:1600" part2.png
```

## What the tools can't see

| Blind spot | Why | Check it by |
|---|---|---|
| **MathTex / Tex** | only `Text` and `MarkupText` are recorded | eye, on sheets and stills |
| **Frame-edge clipping** | boxes are recorded, but never compared with the frame | layout asserts in code (`right < frame_width/2 − 0.4`, `bottom > −frame_height/2 + 0.6`) plus eye |
| **The corner mark** | it's shapes, not text | eye: keep 0.4 units clear |
| **Ligatures** (`>=` as `≥` in `C()`/`T(mono=True)`) | the text is "correct" | eye; use `CodeBlock` or no-ligature `MarkupText` for operators |
| **Text over shapes or lines** | only text–text pairs are compared | eye; `backstroke()` labels that cross lines |
| **Code over code** | code tokens sit flush, so code–code pairs are skipped | eye |
| **Contrast, colour roles, sizes** | not measured | eye, at 480p |
| **Audio** | not inspected here | the voice step ([voice.md](voice.md)) and `tools/check-master.py` |

When a check reports 0 on something you expected to fail, it may be blind to it. Rebuild the bug in a scratch
scene as a positive control before trusting the 0.

## Trace checks for algorithm projects

An algorithm or maths video shows computed values: distances, tables, orders, counts. Each must come from
running the exact code shown on the exact input shown. `projects/bellman-ford-dp/check_trace.py` is the model:
it transcribes the outline's pseudocode line for line, runs it on the on-screen graphs, prints every table
row and asserts it.

```bash
python3 projects/bellman-ford-dp/check_trace.py
#   [OK ] D1: [0, 2, 5, inf]
#   ...
# ALL OK
```

Re-run it after any change to the code, the input or an animation state. Compare every on-screen value (in
`video.py` and in `article.md`) with its output. The `algorithm-trace-check` skill covers how to find good
examples by search and keep the facts consistent.

## The stitched preview

```bash
PROJECT=<slug> tools/with-lock.sh gpu ./render.sh l      # -> renders/<slug>_480p15.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 renders/<slug>_480p15.mp4
```

Watch it end to end once with sound. Check that cue words land on their visuals, that no section card leaves
before it can be read, and that the length is within the target. Report numbers from `ffprobe`, not from
memory.
