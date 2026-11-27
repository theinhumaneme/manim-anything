# Export: the final 4K master, captions and poster

The final export runs once per project, after the 480p checks pass ([quality.md](quality.md)). A 4K render
holds the `gpu` lock for 10–20 minutes, which stalls every other job's voice and QA work. When several projects
are in flight, queue the approved ones and export them in one batch at the end.

## `tools/export-all.sh`

```bash
tools/export-all.sh                         # every project with video.py + narration.py
tools/export-all.sh memento-pattern         # only the named ones
```

For each project:

1. **Skip if up to date.** If `exports/<slug>_2160p60.mp4` is newer than `video.py`, `narration.py` and
   `audio/manifest.json`, it prints `[<slug>] up to date, skipping`.
2. **Reuse a fresh render.** If `renders/<slug>_2160p60.mp4` is newer than those files, it's used as is.
3. **Otherwise render.** It runs `PROJECT=<slug> tools/with-lock.sh gpu ./render.sh k`, so the voice step runs
   too. It takes the lock per project, so other jobs get a turn between projects. Only lines matching
   `clips match|WARNING|Wrote|failed|Error` are shown.
4. **Copy** the render to `exports/<slug>_2160p60.mp4` (the master).
5. **Poster.** It grabs the frame 1.2 s before the end of the first scene. That's normally the title card,
   because both examples end their first scene on it. The frame is scaled to 1920 px wide and saved as
   `exports/<slug>-poster.jpg`.
6. **Captions.** `tools/captions.py <slug>` writes `exports/<slug>.srt` and `.vtt`. If captions fail, the
   master is kept.

It ends with `export-all done`. A failure in one project is printed (`render failed`,
`output missing after render`) and the loop moves on. The script has no overall failure exit code, so read
its output.

Caveats:
- The staleness check only looks at `video.py`, `narration.py` and the manifest. After changing
  `components.py`, `cues.json` or a font, delete the old master (or render with `./render.sh k` yourself) to
  force a new export.
- It doesn't run `tools/check-master.py`. Run that yourself (below).

## `tools/restitch.sh`: rebuild a master without rendering

```bash
tools/restitch.sh memento-pattern [more slugs…]
```

If a master went missing, or you replaced one scene file, this rebuilds the master from the 4K scene files in
`media/<slug>/videos/video/2160p60/`, in seconds. It refuses if any scene in `SCENES` is missing or older than
`video.py`, `narration.py` or the manifest (`[<slug>] not restitched: re-render with tools/export-all.sh <slug>`).
It uses the same concat as `render.sh` (video stream copy; audio re-encoded with
`aresample=async=1:first_pts=0`, AAC 192 kbit/s). Then it writes the master, the poster and the captions
exactly like `export-all.sh` and prints the duration and size. It never re-renders, so never re-render just to
get a file back.

## `tools/check-master.py`: did any frames go missing?

A render can exit cleanly and still lose frames. This check reads container metadata only, so it's fast:

```bash
.venv/bin/python tools/check-master.py memento-pattern exports/memento-pattern_2160p60.mp4
.venv/bin/python tools/check-master.py memento-pattern exports/memento-pattern_2160p60.mp4 --poster-time 21.3
.venv/bin/python tools/check-master.py memento-pattern renders/memento-pattern_480p15.mp4 --res 480p15
```

| # | Check | A failure means |
|---|---|---|
| 1 | the master's video frame count equals the sum of the scene files' frames | the concat lost or duplicated frames (`master has N frames, scenes add up to M (±k)`) |
| 2 | each scene's frame count equals its planned length (the scene timeline at the master's fps) within ±1 frame | `S: n frames, planned p (±x.xx s): dropped frames or a render older than the sources` |
| 3 | the audio ends early only by the last scene's silent tail, ±0.25 s | audio went missing somewhere (`audio … ends … early, expected only the last scene's silent tail`) |
| 4 | with `--poster-time T`: frame 0 of the master matches the first scene's frame at `T` (PSNR ≥ 35 dB) | the poster isn't baked in as frame 0 (see "Posters") |

It prints `<file>: N frames @ fps = …s across M scenes`, then each `FAIL` line, or `OK: no dropped frames`.
Exit code 1 on any failure.

How to read check 2:
- **A negative difference** (fewer frames than planned) means dropped frames, or a scene render older than
  its sources. Re-render that scene.
- **A small positive difference (+1 or +2 frames, a few hundredths of a second)** comes from the planner's
  frame rounding, not from a real drop. The tool still prints it as a `FAIL`, because its tolerance is ±1 frame.
  Confirm that check 1 passes (the master equals the sum of its scenes) and move on.

Check 3 accepts the tail because `aresample=async=1` fills the silent gaps *between* scenes with real samples,
but not the silent outro after the last clip. That plays fine everywhere, including iPhones. To confirm the
gaps were filled, no audio packet may be longer than 0.05 s:

```bash
ffprobe -v error -select_streams a:0 -show_entries packet=duration_time -of csv=p=0 exports/<slug>_2160p60.mp4 | sort -n | tail -1
```

Check 2 needs the scene timelines at the master's frame rate. If they're stale, `tools/scene_timeline.py`
re-records them, which needs `.venv` and, for MathTex projects, LaTeX.

## Captions: `tools/captions.py`

```bash
.venv/bin/python tools/captions.py memento-pattern                    # from exports/memento-pattern_2160p60.mp4
.venv/bin/python tools/captions.py --all                              # every master in exports/
.venv/bin/python tools/captions.py memento-pattern --video renders/memento-pattern_480p15.mp4
```

Captions are built from the script, so names are spelled exactly. They are timed against the real master, so
they're right whatever the scene timing was:

1. **Find each clip** (`audio/<key>.wav`) in the video's audio track by FFT cross-correlation. The search
   starts just before where the previous clip ended and looks 120 s ahead; if that fails, it searches the whole
   track. A match needs a normalized correlation ≥ 0.8.
2. **Split each clip's text into cues.** First into sentences (never at an ellipsis), then at clause
   punctuation, then into even word chunks, so that each cue fits **2 lines × 42 characters**. Cues of 12
   characters or fewer are merged into a neighbour.
3. **Time the cues inside the clip.** Each boundary starts at its share of the text, then moves onto a nearby
   pause (quieter than -45 dB for at least 0.15 s, within 0.6 s). The boundaries are chosen together, so they
   stay in order and every cue keeps a minimum length.
4. **Tidy up.** Each cue is extended by 0.15 s and kept on screen for at least 0.7 s, but always ends 0.04 s
   before the next one. Two-line cues are balanced.
5. **Validate** before writing: no empty cue, no overlap, and the last cue ends no later than 0.5 s after the
   video. If any check fails, nothing is written (`timing check failed; captions not written`).

It writes `exports/<slug>.srt` (for YouTube and most players) and `exports/<slug>.vtt` (for an HTML5
`<track>`). Exit code 1 if any project failed. Note that `--video` also writes to `exports/<slug>.srt`/`.vtt`,
replacing the master's captions.

| Failure | Cause | Fix |
|---|---|---|
| `<key>: missing …wav` | the voice step didn't run, or `audio/` was cleaned | run the voice step |
| `<key>: not found in the video (best match 0.xx)` | the master doesn't contain that clip's take (stale master, or a re-take after the render) | re-export or restitch |
| `timing check failed` | the master doesn't match the scenes (stale or re-encoded) | restitch first, never caption a mismatched master |
| a repeated line with identical audio is placed wrongly | two clips sound the same, so the correlation can't tell them apart | vary the wording of the repeat in the script |

## Posters

The poster is the idle frame players and platforms show. `export-all.sh` and `restitch.sh` take it at
`first scene duration − 1.2 s`. **Look at it.** If the subtitle fades in late, or the scene doesn't end on the
title card, grab a few candidates and pick one:

```bash
for t in 18.0 19.0 19.8; do
  ffmpeg -y -loglevel error -ss "$t" -i exports/<slug>_2160p60.mp4 -frames:v 1 -vf scale=1920:-1 -q:v 3 "dev/poster-$t.jpg"
