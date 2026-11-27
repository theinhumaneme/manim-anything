#!/usr/bin/env python3
"""Generate caption files (SRT + WebVTT) for a lesson's finished video.

    .venv/bin/python tools/captions.py <slug> [slug ...]     # or --all
    .venv/bin/python tools/captions.py <slug> --video path/to/other.mp4

Inputs (nothing is re-rendered, no GPU / TTS / ASR needed):
  - text:   projects/<slug>/narration.py NARRATION (the exact script, so names are spelled right)
  - clips:  projects/<slug>/audio/<key>.wav (the picked takes)
  - video:  exports/<slug>_2160p60.mp4 (default)

Each clip is located in the video's audio track by cross-correlation (exact placement in the final
cut, whatever the scene timing was). Inside a clip, the text is split into short cues (sentences,
then at most 2 lines x 42 chars), and cue boundaries are snapped to the pauses in the clip.

Writes exports/<slug>.srt (for YouTube and most players) and exports/<slug>.vtt (for HTML5 <track>).
"""
from __future__ import annotations

import argparse
import re
import runpy
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SR = 16000            # analysis sample rate
MAX_LINE = 42         # characters per caption line
MAX_LINES = 2
MIN_SCORE = 0.8       # normalized correlation needed to accept a clip match
SEARCH_AHEAD = 120.0  # seconds after the previous clip to look for the next one
PAUSE_DB = -45.0      # below this (20 ms RMS) counts as a pause
MIN_PAUSE = 0.15      # seconds
SNAP = 0.6            # max distance (s) to move a cue boundary onto a pause


def decode(path: Path) -> np.ndarray:
    # aresample=async=1 honours timestamps, so gaps in older masters decode as silence.
    out = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-af", "aresample=async=1:first_pts=0",
         "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
        capture_output=True, check=True).stdout
    return np.frombuffer(out, np.float32).astype(np.float64)


def find(hay: np.ndarray, needle: np.ndarray, lo: int, hi: int) -> tuple[int, float]:
    """Best offset of needle in hay[lo:hi + len(needle)] and its normalized correlation."""
    lo, hi = max(0, lo), min(len(hay) - len(needle), hi)
    if hi < lo:
        return -1, 0.0
    seg = hay[lo:hi + len(needle)]
    n = 1 << int(np.ceil(np.log2(len(seg) + len(needle))))
    xc = np.fft.irfft(np.fft.rfft(seg, n) * np.conj(np.fft.rfft(needle, n)), n)[:hi - lo + 1]
    # normalize by the energy of each window of seg
    c2 = np.concatenate([[0.0], np.cumsum(seg ** 2)])
    win = np.sqrt(np.maximum(c2[len(needle):len(needle) + len(xc)] - c2[:len(xc)], 1e-12))
    score = xc / (win * np.linalg.norm(needle) + 1e-12)
    i = int(np.argmax(score))
    return lo + i, float(score[i])


def pauses(clip: np.ndarray) -> list[float]:
    """Centres (s) of pauses inside the clip, ignoring leading/trailing silence."""
    hop = int(0.02 * SR)
    frames = len(clip) // hop
    if frames == 0:
        return []
    rms = np.sqrt((clip[:frames * hop].reshape(frames, hop) ** 2).mean(axis=1))
    quiet = 20 * np.log10(rms + 1e-9) < PAUSE_DB
    loud = np.where(~quiet)[0]
    if len(loud) == 0:
        return []
    out, run = [], 0
    for i in range(loud[0], loud[-1] + 1):
        if quiet[i]:
            run += 1
        else:
            if run * 0.02 >= MIN_PAUSE:
                out.append((i - run / 2) * 0.02)
            run = 0
    return out


def wrap(text: str) -> list[str]:
    words, lines, cur = text.split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > MAX_LINE:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        lines.append(cur)
    return lines


def balance(text: str) -> str:
    """Two roughly even lines (or one) for a cue that fits in MAX_LINES."""
    if len(text) <= MAX_LINE:
        return text
    words = text.split()
    best = min(range(1, len(words)),
               key=lambda i: max(len(" ".join(words[:i])), len(" ".join(words[i:]))))
    return " ".join(words[:best]) + "\n" + " ".join(words[best:])


