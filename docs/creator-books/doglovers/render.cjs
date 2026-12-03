// node render.cjs [bookdir...]  -> interior.pdf, cover.pdf, digital.pdf, front.jpg per book
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
const H = __dirname, OUT = path.join(H, 'out');
(async () => {
  const px = process.env.HTTPS_PROXY || process.env.https_proxy;
  const b = await chromium.launch(px ? { proxy: { server: px } } : {});
  const ctx = await b.newContext({ ignoreHTTPSErrors: true });
  const dirs = process.argv.slice(2).length ? process.argv.slice(2) : fs.readdirSync(OUT);
  for (const d of dirs) {
    const dir = path.join(OUT, d), p = await ctx.newPage();
    for (const [n, w, h] of [['interior', 8.5, 11], ['digital', 8.5, 11], ['cover', null, 11.25]]) {
      await p.goto('file://' + path.join(dir, n + '.html'), { waitUntil: 'networkidle', timeout: 120000 });
      await p.evaluate(() => document.fonts.ready);
      const W = w || parseFloat(await p.evaluate(() => getComputedStyle(document.querySelector('.pg')).width)) / 96;
      await p.pdf({ path: path.join(dir, n + '.pdf'), width: W + 'in', height: h + 'in', printBackground: true, preferCSSPageSize: true });
      console.log(d, n, 'fonts', await p.evaluate(() => [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family).join(',')));
    }
    await p.setViewportSize({ width: 816, height: 1056 });
    await p.goto('file://' + path.join(dir, 'front.html'), { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    const s = await ctx.newPage(); await s.close();
    await p.screenshot({ path: path.join(dir, 'front-hi.png'), clip: { x: 0, y: 0, width: 816, height: 1056 }, scale: 'device' });
    await p.close();
  }
  await b.close();
})();
