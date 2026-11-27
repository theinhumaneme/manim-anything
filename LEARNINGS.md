# Learnings: what went wrong, why, and the fix that stuck

Errors hit while building videos with this pipeline (ManimCE + Qwen3-TTS + Qwen3-ASR), what caused them, and the
fix that worked. Read it before changing the pipeline or starting a new kind of video. Each entry is dated history:
some refer to projects that are no longer in the repo (kept as worked examples of a problem), and the paths in old
entries may say `lessons/<slug>/` (now `projects/<slug>/`), `LESSON=` (now `PROJECT=`), `<slug>_<res>.mp4` at the root
(now `renders/`), `lesson-worker` (now `project-worker`), `dev/voice_guard.py` (now `tools/voice_guard.py`) or the lock
`/tmp/lesson-studio-lock-*` (now `/tmp/manim-anything-lock-*`).

> **The visual style is the house style "annotated notes"** (rules in `docs/style.md`, built into `components.py`).
> A few early sections describe the slate theme it replaced on 2026-11-24 (Visual theme, the slate/navy compression
> test, `Indicate` notes); they're kept as the record of that change. Everything else applies as written.

---

## Pipeline at a glance

```
narration.py ──► generate_voiceover.py (.venv-tts, Qwen3-TTS 1.7B, 1 take/line + auto re-takes)
             ──► verify_voiceover.py --pick (.venv-asr, Qwen3-ASR 1.7B + ForcedAligner 0.6B)
             ──► lessons/<slug>/video.py scenes (.venv, ManimCE) ──► ffmpeg concat ──► <slug>_<res>.mp4
```

Paths are per lesson (`lessons/<slug>/…`, `LESSON=<slug> ./render.sh`); the tables below
were written for the State pattern lesson and still apply. `./render.sh [l|m|h|k]` runs all of it (default `k` = 4K; test with `l`). Only changed narration lines are re-synthesized.

---

## Environment & models

| Problem | Cause | Fix |
|---|---|---|
| Dependency clashes | `qwen-tts`, `qwen-asr` and `manim` pin different libs (`transformers`, etc.) | Three venvs: `.venv` (manim), `.venv-tts`, `.venv-asr`. Never merge them. |
| `OfflineModeIsEnabled` loading Qwen3-TTS with `HF_HUB_OFFLINE=1` | `transformers` calls `model_info()` on the Hub when given a repo id (mistral-regex patch) | Pass the **local snapshot path** (`snapshot_download(id, local_files_only=True)`). See `resolve_model()`. |
| "SoX could not be found" / "flash-attn is not installed" | Optional deps | Harmless warnings on macOS. Use `attn_implementation="sdpa"`, `device_map="mps"`, `dtype=torch.bfloat16`. |
| `faster-whisper` crashed (`av.open(... metadata_errors)`) | PyAV version mismatch | Moot: use **qwen-asr** (user preference). Don't add Whisper back. |
| Speed (M4 Pro, MPS) | n/a | TTS ≈ real time (~1 s compute per 1 s audio). ASR + aligner on 168 takes ≈ 3–4 min. 10.5-min video, 9 scenes in parallel: 1080p60 ≈ 2 min, **4K 2160p60 ≈ 4 m 47 s** (90 MB); 480p ≈ 1 min. |

## Voiceover quality (TTS)

| Problem | Cause | Fix |
|---|---|---|
| **Words slurred / swallowed** ("Once *do* you see…") | Checkpoint default sampling is very random: `temperature=0.9, top_p=1.0` (also for the sub-talker) | `GEN_KWARGS`: `temperature=0.6, top_p=0.85` and `subtalker_temperature=0.6, subtalker_top_p=0.85`. Instruct adds "Enunciate every word clearly…". |
| Clip edges cut quiet word endings | Silence trim at -45 dB with a 60 ms margin was too aggressive | RMS-envelope trim at **-55 dB**, keep 80 ms head / **150 ms tail**, 10 ms fades. |
| One bad take ruins a line | Sampling is stochastic | **1 take per line**, and the verifier flags bad lines for automatic re-takes (`--add-take`, next seed `seed + 1000*i`), up to 2 rounds. (A one-off 3-takes-per-line run measured the first take clean for 95% of lines.) |
| 1.7B vs 0.6B TTS | Question raised | Mumbling came from sampling, not model size; 0.6B tends to make *more* slips. Keep 1.7B (`QWEN_TTS_MODEL` env var switches it if you want an A/B). |

## Voiceover verification (ASR)

| Problem | Cause | Fix |
|---|---|---|
| **ASR said 56/56 OK, but the user heard mumbled words** | Qwen3-ASR's language model "repairs" slurred speech, so transcripts still match | Also run **Qwen3-ForcedAligner-0.6B** on the *script* text. A word aligned to **0 ms** = collapsed/swallowed (strong signal). letters/second > 30 = rushed (weak signal). |
| Aligner flags every short word | Aligner resolution is **80 ms** (12.5 Hz) | Only 0 ms counts as collapsed, and short function words (*a, the, to…*) are ignored even at 0 ms (see below). |
| False errors for "30" vs "thirty", "life cycles" vs "lifecycles" | Word-level diff | Score at **character level on letters only**, numbers spelled out (`NUMBERS` map). Threshold 0.97. |
| Take ranking | n/a | Rank: transcript passes → fewest collapsed → fewest rushed → highest score. A clip fails if its best take still has a collapsed word. |

## Manim gotchas (ManimCE 0.22)

| Problem | Cause | Fix |
|---|---|---|
| **Button grew 25% on every press** | Chaining `.animate` calls in `Succession` captures targets at *build* time: `scale(0.8)` then `scale(1.25)` both apply to the original size | Single animation with `rate_func=there_and_back` (`VendingMachine.press()`). Never chain `.animate` steps meant to "undo" each other. |
| Text vanished / boxes turned solid after `Indicate(box)` | Animating a sub-mobject re-adds it at the top of the scene (covering its text); `Indicate(color=…)` also recolors the fill | `Indicate` the **whole group** (`Indicate(VGroup(lcd, lcd_text))`), or use `Circumscribe` for outlines. |
| `TypeError: Only values of type VMobject can be added…` | `VGroup(*self.mobjects)` (scene contains non-VMobjects) | Use `Group(*self.mobjects)`. |
| Ghost copies of old code lines | `FadeIn(line)` adds submobjects as separate top-level mobjects; `self.remove(block)` doesn't remove them | After a code morph: `self.remove(old, old.bg, old.text, *old.lines)`. |
| `FileNotFoundError: media/texts/…svg` | Parallel renders racing on the shared text-SVG cache | `render.sh` staggers scene launches by 2 s. Recurred twice before that fix. |
| Code indentation lost / per-line access | `Text` drops leading whitespace; glyph lists skip whitespace | `CodeBlock` renders all code as **one MarkupText** (exact layout) and splits glyphs per line by counting non-whitespace chars. Ligatures disabled (`font_features="liga=0,calt=0"`) so glyph counts match. Plain-`Text` logs indent manually by char width. |
| Machine pushed off-screen | `move_to` centers the *whole* group, including the side cartridge slot | Position by the body: `vm.shift(target - vm.body.get_center())`. |
| LCD text too big on scaled machines | Text built at fixed size | Scale LCD text by `lcd.width / 2.8`. |
| Labels overlapping (Scene 3 list) | Manual `shift` hacks | Build (title, desc) pairs as `VGroup`s and `arrange(DOWN)`. |
| Dashed "same button" lines crossing the artwork | Lines from one label to three buttons | Rings around each button + "=" signs in the gaps. Never draw connectors across illustrations. |
| `set_opacity` on a node made fills solid | `set_opacity` sets fill too | Use `focus()`/`unfocus()` (fade + Restore); otherwise dim with `set_stroke(opacity=…)` + `set_fill(opacity=…)` separately. |

## Fonts (user preference)

- **Open Sans** for all regular content; **JetBrains Mono only for code** (code blocks, call log, identifiers/method names, UML, `insertCoin()`-style edge labels). The LCD display stays monospace for its look.
- Fonts live in `fonts/` and are registered with `manimpango.register_font()` in `components.py`. `T()` = Open Sans, `C()` = JetBrains Mono, `A()` = auto (code font if the string looks like code).
- The `googlefonts/opensans` repo has no `Medium` weight; Regular / SemiBold / Bold are enough.

## Output & review

- **The stitched MP4 disappeared once** right after rendering (cause outside this pipeline: check Trash / sync tools). Recover in seconds by re-running the concat step from `media/<slug>/videos/video/<res>/*.mp4`.
- Visual QA: build contact sheets with `ffmpeg -vf "fps=1/N,scale=427:-1,tile=4x4"` per scene (from the 480p renders) and review them before the final render.
- Poster frame for the site: pick the **title card**, not a fixed timestamp (00:00:20 or 00:00:44 landed on Scene 2). Grab 2–3 candidates, look, then export at 1920px wide.
- Verify a "flat background" numerically: sample corner/center pixels of a 4K frame; all must match (`#0E1A2B` → RGB 14, 25, 42).
- Debug sync: `VOICE_DEBUG=1 manim …` prints each clip's start, length and animation time (flags `OVERRUN`).
- Quote shell args carefully in loops: a `set -- $t` + `-ss "$2"` mix-up broke frame grabs once; use a small function instead.
- **Audio cut out at scene changes on iPhone (WhatsApp share); Android was fine** (2026-11-24). Cause: each
  scene's audio ends 1.7–3.2 s before its video (silent fade-out), and the plain concat re-encode stored each
  gap as **one AAC packet with a ~2 s duration** holding ~21 ms of sound. Timestamp-aware players (Android,
  VLC, ffmpeg) play it correctly; Apple's AVFoundation cuts the audio there. The clips, Manim's mixing and
  every scene file were intact (checked by cross-correlating all 76 Kosaraju clips). Fix: the concat in
  `render.sh` and `tools/restitch.sh` now uses `-af aresample=async=1:first_pts=0`, which writes real
  silence into the gaps. Check a master: `ffprobe -select_streams a:0 -show_entries packet=duration_time`
  must show no packet > 0.05 s. All 13 masters were re-stitched (feature-envy and shotgun-surgery had
  stale 4K scenes, so their masters were fixed in place: video copied, audio re-encoded with the same filter;
  originals in `dev/master-backup/`). YouTube uploads made before this fix may still carry the problem.