def split_cues(text: str) -> list[str]:
    """Sentences, then clauses, then word chunks, each fitting MAX_LINES x MAX_LINE."""
    text = " ".join(text.split())
    # sentence ends, but not an ellipsis ("Undo... what?" stays one sentence)
    sentences = re.split(r"(?<!\.\.)(?<=[.!?])\s+|(?<=[.!?][\"')\]])\s+", text)
    cues = []
    for s in (x.strip() for x in sentences):
        if not s:
            continue
        if len(wrap(s)) <= MAX_LINES:
            cues.append(s)
            continue
        # split at clause punctuation, then pack clauses greedily
        parts = re.split(r"(?<=[,;:])\s+|\s+(?=[-–—]\s)", s)
        cur = ""
        for p in parts:
            cand = f"{cur} {p}".strip()
            if len(wrap(cand)) <= MAX_LINES:
                cur = cand
                continue
            if cur:
                cues.extend(even_split(cur))
            cur = p
        if cur:
            cues.extend(even_split(cur))
    return merge_tiny(cues)


def merge_tiny(cues: list[str], tiny: int = 12) -> list[str]:
    """Fold very short cues ("No.", "Redo.") into a neighbour when the pair still fits on screen;
    alone they would flash by in a fraction of a second."""
    out = list(cues)
    i = 0
    while i < len(out) and len(out) > 1:
        if len(out[i]) <= tiny:
            nxt = f"{out[i]} {out[i + 1]}" if i + 1 < len(out) else None
            prv = f"{out[i - 1]} {out[i]}" if i > 0 else None
            if nxt and len(wrap(nxt)) <= MAX_LINES:
                out[i:i + 2] = [nxt]
                continue
            if prv and len(wrap(prv)) <= MAX_LINES:
                out[i - 1:i + 1] = [prv]
                i -= 1
                continue
        i += 1
    return out


def even_split(text: str) -> list[str]:
    """Split text that is too long for one cue into the fewest, most even pieces that fit
    (a greedy cut can leave a one-word orphan such as "graph.")."""
    if len(wrap(text)) <= MAX_LINES:
        return [text]
    words = text.split()
    for k in range(2, len(words) + 1):
        target = len(text) / k
        pieces, cur = [], []
        for w in words:
            if cur and len(" ".join(cur + [w])) > target and len(pieces) < k - 1:
                pieces.append(" ".join(cur))
                cur = [w]
            else:
                cur.append(w)
        pieces.append(" ".join(cur))
        if all(len(wrap(p)) <= MAX_LINES for p in pieces):
            return pieces
    return words


def time_cues(cues: list[str], gaps: list[float], speech: tuple[float, float]):
    """Cue boundaries: each one sits on a pause near its character-proportional estimate when it can.

    Chosen jointly (dynamic programming) so boundaries stay in order and every cue keeps a minimum
    length for its text; snapping each boundary independently could squeeze a cue to 0.1 s."""
    a, b = speech
    n = len(cues)
    if n == 1:
        return [(a, b)]
    weights = np.array([max(len(c), 1) for c in cues], float)
    est = a + (b - a) * np.cumsum(weights)[:-1] / weights.sum()
    span = b - a
    min_len = [min(max(0.35, 0.04 * len(c)), 0.8 * span / n) for c in cues]
    # candidates per boundary: the estimate itself (cost SNAP) or a nearby pause (cost = distance)
    cands = [[(float(t), SNAP)] + [(g, abs(g - t)) for g in gaps if abs(g - t) <= 2 * SNAP] for t in est]
    # dp[j][i] = (cost, prev index) for boundary j taking candidate i
    INF = float("inf")
    dp = [[(INF, -1)] * len(c) for c in cands]
    for i, (t, cost) in enumerate(cands[0]):
        if t - a >= min_len[0]:
            dp[0][i] = (cost, -1)
    for j in range(1, n - 1):
        for i, (t, cost) in enumerate(cands[j]):
            best = min(((dp[j - 1][p][0], p) for p, (tp, _) in enumerate(cands[j - 1])
                        if t - tp >= min_len[j]), default=(INF, -1))
            if best[0] < INF:
                dp[j][i] = (best[0] + cost, best[1])
    last = [(dp[n - 2][i][0], i) for i, (t, _) in enumerate(cands[n - 2]) if b - t >= min_len[n - 1]]
    last = [x for x in last if x[0] < INF]
    if not last:  # constraints impossible: plain proportional timing
        edges = [a] + list(est) + [b]
    else:
        i = min(last)[1]
        picks = []
        for j in range(n - 2, -1, -1):
            picks.append(cands[j][i][0])
            i = dp[j][i][1]
        edges = [a] + picks[::-1] + [b]
    return [(edges[i], edges[i + 1]) for i in range(n)]


