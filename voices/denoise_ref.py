"""Clean a voice-clone reference: high-pass (rumble), low-pass (hiss above the model's 12 kHz band),
then stationary spectral noise reduction using the quietest stretch as the noise profile.

    .venv-tts/bin/python voices/denoise_ref.py voices/me_ref.wav voices/me_ref_clean.wav [strength 0-1]
"""
import sys
import numpy as np, soundfile as sf, noisereduce as nr
from scipy.signal import butter, sosfiltfilt

src, dst = sys.argv[1], sys.argv[2]
strength = float(sys.argv[3]) if len(sys.argv) > 3 else 0.85
w, sr = sf.read(src, dtype="float64")
w = sosfiltfilt(butter(4, 75, "highpass", fs=sr, output="sos"), w)       # rumble / AC / handling
w = sosfiltfilt(butter(6, 11500, "lowpass", fs=sr, output="sos"), w)     # pure hiss band (model uses <= 12 kHz)
win = int(0.05 * sr); n = len(w) // win
r = np.array([np.sqrt(np.mean(w[i*win:(i+1)*win] ** 2)) for i in range(n)])
noise = np.concatenate([w[i*win:(i+1)*win] for i in sorted(np.argsort(r)[: max(8, n // 10)])])
w = nr.reduce_noise(y=w, sr=sr, y_noise=noise, stationary=True, prop_decrease=strength,
                    n_fft=2048, freq_mask_smooth_hz=300, time_mask_smooth_ms=60)
w = w - w.mean(); w = w * (10 ** (-3 / 20) / np.max(np.abs(w)))              # peak -3 dBFS
sf.write(dst, w.astype(np.float32), sr, subtype="PCM_24")
