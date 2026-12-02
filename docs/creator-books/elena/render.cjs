const { chromium } = require('playwright'); const path = require('path'); const { execSync } = require('child_process');
const OUT = path.join(__dirname, 'elena-mindset-of-becoming-a-wife-2027.pdf');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  await p.setViewportSize({ width: 816, height: 1056 });
  await p.goto('file://' + path.join(__dirname, 'plan.html'), { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready);
  await p.pdf({ path: OUT, format: 'Letter', printBackground: true, preferCSSPageSize: true });
  // overflow check 1: any page whose content is taller than the page
  const over = await p.evaluate(() => [...document.querySelectorAll('.page')].map((s, i) => s.scrollHeight > s.clientHeight + 1 ? i + 1 : 0).filter(Boolean));
  console.log('overflowing pages:', over);
  // overflow check 2: in-flow content must end above the running footer / legal box; also report how full each page is
  const fill = await p.evaluate(() => [...document.querySelectorAll('.page')].map((s, i) => {
    const top = s.getBoundingClientRect().top; let bottom = 0;
    for (const el of s.querySelectorAll('*')) {
      if (el.closest('.pfoot,.legal,.aifoot,.cv,.tag') || getComputedStyle(el).position === 'absolute') continue;
      bottom = Math.max(bottom, el.getBoundingClientRect().bottom - top);
    }
    const stop = s.querySelector('.legal') ? s.querySelector('.legal').getBoundingClientRect().top - top - 12 : s.clientHeight - 0.62 * 96;
    return { page: i + 1, bottom: Math.round(bottom), limit: Math.round(stop), clash: bottom > stop };
  }));
  console.log('content bottoms:', fill.map(f => `${f.page}:${f.bottom}/${f.limit}`).join(' '));
  console.log('pages running into footer:', fill.filter(f => f.clash).map(f => f.page));
  await b.close();
  // previews: rasterize real PDF pages (more faithful than DOM screenshots)
  try { execSync(`pdftoppm -r 70 -png "${OUT}" "${path.join(__dirname, 'pv')}"`); console.log('previews written'); }
  catch (e) { console.log('pdftoppm not available, no previews'); }
})();
