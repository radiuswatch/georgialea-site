const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + path.join(__dirname, 'plan.html'), { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready);
  await p.pdf({ path: path.join(__dirname, 'zuri-holiday-season-movement-plan.pdf'), format: 'Letter', printBackground: true, preferCSSPageSize: true });
  // overflow check: any page whose content is taller than the page
  const over = await p.evaluate(() => [...document.querySelectorAll('.page')].map((s, i) => s.scrollHeight > s.clientHeight + 1 ? i + 1 : 0).filter(Boolean));
  console.log('overflowing pages:', over);
  await p.setViewportSize({ width: 816, height: 1056 });
  const n = await p.evaluate(() => document.querySelectorAll('.page').length);
  const dir = path.join(__dirname, 'previews'); fs.mkdirSync(dir, { recursive: true });
  for (let i = 0; i < n; i++) await p.locator('.page').nth(i).screenshot({ path: path.join(dir, `pv${String(i + 1).padStart(2, '0')}.png`) });
  console.log('pages:', n);
  await b.close();
})();
