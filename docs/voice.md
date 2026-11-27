# Voice: narration (TTS) and checks (ASR + aligner)

Every narration clip is synthesized by Qwen3-TTS, then transcribed by Qwen3-ASR and force-aligned to the
script by Qwen3-ForcedAligner. A clip passes only if the transcript matches the script and no content word was
swallowed. The aligner's word timings are saved too, which is how animations land on spoken cue words
(`VoiceScene.beat`, see [video.md](video.md)).

```
narration.py ─► generate_voiceover.py (.venv-tts) ─► audio/cand/<key>.<n>.wav  + audio/<key>.wav (take 0)
             ─► verify_voiceover.py --pick (.venv-asr) ─► best take → audio/<key>.wav, manifest.json, retake.txt
             ─► generate_voiceover.py --add-take  (only the failures, next seed)  ─► verify again (≤ 2 rounds)
```

`tools/voice.sh` runs that loop, and `render.sh` runs `tools/voice.sh` as its first step.

## Models

| Role | Model id | Script | Env |
|---|---|---|---|
| TTS | `Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice` (override with `QWEN_TTS_MODEL`) | `generate_voiceover.py` | `.venv-tts` |
| ASR | `Qwen/Qwen3-ASR-1.7B` | `verify_voiceover.py` | `.venv-asr` |
| Word timing | `Qwen/Qwen3-ForcedAligner-0.6B` | `verify_voiceover.py` | `.venv-asr` |

The scripts pick the device in this order: `mps` (Apple Silicon), then `cuda:0`, then `cpu`. They load
models in `bfloat16`, and the TTS uses `attn_implementation="sdpa"`. On a 24 GB machine only one of these
models fits in memory at a time, so every voice run goes through the `gpu` lock
(`tools/with-lock.sh gpu …`).

**Offline mode.** `tools/voice.sh` runs both scripts with `HF_HUB_OFFLINE=1`. Each script first resolves the
model id to its local snapshot (`snapshot_download(id, local_files_only=True)`), because `transformers` would
otherwise contact the Hub even when offline. So the models must be in the Hugging Face cache before the first
run:

```bash
.venv-tts/bin/hf download Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice
.venv-asr/bin/hf download Qwen/Qwen3-ASR-1.7B
.venv-asr/bin/hf download Qwen/Qwen3-ForcedAligner-0.6B
```

## Voice settings

These come from the script's front matter, through `narration.py`:

| Setting | Example value | Effect |
|---|---|---|
| `SPEAKER` | `aiden` | the CustomVoice speaker |
| `LANGUAGE` | `English` | TTS language |
| `INSTRUCT` | "A friendly, clear tech educator … Enunciate every word clearly and fully; do not swallow or skip words." | the style instruction |

Sampling is calmer than the checkpoint's defaults (temperature 0.9, top_p 1.0), which slur words now and then.
These are the `GEN_KWARGS` in `generate_voiceover.py`:

| Parameter | Value |
|---|---|
| `temperature` / `top_p` / `top_k` | 0.6 / 0.85 / 50 |
| `repetition_penalty` | 1.05 |
| `subtalker_temperature` / `subtalker_top_p` / `subtalker_top_k` | 0.6 / 0.85 / 50 |

Every take is post-processed the same way:
1. Trim silence using a 10 ms RMS envelope, with the threshold at -55 dB, keeping 0.08 s before the first sound
   and 0.15 s after the last.
2. Apply 10 ms fades at both ends.
3. Normalize loudness to -20 dBFS RMS, with peaks capped at 0.95.

## Caching, takes and `audio/cand/`

A clip is re-synthesized only if one of these is true:
- its hash changed. The hash is the first 16 hex digits of a SHA-1 over the model id, speaker, language,
  instruct, `GEN_KWARGS`, the silence threshold and the clip text;
- `audio/<key>.wav` is missing;
- you passed `--force`.

So editing one line regenerates one clip. Changing `instruct` or the model regenerates all of them. `NUMBERS`
is not part of the hash.

Takes are written to `audio/cand/<key>.<n>.wav`. Take `n` uses seed `seed + 1000 × n` (default seed 7). After
synthesis, take 0 is copied to `audio/<key>.wav` as a provisional choice and the clip's `picked` is set to
`null`. `verify_voiceover.py --pick` then makes the real choice.

