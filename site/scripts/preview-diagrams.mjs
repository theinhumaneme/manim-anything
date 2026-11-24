// Preview pre-rendered diagrams (light + dark) as <img>, like the site shows them.
// Usage: node scripts/preview-diagrams.mjs static/diagrams out.png [hash-prefix]
import puppeteer from 'puppeteer';
import fs from 'node:fs'; import path from 'node:path';
const dir = process.argv[2], out = process.argv[3], filter = process.argv[4] || '';
const files = fs.readdirSync(dir).filter(f => f.endsWith('-light.svg') && f.includes(filter)).sort();
const cell = (f, t, bg) => `<div style="background:${bg};padding:12px;margin:6px;display:inline-block;vertical-align:top"><img src="data:image/svg+xml;base64,${fs.readFileSync(path.resolve(dir, f.replace('-light', '-' + t))).toString('base64')}" style="max-width:560px"></div>`;
const html = `<body style="margin:0;background:#888">${files.map(f => `<div>${cell(f,'light','#ffffff')}${cell(f,'dark','#1d2125')}</div>`).join('')}</body>`;
const b = await puppeteer.launch({ headless: 'shell' }); const p = await b.newPage();
await p.setViewport({ width: 1200, height: 800 }); await p.setContent(html, { waitUntil: 'load' });
await p.screenshot({ path: out, fullPage: true }); await b.close();
