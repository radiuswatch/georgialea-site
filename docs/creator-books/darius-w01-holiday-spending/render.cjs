const { chromium } = require('playwright'); const path = require('path');
const OUT = 'darius-holiday-spending-without-debt.pdf';
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + path.join(__dirname, 'plan.html'), { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready);
  await p.pdf({ path: path.join(__dirname, OUT), format: 'Letter', printBackground: true, preferCSSPageSize: true });
  // overflow check: content that runs past the page's bottom padding (into the folio area) or off the page
  const over = await p.evaluate(() => [...document.querySelectorAll('.page')].map((s, i) => {
    if (s.classList.contains('cover')) return 0;
    const r = s.getBoundingClientRect(); const pb = parseFloat(getComputedStyle(s).paddingBottom);
    let max = 0;
    for (const c of s.querySelectorAll('*')) { if (c.closest('.folio') || c.closest('.legal')) continue; max = Math.max(max, c.getBoundingClientRect().bottom); }
    const leg = s.querySelector('.legal'); const limit = leg ? leg.getBoundingClientRect().top - 6 : r.bottom - pb;
    // (every descendant is measured, so nested overflow counts; trailing margins don't)
    return (max > limit + 1) ? `${i + 1} (+${Math.round(max - limit)}px)` : 0;
  }).filter(Boolean));
  const spare = await p.evaluate(() => [...document.querySelectorAll('.page')].map((s, i) => {
    const r = s.getBoundingClientRect(); const pb = parseFloat(getComputedStyle(s).paddingBottom); let max = r.top;
    for (const c of s.children) { if (c.classList.contains('folio') || c.classList.contains('legal')) continue; max = Math.max(max, c.getBoundingClientRect().bottom); }
    return `${i + 1}:${Math.round(r.bottom - pb - max)}`;
  }).join(' '));
  console.log('overflowing pages:', over);
  console.log('spare px per page:', spare);
  const n = await p.evaluate(() => document.querySelectorAll('.page').length);
  console.log('pages:', n);
  const shots = (process.env.SHOTS || '0,1,2,3,4,9,15,18').split(',').map(Number);
  for (const i of shots) if (i < n) await p.locator('.page').nth(i).screenshot({ path: path.join(__dirname, `pv${i + 1}.png`) });
  await b.close();
})();