```bash
PROJECT=<slug> HF_HUB_OFFLINE=1 .venv-tts/bin/python generate_voiceover.py              # new/changed clips, 1 take each
PROJECT=<slug> HF_HUB_OFFLINE=1 .venv-tts/bin/python generate_voiceover.py s4_b s6_c    # only these clips (if changed)
PROJECT=<slug> HF_HUB_OFFLINE=1 .venv-tts/bin/python generate_voiceover.py --force s4_b # redo even if cached
PROJECT=<slug> HF_HUB_OFFLINE=1 .venv-tts/bin/python generate_voiceover.py --candidates 3 s4_b   # 3 takes
PROJECT=<slug> HF_HUB_OFFLINE=1 .venv-tts/bin/python generate_voiceover.py --add-take          # +1 take for audio/retake.txt
PROJECT=<slug> HF_HUB_OFFLINE=1 .venv-tts/bin/python generate_voiceover.py --add-take s4_b     # +1 take for s4_b
```

`--add-take` appends one take with the next seed to each clip named on the command line, or to each clip in
`audio/retake.txt` if none are named. It sets `picked` back to `null`, so the next `--pick` chooses among
**all** of that clip's takes. The clip must already have a manifest entry.

One take per line is the steady state. A one-off three-takes-per-line run found the first take clean for about
95 % of lines, so automatic re-takes for the rest are cheaper than extra takes for every line.

## Verification: `verify_voiceover.py`

| Mode | Command | What it does |
|---|---|---|
| default | `verify_voiceover.py [keys…]` | Transcribes and aligns the current `audio/<key>.wav`. Prints `OK`/`BAD` with the score and counts, and refreshes the word timings in the manifest. Doesn't change which take is picked. |
| `--pick` | `verify_voiceover.py --pick [keys…]` | For clips whose `picked` is `null`, scores every **unscored** take. Copies the best take to `audio/<key>.wav` and writes the failures to `audio/retake.txt`. |
| `--repick` | `verify_voiceover.py --repick [keys…]` | Like `--pick`, but for every clip with takes. Re-ranks them using the stored scores (only unscored takes get transcribed), e.g. after changing the ranking rules. |
| `--words` | `verify_voiceover.py --words [keys…]` | Aligner only: recomputes the word timings of the current `audio/<key>.wav` files and saves them. No transcription, no pass/fail. |

Run every mode as `PROJECT=<slug> HF_HUB_OFFLINE=1 .venv-asr/bin/python verify_voiceover.py …`, under the
`gpu` lock. Transcription and alignment run in batches of 8 clips. The default and `--pick` modes exit 1 if any
checked clip fails, and print a re-take hint.

### Scoring

1. **Normalize both texts** (`words()`):
   - lowercase, with hyphens turned into spaces and curly apostrophes into straight ones;
   - `50,000` → `50000`, `20%` → `20 percent`, `$5` → `5 dollars`;
   - everything except letters, digits and apostrophes removed;
   - each word replaced by its spoken form from `NUMBERS`. The built-in forms are `0`–`3`, `30` and `1994`, and
     the project's `numbers:` are added to them.
2. **Compare letters only** (`letters()`): join the words and keep only `a`–`z`. So "30"/"thirty" and
   "life cycles"/"lifecycles" don't count as errors, but dropped, extra or garbled words do. A digit string with
   no spoken form simply disappears from the comparison, which is why a transcript that writes "15th" for
   "fifteenth" loses points.
3. **Score** = `difflib.SequenceMatcher` ratio of the two letter strings. The pass threshold is **0.97**.
4. **Forced alignment** of the take against the *script* text. For each aligned word:
   - **collapsed**: it has letters and an aligned span of ≤ 0.01 s (the word was swallowed). This is a strong
     signal.
   - **rushed**: it has 4 or more letters and more than 30 letters per second. This is a weak signal, used only
     for ranking.
5. **Function words never count as collapsed.** The aligner works in 80 ms steps, so short unstressed words
   naturally get 0 ms. The list: `a an the to of and or in on at it is as by for be so if we its it's that's s`.
   Content words such as "you" still count.
6. **Ranking** of a clip's takes: transcript passes first, then fewest significant collapsed words, then fewest
   rushed words, then the highest score. A clip is **OK** if its best take scores ≥ 0.97 and has no significant
   collapsed word.

`--pick` prints one line per clip:

```
OK  s1_a   [1.000 c0 r1] -> s1_a.0.wav
BAD s4_b   [0.951 c1 r0 | 0.962 c1 r0] -> s4_b.1.wav
      replace: 'nine hundred ninety nine' -> '999'
      collapsed: home
```

The bracket shows each take's score, collapsed count (`c`) and rushed count (`r`). The indented lines are the
word-level diff and the collapsed words of the chosen take.

### `audio/retake.txt`

One line of space-separated clip keys: the clips from this `--pick` run whose best take still fails. `--pick`
rewrites the file every time, and it's empty when everything passed. `--add-take` reads it.

