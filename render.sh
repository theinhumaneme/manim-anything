#!/usr/bin/env bash
# Render all scenes of one lesson and stitch them into one narrated video.
# Usage: LESSON=<slug> ./render.sh [l|m|h|k]   (default: k = 2160p60 4K; h = 1080p60 on request)
#   reads lessons/<slug>/{narration.py,video.py,audio/}, renders into media/<slug>/,
#   writes <slug>_<res>.mp4 at the repo root.
set -euo pipefail
cd "$(dirname "$0")"
: "${LESSON:?Set LESSON=<slug>, e.g. LESSON=state-pattern ./render.sh l}"
export LESSON
DIR="lessons/$LESSON"
[ -f "$DIR/video.py" ] && [ -f "$DIR/narration.py" ] || { echo "Missing $DIR/video.py or narration.py"; exit 1; }
AUDIO="$DIR/audio"
MEDIA="media/$LESSON"
Q="${1:-k}"
case "$Q" in l) RES=480p15;; m) RES=720p30;; h) RES=1080p60;; k) RES=2160p60;; *) echo "bad quality"; exit 1;; esac

# 1) voiceover (only re-synthesizes changed lines)
HF_HUB_OFFLINE=1 .venv-tts/bin/python generate_voiceover.py
# 1b) pick the best take per clip (Qwen3-ASR transcript + forced-aligner word timing);
#     failing clips get one extra take and are re-checked, up to 2 re-take rounds.
for round in 1 2 3; do
  if HF_HUB_OFFLINE=1 .venv-asr/bin/python verify_voiceover.py --pick | grep -E '^BAD|^ {6}|clips match'; then
    break
  fi
  if [ "$round" -eq 3 ]; then
    echo "WARNING: still flagged after re-takes, using best take: $(cat "$AUDIO/retake.txt")"
    break
  fi
  echo "Re-taking: $(cat "$AUDIO/retake.txt")"
  HF_HUB_OFFLINE=1 .venv-tts/bin/python generate_voiceover.py --add-take 2>&1 | grep -E '^re-take|Error'
done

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

# 3) concatenate
OUT="${LESSON}_$RES.mp4"
LIST="$MEDIA/concat_$RES.txt"; : > "$LIST"
for s in $SCENES; do echo "file '$PWD/$MEDIA/videos/video/$RES/$s.mp4'" >> "$LIST"; done
ffmpeg -y -loglevel error -f concat -safe 0 -i "$LIST" -c:v copy -c:a aac -b:a 192k "$OUT"
echo "Wrote $OUT ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")s)"
