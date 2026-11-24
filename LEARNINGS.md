# Learnings: lesson videos (ManimCE + qwen-tts + qwen-asr)

Errors hit while building this project, what caused them, and the fix that stuck.
Read this before changing the pipeline or starting a similar video.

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
| `set_opacity` on a node made fills solid | `set_opacity` sets fill too | Dim with `set_stroke(opacity=…)` + `set_fill(opacity=…)` separately. |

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

## Visual theme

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

## Website diagrams (Mermaid under a strict CSP)

| Problem | Cause | Fix |
|---|---|---|
| First article had ASCII sketches, no real diagrams | No diagram rule existed | `CLAUDE.md` + skill `.claude/skills/mermaid-diagrams/` require the right Mermaid type per concept |
| Doks' built-in Mermaid can't run | It imports Mermaid from `cdn.jsdelivr.net` (blocked by `script-src 'self'`), and Mermaid output uses inline `<style>`/`style=""` (blocked by `style-src 'self'`) | **Pre-render** with `site/scripts/render-mermaid.mjs`; override `layouts/_markup/render-codeblock-mermaid.html` to emit `<img>`s (never sets `hasMermaid`, so no CDN script) |
| SVGO `inlineStyles` crashed ("before doesn't belong to list") | css-tree bug on Mermaid `classDef` CSS with `onlyMatchedOnce:false` | Bake **computed styles** into SVG attributes in headless Chrome, strip all `<style>`/`style`/`class`, then SVGO only minifies |
| Light-coloured `classDef` unreadable in dark mode | Hard-coded hex fills | Semantic classes (`good`, `bad`, `warn`, `hl`, `muted`, `nocoin`…) injected per theme by the renderer; authors never write colors |
| "MaintenanceStat / e" broken mid-word | Non-HTML labels wrap at 200px | `flowchart.wrappingWidth: 260` |
| Sequence-diagram note text invisible in dark mode | `noteTextColor` not set | Set `noteTextColor` in both themes |
| Wide LR diagrams unreadable when scaled to the column | Long horizontal chains / side-by-side LR subgraphs | Renderer warns > 900px; use TD, `direction TB` inside subgraphs, shorter labels |
| `mindmap` failed | Incompatible with `htmlLabels:false` | Don't use mindmap; use a flowchart |
| No browser for mermaid-cli | npm skipped Puppeteer's postinstall; no Chrome installed | `npx puppeteer browsers install chrome-headless-shell` |
| Preview images blank | `setContent` page can't load `file://` | Embed SVGs as data URIs (`scripts/preview-diagrams.mjs`) |
| Verifying CSP locally | `hugo server` doesn't send `_headers` | `scripts/check-page.mjs` serves `public/` with the real `/*` headers and reports violations/broken images in light + dark |

## Site toolchain

- Homebrew Hugo 0.170 removed libsass; the old Doks theme hard-coded it. Upgraded to `thulite` 3 /
  `@thulite/core` 2 (Dart Sass). Dart Sass must be on PATH (user installed it). Production
  (`netlify.toml`) still pins Hugo 0.156 and doesn't install Dart Sass: update before deploying.
- Dart Sass via Homebrew needs the third-party `dart-lang/dart` tap (user's call), so don't add taps
  or binaries to system PATH dirs without asking.

## Render efficiency

- Several full-video re-renders this session ran at 1080p/4K just to check small fixes. Rule (user):
  **all testing at 480p** (`-ql`, `./render.sh l`), and **one final 4K export** (`./render.sh`) at the
  end. 4K costs about 8× the 480p render time and adds nothing to a layout/timing check.

## Git

- The repo tracks code, lessons, the site (with pre-rendered `site/static/diagrams/`), fonts (with
  their OFL licenses, which redistribution requires), and skills. **Videos and audio are excluded**
  (`*.mp4`, `*.wav`, `audio/`, `media/`, `site/static/videos/`), as are the venvs, `node_modules`,
  site build output and `dev/`. A fresh clone regenerates narration on the first `./render.sh`.
- `.gitignore` gotcha: **comments must be on their own line**. `media/   # comment` is a pattern
  containing the comment text and matches nothing; it staged ~1,000 unwanted files once.
- Before the first commit, `git rm --cached` refuses to unstage without `-f`; with no commits yet,
  simply `rm -rf .git && git init` is cleaner.
- An empty `package-lock.json` appeared at the repo root from running `npx`/`npm` outside `site/`.
  Run npm commands from `site/` only.

## Site decisions (user-approved)

- CSP extended with `frame-src https://www.youtube-nocookie.com` (both `static/_headers` and
  `netlify.toml`) for the future YouTube embeds; nothing else was loosened.
- `lesson-video` shortcode: local `<video>` (testing) or `youtube="<id>"` (privacy-enhanced iframe in
  a `ratio ratio-16x9` div); Hugo's built-in `youtube` shortcode can emit inline styles, so it's avoided.
- `hugo server` picks a random port if 1313 is busy: use the URL it prints.
- **Never run `hugo` builds or `check-page.mjs` while `npm run dev` is running.** The dev server
  rewrote `public/` with its own `localhost:<port>` URLs, so the check saw every asset as
  cross-origin (dozens of bogus CSP errors, all diagrams "broken"). Stop the dev server, rebuild, check.
- The YouTube iframe is `loading=lazy`: a full-page headless screenshot shows a blank box. To verify,
  scroll it into view and inspect the frame (it showed the "State Pattern Explainer" player).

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

## YouTube compression (background + master)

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
  `bash -c '…'`, and avoid unquoted globs that zsh reports as "no matches found".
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
