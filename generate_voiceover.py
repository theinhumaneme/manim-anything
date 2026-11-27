"""Synthesize narration clips with qwen-tts (Qwen3-TTS 1.7B CustomVoice).

Run with the TTS environment:
    PROJECT=<slug> HF_HUB_OFFLINE=1 .venv-tts/bin/python generate_voiceover.py [--force] [--candidates N] [keys...]
    PROJECT=<slug> HF_HUB_OFFLINE=1 .venv-tts/bin/python generate_voiceover.py --add-take [keys...]

Default: 1 take per new/changed clip, written to projects/<slug>/audio/cand/.
`verify_voiceover.py --pick` checks takes with Qwen3-ASR + the forced aligner,
copies the best one to <audio>/<key>.wav, and lists failing clips in
<audio>/retake.txt. `--add-take` then generates ONE extra take (next seed) for
those clips only; render.sh repeats this up to 2 times.
Clips whose text/voice/generation settings are unchanged are skipped.
"""
import argparse
import hashlib
import json
import os
import shutil
import sys
import time
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

from project import AUDIO, INSTRUCT, LANGUAGE, NARRATION, SPEAKER

CAND = AUDIO / "cand"
MANIFEST = AUDIO / "manifest.json"
MODEL_ID = os.environ.get("QWEN_TTS_MODEL", "Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice")

# Calmer sampling than the checkpoint defaults (temp 0.9 / top_p 1.0), which
# occasionally slur or swallow words.
GEN_KWARGS = dict(
    temperature=0.6, top_p=0.85, top_k=50, repetition_penalty=1.05,
    subtalker_temperature=0.6, subtalker_top_p=0.85, subtalker_top_k=50,
)
TARGET_RMS_DB = -20.0
SILENCE_DB = -55.0      # trim threshold (quiet word endings stay intact)
HEAD_MARGIN = 0.08      # seconds kept before first sound
TAIL_MARGIN = 0.15      # seconds kept after last sound


def resolve_model(model_id: str) -> str:
    """Prefer the local HF snapshot path (avoids a network call in transformers)."""
    if Path(model_id).exists():
        return model_id
    try:
        from huggingface_hub import snapshot_download
        return snapshot_download(model_id, local_files_only=True)
    except Exception:
        return model_id


def clip_hash(text: str) -> str:
    cfg = json.dumps(GEN_KWARGS, sort_keys=True)
    h = hashlib.sha1(f"{MODEL_ID}|{SPEAKER}|{LANGUAGE}|{INSTRUCT}|{cfg}|{SILENCE_DB}|{text}".encode())
    return h.hexdigest()[:16]


def trim_and_normalize(wav: np.ndarray, sr: int) -> np.ndarray:
    wav = wav.astype(np.float32)
    # Find speech using a short-window RMS envelope (robust to single-sample spikes).
    win = max(1, int(0.01 * sr))
    env = np.sqrt(np.convolve(wav ** 2, np.ones(win) / win, mode="same"))
    loud = np.where(env > 10 ** (SILENCE_DB / 20))[0]
    if len(loud):
        wav = wav[max(0, loud[0] - int(HEAD_MARGIN * sr)): loud[-1] + int(TAIL_MARGIN * sr)]
    # Short fades so trimmed edges never click.
    fade = min(len(wav) // 4, int(0.01 * sr))
    if fade > 0:
        wav[:fade] *= np.linspace(0, 1, fade)
        wav[-fade:] *= np.linspace(1, 0, fade)
    # Loudness-normalize to a consistent RMS, with a peak guard.
    rms = np.sqrt(np.mean(wav ** 2)) + 1e-9
    gain = 10 ** (TARGET_RMS_DB / 20) / rms
    peak = np.max(np.abs(wav)) * gain
    if peak > 0.95:
        gain *= 0.95 / peak
    return wav * gain


def load_model():
    device = "mps" if torch.backends.mps.is_available() else ("cuda:0" if torch.cuda.is_available() else "cpu")
    print(f"Loading {MODEL_ID} on {device} ...", flush=True)
    return Qwen3TTSModel.from_pretrained(
        resolve_model(MODEL_ID), device_map=device, dtype=torch.bfloat16, attn_implementation="sdpa",
    )


def synth(model, text, seed):
    torch.manual_seed(seed)
    wavs, sr = model.generate_custom_voice(
        text=text, language=LANGUAGE, speaker=SPEAKER, instruct=INSTRUCT, **GEN_KWARGS,
    )
    return trim_and_normalize(wavs[0], sr), sr


def add_takes(args, manifest):
    retake = AUDIO / "retake.txt"
    keys = args.keys or (retake.read_text().split() if retake.exists() else [])
    if not keys:
        print("No clips need a re-take.")
        return 0
    model = load_model()
    for key in keys:
        takes = manifest[key].setdefault("takes", [])
        c = len(takes)
        wav, sr = synth(model, NARRATION[key], args.seed + 1000 * c)
        path = CAND / f"{key}.{c}.wav"
        sf.write(path, wav, sr)
        takes.append({"file": path.name, "duration": round(len(wav) / sr, 3)})
        manifest[key]["picked"] = None  # re-pick among all takes
        MANIFEST.write_text(json.dumps(manifest, indent=2))
        print(f"re-take {key}: take {c} ({takes[-1]['duration']:.1f}s)", flush=True)
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("keys", nargs="*", help="only these clips (default: all)")
    ap.add_argument("--force", action="store_true", help="re-synthesize even if cached")
    ap.add_argument("--candidates", type=int, default=1, help="takes per new/changed clip")
    ap.add_argument("--add-take", action="store_true",
                    help="append one more take to the given clips (default: those in audio/retake.txt)")
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()

    AUDIO.mkdir(exist_ok=True)
    CAND.mkdir(exist_ok=True)
    manifest = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    if args.add_take:
        return add_takes(args, manifest)
    keys = args.keys or list(NARRATION)
    todo = [
        k for k in keys
        if args.force
        or manifest.get(k, {}).get("hash") != clip_hash(NARRATION[k])
        or not (AUDIO / f"{k}.wav").exists()
    ]
    if not todo:
        print("All clips up to date.")
        return 0

    print(f"{len(todo)} clips x {args.candidates} take(s)", flush=True)
    model = load_model()

    for i, key in enumerate(todo, 1):
        text = NARRATION[key]
        t0 = time.time()
        takes = []
        for c in range(args.candidates):
            wav, sr = synth(model, text, args.seed + 1000 * c)
            path = CAND / f"{key}.{c}.wav"
            sf.write(path, wav, sr)
            takes.append({"file": path.name, "duration": round(len(wav) / sr, 3)})
        # Provisional choice = take 0; verify_voiceover.py --pick replaces it with the best take.
        shutil.copy(CAND / takes[0]["file"], AUDIO / f"{key}.wav")
        manifest[key] = {"duration": takes[0]["duration"], "hash": clip_hash(text),
                         "takes": takes, "picked": None}
        MANIFEST.write_text(json.dumps(manifest, indent=2))
        durs = ", ".join(f"{t['duration']:.1f}s" for t in takes)
        print(f"[{i}/{len(todo)}] {key}: takes {durs} in {time.time() - t0:5.1f}s", flush=True)

    total = sum(manifest[k]["duration"] for k in NARRATION if k in manifest)
    print(f"Done. Total narration (provisional): {total / 60:.1f} min")
    return 0


if __name__ == "__main__":
    sys.exit(main())
