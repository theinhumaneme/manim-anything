#!/usr/bin/env bash
# Render all scenes and stitch them into one narrated video.
# Usage: ./render.sh [l|m|h|k]   (default: k = 2160p60 4K; h = 1080p60 on request)
set -euo pipefail
cd "$(dirname "$0")"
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
    echo "WARNING: still flagged after re-takes, using best take: $(cat audio/retake.txt)"
    break
  fi
  echo "Re-taking: $(cat audio/retake.txt)"
  HF_HUB_OFFLINE=1 .venv-tts/bin/python generate_voiceover.py --add-take 2>&1 | grep -E '^re-take|Error'
done

# 2) scenes (in parallel)
SCENES=$(.venv/bin/python -c "import sys; sys.path.insert(0,'.'); from state_pattern import SCENES; print(' '.join(SCENES))" 2>/dev/null)
pids=()
for s in $SCENES; do
  .venv/bin/manim -q"$Q" --disable_caching state_pattern.py "$s" > "media/log_$s.txt" 2>&1 &
  pids+=($!)
  sleep 2   # stagger launches: parallel renders race on Manim's shared text-SVG cache
done
fail=0
for p in "${pids[@]}"; do wait "$p" || fail=1; done
[ $fail -eq 0 ] || { echo "A scene failed - see media/log_*.txt"; exit 1; }

# 3) concatenate
LIST=media/concat_$RES.txt; : > "$LIST"
for s in $SCENES; do echo "file '$PWD/media/videos/state_pattern/$RES/$s.mp4'" >> "$LIST"; done
ffmpeg -y -loglevel error -f concat -safe 0 -i "$LIST" -c:v copy -c:a aac -b:a 192k "StatePattern_$RES.mp4"
echo "Wrote StatePattern_$RES.mp4 ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "StatePattern_$RES.mp4")s)"
