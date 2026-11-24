# Learnings: State Pattern video (ManimCE + qwen-tts + qwen-asr)

Errors hit while building this project, what caused them, and the fix that stuck.
Read this before changing the pipeline or starting a similar video.

---

## Pipeline at a glance

```
narration.py ──► generate_voiceover.py (.venv-tts, Qwen3-TTS 1.7B, 1 take/line + auto re-takes)
             ──► verify_voiceover.py --pick (.venv-asr, Qwen3-ASR 1.7B + ForcedAligner 0.6B)
             ──► state_pattern.py scenes (.venv, ManimCE) ──► ffmpeg concat ──► StatePattern_<res>.mp4
```

`./render.sh [l|m|h|k]` runs all of it (default `k` = 4K; test with `l`). Only changed narration lines are re-synthesized.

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

- **The stitched MP4 disappeared once** right after rendering (cause outside this pipeline: check Trash / sync tools). Recover in seconds by re-running the concat step from `media/videos/state_pattern/<res>/*.mp4`.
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
