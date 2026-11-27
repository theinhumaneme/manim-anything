#!/usr/bin/env bash
# Rebuild a project's 4K master from its existing 4K scene renders (no re-rendering; seconds per project).
#   tools/restitch.sh <slug> [slug ...]
# Refuses if any scene in SCENES is missing or older than video.py / narration.py / the audio manifest.
# Writes exports/<slug>_2160p60.mp4, captions (exports/<slug>.srt/.vtt) and exports/<slug>-poster.jpg.
set -uo pipefail
cd "$(dirname "$0")/.."
# mtime in seconds (BSD/macOS stat -f, GNU/Linux stat -c)
fmtime() { stat -f %m "$@" 2>/dev/null || stat -c %Y "$@" 2>/dev/null; }
mkdir -p exports
RES=2160p60
for s in "$@"; do
  scenes=$(PROJECT="$s" .venv/bin/python -c "import runpy; print(' '.join(runpy.run_path('projects/$s/video.py')['SCENES']))" 2>/dev/null | tail -1)
  [ -n "$scenes" ] || { echo "[$s] could not read SCENES"; continue; }
  src=$(fmtime "projects/$s/video.py" "projects/$s/narration.py" "projects/$s/cues.json" "projects/$s/audio/manifest.json" components.py 2>/dev/null | sort -n | tail -1)
  list="media/$s/concat_${RES}_restitch.txt"; : > "$list"; ok=1
  for sc in $scenes; do
    f="media/$s/videos/video/$RES/$sc.mp4"
    if [ ! -f "$f" ]; then echo "[$s] missing $f"; ok=0
    elif [ "$(fmtime "$f")" -lt "$src" ]; then echo "[$s] stale $f (older than the project sources)"; ok=0
    fi
    echo "file '$PWD/$f'" >> "$list"
  done
  [ $ok = 1 ] || { echo "[$s] not restitched: re-render with tools/export-all.sh $s"; continue; }
  out="exports/${s}_$RES.mp4"
  ffmpeg -y -loglevel error -f concat -safe 0 -i "$list" -c:v copy -af aresample=async=1:first_pts=0 -c:a aac -b:a 192k "$out" || { echo "[$s] concat failed"; continue; }
  first=${scenes%% *}
  t=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "media/$s/videos/video/$RES/$first.mp4" | awk '{t=$1-1.2; if (t<0) t=0; print t}')
  ffmpeg -y -loglevel error -ss "$t" -i "$out" -frames:v 1 -vf scale=1920:-1 -q:v 3 "exports/$s-poster.jpg"
  .venv/bin/python tools/captions.py "$s" || echo "[$s] captions failed (master kept)"
  echo "[$s] restitched: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$out" | cut -d. -f1)s, $(ls -lh "$out" | awk '{print $5}') -> $out (poster at ${t}s)"
done
