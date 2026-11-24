#!/usr/bin/env node
/**
 * Pre-render ```mermaid code blocks to CSP-safe SVGs (light + dark).
 *
 *   npm run diagrams            # render new/changed diagrams, prune orphans
 *   npm run diagrams -- --force # re-render everything
 *
 * Why: the site's CSP (script-src 'self'; style-src 'self') blocks client-side Mermaid
 * (CDN script + inline <style>/style=""). We render at authoring time with mermaid-cli,
 * then a headless browser "bakes" every element's computed style into presentation attributes
 * and strips all CSS (SVGO's inlineStyles crashes on mermaid classDef CSS), so the files have no <style>
 * and no style="" for the CSP to block. The render hook (layouts/_markup/render-codeblock-mermaid.html)
 * swaps each block for /diagrams/<md5>-{light,dark}.svg, matched to the site's color mode.
 * The hash is md5 of the block's trimmed source, identical to Hugo's `.Inner | strings.TrimSpace | md5`.
 */
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import puppeteer from 'puppeteer';
import { optimize } from 'svgo';

const SITE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const CONTENT = path.join(SITE, 'content');
const OUT = path.join(SITE, 'static', 'diagrams');
const MMDC = path.join(SITE, 'node_modules', '.bin', 'mmdc');
const FORCE = process.argv.includes('--force');
const FONT = 'Arial, Helvetica, sans-serif'; // metric-compatible everywhere (Liberation Sans on Linux)

const THEMES = {
  light: {
    theme: 'base',
    themeVariables: {
      fontFamily: FONT, fontSize: '15px', background: 'transparent',
      primaryColor: '#E8F1FF', primaryBorderColor: '#3B6FB6', primaryTextColor: '#1B2A41',
      secondaryColor: '#E9F7EC', tertiaryColor: '#FFF6E0',
      lineColor: '#4A5A70', textColor: '#1B2A41', noteBkgColor: '#FFF6E0', noteBorderColor: '#C9A227', noteTextColor: '#1B2A41',
      actorBkg: '#E8F1FF', actorBorder: '#3B6FB6', signalColor: '#1B2A41', signalTextColor: '#1B2A41',
      labelBoxBkgColor: '#E8F1FF', labelBoxBorderColor: '#3B6FB6',
    },
  },
  dark: {
    theme: 'base',
    themeVariables: {
      darkMode: true, fontFamily: FONT, fontSize: '15px', background: 'transparent',
      primaryColor: '#17263C', primaryBorderColor: '#58C4DD', primaryTextColor: '#EEF2F7',
      secondaryColor: '#16301F', tertiaryColor: '#33290F',
      lineColor: '#9FB3CF', textColor: '#EEF2F7', noteBkgColor: '#33290F', noteBorderColor: '#F4B400', noteTextColor: '#EEF2F7',
      actorBkg: '#17263C', actorBorder: '#58C4DD', signalColor: '#EEF2F7', signalTextColor: '#EEF2F7',
      labelBoxBkgColor: '#17263C', labelBoxBorderColor: '#58C4DD',
      // state/class diagram fills
      mainBkg: '#17263C', nodeBorder: '#58C4DD', clusterBkg: '#0F1B2D', clusterBorder: '#2A3F5C',
      edgeLabelBackground: '#0E1A2B',
    },
  },
};

