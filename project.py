"""Resolve the active project: projects/<slug>/ holds script.md, narration.py, video.py, scenes.md and audio/.

The slug comes from the PROJECT environment variable (render.sh sets it; LESSON is accepted as an alias).
For a manual `manim projects/<slug>/video.py Scene` run it is inferred from the script path in argv.
Imported by generate_voiceover.py (.venv-tts), verify_voiceover.py (.venv-asr) and components.py (.venv),
so it must stay dependency-free (standard library only).
"""
from __future__ import annotations

import importlib.util
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROJECTS = ROOT / "projects"


def _slug() -> str:
    slug = (os.environ.get("PROJECT") or os.environ.get("LESSON") or "").strip()
    if not slug:
        for arg in sys.argv:
            m = re.search(r"projects/([a-z0-9-]+)/", str(Path(arg).resolve()) + "/")
            if m and (PROJECTS / m.group(1) / "narration.py").exists():
                slug = m.group(1)
                break
    if not slug:
        have = sorted(p.parent.name for p in PROJECTS.glob("*/narration.py"))
        raise SystemExit(f"Set PROJECT=<slug> (one of: {', '.join(have) or 'none yet: run tools/script.py build <slug>'})")
    if not (PROJECTS / slug / "narration.py").exists():
        raise SystemExit(f"No projects/{slug}/narration.py (run: python3 tools/script.py build {slug})")
    return slug


SLUG = _slug()
PROJECT_DIR = PROJECTS / SLUG
AUDIO = PROJECT_DIR / "audio"


def _load_narration():
    spec = importlib.util.spec_from_file_location(f"narration_{SLUG.replace('-', '_')}", PROJECT_DIR / "narration.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


narration = _load_narration()
NARRATION: dict[str, str] = narration.NARRATION
SPEAKER: str = narration.SPEAKER
LANGUAGE: str = narration.LANGUAGE
INSTRUCT: str = narration.INSTRUCT
NUMBERS: dict[str, str] = getattr(narration, "NUMBERS", {})  # extra spoken forms for the ASR check
