const { chromium } = require('playwright');
(async () => { const V = process.argv[2]; const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
  await p.goto('file://' + V + '/slides.html'); await p.waitForTimeout(300);
  const n = await p.evaluate(() => document.querySelectorAll('.s').length);
  for (let i = 0; i < n; i++) { await p.evaluate(i => show(i), i); await p.waitForTimeout(150); await p.screenshot({ path: `${V}/s${i + 1}.png` }); }
  console.log(n); await b.close(); })();