// Semantic classes, injected per theme so authors never hard-code colors (which breaks dark mode).
// Use in flowcharts / state diagrams:  class NodeA good   or   NodeA:::hascoin
const CLASSES = {
  light: {
    good: ['#E9F7EC', '#2E7D32', '#1B2A41'], bad: ['#FDECEA', '#C62828', '#1B2A41'],
    warn: ['#FFF6E0', '#C9A227', '#1B2A41'], hl: ['#FFF9C4', '#F9A825', '#1B2A41'],
    muted: ['#F2F4F7', '#98A2B3', '#475467'],
    nocoin: ['#E3F4FA', '#1E88A8', '#1B2A41'], hascoin: ['#E9F7EC', '#2E7D32', '#1B2A41'],
    soldout: ['#FDECEA', '#D84343', '#1B2A41'], maint: ['#F1EAF6', '#7B4FA0', '#1B2A41'],
    amber: ['#FFF6E0', '#C98A00', '#1B2A41'],
    // dynamic-dispatch lesson: instruments + compile time (label) / run time (contents)
    guitar: ['#FFF6E0', '#C98A00', '#1B2A41'], drum: ['#FDECEA', '#D84343', '#1B2A41'],
    piano: ['#E3F4FA', '#1E88A8', '#1B2A41'], violin: ['#F1EAF6', '#7B4FA0', '#1B2A41'],
    compile: ['#E8F0FF', '#3B6FD1', '#1B2A41'], runtime: ['#E9F7EC', '#2E7D32', '#1B2A41'],
    // generic lesson palette (cyan, green, coral, amber, purple, blue): any lesson may use c1..c6
    c1: ['#E3F4FA', '#1E88A8', '#1B2A41'], c2: ['#E9F7EC', '#2E7D32', '#1B2A41'], c3: ['#FDECEA', '#D84343', '#1B2A41'],
    c4: ['#FFF6E0', '#C98A00', '#1B2A41'], c5: ['#F1EAF6', '#7B4FA0', '#1B2A41'], c6: ['#E8F0FF', '#3B6FD1', '#1B2A41'],
  },
  dark: {
    good: ['#16301F', '#83C167', '#EEF2F7'], bad: ['#3A1A1A', '#FF6F61', '#EEF2F7'],
    warn: ['#33290F', '#F4B400', '#EEF2F7'], hl: ['#3A3410', '#FFE14D', '#EEF2F7'],
    muted: ['#1A2433', '#5B6B82', '#AAB7C9'],
    nocoin: ['#10303A', '#58C4DD', '#EEF2F7'], hascoin: ['#16301F', '#83C167', '#EEF2F7'],
    soldout: ['#3A1A1A', '#FF6F61', '#EEF2F7'], maint: ['#2A1F35', '#9A72AC', '#EEF2F7'],
    amber: ['#33290F', '#F4B400', '#EEF2F7'],
    guitar: ['#33290F', '#F4B400', '#EEF2F7'], drum: ['#3A1A1A', '#FF6F61', '#EEF2F7'],
    piano: ['#10303A', '#58C4DD', '#EEF2F7'], violin: ['#2A1F35', '#9A72AC', '#EEF2F7'],
    compile: ['#14243D', '#9CC3FF', '#EEF2F7'], runtime: ['#16301F', '#83C167', '#EEF2F7'],
    c1: ['#10303A', '#58C4DD', '#EEF2F7'], c2: ['#16301F', '#83C167', '#EEF2F7'], c3: ['#3A1A1A', '#FF6F61', '#EEF2F7'],
    c4: ['#33290F', '#F4B400', '#EEF2F7'], c5: ['#2A1F35', '#9A72AC', '#EEF2F7'], c6: ['#14243D', '#9CC3FF', '#EEF2F7'],
  },
};
const MAX_WIDTH = 900; // px; wider diagrams get scaled down to unreadable text in the article column

function withClasses(src, theme) {
  const kind = src.split('\n')[0].trim().split(/\s+/)[0];
  if (!/^(flowchart|graph|stateDiagram|stateDiagram-v2)$/.test(kind)) return src;
  const defs = Object.entries(CLASSES[theme]).map(([n, [fill, stroke, color]]) =>
    `  classDef ${n} fill:${fill},stroke:${stroke},color:${color},stroke-width:2px`);
  return `${src}\n${defs.join('\n')}\n`;
}

const walk = (dir) =>
  fs.readdirSync(dir, { withFileTypes: true }).flatMap((e) =>
    e.isDirectory() ? walk(path.join(dir, e.name)) : e.name.endsWith('.md') ? [path.join(dir, e.name)] : []);

function extractBlocks(md) {
  const blocks = [];
  const re = /^```mermaid[^\n]*\n([\s\S]*?)^```\s*$/gm;
  let m;
  while ((m = re.exec(md))) blocks.push(m[1]);
  return blocks;
}

const BAKED = ['fill', 'fill-opacity', 'stroke', 'stroke-width', 'stroke-opacity', 'stroke-dasharray',
  'stroke-linecap', 'stroke-linejoin', 'opacity', 'font-family', 'font-size', 'font-weight', 'font-style',
  'text-anchor', 'dominant-baseline', 'visibility'];

