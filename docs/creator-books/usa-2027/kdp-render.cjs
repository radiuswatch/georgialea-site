// node kdp-render.cjs <work>/out/<slug>/kdp -> interior.pdf, cover.pdf (USA 2027 series)
const { chromium } = require('playwright'); const path = require('path'); const D = path.resolve(process.argv[2]);
(async () => {
  const px = process.env.HTTPS_PROXY || process.env.https_proxy;
  const b = await chromium.launch(px ? { proxy: { server: px } } : {}); const ctx = await b.newContext({ ignoreHTTPSErrors: true }); const p = await ctx.newPage();
  for (const [n, h] of [['interior', 11], ['cover', 11.25]]) {
    await p.goto('file://' + path.join(D, n + '.html'), { waitUntil: 'networkidle', timeout: 180000 }); await p.evaluate(() => document.fonts.ready);
    const W = parseFloat(await p.evaluate(() => getComputedStyle(document.querySelector('.pg')).width)) / 96;
    await p.pdf({ path: path.join(D, n + '.pdf'), width: W + 'in', height: h + 'in', printBackground: true, preferCSSPageSize: true });
    console.log(n, W.toFixed(4), 'in; fonts', await p.evaluate(() => [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family).join(',')));
  }
  await b.close();
})();
