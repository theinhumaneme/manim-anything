"""Resolve the active lesson: lessons/<slug>/ holds narration.py, video.py, scenes.md, audio/.

The slug comes from the LESSON environment variable (render.sh sets it). For a manual
`manim lessons/<slug>/video.py Scene` run it is inferred from the script path in argv.
Imported by generate_voiceover.py (.venv-tts), verify_voiceover.py (.venv-asr) and
components.py (.venv), so it must stay dependency-free.
"""
from __future__ import annotations

import importlib.util
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LESSONS = ROOT / "lessons"


def _slug() -> str:
    slug = os.environ.get("LESSON", "").strip()
    if not slug:
        for arg in sys.argv:
            m = re.search(r"lessons/([a-z0-9-]+)/", str(Path(arg).resolve()) + "/")
            if m and (LESSONS / m.group(1) / "narration.py").exists():
                slug = m.group(1)
                break
    if not slug:
        have = sorted(p.parent.name for p in LESSONS.glob("*/narration.py"))
        raise SystemExit(f"Set LESSON=<slug> (one of: {', '.join(have)})")
    if not (LESSONS / slug / "narration.py").exists():
        raise SystemExit(f"No lessons/{slug}/narration.py")
    return slug


SLUG = _slug()
LESSON_DIR = LESSONS / SLUG
AUDIO = LESSON_DIR / "audio"


def _load_narration():
    spec = importlib.util.spec_from_file_location(f"narration_{SLUG.replace('-', '_')}",
                                                  LESSON_DIR / "narration.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


narration = _load_narration()
NARRATION: dict[str, str] = narration.NARRATION
SPEAKER: str = narration.SPEAKER
LANGUAGE: str = narration.LANGUAGE
INSTRUCT: str = narration.INSTRUCT
NUMBERS: dict[str, str] = getattr(narration, "NUMBERS", {})  # extra spoken forms for the ASR check
