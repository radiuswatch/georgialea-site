const { chromium } = require('playwright'); const fs=require('fs');
(async () => { const V = process.argv[2]; const ev=JSON.parse(fs.readFileSync(V+'/ev.json')); const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
  await p.goto('file://' + V + '/slides2.html'); await p.waitForTimeout(300);
  for (let i = 0; i < ev.length; i++) for (let k = 0; k < ev[i].length; k++) { await p.evaluate(([i,k]) => show(i,k), [i,k]); await p.waitForTimeout(80); await p.screenshot({ path: `${V}/f2/s${i+1}_${k}.png` }); }
  await b.close(); })();
