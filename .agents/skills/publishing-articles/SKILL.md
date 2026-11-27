---
name: publishing-articles
description: Publish a project's article.md and its video on any website, wiki or docs tool: Mermaid pre-rendering under a strict Content Security Policy, video embeds, keeping pages as drafts until the video is uploaded, cross-link scans, page checks and site design changes. Load when the user wants an article put on a site, when Mermaid doesn't render or is blocked by a CSP, when an embed or page check shows CSP errors, blank boxes or broken images, or when asked to restyle a site.
---

# Publishing articles and embedding videos

`projects/<slug>/article.md` is plain Markdown with Mermaid blocks (write the diagrams with the `mermaid-diagrams`
skill, the prose with `article-writing`). How it's published is the user's choice; these learnings come from
publishing 50+ articles on a static site with a strict CSP and apply to any generator. Ask before deploying,
installing tools or changing a site's configuration.

## Checklist

1. **Code comes from `outline.md`, inserted by script, not retyped.** Keep code blocks out of numbered lists (they get
   indented) and `diff` them against the outline.
2. **Set an explicit slug/permalink** in the front matter: most generators build the URL from the title.
3. **SEO descriptions ≤ 160 characters.**
4. **Diagrams under a strict CSP must be pre-rendered** (below). Look at every one in light and dark.
5. **A page with a local test video player stays a draft.** Publish in the same change that swaps in the hosted embed.
6. **Never link to an unpublished page** (a 404 in production): leave the mention as plain text, list it, and add the
   link when the target publishes.
7. **Check the built page, not the source**, with the real CSP headers, from a clean build (no dev server rewriting
   the output).
8. **Read every word of home-page and section copy** against what really exists before anyone sees the site (copied
   pages once claimed a pipeline and a lesson that didn't exist).

## Diagrams under a strict CSP

| Problem | Cause | Fix |
|---|---|---|
| Client-side Mermaid doesn't run | `script-src 'self'` / `style-src 'self'` block the Mermaid script and its inline `<style>` / `style=""` output | Pre-render each block to SVG at build time (Mermaid CLI, `mmdc`) and embed as `<img>`; render a light and a dark version and switch with the page theme |
| SVGO's `inlineStyles` crashed on Mermaid's `classDef` CSS | Mermaid writes CSS into the SVG | Bake computed styles into SVG attributes (headless Chrome) before minifying |
| A "still has CSS" check flagged class diagrams | `/style="/` matched `font-style="italic"` (a CSP-safe attribute) | Match `\sstyle="` |
| Coloured nodes unreadable in dark mode | Hard-coded hex fills | Semantic class names (`good`, `bad`, `warn`, `hl`, `muted`) with per-theme colours |
| Labels broken mid-word; invisible sequence notes in dark mode | Default wrapping width (200 px); unset `noteTextColor` | `flowchart.wrappingWidth: 260`; set `noteTextColor` per theme |
| Diagram wider than the column (930–1466 px) | Long LR chains, many participants | ≤ ~900 px: `flowchart TB` with `direction LR` inside subgraphs, ≤ 4 sequence participants, shorter labels |
| Edge labels wrapped mid-word | Code, generics or glyph-only nodes in labels | Plain words in labels; one-line class-diagram notes |
| `mindmap` failed; `No such shape: sm-rect`; `splitLineToFitWidth does not support newlines` | HTML labels needed; shape missing in older Mermaid; `<br/>` in a `shape: text` label | Use a flowchart; plain node; no `<br/>` there |
| Parse error after an edit | Invalid relation syntax | Reproduce with `mmdc -i x.mmd -o x.png`; check the render step succeeded before previewing |
| Mermaid CLI has no browser | npm skipped Puppeteer's download | `npx puppeteer browsers install chrome-headless-shell` (an install: ask first) |
| Preview sheets blank | A page built with `setContent` can't load `file://` images | Embed the SVGs as data URIs |
| "0 rendered" for a new article | Another job had already rendered the blocks | Confirm per article by block hash, and check every SVG it references exists |
| Diagram title contradicts the drawing | Title describes the idea, not the picture | Count nodes and edges against the title and alt text |

Running `npx`/`npm` at a repo root can leave an empty `package-lock.json`: delete it.

## Video embeds

| Problem | Cause | Fix |
|---|---|---|
| A deploy was refused: the page still used the local test player | Published before the video was uploaded | Drafts until upload; a deploy script can refuse local `/videos/` embeds; never commit or deploy local video copies |
| Embeds need a CSP exception | `frame-src` is closed by default | Allow only `https://www.youtube-nocookie.com` (privacy-enhanced); avoid embed helpers that emit inline styles |
| Blank box where the video goes in a full-page screenshot | The iframe is `loading=lazy`, and headless checkers don't load it | Expected: scroll it into view, or check the embed URL in the HTML |
| Wrong frame as the thumbnail | A test page grabbed an arbitrary frame | Use `exports/<slug>-poster.jpg` (the title card) and look at it |
| Captions mangled technical names | Platform auto-captions | Upload `exports/<slug>.srt`; a local `<video>` can use `exports/<slug>.vtt` as a same-origin `<track>` |
| Third-party widget (e.g. a star-count button) didn't load | It's a third-party script | A plain link with an inline SVG icon |

After the user uploads and pastes a link: verify the video's title (e.g. oEmbed), swap the embed, un-draft, rebuild,
re-check the page, and remind them to upload the `.srt`.

## Page checks

- Stop the dev server first, or build to a separate folder: a running dev server rewrote the output with
  `localhost:<port>` URLs, and the check reported bogus CSP errors and broken images. Never stop someone else's server.
- A check that prints "0 diagrams, 0 broken" for a page that wasn't built proves nothing: `find <build-dir> -name index.html`
  first (the permalink may differ from the folder).
- Full-page screenshots over 16,384 px fail ("Page is too large"): screenshot in viewport slices. Crop tall
  screenshots into pieces ≤ 1,600 px before judging them.

## Cross-links

- After each publish batch, scan every article for another article's title in prose with no link to it (skip code,
  front matter, headings, references). Ignore false hits: refactoring names that contain a pattern name, table cells,
  ordinary words.
- At publish, unlink any link whose target is still a draft; keep a list of pending restores and restore them when the
  target publishes (in every copy of the site that has the page).
- Use the target audience's names for things (e.g. a course's catalogue), give the common alias, and say which
  direction each move goes when two names are inverses.

## Changing a site's design

| Problem | Cause | Fix |
|---|---|---|
| The user hated a full restyle and wanted the old look back | "Make it presentable" was read as a makeover | Change only what was asked; show options as previews first. For colour, one side-by-side sheet of 4–5 palettes in light and dark let the user choose in one round |
| "I can't see the new colour" | Only 9° of hue from the old one, and the browser cached the old CSS | Check what the server actually sends; say how close the colours are; offer clearly distinct options |
| Filled buttons got black text after a colour change | Themes pick button text by contrast (ratio 4.5) | After any primary-colour change, check the computed button text colour; darken until it's white |
| Theme edits risked a theme kept as a git submodule | Editing the theme's own files | Override through the site's own variables and layouts; never edit the submodule |
