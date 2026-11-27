"""Flag text that sits on top of other text (margin notes over notes, labels over code, ...).

After every play() the scene is settled; tools/scene_timeline.py records the box of every visible
Text/MarkupText and every pair that intersects (code tokens against each other are skipped, they
sit flush). No rendering needed. A pair is reported when it stays overlapped for at least
--min-hold seconds (default 0.3 s: shorter ones are passing through during a move).

    .venv/bin/python tools/check-overlaps.py <slug> [Scene ...] [--min-hold 0.3] [--fps 60] [--strict]

Each line: when, how long, how much of the smaller box is covered, the two texts, narration key.
Boxes are glyph bounds shrunk by 0.03 units, so letters that merely touch are not reported.
"""
from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("scene_timeline", ROOT / "tools" / "scene_timeline.py")
tl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tl)


def short(s: str, n: int = 34) -> str:
    s = " ".join(s.split())
    return s if len(s) <= n else s[: n - 3] + "..."


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug")
    ap.add_argument("scenes", nargs="*")
    ap.add_argument("--min-hold", type=float, default=0.3)
    ap.add_argument("--fps", type=float, default=60)
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()

    scenes = a.scenes or tl.scene_names(a.slug)
    total = 0
    for s in scenes:
        d = tl.load(a.slug, s, a.fps)
        hits = [o for o in d.get("overlaps", []) if o["end"] - o["start"] >= a.min_hold]
        if not hits:
            continue
        print(f"\n{s}  ({len(hits)})")
        for o in hits:
            tag = " [code]" if o["a_code"] or o["b_code"] else ""
            print(f"  {o['start']:7.2f}s  for {o['end'] - o['start']:5.2f}s  {o['frac']:4.0%} covered  "
                  f"\"{short(o['a'])}\" x \"{short(o['b'])}\"{tag}  key={o['key']}")
        total += len(hits)
    print(f"\n{total} overlap(s) across {len(scenes)} scene(s) (held >= {a.min_hold}s)")
    return 1 if (a.strict and total) else 0


if __name__ == "__main__":
    sys.exit(main())
