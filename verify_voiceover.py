"""Check narration clips with Qwen3-ASR-1.7B (qwen-asr package).

    LESSON=<slug> HF_HUB_OFFLINE=1 .venv-asr/bin/python verify_voiceover.py [--pick | --repick] [keys...]

--pick  : for clips with unpicked takes (audio/cand/), score only the new takes and copy the
          best one to audio/<key>.wav (updates manifest); failing clips -> audio/retake.txt.
--repick: re-rank every clip's takes from stored scores (e.g. after changing the rules).
default: transcribe audio/<key>.wav and compare against narration.py.

Scoring is character-level on the letters of the transcript vs the script, with
numbers spelled out and spacing ignored, so "30"/"thirty" or "life cycles"/
"lifecycles" don't count as errors but dropped/extra/garbled words do.
Each take is also force-aligned to the script with Qwen3-ForcedAligner-0.6B:
words aligned to a 0 ms span ("collapsed") or with an implausible letters/second
rate ("rushed") reveal swallowed or slurred words that the ASR's language model
would otherwise paper over. Short function words (a, the, to, ...) naturally blend
at the aligner's 80 ms resolution, so they never count as collapsed. Takes are ranked by: transcript passes, fewest
collapsed words, fewest rushed words, best transcript score.
Exit code 1 if any chosen clip fails the transcript check or has collapsed words.
"""
import argparse
import difflib
import json
import re
import shutil
import sys
from pathlib import Path

import soundfile as sf
import torch
from qwen_asr import Qwen3ASRModel
from qwen_asr.inference.qwen3_forced_aligner import Qwen3ForcedAligner

from lesson import AUDIO, NARRATION, NUMBERS as LESSON_NUMBERS

MODEL_ID = "Qwen/Qwen3-ASR-1.7B"
ALIGNER_ID = "Qwen/Qwen3-ForcedAligner-0.6B"
RUSHED_LPS = 30.0  # letters per second above which a word counts as rushed
# Short unstressed function words naturally blend into neighbours (aligner gives them 0 ms at
# its 80 ms resolution), so they never count as "collapsed".
FUNCTION_WORDS = {"a", "an", "the", "to", "of", "and", "or", "in", "on", "at", "it", "is", "as",
                  "by", "for", "be", "so", "if", "we", "its", "it's", "that's", "s"}


def significant(collapsed):
    return [w for w in collapsed if re.sub(r"[^a-z']", "", w.lower()) not in FUNCTION_WORDS]
MANIFEST = AUDIO / "manifest.json"
THRESHOLD = 0.97
BATCH = 8
NUMBERS = {"30": "thirty", "1994": "nineteen ninety four", "0": "zero", "1": "one", "2": "two", "3": "three"}
NUMBERS.update(LESSON_NUMBERS)


def resolve_model(model_id):
    try:
        from huggingface_hub import snapshot_download
        return snapshot_download(model_id, local_files_only=True)
    except Exception:
        return model_id


def words(s):
    s = s.lower().replace("-", " ").replace("’", "'")
    return [NUMBERS.get(w, w) for w in re.sub(r"[^a-z0-9' ]", " ", s).split()]


def letters(s):
    return re.sub(r"[^a-z]", "", " ".join(words(s)))


def score(ref_text, hyp_text):
    return difflib.SequenceMatcher(None, letters(ref_text), letters(hyp_text), autojunk=False).ratio()


def diff(ref_text, hyp_text):
    a, b = words(ref_text), words(hyp_text)
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b).get_opcodes():
        if op != "equal" and "".join(a[i1:i2]) != "".join(b[j1:j2]):
            out.append(f"{op}: {' '.join(a[i1:i2])!r} -> {' '.join(b[j1:j2])!r}")
    return out


def transcribe(model, paths):
    texts = []
    for i in range(0, len(paths), BATCH):
        chunk = paths[i:i + BATCH]
        res = model.transcribe(audio=[sf.read(p, dtype="float32") for p in chunk], language=["English"] * len(chunk))
        texts += [r.text for r in res]
    return texts


