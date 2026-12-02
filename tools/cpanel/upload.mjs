// Binary upload to the server through the cPanel API (the shell helper's curl upload is unreliable for
// big files through the session proxy). Reads CPANEL_USER / CPANEL_TOKEN from the environment.
//   UPDIR=/home1/thrypjmy/portal-data/creators NODE_USE_ENV_PROXY=1 NODE_EXTRA_CA_CERTS=/root/.ccr/ca-bundle.crt \
//     node tools/cpanel/upload.mjs file1.mp4 file2.jpg
// Files keep their base name and replace any file of the same name. Retry on "fetch failed": it is intermittent.
import { readFileSync } from 'node:fs';
import { basename } from 'node:path';
const HOST = 'https://cpanel.clipnow.vip:443', AUTH = { Authorization: `cpanel ${process.env.CPANEL_USER}:${process.env.CPANEL_TOKEN}` };
const dir = process.env.UPDIR || '/home1/thrypjmy/portal-data/creators';
for (const f of process.argv.slice(2)) {
  let ok = false;
  for (let a = 1; a <= 3 && !ok; a++) {
    try {
      const form = new FormData(); form.append('dir', dir); form.append('overwrite', '1');
      form.append('file-1', new Blob([readFileSync(f)]), basename(f));
      const r = await fetch(`${HOST}/execute/Fileman/upload_files`, { method: 'POST', headers: AUTH, body: form }); const j = await r.json();
      ok = j.data?.succeeded === 1; if (!ok) console.log('refused', f, JSON.stringify(j).slice(0, 200));
    } catch (e) { console.log('retry', f, String(e).slice(0, 80)); await new Promise((r) => setTimeout(r, 3000 * a)); }
  }
  console.log(ok ? 'uploaded' : 'FAILED', f);
}