def stamp(t: float, sep: str) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}{sep}{ms:03d}"


def build(slug: str, video: Path | None) -> bool:
    lesson = ROOT / "projects" / slug
    narration = runpy.run_path(str(lesson / "narration.py"))["NARRATION"]
    video = video or ROOT / "exports" / f"{slug}_2160p60.mp4"
    if not video.exists():
        print(f"[{slug}] no video at {video}")
        return False
    track = decode(video)
    total = len(track) / SR

    entries, pos, ok = [], 0, True
    for key, text in narration.items():
        wav = lesson / "audio" / f"{key}.wav"
        if not wav.exists():
            print(f"[{slug}] {key}: missing {wav}")
            ok = False
            continue
        clip = decode(wav)
        off, score = find(track, clip, pos - int(0.5 * SR), pos + int(SEARCH_AHEAD * SR))
        if score < MIN_SCORE:  # not where expected (scene order differs from NARRATION order?)
            off, score = find(track, clip, 0, len(track))
        if score < MIN_SCORE:
            print(f"[{slug}] {key}: not found in the video (best match {score:.2f})")
            ok = False
            continue
        start, clen = off / SR, len(clip) / SR
        loud = np.where(np.abs(clip) > 10 ** (PAUSE_DB / 20))[0]
        speech = (loud[0] / SR, loud[-1] / SR) if len(loud) else (0.0, clen)
        cues = split_cues(text)
        for (a, b), cue in zip(time_cues(cues, pauses(clip), speech), cues):
            entries.append((start + a, start + b, balance(cue), key))
        pos = off + len(clip)

    if not ok:
        print(f"[{slug}] captions not written")
        return False

    entries.sort()
    for i in range(len(entries) - 1):  # never overlap, keep cues on screen at least 0.7 s when possible
        a, b, t, k = entries[i]
        nxt = entries[i + 1][0]
        entries[i] = (a, min(max(b + 0.15, a + 0.7), nxt - 0.04), t, k)
    problems = [f"{k}: empty cue at {a:.2f}s" for a, b, _, k in entries if b <= a]
    problems += [f"{entries[i + 1][3]}: starts inside {entries[i][3]} at {entries[i + 1][0]:.2f}s"
                 for i in range(len(entries) - 1) if entries[i + 1][0] < entries[i][1] - 1e-6]
    if entries[-1][1] > total + 0.5:
        problems.append(f"last cue ends at {entries[-1][1]:.2f}s, after the video ({total:.2f}s)")
    if problems:
        print(f"[{slug}] timing check failed; captions not written:\n  " + "\n  ".join(problems[:8]))
        return False

    out = ROOT / "exports"
    out.mkdir(exist_ok=True)
    srt = "\n".join(f"{i}\n{stamp(a, ',')} --> {stamp(b, ',')}\n{t}\n" for i, (a, b, t, _) in enumerate(entries, 1))
    vtt = "WEBVTT\n\n" + "\n".join(f"{stamp(a, '.')} --> {stamp(b, '.')}\n{t}\n" for a, b, t, _ in entries)
    (out / f"{slug}.srt").write_text(srt, encoding="utf-8")
    (out / f"{slug}.vtt").write_text(vtt, encoding="utf-8")
    print(f"[{slug}] {len(narration)} clips, {len(entries)} cues -> exports/{slug}.srt, exports/{slug}.vtt")
    return True


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slugs", nargs="*")
    ap.add_argument("--all", action="store_true", help="every lesson with a master in exports/")
    ap.add_argument("--video", type=Path, help="caption this file instead of the 4K master (one slug)")
    args = ap.parse_args()
    slugs = args.slugs
    if args.all:
        slugs = sorted(p.name.removesuffix("_2160p60.mp4") for p in (ROOT / "exports").glob("*_2160p60.mp4"))
    if not slugs or (args.video and len(slugs) != 1):
        ap.error("give one or more slugs (or --all); --video needs exactly one slug")
    results = [build(s, args.video) for s in slugs]
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
