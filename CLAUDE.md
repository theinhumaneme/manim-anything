# CLAUDE.md: Lesson Studio (text + video explainers)

This repo turns one programming concept (design pattern, code smell, fundamental)
into **two equivalent lessons**:

1. **Web article**: written for the static site in `site/` (if one exists).
2. **Narrated video**: Manim animation + Qwen3-TTS voiceover, verified with Qwen3-ASR.

Readers and viewers must get **the same content**: same story, same analogies, same
examples, same code. The video is embedded in the article (start or end) for visual learners.

> Before touching the video pipeline or the site, read **`LEARNINGS.md`**. It records every error
> already hit (TTS mumbling, aligner false positives, Manim animation gotchas, fonts, theme,
> Mermaid under the CSP, site toolchain, git) and the fix that stuck.

---

## 0. Always ask first: never generate unasked

At the start of every request, before writing any content:

1. **Identify the topic.** Check `blog-post-titles.md` (the backlog) and the site's content
   folders to see whether it already exists. If it does, ask whether to update or skip it.
2. **Detect what can be produced**:
   - **Web**: look for a static-site generator in `site/` (or the repo):
     `hugo.toml`/`config/_default/` (Hugo), `astro.config.*` (Astro), `docusaurus.config.*`,
     `mkdocs.yml`, `_config.yml` (Jekyll), `.eleventy.js`, `next.config.*` + MDX, etc.
     **If no site exists, do not offer or produce web content.**
   - **Video**: `.venv`, `.venv-tts`, `.venv-asr` and `render.sh` exist (see §4). Lessons with a video
     have `lessons/<slug>/video.py`.
3. **Ask the user** with `AskUserQuestion`, one question per decision:
   - Outputs: **Web article / Video / Both** (only list what was detected).
   - If video: audience, target length, code language (default **Java**), preferred examples or analogies,
     and **whether a 1080p copy is needed in addition to the default 4K** (videos are rendered in
     4K by default because most get published).
   - If both: **video placement** in the article: **top** (watch first) or **end** (recap).
4. Generate **only** what the user confirmed. If they decline one output, don't produce it,
   but keep the shared outline (§1) so it can be added later with full parity.

Also confirm before: refactors of the pipeline, installing tools (e.g. `brew install hugo`,
Homebrew taps, binaries in PATH dirs), committing/pushing, and anything that publishes
(deploys, uploads).

---

## 1. Shared lesson outline: the single source of truth

Both formats are derived from one file: **`lessons/<slug>/outline.md`**
(`<slug>` = kebab-case topic, e.g. `state-pattern`, `shotgun-surgery`).

Write it first (use the `manim-composer` skill's research + narrative structure even if only
web content was requested), with numbered sections `L1 … Ln`, each containing:

| Field | Purpose |
|---|---|
| **Point** | the one idea this section teaches |
| **Analogy** | the real-world comparison (e.g. game-console cartridges) |
| **Example** | the concrete running example (e.g. vending machine) |
| **Code** | exact snippet(s), identical in article and video |
| **Visual** | what the video shows (becomes the scene spec) |
| **Takeaway** | the one-line summary |

Narrative shape that worked (State pattern): hook (the puzzle) → simple analogy and vocabulary →
naive solution → why it breaks → **the key insight** → building the pattern → anatomy and design
choices → second, realistic example → comparison with the commonly confused pattern →
when to use it / when not → recap with the catchphrase.

### Parity rules (non-negotiable when producing both)

- Same section order; every `L#` appears in both formats.
- Same analogies, examples, names, and **byte-identical code** (copy from the outline).
- Every narration clip's idea appears in the article. The article may *add* depth (full code
  listing, FAQ, references, links) but must never contradict or drop a point.
- Same catchphrases / takeaways (e.g. "Group code by state, not by event.").
- Finish with a **parity table** in `lessons/<slug>/parity.md`:
  `L# | article heading | video scene + narration keys | ✓`.

