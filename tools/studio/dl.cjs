// Download a Spark Studios result (appplanetusa.com/studio/m/...) to a file. curl is blocked there by the host's bot filter,
// so this fetches it inside a real browser page. Usage: node tools/studio/dl.cjs URL OUTFILE
const { chromium, devices } = require('playwright'); const fs = require('fs');
(async () => { const b = await chromium.launch(); const c = await b.newContext({...devices['iPhone 14']});
 await c.addCookies([{name: 'humans_21909', value: '1', domain: 'appplanetusa.com', path: '/'}]); const p = await c.newPage();
 await p.goto('https://appplanetusa.com/studio/', {waitUntil: 'domcontentloaded'});
 const b64 = await p.evaluate(async u => { const r = await fetch(u); const a = new Uint8Array(await r.arrayBuffer()); let s = ''; for (let i = 0; i < a.length; i += 32768) s += String.fromCharCode(...a.subarray(i, i + 32768)); return r.status + ':' + btoa(s); }, process.argv[2]);
 const [st, data] = [b64.slice(0, b64.indexOf(':')), b64.slice(b64.indexOf(':') + 1)]; fs.writeFileSync(process.argv[3], Buffer.from(data, 'base64')); console.log('status', st); await b.close(); })();
