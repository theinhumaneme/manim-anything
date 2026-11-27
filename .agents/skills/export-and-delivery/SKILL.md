---
name: export-and-delivery
description: Final 4K export and hand-off of a finished video: tools/export-all.sh, tools/restitch.sh, tools/check-master.py, captions (tools/captions.py), posters (tools/bake-poster.sh), encoding settings and upload notes. Load when exporting or re-stitching a master in exports/, when a master went missing, when check-master reports frames or audio length, when captions.py says "timing check failed", when audio cuts out at scene changes (iPhone), or when choosing a poster or thumbnail.
---

# Export and delivery

The 4K master is rendered **once**, after the 480p checks pass (`render-qa`). Outputs:
`exports/<slug>_2160p60.mp4` (master), `exports/<slug>.srt` + `.vtt` (captions), `exports/<slug>-poster.jpg`.

## Checklist

1. **Exports go last.** A 4K render holds the gpu lock for 10–20 minutes and stalls every other job's TTS, ASR and
   QA renders. While any job still needs voice or 480p work, queue approved projects (e.g. in `PROGRESS.md`) and
   export them together when the GPU is free.
2. **Export with the tool:** `tools/export-all.sh <slug> [slug …]`. It skips a project whose master is newer than
   `video.py`, `narration.py` and `audio/manifest.json`, reuses a fresh `renders/<slug>_2160p60.mp4`, otherwise runs
   `PROJECT=<slug> tools/with-lock.sh gpu ./render.sh k`, then writes the poster and captions.
3. **Lost a master? Restitch, don't re-render:** `tools/restitch.sh <slug>` rebuilds it from the 4K scene files in
   seconds (it refuses stale or missing scenes). Stitched files outside `exports/` have vanished more than once
   (`renders/` is transient); keep masters in `exports/`.
