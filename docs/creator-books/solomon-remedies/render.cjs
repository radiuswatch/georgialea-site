const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + path.join(__dirname, 'plan.html'), { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready);
  await p.pdf({ path: path.join(__dirname, 'solomon-25-old-time-remedies.pdf'), format: 'Letter', printBackground: true, preferCSSPageSize: true });
  // overflow check 1: any page whose content is taller than the page
  const over = await p.evaluate(() => [...document.querySelectorAll('.page')].map((s, i) => s.scrollHeight > s.clientHeight + 1 ? i + 1 : 0).filter(Boolean));
  console.log('overflowing pages:', over);
  // overflow check 2: content clipped inside a fixed-height remedy card or group intro, or running into the folio
  const clipped = await p.evaluate(() => {
    const bad = [];
    document.querySelectorAll('.page').forEach((pg, i) => {
      const folio = pg.querySelector('.folio'); const limit = folio ? folio.getBoundingClientRect().top - 4 : Infinity;
      pg.querySelectorAll('.rx, .gi').forEach(box => {
        const r = box.getBoundingClientRect(); let max = 0;
        box.querySelectorAll('*').forEach(el => { const e = el.getBoundingClientRect(); if (e.height) max = Math.max(max, e.bottom); });
        if (max > r.bottom - 3) bad.push(`p${i + 1} ${box.className} +${Math.round(max - r.bottom + 3)}px`);
      });
      pg.querySelectorAll(':scope > *:not(.folio):not(img)').forEach(el => {
        if (el.classList.contains('legal')) return;
        if (el.getBoundingClientRect().bottom > limit) bad.push(`p${i + 1} ${el.tagName}.${el.className} runs into folio`);
      });
    });
    return bad;
  });
  console.log('clipped boxes:', clipped);
  await p.setViewportSize({ width: 816, height: 1056 });
  const n = await p.evaluate(() => document.querySelectorAll('.page').length);
  const dir = path.join(__dirname, 'previews'); fs.mkdirSync(dir, { recursive: true });
  for (let i = 0; i < n; i++) await p.locator('.page').nth(i).screenshot({ path: path.join(dir, `pv${String(i + 1).padStart(2, '0')}.png`) });
  console.log('pages:', n);
  await b.close();
})();
