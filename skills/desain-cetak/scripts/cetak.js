#!/usr/bin/env node
// HTML -> PDF vektor untuk cetak.  node cetak.js desain.html hasil.pdf 297x420 [bleed_mm=3]
// Ukuran = sesudah dipotong (mm). Halaman HTML harus selebar ukuran + 2x bleed. Lanjutkan dengan siap_cetak.py --tanda.
const { chromium } = require('playwright'), path = require('path');
(async () => {
  const [html, keluar = 'hasil.pdf', ukuran, bleed = '3'] = process.argv.slice(2);
  if (!html || !/^[\d.]+x[\d.]+$/.test(ukuran || '')) { console.error('pakai: node cetak.js desain.html hasil.pdf 297x420 [bleed]'); process.exit(1); }
  const [w, h] = ukuran.split('x').map(v => +v + 2 * +bleed), b = await chromium.launch(), p = await b.newPage(), gagal = [];
  p.on('requestfailed', r => gagal.push(r.url().slice(0, 120)));
  await p.goto('file://' + path.resolve(html)); await p.waitForLoadState('networkidle'); await p.evaluate(() => document.fonts.ready);
  await p.pdf({ path: keluar, width: w + 'mm', height: h + 'mm', printBackground: true, margin: { top: 0, right: 0, bottom: 0, left: 0 }, preferCSSPageSize: false });
  await b.close(); console.log(`${keluar} ${w}x${h} mm termasuk bleed`);
  if (gagal.length) { console.error('GAGAL DIMUAT:', gagal.join(', ')); process.exit(1); }
})();