---

## 2. Web article (only if a site exists and the user said yes)

### This repo's site: Hugo + Doks (Thulite) at `site/`

- **Location**: `site/content/blog/<section>/<slug>/index.md` where `<section>` is
  `patterns`, `code-smells`, or `fundamentals` (matches `blog-post-titles.md` headings).
  Permalink: `/blog/<section>/<slug>/`.
- **Front matter** (mirror the existing `_index.md` files):

  ```yaml
  ---
  title: "State Pattern"
  description: "One-sentence SEO description."
  summary: "One or two sentences shown in lists."
  date: 2026-11-24T00:00:00-05:00
  lastmod: 2026-11-24T00:00:00-05:00
  draft: false
  weight: 50
  categories: ["Design Patterns"]   # or "Code Smells" / "Fundamentals"
  tags: ["behavioral", "gof"]
  contributors: []
  pinned: false
  homepage: false
  params:
    seo:
      title: ""
      description: ""
      canonical: ""
      robots: ""
  ---
  ```

- **Markdown rules**: headings start at `##` (TOC covers h2–h3). Fenced code **must** name
  the language (```` ```java ````; `guessSyntax = false`). Tables, `$$…$$` math and raw HTML
  are enabled (`goldmark.renderer.unsafe = true`).
- **Diagrams are required: use the `mermaid-diagrams` skill** (`.claude/skills/mermaid-diagrams/`)
  for every article. Each concept with a shape gets the *right* diagram type: state machines →
  `stateDiagram-v2`, pattern structure → `classDiagram`, calls over time → `sequenceDiagram`,
  decisions/"when to use" → `flowchart TD` with diamonds, before/after or X-vs-Y → `flowchart LR`
  with two subgraphs, change ripple → fan-out flowchart, recap → short chain. Tables only for
  tabular data. **No ASCII-art diagrams.** Mirror the video's visuals (same names, same state
  colors via semantic classes `nocoin`/`hascoin`/`soldout`/`maint`/`good`/`bad`/`warn`/`hl`/`muted`).
  Every block has `{alt="…"}`. Never hard-code colors (it breaks dark mode).
- **Diagrams are pre-rendered** (the CSP blocks client-side Mermaid): `npm run diagrams` writes
  CSP-safe light/dark SVGs to `site/static/diagrams/` (committed; production doesn't render them).
  The build fails if a block wasn't rendered. Fix any `> 900px wide` warning.
- **CSP is strict** (`site/static/_headers`, `site/netlify.toml`): `default-src 'self'`,
  `style-src 'self'`, no inline scripts.
  - **No `style="…"` attributes and no `<script>`** in content; use Bootstrap utility classes
    (`w-100`, `rounded`, `ratio ratio-16x9`, `my-4`).
- **Video hosting plan (user decision)**: final videos go to **YouTube** once all lessons are
  rendered. Until then, use a **local `<video>` player for testing**; the files live in
  `site/static/videos/`, which is **gitignored** (never commit or deploy them).
  1. Copy the render plus a poster frame:
     ```bash
     cp <slug>_2160p60.mp4 site/static/videos/<slug>.mp4
     # poster = the title card: grab 2-3 candidate frames from the hook scene, look, pick one
     ffmpeg -y -ss <title-card-time> -i <slug>_2160p60.mp4 -frames:v 1 -vf scale=1920:-1 -q:v 3 \
            site/static/videos/<slug>-poster.jpg
     ```
  2. Put it at the agreed placement (top or end) with the CSP-safe shortcode
     (`site/layouts/_shortcodes/lesson-video.html`):
     ```text
     {{< lesson-video src="/videos/<slug>.mp4" poster="/videos/<slug>-poster.jpg" title="<Title>" >}}
     ```
  3. **After uploading to YouTube**: swap to `{{< lesson-video youtube="<VIDEO_ID>" title="<Title>" >}}`,
     update the Video line in `lessons/<slug>/outline.md` and the header of `parity.md`, re-check the
     page (isolated build + `check-page.mjs`), and mark the topic ✅ in `blog-post-titles.md`.
     The CSP already allows it (`frame-src https://www.youtube-nocookie.com` in both
     `site/static/_headers` and `site/netlify.toml`, approved by the user). Don't use Hugo's
     built-in `youtube` shortcode, because it can emit inline styles that `style-src 'self'` blocks.
