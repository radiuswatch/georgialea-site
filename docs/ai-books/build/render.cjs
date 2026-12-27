// Print one HTML file to PDF with Chromium (Playwright).
// usage: node render.cjs in.html out.pdf [--outline]
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [inp, out, ...flags] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://' + path.resolve(inp), { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  // every font face must have loaded (no silent fallback to a system font)
  const bad = await p.evaluate(() => [...document.fonts].filter(f => f.status === 'error').map(f => f.family + ' ' + f.weight + ' ' + f.style));
  if (bad.length) { console.error('font load failed:', bad.join(', ')); process.exit(2); }
  await p.pdf({ path: path.resolve(out), preferCSSPageSize: true, printBackground: true,
    outline: flags.includes('--outline'), tagged: true });
  await b.close();
})();
