#!/usr/bin/env bash
# Contact sheet of one rendered 480p scene: 20 frames evenly spread over the scene, tiled 4x5.
# Usage: tools/sheet.sh <slug> <Scene>   -> dev/sheets/<slug>/<Scene>.png   (render the scene at 480p first)
set -euo pipefail
cd "$(dirname "$0")/.."
slug=$1; s=$2
f="media/$slug/videos/video/480p15/$s.mp4"
[ -f "$f" ] || { echo "missing $f (render it with ./render.sh l or manim -ql)"; exit 1; }
out="dev/sheets/$slug"; mkdir -p "$out"
d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")
n=$(python3 -c "print(max(1.0, ($d - 0.5) / 20))")
ffmpeg -y -loglevel error -i "$f" -vf "fps=1/$n,scale=427:-1,tile=4x5" -frames:v 1 "$out/$s.png"
echo "$out/$s.png (${d}s, one frame every ${n}s)"
