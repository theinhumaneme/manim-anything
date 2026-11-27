#!/usr/bin/env bash
# Run a command while holding a named machine-wide lock, so parallel project jobs take turns on
# scarce resources. Usage: tools/with-lock.sh <name> <command...>
#   gpu      : TTS/ASR (narration generation + verification) and any ./render.sh run
#   diagrams : rendering article diagrams, if your article step writes to a shared folder
#   export   : final 4K exports (CPU-saturating)
# The lock is an atomic mkdir in /tmp; a stale lock (holder PID gone) is broken automatically.
set -euo pipefail
name=$1; shift
dir="/tmp/manim-anything-lock-$name"
while ! mkdir "$dir" 2>/dev/null; do
  holder=$(cat "$dir/pid" 2>/dev/null || true)
  if [ -n "$holder" ] && ! kill -0 "$holder" 2>/dev/null; then rm -rf "$dir"; continue; fi
  echo "[with-lock] waiting for '$name' (held by pid ${holder:-?}: $(cat "$dir/what" 2>/dev/null || true))" >&2
  sleep 15
done
echo $$ > "$dir/pid"; echo "$*" > "$dir/what"
trap 'rm -rf "$dir"' EXIT
"$@"
