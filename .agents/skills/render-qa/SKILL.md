---
name: render-qa
description: The 480p check loop for a project's video: rendering scenes and the stitched preview, contact sheets (tools/sheet.sh), the QA tools (check-overlaps, check-readability, transition-stills, scene_timeline) and what they can't see, and what "done" means before a 4K export. Load before rendering anything, when render.sh says "A scene failed", when a stitch can't open a scene file or concat list, when ffprobe says "moov atom not found", or before reporting a video as finished.
---

# Render and QA at 480p

All checking happens at **480p15**. 4K (or 1080p) costs ~8× the time, adds nothing to a layout or timing check, and
holds the gpu lock for 10–20 minutes; the final export is a separate step (`export-and-delivery`).

## Checklist

1. **Render early.** Build and render every scene at 480p before the voice exists (`VoiceScene` times clips from the
   word count), review the sheets while TTS waits for the gpu lock, then re-render with the real audio.
2. **Stitch only with `render.sh`:** `PROJECT=<slug> tools/with-lock.sh gpu ./render.sh l` →
   `renders/<slug>_480p15.mp4`. Never type an `ffmpeg concat` yourself or use your own stitch script: pipeline fixes
   (the audio gap fill, `aresample=async=1`) live in `render.sh`.
3. **Sync log:** `VOICE_DEBUG=1 PROJECT=<slug> tools/with-lock.sh gpu ./render.sh l`, then
   `grep -n "OVERRUN\|LATE" media/<slug>/log_*.txt`. Catchphrase clips: no OVERRUN. Others: ≤ 1.5 s.
4. **Both text checks must print 0:** `.venv/bin/python tools/check-overlaps.py <slug>` and
   `.venv/bin/python tools/check-readability.py <slug>`.
5. **Transition stills:** `.venv/bin/python tools/transition-stills.py <slug>` → `dev/qa/<slug>/stills/`.
   They catch one- or two-frame collisions that evenly spaced sheets miss.
6. **A contact sheet for every scene, opened and looked at:** `tools/sheet.sh <slug> <Scene>` →
   `dev/sheets/<slug>/<Scene>.png` (20 frames spread over the whole scene). Check both side edges, the bottom-right
   corner mark, small text, ligatures (`≥` for `>=`) and every MathTex frame.
7. **Rebuild sheets after the final render.** Sheets made from an earlier render are stale evidence.
8. **A fix is done only after you've opened the frame that shows it.**

## Commands

```bash
cd <repo> && PROJECT=<slug> .venv/bin/manim -ql --disable_caching --media_dir media/<slug> projects/<slug>/video.py <Scene>
cd <repo> && PROJECT=<slug> tools/with-lock.sh gpu ./render.sh l          # voice (cached) + all scenes + stitch
cd <repo> && PROJECT=<slug> tools/with-lock.sh gpu ./render.sh m          # optional 720p30 look at fine detail
cd <repo> && for s in $(PROJECT=<slug> .venv/bin/python -c "import runpy; print(' '.join(runpy.run_path('projects/<slug>/video.py')['SCENES']))" | tail -1); do tools/sheet.sh <slug> $s; done
```

- Scene files: `media/<slug>/videos/video/480p15/<Scene>.mp4`; logs: `media/<slug>/log_<Scene>.txt`.
- Start long renders as a separate background command and wait on the final marker:
  `until grep -qE 'Wrote |A scene failed' <log>; do sleep 20; done` (or `while kill -0 $pid 2>/dev/null; do sleep 20; done`).
  One watcher per job.
- Reading `SCENES` outside `render.sh`: always set `PROJECT=` and take `| tail -1` (banner lines print first).
  **Never hide stderr** (`2>/dev/null`) in a check that decides whether to re-render: an empty scene list must be
  an error, not "everything is stale".

## What the QA tools see, and what they don't

