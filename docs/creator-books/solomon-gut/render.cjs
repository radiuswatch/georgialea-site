const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + path.join(__dirname, 'plan.html'), { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready);
  await p.pdf({ path: path.join(__dirname, 'solomon-root-and-gut.pdf'), format: 'Letter', printBackground: true, preferCSSPageSize: true });
  // overflow check 1: any page whose content is taller than the page
  const over = await p.evaluate(() => [...document.querySelectorAll('.page')].map((s, i) => s.scrollHeight > s.clientHeight + 1 ? i + 1 : 0).filter(Boolean));
  console.log('overflowing pages:', over);
  // overflow check 2: in-flow content that runs into the folio line or an absolutely placed legal box
  const clash = await p.evaluate(() => [...document.querySelectorAll('.page')].map((s, i) => {
    const stop = [...s.querySelectorAll(':scope > .folio, :scope > .legal')].map(e => e.getBoundingClientRect().top);
    if (!stop.length) return 0;
    const limit = Math.min(...stop) - 4;
    const flow = [...s.children].filter(e => getComputedStyle(e).position !== 'absolute');
    const bottom = Math.max(0, ...flow.map(e => e.getBoundingClientRect().bottom));
    return bottom > limit ? `${i + 1} (${Math.round(bottom - limit)}px)` : 0;
  }).filter(Boolean));
  console.log('content hitting folio/legal:', clash);
  // room left on each page (px between last content and folio), to spot near-empty or crammed pages
  const room = await p.evaluate(() => [...document.querySelectorAll('.page')].map((s, i) => {
    const f = s.querySelector(':scope > .legal') || s.querySelector(':scope > .folio'); if (!f) return '-';
    const flow = [...s.children].filter(e => getComputedStyle(e).position !== 'absolute');
    return Math.round(f.getBoundingClientRect().top - Math.max(0, ...flow.map(e => e.getBoundingClientRect().bottom)));
  }));
  console.log('free px per page:', room.join(' '));
  await p.setViewportSize({ width: 816, height: 1056 });
  const n = await p.evaluate(() => document.querySelectorAll('.page').length);
  const dir = path.join(__dirname, 'previews'); fs.mkdirSync(dir, { recursive: true });
  for (let i = 0; i < n; i++) await p.locator('.page').nth(i).screenshot({ path: path.join(dir, `pv${String(i + 1).padStart(2, '0')}.png`) });
  console.log('pages:', n);
  await b.close();
})();
