---
name: voice-troubleshooting
description: Fix narration problems in the Qwen3-TTS + Qwen3-ASR voice step. Load when a voice run (tools/voice.sh, tools/voice_guard.py, render.sh step 1) prints BAD, "collapsed:" or "still flagged after re-takes", when a clip hangs with no new [n/N] line, when the gpu lock is busy, when ASR writes digits ("15th", "10%", "C++") for spoken words, or before writing narration with numbers, maths or code names.
---

# Voice troubleshooting

The voice step synthesizes each changed clip once (Qwen3-TTS 1.7B CustomVoice, speaker `aiden`), transcribes it
(Qwen3-ASR 1.7B), aligns the *script* text to the audio (Qwen3-ForcedAligner 0.6B), picks the best take and re-takes
failures. You can't listen to the audio: judge it by the transcript, the aligner timings and measurements, and hand
the user a short file when a judgement needs ears.

```
generate_voiceover.py (.venv-tts) ─► verify_voiceover.py --pick (.venv-asr) ─► re-take failures (--add-take), up to 2 rounds
```

## Checklist (prevents most failures)

1. **Run it guarded and locked:** `python3 tools/voice_guard.py <slug>` (log: `dev/voice-<slug>.log`, ends with
   `VOICE DONE`). It wraps `PROJECT=<slug> tools/with-lock.sh gpu tools/voice.sh` and kills a TTS stall after 180 s.
2. **Wait on the final marker only**, in one background command:
   `until grep -qE '\[guard\] (done|gave up)|Traceback' dev/voice-<slug>.log; do sleep 30; done`.
   Not on `clips match` (it prints after the first verify pass, while re-takes still run), and not with
   `pgrep -f "<the command>"` (it matches the watcher's own command line).
3. **Write for the recognizer from the start:** numbers as single words ("fifty", not "fifty five" if avoidable),
   ordinals in full ("the fifth signal"), no symbols or digits (`tools/script.py check` fails them), code chains in
   plain speech, maths by role ("the distance from the source", not "d sub i").
4. **A flagged clip that scores the same on every take is the recognizer, not the voice.** Read the diff first; fix
   with `numbers:` or a reword. **Stop re-taking after 3 identical scores.**
5. **Reword, don't loosen the verifier.** Keep the line's meaning, change only the failing phrase, and record
   old → new in `projects/<slug>/progress.md`. Edit `script.md`, then `python3 tools/script.py build <slug>`
   (never edit `narration.py`); only changed clips are re-synthesized (cache key = text + voice + settings).
6. **Before generating audio, check the length:** narration seconds ≈ words / 2.57 (Aiden ≈ 154 wpm); the finished
   video runs 7–9 % longer. 7.5–8.5 min ≈ 1,150–1,250 words; 8–10 min ≈ 1,150–1,400. Budget against the user's
   floor, not the middle.

## Reading a failure

| What you see | What it means | Do this |
|---|---|---|
| `BAD s3_b [0.912 c0 r0 \| 0.912 c0 r0 \| …]` with a `replace: 'x' -> 'y'` line | Transcript differs; identical scores across takes = normalisation or a mishearing | `grep -A4 "^BAD" dev/voice-<slug>.log`; add the spoken form to `numbers:` or reword |
| `collapsed: overrides` | A content word aligned to 0 ms: swallowed (strong signal) | Re-take once; if it repeats, reword (see table below) |
| `r1`, `r2` in the summary | Words above 30 letters/s: rushed (weak signal) | Usually fine if the transcript passes |
| `WARNING: still flagged after re-takes, using best take` | 2 re-take rounds failed; the build continues with the best take | Read the takes, then `numbers:` or reword |
| No new `[n/N]` line for > 10 min | TTS runaway (no `max_new_tokens` cap in `generate_voiceover.py`) | `tools/voice_guard.py` restarts it; after two hangs on the same clip, reword it (it was a long "first… second… third…" list) |
| `[with-lock] waiting for 'gpu' (held by pid …)` | Another job holds the lock | Do GPU-free work meanwhile (see `render-qa`); never kill the holder |

Inspect every take of one clip:

```bash
cd <repo> && .venv/bin/python -c "import json; t=json.load(open('projects/<slug>/audio/manifest.json'))['s3_b']['takes']; [print(x['file'], x['score'], x['collapsed'], x['rushed'], x['heard']) for x in t]"
```

Other verifier commands (all `HF_HUB_OFFLINE=1 PROJECT=<slug> tools/with-lock.sh gpu .venv-asr/bin/python verify_voiceover.py …`):
no flag = re-check every clip; `--repick` = re-rank all takes from stored scores (after a rule change, no
re-transcribing); `--words` = refresh word timings in the manifest (used by `self.beat` / `wait_word`).
Extra takes by hand: `HF_HUB_OFFLINE=1 PROJECT=<slug> tools/with-lock.sh gpu .venv-tts/bin/python generate_voiceover.py --add-take <keys>`
(no keys = the clips in `audio/retake.txt`), then `verify_voiceover.py --pick`.

## The `numbers:` map (no re-synthesis needed)

The check scores letters only, at character level, with spoken forms substituted (threshold 0.97). When ASR writes
a digit, suffix or other spelling of a correctly spoken word, add it to the script's front matter and rebuild.
Keys are what the ASR writes (lowercase, punctuation stripped), values are the words in the script; the map is
applied to both sides. `%` and `$` are already expanded (`10%` → `10 percent`), so only the digit needs an entry:

```yaml
numbers: {"15th": "fifteenth", "90s": "nineties", "50": "fifty", "10": "ten", "5000": "five thousand", "neighbor": "neighbour"}
```

Seen so far: "fifteenth" → 15th, "nineties" → 90s, "ten" → 10, "fourteen" → 14, "ten percent" → 10%, "five thousand" →
5000, UK → US spellings ("neighbour" → "neighbor"). A mishearing of a name ("EBITDA" → "ibadah", "Brightloaf's" →
"bread loaf's", "C plus plus" → "C++", "root" → "route") can't be mapped reliably: if it's identical across 3 takes
with no collapsed words, accept it and note it, or avoid the name in narration (keep it on screen).

## Rewording rules

- **Clause-final short words collapse** (verbs and nouns: "overrides", "writes", "home", "name", "do", "are").
  Put another word after them or restructure. Don't swap in another clause-final verb (a rewrite once moved the
  collapse from "overrides" to "writes").
