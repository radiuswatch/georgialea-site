const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
(async () => { const px = process.env.HTTPS_PROXY; const b = await chromium.launch(px ? { proxy: { server: px } } : {});
  const ctx = await b.newContext({ ignoreHTTPSErrors: true }); const p = await ctx.newPage(); const R = path.join(__dirname, 'out');
  for (const d of fs.readdirSync(R)) for (const f of fs.readdirSync(path.join(R, d)).filter(f => f.endsWith('.html'))) {
    const [w, h] = [1080, 1920]; await p.setViewportSize({ width: w, height: h });
    await p.goto('file://' + path.join(R, d, f), { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: path.join(R, d, f.replace('.html', '.jpg')), type: 'jpeg', quality: 88 }); }
  await b.close(); })();
