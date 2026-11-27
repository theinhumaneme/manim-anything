# ASR and TTS details: why the pipeline is set up this way

Every row was a real defect. Don't undo these settings without measuring first.

## TTS settings (`generate_voiceover.py`)

| Problem | Cause | Setting that fixed it |
|---|---|---|
| Words slurred or swallowed ("Once *do* you see…") | Checkpoint default sampling is very random (`temperature=0.9, top_p=1.0`, also for the sub-talker) | `GEN_KWARGS`: `temperature=0.6, top_p=0.85`, `subtalker_temperature=0.6, subtalker_top_p=0.85`; the instruct adds "Enunciate every word clearly…" |
| Clip edges cut quiet word endings | Silence trim at -45 dB with a 60 ms margin | RMS-envelope trim at **-55 dB** (`SILENCE_DB`), keep 80 ms head / **150 ms tail** (`TAIL_MARGIN`), 10 ms fades |
| One bad take ruins a line | Sampling is stochastic | 1 take per new/changed line; failures get `--add-take` (next seed, `seed + 1000*i`), up to 2 rounds, then the best take is used with a warning instead of failing the build. The first take is clean for about 95 % of lines |
| 0.6B vs 1.7B | Question raised | Mumbling came from sampling, not size; 0.6B slips *more*. Keep 1.7B (`QWEN_TTS_MODEL` switches it for an A/B) |
| `OfflineModeIsEnabled` with `HF_HUB_OFFLINE=1` | `transformers` calls the Hub when given a repo id | Pass the local snapshot path (`snapshot_download(id, local_files_only=True)`, see `resolve_model()`) |
| "SoX could not be found", "flash-attn is not installed" | Optional deps | Harmless on macOS; use `attn_implementation="sdpa"`, `device_map="mps"`, `dtype=torch.bfloat16` |
| Dependency clashes | `qwen-tts`, `qwen-asr` and `manim` pin different libraries | Three venvs (`.venv`, `.venv-tts`, `.venv-asr`), never merged; `project.py` is stdlib-only so all three import it |
| `AttributeError: … no attribute 'LANGUAGE'` in a scratch project | `project.py` reads `LANGUAGE` from every `narration.py` | Add `LANGUAGE = "English"` to a hand-written scratch `narration.py` |

Speed (M4 Pro, MPS): TTS ≈ real time (1 s of compute per 1 s of audio); ASR + aligner on ~170 takes ≈ 3–4 min.

## Verifier rules (`verify_voiceover.py`)

| Problem | Cause | Rule |
|---|---|---|
| ASR said every clip was OK, but the user heard mumbled words | The ASR's language model "repairs" slurred speech | Also align the *script* text with the forced aligner: a word at **0 ms** = collapsed (strong signal); > 30 letters/s = rushed (weak) |
| Aligner flags every short word | Aligner resolution is 80 ms | Only 0 ms counts, and `FUNCTION_WORDS` (*a, the, to, of…*) are ignored even at 0 ms (`significant()`); content words like "you" still count |
| "30" vs "thirty", "life cycles" vs "lifecycles" | Word-level diff | Score letters only, character level, numbers spelled out (`NUMBERS` + the project's `numbers:`), threshold **0.97** |
| Take ranking | n/a | Transcript passes → fewest collapsed → fewest rushed → highest score. A clip fails if its best take still has a collapsed content word |
| Whisper | Old option | Don't add it back (PyAV crash, and qwen-asr is the user's choice) |

Optional quick screen before ASR: words per second per clip against the project median (≈ 2.7); flag > 22 % off.
It's weak (8 flags, 0 real faults in one test): confirm with ASR.

## Tested rewrites

| Failing wording | Heard / collapsed | Wording that passed |
|---|---|---|
| "the types are fixed" | "are" → 0 ms (contraction) | "the list of types stays fixed" |
| "If there are only two…" | "there are" slurred | "If you only have two…" |
| "ten percent" | "10%" | "a tenth off the price" (or add `"10": "ten"`) |
| "dot get customer, dot get address" | merged words | "It starts at the order, gets its customer, then the address, and then the zip code" |
| "three hops away from home" | "home" collapsed | "…from where the code lives" |
| "So how do we…" / "callers" / "Trade" | "do" collapsed, "collars" | "So how can we…", "Those would be…", "Swap it" |
| "And five" | "n5" | say ordinals in full ("the fifth signal") |
| two-word numbers ("ninety five") | digits | single-word numbers; in algorithm examples remap keys to 10…80 |
| a long "first… second… third…" list | TTS hung twice | split or reword the list |

## Voice clones (optional, `voices/`)

- Cloning needs the **Base** model `Qwen3-TTS-12Hz-1.7B-Base` (~4 GB), which takes no `INSTRUCT`. `ref_text` must match
  the recording word for word. Build `create_voice_clone_prompt` once and reuse it.
- Record with the input gain set so peaks sit near **-6 dBFS**. Boosting a quiet take afterwards raises the noise by the
  same amount (a +30 dB copy cloned word-perfectly but carried audible hiss).
- `voices/denoise_ref.py` (75 Hz high-pass, 11.5 kHz low-pass, `noisereduce` stationary at strength 0.8, noise profile
  from the quietest 10 %) raised speech-to-noise from 20 to 44 dB with the transcript unchanged.
- `voices/clone_test.py` makes a 3-line test with the pipeline's sampling and trim; check it with ASR + aligner.
  Cloned takes still swallow words sometimes, so keep the re-take loop.
- Phoneme coverage of a reference passage: `voices/phoneme_check.py` (aim for all 39 General American phonemes at
  least twice). Recording setup: `voices/voice-clone-guide.md`.

## Measuring audio you can't hear

Judge by levels, noise floor, speech-to-noise gap, band spectrum, ASR transcript and aligner timing; then give the user
a short test file to listen to before regenerating everything. When the user says the clips sound fine but playback is
wrong, move to the next layer (picked WAV → scene MP4 → master; see `export-and-delivery`).