4. **Check the master:** `.venv/bin/python tools/check-master.py <slug> exports/<slug>_2160p60.mp4`.
5. **Look at the poster** (and the master's first seconds) before calling it done.
6. **1080p only if asked:** `PROJECT=<slug> tools/with-lock.sh gpu ./render.sh h` → `renders/<slug>_1080p60.mp4`.

## After a post-approval edit

Compare mtimes before re-exporting: if the 4K scene files are newer than the last change to `video.py` /
`narration.py`, the export is still valid. If one scene failed in a 4K run (cache race), re-render that scene alone
at 4K, then `tools/restitch.sh <slug>`; don't re-render the whole video.

## `check-master.py`: what's a failure

| Output | Meaning |
|---|---|
| `master has N frames, scenes add up to M` | The concat lost or gained frames: re-stitch |
| `<Scene>: N frames, planned M (+0.03s)` with a difference of ±2 frames | Planner rounding, not dropped frames (the tool's own tolerance is ±1, so it may still print FAIL). Only a larger deficit, or a scene older than its sources, is real |
| `audio … ends X s early, expected only the last scene's silent tail` | Audio ending ~2.7 s before the video is expected (the last scene's silent outro isn't filled; plays fine on iPhone); the tool accepts that tail ±0.25 s. More than that is a real problem |
| `frame 0 does not match the poster frame` (with `--poster-time T`) | Only relevant if you baked the poster into frame 0 |

## Audio at scene changes (iPhone)

Each scene's audio ends 1.7–3.2 s before its video. A plain concat re-encode stored each gap as **one ~2 s AAC
packet**; Android, VLC and ffmpeg play it, Apple's AVFoundation cuts the audio there. `render.sh` and
`tools/restitch.sh` concat with `-af aresample=async=1:first_pts=0`, which writes real silence into the gaps.

- Check a master: `ffprobe -select_streams a:0 -show_entries packet=duration_time <master>` must show no packet
  over 0.05 s (except at the very end).
- Locate any audio fault layer by layer: picked WAV (`projects/<slug>/audio/<key>.wav`) → scene MP4
  (cross-correlate each clip) → master. Ask the user which clips and which device fail first; when they say the clips
  sound fine, move to the next layer.
- Uploads made from a master stitched without the gap fill may still carry the problem.

## Captions (`tools/captions.py`)

- Run by `export-all.sh` / `restitch.sh`; by hand: `.venv/bin/python tools/captions.py <slug>` (or `--video <file>`).
  Text comes from `NARRATION` (names spelled right), each clip is found in the master by cross-correlation, and cue
  boundaries snap to pauses.
- "timing check failed; captions not written": the master doesn't match the scenes (stale or re-encoded). Restitch
  first; never write captions from a mismatched master.
- A catchphrase repeated with identical audio can't be told apart by the matcher: vary the wording of repeats in
  the script.
- Valid output: lines ≤ 42 chars, ≤ 2 lines per cue, no overlaps, text identical to `NARRATION`, no tiny cues
  (≤ 12 chars are merged into a neighbour; no split at "...").
- Platform auto-captions mangle technical names: upload `exports/<slug>.srt` as the video's captions.

## Posters and thumbnails

- The poster is the **title card**: `export-all.sh` grabs the frame 1.2 s before the end of the first scene (a
  subtitle can fade in late, so an earlier offset showed only the title). Fixed timestamps landed on scene 2.
- If it's wrong, grab 3 candidates (e.g. +0.0 / +1.0 / +1.8 s around the title card), look, pick one, export at
  1920 px wide (`ffmpeg -ss <t> -i <master> -frames:v 1 -vf scale=1920:-1 -q:v 3 exports/<slug>-poster.jpg`).
- Upload the poster as the custom thumbnail; an auto-picked frame was a grey placeholder once.
- `tools/bake-poster.sh <first-scene.mp4> <t> <out.mp4>` makes the poster frame 0 by re-encoding only the first scene
  (same settings as `manim.cfg`) so players show it while idle. Tested at 480p only (frame counts and profile match
  for stream-copy joining): re-check at 4K on its first real use, then `check-master.py --poster-time <t>`.

## Encoding and background (settled; measure before changing)

- `manim.cfg`: x264 **CRF 16, preset slow, tune animation, BT.709** tags (Manim's default CRF 23 gave ~1 Mbps at 4K,
  and the platform re-encode compounds those artifacts). Verify with `ffprobe`: `bt709`, `crf=16.0`.
- Flat backgrounds survive YouTube's VP9 tiers and messaging-app bitrates; the off-black background showed the least
  ringing around text. **No gradients, vignettes or faint grids**: a faint low-contrast grid doubled the background
  error, and a soft vignette banded into visible ovals.
- Judge background artifacts by measuring background pixels directly (VMAF barely moves; text dominates it).
  Tagged vs untagged files differ by a uniform 1–2 levels (colour-tag interpretation, not an artifact): remove that
  offset (median of the flat background) before comparing, and tag everything BT.709.
- Verify a flat background numerically: sample corner and centre pixels of a 4K frame; all must match `#0B0B0D`.
- Masters are ~90 MB for 10 minutes at 4K. 4K renders of a 10-minute video took ~5 minutes on an M4 Pro (all scenes
  in parallel on Cairo).

## Side-by-side comparisons (old vs new)

- Keep old masters when the user wants to compare. Labels: draw them into a PNG with Pillow (`ffmpeg` here has no
  `drawtext`) and `overlay` it.
- `overlay=shortest=1` cut one 7 s short: use `overlay=…:eof_action=pass`. The narration track ends at the last clip
  and `-shortest` cut the silent end card: pad the audio (`apad`) and set `-t` to the video length. Check the output
  duration against both inputs.

## Uploading (the user does it)

- Uploads and publishing stay manual unless the user says otherwise. Hand over the master, the `.srt` and the poster.
- When the user pastes the video link, verify the title (e.g. through the platform's oEmbed endpoint) before swapping
  any embed (`publishing-articles`).
- Report sizes and durations from `ls -la` / `ffprobe` run now, not from memory.
