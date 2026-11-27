#!/usr/bin/env bash
# Make the poster the video's frame 0, so every player and platform shows it as the idle thumbnail.
#   tools/bake-poster.sh <first-scene.mp4> <poster-time-seconds> <out.mp4>
# Re-encodes ONLY the first scene (seconds, even at 4K) with frame 0 replaced by the frame at
# <poster-time> (same scene, full resolution). Frame count, duration and audio are unchanged (the frame is
# replaced, not added; audio is stream-copied). The result is concatenated with the other scenes by
# stream copy (by hand: list it first in a concat file like restitch.sh builds), so the encoder settings mirror manim.cfg: libx264 CRF 16, preset slow,
# tune animation, BT.709 tags, yuv420p, High profile.
set -euo pipefail
in=$1; t=$2; out=$3
fps=$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 "$in")
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
ffmpeg -v error -y -ss "$t" -i "$in" -frames:v 1 "$tmp/poster.png"
ffmpeg -v error -y -i "$in" -loop 1 -framerate "$fps" -i "$tmp/poster.png" \
  -filter_complex "[1:v]format=yuv420p[p];[0:v][p]overlay=0:0:enable='eq(n\,0)':shortest=1,format=yuv420p[v]" \
  -map "[v]" -map 0:a? -c:a copy \
  -c:v libx264 -profile:v high -crf 16 -preset slow -tune animation \
  -x264-params colorprim=bt709:transfer=bt709:colormatrix=bt709 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
  -video_track_timescale "$(ffprobe -v error -select_streams v:0 -show_entries stream=time_base -of csv=p=0 "$in" | cut -d/ -f2)" \
  "$out"
a=$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$in")
b=$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$out")
[ "$a" = "$b" ] || { echo "bake-poster: frame count changed ($a -> $b)" >&2; exit 1; }
