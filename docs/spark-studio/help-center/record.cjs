// Records the Help Center screen videos: the real studio on a simulated iPhone, in demo mode (no AI key, so nothing is charged).
// Run the studio locally first (see README.md in this folder), then: H=<studio home> OUT=<dir> node record.cjs [name ...]
const {chromium, devices} = require('playwright');
const fs = require('fs');
const BASE = process.env.BASE || 'http://localhost:8099/studio/';
const IMG = __dirname + '/../../../studio/img/';
const OUT = process.env.OUT || '.';
const EMAIL = 'demo@example.com';

// A tap shows a soft circle where the finger lands, so viewers can follow.
const TAP_CSS = `.tapdot{position:fixed;width:46px;height:46px;margin:-23px 0 0 -23px;border-radius:50%;background:rgba(37,99,235,.35);
  border:3px solid rgba(37,99,235,.9);pointer-events:none;z-index:99999;animation:tapdot .7s ease-out forwards}
  @keyframes tapdot{0%{transform:scale(.4);opacity:1}100%{transform:scale(1.4);opacity:0}}`;

async function helpers(p) {
  const wait = ms => p.waitForTimeout(ms);
  const show = async sel => { const l = p.locator(sel).first(); await l.scrollIntoViewIfNeeded({timeout: 4000}); await p.evaluate(() => window.scrollBy(0, -120)); await wait(500); return l; };
  const tap = async (sel, after = 900) => {
    const l = await show(sel); const bx = await l.boundingBox();
    if (bx) await p.evaluate(([x, y]) => { const d = document.createElement('div'); d.className = 'tapdot'; d.style.left = x + 'px'; d.style.top = y + 'px';
      document.body.appendChild(d); setTimeout(() => d.remove(), 800); }, [bx.x + bx.width / 2, bx.y + bx.height / 2]);
    await wait(350); await l.click({timeout: 4000}); await wait(after);
  };
  const type = async (sel, text) => { const l = await show(sel); await l.click(); await l.fill(''); await l.pressSequentially(text, {delay: 38}); await wait(600); };
  // Taps the real "Add a photo" button and picks the file, like a person would.
  const upload = async (_sel, file) => {
    const btn = '#cPhoto';
    const [fc] = await Promise.all([p.waitForEvent('filechooser', {timeout: 5000}), tap(btn, 200)]);
    await fc.setFiles(IMG + file); await wait(1800); };
  const glide = async (y) => { await p.evaluate(y => window.scrollTo({top: y, behavior: 'smooth'}), y); await wait(1200); };
  const toCreate = async () => { await p.evaluate(() => document.getElementById('create').scrollIntoView({behavior: 'smooth'})); await wait(1400); };
  const goal = async id => { await toCreate(); await tap(`[data-goal="${id}"]`, 1200); };
  const result = async () => { await wait(4500); await show('#mine'); await wait(1800); };
  return {wait, show, tap, type, upload, glide, toCreate, goal, result};
}