let browser;
async function bake(svg) {
  browser ??= await puppeteer.launch({ headless: 'shell' });
  const page = await browser.newPage();
  try {
    await page.setContent(`<!doctype html><body>${svg}</body>`, { waitUntil: 'load' });
    return await page.evaluate((props) => {
      const root = document.querySelector('svg');
      const els = [root, ...root.querySelectorAll('*')];
      const computed = els.map((el) => getComputedStyle(el));
      els.forEach((el, i) => {
        if (el.closest('style, defs > style')) return;
        const cs = computed[i];
        if (cs.display === 'none') el.setAttribute('display', 'none');
        for (const p of props) {
          const v = cs.getPropertyValue(p);
          if (v && v !== 'normal' && !(p === 'stroke-dasharray' && v === 'none')) el.setAttribute(p, v);
        }
      });
      root.querySelectorAll('style').forEach((s) => s.remove());
      els.forEach((el) => { el.removeAttribute('style'); el.removeAttribute('class'); });
      return new XMLSerializer().serializeToString(root);
    }, BAKED);
  } finally {
    await page.close();
  }
}

function cssSafe(svg) {
  const res = optimize(svg, {
    multipass: true,
    plugins: [{ name: 'preset-default', params: { overrides: { removeUnknownsAndDefaults: { keepRoleAttr: true } } } }],
  });
  let out = res.data;
  // Give the <img> an intrinsic size from the viewBox (mermaid sets width="100%" + style max-width).
  const vb = out.match(/viewBox="([\d.\-]+) ([\d.\-]+) ([\d.]+) ([\d.]+)"/);
  if (vb) {
    out = out.replace(/<svg([^>]*?)\s(width|height)="[^"]*"/g, '<svg$1').replace(/<svg([^>]*?)\s(width|height)="[^"]*"/g, '<svg$1');
    out = out.replace('<svg', `<svg width="${Math.ceil(+vb[3])}" height="${Math.ceil(+vb[4])}"`);
  }
  return out;
}

async function render(src, theme, outFile) {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'mmd-'));
  try {
    const inFile = path.join(tmp, 'd.mmd');
    const cfgFile = path.join(tmp, 'cfg.json');
    const rawFile = path.join(tmp, 'd.svg');
    fs.writeFileSync(inFile, withClasses(src, theme));
    fs.writeFileSync(cfgFile, JSON.stringify({
      ...THEMES[theme], htmlLabels: false,
      flowchart: { htmlLabels: false, curve: 'basis', padding: 12, wrappingWidth: 260 },
      class: { htmlLabels: false }, state: {}, sequence: { mirrorActors: false },
    }));
    execFileSync(MMDC, ['-i', inFile, '-o', rawFile, '-c', cfgFile, '-b', 'transparent', '-q'], { stdio: 'pipe' });
    const svg = cssSafe(await bake(fs.readFileSync(rawFile, 'utf8')));
    // \s before style=: font-style="italic" is a plain SVG attribute (CSP-safe), not inline CSS
    if (/<style|\sstyle="|<foreignObject/i.test(svg)) {
      console.warn(`  ! ${path.basename(outFile)} still has CSS/foreignObject; check this diagram`);
    }
    const w = +(svg.match(/<svg[^>]*\swidth="(\d+)"/) || [])[1];
    if (theme === 'light' && w > MAX_WIDTH) {
      console.warn(`  ! ${path.basename(outFile)} is ${w}px wide (> ${MAX_WIDTH}); use a top-down layout or shorter labels`);
    }
    fs.writeFileSync(outFile, svg);
  } finally {
    fs.rmSync(tmp, { recursive: true, force: true });
  }
}

fs.mkdirSync(OUT, { recursive: true });
const wanted = new Set();
let rendered = 0;
for (const file of walk(CONTENT)) {
  for (const block of extractBlocks(fs.readFileSync(file, 'utf8'))) {
    const src = block.trim();
    const hash = createHash('md5').update(src).digest('hex');
    for (const theme of Object.keys(THEMES)) {
      const name = `${hash}-${theme}.svg`;
      wanted.add(name);
      const out = path.join(OUT, name);
      if (FORCE || !fs.existsSync(out)) {
        try {
          await render(src, theme, out);
          rendered++;
        } catch (e) {
          console.error(`✗ ${path.relative(SITE, file)}: mermaid error\n${(e.stderr || e.message).toString().slice(0, 800)}\n--- source ---\n${src}`);
          process.exitCode = 1;
        }
      }
    }
  }
}
const orphans = fs.readdirSync(OUT).filter((f) => f.endsWith('.svg') && !wanted.has(f));
orphans.forEach((f) => fs.rmSync(path.join(OUT, f)));
await browser?.close();
console.log(`diagrams: ${wanted.size / 2} total, ${rendered} file(s) rendered, ${orphans.length} orphan(s) removed`);
