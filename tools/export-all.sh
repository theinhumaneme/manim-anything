#!/usr/bin/env bash
# Final 4K export of every project (or the named ones).
#   tools/export-all.sh [slug ...]      (default: every projects/<slug>/ with video.py + narration.py)
# Per project:
#   - skipped if exports/<slug>_2160p60.mp4 is newer than video.py, narration.py and the audio manifest;
#   - otherwise rendered with `PROJECT=<slug> ./render.sh k` under the "gpu" lock (one project at a time, so other
#     jobs can take the lock in between); a fresh renders/<slug>_2160p60.mp4 is reused instead of re-rendering;
#   - writes exports/<slug>_2160p60.mp4 (the master), exports/<slug>.srt + .vtt (tools/captions.py) and
#     exports/<slug>-poster.jpg (a frame 1.2 s before the end of the first scene, normally the title card: check it).
set -uo pipefail
cd "$(dirname "$0")/.."
# mtime in seconds (BSD/macOS stat -f, GNU/Linux stat -c)
fmtime() { stat -f %m "$@" 2>/dev/null || stat -c %Y "$@" 2>/dev/null; }
mkdir -p exports
slugs=("$@")
[ ${#slugs[@]} -gt 0 ] || slugs=($(for d in projects/*/; do s=$(basename "$d"); [ -f "$d/video.py" ] && [ -f "$d/narration.py" ] && echo "$s"; done))

newest_src() {  # mtime of the newest source file of a project
  local s=$1
  fmtime "projects/$s/video.py" "projects/$s/narration.py" "projects/$s/cues.json" "projects/$s/audio/manifest.json" components.py 2>/dev/null | sort -n | tail -1
}
mtime() { fmtime "$1" 2>/dev/null || echo 0; }

for s in "${slugs[@]}"; do
  master="exports/${s}_2160p60.mp4"
  render="renders/${s}_2160p60.mp4"
  src=$(newest_src "$s")
  if [ "$(mtime "$master")" -gt "$src" ]; then
    echo "[$s] up to date, skipping"
    continue
  elif [ -f "$render" ] && [ "$(mtime "$render")" -gt "$src" ]; then
    echo "[$s] fresh render in renders/, reusing"
  else
    echo "[$s] rendering 4K ..."
    if ! PROJECT="$s" tools/with-lock.sh gpu ./render.sh k 2>&1 | grep -E "clips match|WARNING|Wrote|failed|Error"; then
      echo "[$s] render failed"; continue
    fi
    [ -f "$render" ] || { echo "[$s] output missing after render"; continue; }
  fi
  cp -p "$render" "$master"
  first=$(PROJECT="$s" .venv/bin/python -c "import runpy; print(runpy.run_path('projects/$s/video.py')['SCENES'][0])" 2>/dev/null | tail -1)
  scene="media/$s/videos/video/2160p60/$first.mp4"
  t=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$scene" 2>/dev/null | awk '{t=$1-1.2; if (t<0) t=0; print t}')
  ffmpeg -y -loglevel error -ss "${t:-20}" -i "$master" -frames:v 1 -vf scale=1920:-1 -q:v 3 "exports/$s-poster.jpg" \
    && echo "[$s] exported: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$master" | cut -d. -f1)s, poster at ${t:-20}s"
  .venv/bin/python tools/captions.py "$s" || echo "[$s] captions failed (master kept)"
done
echo "export-all done"
