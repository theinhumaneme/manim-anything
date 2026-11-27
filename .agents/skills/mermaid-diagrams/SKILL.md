---
name: mermaid-diagrams
description: Choose and write the right Mermaid diagram for a project's optional article (state machines, class structure, call sequences, decisions, comparisons). Use whenever writing or editing projects/<slug>/article.md, or when the user asks for diagrams, flowcharts, UML, sequence or state diagrams in an article.
---

# Mermaid diagrams for project articles

An article (`projects/<slug>/article.md`, optional) should be **visual**: every idea that has a shape (states,
structure, calls over time, decisions, before/after comparisons) gets a diagram. Never ASCII art. Tables are for
tabular data; diagrams are for relationships. The article is plain Markdown with fenced ```` ```mermaid ```` blocks,
which GitHub, GitLab, Obsidian, most docs tools and many static-site generators render. How it's published (a site,
a wiki, a PDF) is up to the user; don't assume a particular generator.

## 1. Pick the right diagram

| What you're showing | Use |
|---|---|
| States + events/transitions, lifecycles, workflows | `stateDiagram-v2` |
| Classes, interfaces, inheritance/composition (structure) | `classDiagram` |
| Calls between objects over time, "what happens when…" | `sequenceDiagram` |
| A decision or "when to use it" | `flowchart TD` with `{diamond}` nodes |
| One input branching into outcomes | `flowchart TD` |
| Cause → ripple effects (one change touching many places) | `flowchart LR` fan-out |
| Side-by-side comparison of two designs | `flowchart LR` with two `subgraph`s (`direction TB` inside) + `~~~` link |
| A pipeline or recap chain of ideas | `flowchart LR`, ≤ 4–5 short nodes |
| An analogy mapped onto the real thing | `flowchart LR` (analogy node → real node) |
| Timelines / history | `timeline` (only if truly chronological) |
| Tabular data, definitions, attribute comparisons | a **Markdown table**, not a diagram |

Rules of thumb: **one idea per diagram**; ≤ ~10 nodes; put the diagram right after the paragraph that introduces
it; mirror the video's visuals (same names, same colour meanings) so readers and viewers see the same picture.

## 2. Syntax that works

```text
<!-- diagram alt text: Describe what the diagram shows, for screen readers. -->
```mermaid
stateDiagram-v2
  [*] --> NoCoin
  NoCoin --> HasCoin: insertCoin()
  HasCoin --> SoldOut: pressButton() [stock = 0]
```

*Optional caption in italics under the block.*
```

- Put a one-sentence description in an HTML comment above each block (`<!-- diagram alt text: … -->`) so a publishing
  step can turn it into alt text, and so readers of the raw file know what the diagram is for.
- Colours: prefer the renderer's default theme. If you colour nodes, use `classDef` names that describe meaning
  (`good`, `bad`, `warn`, `hl`, `muted`) and keep colours readable in both light and dark themes; avoid hard-coding
  one theme's background colour.
- Quote labels containing `()`, `:`, `=`, `[` or quotes: `A["pressButton()"]`; line breaks with `<br/>`.
- Edge labels: `A -->|label| B` (flowchart), `A --> B: label` (state), `A->>B: msg` (sequence).
- Sequence: `actor` for people, `participant X as Name`; `Note over A,B: …`.
- Class diagrams: `<<interface>>`, `o-->` (has-a), `<|..` (implements), `<|--` (extends), `note for Class "…"`.
- Side-by-side subgraphs: outer `flowchart LR`, each `subgraph` with `direction TB`, joined by `A ~~~ B`.

Avoid: emojis inside diagrams (missing glyphs in many renderers), `click`/links/JS callbacks, `%%{init}%%` theme
overrides (they fight the reader's theme), very long `direction LR` chains, and `mindmap` (poorly supported).

## 3. Size

Keep diagrams narrow enough for an article column (aim for ≤ ~900 px wide when rendered): switch to `TD`, stack
subgraph contents (`direction TB`), shorten labels, or split into two diagrams.

## 4. Check before finishing

Render every block once and look at it, in light and dark themes if the target supports both. Two easy ways:
- Paste the block into https://mermaid.live, or
- Use the Mermaid CLI (`npx @mermaid-js/mermaid-cli -i diagram.mmd -o diagram.svg`; Node is in the Nix shell).

Check for label clipping, mid-word wraps and contrast. If the user's publishing target can't run Mermaid in the
browser (for example a strict Content Security Policy), pre-render the blocks to SVG with the CLI as part of their
publishing step; that belongs to their site, not to this repository.
