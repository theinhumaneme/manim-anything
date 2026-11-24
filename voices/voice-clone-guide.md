# Voice clone guide (Qwen3-TTS Base)

Everything needed to turn a short recording of **your own voice** into the narrator for these
lessons. Fill in the block in §6 and hand it back; the pipeline does the rest.

> Only clone your own voice, or a voice whose owner gave explicit permission. These videos get
> published.

---

## 1. Recording setup

| Setting | Target | Why |
|---|---|---|
| **Room** | Quiet and *dead*: a closet full of clothes, or a small carpeted room with curtains. No fans, AC, fridge hum, traffic. | The clone copies the room: echo and hiss end up in every generated line. |
| **Microphone** | USB/XLR condenser or dynamic mic. A phone works if it's in a quiet room, held still, mic toward you. | Clarity matters more than price. |
| **Distance** | 15–20 cm (a hand-span) from the mic, slightly off-axis, with a pop filter if you have one | Avoids plosive pops (*p*, *b*) and boomy proximity bass. |
| **Format** | **WAV, mono, 48 kHz (or 44.1 kHz), 24-bit** (16-bit is fine) | Lossless. The model resamples internally (to 24 kHz). Never MP3/AAC. |
| **Level** | Peaks around **-6 dBFS** (never above -3), speech averaging about -18 dBFS | Loud enough to be clean, never clipped. |
| **Noise floor** | Below **-60 dBFS** in the pauses | Hiss in the reference gets cloned. |
| **Processing** | **None**: turn off noise suppression, auto-gain (AGC), compression, EQ, reverb, "voice isolation", Zoom/Teams filters | Processed audio sounds artificial when cloned. |
| **Length** | **about 24 seconds**: the full passage in §3, plus ~0.3 s of silence at each end | Long enough to contain every English sound twice, short enough to stay consistent. |
| **Takes** | Record the passage **3 times**; keep the cleanest | Small slips are easier to replace than fix. |

### Audacity settings (macOS)

**One-time setup**

| Where | Setting | Value |
|---|---|---|
| macOS *System Settings › Privacy & Security › Microphone* | Audacity | **On** (otherwise it records silence) |
| macOS *Control Center › Mic Mode* (appears while recording) | Mic mode | **Standard** (not *Voice Isolation* / *Wide Spectrum*: those are processing) |
| Audacity *Settings › Audio Settings* | Host | **Core Audio** |
| | Recording device | your microphone (not "MacBook Pro Microphone" if you have a better one) |
| | Recording channels | **1 (Mono)** |
| | Project sample rate | **48000 Hz** |
| | Default sample format | **32-bit float** (headroom while editing; exported as 24-bit) |
| Audacity *Settings › Recording* | Sound-activated recording | **Off** |
| | Automated recording level adjustment (older versions: *Transport › Transport Options*) | **Off** |
| Audacity *Settings › Interface* | Meter range | **-60 dB** (so you can read the noise floor) |
| Mic / audio-interface gain knob (or *Audio MIDI Setup › Input*) | Input level | set so your loudest words peak around **-6 dB** on Audacity's meter |

**Recording**

1. Click the **recording meter** and *Start Monitoring*; read a line loudly. Adjust the gain until
   peaks sit around -6 dB and never reach the red (-3 dB or higher).
2. Press **Record**, stay silent for about **3 s** (room tone, used to check the noise floor), then read
   the passage. Record **3 takes** on separate tracks or files.
3. Don't apply any effects while recording. Leave *Effect* menu items alone.

**Checking a take** (all non-destructive)

- Select the 3 s of room tone → *Analyze › Measure RMS*: should be **below -60 dB**. Higher means
  hiss or hum: fix the room or move the mic, then re-record. Don't use Noise Reduction.
- Select the speech → *Analyze › Measure RMS*: about **-20 to -16 dB** is ideal.
- *View › Show Clipping* (or *Settings › Tracks*): there must be **no red clipping marks**.

**Allowed edits (gain only)**

- Trim to the passage plus **about 0.3 s** of silence at each end (delete the room tone).
- Optional: *Effect › Volume and Compression › Normalize* → *Remove DC offset* on,
  *Normalize peak amplitude to* **-3 dB**. This only changes gain, so it's fine.
- **Not allowed:** Noise Reduction, Compressor, Limiter, EQ / Filter Curve, Loudness
  Normalization with a limiter, De-esser, reverb, or any "voice enhance" plugin.

**Export**

*File › Export Audio…* → **Export to computer**:

| Field | Value |
|---|---|
| Format | **WAV (Microsoft)** |
| Channels | **Mono** |
| Sample rate | **48000 Hz** |
| Encoding | **Signed 24-bit PCM** |
| File name | `voices/me.wav` (WAVs are gitignored, so it never gets committed) |
| Metadata dialog | leave empty → OK |

## 2. Delivery: the clone copies *how* you speak

The Base model has **no style instruction**. The reference recording *is* the style, so read it
exactly the way you want the videos to sound:

- **Tone:** a friendly tech educator: warm, curious, clear. Smile slightly; it lifts the voice.
- **Pace:** about **160 words per minute**, the same as the current narration (2.7 words/s).
  The clone inherits your pace, so don't rush.
- **Enunciation:** finish every word, especially endings (*-ed, -s, -t*). Don't swallow small
  words. (Swallowed words were the main TTS problem we fixed.)
- **Pitch:** natural variation, with a real rising question and a falling statement.
- **Avoid:** whispering, laughing, sighs, mouth clicks, coughs, long "umm"s, background voices,
  reading too monotone (the clone becomes flat) or too theatrical (every line gets dramatic).
- Stay **consistent between takes**: same distance, same energy, same time of day if possible.

## 3. The reference passage: every English sound, at least twice

The clone learns how **you** produce each speech sound from the reference. A sound it never
hears gets guessed, so the passage below covers **all 39 phonemes of General American English**
(the CMU/ARPAbet set: 15 vowels and diphthongs, 24 consonants), **each at least twice**, in the
lessons' explainer tone. It is 64 words, about **24 seconds** at the narration pace.
(Checked against the CMU Pronouncing Dictionary with `voices/phoneme_check.py`.)

**Read this, exactly:**

> Here's a vending machine with exactly one button. Push it, and you might get a cheese snack,
> a polite message, or your coin back. How should the yellow light change? Judge for yourself:
> the usual measure is a timer, though it's a little boring. Thoughtful developers enjoy good
> choices, and now and then they toy with each cartridge, three times or not at all.

**Where each sound is** (say these words fully; they carry the rarer sounds):

| Sound | As in | Found in the passage |
|---|---|---|
| **Vowels** | | |
| /iː/ IY | cheese | machine, cheese |
| /ɪ/ IH | it | with, it, little |
| /eɪ/ EY | change | change, they |
| /ɛ/ EH | get | exactly, get, message, yellow, measure, developers, then, each |
| /æ/ AE | back | exactly, snack, back, and |
| /ɑː/ AA | not | cartridge, not |
| /ɔː/ AO | thought | thoughtful, or, boring, all |
| /oʊ/ OW | though | yellow, though |
| /ʊ/ UH | good | should, good |
| /uː/ UW | you | you, usual |
| /ʌ/ AH | button | one, button, judge, a |
| /ɝ/ ER | yourself | yourself, timer, developers |
| /aɪ/ AY | light | might, polite, light, timer, times |
| /aʊ/ AW | how | how, now |
| /ɔɪ/ OY | coin | coin, enjoy, choices, toy |
| **Consonants** | | |
| /p b/ P B | push · button | push, polite · button, back, boring |
| /t d/ T D | timer · judge | it, get, light, timer · developers, good, cartridge |
| /k g/ K G | coin · good | exactly, snack, coin, back · get, good |
| /f v/ F V | yourself · vending | yourself, thoughtful · vending, developers |
| /θ ð/ TH DH | three · the | thoughtful, three · the, though, then, they |
| /s z/ S Z | snack · here's | snack, choices · here's, is, times |
| /ʃ ʒ/ SH ZH | push · measure | machine, push, should · usual, measure |
| /tʃ dʒ/ CH JH | cheese · judge | cheese, change, each, choices · judge, message, cartridge |
| /h/ HH | how | here's, how |
| /m n ŋ/ M N NG | might · one · vending | machine, might, timer · one, button, coin · vending, boring |
| /l r/ L R | light · three | light, yellow, polite · here's, cartridge, three |
| /w j/ W Y | with · yellow | with, one · yellow, you, usual |

**Reading tips for this passage**

- Keep the two questions **rising** ("How should the yellow light change?") and the last sentence
  **falling**: the model learns your intonation range from these.
- Don't drop endings: *exactly*, *cartridge*, *thoughtful*, *times*, *at all*.
- Natural pauses at commas and colons (about 0.3 s), slightly longer at full stops.
- If you stumble, re-read the **whole** passage; don't splice takes.

If you change any word while reading, update the transcript to match **exactly** what you said.
`ref_text` must be word-for-word, because the model aligns it with the audio (ICL mode). I'll
double-check it with Qwen3-ASR and re-run the phoneme check on the final transcript.