## Visual theme (v1 history; current style is v2, see `docs/style.md`)

- The first version used `#1C1C1C` + a Monokai-olive code panel, which read as "terminal theme". Switched to a **blueprint** look: flat navy `#0E1A2B` and a faint drafting grid (0.5-unit minor lines at 3.5% alpha, 2-unit major lines at 7%). **No vignette or gradient**: the first version's soft vignette showed visible oval bands (8-bit quantization amplified by H.264), and the user wants a constant, consistent background. Code panels `#0A1322`, cards `#17263C`, dim text `#8FA3BF`, comments `#7F93AD`.
- The grid is baked into a PNG (`blueprint_background()`) and set as `camera.background_image` + `init_background()`, so scene-wide `FadeOut(*self.mobjects)` never removes it. It is generated at the exact pixel size (Manim crops rather than scales backgrounds); the filename includes the colors and size, so theme changes regenerate it.

## Take strategy (cost vs. robustness)

- The full 3-takes-per-line regeneration was a **one-off**, needed because changing the sampling settings invalidated every cached clip.
- Steady state: **1 take per new/edited line**; `verify_voiceover.py --pick` writes failures to `audio/retake.txt`; `render.sh` runs `generate_voiceover.py --add-take` for just those lines (next seed) and re-checks only the new takes, up to 2 rounds, then warns and uses the best take rather than failing the build.
- Unchanged lines are cached by a hash of text + voice + generation settings, so edits cost about 1 minute, not a full regeneration.

## Aligner false positives (function words)

- The first best-of-3 pick flagged 13 lines whose transcripts were 100% correct: every "collapsed"
  word was a short unstressed function word (*a*, *to*, *the*). Those naturally blend into their
  neighbours and get 0 ms at the aligner's 80 ms resolution. **Fix:** `FUNCTION_WORDS` are ignored
  for the collapsed check (`significant()` in `verify_voiceover.py`); content words such as "you"
  still count. `--repick` re-ranks all takes from stored scores without re-transcribing.
- Measured after the fix: the **first take was clean for 53/56 lines (95%)**, which confirms the
  1-take + auto-retake default. The Example 2 line `s7_e` ("Once you see this shape…") again had
  a swallowed word in take 0, and the picker chose a clean take.

## Render efficiency

- Several full-video re-renders this session ran at 1080p/4K just to check small fixes. Rule (user):
  **all testing at 480p** (`-ql`, `./render.sh l`), and **one final 4K export** (`./render.sh`) at the
  end. 4K costs about 8× the 480p render time and adds nothing to a layout/timing check.

## Git

- Sources are tracked; everything a run generates is ignored (see `.gitignore` and README "What's tracked").
  A fresh clone regenerates narration with `tools/script.py build <slug>` and audio on the first voice run.
- `.gitignore` gotcha: **comments must be on their own line**. `media/   # comment` is a pattern containing the
  comment text and matches nothing; it once staged ~1,000 unwanted files.
- Before the first commit, `git rm --cached` refuses to unstage without `-f`.
- Running `npx`/`npm` at the repo root can leave an empty `package-lock.json`; delete it.

## Publishing articles and embedding videos (any website)

These came from publishing 50+ articles on a static site with a strict Content Security Policy. The site itself is
gone from this repo, but none of these depend on a particular generator.

### Diagrams (Mermaid)

| Problem | Cause | Fix |
|---|---|---|
| An article had ASCII sketches instead of diagrams | No rule | Every idea with a shape gets the right Mermaid type (`mermaid-diagrams` skill); never ASCII art |
| Client-side Mermaid didn't run on the site | A strict CSP (`script-src 'self'`, `style-src 'self'`) blocks Mermaid's CDN script and its inline `<style>`/`style=""` output | **Pre-render** each block to SVG at build time (Mermaid CLI, `mmdc`) and embed it as `<img>`; render a light and a dark version and switch them with the page theme. Bake computed styles into SVG attributes (headless Chrome) before minifying, because SVGO's `inlineStyles` crashed on Mermaid's `classDef` CSS |
| Coloured nodes unreadable in dark mode | Hard-coded hex fills | Use semantic class names and give each theme its own colours; never one theme's hex |
| Labels broken mid-word, invisible sequence notes in dark mode | Default wrapping width (200 px) and an unset `noteTextColor` | `flowchart.wrappingWidth: 260`; set `noteTextColor` per theme |
| Diagram too wide for the article column (930–1466 px) | Long LR chains, too many sequence participants | Keep ≤ ~900 px: `flowchart TB` with `direction LR` inside subgraphs, ≤ 4 sequence participants, shorter labels, long chains as TD |
| Edge labels wrapped mid-word | Code in labels (`comparing(Order::placedAt).reversed()`), generics (`List~Row~`), glyph-only nodes (`X["✗"]`) | Plain words in labels; one-line class-diagram notes |
| `mindmap` failed; `No such shape: sm-rect`; `splitLineToFitWidth does not support newlines` | `mindmap` needs HTML labels; the shape isn't in older Mermaid; `<br/>` inside a `shape: text` label | Use a flowchart; use a plain node; no `<br/>` in `shape: text` labels |
| `classDiagram` parse error after an edit (`A o--> B : tells`) | Invalid relation/label syntax | Reproduce with `mmdc -i x.mmd -o x.png`, then fix or revert; check the render step succeeded before previewing |
| mermaid-cli had no browser | npm skipped Puppeteer's download | `npx puppeteer browsers install chrome-headless-shell` |
| Preview sheets blank | A page built with `setContent` can't load `file://` images | Embed the SVGs as data URIs |

### Articles

