"""Contact sheets of the frames where transitions go wrong.

Evenly spaced contact sheets (`fps=1/N`) miss collisions that last a frame or two. This tool takes
the exact play() windows from tools/scene_timeline.py and grabs, for every play that brings
something in or takes something out:

    the entry start (first frame after t0), the midpoint, and the exit end (last frame before t1)

so a crossfade's double exposure, an exit that hasn't cleared before the next entry, or a label
sliding through another one shows up in a still.

    .venv/bin/python tools/transition-stills.py <slug> [Scene ...] [--res 480p15] [--all] [--force]

  --all     every play, not only the ones with entering/exiting/transforming animations
  --force   use the render even if its length doesn't match the timeline (stale render)

Reads media/<slug>/videos/video/<res>/<Scene>.mp4 (render at 480p first: `./render.sh l` or
`manim -ql`); writes dev/qa/<slug>/stills/<Scene>_NN.png (5x4 tiles, each labelled with time,
play number, animations and narration key). Needs ffmpeg; labels are drawn with PIL.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("scene_timeline", ROOT / "tools" / "scene_timeline.py")
tl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tl)

COLS, ROWS, TILE_W, LABEL_H = 5, 4, 427, 34
MOVERS = ("Transform", "Replacement", "Morph", "Move", "Shift", "Rotat", "Swap", "Cycle", "_Method")


def probe(video: Path) -> tuple[float, float]:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=r_frame_rate:format=duration", "-of", "json", str(video)],
                         capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    num, den = j["streams"][0]["r_frame_rate"].split("/")
    return float(j["format"]["duration"]), float(num) / float(den)


def wanted(plays: list[dict], fps: float, everything: bool, nframes: int) -> dict[int, str]:
    """frame number -> label"""
    picks: dict[int, str] = {}
    for p in plays:
        if p["kind"] != "play":
            continue
        moving = any(n.startswith(MOVERS) for n in p["anims"])
        if not (everything or p["exits"] or p["enters"] or moving):
            continue
        f0, f1 = round(p["t0"] * fps), round(p["t1"] * fps)
        if f1 - f0 < 1:
            continue
        anims = "+".join(dict.fromkeys(p["anims"]))[:38]
        for tag, f in (("in", f0 + 1), ("mid", (f0 + f1) // 2), ("out", f1 - 1)):
            f = min(max(f, 0), nframes - 1)
            picks.setdefault(f, f"{f / fps:.2f}s  #{p['i']} {tag}  {p['key'] or ''}  {anims}")
    return dict(sorted(picks.items()))


def extract(video: Path, frames: list[int], tmp: Path) -> list[Path]:
    paths: list[Path] = []
    for i in range(0, len(frames), 40):  # ffmpeg rejects long select expressions (~120 terms fail)
        chunk = frames[i:i + 40]
        expr = "+".join(f"eq(n\\,{f})" for f in chunk)
        pat = tmp / f"c{i:05d}_%04d.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vf",
                        f"select='{expr}',scale={TILE_W}:-2", "-fps_mode", "passthrough", str(pat)],
                       check=True)
        got = sorted(tmp.glob(f"c{i:05d}_*.png"))
        if len(got) != len(chunk):
            raise RuntimeError(f"asked ffmpeg for {len(chunk)} frames, got {len(got)}")
        paths += got
    return paths


def sheets(scene: str, items: list[tuple[Path, str]], outdir: Path) -> list[Path]:
    try:
        font = ImageFont.truetype(str(ROOT / "fonts" / "OpenSans-Regular.ttf"), 12)
    except OSError:
        font = ImageFont.load_default()
    th = Image.open(items[0][0]).height
    per = COLS * ROWS
    written = []
    for n, start in enumerate(range(0, len(items), per), 1):
        batch = items[start:start + per]
        rows = (len(batch) + COLS - 1) // COLS
        sheet = Image.new("RGB", (COLS * TILE_W, rows * (th + LABEL_H)), (40, 40, 44))
        draw = ImageDraw.Draw(sheet)
        for k, (png, label) in enumerate(batch):
            x, y = (k % COLS) * TILE_W, (k // COLS) * (th + LABEL_H)
            sheet.paste(Image.open(png), (x, y))
            lines = textwrap.wrap(label, 62)[:2] or [""]
            draw.text((x + 4, y + th + 2), lines[0], fill=(232, 190, 114), font=font)
            if len(lines) > 1:
                draw.text((x + 4, y + th + 17), lines[1], fill=(157, 154, 148), font=font)
        out = outdir / f"{scene}_{n:02d}.png"
        sheet.save(out)
        written.append(out)
    return written


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug")
    ap.add_argument("scenes", nargs="*")
    ap.add_argument("--res", default="480p15")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()

    outdir = ROOT / "dev" / "qa" / a.slug / "stills"
    outdir.mkdir(parents=True, exist_ok=True)
    status = 0
    for s in a.scenes or tl.scene_names(a.slug):
        video = ROOT / "media" / a.slug / "videos" / "video" / a.res / f"{s}.mp4"
        if not video.exists():
            print(f"{s}: no render at {video.relative_to(ROOT)}")
            status = 1
            continue
        dur, fps = probe(video)
        d = tl.load(a.slug, s, fps)
        drift = dur - d["duration"]
        if abs(drift) > 1.5 / fps and not a.force:
            print(f"{s}: render is {dur:.2f}s but the timeline says {d['duration']:.2f}s "
                  f"({drift:+.2f}s): stale render, re-render it (or --force)")
            status = 1
            continue
        picks = wanted(d["plays"], fps, a.all, int(dur * fps))
        if not picks:
            print(f"{s}: no transitions to sample")
            continue
        for old in outdir.glob(f"{s}_*.png"):
            old.unlink()
        with tempfile.TemporaryDirectory() as tmp:
            pngs = extract(video, list(picks), Path(tmp))
            written = sheets(s, list(zip(pngs, picks.values())), outdir)
        print(f"{s}: {len(picks)} stills from {sum(p['kind'] == 'play' for p in d['plays'])} plays "
              f"-> {len(written)} sheet(s) in {outdir.relative_to(ROOT)}/")
    return status


if __name__ == "__main__":
    sys.exit(main())
