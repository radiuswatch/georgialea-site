// node render-print.cjs -> out/print/{fedex-cover,fedex-inside,brochure}.pdf + brochure-check.png
const { chromium } = require('playwright'); const path = require('path');
const O = path.join(__dirname, 'out', 'print');
(async () => {
  const px = process.env.HTTPS_PROXY; const b = await chromium.launch(px ? { proxy: { server: px } } : {});
  const p = await (await b.newContext()).newPage();
  for (const [n, w, h] of [['fedex-cover', 8.75, 11.25], ['fedex-inside', 8.5, 11], ['brochure', 11.25, 8.75]]) {
    await p.goto('file://' + path.join(O, n + '.html'), { waitUntil: 'networkidle', timeout: 120000 }); await p.evaluate(() => document.fonts.ready);
    await p.pdf({ path: path.join(O, n + '.pdf'), width: w + 'in', height: h + 'in', printBackground: true, preferCSSPageSize: true });
    console.log(n);
  }
  await b.close();
})();