def timing_flags(aligner, paths, keys):
    """Return [(collapsed_words, rushed_words)] per clip from forced alignment."""
    out = []
    for i in range(0, len(paths), BATCH):
        cp, ck = paths[i:i + BATCH], keys[i:i + BATCH]
        res = aligner.align(audio=[sf.read(p, dtype="float32") for p in cp],
                            text=[NARRATION[k] for k in ck], language="English")
        for r in res:
            collapsed, rushed = [], []
            for it in r.items:
                dur = it.end_time - it.start_time
                n = len(re.sub(r"[^A-Za-z]", "", it.text))
                if n and dur <= 0.01:
                    collapsed.append(it.text)
                elif n >= 4 and n / dur > RUSHED_LPS:
                    rushed.append(it.text)
            out.append((collapsed, rushed))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("keys", nargs="*")
    ap.add_argument("--pick", action="store_true")
    ap.add_argument("--repick", action="store_true", help="re-rank all clips' takes (reuses stored scores)")
    args = ap.parse_args()
    keys = args.keys or list(NARRATION)
    manifest = json.loads(MANIFEST.read_text())

    device = "mps" if torch.backends.mps.is_available() else ("cuda:0" if torch.cuda.is_available() else "cpu")
    model = Qwen3ASRModel.from_pretrained(resolve_model(MODEL_ID), dtype=torch.bfloat16, device_map=device,
                                          max_new_tokens=512)
    aligner = Qwen3ForcedAligner.from_pretrained(resolve_model(ALIGNER_ID), dtype=torch.bfloat16, device_map=device)
    bad = []
    if args.repick:
        args.pick = True
    if args.pick:
        todo = [k for k in keys if manifest[k].get("takes") and (args.repick or manifest[k].get("picked") is None)]
        jobs = [(k, t) for k in todo for t in manifest[k]["takes"] if "score" not in t]  # only unscored takes
        paths = [AUDIO / "cand" / t["file"] for _, t in jobs]
        texts = transcribe(model, paths)
        flags = timing_flags(aligner, paths, [k for k, _ in jobs])
        for (k, t), txt, (col, rush) in zip(jobs, texts, flags):
            t.update(score=round(score(NARRATION[k], txt), 4), heard=txt, collapsed=col, rushed=rush)
        rank = lambda t: (t["score"] >= THRESHOLD, -len(significant(t["collapsed"])), -len(t["rushed"]), t["score"])
        for k in todo:
            takes = manifest[k]["takes"]
            best = max(takes, key=rank)
            shutil.copy(AUDIO / "cand" / best["file"], AUDIO / f"{k}.wav")
            manifest[k].update(duration=best["duration"], picked=best["file"], score=best["score"])
            summ = " | ".join(f"{t['score']:.3f} c{len(significant(t['collapsed']))} r{len(t['rushed'])}" for t in takes)
            ok = best["score"] >= THRESHOLD and not significant(best["collapsed"])
            print(f"{'OK ' if ok else 'BAD'} {k:6s} [{summ}] -> {best['file']}", flush=True)
            if not ok:
                for d in diff(NARRATION[k], best["heard"]):
                    print("     ", d)
                if significant(best["collapsed"]):
                    print("      collapsed:", ", ".join(significant(best["collapsed"])))
            if not ok:
                bad.append(k)
        MANIFEST.write_text(json.dumps(manifest, indent=2))
        (AUDIO / "retake.txt").write_text(" ".join(bad))
        rest = [k for k in keys if k not in todo]
        if rest:
            print(f"({len(rest)} clips already picked; run without --pick to re-verify them)")
    else:
        paths = [AUDIO / f"{k}.wav" for k in keys]
        texts = transcribe(model, paths)
        flags = timing_flags(aligner, paths, keys)
        for k, txt, (col, rush) in zip(keys, texts, flags):
            sc = score(NARRATION[k], txt)
            col = significant(col)
            ok = sc >= THRESHOLD and not col
            print(f"{'OK ' if ok else 'BAD'} {k:6s} {sc:.3f} collapsed={len(col)} rushed={len(rush)}", flush=True)
            if not ok:
                for d in diff(NARRATION[k], txt):
                    print("     ", d)
                if col:
                    print("      collapsed:", ", ".join(col))
            if not ok:
                bad.append(k)
    print(f"\n{len(keys) - len(bad)}/{len(keys)} clips match the script (threshold {THRESHOLD}).")
    if bad:
        print("Re-take with: LESSON=<slug> .venv-tts/bin/python generate_voiceover.py --add-take " + " ".join(bad))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
