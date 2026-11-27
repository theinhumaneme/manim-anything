"""Record a lesson scene's timeline without rendering a single frame.

Runs the scene in Manim's skip-animations mode (every play() jumps to its end state) and advances
the clock the way a real render at <fps> does: an animated play lasts ceil(run_time x fps) frames, a
frozen wait floor(duration x fps). That rounding feeds back into wait_until(), so timings differ per
frame rate (480p15 / 720p30 / 2160p60); pass the fps of the render you compare against. Logs:

  plays: one entry per play()/wait(): t0, t1, the animation classes, which ones exit (remover)
         or enter (introducer), and the narration key it ran under
  texts: every prose Text/MarkupText that was on screen (code-font text excluded), with the
         time it was fully shown (end of the play that brought it in) and the time it started
         to leave (start of the play that removed or hid it)
  overlaps: pairs of settled texts whose boxes intersect (prose/labels against each other and
         against code), with the span they stay overlapped; see tools/check-overlaps.py

Output: dev/qa/<slug>/<Scene>.<fps>fps.timeline.json. Used by tools/transition-stills.py and
tools/check-readability.py; a cached JSON is reused while it is newer than the lesson sources.

    .venv/bin/python tools/scene_timeline.py <slug> [Scene ...] [--fps 60]   (default: every scene in SCENES)

Needs no change to components.py: it wraps Scene.play, CairoRenderer.play and VoiceScene.voice
at runtime.
"""
from __future__ import annotations

import json
import os
import re
import runpy
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def out_path(slug: str, scene: str, fps: float = 60) -> Path:
    return ROOT / "dev" / "qa" / slug / f"{scene}.{fps:g}fps.timeline.json"


def sources_mtime(slug: str) -> float:
    d = ROOT / "projects" / slug
    files = [d / "video.py", d / "narration.py", d / "cues.json", d / "audio" / "manifest.json",
             ROOT / "components.py"]
    return max((f.stat().st_mtime for f in files if f.exists()), default=0)


def scene_names(slug: str) -> list[str]:
    os.environ["PROJECT"] = slug
    sys.path.insert(0, str(ROOT))
    return list(runpy.run_path(str(ROOT / "projects" / slug / "video.py"))["SCENES"])


def text_of(m) -> str:
    """Manim strips spaces from Text.text; original_text keeps them."""
    return str(getattr(m, "original_text", None) or getattr(m, "text", ""))


def words_of(s: str) -> int:
    s = re.sub(r"<[^>]+>", " ", s)  # MarkupText tags
    return len([w for w in s.split() if re.search(r"\w", w)])


