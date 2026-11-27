#!/usr/bin/env bash
# Render all scenes of one project and stitch them into one narrated video.
# Usage: PROJECT=<slug> ./render.sh [l|m|h|k]   (default: k = 2160p60 4K; l = 480p15 for checks; m = 720p30; h = 1080p60)
#   reads projects/<slug>/{narration.py,video.py,audio/}, renders scenes into media/<slug>/,
#   writes renders/<slug>_<res>.mp4. LESSON=<slug> is accepted as an alias for PROJECT.
set -euo pipefail
cd "$(dirname "$0")"
PROJECT="${PROJECT:-${LESSON:-}}"
: "${PROJECT:?Set PROJECT=<slug>, e.g. PROJECT=memento-pattern ./render.sh l}"
export PROJECT
DIR="projects/$PROJECT"
[ -f "$DIR/video.py" ] && [ -f "$DIR/narration.py" ] || { echo "Missing $DIR/video.py or narration.py"; exit 1; }
MEDIA="media/$PROJECT"
Q="${1:-k}"
case "$Q" in l) RES=480p15;; m) RES=720p30;; h) RES=1080p60;; k) RES=2160p60;; *) echo "bad quality"; exit 1;; esac

# 1) voiceover: synthesize changed clips, verify with ASR, re-take failures (see tools/voice.sh)
tools/voice.sh

# 2) scenes (in parallel)
SCENES=$(.venv/bin/python -c "import runpy; print(' '.join(runpy.run_path('$DIR/video.py')['SCENES']))")
mkdir -p "$MEDIA"
pids=()
for s in $SCENES; do
  .venv/bin/manim -q"$Q" --disable_caching --media_dir "$MEDIA" "$DIR/video.py" "$s" > "$MEDIA/log_$s.txt" 2>&1 &
  pids+=($!)
  sleep 2   # stagger launches: parallel renders race on Manim's shared text-SVG cache
done
fail=0
for p in "${pids[@]}"; do wait "$p" || fail=1; done
[ $fail -eq 0 ] || { echo "A scene failed - see $MEDIA/log_*.txt"; exit 1; }

# 3) concatenate. aresample=async=1 fills the silent scene tails with real samples: without it the
#    gaps become one ~2 s AAC packet each, and iPhone (AVFoundation) playback cuts the audio there.
mkdir -p renders
OUT="renders/${PROJECT}_$RES.mp4"
LIST="$MEDIA/concat_$RES.txt"; : > "$LIST"
for s in $SCENES; do echo "file '$PWD/$MEDIA/videos/video/$RES/$s.mp4'" >> "$LIST"; done
ffmpeg -y -loglevel error -f concat -safe 0 -i "$LIST" -c:v copy -af aresample=async=1:first_pts=0 -c:a aac -b:a 192k "$OUT"
echo "Wrote $OUT ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")s)"