- **Contractions and "there are"** slur ("types're"): "the types are fixed" → "the list of types stays fixed";
  "If there are only two…" → "If you only have two…".
- **Soft consonants in short clips**: "callers" → "collars", "And five" → "n5", "simply" swallowed.
- **Spoken code**: "X dot Y" merges into one word; "dot get customer, dot get address" → "It starts at the order,
  gets its customer, then the address, and then the zip code".
- **Fragile**: single letters, "sub i", decimals, "isn't", "wait" (heard as "weight"), two-word numbers.
- Reword after the **first** failed round when the flagged word is a single letter, a short verb or "are";
  otherwise re-take first ("a" for "the", "shipped" for "ship" are normal substitutions that usually pass on a re-take).

More tested rewrites and the reasons behind the verifier's rules: `references/asr-and-tts-details.md`.

## Locks and processes

- `tools/with-lock.sh gpu …` around every TTS, ASR and `render.sh` run: one model fits in memory at a time on a
  24 GB machine. The lock is `/tmp/manim-anything-lock-gpu/` (`pid` and `what` files inside); a stale lock (dead PID)
  breaks itself.
- **The lock is not a queue**: whichever waiter grabs it next runs first.
- Find the holder with `cat /tmp/manim-anything-lock-gpu/*` and `ps -E | grep PROJECT=`. Never kill a process you
  didn't start, never delete a lock you don't hold, and don't look for a workaround after a denied command.
- A restart of the agent host stops background shell tasks, but a `render.sh` already running keeps going and keeps
  the lock. Check for it before starting a duplicate.

## Related

- Script format, `numbers:` front matter and the quality gate: `writing-engine` skill.
- Sync of visuals to cue words and OVERRUN: `manim-scene-craft` skill.