def record(slug: str, scene_name: str, fps: float = 60, cls=None) -> dict:
    os.environ["PROJECT"] = slug
    sys.path.insert(0, str(ROOT))
    import numpy as np
    from manim import MarkupText, Scene, Text, tempconfig  # noqa: E402
    from manim.renderer.cairo_renderer import CairoRenderer

    if cls is None:  # (tests pass a scene class directly)
        cls = runpy.run_path(str(ROOT / "projects" / slug / "video.py"))[scene_name]
    import components  # same module object video.py imported

    plays: list[dict] = []
    texts: list[dict] = []
    open_texts: dict[int, dict] = {}  # id(mobject) -> text record still on screen
    state = {"key": None}

    def visible_texts(scene) -> dict[int, object]:
        out = {}
        for top in scene.mobjects:
            for m in top.get_family():
                if not isinstance(m, (Text, MarkupText)):
                    continue
                if "mono" in str(getattr(m, "font", "")).lower():
                    continue  # code: read differently, judged by the code beats
                op = max((s.get_fill_opacity() for s in m.submobjects), default=0.0)
                if op > 0.05 and words_of(text_of(m)) > 0:
                    out[id(m)] = m
        return out

    overlaps: list[dict] = []
    open_ov: dict[tuple, dict] = {}
    SHRINK = 0.03  # scene units: glyph boxes that merely touch are not a collision

    def boxes(scene) -> list[tuple]:
        out = []
        for top in scene.mobjects:
            for m in top.get_family():
                if not isinstance(m, (Text, MarkupText)) or not m.submobjects:
                    continue
                if max((s.get_fill_opacity() for s in m.submobjects), default=0.0) <= 0.05:
                    continue
                code = "mono" in str(getattr(m, "font", "")).lower()
                (x0, y0, _), (x1, y1, _) = m.get_corner([-1, -1, 0]), m.get_corner([1, 1, 0])
                out.append((id(m), m, code, (x0 + SHRINK, y0 + SHRINK, x1 - SHRINK, y1 - SHRINK)))
        return out

    def collide(scene, t_settled: float, t_left: float) -> None:
        bx = boxes(scene)
        now = set()
        for i in range(len(bx)):
            ia, ma, ca, (ax0, ay0, ax1, ay1) = bx[i]
            for j in range(i + 1, len(bx)):
                ib, mb, cb, (bx0, by0, bx1, by1) = bx[j]
                if ca and cb:
                    continue  # code tokens sit flush against each other
                w, h = min(ax1, bx1) - max(ax0, bx0), min(ay1, by1) - max(ay0, by0)
                if w <= 0 or h <= 0:
                    continue
                k = (min(ia, ib), max(ia, ib))
                now.add(k)
                if k not in open_ov:
                    small = min((ax1 - ax0) * (ay1 - ay0), (bx1 - bx0) * (by1 - by0)) or 1e-9
                    open_ov[k] = {"a": text_of(ma), "b": text_of(mb), "a_code": ca, "b_code": cb,
                                  "start": round(t_settled, 4), "key": state["key"],
                                  "frac": round(min(1.0, w * h / small), 3),
                                  "box_a": [round(v, 2) for v in (ax0, ay0, ax1, ay1)],
                                  "box_b": [round(v, 2) for v in (bx0, by0, bx1, by1)]}
        for k in [k for k in open_ov if k not in now]:
            rec = open_ov.pop(k)
            rec["end"] = round(t_left, 4)
            overlaps.append(rec)

    orig_play = Scene.play

    def play(self, *args, **kwargs):
        t0 = self.renderer.time
        before = visible_texts(self)
        for i, m in before.items():  # added with self.add() since the last play
            if i not in open_texts:
                open_texts[i] = {"text": text_of(m), "words": words_of(text_of(m)), "start": t0,
                                 "key": state["key"], "via": "add"}
        orig_play(self, *args, **kwargs)
        t1 = self.renderer.time
        anims = self.animations or []
        names = [type(a).__name__ for a in anims]
        plays.append({
            "i": len(plays), "t0": round(t0, 4), "t1": round(t1, 4),
            "kind": "wait" if names == ["Wait"] else "play",
            "anims": names,
            "exits": sum(bool(getattr(a, "remover", False)) for a in anims),
            "enters": sum(bool(getattr(a, "introducer", False)) for a in anims),
            "key": state["key"],
        })
        collide(self, t1, t0)
        after = visible_texts(self)
        for i, rec in list(open_texts.items()):
            if i not in after:
                rec["end"] = round(t0, 4)
                texts.append(open_texts.pop(i))
        for i, m in after.items():
            if i not in open_texts:
                open_texts[i] = {"text": text_of(m), "words": words_of(text_of(m)), "start": round(t1, 4),
                                 "key": state["key"], "via": names[0] if names else "?"}

    orig_voice = components.VoiceScene.voice

    @contextmanager
    def voice(self, key, *a, **kw):
        prev, state["key"] = state["key"], key
        try:
            with orig_voice(self, key, *a, **kw) as tr:
                yield tr
        finally:
            state["key"] = prev

    orig_rplay = CairoRenderer.play

    def rplay(self, scene, *args, **kwargs):
        t0 = self.time
        orig_rplay(self, scene, *args, **kwargs)  # skip mode: time += exact duration
        dt = 1 / fps
        if scene.is_current_animation_frozen_frame():
            n = int(scene.duration / dt)  # freeze_current_frame
        else:
            n = len(np.arange(0, scene.duration, dt))  # one frame per time step
        self.time = t0 + n * dt

    Scene.play = play
    CairoRenderer.play = rplay
    components.VoiceScene.voice = voice
    with tempfile.TemporaryDirectory() as tmp, tempconfig({
        "quality": "low_quality", "media_dir": tmp, "disable_caching": True,
        "write_to_movie": False, "save_last_frame": False, "dry_run": True, "verbosity": "ERROR",
        "progress_bar": "none", "frame_rate": fps,
    }):
        scene = cls(skip_animations=True)
        scene.render()
        end = scene.renderer.time
    Scene.play = orig_play
    CairoRenderer.play = orig_rplay
    components.VoiceScene.voice = orig_voice

    for rec in open_texts.values():  # still on screen when the scene cuts
        rec["end"] = round(end, 4)
        rec["cut"] = True
        texts.append(rec)
    texts.sort(key=lambda r: (r["start"], r["end"]))
    for rec in open_ov.values():
        rec["end"] = round(end, 4)
        overlaps.append(rec)
    overlaps.sort(key=lambda r: r["start"])
    return {"slug": slug, "scene": scene_name, "fps": fps, "duration": round(end, 4),
            "plays": plays, "texts": texts, "overlaps": overlaps}


def load(slug: str, scene: str, fps: float = 60, fresh: bool = False) -> dict:
    """Cached timeline, re-recorded when older than the lesson sources."""
    p = out_path(slug, scene, fps)
    if not fresh and p.exists() and p.stat().st_mtime > max(sources_mtime(slug), Path(__file__).stat().st_mtime):
        return json.loads(p.read_text())
    data = record(slug, scene, fps)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=1))
    return data


def main(argv: list[str]) -> None:
    fps = 60.0
    if "--fps" in argv:
        i = argv.index("--fps")
        fps = float(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    if not argv:
        raise SystemExit(__doc__)
    slug, scenes = argv[0], argv[1:] or scene_names(argv[0])
    for s in scenes:
        d = load(slug, s, fps, fresh=True)
        print(f"{s}: {d['duration']:.2f}s, {len(d['plays'])} plays, {len(d['texts'])} text spans "
              f"-> {out_path(slug, s, fps).relative_to(ROOT)}")


if __name__ == "__main__":
    main(sys.argv[1:])