| Problem | Cause | Fix |
|---|---|---|
| Code in the article drifted from the video | Retyped by hand; code blocks inside numbered lists got indented | Insert code blocks from `outline.md` by script, keep them out of lists, and diff them |
| Article URL didn't match its folder | Most generators build the URL from the title | Set an explicit `slug` in the front matter |
| SEO description warnings | Over 160 characters | Keep descriptions ≤ 160 |
| A tall page screenshot couldn't be judged | 6,000–20,000 px images get shrunk to ~200 px wide when an agent views them | Crop into ≤ 1,600 px sections before looking |
| Older articles named topics that now have pages, with no link (17 cases) | Written before the target existed | After each publish batch, scan every article for another article's title in prose with no link to it (skip code, front matter, headings, references). Ignore false hits: refactoring names ("Replace Function with Command"), table cells, ordinary words |
| A published page linked to an unpublished one (a 404) | The partner wasn't live yet | Leave the mention as plain text, list it, and add the link when the target publishes |
| Site copy carried claims from another project ("built with a LangGraph pipeline", a lesson that didn't exist) | Copied pages were never re-read | Before sending a site to anyone, read every word of the home page and section blurbs against what really exists |

### Video embeds and local testing

| Problem | Cause | Fix |
|---|---|---|
| A production deploy was refused: a page still used the local test player | It was published before its video was uploaded | Keep pages with a local `<video>` test player as **drafts**; publish in the same change that swaps in the hosted embed. A deploy script can refuse local `/videos/` embeds |
| Embeds need a CSP exception | `frame-src` is closed by default | Allow only `https://www.youtube-nocookie.com` (privacy-enhanced embed); avoid embed helpers that emit inline styles |
| A full-page screenshot showed a blank box where the video goes | The iframe is `loading=lazy`, and headless checkers don't load YouTube | Expected; scroll it into view to verify, or check the embed URL in the HTML |
| Bogus CSP errors and "broken" images in a page check | A running dev server had rewritten the build output with `localhost:<port>` URLs | Stop the dev server, rebuild to a separate folder, then check |
| GitHub's star-count button didn't load | It's a third-party script (blocked by `script-src 'self'`) | A plain link button with an inline SVG star, plus an Issues link for feedback |
| Captions mangled technical names | Platform auto-captions | Upload `exports/<slug>.srt` as the video's captions |
| The wrong frame became the thumbnail | A test page grabbed an arbitrary frame | Use `exports/<slug>-poster.jpg` (the title card) and look at it |

### Design changes on a site (user feedback)

| Problem | Cause | Fix |
|---|---|---|
| The user hated a full restyle (new fonts, colours, cards) and wanted the old look back | "Make it presentable" / "change the theme through configuration" was read as a makeover | Change **only what was asked**, and show options as previews first. For colour, a side-by-side sheet of 4–5 palettes in light and dark let the user choose in one round |
| "I can't see the new colour" | The new indigo was only 9° of hue from the old blue (and the browser cached the old CSS) | Check what the server actually sends, then say how close the colours are and offer clearly distinct options |
| Filled buttons got black text after a colour change | Bootstrap-style themes pick button text by contrast (ratio 4.5) | After any primary-colour change, check the computed button text colour; darken until it's white |
| Theme changes risked editing a theme kept as a git submodule | Editing the theme's own files | Override through the site's own variables/layout files; never edit the submodule |

### Manim (found during article reviews)

| Problem | Cause | Fix |
|---|---|---|
| Recap row's last chip clipped at the right frame edge (5 videos), with QA at 0/0 | A left-anchored row was then shrunk **around its centre** (`fitw`), so its right end moved past the frame | Re-anchor after scaling, or stack recap steps vertically on the left at size ≥ 22; assert `right < frame_width/2 - 0.4`, and check frame edges by eye |

## Second lesson (Dynamic Dispatch): new gotchas

| Problem | Cause | Fix |
|---|---|---|
| `AttributeError: … no attribute 'add_to_back'` | That's a `Mobject` method, not `Scene` | `self.bring_to_back(mob)` (used to tuck the guitar *behind* the box front) |
| "Hidden" code comments were visible from the start | `self.remove(*glyph_groups)` does nothing when the glyphs live inside `code.text` | Hide by opacity: `hide_comments()` sets them to 0, `reveal(glyphs, color)` animates `set_fill(color, opacity=1)` |
| A box lid swung through the code panel | `Rotate(lid, 110°)` about the hinge turned a 3-unit lid into a 3-unit pole | Lift-and-tilt (`shift` + small `rotate`) that stays in the box's footprint; compute later targets from `box.front`, not `box.get_top()` (the moved lid changes it) |
| `set_color_by_t2c` after creation did nothing on a subtitle | `Text` colors are applied at construction | Pass `t2c=` when building the `Text` |
| Long lines didn't fit the frame | JetBrains Mono at `font_size=20` ≈ 0.17 units/char; the frame is 14.2 units | Measure every `CODE_*` block first (`CodeBlock(code, s).width`) and pick sizes/layout from the numbers |
| One clip failed 3 takes on "are" ("the types are fixed") | Natural contraction ("types're") → aligner 0 ms; transcript was 100% | Rephrase the line ("the list of types stays fixed") rather than loosen the verifier |
| `BraceBetweenPoints` drew across the chips | Point order decides which side the brace faces | `Brace(group, DOWN, buff=…)` |
| A Hugo dev server from another session was running | `check-page` needs a clean `public/` | Build to a scratch dir (`hugo --minify --gc --destination ../dev/checksite/public`), symlink `static/`, run `check-page.mjs` from there; don't stop someone else's server |

First takes: 46/48 clean (96%), in line with the State lesson.

## YouTube compression (background + master; v1 test, v2 re-test below)

Test: 10.5 s representative clip, rendered losslessly on 5 backgrounds, encoded as a CRF 23 (old) and
CRF 12 master, then through VP9 at 4 Mbps and 1.5 Mbps (YouTube 1080p60 tiers). Error measured on
background pixels across 6 frames (`dev/bgx/`).

| Background | Background error (VP9 1.5 Mbps) | Worst 5% |
|---|---|---|
| navy + faint grid (old) | 0.215 | 1.67 |
| navy, no grid | 0.102 | 0 |
| ink `#141A21` | 0.091 | 0 |
| charcoal `#1E1F22` | 0.092 | 0 |
| **slate `#2A2F37` (chosen)** | **0.086** | 0 |

- The **faint low-contrast grid was the main culprit** (about 2× the error): codecs smear fine,
  barely-visible lines. Flat colors survive even 1.5 Mbps. Saturated dark blue costs about 15% more.
- VMAF barely moved between backgrounds (text and diagrams dominate it). **Measure the background
  pixels directly** when judging background artifacts.
- The master was ~1 Mbps at 4K (Manim default CRF 23) with no color tags. Now `manim.cfg` sets CRF 16,
  slow, tune animation, BT.709 (verified with ffprobe: `bt709`, `crf=16.0`).
- Comparing tagged vs untagged files shows a uniform 1–2 level offset (color-tag interpretation),
  which is not an artifact; tag everything BT.709.

## Voice clone (first test)

- Reference `voices/Voice Clone.wav`: content perfect (ASR matched the phoneme passage 1.0), but recorded
  **~27 dB too quiet** (peak -33 dBFS, speech about -51 dBFS) with only **~22 dB speech-to-noise**.
  A gain-only copy (`voices/me_ref.wav`, +30 dB) cloned **word-perfectly**, but the pauses carry the
  boosted hiss: noise floor about -36 dBFS vs about -68 dBFS for the Aiden narration.
- Fix at the source: raise the mic/interface **input gain** until peaks sit near -6 dBFS while recording
  (a quieter room helps). Boosting afterwards raises the noise by the same amount.
- `voices/clone_test.py` generates a 3-line test (`voices/test/clone_test.wav`) with the pipeline's
  sampling and trim settings; check it with the ASR + aligner as for normal clips.
- **Static removal (worked):** the static was mostly **low rumble (20–120 Hz)** plus broadband preamp
  hiss and pure noise above 16 kHz. `voices/denoise_ref.py` (75 Hz high-pass, 11.5 kHz low-pass,
  `noisereduce` stationary at strength **0.8**, noise profile from the quietest 10% of the clip)
  raised the reference's speech-to-noise from **20 → 44 dB** with the voice level unchanged and the
  transcript still 1.0. Clones from the cleaned reference: floor -39 → about -51 dBFS. A light second pass
  on the generated clips (same filters, strength 0.7, profile from the clip's own pauses) brought
  them to **-53…-64 dBFS** (Aiden: -64…-73). Clone takes still swallow words sometimes (2 of 4
  `s7_e` takes), so keep the ASR + aligner re-take loop for cloned voices too.

## Working alongside other sessions / theme changes

- **Two Claude sessions edited shared files at once** (one refactoring `components.py` for per-lesson
  paths, the other changing the theme in the same file). What kept it safe: each side announced which
  files it would touch, used exact-match edits (a stale patch fails instead of overwriting), and
  neither committed the other's work. Check `git diff` on shared files before re-rendering.
- **A theme change after a render means re-rendering** at 480p to check contrast before trusting
  earlier contact sheets. Dynamic Dispatch was re-checked on the slate theme; the State pattern still
  needs a re-render.
- **Theme in `CLAUDE.md` can lag behind the code.** The "blueprint" fixed style decision there was
  superseded by the user-approved flat slate `#2A2F37`, no grid (`components.py`); update the doc
  when the theme changes.
- **Leftover pre-refactor output**: `media/videos/state_pattern/` is from before per-lesson media
  dirs (`media/<slug>/`). It's gitignored and safe to delete.

## Working practices

- **Two Claude sessions can edit this repo at once** (one did the multi-lesson refactor while another
  tuned the theme and voice). Before editing shared files (`components.py`, `render.sh`, voiceover
  scripts, `CLAUDE.md`), check `git status` for unexpected changes and `ListAgents` for peers; message
  the peer with exactly what you'll touch; use exact-match patches that fail rather than overwrite;
  keep experiments under `dev/`; and leave commits to the user.
- **Audio can't be heard by Claude.** Judge it by measurement (levels, noise floor, speech-to-noise
  gap, band spectrum, ASR transcript, aligner word timing), then hand the user a short test file to
  listen to before regenerating everything.
- **Measure before fixing.** Background artifacts, mumbled words and static were each diagnosed with
  a targeted test (background-pixel error, forced-aligner timing, band spectrum) before any change,
  which avoided wrong fixes (e.g. blaming the navy color when the grid was the main cause).
- **Reference passages:** verify phoneme coverage against the CMU Pronouncing Dictionary
  (`voices/phoneme_check.py`), aiming for all 39 General American phonemes at least twice, and check
  that every example word in the guide's table appears in the passage.
- **Gain staging beats repair:** set the input gain while recording (peaks near -6 dBFS). Boosting a
  quiet take raises the noise equally; denoising helps (20 → 44 dB) but can't fully match a clean
  recording.
- **Shell:** the default shell is **zsh**, where arrays are 1-indexed. Run multi-index loops with
  `bash -c '…'`, and avoid unquoted globs that zsh reports as "no matches found". zsh also does
  **not word-split unquoted variables**: `S="S1Hook S2Card"; for s in $S` runs once with the whole
  string (no scene rendered). Use an array, `${=S}`, or `bash -c`. Quote URLs (`?` is a glob), and
  variable names can't contain dots (`.venv_py=…` fails).
- Recording setup (Audacity settings, delivery, troubleshooting) lives in `voices/voice-clone-guide.md`.

## Parallel lesson jobs (Builder, Strategy, Feature Envy, Shotgun Surgery)

- **Two background jobs, two lessons each, worked.** All four lessons passed every check (narration
  48/48, 46/46, 46/46, 49/49; 11–13 diagrams each; 0 CSP violations) with no shared-file conflicts,
  thanks to `tools/with-lock.sh` (gpu, diagrams), isolated `--destination ../dev/site-<slug>` builds
  with `SITE_PUBLIC`, and the shared-files-are-parent-only rule.
- **Cost:** each job used ~400k tokens over ~45–70 min, and one hit the **5-hour usage limit**
  mid-run. Its files were intact; the user resumed it after the reset and it finished. Expect this
  when running two big jobs, and resume rather than relaunch.
- **Narration lines the ASR check kept failing were reworded, not exempted:** "there are" (slurred),
  spoken getter chains ("dot get…"), and "ten percent" (transcribed "10%"). Write code chains
  and numbers in natural spoken form from the start, or add a `NUMBERS` spoken-form entry.
- **Helper duplication:** both code-smell lessons copied ~100 lines of animation helpers (code
  morphing, chips, token highlights) into their `video.py`. Per the new-lesson rule, move them into
  `components.py` (a parent-only change) before more lessons copy them again.
- **Shell gotchas while orchestrating:** zsh errors on globs with no matches ("no matches found");
  `runpy.run_path(video.py)` needs `LESSON=<slug>` set and prints banner lines first, so take
  `| tail -1` when reading `SCENES`.
- **Root-level MP4s vanished again** (all `*_2160p60.mp4` and `*_480p15.mp4`). The site copies and
  the 4K scene files in `media/` survived. Masters now live in `exports/`, and `tools/restitch.sh`
  rebuilt four masters from their 4K scenes in seconds instead of re-rendering them.
- **Helpers consolidated (done):** the 13 byte-identical helpers (`tok, tok_box, tok_underline,
  show_lines, morph, chip, card, arrow, cross, check, strike, chip_alpha, framed`) moved to the end of
  `components.py`. Proof that nothing changed: the most helper-heavy scene of each lesson, rendered at
  480p before and after, was **frame-for-frame identical** (decoded-frame MD5s, 823 and 773 frames).
  That's much cheaper than a full re-check, and existing 4K masters stay valid. Lessons that define
  the same names after `from components import *` keep their own versions (local definitions win).
- **Posters:** title-card subtitles can fade in late (Feature Envy at 2.5 s before the scene end
  showed only the title), so the default offset is now **1.2 s before the end of the first scene**.
  Still look at each poster.

## Second parallel batch (Long Method, Large Class, Refused Bequest, Chain of Responsibility, Command, Template Method)

- **Per-lesson READY messages** let 4K exports start as soon as each lesson passes, instead of after
  all three of a job's lessons. If a job edits a lesson after READY, compare `video.py` /
  `narration.py` mtimes with the 4K scene files: Large Class was fixed at 04:13 and its 4K scenes
  rendered at 04:33, so no re-export was needed.
- **The GPU lock is not a queue:** whichever waiting process grabs it next runs first (Large Class
  exported before Long Method and Chain of Responsibility, although it was queued last).
- **A Claude Code restart stops background jobs and shell tasks**, but a `render.sh` that was already
  running kept going and held the gpu lock. Before resuming, find live renders (`ps -E` shows
  `LESSON=`) and tell the job to wait for them instead of starting a duplicate.
- More ASR-driven rewordings: "callers" was heard as "collars", "And five" as "n5", and "simply" was
  swallowed. Avoid soft-consonant words in short clips, and say ordinals in full ("the fifth signal").
- Manim: **`Tracker.remaining` is a property, not a method** (`v.remaining`, not `v.remaining()`).
- Manim: **an updater-driven group's bounding box includes its hidden members.** Position the frame
  or container before adding bars that start hidden, or the layout shifts.

## Renderer choice: stay on Cairo (user decision)

- Tested ManimCE's `--renderer=opengl` on State's S2TrafficLight. It **crashes with our `VoiceScene`**
  (`OpenGLCamera` has no `pixel_width` / `background_image`). With a plain-color setup it ran, but
  **slower than Cairo**: 8 s vs 5 s at 480p, and 36 s vs 22 s at 1080p60 under the same load. It also
  **ignored the background color** (rendered black) and drew semi-transparent fills differently.
- Why: macOS runs OpenGL through a deprecated Metal translation layer, every frame is read back for
  encoding, and `render.sh` already renders all scenes in parallel on the 12 CPU cores with Cairo.
- **Decision: don't switch renderers** (neither OpenGL nor ManimGL). Speed levers worth considering:
  narrower locks (gpu only around TTS/ASR) and the x264 preset in `manim.cfg`.
- **Code parity with escapes:** Java snippets containing `"\n"` must be written as `"\\n"` in
  `video.py` so the *evaluated* string matches the outline. `dev/code_parity.py` compares source text
  and misses this; `dev/code_parity_values.py` compares the evaluated strings.
- **Diagram CSS check false positive (fixed):** `render-mermaid.mjs` warned "still has
  CSS/foreignObject" on class diagrams with abstract methods, because `/style="/` matched
  `font-style="italic"` (a plain, CSP-safe attribute). The check is now `\sstyle="`. **Lesson from
  fixing it:** never put a trailing `// comment` inside an expression via an automated replace. It
  swallowed `.test(svg)) {` and broke the script for a minute. Run `node --check` after every edit
  to a shared script (it caught this).
- Swallowed words keep clustering on **verbs at the end of short clauses** ("overrides", "writes"):
  give them a following word or restructure the sentence.

## Kosaraju SCC (first algorithms lesson, video only, Python)

- **Python code in videos:** `CodeBlock(..., language="python")` (any Pygments lexer name). The default
  stays Java, so the 149 existing Java blocks render unchanged.
- **Trace correctness is the risk unique to algorithm lessons.** The job ran the exact on-screen
  Python on the exact on-screen graph (`dev/kosaraju/check_trace.py`) and compared the finish order,
  stack, components, discovery/finish times and the printed result. Make this a standard check.
- **Choose the example to prove the key claim:** pass 1 deliberately starts at `garden`, so the
  vertex that finishes last (`harbor`, 16) visibly lies in the *source* component.
- **Python recursion limit:** show an iterative DFS (or call out the limit). Recursive DFS breaks on
  large graphs.
- **Length:** a two-pass algorithm with a full trace ran **11.4 min** against an 8–10 min target
  (16 scenes, 76 clips). Budget 2–3 extra minutes for "full trace + why it works", or ask the user
  up front whether a shorter cut (lighter comparison and uses sections) is preferred.
- **Video-only lessons** still get an `outline.md` (article-ready) but no `parity.md` or site content.
- **Job `progress.md` checklists** (user request) let any agent resume a stopped job cold. Kosaraju's
  also records its "design facts" (graph, SCCs, finish order) that must stay consistent across edits.

## Mined from past job transcripts (2026-11-24): problems and solutions

Patterns from the 5 lesson jobs (12 lessons) and the parent sessions, minus what is already above.
Read these tables before starting a lesson job. **Solution** is what to do; the code snippets are the
exact form that worked. Items still open have a written plan under "Open problems" at the end.

### Common mistakes (workflow)

| Problem | Cause | Solution |
|---|---|---|
| Videos re-stitched by hand lost pipeline fixes (now: the iPhone gap fill) | A bare `ffmpeg -f concat … -c:a aac` after a one-scene fix skips whatever `render.sh` adds | Never type the stitch command. Use `LESSON=<slug> ./render.sh l` (480p) or `tools/restitch.sh <slug>` (4K). If a new stitch is ever needed, add it to those scripts, not to a one-off command. |
| A render ran even though the edit before it failed | Edit and render joined with `;` (an `AssertionError` didn't stop it); `sed -i ''` on a line with `\\n` silently matched nothing | Join with `&&`. Edit with a Python replace that asserts exactly one match: `assert s.count(old) == 1; s = s.replace(old, new)`. Run `grep` on the new value before rendering. Start long renders as a separate `run_in_background` command. |
| Wait loops fired early or never | Watching for `clips match` fired after the first verify pass (re-takes still running); `until ! pgrep -f "verify_voiceover.py --pick"` matched the watcher's own command line | Wait on the **final** markers only: `until grep -qE 'Wrote |A scene failed' log; do sleep 20; done` in one background task. Or wait on a PID: `while kill -0 $pid 2>/dev/null; do sleep 20; done`. One watcher per job; stop extras with TaskStop. |
| `export-all.sh` thought every lesson was stale | `runpy` of `video.py` ran without `LESSON`, and `2>/dev/null` hid the error, so an empty scene list looked like missing scenes | Always run it as `LESSON=$s .venv/bin/python -c "…" \| tail -1`. Never hide stderr in a check that decides whether to re-render; an empty result must be an error, not "stale". |
| Status reported from memory was wrong (vanished video, YouTube IDs) | Answers came from earlier context, not from the disk | Check before answering: `ls -la exports/<slug>_2160p60.mp4 && ffprobe …` for files, `grep -rn 'lesson-video' site/content` for embeds and IDs. |
| Ad-hoc parallel renders failed with `InvalidDataError` | Several `manim` runs shared one media dir (same race as the text-SVG cache) | Give each one its own `--media_dir dev/<name>`, or run them one at a time. Only `render.sh` has the 2 s stagger. |
| Lessons came out too short or too long | Length wasn't checked until after TTS | Before generating audio: `words / 2.57` = narration seconds (Aiden ≈ 154 wpm); the video is **7–9 % longer**. For an 8–10 min target, aim for about 1,150–1,400 narration words. |
| Layout bugs found only after the audio was done | QA waited for TTS | Render every scene at 480p straight away (no manifest: `VoiceScene` times clips from the word count), review contact sheets while TTS waits for the gpu lock, then re-render with real audio. |
| Contact sheets missed most of a scene | `fps=1/3` with a 4×4 tile covers only 48 s | Interval from the duration: `n=$(ffprobe … duration); ffmpeg -i s.mp4 -vf "fps=1/$(echo "($n-0.5)/20" \| bc -l),scale=427:-1,tile=5x4" s.png` (`tools/sheet.sh`). |
| Couldn't find the failing line in a Manim traceback | Rich shortens paths (`video.py:7 │`) | `grep -n "❱" media/<slug>/log_<Scene>.txt` shows the failing source line. |
| `ModuleNotFoundError: PIL` | System `python3` has no Pillow | Use `.venv/bin/python`, or `ffmpeg -vf crop=w:h:x:y` / `sips`. |
| ffprobe "moov atom not found" | The file is still being written | Not broken: check the lock holder (`cat /tmp/manim-anything-lock-gpu/*`, `ps -E \| grep LESSON=`) and wait. |
| Code parity checker reported `CODE_BG`/`CODE_STROKE` as MISSING | `code_parity_values.py` matches every `CODE_*` name, including palette constants from `components.py` | Exclude names defined in `components.py` (or rename the palette to `C_CODE_BG`/`C_CODE_STROKE`, a shared change). |
| `npm run diagrams` reported "0 rendered" for a new article | Another job's run had already rendered the blocks | Confirm per article by block hash (`dev/diag_ids.py`), and check that every SVG it lists exists in `static/diagrams/`. |
| Docs contradicted the code after a default changed | Only one file was updated | Whenever a default changes (takes, theme, fonts, resolution, locks), grep for the old value across `CLAUDE.md`, `LEARNINGS.md`, `lessons/*/scenes.md` and the scripts' help text, and update them in the same change. |

### Video presentation errors (Manim)

| Problem | Cause | Solution |
|---|---|---|
| Text too small; every review raised sizes by 2–6 | First drafts used sizes that look fine in code, not on a phone | Start at **labels ≥ 24, UML ≥ 21, full code blocks ≥ 12–13, captions ≥ 28**. Check at 480p: if a word is hard to read in the contact sheet, it's too small. |
| Labels clipped at the frame edge | `next_to(…, RIGHT)` (or a shifted `DOWN`) near an edge | Place labels `DOWN`/`LEFT`, split into 2 lines and `align_to(node, LEFT)`, or shrink the neighbour. Guard in code: `assert m.get_right()[0] < config.frame_width / 2 - 0.2`. Check both side edges on every sheet. |
| Code block too wide | Long trailing comments | Shorten the comments in `outline.md` first (keeps parity), then copy into `video.py`. Shrinking the font is the last resort. |
| Labels beside code collided | Fixed coordinates | Anchor to the line: `label.move_to([x, code.lines[k].get_center()[1], 0])`, one label per gap between lines. |
| Arrows from a code line crossed the code | They started at the line's centre | Start at the panel edge: `start = [code.bg.get_right()[0], line.get_center()[1], 0]`. |
| Highlights disappeared | `self.add(code)` after the highlights put the panel on top | `self.bring_to_back(code)` (or add the panel before any highlight). |
| Lopsided layout | Positions computed after earlier cards were already on screen | Build and `arrange` every mobject first, then animate. |
| Part of a composite stayed behind on `move_to` | Some parts (map routes) weren't in its VGroup | Add every part to the group; give the class a `center=` argument and build in place. |
| Something drew at a stale position | Values cached in `__init__` or captured outside an updater | Make them a `@property` or compute them inside the updater; call `m.update()` right after `add_updater(...)` so frame 0 is correct. |
| `ValueError: DashedLine has no points` | Only the dash submobjects have points | Take positions from the solid path before dashing, or use `get_center()`/`get_start()`/`get_end()`. |
| A shape flashed in full before drawing | `self.add(route)` before `Create(route)` | Don't add it; return/play only `Create(route)`. |
| Fill reset mid-animation | Two fill changes on one mobject in one `play()` | Split into two `play()` calls. |
| Chip fills vanished after `set_opacity` | `set_opacity` also sets fill opacity | Use `chip_alpha(chip, opacity, fill=0.18)` from `components.py`. |
| Scene-wide `FadeOut` removed things meant to stay | After `FadeIn`, submobjects are top-level, so excluding the group missed them | Exclude the group and its parts: `keep = {names, *names}`; `FadeOut(Group(*[m for m in self.mobjects if m not in keep]))`. Before animating the group as a whole: `self.remove(*g); self.add(g)`. |
| A "travelling glow" on an arrow looked like a rectangle sliding over it (user spotted it) | `ShowPassingFlash` of a copy with a thick stroke (6–7): the moving piece has square ends and runs over the arrowhead | Highlight by recolouring the arrow itself and leaving it coloured: `arrow.animate(run_time=0.5).set_color(PEN)`. A lit path then builds up as the narration names each street. |
| Reversed edges swept across the graph | `Rotate(arrow, PI, about_point=mid)` | Shrink each arrow to its midpoint, then grow the reversed arrow from it (two short `Transform`s). |
| A value overflowed its card | Long value text | `if v.get_right()[0] > right - 0.15: v.scale_to_fit_width(right - 0.15 - left)`. |
| `tok_box(…, nth=1)` "substring not found" | The needle occurs once on that line | Check `cb.src_lines[line].count(needle)` and use `nth=0`. |
| Recap catchphrase overran its clip | 1.8–2.4 s clip, but `FadeIn(card)` + `Write(cp, run_time=1.3)` = 2.9 s | Play them together (`self.play(FadeIn(card), Write(cp), run_time=1.2)`) or shorten `run_time`. Rule: the animation inside a voice block must fit within the clip; check with `VOICE_DEBUG=1` (`OVERRUN`). |

### Audio and voiceover errors

| Problem | Cause | Solution |
|---|---|---|
| Audio cut out at scene changes on iPhone | Stitch stored the silent scene tails as ~2 s AAC packets | Fixed in the pipeline (`aresample=async=1`, see "Output & review"). Check a master: no packet over 0.05 s in `ffprobe -select_streams a:0 -show_entries packet=duration_time`. To locate any audio fault, check layer by layer: picked WAV → scene MP4 (cross-correlate each clip) → final master (decode with `aresample=async=1`). |
| A word failed every re-take | The phrasing itself, not the take | Reword (tested fixes): "If there are only two…" → "If you only have two…"; "ten percent" → "a tenth off the price"; "dot get customer, dot get address" → "It starts at the order, gets its customer, then the address, and then the zip code"; "three hops away from home" → "…from where the code lives". |
| Words at the end of a clause collapse (verbs and nouns: "overrides", "writes", "home", "name") | Short final words get swallowed | Put another word after them or restructure. When rewording, don't swap in another clause-final verb (the `s10_b` rewrite then collapsed "writes"). |
| ASR heard "a" for "the", "shipped" for "ship" | Normal recognizer substitutions | Re-take first (usually passes); reword only if it repeats. |
| Unclear which word keeps failing | The summary only says BAD | Read the takes: `json.load(open('lessons/<slug>/audio/manifest.json'))[key]['takes']`, then each take's `collapsed` and `rushed`. |
| A runaway or truncated take | TTS sampling | Optional quick screen before ASR: words per second per clip vs the lesson median (≈ 2.7); flag > 22 % off. It's a weak signal (8 flags, 0 real faults), so confirm with ASR. |
| Voice-clone setup questions | n/a | Cloning needs the **Base** model `Qwen3-TTS-12Hz-1.7B-Base` (~4 GB), which takes no `INSTRUCT`. `ref_text` must match the recording word for word. Build `create_voice_clone_prompt` once and reuse it. |
| Captions: 0.1 s cues ("what?", "No.") | Split at "..."; each boundary snapped to the nearest pause on its own | Fixed in `tools/captions.py`: no split at an ellipsis, boundaries chosen jointly with a minimum length per cue, cues ≤ 12 chars merged into a neighbour. Check with the validator: lines ≤ 42 chars, ≤ 2 lines, no overlap, text identical to `NARRATION`. |

### Open problems: proposed solutions (not applied; each needs the user's yes)

1. **gpu lock blocks 4K exports behind TTS** (31 min wait measured). Solution: take the `gpu` lock inside
   `render.sh` only around steps 1–1b (`generate_voiceover.py` and the verify loop), and add an `export`
   lock around step 2 for `k`/`h` only, so one 4K render runs at a time while 480p renders run freely.
   `tools/export-all.sh` then drops its outer `with-lock.sh gpu`. Test: start a 480p render with a TTS
   change and a 4K export of a cached lesson; the export should start at once.
2. **Feature Envy `s1_d` overruns by 0.5 s** (anim 11.9 s, clip 11.4 s; it only delays the next clip,
   nothing is cut). Solution in `lessons/feature-envy/video.py` (block at `self.voice("s1_d")`): play the
   end title in one call, `self.play(FadeOut(VGroup(mine, theirs, me, table)), run_time=0.4)` then
   `self.play(Write(title[0]), FadeIn(title[1], shift=UP * 0.2), run_time=1.1)` (2.8 s → 1.5 s, saves ~1.3 s). Then
   re-render S1 at 480p with `VOICE_DEBUG=1`, check no `OVERRUN`, and re-export. The current YouTube upload
   is fine to keep.
3. **Root-level duplicate masters** (`render.sh` writes `<slug>_<res>.mp4` at the root, the tools use
   `exports/`). Solution: `render.sh` writes `k` output to `exports/<slug>_2160p60.mp4` directly (480p stays
   at the root for quick looks), and `export-all.sh` stops copying. Then delete the root `*_2160p60.mp4`.
4. **Published YouTube videos predate the iPhone fix and have no uploaded captions.** Solution: play one on
   an iPhone across a scene change (~40 s in); if it cuts, re-upload from `exports/` and swap the IDs in the
   articles (isolated build + `check-page.mjs`). Either way, upload `exports/<slug>.srt` as English captions.
5. **YouTube thumbnail is a grey placeholder** (State pattern). Solution: upload
   `site/static/videos/<slug>-poster.jpg` (the title card, 1920 px wide) as the custom thumbnail.
6. **Local site player shows no captions.** Solution: in `site/layouts/_shortcodes/lesson-video.html`, add
   `<track kind="captions" srclang="en" label="English" src="…/<slug>.vtt" default>` when the `.vtt` exists
   (CSP-safe: same origin, no script). Verify with an isolated build + `check-page.mjs`.
7. **Production build** (`netlify.toml` pins Hugo 0.156 without Dart Sass): pin the current Hugo and install
   Dart Sass in the build command, or deploy only through `site/scripts/deploy.sh` (Cloudflare Pages).
8. **TTS runaway hang** (no cap in `generate_voiceover.py`; jobs use `tools/voice_guard.py`). Solution: pass
   `max_new_tokens` scaled to the clip's word count (about 4× the expected audio tokens), plus a wall-clock timeout per
   clip that discards the take and retries once. Test on Visitor `s7_a`'s original wording, which hung twice.

## Style v2 adoption (2026-11-24)

| Problem | Cause | Solution |
|---|---|---|
| Is black worse for YouTube/WhatsApp than slate? | Concern about dark-scene compression | Re-test (`dev/bgx2/`, same 10.5 s clip, VP9 4 / 1.5 Mbps + ~1 Mbps H.264): every flat background had zero background damage; pure black had the least ringing around text (0.91 vs slate 1.13 at 1.5 Mbps); darker panels held up better at WhatsApp bitrates. Masters are ~6 % larger. Remove the uniform 1–2 level colour-tag offset before comparing (median of the flat background). |
| Direction looked "too AI" | Dark mode + pastel accent + centred layouts + default sans + network-dots logo + perfectly even shapes | Borrow from annotated lecture notes: serif titles, left-aligned editorial layouts, a hand-drawn annotation layer over precise figures, margin notes, and a mark made of the same pen stroke. |
| Running header, chapter numbers, figure numbers | Added for an editorial feel | User removed them: they take space and viewers don't care. Section cards are title + subtitle under an accent rule; captions are unnumbered. |
| Pen ellipses around groups looked wrong (slanted ovals cutting across arrows) | One smooth ellipse per group | Excalidraw/Rough.js style: two jittered passes per stroke, overshoot, rough rounded **boxes** around groups, ellipses only for single words or round nodes. |
| Squiggly marks on code | Hand layer used everywhere | Two layers: straight marks on code (gutter bar, straight leader with a dot), hand strokes only on diagrams and words. |
| Re-skinning a v1 lesson to v2 without editing it | Colours are spread over constants, literal hex and markup strings | `dev/brand/v2skin.py`: map v1→v2 hex in `ManimColor.__init__` and inside `MarkupText` markup, swap the token theme, make bold ≥ 28 pt text serif, replace `Indicate` & co. by type. Two traps: `from module import *` skips `_private` names, and a group removed with `self.remove(group)` can leave members that were also added at top level (S1's refunded coin); remove family members explicitly. |
| `ffmpeg` has no `drawtext` filter here | Homebrew build without libfreetype | Draw labels into a PNG with Pillow (`.venv/bin/python`) and `overlay` the videos on it. |
| A side-by-side stopped early | The narration track ends at the last clip, and `-shortest` cut the silent end card | Pad the audio (`apad`) and set `-t` to the video length. |

## Red-black tree (first v2 lesson, algorithm, Python, 2026-11-24)

| Problem | Cause | Solution |
|---|---|---|
| Animation states must match the shown code exactly | Hand-written tree states drift from the algorithm | `lessons/red-black-tree/rbt_trace.py` runs the real `rbt.py` under `sys.settrace`: snapshots after each fix-up line that changed the tree, labels each step from the `# case …` comments, reads locals (`z`, `uncle`, `x`, `w`) for role tags, and checks all five rules after every op. The shown code needs no logging calls, and every render re-verifies. |
| Example sequences for "every case" | Guessing misses mirrors and delete cases | Random search over insert sequences until all six insertion labels appear, then over delete subsets until deletion cases 1–4 appear (`find_examples.py`). Remap keys to single-word numbers (10…80): order is all that matters, and two-word numbers ("ninety five") fail the ASR check. |
| NIL uncle / NIL `x` position | The shared NIL sentinel's `parent` pointer is stale | Derive an uncle NIL's place from the grandparent; `x` NIL is fine (CLRS `transplant` sets `nil.parent`). Draw NIL boxes only where needed (`TreeView(nils=…)`), laid out as in-order pseudo-leaves. |
| ASR flags clips that sound right | "root" heard as "route"; "C plus plus" written "C++" (symbols stripped) | Identical failures across 3 takes with no collapsed words = recognizer, not voice: accept and note. Avoid symbol-named things in narration when possible. |
| `NameError: _round_caps` in a lesson | `from components import *` skips `_private` names | Use the public API (`m.set_cap_style(CapStyleType.ROUND)`) or import the name explicitly. |
| `TypeError: Only values of type VMobject …` | `VGroup(*self.mobjects)` includes plain `Mobject`s left by `Wait`/`Succession` | Use `Group(...)` for "everything on screen". |
| "log₂" rendered like "log²" | Pango `<sub>` with Charter looked raised | Use the Unicode subscript character (`log₂`) and check the frame. |
| Long code panels unreadable | Wide comment columns force a small scale | Fit to `max_width≈10` with the margin column right next to the code; scale one-line tails with the same factor (`code_panel(…, scale=cb.fit_scale)`) instead of fitting them to a tiny height. |

## QA tools and 3b1b-derived helpers (2026-11-24)

Ideas from the `/brag` skill (latent-spaces/brag) and from 3b1b/videos (`dev/research/3b1b-learnings.md`;
that repo is CC BY-NC-SA 4.0, so ideas are re-implemented, never copied).

| Problem | Cause | Solution |
|---|---|---|
| Contact sheets missed a node sliding through another (S14 replay reset) | `fps=1/N` sheets sample evenly; a collision inside a 0.4 s animation falls between stills | `tools/transition-stills.py`: frames at each animation's first, middle and last frame, from the exact play windows. Caught the S14 reset that morphed the finished tree back through itself (fix: fade out, grow the start tree in). |
| Two margin notes printed on top of each other (S6), found by the user | One note placed `next_to` a row, the next pinned `to_corner(DR)`; both settled, so no transition tool sees it | `tools/check-overlaps.py`: boxes of every settled Text/MarkupText after each play, pairs that intersect for ≥ 0.3 s. Verified on a rebuild of the bug (26 % covered). Text vs shapes is not checked. |
| Section cards left before they could be read | 1.6 s hold for heading + subtitle | `tools/check-readability.py` (0.3 s/word, min 0.8 s, from the moment the whole line is on screen); lesson now holds max(1.6, 0.3 × words). |
| Timeline drifted 0.06–0.18 s per scene from the render | Skip mode adds exact run times; a real render gives an animated play `ceil(run_time·fps)` frames (`np.arange(0, rt, 1/fps)`) and a frozen wait `floor(d·fps)`, and `wait_until` reads that clock | `scene_timeline.py` replays the rounding per frame rate: frame-exact vs the 720p render, clip starts within 3 ms. Timelines are per fps (480p15 ≠ 4K60). |
| Word counts all 1 | `Text.text` has the spaces stripped (`"nothingtofix"`) | Use `Text.original_text`. |
| `ffmpeg select` failed ("Cannot allocate memory") | `eq(n,…)+…` expression with ~120 terms | Batches of 40 frame numbers. |
| A check that flags nothing may be blind | Fixed before the check existed, or a parsing bug | Always run a positive control (rebuild the bug in a scratch scene) before trusting a 0. |
| Outline-only shapes turned solid after dimming | `set_opacity(x)` then `set_opacity(1)` sets the fill too | `focus()`/`unfocus()`: `fade()` per leaf + `save_state`/`Restore` (exact style back). |
| Strokes 3× heavier at 3× zoom | ManimCE's moving camera scales stroke widths with the frame | No moving camera (user decision): `zoom_content()` rescales the content; `VMobject.scale` keeps stroke widths. |
| `swap_label` showed both labels on top of each other mid-swap | 3b1b-style `lag_ratio=0.2` cross-fade with the same shift | `lag_ratio=0.6`: the old label is nearly gone before the new one is readable. |
| Audio ends ~2.7 s before the video in every master | The last scene's silent outro isn't filled by `aresample=async=1` (interior gaps are) | Expected and iPhone-approved; `check-master.py` accepts exactly that tail (±0.25 s). |
| Joining a re-encoded first scene to Manim's scene files by stream copy | Manim encodes through PyAV's libx264; the CLI's x264 could differ | Tested at 480p: same profile/level, clean full decode, frame counts add up (`bake-poster.sh`). Re-check at 4K on the first real use. |

## Mined from job transcripts, round 2 (2026-11-26)

Covers 26 transcripts from 2026-11-24 evening to 2026-11-26. That includes the v2 ports, 11 pattern lessons, the
article jobs, the CS 5800 algorithm lessons, and the first Sonnet worker supervised by Opus. One worker mined digests
made by `tools/digest-transcripts.py`, and the parent (Opus) checked and merged the results. The raw findings, with a
source quote for each row, are in `dev/learnings-mine/G1–G5.md`. Items already recorded above were left out.

### Supervision (Opus parent → Sonnet workers)

| Problem | Cause | Solution |
|---|---|---|
| Scripts passed `tools/script.py check` with 0 errors but still had content errors | The gate checks form, not truth | Opus reads every narration line before voice work. Things it caught: length over target (about 9 min against 8–8.5), compiler error text and GoF lines "quoted" from memory, analogies already taken, code using undefined names (`isValid`), claims stronger than the source (C++ `std::map` "is" a red-black tree: only the major implementations use one), and hedges the source needs ("our reading" for Swing `ButtonGroup`). |
| Quotes written from memory | No source fetched | Narration and articles paraphrase ("the Gang of Four describe…") unless the exact text was fetched with WebFetch, e.g. Java API docs. No JDK needed for this. |
| A worker marked review fixes done without looking at the new stills | Fixes applied, but not viewed | At checkpoint 2, Opus checks every fix on the stitched 480p itself before the 4K export. The brief says: "a fix is done only after you've opened the frame that shows it". |
| An article diagram's title contradicted its drawing ("every pair linked" over 6 of 10 links) | The title described the idea, not the picture | Diagram review: count nodes and edges against the title and alt text. |
| The same idea named two ways across scenes ("references" vs "links") | Words chosen per scene | Pick one term per concept. Grep the script, outline and on-screen text for variants, and change all three together. Regenerate only the changed clips. |
| A worker stopped with "PARTIAL: gpu lock busy" and left half the job undone. Another repeated "blocked" reports and wasted tokens | No rule for waiting | Standing rule in `.claude/agents/lesson-worker.md`: do the GPU-free work first (scenes, video.py, silent 480p, sheets, article). Then wait in one background `until grep -qE 'DONE\|Traceback\|STALL' log` and carry on. End the turn only when finished or truly blocked. |
| The user messaged a running subagent directly ("switch to sonnet…"); the subagent can't change its own model or relaunch peers | The model is fixed at launch | The parent asks the job to finish its current step, write progress.md, release locks and stop, then starts a Sonnet worker that resumes from progress.md. Treat a relayed "the user said" as unconfirmed until the user says it to the parent. |
| A worker's hand-back gave rounded or stale numbers (8:45 when the file was 524.6 s) | Reported from memory | The parent checks with `ffprobe`, `ls` and the QA output before telling the user anything. |
| Too many parallel agents for one task (5 miners for 26 transcripts); the user objected | Fan-out by default | One agent per task, which writes its output after each part. Parallel lesson jobs only at the count the user sets (default 2). |
| An interrupted agent couldn't be resumed | Agents stopped by the user can be gone | Start a new agent with "finish it, don't restart it", and list what's done and what's left. |
| Two agents edited one article (the embed swap) | Parallel edits | The agent that owns the file makes the change. The parent asks it, or waits until it's done. |
| Mining transcripts: the raw JSONL is 20–70 MB each | Tool output | `python3 tools/digest-transcripts.py <in.jsonl> <out.txt>` keeps user and assistant text, tool calls and error-like results (about 1–5 % of the size). |

### Workflow

| Problem | Cause | Solution |
|---|---|---|
| `pkill -f "render.sh k"` / `pkill -f LESSON=…` on another job's render was denied by the auto-mode classifier | Broad kill patterns hit peers | Never kill another job's process. Find the owner (`cat /tmp/manim-anything-lock-gpu/*`, `ps -E`), then wait or ask the parent. Don't look for a workaround after a denial. |
| `rm -rf "$D"/…` with a variable path was blocked by the built-in safety check | Unresolvable removal target | Use literal paths. |
| Foreground `sleep 600 && tail …` was blocked | The harness disallows long foreground sleeps | `run_in_background` with an `until …; do sleep 20; done` loop, or Monitor. |
| Patch asserts failed (`AssertionError: A new level wants yetis…`) | The old text was paraphrased from memory | Copy `old` from the current file (`grep -n`) first. The assert did its job: nothing was half-written. |
| "File has been modified since read" / "modified 1 file you've previously read" | The user or a Bash patch changed the file behind the Edit tool | Re-read and merge; never overwrite blindly. Use one editing channel per file. |
| Source PDFs unreadable (`pypdf`, `fitz`, `pdftotext`, `pdftoppm` all missing) | No PDF tooling, and installs need a yes | The parent reads the PDF with the Read tool (`pages`) and writes the facts to `dev/<job>/solutions.md` or a similar file for the workers. |
| Jobs stopped at the usage limit and nobody noticed | 5-hour limit | The user wants stopped jobs restarted after the reset, and to stop at about 97 % usage. A `CronCreate` watchdog (every 20 min) reads each progress.md and `SendMessage`s idle jobs. It deletes itself when all jobs are done, and only runs while the session is open. |
| The target length was missed (asked for 20+ min, got 18:32) | The estimate was aimed at the middle of the range, not the floor | Budget against the user's floor. Report a shortfall straight away with an offer to extend. |
| Numbers drifted between outline, script and article | The outline was written before the numbers were final | After the gate passes, grep every number across all three and fix the outline (the source of truth) in the same change. |
| A page check printed "0 diagrams visible, 0 broken" for a page that wasn't built | Permalink differs from the folder, or the page was removed | `find dev/site-<slug> -name index.html` before trusting a zero. |
| A wrong first diagnosis of the Kosaraju audio cuts (a "10 ms hard fade" read from waveforms) | Claude can't listen; measurements can mislead | Ask which clips and which device fail first. When the user says the clips sound fine, move to the next layer (scene mix, then concat), cross-correlating each WAV with the scene MP4 and then the master. |
| Throwaway test lesson: `AttributeError: … no attribute 'LANGUAGE'` | `project.py` (then `lesson.py`) needs `LANGUAGE` in every narration.py | Add `LANGUAGE = "English"` to any scratch narration.py. |
| Parallel sessions needing the same shared scripts | Two sessions, one repo | What worked: the peer builds only new files under `tools/`; edits to shared scripts wait for an explicit "go"; the peer re-reads CLAUDE.md and LEARNINGS.md right before exact-match patches; the owner logs the change in PROGRESS.md. |

### Manim and video

| Problem | Cause | Solution |
|---|---|---|
| `ImportError: cannot import name 'TipableVMobject' from manim.mobject.geometry.tips` (ManimCE 0.22) | The class moved | `from manim import TipableVMobject`. |
| `NameError: _stroke` / `_round_caps` after `from x import *` (hit again in 2 lessons) | Star imports skip underscore names | Import them explicitly: `from components import _round_caps`. |
| A brand ring turned into a filled disc when faded | `set_opacity` on a stroke-only shape | `ring.set_stroke(opacity=o)`; `dot.set_fill(opacity=o)`. |
| MathTex with a Charter look | Template choice | `TexTemplate(preamble=r"\usepackage[english]{babel}\usepackage{amsmath}\usepackage[charter]{mathdesign}")`. Don't add `amssymb` (it clashes with mathdesign). Use raw strings (`M(r"G,\ k")`). **The overlap and readability tools can't see MathTex**, so check maths frames by eye. |
| Stitch failed with "Error opening input file …/S4Trace.mp4" or "…concat_480p15.txt" | One scene crashed earlier | Find it first: `for f in media/<slug>/log_*.txt; do grep -q "File ready" $f \|\| { echo "== $f"; grep -B3 Error $f; }; done`, then `grep -n "❱"` in that log. |
| A replay reset slid tree nodes through each other | `morph()` back to the start interpolates positions | Fade the old figure out (0.35 s) and grow the start state in. |
| Two margin notes in one spot (`next_to` vs `to_corner(DR)`) | Different anchors | The new note replaces the old: `FadeOut(old)` + `FadeIn(new, shift=RISE)`. Keep notes away from the corner mark. |
| A caption fading in after the figure overran the clip | Sequential plays | Fade the caption in with the figure at the start of the block. |
| A cue landed late (`CUE … LATE 0.67s` in VOICE_DEBUG) | An earlier play in the block ran long | Shorten or move the preceding play. Under 0.1 s late is fine. |
| Section cards (fixed 1.6 s hold) failed readability on long cards | Fixed hold | `hold = max(1.6, 0.3 * words)` in the lesson's `section()`. Candidate for `components.py` (needs the user's yes). |
| Ported (v2) lessons overran where v1 didn't | v2 helpers animate longer | Compare with `git show HEAD:lessons/<slug>/video.py` timing; trim run_times. |
| Layout bugs that only showed at checkpoint 2 (Mediator) | Numbers and labels placed on the figure | Labels go next to figures, not on them. Fade counters out before the next element joins. Split code panels over about 20 lines into two (same code). |
| The beat checker reported `missing clips: ['_scenes']` and a `loop` beat-count mismatch | `_`-keys in cues.json are metadata, and loops reuse one beat call | Ignore keys starting with `_`; treat loop entries as expected. Regenerate hard-coded beat maps from cues.json rather than editing the numbers. |
| OVERRUN of 0.5–1.4 s on a few clips | The animation is longer than a short clip | Accepted by the parent when it only delays the next clip (nothing gets cut). Fix if it's over about 1.5 s or the clip is a catchphrase. |
| A side-by-side comparison came out 7 s short | `overlay=shortest=1` | `overlay=…:eof_action=pass`; check the output duration against both inputs. Labels via a Pillow PNG (ffmpeg has no drawtext). |
| A full-page screenshot failed: "Page is too large" | Over 16,384 px | Screenshot in viewport slices. |
| `>=` showed as `≥` in a code chip (PIT `if (i ≥ 1)`; also `==`, `!=`, `->`) | `C()` / `T(mono=True)` use `Text` with JetBrains Mono, which keeps font ligatures on (only `CodeBlock` turns them off) | For code operators outside a `CodeBlock`: `MarkupText('<span font_features="liga=0,calt=0">…</span>', font=FONT_CODE)` (escape `& < >`). Shared fix proposed: make `C()` disable ligatures (needs the user's yes, because it touches every lesson). |

### Voice (TTS) and ASR

| Problem | Cause | Solution |
|---|---|---|
| **TTS runaway**: a clip hangs with no new `[n/N]` line for over 10 min and holds the gpu lock for everyone (hit twice on Visitor `s7_a`) | No `max_new_tokens` or time cap in `generate_voiceover.py` | Run voice through `tools/voice_guard.py <slug>`: it kills a stall after 180 s and re-runs (cached clips are skipped). After two hangs on the same clip, reword it (it was a long "first… second… third…" list). The shared fix is open problem 8. |
| A clip scores 0.85–0.96 on every take, all identical, with no collapsed words | The ASR writes digits and suffixes ("fifteenth" → "15th", "nineties" → "90s", "ten" → "10", "five thousand" → "5000") or mishears acronyms and coined names ("EBITDA" → "ibadah", "Brightloaf's" → "bread loaf's", "C plus plus" → "C++") | Read the diff: `sed -n '/=== <slug>/,/=== /p' log \| grep -A4 "^BAD"` shows `replace: 'x' -> 'y'`. Add the spoken form to the lesson's `NUMBERS` (`{"15th": "fifteenth", "90s": "nineties"}`) or reword. **Stop re-taking after 3 identical scores.** |
| Spoken maths fails ASR ("t" collapsed, "log m", "S sub i") | Single letters and symbols | Say the role ("the target", "the distance from the source") and keep the symbols on screen. In maths lessons, brief the worker on this upfront. |
| `tools/script.py` banned "leverage" in a finance lesson | The banned-word regex was too broad | Ban only the buzzword verb: `\bleverag(e\|es\|ing) (our\|your\|the\|this\|these\|its\|existing)\b`. |

### Captions and export

| Problem | Cause | Solution |
|---|---|---|
| `captions.py` failed on a catchphrase repeated with identical audio | The matcher can't tell the repeats apart | Vary the wording of repeats in the script, or use `dev/captions_window.py <slug> 30` (windowed search). |
| "timing check failed; captions not written" | The master didn't match the scenes (stale or re-encoded) | Restitch first (`tools/restitch.sh`). Never write captions from a mismatched master. |
| `check-master.py` "+2 frames over plan" | Planner rounding | Not a failure; only "dropped" frames are. Document the ±2 tolerance in the tool (open). |
| No clear title card at the expected poster time | The subtitle fades in late | Grab 3 frames (for example at +0.0 / +1.0 / +1.8 s), look, pick. |

### User preferences (quotes)

- "why do you need the JDK, this is just supposed to be a explainer": no compile checks; review code by reading.
- "I said everything was pre approved right": jobs don't stop for script approval. Opus reviews instead.
- "switch to sonnet models for the subagents and verify with opus": Sonnet `lesson-worker` agents, with Opus supervising
  through complete briefs (`tools/brief-template.md`).
- "why so many agents use only 1 agent": one agent per task.
- "if the limits complete you are to restart once they are back" / "if the usage is within 97% stop".
- "do not delete the old video, I want to see them side by side": keep old masters and make labelled side-by-sides.
- Uploads stay manual: the user uploads to YouTube and pastes `https://youtu.be/<id> <slug>`. The parent verifies each
  title through oEmbed, swaps the embed, and reminds them to upload `exports/<slug>.srt`.
- Testing lessons (JaCoCo, PIT) must explain best practices and common pitfalls clearly (`cs5010.md`).

## Round 3 (2026-11-26 night): 14 lessons with Sonnet workers and Opus review

Gathered from the 12 worker reports and the Opus checkpoint reviews (Bridge, Prototype, JaCoCo, PIT and 8 code smells).

| Problem | Cause | Solution |
|---|---|---|
| ASR flagged correct takes: "fifty" → 50, "fourteen" → 14, "neighbour" → "neighbor", "km" → "kilometer" | The recognizer normalises digits and spelling | Add `numbers:` to script.md (`{"50": "fifty", "neighbor": "neighbour"}`) and rebuild. No re-synthesis is needed. A shared US/UK spelling map in `verify_voiceover.py` is proposed (needs the user's yes). |
| Short words still collapse: "do", "are", "callers" → "collars", "Trade" | Clause-final and short words | Reword after the first failed round ("So how can we…", "Those would be…", "Swap it"). |
| Labels and chips ran into the bottom-right corner mark (Divergent Change S7, Message Chains S7) | Rows of chips or labels laid out toward the bottom right | Keep every element ≥ 0.4 units left of and above the corner mark, and check the bottom-right of every last-beat frame on the contact sheet. |
| `>=` showed as `≥` in code chips | `C()` keeps JetBrains Mono ligatures on | Code operators outside `CodeBlock` use MarkupText with `liga=0,calt=0` (`nolig_chip`). The shared fix is pending the user's yes. |
| A wrong fact passed the worker's own checks ("unused *private* members may not be flagged") | It sounded plausible and wasn't sourced | Opus reads every narration line at Checkpoint 2. Workers source every tool or IDE behaviour claim in research.md, or drop it. |
| A hand-counted tool report was presented as real output (PIT's five mutants) | Illustrative numbers | Label stylised reports "simplified" on screen and in the article. |
| The course page's refactoring names differ from Fowler's (Replace Delegate with Inheritance vs Replace Inheritance with Delegation; Change Bidirectional Association to Unidirectional isn't in the 2nd edition) | Different catalogues | Use the course page's name, give Fowler's alias, and say which direction each move goes. |
| A published article linked to a draft lesson (a 404 in production) | The partner lesson wasn't published yet | At publish, unlink any `/blog/...` link whose target is still `draft: true`. List pending restores in PROGRESS.md and restore them when the target publishes, in **both** `site/` and `cs5010/`. |
| Local test posters were arbitrary frames | The worker grabbed any frame for its page check | The parent re-grabs the title card at export, and checks every poster by eye. |
| A worker ran 12 manim scene renders at once | Helper script with no limit | At most 3 manim processes per job; a TeX/text-SVG cache race fails a random scene. In 4K exports, re-render the failed scene alone, then `tools/restitch.sh`. |
| Final 480p stitched with a worker's own script | Speed | The final stitch must be `render.sh l` (pipeline fixes such as the audio gap fill live there). |
| Lessons landed at the floor of the length window (7:30–7:33) | Scripts at about 1,030–1,080 words | For 7.5–8.5 min, aim for 1,150–1,250 narration words. |
| Two different lessons had identical durations (452.253646 s) | Coincidence: the same frame count at 15 fps | Check that the files really differ (scene list, a frame each) before suspecting a copy. |
| `video.py` and articles generated from `dev/` pieces went stale | The worker edited the output, not the source | Note the generator in progress.md, edit the sources, and re-run the assembler before every render. |
| Recap chips clipped at the right frame edge and tiny (inappropriate-intimacy S12), with QA at 0/0 | check-overlaps and check-readability don't test frame edges or text size | Opus opens **every** contact sheet. Workers assert `right < frame_width/2 - 0.2` for wide rows, and keep labels ≥ 22. |
| 4K exports blocked the voice and QA of other jobs | One gpu lock | **4K exports go last** (user rule; CLAUDE.md §4). Queue approved lessons in PROGRESS.md and batch them when no job needs the GPU. |

## Round 4 (2026-11-27): how Sonnet workers behave, and how to brief them

Mined from the 23 transcripts written since round 2: 16 Sonnet lesson workers (28 lessons), 5 miners, 1 records worker
and 1 Haiku fetcher. Also from the Opus parent's 52 briefs and fix messages, and the 17 hand-back reports. Raw extracts are in
`dev/learnings-mine/r4/`: `parent-msgs.txt`, `handbacks.txt`, `turns.py`, and one digest per agent.

### Scorecard: what Opus had to fix after Checkpoint 2 (28 lessons)

| Kind of fix | Count | Lessons | Caught by the worker's own QA? |
|---|---|---|---|
| Clipped at the right frame edge | 6 | 5 recaps (shared `step_chain` + `fitw` bug), Flyweight S10 | no: overlaps and readability were 0, and the worker "looked at" the sheets |
| Catchphrase or clip overrun (> 1.5 s, or any overrun on a catchphrase) | 4 | Bellman-Ford, Currency, Prototype (2 clips each), Comments | the tool printed OVERRUN, but the worker reported it as accepted |
| Label on the corner mark | 2 | Divergent Change S7, Message Chains S7 | no |
| Ligatures in code chips (`>=` shown as `≥`) | 2 | JaCoCo, PIT | no |
| Wrong fact in the narration | 2 | Bridge (counting: "+4 per lens" should be +2), Dead Code (private vs public members, backwards) | no; both were in lessons **without** an Opus facts file |
| Honesty or consistency across the series | 2 | PIT (hand-counted report shown as real output), Mockito (exact `double` equality contradicts the JUnit lesson) | no |
| Leader line crossing code | 1 | Bellman-Ford S8 | no |
| Approved with no fixes | ~12 | set cover, Data Class, Speculative Generality, Temporary Field, Middle Man, Duplicate Code, Memento, Interpreter, JUnit, TDD, … | n/a |

Every fix message was applied correctly **in one round**; no fix had to be sent twice. Sonnet follows precise fixes well.
It misses what it has to *see*.

### How Sonnet behaves (patterns across the 16 workers)

| Behaviour | Evidence | What to do |
|---|---|---|
| **Follows exact instructions literally and well**: file, scene, value, code snippet | All 20 fixes were done in one pass; the copy-paste `step_chain` replacement worked in 4 lessons | Keep writing fixes as file + scene + clip key + exact new value or code, plus the check that proves it |
| **Weak at judging by eye**: it says "sheet looked at" and still misses clipping, the corner mark and ligatures | 10 of 20 fixes were visual, and every one had QA at 0/0 | Don't rely on looking. Brief **geometric asserts** in the code (`right < fw/2 - 0.4`, `bottom > -fh/2 + 0.6`, ≥ 0.4 from the corner mark) for every row, stack and chip group. Opus still opens every sheet |
| Its image reads are often heavily downscaled | Page screenshots read as "1280x12314, displayed at 208x2000"; nothing is legible at that size | Rule: crop page screenshots and tall sheets into pieces ≤ 1,600 px tall before reading them |
| Treats tool flags as negotiable when it has a reason | Catchphrase OVERRUNs were reported as "only delays the next clip" | State hard limits as numbers in the standing rules: no overrun on a catchphrase clip; ≤ 1.5 s on others |
| Invents facts that sound plausible when no source is given | Dead Code "private members may not be flagged"; Bridge counting | Opus writes `dev/<slug>-facts.md` (every number, API claim and course-page fact) **before** briefing. The lessons with facts files (JaCoCo, PIT, JUnit, Mockito, TDD, the algorithms) needed no fact fixes |
| Sounds honest and calibrated in its reports | Flagged its own hedges, small fonts, an analogy close to Singleton's, an identical-duration coincidence | Read the "open issues" in reports: they're reliable leads |
| Undershoots the length target | Scripts at 1,031–1,076 words, against a target of 1,150–1,250; Data Class added clips after the voice run | Put the word range in the brief **and** require the `tools/script.py check` word count in the report before any voice work |
| Builds its own generators (assembler, `gen_code.py`, `fill_article.py`), up to 37 helper scripts in one job | Good for byte parity; but T1's contact sheets were stale, and the scenes were edited in pieces | Accept it, but require progress.md to name the generator, and rebuild the sheets from `media/<slug>/videos/video/480p15/` after the **final** render |
| Uses its own stitch script instead of `render.sh l` | Jobs I and K (more than 20 own-stitch calls each) | Already a rule. Repeat it in the fix template ("re-stitch with `render.sh l`") |
| Parallel jobs in one series drift apart | Mockito used exact `double` asserts while JUnit taught the delta | A **SERIES CONVENTIONS** block in each sibling brief: shared class names, assert style, versions, vocabulary |
| Runs relative-path Python heredocs without `cd`, and the classifier denies them | 2 denials, both fixed by retrying with `cd /abs/repo &&`; a third for `kill` + `rm` of logs in one command | Rule: every Bash command starts with `cd <repo> &&`; never mix kill and rm in one command |
| No longer ends turns early to wait (round 2's main problem) | 0 premature stops in 16 workers; they waited in background `until` loops | Keep the "only end your turn when finished or truly blocked" rule |
| Fixes sent mid-run arrive as system reminders, and get applied | All fix messages landed during work, not at the end | Send fixes as soon as a review is done; there's no need to wait for the hand-back |
| Resumes cleanly from progress.md | L2/M2/N2 resume briefs (1.6–1.8 k chars) finished with no re-work | Pause messages ask for progress.md with exact next commands; resume briefs point at it and list only the delta |

### Prompting style that worked (keep doing)

1. **Settle the facts first, in a file.** The brief points at `dev/<slug>-facts.md`; the worker builds, it doesn't research what's true.
2. **One shared common brief per series** (`dev/briefs/code-smells-common.md`) plus a short per-job brief (3–4 k chars). The common file carries
   the house rules for the series, so the job briefs only hold the topic.
3. **Name the analogy and the example** (checked against `generations.md` "Already taken") rather than letting the worker choose.
4. **Fix messages**: verdict first ("X approved, Y approved apart from…"), then numbered fixes with file / scene / clip key, the exact
   new text or code, the minimal re-render, the proof ("grep OVERRUN prints nothing", "open the S7 sheet"), the progress.md
   line to add, and the report size ("3-line report. No 4K.").
5. **Say what not to touch** when the parent takes over ("approved and exporting in 4K, don't touch it").
