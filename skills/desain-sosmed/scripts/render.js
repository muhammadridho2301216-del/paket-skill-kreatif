#!/usr/bin/env node
// Render tiap elemen .slide di HTML jadi PNG tajam.  node render.js desain.html hasil/ [skala=2] [selektor=.slide]
// Butuh: npm i playwright  &&  npx playwright install chromium
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
(async () => {
  const [html, out = 'hasil', skala = '2', sel = '.slide'] = process.argv.slice(2);
  if (!html) { console.error('pakai: node render.js desain.html hasil/ [skala] [selektor]'); process.exit(1); }
  fs.mkdirSync(out, { recursive: true }); const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1600, height: 1400 }, deviceScaleFactor: +skala }); const gagal = [];
  p.on('requestfailed', r => gagal.push(r.url().slice(0, 120))); await p.goto('file://' + path.resolve(html)); await p.waitForLoadState('networkidle'); await p.evaluate(() => document.fonts.ready);
  const el = await p.$$(sel); if (!el.length) { console.error('nggak ada ' + sel); process.exit(1); }
  for (let i = 0; i < el.length; i++) {
    const s = await el[i].evaluate(e => { const r = e.getBoundingClientRect(), x = []; for (const t of e.querySelectorAll('[data-teks]')) { const q = t.getBoundingClientRect(); if (q.left < r.left - 1 || q.right > r.right + 1 || q.top < r.top - 1 || q.bottom > r.bottom + 1 || t.scrollWidth > t.clientWidth + 1) x.push(t.textContent.trim().slice(0, 40)); } return { w: r.width, h: r.height, x }; });
    const f = path.join(out, String(i + 1).padStart(2, '0') + '.png'); await el[i].screenshot({ path: f }); console.log(f, s.w * skala + 'x' + s.h * skala, s.x.length ? 'TEKS KELUAR: ' + s.x.join(' | ') : 'ok');
  }
  if (gagal.length) console.log('GAGAL MUAT:', gagal.join('\n')); await b.close();
})();
