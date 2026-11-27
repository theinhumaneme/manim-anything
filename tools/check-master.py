"""Check a stitched master for dropped frames (a render can exit cleanly and still lose frames).

    .venv/bin/python tools/check-master.py <slug> <master.mp4> [--res 2160p60] [--poster-time T]

Checks, all from container metadata (no decoding):
  1. master video frames == sum of the scene files' frames (concat lost nothing)
  2. each scene's frames == its planned length (tools/scene_timeline.py at the master's fps), +-1 frame
  3. audio ends early only by the last scene's silent outro (+-0.25 s)
  4. with --poster-time: frame 0 matches the poster frame (first scene at T), PSNR >= 35 dB
Exit 1 if any check fails.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("scene_timeline", ROOT / "tools" / "scene_timeline.py")
tl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tl)


def streams(path: Path) -> dict:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                          "stream=codec_type,nb_frames,r_frame_rate,duration", "-of", "json", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return {s["codec_type"]: s for s in json.loads(out)["streams"]}


def fps_of(s: dict) -> float:
    n, d = s["r_frame_rate"].split("/")
    return float(n) / float(d)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug")
    ap.add_argument("master", type=Path)
    ap.add_argument("--res", default="2160p60")
    ap.add_argument("--poster-time", type=float)
    a = ap.parse_args()

    fails: list[str] = []
    scenes = tl.scene_names(a.slug)
    m = streams(a.master)
    fps = fps_of(m["video"])
    total = 0
    for s in scenes:
        f = ROOT / "media" / a.slug / "videos" / "video" / a.res / f"{s}.mp4"
        n = int(streams(f)["video"]["nb_frames"])
        total += n
        planned = round(tl.load(a.slug, s, fps)["duration"] * fps)
        if abs(n - planned) > 1:
            fails.append(f"{s}: {n} frames, planned {planned} ({(n - planned) / fps:+.2f}s): "
                         f"dropped frames or a render older than the sources")
    got = int(m["video"]["nb_frames"])
    if got != total:
        fails.append(f"master has {got} frames, scenes add up to {total} ({got - total:+d})")
    if "audio" in m:
        # Interior silences are filled (aresample=async=1) but the last scene's silent outro is not,
        # so the audio may end early by exactly that tail (approved: plays fine on iPhone).
        last = streams(ROOT / "media" / a.slug / "videos" / "video" / a.res / f"{scenes[-1]}.mp4")
        tail = float(last["video"]["duration"]) - float(last["audio"]["duration"]) if "audio" in last else 0.0
        dv, da = float(m["video"]["duration"]), float(m["audio"]["duration"])
        if abs((dv - da) - tail) > 0.25:
            fails.append(f"audio {da:.2f}s vs video {dv:.2f}s: ends {dv - da:.2f}s early, "
                         f"expected only the last scene's silent tail ({tail:.2f}s)")
    else:
        fails.append("master has no audio stream")
    if a.poster_time is not None:
        first = ROOT / "media" / a.slug / "videos" / "video" / a.res / f"{scenes[0]}.mp4"
        r = subprocess.run(["ffmpeg", "-v", "info", "-i", str(a.master), "-ss", str(a.poster_time), "-i", str(first),
                            "-filter_complex", "[0:v]trim=end_frame=1[a];[1:v]trim=end_frame=1[b];[a][b]psnr",
                            "-f", "null", "-"], capture_output=True, text=True)
        mm = re.search(r"average:(\S+)", r.stderr)
        psnr = float("inf") if mm and mm.group(1) == "inf" else float(mm.group(1)) if mm else 0.0
        if psnr < 35:
            fails.append(f"frame 0 does not match the poster frame (PSNR {psnr:.1f} dB)")

    print(f"{a.master.name}: {got} frames @ {fps:g} fps = {got / fps:.2f}s across {len(scenes)} scenes")
    for f in fails:
        print(f"  FAIL {f}")
    print("  OK: no dropped frames" if not fails else f"  {len(fails)} problem(s)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
