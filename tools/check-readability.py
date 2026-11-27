"""Flag prose that leaves the screen before a viewer can read it.

Rule (from the /brag creative laws): a line the viewer is meant to read stays fully visible for
about 0.3 s per word, at least 0.8 s, counted from the moment the whole line is on screen
(end of the play that brought it in) to the moment it starts to leave.

Texts that appear and leave together are judged as one block (a caption split over three lines
needs the reading time of all three). Code-font text is ignored, and so are blocks of only numbers (node keys,
counters) unless --include-numbers. Timings come from
tools/scene_timeline.py (no rendering).

    .venv/bin/python tools/check-readability.py <slug> [Scene ...] [--per-word 0.3] [--min 0.8] [--fps 60] [--strict]

--strict exits 1 when anything is flagged (for scripts). Texture text that is not meant to be read
can be ignored; the report shows the narration key so the fix is easy to find.
"""
from __future__ import annotations

import argparse
import re
import importlib.util
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("scene_timeline", ROOT / "tools" / "scene_timeline.py")
tl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tl)


def blocks(texts: list[dict]) -> list[dict]:
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for t in texts:
        groups[(round(t["start"], 2), round(t["end"], 2))].append(t)
    out = []
    for (start, end), ts in sorted(groups.items()):
        out.append({"start": start, "end": end, "words": sum(t["words"] for t in ts),
                    "text": " / ".join(t["text"].replace("\n", " ") for t in ts),
                    "key": ts[0].get("key"), "cut": any(t.get("cut") for t in ts)})
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug")
    ap.add_argument("scenes", nargs="*")
    ap.add_argument("--per-word", type=float, default=0.3)
    ap.add_argument("--min", type=float, default=0.8)
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--fps", type=float, default=60, help="frame rate of the export judged (default 60, the 4K master)")
    ap.add_argument("--include-numbers", action="store_true",
                    help="also judge blocks made only of numbers (node keys, counters); skipped by default")
    a = ap.parse_args()

    scenes = a.scenes or tl.scene_names(a.slug)
    flagged = 0
    for s in scenes:
        d = tl.load(a.slug, s, a.fps)
        bad = []
        for b in blocks(d["texts"]):
            if not a.include_numbers and not re.search(r"[^\W\d_]", b["text"]):
                continue  # only digits/punctuation: diagram values and counters, not prose
            need = max(a.min, a.per_word * b["words"])
            shown = b["end"] - b["start"]
            if shown + 1.5 / a.fps < need:  # Manim floors waits to whole frames: allow one
                bad.append((b, shown, need))
        if bad:
            print(f"\n{s}  ({len(bad)} flagged)")
            for b, shown, need in bad:
                txt = b["text"] if len(b["text"]) <= 70 else b["text"][:67] + "..."
                tag = "  [scene cuts]" if b["cut"] else ""
                print(f"  {b['start']:7.2f}s  shown {max(shown, 0):5.2f}s < {need:5.2f}s needed "
                      f"({b['words']} words)  key={b['key']}{tag}\n           \"{txt}\"")
        flagged += len(bad)
    print(f"\n{flagged} text block(s) flagged across {len(scenes)} scene(s) "
          f"(rule: {a.per_word}s/word, min {a.min}s)")
    return 1 if (a.strict and flagged) else 0


if __name__ == "__main__":
    sys.exit(main())