done
cp dev/poster-19.0.jpg exports/<slug>-poster.jpg
```

### `tools/bake-poster.sh`: make the poster frame 0

Some players show the first frame rather than a separate thumbnail. To make the poster frame 0 of the video:

```bash
tools/bake-poster.sh media/<slug>/videos/video/2160p60/S1Hook.mp4 19.0 dev/S1Hook-baked.mp4
```

It re-encodes **only the first scene**, replacing frame 0 with the frame at `19.0` s of the same scene. The
frame count, duration and audio are unchanged (the audio is stream-copied). It encodes with the same settings as
`manim.cfg` (libx264 High profile, CRF 16, preset slow, tune animation, BT.709 tags, yuv420p), so the result
joins the other scene files by stream copy. It exits 1 if the frame count changed. Nothing calls it
automatically. One way to use it:

```bash
cp media/<slug>/videos/video/2160p60/S1Hook.mp4 dev/S1Hook-original.mp4          # keep the original
mv dev/S1Hook-baked.mp4 media/<slug>/videos/video/2160p60/S1Hook.mp4
tools/restitch.sh <slug>
.venv/bin/python tools/check-master.py <slug> exports/<slug>_2160p60.mp4 --poster-time 19.0
```

`restitch.sh` then takes its poster from `duration − 1.2 s` again; replace it if you chose another time. The
first scene starts at 0, so a scene time is also a master time.

## Encoding settings: `manim.cfg`

```ini
[video_encoder]
video_codec = libx264

[video_encoder.options]
crf = 16
preset = slow
tune = animation
x264-params = colorprim=bt709:transfer=bt709:colormatrix=bt709
```

Manim reads it automatically when it runs from the repo root, so it applies to every render at every
resolution.

| Setting | Why |
|---|---|
| `crf = 16` | Manim's default (CRF 23) gave about 1 Mbit/s at 4K, and the platforms' re-encodes compound those artefacts. CRF 16 keeps flat colours and text edges clean. |
| `preset = slow` | better compression at the same quality |
| `tune = animation` | tuned for flat areas and hard edges, which is what these videos are |
| BT.709 tags | stop players and upload platforms from guessing the colour space |

The flat off-black background (`#0B0B0D`, no gradient or texture) is part of the same decision: in tests every
flat background survived YouTube's and WhatsApp's re-encodes, and black rang least around text.

## A 1080p copy

Make one only if someone asked for it:

```bash
PROJECT=<slug> tools/with-lock.sh gpu ./render.sh h          # -> renders/<slug>_1080p60.mp4
```

It's the same cut as the 4K master, so the captions in `exports/` fit it as they are. Copy the file to
`exports/` yourself if you want it kept there.

## Uploading

- Upload `exports/<slug>_2160p60.mp4`.
- Upload `exports/<slug>.srt` as the English captions. Automatic captions mangle technical names.
- Use `exports/<slug>-poster.jpg` (the title card, 1920 px wide) as the custom thumbnail, after looking at it.
- Before publishing a master stitched by an old pipeline, play it on an iPhone across a scene change. Masters
  without `aresample=async=1` cut the audio there.
- `exports/`, `renders/` and `media/` are gitignored. Never commit video files. Keep masters in `exports/`:
  stitched files elsewhere have disappeared before (sync tools, cleanups). If a master goes missing, use
  `tools/restitch.sh`.
- Uploading and publishing are outward-facing: confirm with the owner first.
