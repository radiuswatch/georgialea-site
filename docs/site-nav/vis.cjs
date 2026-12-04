const { chromium } = require('playwright');
const urls = process.argv.slice(2);
(async () => {
  const b = await chromium.launch({ proxy: process.env.HTTPS_PROXY ? { server: process.env.HTTPS_PROXY } : undefined });
  const ctx = await b.newContext({ ignoreHTTPSErrors: true, viewport: { width: 390, height: 844 }, userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 Version/17.0 Mobile Safari/604.1' });
  for (const u of urls) {
    const p = await ctx.newPage();
    try {
      await p.goto(u, { waitUntil: 'domcontentloaded', timeout: 45000 }); await p.waitForTimeout(1500);
      const r = await p.evaluate(() => {
        const out = [];
        for (const a of document.querySelectorAll('a[href]')) {
          const rc = a.getBoundingClientRect(); const st = getComputedStyle(a);
          const vis = rc.width > 0 && rc.height > 0 && st.visibility !== 'hidden' && st.display !== 'none';
          const t = (a.innerText || a.getAttribute('aria-label') || (a.querySelector('img') && a.querySelector('img').alt) || '').trim().replace(/\s+/g, ' ').slice(0, 40);
          const h = new URL(a.href, location.href);
          if (!vis) continue;
          if (/home|back|←|‹|store|shop/i.test(t) || (h.host === location.host && /^\/(index\.(html|php))?$/.test(h.pathname)) || /^\/[a-z]+\/(store\/)?$/.test(h.pathname))
            out.push(`${t} -> ${h.pathname}${h.search} @y${Math.round(rc.top + scrollY)}`);
        }
        return out;
      });
      console.log('PAGE', u); r.slice(0, 8).forEach(x => console.log('   ', x));
    } catch (e) { console.log('PAGE', u, 'ERR', String(e).slice(0, 80)); }
    await p.close();
  }
  await b.close();
})();