## 4. Model parameters we'll use

| Parameter | Value | What it does / when to change |
|---|---|---|
| model | `Qwen/Qwen3-TTS-12Hz-1.7B-Base` | The voice-clone model (≈4 GB one-time download). Keep 1.7B: the 0.6B makes more slips. |
| `device_map` / `dtype` / `attn_implementation` | `mps` / `bfloat16` / `sdpa` | Apple-GPU settings already proven in this project. |
| `ref_audio` | `voices/<name>.wav` | Your best take. |
| `ref_text` | exact transcript (§3) | Required for ICL mode (best quality). |
| `x_vector_only_mode` | **`False`** | `True` uses only a speaker embedding (no transcript needed) but clones less accurately. |
| `create_voice_clone_prompt(...)` | built once, reused for all 56 lines | Same voice every line; faster. |
| `language` | `English` | |
| `temperature` | **0.6** | Variation. Raise to 0.7 if it sounds flat or robotic; lower to 0.5 if words get mumbled. |
| `top_p` | **0.85** | Cuts unlikely sounds. Lower (0.8) also reduces mumbling. |
| `top_k` | 50 | Leave as is. |
| `repetition_penalty` | 1.05 | Raise to 1.1 only if words or syllables repeat. |
| `subtalker_temperature` / `subtalker_top_p` / `subtalker_top_k` | 0.6 / 0.85 / 50 | Same idea for the fine acoustic detail; keep them matched to the main values. |
| `max_new_tokens` | default (2048 ≈ 160 s of speech) | Plenty for our lines (longest is about 16 s). |
| takes | 1 per line + automatic re-takes | `verify_voiceover.py` (Qwen3-ASR + forced aligner) re-takes only flagged lines. |
| post-processing | trim at -55 dB (keep 80 ms head / 150 ms tail), loudness to **-20 dBFS RMS**, peak ≤ 0.95 | Same as today, so the clone slots into the existing videos' levels. |
| `instruct` | **not supported** by Base | Style comes from the reference (§2). |

## 5. Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| Doesn't sound like you | Reference too short, noisy, or processed; transcript mismatch | Full §3 passage, quieter room, all processing off, exact `ref_text` |
| Hiss, hum or room echo in every line | Present in the reference | Re-record (closet trick); don't "denoise" afterwards |
| Too fast or rushed | Reference read quickly | Re-record at a calmer pace |
| Flat, monotone | Monotone reference, or temperature too low | More expressive read; try temperature 0.7 |
| Mumbled or swallowed words | Sampling too random | temperature 0.5, top_p 0.8 (the verifier also re-takes these) |
| One sound is off (e.g. *th*, *zh* in "measure") | Under-represented or rushed in the reference | Re-read the passage, giving the words in the §3 table their full sound |
| Identifiers mispronounced | Camel-case code names | Narration already uses spoken forms ("has coin state"); add more if needed |
| Pops or harsh *s* sounds | Mic too close or on-axis | 15–20 cm, slightly off-axis, pop filter |
| Volume jumps between lines | Uneven reference level | Keep peaks near -6 dBFS; post-processing evens the rest |

## 6. Fill this in and hand it back

```yaml
voice_name: me                       # used for the file name and the cache fingerprint
ref_audio: voices/me.wav             # mono WAV, ~24 s, peaks around -6 dBFS
ref_text: >-
  Here's a vending machine with exactly one button. Push it, and you might get a cheese snack,
  a polite message, or your coin back. How should the yellow light change? Judge for yourself:
  the usual measure is a timer, though it's a little boring. Thoughtful developers enjoy good
  choices, and now and then they toy with each cartridge, three times or not at all.
script_used: phoneme-passage          # or "custom" (then re-run the phoneme check)
language: English
recording_device: ""                 # e.g. "Shure MV7, 15 cm, closet"
consent: "This is my own voice."     # or the owner's written permission
notes: ""                            # anything you want to sound different from the reference
```

## 7. Checklist before sending

- [ ] Quiet room, nothing humming; all noise suppression / auto-gain off
- [ ] WAV, mono, 48 kHz (or 44.1), 24- or 16-bit
- [ ] The whole §3 passage (~24 s), ~0.3 s silence at both ends, no clipping (peaks ≤ -3 dBFS)
- [ ] Read at a calm explainer pace, every word finished
- [ ] `ref_text` matches what you actually said, word for word
- [ ] Kept the best of 3 takes

When you send it, I'll check the levels, noise floor and transcript automatically. Then I'll clone
2–3 lines at 480p-style "test" scale for you to listen to before regenerating everything.
