#!/usr/bin/env bash
# Export every lesson's video in 4K (2160p60) and publish it to the local site player.
#   tools/export-all.sh [slug ...]      (default: every lessons/<slug>/ with video.py + narration.py)
# Per lesson:
#   - skipped if exports/<slug>_2160p60.mp4 is newer than video.py, narration.py and the audio manifest
#   - otherwise rendered with `LESSON=<slug> ./render.sh k` under the "gpu" lock (one lesson at a time,
#     so other jobs can take the lock between lessons); a fresh <slug>_2160p60.mp4 already at the repo
#     root is reused instead of re-rendering
#   - master saved to exports/ (root-level MP4s have vanished twice), copied to
#     site/static/videos/<slug>.mp4, and a poster grabbed from the title card (first scene end - 1.2 s; check it, subtitles fade in late)
set -uo pipefail
cd "$(dirname "$0")/.."
mkdir -p exports site/static/videos
slugs=("$@")
[ ${#slugs[@]} -gt 0 ] || slugs=($(for d in lessons/*/; do s=$(basename "$d"); [ -f "$d/video.py" ] && [ -f "$d/narration.py" ] && echo "$s"; done))

newest_src() {  # mtime of the newest source file for a lesson
  local s=$1
  stat -f %m "lessons/$s/video.py" "lessons/$s/narration.py" "lessons/$s/audio/manifest.json" 2>/dev/null | sort -n | tail -1
}
mtime() { stat -f %m "$1" 2>/dev/null || echo 0; }

for s in "${slugs[@]}"; do
  master="exports/${s}_2160p60.mp4"
  src=$(newest_src "$s")
  if [ "$(mtime "$master")" -gt "$src" ]; then
    echo "[$s] up to date, skipping"
  elif [ -f "${s}_2160p60.mp4" ] && [ "$(mtime "${s}_2160p60.mp4")" -gt "$src" ]; then
    echo "[$s] fresh render at repo root, reusing"
    cp -p "${s}_2160p60.mp4" "$master"
  else
    echo "[$s] rendering 4K ..."
    if ! LESSON="$s" tools/with-lock.sh gpu ./render.sh k 2>&1 | grep -E "clips match|WARNING|Wrote|failed|Error"; then
      echo "[$s] render failed"; continue
    fi
    [ -f "${s}_2160p60.mp4" ] || { echo "[$s] output missing after render"; continue; }
    cp -p "${s}_2160p60.mp4" "$master"
  fi
  cp -p "$master" "site/static/videos/$s.mp4"
  first=$(LESSON="$s" .venv/bin/python -c "import runpy; print(runpy.run_path('lessons/$s/video.py')['SCENES'][0])" 2>/dev/null | tail -1)
  scene="media/$s/videos/video/2160p60/$first.mp4"
  t=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$scene" 2>/dev/null | awk '{t=$1-1.2; if (t<0) t=0; print t}')
  ffmpeg -y -loglevel error -ss "${t:-20}" -i "$master" -frames:v 1 -vf scale=1920:-1 -q:v 3 "site/static/videos/$s-poster.jpg" \
    && echo "[$s] published: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$master" | cut -d. -f1)s, poster at ${t:-20}s"
done
echo "export-all done"
