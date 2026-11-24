"""Generate a short voice-clone test with Qwen3-TTS 1.7B Base.

    LESSON=state-pattern HF_HUB_OFFLINE=1 .venv-tts/bin/python voices/clone_test.py [ref.wav]

Writes voices/test/clone_<key>.wav per line and voices/test/clone_test.wav (all lines, 0.7 s gaps).
Uses the same sampling (GEN_KWARGS) and trim/loudness processing as generate_voiceover.py.
"""
import sys, time
from pathlib import Path
import numpy as np, soundfile as sf, torch
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from qwen_tts import Qwen3TTSModel
from huggingface_hub import snapshot_download
from generate_voiceover import GEN_KWARGS, trim_and_normalize
from lesson import NARRATION

REF = sys.argv[1] if len(sys.argv) > 1 else "voices/me_ref.wav"
REF_TEXT = Path("voices/reference_passage.txt").read_text().strip() if Path("voices/reference_passage.txt").exists() else None
KEYS = ["s1_a", "s4_f", "s7_e"]
OUT = Path("voices/test")

model = Qwen3TTSModel.from_pretrained(snapshot_download("Qwen/Qwen3-TTS-12Hz-1.7B-Base", local_files_only=True),
                                      device_map="mps", dtype=torch.bfloat16, attn_implementation="sdpa")
prompt = model.create_voice_clone_prompt(ref_audio=REF, ref_text=REF_TEXT, x_vector_only_mode=False)
clips = []
for k in KEYS:
    torch.manual_seed(7); t0 = time.time()
    wavs, sr = model.generate_voice_clone(text=NARRATION[k], language="English", voice_clone_prompt=prompt, **GEN_KWARGS)
    w = trim_and_normalize(wavs[0], sr)
    sf.write(OUT / f"clone_{k}.wav", w, sr)
    clips.append(w)
    print(f"{k}: {len(w)/sr:.1f}s audio in {time.time()-t0:.1f}s", flush=True)
gap = np.zeros(int(0.7 * sr), np.float32)
sf.write(OUT / "clone_test.wav", np.concatenate([c for x in clips for c in (x, gap)])[:-len(gap)], sr)
print("wrote", OUT / "clone_test.wav")