const FLOWS = {
  intro: async h => { await h.toCreate(); await h.wait(1200); await h.tap('[data-goal="pic"]', 1200);
    await h.type('#cIdea', 'A golden retriever puppy in a red scarf playing in the snow, cozy and bright');
    await h.show('#cGo'); await h.wait(1200); await h.tap('#cGo'); await h.result();
    await h.wait(1500); await h.glide(0); await h.show('#bal'); await h.wait(2500); },
  start: async h => { await h.toCreate(); await h.wait(1500); await h.tap('[data-goal="card"]', 1500); await h.toCreate();
    await h.tap('[data-t="start"]', 1000); await h.tap('[data-goal="pic"]', 1000); await h.tap('#cHelp', 2500); },
  pic: async h => { await h.goal('pic'); await h.type('#cIdea', 'A cozy cabin in the snowy mountains at sunset, warm lights in the windows');
    await h.tap('#cStyles button:nth-child(3)'); await h.tap('#cShapes button:nth-child(1)'); await h.tap('#cGo'); await h.result(); },
  edit: async h => { await h.goal('fix'); await h.type('#cIdea', 'Make the background a beach at sunset'); await h.upload('#cFile', 'style-photo.jpg');
    await h.tap('#cGo'); await h.result(); },
  life: async h => { await h.goal('life'); await h.type('#cIdea', 'They smile and wave at the camera'); await h.upload('#cFile', 'style-photo.jpg');
    await h.show('#lenBox'); await h.wait(1000); await h.tap('#cGo'); await h.result(); },
  video: async h => { await h.toCreate(); await h.tap('[data-t="video"]', 1200); await h.type('#cIdea', 'Waves rolling onto a sunny beach, slow camera move');
    await h.tap("#sbMode button:visible:has-text('Storyboard')", 1500); await h.tap("#sbMode button:visible:has-text('One shot')", 1000); await h.tap('#cGo'); await h.result(); },
  talk: async h => { await h.goal('talk'); await h.upload('#cFile', 'avatar2-poster.jpg');
    await h.type('#cIdea', 'Hi everyone! Thanks for stopping by. Have a wonderful day!'); await h.tap('#voicePlay', 1500); await h.tap('#cGo'); await h.result(); },
  voice: async h => { await h.goal('voice'); await h.type('#cIdea', 'Welcome to our shop. Everything is handmade with love.'); await h.tap('#cGo'); await h.result(); },
  photo: async h => { await h.goal('sharp'); await h.upload('#cFile', 'product-blue.jpg'); await h.tap('#cGo'); await h.result(); },
  chars: async h => { await h.toCreate(); await h.tap('[data-t="image"]', 1200); await h.show('#charBox'); await h.wait(2500); await h.tap('#charAdd', 2500); },
  biz: async h => { await h.goal('biz'); await h.wait(1500); await h.show('#tplBox'); await h.wait(2500); },
  card: async h => { await h.goal('card'); await h.show('#tplBox'); await h.wait(4000); },
  kit: async h => { await h.goal('brand'); await h.show('#kitBox'); await h.wait(4000); },
  book: async h => { await h.goal('book'); await h.show('#bookBox'); await h.wait(4000); },
  apps: async h => { await h.toCreate(); await h.tap('#moreTog', 1200); await h.tap('#mcpTab', 3500); },
  credits: async h => { await h.show("a:visible:has-text('Top up')"); await h.wait(2000); await h.tap("a:visible:has-text('Top up')", 1800); await h.show('#packs'); await h.wait(3500); },
  creations: async h => { await h.show('#mine'); await h.wait(3500); await h.show("#mine a:visible:has-text('Download')"); await h.wait(2500); },
};

(async () => {
  const names = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(FLOWS);
  const b = await chromium.launch();
  // Sign in once (the sign-in code is written to the local mail file), then reuse that sign-in for every recording.
  const phone = {...devices['iPhone 14'], viewport: {width: 390, height: 844}, serviceWorkers: 'block'};
  fs.rmSync(process.env.H + '/studio-data/rate', {recursive: true, force: true});   // local test data only: lets the demo sign in again
  const sc = await b.newContext(phone); const sp = await sc.newPage();
  await sp.request.post(BASE + 'api.php?a=send_code', {data: {email: EMAIL, human: ''}});
  const code = (fs.readFileSync(process.env.H + '/mail.txt', 'utf8').match(/\b(\d{6})\b/g) || []).pop();
  const v = await (await sp.request.post(BASE + 'api.php?a=verify', {data: {email: EMAIL, code}})).json();
  if (!v.ok) throw new Error('demo sign-in failed: ' + JSON.stringify(v));
  const state = await sc.storageState(); await sc.close();
  for (const n of names) {
    const c = await b.newContext({...phone, storageState: state, recordVideo: {dir: OUT + '/raw-' + n, size: {width: 390, height: 844}}});
    const p = await c.newPage();
    await c.addInitScript(() => localStorage.setItem('ownNote1', '1'));   // skip the one-time photo notice in recordings
    await p.goto(BASE + 'index.html#create'); await p.addStyleTag({content: TAP_CSS}); await p.waitForTimeout(1500);
    try { await FLOWS[n](await helpers(p)); console.log('ok', n); } catch (e) { console.log('FAIL', n, String(e.message).split('\n')[0]); }
    await c.close();
    const f = fs.readdirSync(OUT + '/raw-' + n).find(x => x.endsWith('.webm'));
    fs.renameSync(OUT + '/raw-' + n + '/' + f, OUT + '/' + n + '.webm'); fs.rmSync(OUT + '/raw-' + n, {recursive: true});
  }
  await b.close();
})();
