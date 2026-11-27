#!/usr/bin/env python3
"""Writing engine: check and build a project script (projects/<slug>/script.md).

    python3 tools/script.py check <slug>     # quality gate only (no files written)
    python3 tools/script.py build <slug>     # quality gate, then write narration.py + cues.json

script.md is the hand-off from writing to video (format: .agents/skills/writing-engine/SKILL.md):

    ---                                     front matter (simple "key: value" lines)
    slug: red-black-tree
    title: Red-Black Trees
    target_minutes: 22
    speaker: aiden
    language: English
    instruct: A friendly, clear tech educator …
    numbers: {"10": "ten"}                  optional JSON: spoken forms for the ASR check
    ---
    ## S4Rules · The rules                  a scene (video.py class name · title)
    L: L4                                   outline sections it delivers
    ### s4_b                                one narration clip (key)
    > Some stops on the road are toll booths. We paint those black.
    - @start: legend "toll booth = black" rises in
    - @"black": every black node is painted
    - @"toll booths"#1: …                   a cue is a spoken word/phrase (#n = nth occurrence) or @start / @end
    on-screen: toll booth = black           text shown on screen (readability budget)

build writes projects/<slug>/narration.py (generated; edit script.md, not narration.py) and
projects/<slug>/cues.json ({key: [{"cue", "nth", "beat"}], "_scenes": {Scene: [keys]}}), which
components.VoiceScene.beat(v, i) reads so visuals land on the cue words.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WPS = 2.57          # Aiden: words per second
VIDEO_FACTOR = 1.08  # video runs ~8 % longer than the narration (pauses, transitions)
CLIP_PAD = 0.45      # VoiceScene pad after each clip

BANNED = [r"rapidly evolving", r"game[- ]changer", r"cutting[- ]edge", r"revolutionary", r"here'?s why (this|it) matters",
          r"let'?s dive", r"dive (deep|into)", r"in today'?s world", r"unlock", r"supercharge", r"seamless(ly)?",
          r"\bleverag(e|es|ing) (our|your|the|this|these|its|existing)\b", r"delve", r"tapestry", r"it'?s worth noting", r"in conclusion", r"smash that",
          r"don'?t forget to (like|subscribe)", r"what do you think\?$"]
FILLER = [r"\bjust\b", r"\bsimply\b", r"\bbasically\b", r"\bactually\b", r"\breally\b", r"\bvery\b"]
TENS = "twenty thirty forty fifty sixty seventy eighty ninety".split()
UNITS = "one two three four five six seven eight nine".split()


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def tokens(text):
    return [t for t in (norm(w) for w in text.split()) if t]


def parse(path: Path):
    text = path.read_text()
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        raise SystemExit(f"{path}: missing front matter")
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.lstrip().startswith("#"):
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    scenes, clips, cur_scene, cur = [], {}, None, None
    first = text[:m.end()].count("\n") + 1          # report real line numbers in script.md
    for n, line in enumerate(text[m.end():].splitlines(), start=first):
        if line.startswith("## "):
            name = line[3:].split("·")[0].strip()
            cur_scene = {"name": name, "title": line[3:].split("·", 1)[-1].strip(), "L": "", "keys": [], "line": n}
            scenes.append(cur_scene)
            cur = None
        elif line.startswith("L:") and cur_scene is not None:
            cur_scene["L"] = line[2:].strip()
        elif line.startswith("### "):
            key = line[4:].strip()
            cur = {"key": key, "text": "", "beats": [], "onscreen": [], "line": n, "scene": cur_scene["name"] if cur_scene else None}
            if key in clips:
                cur["dup"] = True
            clips[key] = cur
            if cur_scene is not None:
                cur_scene["keys"].append(key)
        elif line.startswith(">") and cur is not None:
            cur["text"] = (cur["text"] + " " + line[1:].strip()).strip()
        elif line.lstrip().startswith("- @") and cur is not None:
            bm = re.match(r'\s*- @(start|end|"([^"]+)"(?:#(\d+))?)\s*:\s*(.*)', line)
            if not bm:
                cur["beats"].append({"bad": line.strip()})
            else:
                cue = bm.group(1) if bm.group(1) in ("start", "end") else bm.group(2)
                cur["beats"].append({"cue": cue, "nth": int(bm.group(3) or 1), "beat": bm.group(4).strip(), "line": n})
        elif line.lower().startswith("on-screen:") and cur is not None:
            cur["onscreen"].append(line.split(":", 1)[1].strip())
    return meta, scenes, clips


def check(slug):
    lesson = ROOT / "projects" / slug
    meta, scenes, clips = parse(lesson / "script.md")
    errors, warns = [], []
    for f in ("slug", "title", "target_minutes", "speaker", "language", "instruct"):
        if not meta.get(f):
            errors.append(f"front matter: missing {f}")
    numbers = json.loads(meta.get("numbers") or "{}")
    if not scenes:
        errors.append("no scenes (## SceneName · title)")
    for sc in scenes:
        if not sc["keys"]:
            errors.append(f"scene {sc['name']}: no clips")
        if not sc["L"]:
            warns.append(f"scene {sc['name']}: no 'L:' line (which outline sections does it deliver?)")
    for k, c in clips.items():
        where = f"{k} (script.md:{c['line']})"
        t = c["text"]
        if c.get("dup"):
            errors.append(f"{where}: duplicate key")
        if not t:
            errors.append(f"{where}: no narration (> line)")
            continue
        toks = tokens(t)
        for b in c["beats"]:
            if "bad" in b:
                errors.append(f"{where}: unreadable beat line: {b['bad']}")
                continue
            if b["cue"] in ("start", "end"):
                continue
            target = tokens(b["cue"])
            hits = [i for i in range(len(toks) - len(target) + 1) if toks[i:i + len(target)] == target]
            if len(hits) < b["nth"]:
                errors.append(f"{where}: cue \"{b['cue']}\"#{b['nth']} is not spoken in this line")
        cue_pos = []
        for b in c["beats"]:
            if "cue" in b and b["cue"] not in ("start", "end"):
                target = tokens(b["cue"])
                hits = [i for i in range(len(toks) - len(target) + 1) if toks[i:i + len(target)] == target]
                if len(hits) >= b["nth"]:
                    cue_pos.append(hits[b["nth"] - 1])
        if cue_pos != sorted(cue_pos):
            errors.append(f"{where}: beats are not in spoken order")
        if not c["beats"]:
            warns.append(f"{where}: no visual beats (what does the viewer see?)")
        for p in BANNED:
            if re.search(p, t, re.I):
                errors.append(f"{where}: banned phrase /{p}/")
        if re.search(r"[0-9]", t):
            bad = [w for w in re.findall(r"\b\d[\d,.]*\b", t) if w not in numbers]
            if bad:
                errors.append(f"{where}: digits in narration {bad}: write numbers as words (or add NUMBERS)")
        if re.search(r"[+#/=%&*@<>{}\[\]|\\^~`$]", t):
            errors.append(f"{where}: symbol in narration (spoken lines are read aloud; write it in words)")
        low = t.lower()
        for tens in TENS:
            for u in UNITS:
                if re.search(rf"\b{tens}[ -]{u}\b", low):
                    warns.append(f"{where}: two-word number '{tens} {u}': ASR may write digits; prefer single-word numbers")
        for sent in re.split(r"(?<=[.!?])\s+", t):
            if len(sent.split()) > 28:
                warns.append(f"{where}: long sentence ({len(sent.split())} words); write for the ear")
        if len(t.split()) > 48:
            warns.append(f"{where}: long clip ({len(t.split())} words); split it (TTS drifts on long takes)")
        fill = sum(len(re.findall(p, t, re.I)) for p in FILLER)
        if fill >= 2:
            warns.append(f"{where}: {fill} filler words (just/simply/really…): use proof, not padding")
        for s in c["onscreen"]:
            if len(s.split()) > 14:
                warns.append(f"{where}: on-screen text '{s[:30]}…' is {len(s.split())} words; keep labels short")
    words = sum(len(c["text"].split()) for c in clips.values())
    est = (words / WPS + CLIP_PAD * len(clips)) * VIDEO_FACTOR / 60
    tgt = float(meta.get("target_minutes") or 0)
    if tgt and not (0.85 * tgt <= est <= 1.15 * tgt):
        warns.append(f"length: about {est:.1f} min estimated vs target {tgt:g} min (±15 %)")
    research = lesson / "research.md"
    if research.exists():
        for n, line in enumerate(research.read_text().splitlines(), start=1):
            if line.startswith("|") and not re.match(r"\|\s*-", line) and "Claim" not in line:
                cells = [c.strip() for c in line.strip("|").split("|")]
                if len(cells) >= 2 and not cells[-1]:
                    errors.append(f"research.md:{n}: claim without a source: {cells[0][:60]}")
    else:
        warns.append("research.md missing: factual claims are unchecked")
    return meta, scenes, clips, errors, warns, words, est


def build(slug):
    meta, scenes, clips, errors, warns, words, est = check(slug)
    report(slug, scenes, clips, errors, warns, words, est)
    if errors:
        raise SystemExit("build refused: fix the errors above")
    lesson = ROOT / "projects" / slug
    numbers = json.loads(meta.get("numbers") or "{}")
    lines = ['"""GENERATED by tools/script.py from script.md: edit script.md, then run', f'`python3 tools/script.py build {slug}`."""', "",
             f"SPEAKER = {meta['speaker']!r}", f"LANGUAGE = {meta['language']!r}", f"INSTRUCT = {meta['instruct']!r}",
             f"NUMBERS = {numbers!r}", "", "NARRATION = {"]
    for sc in scenes:
        lines.append(f"    # ── {sc['name']}: {sc['title']} ({sc['L']})")
        for k in sc["keys"]:
            lines.append(f"    {k!r}: {clips[k]['text']!r},")
    lines.append("}")
    (lesson / "narration.py").write_text("\n".join(lines) + "\n")
    cues = {k: [{"cue": b["cue"], "nth": b["nth"], "beat": b["beat"]} for b in c["beats"] if "cue" in b] for k, c in clips.items()}
    cues["_scenes"] = {sc["name"]: sc["keys"] for sc in scenes}
    (lesson / "cues.json").write_text(json.dumps(cues, indent=1) + "\n")
    print(f"wrote projects/{slug}/narration.py ({len(clips)} clips) and cues.json")


def report(slug, scenes, clips, errors, warns, words, est):
    print(f"{slug}: {len(scenes)} scenes, {len(clips)} clips, {words} words, about {est:.1f} min of video")
    for sc in scenes:
        w = sum(len(clips[k]["text"].split()) for k in sc["keys"])
        print(f"  {sc['name']:22s} {len(sc['keys']):3d} clips {w:5d} words  ~{(w / WPS + CLIP_PAD * len(sc['keys'])) * VIDEO_FACTOR:5.0f}s  {sc['L']}")
    for e in errors:
        print("ERROR", e)
    for w in warns:
        print("warn ", w)
    print(f"{len(errors)} errors, {len(warns)} warnings")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("check", "build"):
        raise SystemExit(__doc__)
    if sys.argv[1] == "check":
        r = check(sys.argv[2])
        report(sys.argv[2], *r[1:])
        sys.exit(1 if r[3] else 0)
    build(sys.argv[2])