- **Cross-links**: link related topics (e.g. State ↔ Strategy, Switch Statements, Polymorphism)
  **only if those pages exist**; the backlog posts were removed, so check `site/content` first.
- **Toolchain**: latest Hugo (Homebrew, 0.170+) + **Dart Sass** (`sass` on PATH). The theme was
  upgraded to `thulite` 3 / `@thulite/core` 2 / `doks-core` 1.9.4, which uses Dart Sass.
  **The Doks theme (`doks-core`) is a git submodule at `site/themes/doks-core`** (pinned to tag
  v1.9.4, mounted in `config/_default/module.toml`), not an npm package: clone with
  `--recurse-submodules` (or `git submodule update --init`); upgrade with
  `git -C site/themes/doks-core checkout <tag>`. Its JS deps (`@thulite/bootstrap`, `clipboard`,
  `flexsearch`, `basiclightbox`) are direct deps in `site/package.json`. Old Hugo
  ≤ 0.169 libsass builds no longer apply. Production (`netlify.toml`) still pins Hugo 0.156
  and doesn't install Dart Sass: update its build before the next deploy (ask first).
- **Verify** (all required):
  ```bash
  cd site
  npm run diagrams                                   # render new/changed diagrams
  node scripts/preview-diagrams.mjs static/diagrams ../dev/sheets/diagrams.png   # inspect light + dark
  npm run build                                      # must end with no ERROR
  node scripts/check-page.mjs /blog/<section>/<slug>/ ../dev/sheets/page        # real CSP headers:
                                                     # 0 violations, 0 broken images, screenshots
  ```
  Run these with the dev server **stopped** (it rewrites `public/` with localhost URLs and the
  check reports bogus CSP errors). Look at the screenshots/preview yourself (clipping, wraps,
  dark-mode contrast), then start
  `npm run dev` (in the background) and give the user the URL Hugo prints (it falls back to a
  random port when 1313 is busy) + `/blog/<section>/<slug>/`.
  Tooling: Mermaid CLI + SVGO are site devDependencies; headless Chrome comes from
  `npx puppeteer browsers install chrome-headless-shell`.

### Any other SSG

Follow that generator's conventions (content folder, front-matter schema, code-fence and
media handling), inspect 1–2 existing pages as the template, respect its CSP/headers,
self-host the video, and run its build command to verify.

---

## 3. Writing style (both formats)

- Audience default: intermediate developers who know OOP but not formal patterns.
- Tone: warm, curious, concrete; acknowledge the "obvious" naive solution fairly before
  showing why it breaks. Pose the question before the answer.
- Each concept: **analogy → concrete example → code → generalization → takeaway**.
- Always include: a common misconception, a "when not to use it", and one realistic example.
- Narration is written for the ear: short sentences, spoken forms of identifiers
  ("has coin state", not `HasCoinState`), numbers that read naturally.

---

## 4. Video pipeline

Every lesson lives in `lessons/<slug>/`; the shared pipeline stays at the repo root and picks
the lesson from `LESSON=<slug>` (`lesson.py`; a manual `manim lessons/<slug>/video.py …` run infers
it from the path).

```
lessons/<slug>/outline.md ─► lessons/<slug>/scenes.md (manim-composer skill)
lessons/<slug>/narration.py ─► generate_voiceover.py (.venv-tts) ─► verify_voiceover.py --pick (.venv-asr)
            ─► lessons/<slug>/video.py scenes (.venv, ManimCE) ─► ffmpeg concat ─► <slug>_<res>.mp4
```