### `audio/manifest.json`

One entry per clip key:

```json
"s1_a": {
  "duration": 11.27,
  "hash": "f0ffc13525317cd9",
  "takes": [
    {"file": "s1_a.0.wav", "duration": 11.27, "score": 1.0,
     "heard": "In a platform game, you reach a campfire, …",
     "collapsed": ["the"], "rushed": ["reach"],
     "words": [["In", 0.08, 0.16], ["a", 0.16, 0.24], ["platform", 0.24, 0.8], "…"]}
  ],
  "picked": "s1_a.0.wav",
  "score": 1.0,
  "words": [["In", 0.08, 0.16], "…"]
}
```

| Field | Meaning |
|---|---|
| `duration` | length of the picked clip in seconds; `VoiceScene.voice` uses it as the clip's length |
| `hash` | the cache key (see above) |
| `takes[]` | every take: file, duration, and once scored: `score`, `heard` (transcript), `collapsed`, `rushed`, `words` |
| `picked` | the chosen take's file, or `null` until `--pick` has run |
| `score` | the chosen take's score |
| `words` | `[word, start_s, end_s]` for the clip in `audio/<key>.wav`; `VoiceScene.wait_word`/`beat` read it |

To see why a clip keeps failing, read its takes:

```bash
python3 -c "import json; m = json.load(open('projects/<slug>/audio/manifest.json')); \
[print(t['file'], t.get('score'), t.get('collapsed'), t.get('heard')) for t in m['s4_b']['takes']]"
```

## `NUMBERS`

Set it in the script's front matter, `numbers: {"999": "nine hundred ninety nine"}`, then run
`python3 tools/script.py build <slug>`. It does two jobs:

- **Gate:** digit strings listed there are allowed in narration (`tools/script.py`).
- **ASR:** when the recognizer writes digits or abbreviations ("999", "15th", "90s", "C++"), the mapping turns
  them back into words before scoring. Map what the recognizer *writes* to what was *said*:
  `{"15th": "fifteenth", "90s": "nineties"}`. A key that is a single token is easiest. Tokens are split on
  spaces, and `+` is stripped, so `C++` reaches the map as `c`.

Changing `numbers` doesn't change the audio hash, so nothing is re-synthesized. Re-check the clips with the
default mode, which re-transcribes them with the new forms:

```bash
PROJECT=<slug> tools/with-lock.sh gpu env HF_HUB_OFFLINE=1 .venv-asr/bin/python verify_voiceover.py s4_b
```

`--repick` won't help here, because it reuses the stored scores.

## `tools/voice.sh` and `tools/voice_guard.py`

```bash
PROJECT=<slug> tools/with-lock.sh gpu tools/voice.sh      # the voice step alone
python3 tools/voice_guard.py <slug>                       # the same, under the lock, restarting on a TTS stall
```

`tools/voice.sh`:
1. `generate_voiceover.py`: new or changed clips, one take each.
2. Up to 3 rounds of `verify_voiceover.py --pick`. Only `BAD` lines, their indented details and the
   `N/M clips match` summary are shown.
3. If a round fails, `generate_voiceover.py --add-take` (for the clips in `retake.txt`), then the next round.
   After the third round it prints `WARNING: still flagged after re-takes, using best take: <keys>` and
   carries on.
4. Prints `VOICE DONE`.

A failed clip is not an error for `render.sh`: the best take is used and the warning stays in the log. Read the
log after every voice run.

`--pick` only judges clips that have unpicked takes. A clip that still failed after the third round keeps its
best take as `picked`, so **the next `tools/voice.sh` run counts it among "already picked" and reports all clips
as matching**. Re-check those clips with the default mode, or re-word them.