| Tool | Checks | Blind to |
|---|---|---|
| `tools/scene_timeline.py` | Replays a scene in skip mode with the real frame rounding (an animated play = `ceil(run_time·fps)` frames, a wait = `floor(d·fps)`); frame-exact vs a real render. Writes `dev/qa/<slug>/<Scene>.<fps>fps.timeline.json`; timelines are per fps | Pixels |
| `tools/check-overlaps.py` | Settled `Text`/`MarkupText` boxes intersecting for ≥ 0.3 s | Text vs shapes, MathTex, frame edges |
| `tools/check-readability.py` | Prose held < 0.3 s/word (min 0.8 s) from fully shown to leaving | MathTex, text size, edges |
| `tools/transition-stills.py` | First / mid / last frame of every entering or exiting play | Anything you don't look at |
| `tools/sheet.sh` | 20 evenly spread frames | Collisions shorter than the spacing |

So: **0/0 from the tools is not "it looks right".** Recap chips clipped at the right edge, labels on the corner mark,
`≥` in code chips and leader lines crossing code all passed both tools. Back the eye with geometric asserts in the
scene code (`manim-scene-craft`).

**A check that flags nothing may be blind.** Before trusting a 0 from a new or changed check, rebuild the bug in a
scratch scene (a positive control) and confirm it's caught.

## Looking at images

- Images get downscaled when an agent views them: a 1280×12000 screenshot reads as ~208×2000 and nothing is
  legible. **Crop tall sheets and screenshots into pieces ≤ 1,600 px tall** before judging them
  (`ffmpeg -i in.png -vf crop=w:h:x:y out.png`, or `.venv/bin/python` with Pillow).
- If a word is hard to read on the 480p sheet, it's too small.
- `ffmpeg` here has no `drawtext` filter: draw labels into a PNG with Pillow and `overlay` it.
- `ffmpeg select='eq(n,…)+…'` with ~120 terms fails ("Cannot allocate memory"): batches of 40 frame numbers.

## When something fails

| Symptom | Cause | Fix |
|---|---|---|
| `A scene failed - see media/<slug>/log_*.txt` | One scene crashed | `for f in media/<slug>/log_*.txt; do grep -q "File ready" $f \|\| { echo "== $f"; grep -B3 Error $f; }; done`, then `grep -n "❱" <log>` |
| Stitch: "Error opening input file …/<Scene>.mp4" or "…concat_480p15.txt" | A scene crashed earlier | Same as above; fix that scene first |
| `FileNotFoundError …/texts/*.svg`, `InvalidDataError`, ".dvi to SVG" | Cache race between parallel `manim` runs | Re-render that scene alone, then `render.sh l` again. Max 3 `manim` processes; ad-hoc parallel runs need separate `--media_dir dev/<name>` |
| `ffprobe`: "moov atom not found" | The file is still being written | Check the lock holder (`cat /tmp/manim-anything-lock-gpu/*`, `ps -E \| grep PROJECT=`) and wait |
| A render ran although the edit before it failed | Commands joined with `;`, or `sed -i ''` silently matched nothing | Join with `&&`; patch with a Python replace that asserts one match (`assert s.count(old) == 1`); `grep` the new value before rendering |
| Two projects have identical durations | Same frame count at 15 fps, by coincidence | Compare scene lists and a frame each before suspecting a copy |

## Definition of done (before asking for the 4K export)

- `render.sh l` finished with `Wrote renders/<slug>_480p15.mp4` in this session, voice run ended `VOICE DONE` with no
  unexplained BAD clips.
- `grep OVERRUN` shows nothing on catchphrase clips and nothing over 1.5 s elsewhere.
- `check-overlaps.py` and `check-readability.py` print 0; transition stills reviewed.
- Every scene's sheet rebuilt from the final render and opened; edges, corner mark, ligatures and MathTex checked.
- Algorithm projects: the trace check prints its all-OK line (`algorithm-trace-check`).
- Every claim in the report comes from a command run this session (`ls`, `ffprobe`, the QA output), not memory.

## Shell notes (zsh is the default shell)

- zsh doesn't word-split unquoted variables: `S="S1Hook S2Card"; for s in $S` runs once. Use an array, `${=S}` or
  `bash -c '…'`. Unmatched globs error ("no matches found"); quote URLs.
- Start every command with `cd <repo> &&`; use literal paths in `rm`; never mix `kill` and `rm` in one command.
- No long foreground `sleep`: wait in a background `until …; do sleep 20; done` loop.
- Quote arguments in loops carefully (`set -- $t` + `-ss "$2"` once broke frame grabs); use a small function.