| File | Role |
|---|---|
| `lessons/<slug>/narration.py` | `NARRATION = {key: text}` (one key per animation block), `SPEAKER`, `INSTRUCT`, optional `NUMBERS` (spoken forms for the ASR check) |
| `lessons/<slug>/video.py` | the lesson's scenes + lesson-specific helpers; `SCENES` list sets render order; code strings copied from the outline |
| `lessons/<slug>/audio/` | picked clips + `manifest.json`; `audio/cand/` = all takes (gitignored) |
| `lesson.py` | resolves `LESSON`, exposes the lesson's narration and audio dir (no dependencies; imported by all three venvs) |
| `generate_voiceover.py` | Qwen3-TTS 1.7B CustomVoice (`aiden`), calmer sampling, 1 take/line, `--add-take` for re-takes; caches by hash |
| `verify_voiceover.py` | Qwen3-ASR-1.7B transcript + Qwen3-ForcedAligner-0.6B word timing (function words ignored); `--pick` best take, `--repick` re-rank all; writes `<audio>/retake.txt` |
| `components.py` | theme, fonts, `VoiceScene` (`with self.voice(key) as v:`), `CodeBlock`, `StateDiagram`, `UMLClass`, `Cartridge`, `VendingMachine`, …; sends Manim output to `media/<slug>/` |
| `render.sh [l\|m\|h\|k]` | needs `LESSON=<slug>`; voiceover → verify/re-take loop → parallel (staggered) scene renders → concat; default `k` (4K) |

Commands (`L=<slug>`, e.g. `L=state-pattern`):

```bash
# Iterate LOW, export HIGH once:
.venv/bin/manim -ql --disable_caching lessons/$L/video.py S3NaiveSwitch   # one scene, 480p15 (seconds)
LESSON=$L ./render.sh l              # whole video at 480p15: all testing / visual QA / sync checks
LESSON=$L ./render.sh m              # 720p30: optional check of fine detail (small text, thin lines)
LESSON=$L ./render.sh                # FINAL export only: 4K 2160p60 (default), once everything passes
LESSON=$L ./render.sh h              # 1080p60 copy, only if the user asked for one
VOICE_DEBUG=1 LESSON=$L ./render.sh l          # sync timing per clip in media/$L/log_*.txt (OVERRUN flags)
LESSON=$L HF_HUB_OFFLINE=1 .venv-asr/bin/python verify_voiceover.py   # re-check all clips
```

### Fixed style decisions (user-approved; don't change without asking)

- **Voice**: `qwen-tts` (Qwen3-TTS 1.7B CustomVoice, speaker `aiden`); **ASR**: `qwen-asr`
  (Qwen3-ASR-1.7B), not Whisper.
- **Fonts**: **Open Sans** for regular content; **JetBrains Mono only for code** (`T()` vs `C()`
  in `components.py`). The LCD display widget stays monospace.
