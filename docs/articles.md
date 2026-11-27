# Articles: the optional written version

A project can have an `article.md` that tells the same story as the video for people who'd rather read. It's
plain Markdown with Mermaid diagrams, so it renders on GitHub, GitLab, most wikis and docs tools, and in many
static-site generators. This repository doesn't publish it. Where it goes (a website, a wiki, a PDF) is up to
whoever owns the project. Both examples have one: `projects/memento-pattern/article.md` and
`projects/bellman-ford-dp/article.md`.

Write an article only if the person who asked for the video wants one. If they don't, still write `outline.md`
in full, so an article can be added later with full parity.

## Format

````markdown
---
title: "Memento"
description: "The Memento pattern in Java: let an object save and restore its own state through a snapshot only it can read. Covers deep copies, memory cost and undo."
---

# Memento

In a platform game, you reach a campfire, and the game remembers. …

Prefer to watch? The narrated video covers the same lesson (about 8 minutes). …

[▶ Watch the video: Memento](https://youtu.be/AYpYvPZjC1w)

## A coat check

Think of a coat check. …

<!-- diagram alt text: The coat check mapped onto code: you are the originator, the coat is the memento, and the attendant is the caretaker. -->
```mermaid
flowchart LR
  A["you"] --> A2["originator"]
  B["the coat"] --> B2["memento"]
  C["the attendant"] --> C2["caretaker"]
```

*The coat check, mapped onto the code.*

## The obvious version: open every field

```java
public class Game {
    public int x;
    ...
```
````

| Element | Rule |
|---|---|
| Front matter | `title` and `description` (≤ 160 characters, one sentence). Add whatever your publishing target needs (`slug`, `date`, `draft`, tags) when you publish. |
| Title | one `#` heading. Sections start at `##`, with `###` below them. |
| Sections | one `##` per outline section `L1 … Ln`, in the same order |
| Code | fenced, always with a language (```` ```java ````, ```` ```python ````, ```` ```text ```` for pseudocode). Copied byte for byte from `outline.md`. Keep code blocks out of numbered lists, where they get re-indented. |
| Diagrams | one ```` ```mermaid ```` block per idea that has a shape. Put a `<!-- diagram alt text: … -->` comment directly above each block (a publishing step turns it into alt text), and optionally an italic caption below it. No ASCII art. |
| Video | a link or embed near the top ("watch first") or at the end ("recap"), as the owner chose |
| Maths | `$…$` / `$$…$$` if your target renders it; otherwise write it in words or as code |

The diagram rules are in the **mermaid-diagrams** skill (`.agents/skills/mermaid-diagrams/SKILL.md`). It covers
which diagram type fits which idea (state machine → `stateDiagram-v2`, structure → `classDiagram`, calls over
time → `sequenceDiagram`, decisions → `flowchart TD`, before/after → `flowchart LR` with two subgraphs, …),
syntax that works, colours, and size (aim for ≤ ~900 px wide). Mirror the video: same names, same colour
meanings. The examples assign classes to nodes (`class A2 c6`, `good`, `bad`, `muted`, `hl`) without defining
them, so a renderer without matching `classDef`s uses its default colours. A publishing step can define those
classes once per light and dark theme. Never hard-code one theme's colours.

The **article-writing** skill (third-party) helps with prose quality.

## Parity with the video

Both formats derive from `outline.md`:

- the same section order; every `L#` appears in both;
- the same analogies, examples, names and catchphrases;
- **byte-identical code**: copy it from the outline (by script, if you can), never retype it, and diff it
  afterwards;
- every narration idea appears in the article. The article may add depth (a full code listing, a FAQ,
  references, links) but never contradicts or drops a point.

If the content changes, update `outline.md` first, then both formats. After the script gate passes, grep every
number across `outline.md`, `script.md` and `article.md`: numbers drift when the outline is written before
they're final.

A parity table helps reviewers: `L# | article heading | video scene + clip keys | ✓`.

## Checking the article

- Render every Mermaid block once and look at it, in light and dark themes if your target has both. Use
  https://mermaid.live, or the Mermaid CLI (`npx @mermaid-js/mermaid-cli -i diagram.mmd -o diagram.svg`; Node is
  in the Nix shell).
- Count nodes and edges against the diagram's alt text and caption. A title that describes the idea rather than
  the drawing is a common mistake ("every pair linked" over a drawing that links 6 of 10).
- Diff the code blocks against `outline.md`.
- Read every sentence against `research.md`. Paraphrase quotes unless you fetched the exact text.

## Publishing (any target)

These come from publishing many such articles on a static site with a strict Content Security Policy. None of
them depend on a particular generator. The **publishing-articles** skill has the details.

| Topic | Advice |
|---|---|
| Mermaid under a strict CSP | Client-side Mermaid needs a third-party script and inline styles, which `script-src 'self'` / `style-src 'self'` block. Pre-render each block to SVG at build time (`mmdc`), embed it as an image, and switch between a light and a dark version with the page theme. |
| Diagram width | keep ≤ ~900 px: `flowchart TB` with `direction LR` inside subgraphs, ≤ 4 sequence participants, short labels |
| Labels | plain words; no code expressions, generics or glyph-only nodes in labels (they wrap mid-word) |
| URLs | most generators build the URL from the title; set an explicit `slug` |
| Video embed | Embed the hosted video with the platform's privacy-enhanced player (for YouTube, `https://www.youtube-nocookie.com`). Allow only that origin in `frame-src`, and avoid embed helpers that emit inline styles. |
| Before the video is uploaded | Test with a local `<video>` player, keep the page a **draft**, and never commit or deploy the local video file. Publish in the same change that swaps in the hosted embed. |
| Captions | upload `exports/<slug>.srt` to the video platform (automatic captions mangle technical names); `exports/<slug>.vtt` works with an HTML5 `<track>` |
| Thumbnail / poster | `exports/<slug>-poster.jpg` (the title card); look at it first |
| Cross-links | link related articles only if they exist. After each publish batch, scan every article for another article's title in prose with no link to it. |
| Page checks | Stop any dev server before checking a build (it rewrites URLs to `localhost`). Build into a separate folder and check it with the real CSP headers. A lazy-loaded video iframe shows as a blank box in headless screenshots: that's expected. |
| Screenshots | crop tall page screenshots into pieces ≤ 1,600 px before judging them |
| Site design changes | change only what was asked, and show options as previews first |