`tools/voice_guard.py <slug>` exists because Qwen3-TTS sometimes runs away on a clip and never finishes
(`generate_voiceover.py` sets no token cap). It runs `tools/with-lock.sh gpu tools/voice.sh` with `PROJECT=<slug>`
and writes all output to `dev/voice-<slug>.log`, which it **empties at the start** of each run. Every 10 s it
checks whether the log has grown; waiting for the lock counts as progress. After 180 s without new output it kills
the `generate_voiceover.py` process, logs `[guard] stalled > 180 s: killed generate_voiceover.py` and runs again.
Finished clips are cached, so only the stuck clip is redone. It makes up to 8 attempts. It stops after an attempt
that ends with `VOICE DONE` and wasn't killed, writes `[guard] done` and exits 0. If every attempt fails, it writes
`[guard] gave up after 8 attempts` and exits 1. If the same clip hangs twice, reword it (long "first… second…
third…" lists are the usual cause).

To wait for it from another shell or an agent, use one background loop that ends on the guard's final marker:

```bash
python3 tools/voice_guard.py <slug> &
until grep -qE '\[guard\] (done|gave up)|Traceback' dev/voice-<slug>.log 2>/dev/null; do sleep 30; done
```

Don't wait on `stalled`: the guard logs it and then retries, so the run isn't over.

## Rewording strategies (tested)

Change the wording only after a clip failed its re-takes. Keep the meaning, and record old → new in
`progress.md`.

| Symptom | What works |
|---|---|
| A short word at the end of a clause collapses ("overrides", "writes", "home", "name") | Put another word after it, or restructure. Don't swap in another clause-final verb. |
| Every take scores 0.85–0.96 with the same diff and no collapsed words | The ASR writes digits, suffixes or symbols ("fifteenth" → "15th", "ten" → "10", "C plus plus" → "C++"). Add the form to `numbers:`, or reword. Stop re-taking after 3 identical scores. |
| Single letters and maths ("t", "log m", "S sub i") | Say the role ("the target", "the distance from the source") and keep the symbol on screen |
| "X dot Y" call chains | Describe the path: "It starts at the order, gets its customer, then the address" |
| Two-word numbers ("ninety nine") | Prefer single-word numbers, or map the digits in `numbers:` |
| "wait" heard as "weight", "a" for "the", "shipped" for "ship" | Normal substitutions: re-take first, reword only if it repeats |
| A clip hangs twice | Shorten it, and break up lists and repeated phrases |

More cases, each with its cause, are in `LEARNINGS.md` ("Voiceover quality", "Voiceover verification", "Audio
and voiceover errors", "Voice (TTS) and ASR").

## Voice cloning (optional)

`voices/voice-clone-guide.md` explains how to record your own voice and clone it with the **Base** model,
`Qwen/Qwen3-TTS-12Hz-1.7B-Base` (about 4 GB). It covers the room, the microphone, levels, a reference passage
that contains every English sound twice, and the model parameters. Only clone your own voice, or a voice whose
owner gave explicit permission.

| File | Purpose |
|---|---|
| `voices/voice-clone-guide.md` | recording setup, Audacity settings, delivery, the passage, parameters, troubleshooting, a hand-back form |
| `voices/reference_passage.txt` | the reference passage (its exact transcript is the `ref_text`) |
| `voices/phoneme_check.py` | `.venv/bin/python voices/phoneme_check.py <passage.txt>`: which of the 39 ARPAbet phonemes a passage covers (uses `cmudict`, installed in `.venv`) |
| `voices/denoise_ref.py` | `.venv-tts/bin/python voices/denoise_ref.py <in.wav> <out.wav> [strength 0-1]`: high-pass, low-pass and spectral noise reduction of a reference |
| `voices/clone_test.py` | generates three test lines with the Base model and `create_voice_clone_prompt` (needs updating: it still imports the removed `lesson.py`) |

Key differences from CustomVoice: the Base model takes no `instruct` (the style comes from the recording),
`ref_text` must match the recording word for word, and the clone prompt is built once and reused for every
line. `generate_voiceover.py` only calls `generate_custom_voice`, so using a clone for a whole project needs a
code change. See [extending.md](extending.md), "Another voice". Recordings (`voices/*.wav`) are gitignored.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `OfflineModeIsEnabled` or a download attempt | the model isn't in the local cache | download it once (see "Models") |
| `Set PROJECT=<slug> …` or `No projects/<slug>/narration.py` | no slug, or `narration.py` not built yet | `python3 tools/script.py build <slug>` |
| "SoX could not be found", "flash-attn is not installed" | optional dependencies | harmless; `sox` is in the Nix shell if you want the warning gone |
| `[with-lock] waiting for 'gpu' (held by pid …)` | another job is using the models | wait; never delete a lock you don't hold |
| No new `[n/N] key: …` line for minutes | TTS runaway | use `tools/voice_guard.py`, or stop your own run and reword the clip |
| `BAD` with `collapsed:` | a swallowed content word | re-take (automatic); reword after it repeats |
| `BAD` with the same score on every take | ASR spelling (digits, acronyms) | `numbers:` or reword |
| `KeyError` in `--add-take` | the clip has no manifest entry yet | run `generate_voiceover.py` for it first |
| A beat lands at the wrong moment | the cue word isn't in the aligned words (for example the aligner split a hyphenated word) | `VoiceScene` falls back to the word's position in the text. Run `verify_voiceover.py --words <key>`, or choose a different cue word. |
| Audio drops at scene changes on an iPhone | old masters stitched without `aresample=async=1` | re-stitch with `tools/restitch.sh` (see [export.md](export.md)) |