- **Theme**: **flat neutral slate `#2A2F37`, no grid** (panels `#1E2228`/`#343A44`, dim text
  `#9AA4B2`), baked into the camera background. Chosen by a YouTube-compression test: the faint
  grid doubled background artifacts and saturated navy compressed worse. **No gradients,
  vignettes or fine low-contrast textures** (they band or block after YouTube's re-encode).
- **Encoding**: `manim.cfg` sets x264 **CRF 16, preset slow, tune animation, BT.709 tags** for a
  YouTube-grade master (Manim's default CRF 23 gave ~1 Mbps at 4K).
- **Resolution**: **test at low resolution, export the final in 4K.** Every iteration (layout fixes,
  timing, re-checks after an edit) uses `-ql` / `./render.sh l` (480p15). The single final export
  is 4K 2160p60 (`./render.sh`); ask whether a 1080p copy is also needed. Never use 4K (or 1080p)
  to check a change: it costs about 8× the render time of 480p with nothing gained.
- **Colors**: each state/concept keeps one color everywhere; yellow `#FFE14D` = transitions/emphasis.
- Code examples in **Java** unless the user picks another language.

### Workflow for a video

1. `manim-composer` skill → `lessons/<slug>/scenes.md` (from the outline). Then `manimce-best-practices` for code.
2. Write `lessons/<slug>/narration.py` keys that match scene blocks; animate inside `with self.voice(key) as v:`
   using `self.wait_until(v, frac)` so visuals land on the spoken words.
3. Iterate at **480p only**: render changed scenes with `-ql`, build per-scene contact sheets
   (`ffmpeg -vf "fps=1/N,scale=427:-1,tile=4x4"`), look for overlaps, clipping and hidden text,
   fix, repeat. Show the user low-res previews when they need to judge something.
4. When everything passes (and the user is happy), run the **one final export** with
   `tools/export-all.sh <slug>` (4K via `render.sh k` under the GPU lock, master saved to
   `exports/`, copied to `site/static/videos/`, title-card poster). Add `./render.sh h` only if the
   user wants 1080p. If a master goes missing but its 4K scenes still exist, rebuild it in seconds
   with `tools/restitch.sh <slug>`. Never re-render just to get the file back.

### Parallel work (several lessons at once)

The user decides how many parallel jobs to run (default **two**). Each job owns whole lessons
and builds them one after another. The parent session owns shared files and final exports.

- **Locks** (`tools/with-lock.sh <name> <cmd>`, an atomic mkdir in `/tmp`; stale locks break
  themselves): **`gpu`** wraps every `render.sh` run and anything using `.venv-tts`/`.venv-asr`
  (one TTS model at a time; the 24 GB machine can't hold four). **`diagrams`** wraps
  `npm run diagrams` (shared `static/diagrams/`, orphan pruning).
- **Isolated site builds**: `cd site && hugo --minify --gc --destination ../dev/site-<slug>`, then
  `SITE_PUBLIC=../dev/site-<slug> node scripts/check-page.mjs /blog/<section>/<slug>/ …`. Never build
  into `site/public`, and never start or stop someone else's dev server.
- **Shared files are parent-only**: `components.py`, `lesson.py`, `render.sh`, the voiceover
  scripts, `manim.cfg`, `site/scripts|layouts|config|assets`, `CLAUDE.md`, `LEARNINGS.md`,
  `.claude/`. Jobs report needed shared changes instead of making them. Diagram colors: use the
  existing semantic classes plus the generic palette `c1`…`c6` (no new classes per lesson).
- **Other Claude sessions** may be active: check `ListAgents` and `git status`, message peers about
  which slugs you're taking and which shared files you touch, and use exact-match patches.
- **Briefing a job**: give it the user's decisions (outputs, placement, voice, length, audience,
  language), the slug/section/article path, the content notes, the rules above, the verification
  list (480p render + clips pass, contact sheets inspected, diagrams in both themes ≤ 900px,
  isolated build + check-page, parity), and a short report format. Jobs stop at 480p; the parent
  runs `tools/export-all.sh` afterwards.
- **Usage limits**: two jobs at ~400k tokens and ~1 h each can hit the 5-hour usage limit. A stopped
  job keeps its files; resume it with a message (don't relaunch it) after the reset.

### New lesson checklist

`mkdir lessons/<slug>` → `outline.md` → `scenes.md` → `narration.py` → `video.py` (start from an
existing lesson's header: it puts the repo root on `sys.path` and does `from components import *`).
Lesson-only illustrations stay in `video.py`; move a helper into `components.py` only once a second
lesson needs it. The per-lesson refactor was verified by re-rendering the State pattern at 480p
(same 56 cached clips, same layout).

---

## 5. Repo map

```
CLAUDE.md               this file
LEARNINGS.md            errors → causes → fixes (read before changing the pipeline)
blog-post-titles.md     topic backlog, grouped by site section; ✅ = published (slug + YouTube id)
lesson.py, components.py, generate_voiceover.py, verify_voiceover.py, render.sh   shared pipeline
manim.cfg               x264 CRF 16 / slow / tune animation / BT.709 for every render
tools/with-lock.sh      named machine-wide locks (gpu, diagrams) for parallel jobs
tools/export-all.sh     4K export of every (or named) lesson → exports/ + site/static/videos/ + poster
tools/restitch.sh       rebuild a 4K master from existing 4K scenes (no re-render)
exports/                4K masters for upload (gitignored *.mp4; root-level MP4s have vanished twice)
lessons/<slug>/         outline.md (single source of truth), parity.md, scenes.md, narration.py,
                        video.py, audio/ (gitignored)   12 lessons so far (see blog-post-titles.md)
fonts/                  Open Sans + JetBrains Mono (+ OFL licenses), registered via manimpango
media/<slug>/           Manim output, scene MP4s under media/<slug>/videos/video/<res>/ (gitignored)
<slug>_<res>.mp4        stitched videos at the repo root (gitignored, transient: something outside the
                        pipeline has deleted them twice; keep masters in exports/)
site/                   Hugo + Doks website (Cloudflare Pages / Netlify configs)
  scripts/render-mermaid.mjs   pre-render ```mermaid → static/diagrams/*.svg (CSP-safe)
  scripts/preview-diagrams.mjs contact sheet of all diagrams (light + dark)
  scripts/check-page.mjs       serve public/ (or $SITE_PUBLIC) with real _headers CSP, report violations, screenshot
  scripts/deploy.sh            build to a temp dir, check (no localhost URLs, no local /videos/ embeds,
                               files ≤ 25 MiB), then `wrangler pages deploy` to Cloudflare Pages (asks first)
  layouts/_markup/render-codeblock-mermaid.html   swaps blocks for the pre-rendered SVGs
  layouts/_shortcodes/lesson-video.html           local <video> now, YouTube later
.claude/skills/         manim-composer, manimce-best-practices, manimgl-best-practices, mermaid-diagrams
voices/                 voice-clone guide, phoneme passage + checker, denoise and clone test scripts
                        (recordings are *.wav, so gitignored)
.venv / .venv-tts / .venv-asr   separate envs for Manim, qwen-tts, qwen-asr (never merge)
dev/                    scratch scripts, contact sheets, backups (gitignored, safe to delete)
```

### Git

- The project is a git repo (`main`). **Tracked**: code, lessons, `site/` (incl. pre-rendered
  `site/static/diagrams/`, which must be committed), fonts + licenses, skills, docs.
  **Ignored**: all video and audio (`*.mp4`, `*.wav`, `audio/`, `site/static/videos/`), `media/`,
  venvs, `site/node_modules`, `site/public`, `dev/`.
- Commit only when the user asks; end messages with the Co-Authored-By line. In `.gitignore`,
  comments go on their own line (trailing `# …` breaks the pattern). No remote is configured;
  ask before adding one or pushing.

## 6. Don'ts

- Don't generate an output the user didn't confirm, or web content when no site exists.
- Don't let the article and video drift: update the outline first, then both.
- Don't ship an article without diagrams, with ASCII-art diagrams, or with diagrams you
  haven't looked at in both light and dark mode.
- Embed videos only through the `lesson-video` shortcode (local file now, `youtube=` later);
  never use inline styles/scripts or other third-party embeds on the site (CSP).
- Don't render 1080p/4K to test a change; iterate at 480p and export 4K once.
- Don't run two TTS/ASR jobs or two `npm run diagrams` at once: go through `tools/with-lock.sh`.
- Don't commit or deploy files in `site/static/videos/` (local test copies only).
- Don't chain `.animate` steps that undo each other, and don't `Indicate` a background shape
  (see `LEARNINGS.md`).
