#!/usr/bin/env bash
# One-time setup for manim-anything. Safe to re-run: every step skips what is already there.
#
#   tools/setup.sh            check system tools, create the 3 venvs, install the pinned packages
#   tools/setup.sh --skills   also install the third-party agent skills listed in skills-lock.json (needs Node/npx)
#   tools/setup.sh --check    only report what is missing; change nothing
#
# Why three venvs: Manim, Qwen3-TTS and Qwen3-ASR pin conflicting versions of transformers/torch, so each runs in
# its own environment (.venv, .venv-tts, .venv-asr). project.py is standard-library only so all three can import it.
# The Qwen models are not downloaded here; see AGENTS.md ("Models") for which ones the voice step uses.
set -uo pipefail
cd "$(dirname "$0")/.."

CHECK_ONLY=0; SKILLS=0
for a in "$@"; do
  case "$a" in
    --check) CHECK_ONLY=1 ;;
    --skills) SKILLS=1 ;;
    -h|--help) sed -n 2,9p "$0"; exit 0 ;;
    *) echo "unknown option: $a"; exit 2 ;;
  esac
done

PY="${MA_PYTHON:-3.12}"
missing=0
say() { printf '\n== %s\n' "$*"; }
have() { command -v "$1" >/dev/null 2>&1; }

say "System tools"
for t in uv ffmpeg ffprobe latex dvisvgm; do
  if have "$t"; then echo "  ok      $t"; else echo "  MISSING $t"; missing=1; fi
done
have npx && echo "  ok      npx (for --skills)" || echo "  absent  npx (only needed for --skills)"
have sox && echo "  ok      sox" || echo "  absent  sox (optional; qwen-tts prints a harmless warning without it)"
if [ "$missing" = 1 ]; then
  cat <<'EOF'
  Install the missing tools first:
    Nix:    nix develop            (flake.nix provides all of them)
    macOS:  brew install uv ffmpeg && brew install --cask mactex-no-gui   (TeX: dvisvgm + latex, or BasicTeX + tlmgr)
    Debian: apt install ffmpeg texlive-latex-extra texlive-fonts-extra dvisvgm libcairo2-dev libpango1.0-dev
            and https://docs.astral.sh/uv/ for uv
EOF
  [ "$CHECK_ONLY" = 1 ] || exit 1
fi

say "Python environments"
for spec in "manim .venv" "tts .venv-tts" "asr .venv-asr"; do
  req=${spec%% *}; dir=${spec#* }
  if [ -x "$dir/bin/python" ]; then
    echo "  ok      $dir ($("$dir/bin/python" -V 2>&1))"
    [ "$CHECK_ONLY" = 1 ] && continue
  else
    echo "  create  $dir (Python $PY)"
    [ "$CHECK_ONLY" = 1 ] && continue
    uv venv --python "$PY" "$dir" || { echo "  failed to create $dir"; exit 1; }
  fi
  uv pip install --quiet --python "$dir/bin/python" -r "requirements/$req.txt" \
    && echo "  synced  $dir <- requirements/$req.txt" \
    || { echo "  failed to install requirements/$req.txt into $dir"; exit 1; }
done

if [ "$SKILLS" = 1 ]; then
  say "Agent skills (skills-lock.json)"
  if have npx; then
    if [ "$CHECK_ONLY" = 1 ]; then npx --yes skills list; else npx --yes skills experimental_install; fi
  else
    echo "  npx not found: install Node.js (or use nix develop), then run: npx skills experimental_install"
  fi
fi

say "Done"
echo "  Next: read README.md, then try an example:"
echo "    python3 tools/script.py build memento-pattern"
echo "    PROJECT=memento-pattern tools/with-lock.sh gpu ./render.sh l"
