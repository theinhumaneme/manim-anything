#!/usr/bin/env bash
# Voiceover only: synthesize changed clips (Qwen3-TTS), verify them (Qwen3-ASR + forced aligner), re-take failures.
# Usage: PROJECT=<slug> tools/with-lock.sh gpu tools/voice.sh      (render.sh runs this as its first step)
# Prints "VOICE DONE" at the end, so a background wait can `until grep -q 'VOICE DONE' log`.
set -euo pipefail
cd "$(dirname "$0")/.."
PROJECT="${PROJECT:-${LESSON:-}}"
: "${PROJECT:?Set PROJECT=<slug>}"
export PROJECT
AUDIO="projects/$PROJECT/audio"
HF_HUB_OFFLINE=1 .venv-tts/bin/python generate_voiceover.py
# Pick the best take per clip; failing clips get one extra take and are re-checked, up to 2 re-take rounds.
for round in 1 2 3; do
  if HF_HUB_OFFLINE=1 .venv-asr/bin/python verify_voiceover.py --pick | grep -E '^BAD|^ {6}|clips match'; then break; fi
  if [ "$round" -eq 3 ]; then echo "WARNING: still flagged after re-takes, using best take: $(cat "$AUDIO/retake.txt")"; break; fi
  echo "Re-taking: $(cat "$AUDIO/retake.txt")"
  HF_HUB_OFFLINE=1 .venv-tts/bin/python generate_voiceover.py --add-take 2>&1 | grep -E '^re-take|Error'
done
echo "VOICE DONE"
