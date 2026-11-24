---
name: mermaid-diagrams
description: Choose and write the right Mermaid diagram for web lesson content (state machines, class structure, call sequences, decisions, comparisons) and render it CSP-safe for the Hugo/Doks site in site/. Use whenever writing or editing an article in site/content, or when the user asks for diagrams, visuals, flowcharts, UML, sequence/state diagrams.
---

# Mermaid diagrams for lesson articles

Articles must be **visual**: every concept that has a shape (states, structure, flow of calls,
decisions, before/after comparisons) gets a diagram. Never ASCII art. Tables are for
tabular data (lookup tables, comparisons with columns); diagrams are for relationships.

## 1. Pick the right diagram

| What you're showing | Use | Example in `state-pattern` |
|---|---|---|
| States + events/transitions, lifecycles, workflows | `stateDiagram-v2` | traffic light, vending machine, document workflow |
| Classes, interfaces, inheritance/composition (pattern structure) | `classDiagram` | Context / State / ConcreteStates |
| Calls between objects over time, "what happens when…" | `sequenceDiagram` | running the vending machine |
| A decision or "when to use it" | `flowchart TD` with `{diamond}` nodes | when to use / skip State |
| One input branching into outcomes | `flowchart TD` | one button → three behaviors |
| Cause → ripple effects (a change touching many places) | `flowchart LR` fan-out | MAINTENANCE requirement → every method |
| Side-by-side comparison of two designs | `flowchart LR` with two `subgraph`s (`direction TB` inside) + `~~~` link | sliced by event vs by state; Strategy vs State |
| A pipeline / recap chain of ideas | `flowchart LR`, ≤ 4–5 short nodes | behavior table → class → cartridge |
| An analogy mapped onto code | `flowchart LR` (concept node → code node) | console slot → current state cartridge |
| Timelines / history | `timeline` (only if truly chronological) | (none) |
| Tabular data, definitions, comparisons by attribute | **Markdown table**, not a diagram | vocabulary, State vs Strategy table |

Rules of thumb: **one idea per diagram**; ≤ ~10 nodes; put the diagram right after the
paragraph that introduces it; mirror the video's visuals (same names, same colors) so readers
and viewers see the same picture.

## 2. Syntax that works here (tested)

```mermaid {alt="Describe what the diagram shows, for screen readers." caption="Optional caption shown under it."}
stateDiagram-v2
  [*] --> NoCoin
  NoCoin --> HasCoin: insertCoin()
  HasCoin --> SoldOut: pressButton() [stock = 0]
  class NoCoin nocoin
  class HasCoin hascoin
  class SoldOut soldout
```

- **Always add `{alt="…"}`** (accessibility; also used as the image alt). `caption` is optional.
- **Colors = semantic classes only**: `good`, `bad`, `warn`, `hl`, `muted`, `amber`, and the
  lesson palettes `nocoin`, `hascoin`, `soldout`, `maint` (state-pattern) and `guitar`, `drum`,
  `piano`, `violin`, `compile`, `runtime` (dynamic-dispatch). Apply with `class A,B good` (flowchart,
  stateDiagram). **Never write hex colors or `classDef`/`style` yourself**: the renderer injects
  theme-correct definitions for light and dark mode; hard-coded colors break dark mode.
- Quote labels containing `()`, `:`, `=`, `[` or quotes: `A["pressButton()"]`; line breaks with `<br/>`.
- Edge labels: `A -->|label| B` (flowchart), `A --> B: label` (state), `A->>B: msg` (sequence).
- Sequence: `actor` for people, `participant X as Name`; use `Note over A,B: …` (not `rect rgb(...)`).
- Class diagrams: `<<interface>>`, `o-->` (has-a), `<|..` (implements), `<|--` (extends),
  `note for Class "…"`.
- Side-by-side subgraphs: outer `flowchart LR`, each `subgraph` with `direction TB`, joined by `A ~~~ B`.

**Don't use**: `mindmap` (crashes with the CSP-safe `htmlLabels:false` renderer), emojis inside
diagrams (missing glyphs), `click`/links/JS callbacks, `%%{init}%%` theme overrides, very long
`direction LR` chains.

## 3. Size

The renderer warns when a diagram is **wider than 900px** (it would be scaled down to unreadable
text in the article column). Fix by switching to `TD`, stacking subgraph contents (`direction TB`),
shortening labels, or splitting into two diagrams. A slightly-over sequence diagram is acceptable.

## 4. Render + verify (required before finishing)

The site's CSP blocks client-side Mermaid, so diagrams are **pre-rendered** to static SVG:

```bash
cd site
npm run diagrams                     # renders new/changed blocks → static/diagrams/<md5>-{light,dark}.svg
node scripts/preview-diagrams.mjs static/diagrams ../dev/sheets/diagrams.png   # look at them (light + dark)
npm run build                        # fails if a block wasn't rendered
node scripts/check-page.mjs /blog/<section>/<slug>/ ../dev/sheets/page        # real CSP: violations + broken images
```

- Look at the preview image yourself: check label clipping, mid-word wraps, dark-mode contrast.
- `static/diagrams/` is **committed** (production builds don't run Puppeteer). Orphans are pruned
  automatically. Re-render everything after changing the renderer: `npm run diagrams -- --force`.

## How the pipeline works (for debugging)

- `site/scripts/render-mermaid.mjs`: extracts ```` ```mermaid ```` blocks from `content/**/*.md`,
  hashes the trimmed source (md5, same as Hugo's `.Inner | strings.TrimSpace | md5`), runs
  `mmdc` (light + dark `base` themes, `htmlLabels:false`, Arial), then **bakes computed styles into
  SVG attributes in headless Chrome** and strips all `<style>`/`style`/`class` (SVGO's
  `inlineStyles` crashes on mermaid `classDef` CSS), then SVGO-minifies and sets the intrinsic size.
- `site/layouts/_markup/render-codeblock-mermaid.html`: replaces each block with two `<img>`s
  (`.diagram-light` / `.diagram-dark`, toggled by `[data-bs-theme]` in `assets/scss/common/_custom.scss`).
  It intentionally does **not** set `hasMermaid`, so Doks' CDN script is never loaded.
- Headless Chrome comes from Puppeteer's cache (`npx puppeteer browsers install chrome-headless-shell`).
