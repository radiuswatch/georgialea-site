/* Spark Studios page: sign-in, balance, top-ups, the free try and the Create screen, all talking to api.php. */
(() => {
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const money = c => c >= 100 ? '$' + (c / 100).toFixed(2) : c + '¢';
try { if (!/spark_dev=/.test(document.cookie)) document.cookie = 'spark_dev=' + crypto.randomUUID().replace(/-/g, '') + '; path=/studio; max-age=31536000; SameSite=Lax; Secure'; } catch (e) {}

let S = {signedIn: false, credits: 0, jobs: [], catalog: {tools: {}, soon: {}}, freeLeft: 0, demo: false, payments: '', human: ''};
const api = async (a, body, isForm) => {
  const o = body ? {method: 'POST', body: isForm ? body : JSON.stringify(body), headers: isForm ? {} : {'Content-Type': 'application/json'}} : {};
  try { const r = await fetch('api.php?a=' + a, {credentials: 'same-origin', ...o}); return await r.json(); }
  catch (e) { return {ok: false, error: 'No connection. Please try again.'}; }
};

/* ---------- static parts of the page ---------- */
const tools = [['Mini Dramas','Vertical drama episodes with real-looking actors, natural voices and lip sync. Type a story idea, meet your cast, and get a finished episode with music and titles. Same cast, same voices, every episode.','Coming soon'],['Book author','Book covers and 20-page coloring books, ready to upload to Amazon KDP: the inside pages, the paperback cover with spine, and the eBook cover. Kids\' picture books and full novels too.','From $3'],['Images from words','Describe it and get photos, art, logos and characters in any style.','From 5¢'],['Videos from words or photos','Turn an idea or a still photo into a moving clip.','From 70¢'],['Edit any photo','Change the background, the outfit, the lighting or the season in plain words.','From 8¢'],['Voiceovers and music','Natural voices from 35¢, songs, and sound effects from 9¢ for your videos.','From 9¢'],['Talking avatars','Add a face photo, type the words, and it talks with natural lip sync. Give any video new words too.','From $2.45'],['Upscale and clean up','Sharpen pictures and videos and remove backgrounds in one click.','From 5¢'],['Product shots and ads','Put your product in a beautiful scene, ready for your store or social post.','From 10¢'],['One-click templates','Holiday cards, home tours, kids\' movie scenes and more, with every step done for you.','Free to use']];
const fig = (src, alt, cap, vid) => `<figure><div class="ph" style="--pic:url(${src})">${vid ? `<video src="${vid}" poster="${src}" controls playsinline preload="none"></video>` : `<img src="${src}" alt="${alt}">`}</div>${cap ? `<figcaption>${cap}</figcaption>` : ''}</figure>`;
$('toolgrid').innerHTML = tools.map(([h, p, c]) => h === 'Book author'
  ? `<div class="card tool wide book"><div class="covers">${fig('img/book-novel.jpg','Novel cover','Novel')}${fig('img/book-coloring.jpg','Coloring book cover','Coloring book')}</div><div><span class="tag">New</span><h3>${h}</h3><p>${p}</p><ul class="bprices"><li>Cover <b>$3</b></li><li>Coloring book <b>$6</b></li><li>Picture book <b>$9.50</b></li><li>Novel <b>$29.50</b></li></ul></div></div>`
  : h === 'Mini Dramas' ? `<div class="card tool wide drama"><div class="pair">${fig('img/shoeshine-boy-ep1.jpg','','The Shoeshine Boy, episode 1 (with sound)','img/shoeshine-boy-ep1.mp4')}</div><div><span class="tag">Coming soon</span><h3>${h}</h3><p>${p}</p><a class="price" href="mini-dramas.html" style="text-decoration:none">See what it creates →</a></div></div>`
  : h === 'One-click templates' ? `<div class="card tool wide slim"><div><h3>${h}</h3><p>${p}</p></div><span class="price">${c}</span></div>`
  : h === 'Talking avatars' ? `<div class="card tool wide"><div class="pair trio">${fig('img/avatar2-poster.jpg','','One of our ready voices','img/avatar2.mp4')}${fig('img/avatar3-poster.jpg','','Or your own recorded voice','img/avatar3.mp4')}${fig('img/avatar4-poster.jpg','','Voice: Evie','img/avatar4.mp4')}</div><div><h3>${h}</h3><p>${p}</p><span class="price">${c}</span></div></div>`
  : `<div class="card tool"><h3>${h}</h3><p>${p}</p><span class="price">${c}</span></div>`).join('');
const why = [['1 credit = 1¢','A 50-credit video costs 50 cents. No guessing what a credit is worth.'],['$0 a month','No subscription needed. Top up only when you want to create.'],['Failed? Free.','If a creation fails, your credits come back automatically.'],['Simple mode','Just say what you want. We choose the model and settings for you.'],['Pro mode','Pick the model yourself when you want full control.'],['A real person to ask','Stuck? Ask Sparky, our help chat, any time, or send us a message and a real person answers.']];
$('whygrid').innerHTML = why.map(([h, p]) => `<div class="card why"><h3>${h}</h3><p>${p}</p></div>`).join('');
const cmp = [['Price','Monthly plan, often $10–$100+','Pay as you go from $10'],['Credits','Worth different amounts per plan, can expire','1 credit = 1¢, never expire'],['Failed jobs','Credits often lost','Refunded automatically'],['Getting started','Many settings to learn first','Simple mode picks for you'],['Help','Email or chatbot','A real person to ask']];
$('cmp').innerHTML = cmp.map(r => `<tr><td><b>${r[0]}</b></td><td>${r[1]}</td><td>${r[2]}</td></tr>`).join('');
const costs = [['Image','from 5¢'],['Photo edit','from 8¢'],['5-second video','from 70¢'],['Talking avatar','from $2.45'],['Voiceover','from 35¢'],['Book cover','$3'],['Coloring book','$6']];
$('costs').innerHTML = costs.map(([a, b]) => `<li><span>${a}</span><b>${b}</b></li>`).join('');
const packs = [['p10','$10','1,000 credits','','',100,''],['p25','$25','2,500 credits','Most popular','pop',100,''],['p50','$50','5,000 credits','','',100,''],['p100','$100','10,000 + 500 bonus credits','Best value','',105,'5% bonus']];
$('packs').innerHTML = packs.map(([id, p, c, t, k, r, b]) => `<div class="card pack ${k}"><span class="tag"${t ? '' : ' style="visibility:hidden" aria-hidden="true"'}>${t || 'Top-up'}</span><div class="big">${p}</div><p class="rate"><b>${r}</b> credits per $1</p><p class="bonus${b ? '' : ' none'}">${b || 'Standard rate'}</p><p style="color:var(--mut);margin:4px 0 16px">${c}</p><button type="button" class="btn pri" data-pack="${id}" style="width:100%">Top up ${p}</button><p class="packmsg" id="pm-${id}" role="status"></p></div>`).join('');
// Studio Pass (pass.php, 2026-12-24): monthly credits, cancel any time.
const passes = [['starter','Starter','$9.99','1,100 credits a month','10% more than top-ups',''],['creator','Creator','$24.99','2,900 credits a month','16% more than top-ups','Most popular'],['business','Business','$49.99','6,000 credits a month','20% more, plus 10% off the Business suite','Best for business']];
$('passes').innerHTML = passes.map(([id, n, p, c, b, t]) => `<div class="card pack pass"><span class="tag"${t ? '' : ' style="visibility:hidden" aria-hidden="true"'}>${t || 'Pass'}</span><div class="big">${p}<small>/mo</small></div><p class="rate"><b>${n}</b> Pass</p><p class="bonus">${b}</p><p style="color:var(--mut);margin:4px 0 16px">${c}</p><button type="button" class="btn pri" data-pass="${id}" style="width:100%">Get the ${n} Pass</button><p class="packmsg" id="pm-${id}" role="status"></p></div>`).join('');
function passButtons() {
  for (const b of document.querySelectorAll('[data-pass]')) {
    const mine = S.pass && S.pass.plan === b.dataset.pass, n = passes.find(x => x[0] === b.dataset.pass)[1];
    b.textContent = mine ? 'Your pass · Manage or cancel' : S.pass && S.pass.plan ? `You have the ${S.pass.label} Pass` : `Get the ${n} Pass`;
    b.disabled = !!(S.pass && S.pass.plan && !mine);
  }
}

/* ---------- messages ---------- */
function toast(text, bad) {
  const t = $('toast'); t.textContent = text; t.className = bad ? 'bad' : ''; t.hidden = false;
  clearTimeout(toast.t); toast.t = setTimeout(() => t.hidden = true, 6000);
}

/* ---------- sign-in ---------- */
let afterSignIn = null, human = {};
function needHuman(where) {
  if (!S.human || !window.turnstile) return;
  // Already on the page: start over if the pass is old, so the first tap always carries a fresh one.
  if (human[where] !== undefined) { if (!human[where + 'Tok'] || Date.now() - (human[where + 'At'] || 0) > 240000) { human[where + 'Tok'] = ''; window.turnstile.reset(human[where]); } return; }
  // A pass lasts 5 minutes; when it runs out, clear it and let Cloudflare make a new one by itself.
  human[where] = window.turnstile.render('#' + where, {sitekey: S.human, callback: t => { human[where + 'Tok'] = t; human[where + 'At'] = Date.now(); },
    'expired-callback': () => { human[where + 'Tok'] = ''; }, 'refresh-expired': 'auto',
    appearance: 'interaction-only'});   // the box only shows when Cloudflare needs the person to tap it (Joseph, 2026-12-23)
}
$('keep').onsubmit = e => { e.preventDefault(); const em = $('keepEmail').value.trim(); openSignIn(); $('siEmail').value = em; };
function refTag() { try { const o = JSON.parse(localStorage.getItem('sp-r') || 'null'); if (o && Date.now() - o.t < 2592e6) return o.r; } catch (x) {} return ''; }
function openSignIn(then) {
  afterSignIn = then || null; $('siFriend').hidden = !refTag();
  $('siStep1').hidden = false; $('siStep2').hidden = true; $('siErr').textContent = '';
  $('signin').showModal(); $('siEmail').focus();
  needHuman('siHuman');
}
async function sendCode() {
  const email = $('siEmail').value.trim();
  $('siSend').disabled = true;
  if (S.human && human.siHumanTok && Date.now() - (human.siHumanAt || 0) > 240000) { human.siHumanTok = ''; if (window.turnstile && human.siHuman !== undefined) window.turnstile.reset(human.siHuman); }
  if (S.human && human.siHuman === undefined) needHuman('siHuman');   // the check never started: start it now
  if (S.human && !human.siHumanTok) { $('siErr').textContent = 'One moment: the "I am human" check is still running. Tap again when it shows Success.'; $('siSend').disabled = false; return; }
  const r = await api('send_code', {email, human: human.siHumanTok || ''});
  $('siSend').disabled = false;
  // The human check's pass works once: get a fresh one for the next tap.
  human.siHumanTok = ''; if (window.turnstile && human.siHuman !== undefined) window.turnstile.reset(human.siHuman);
  if (!r.ok) {
    $('siErr').textContent = r.error;
    if (r.have_code) { $('siStep1').hidden = true; $('siStep2').hidden = false; $('siTo').textContent = email; $('siCode').value = ''; $('siCode').focus(); $('siErr').textContent = r.error; }
    return;
  }
  $('siStep1').hidden = true; $('siStep2').hidden = false; $('siErr').textContent = ''; $('siTo').textContent = email; $('siCode').value = ''; $('siCode').focus();
}
async function verify() {
  let adTag = ''; try { const o = JSON.parse(localStorage.getItem('sp-a') || 'null'); if (o && Date.now() - o.t < 2592e6) adTag = o.a; } catch (x) {}
  const r = await api('verify', {email: $('siEmail').value.trim(), code: $('siCode').value, ad: adTag, ref: refTag()});
  if (!r.ok) { $('siErr').textContent = r.error; return; }
  $('signin').close();
  await load();
  const free = (r.gift || 0) + (r.friend || 0);
  toast(free ? `You're in! ${free} free credits are in your account.` : 'You\'re signed in.');
  if (afterSignIn) { const f = afterSignIn; afterSignIn = null; f(); }
}

/* ---------- AI apps (the connector, mcp.php) ---------- */
function openApps() {
  let d = $('appsDlg');
  if (!d) { d = document.createElement('dialog'); d.id = 'appsDlg'; d.className = 'appsdlg'; document.body.appendChild(d);
    d.addEventListener('click', async e => {
      const off = e.target.closest('[data-off]');
      if (off) { off.disabled = true; const r = await api('app_off', {id: off.dataset.off}); if (r.ok) { toast('Disconnected.'); await load(); openApps(); } else toast(r.error || 'Please try again.', 1); }
      if (e.target.closest('[data-copy]')) { navigator.clipboard?.writeText(S.mcp).then(() => toast('Copied.')); }
      if (e.target.closest('[data-close]') || e.target === d) { d.querySelector('video')?.pause(); d.close(); }
    }); }
  const apps = S.apps || [];
  d.innerHTML = `<h2>Use Spark Studios in Claude, ChatGPT or Kimi</h2>
<video class="howvid" src="img/connect-mcp-${/sparkstudiosai/.test(S.mcp || '') ? 'v5' : 'v4'}.mp4" poster="img/connect-mcp-poster.jpg" controls playsinline preload="none"></video>
<p>Create pictures and videos just by asking your AI assistant. It uses your Spark Studios credits and always tells you the price first.</p>
<p><b>Your connector address</b></p><div class="cpy"><code>${esc(S.mcp || '')}</code><button type="button" class="btn" data-copy>Copy</button></div>
<ol><li><b>Claude:</b> Settings → Connectors → Add custom connector. Name it Spark Studios and paste the address.</li>
<li><b>ChatGPT:</b> Settings → Apps &amp; Connectors → Advanced → turn on Developer mode, then Create, and paste the address.</li>
<li><b>Kimi:</b> in Kimi Code, type <b>/mcp-config</b>, add the address with sign-in turned on (OAuth), then log in. On kimi.com, add it as a custom connector (MCP) in your plugin settings, where your plan offers it.</li>
<li>Sign in with your email code and tap <b>Allow</b>. Then ask: "Create a picture of a puppy in a teacup with Spark Studios."</li></ol>
<p><a href="claude.html" target="_blank" rel="noopener">Full steps and examples</a></p>
${S.signedIn ? `<p><b>Connected apps</b></p>${apps.length ? apps.map(a => `<div class="approw"><span>${esc(a.name)}<small> since ${esc((a.since || '').slice(0, 10))}</small></span><button type="button" class="btn" data-off="${esc(a.id)}">Disconnect</button></div>`).join('') : '<p class="mut">None yet.</p>'}` : ''}
<p style="text-align:right;margin-top:16px"><button type="button" class="btn" data-close>Close</button></p>`;
  if (!d.open) d.showModal();
}
let nextDone = false;
function goNext() {   // came from "Connect" in an AI app: sign in, then back to the Allow page
  const n = new URLSearchParams(location.search).get('next') || '';
  if (nextDone || !n.startsWith('oauth/authorize?')) return;
  nextDone = true;
  if (S.signedIn) { location.href = n; return; }
  toast('Sign in to connect your AI app.');
  openSignIn(() => { location.href = n; });
}

/* ---------- top-ups ---------- */
let opening = false;
async function topUp(pack) {
  if (!S.signedIn) return openSignIn(() => topUp(pack));
  const m = $('pm-' + pack), say = (t, bad) => { for (const x of document.querySelectorAll('.packmsg')) x.textContent = ''; m.textContent = t; m.className = 'packmsg' + (bad ? ' bad' : ''); };
  if (!S.payments) return say('Payments are paused for a moment. Please try again shortly.', 1);
  if (opening) return;
  opening = true; say('Opening the secure payment page…');
  const r = await api('checkout', {pack});
  opening = false;
  if (r.ok) location.href = r.url; else say(r.error || 'Something went wrong. Please try again.', 1);
}

async function passBuy(plan) {
  if (!S.signedIn) return openSignIn(() => passBuy(plan));
  if (S.pass && S.pass.plan) return passManage();
  const m = $('pm-' + plan), say = (t, bad) => { for (const x of document.querySelectorAll('.packmsg')) x.textContent = ''; m.textContent = t; m.className = 'packmsg' + (bad ? ' bad' : ''); };
  if (!S.payments) return say('Payments are paused for a moment. Please try again shortly.', 1);
  if (opening) return;
  opening = true; say('Opening the secure payment page…');
  const r = await api('pass_checkout', {plan});
  opening = false;
  if (r.ok) location.href = r.url; else say(r.error || 'Something went wrong. Please try again.', 1);
}
async function passManage() {
  if (opening) return;
  opening = true; toast('Opening your pass settings…');
  const r = await api('pass_manage', {});
  opening = false;
  if (r.ok) location.href = r.url; else toast(r.error || 'Please try again.', 1);
}
/* Share & earn (referrals, pass.php) */
function openShare() {
  if (!S.signedIn) return openSignIn(openShare);
  const f = S.ref || {}; $('shLink').value = f.link || '';
  $('shStats').textContent = `${f.joined || 0} friend${f.joined === 1 ? '' : 's'} joined · ${f.earned || 0} reward${f.earned === 1 ? '' : 's'} earned ($${(f.earned || 0) * 5})`;
  $('shSend').hidden = !navigator.share; $('shCopy').textContent = 'Copy my link';
  $('shareDlg').showModal();
}

/* ---------- the free try (home page) ---------- */
const styles = [['photo','Photo'],['cinematic','Cinematic'],['d3','3D cartoon'],['anime','Anime'],['illus','Illustration'],['product','Product']];
const styChip = (attr, id, n, on) => `<button type="button" class="chip sty" ${attr}="${id}" aria-pressed="${on}">${id === 'none' ? '' : `<img src="img/style-${id}.jpg?v=3" alt="" loading="lazy">`}${n}</button>`;
const STY_B = ['photo', 'cinematic', 'd3', 'anime', 'illus', 'product'];   // every style shows two examples: a = African American family, b = the first family
const fillRow = (el, html) => { if (el.dataset.html === html.replace(/aria-pressed="(true|false)"/g, '')) {
    const tmp = document.createElement('div'); tmp.innerHTML = html; const nb = tmp.querySelectorAll('button'), ob = el.querySelectorAll('button');
    nb.forEach((b, i) => ob[i] && ob[i].setAttribute('aria-pressed', b.getAttribute('aria-pressed'))); return; }
  el.innerHTML = html; el.dataset.html = html.replace(/aria-pressed="(true|false)"/g, ''); };   // taps move the highlight without redrawing the pictures (2026-12-22)
let look = '';   // the example the customer tapped ('a' or 'b'); people in the picture follow it (2026-12-22)
const lookText = tool => !look || tool === 'edit' || tool === 'avatar' ? '' : look === 'a' ? ' If there are people in the picture, show them as an African American family, like the chosen example.' : ' If there are people in the picture, show them as a white family, like the chosen example.';
const fillPrev = (el, id) => { if (el.dataset.id === id && el.firstChild) { el.querySelectorAll('.styEx').forEach(b => b.setAttribute('aria-pressed', look === b.dataset.look)); const sp = el.querySelector('span'); const t = document.createElement('div'); t.innerHTML = styPrev(id); const ns = t.querySelector('span'); if (sp && ns) sp.innerHTML = ns.innerHTML; return; } el.innerHTML = styPrev(id); el.dataset.id = id; };
const styPrev = id => { const s = styles.find(x => x[0] === id); if (!s) return ''; const two = STY_B.includes(id);
  const ex = (k, src, alt) => `<button type="button" class="styEx" data-look="${k}" aria-pressed="${look === k}" aria-label="${alt}"><img src="${src}" alt=""></button>`;
  return `<div class="styPics">${ex('a', `img/style-${id}.jpg?v=3`, `Choose this look: ${s[1]}, first example`)}${two ? ex('b', `img/style-${id}-b.jpg?v=3`, `Choose this look: ${s[1]}, second example`) : ''}</div><span><b>${s[1]}</b> looks like ${two ? 'these' : 'this'}. ${look ? '✓ Your picture will follow the example you picked. Tap it again to unpick.' : 'Tap an example to choose that look (optional).'}<br>Tap another style to compare.</span>`; };
const kinds = [['image','Image'],['video','Video'],['edit','Edit a photo']];
const ideas = ['A cozy coffee shop on a rainy evening, warm lights, people reading by the window','A red sports car on a mountain road at sunset','A golden retriever astronaut floating in space, playful','A modern living room with big windows and plants, bright morning','A fantasy castle on a cliff above the clouds'];
let st = {kind: 'image', style: 'cinematic', job: null, busy: false, idea: 0};
const price = (tool, model) => { const t = S.catalog.tools[tool]; if (!t) return 0; const m = t.models.find(x => x.id === model) || t.models[0]; return m.price; };
function renderTry() {
  $('kinds').innerHTML = kinds.map(([id, n]) => `<button type="button" class="tab" data-k="${id}" aria-pressed="${st.kind === id}">${n}<small>${id === 'image' && S.freeLeft ? 'free' : 'from ' + money(price(id))}</small></button>`).join('');
  fillRow($('styles'), styles.map(([id, n]) => styChip('data-s', id, n, st.style === id)).join(''));
  fillPrev($('stylesPrev'), st.style);
  const t = S.catalog.tools[st.kind];
  $('model').textContent = t ? t.models[0].name : '';
  $('left').textContent = S.signedIn ? `You have ${S.credits} credits.` : S.freeLeft ? '1 free try left.' : 'Free try used. Sign in to keep going; new accounts get free credits.';
  $('photo').hidden = st.kind === 'image';
  const free = st.kind === 'image' && S.freeLeft && !S.signedIn;
  $('go').textContent = st.busy ? 'Creating…' : free ? 'Create · free' : S.signedIn ? `Create · ${money(price(st.kind))}` : 'Sign in to create';
  $('go').disabled = st.busy;
  $('tryHuman').hidden = !(free && S.human);
  if (free) needHuman('tryHuman');
  const j = st.job;
  $('after').hidden = !(j && j.status === 'done');
  $('stage').innerHTML = st.busy || (j && j.status === 'running')
    ? `<div><b>Creating your ${j && j.kind === 'video' ? 'video' : 'image'}…</b><div class="bar"><i></i></div><p class="note">Pictures take about 10 seconds; videos 1 to 3 minutes.</p></div>`
    : j && j.status === 'done' ? (j.kind === 'video' ? `<video src="${j.url}#t=0.1" autoplay muted loop playsinline controls preload="metadata"></video>` : `<img src="${j.url}" alt="${esc(j.prompt)}">`)
    : j && j.status === 'failed' ? `<div><b>It didn't work this time.</b><p class="note">${S.signedIn ? 'Your credits are back. ' : ''}Try different words.</p></div>`
    : `<img src="img/cinematic.jpg" alt="Example: cinematic forest scene">`;
  if (j && j.status === 'done') { $('dl').href = j.dl || j.url; }
  $('keep').hidden = !(j && j.status === 'done' && !S.signedIn);   // email capture after the free try (2026-12-24)
}
async function tryCreate() {
  const free = st.kind === 'image' && S.freeLeft && !S.signedIn;
  if (!free && !S.signedIn) return openSignIn(() => tryCreate());
  if (st.kind !== 'image') { cs.tool = st.kind; $('cIdea').value = $('prompt').value; location.hash = '#create'; return; }
  st.busy = true; renderTry();
  const prompt = $('prompt').value;
  const r = free ? await api('free', {prompt: prompt + lookText('image'), style: st.style, shape: 'wide', human: human.tryHumanTok || ''})
                 : await api('create', form({tool: 'image', prompt: prompt + lookText('image'), style: st.style, shape: 'wide'}), true);
  st.busy = false;
  if (!r.ok) { renderTry(); if (r.signin) { S.freeLeft = 0; renderTry(); openSignIn(); } else if (r.topup) { toast(r.error, 1); location.hash = '#pricing'; } else toast(r.error, 1); if (window.turnstile && human.tryHuman !== undefined) window.turnstile.reset(human.tryHuman); return; }
  if (free) S.freeLeft = 0; else S.credits = r.credits;
  st.job = r.job; renderTry(); watch(r.job.id, j => { st.job = j; renderTry(); });
}

/* ---------- Create screen ---------- */
const T = [['start','Start here','What do you want to create?','Tap one. We pick the right AI and set it up for you, and you always see the price before anything is created.'],['image','Image','Create an image','Photos, art, logos and characters from your words.'],['video','Video','Create a video','Describe a scene, or add a photo to bring it to life. 5, 10 or 15 seconds.'],['edit','Edit a photo','Edit a photo','Add a photo and type what to change.'],['avatar','Talking avatar','Create a talking avatar','Add a face photo, then type what it should say.'],['voice','Voice and music','Create a voiceover or song','Type the words or describe the music.'],['upscale','Sharpen','Create a sharper photo','Add a photo to get a bigger, sharper version. No words needed.'],['cutout','Remove background','Remove a background','Add a photo and get a clean cut-out with a see-through background.'],['book','Book author','Create a book','A book cover, a 20-page coloring book, a kids\' picture book or a novel, ready to upload to Amazon KDP.'],['drama','Mini Dramas','Create a Mini Drama','Vertical drama episodes with real-looking actors, natural voices and lip sync. Same cast, same voices, every episode.'],['episode','Episode builder','Build an episode','Join your clips into one episode with a title card, music, rolling credits and an end card.'],['kit','Business suite','Your Business starts here!','Your digital business card, plus a matching letterhead and envelope, created from one form.'],['ads','Ad Pack','Create a pack of ads','One product photo becomes 10, 20 or 30 ready-to-post ads: different headlines, scenes and sizes.'],['templates','Templates','Start from a template','Pick one, fill in a name, add a photo if it asks. We set up the rest.']];
/* The tool column shows half of its buttons; the other half sit under More tools (Joseph, 2026-12-25: "if there are 12 buttons
   put six shown and 6 in the expanded list"). The split is worked out in crender from the full list, so it stays half and half. */
const shapes = [['tall','Tall · TikTok, Reels, Shorts'],['square','Square · Instagram, Facebook post'],['wide','Wide · YouTube, websites']];
/* The Emma & Bailey personalized movie has its own site and order flow; this tab sends people there. */
const MOVIE = 'https://doglovers.space/movie/';
let cs = {mode: 'simple', tool: 'start', model: '', style: 'photo', shape: 'wide', busy: false, secs: 5, start: null, after: '', okWarn: false,
  sb: false, shots: [{p: '', s: 5}, {p: '', s: 5}, {p: '', s: 5}], chars: new Set(), voice: 'evie', speed: 'normal'};
try { const t = sessionStorage.getItem('sparkTool'); if (t && t !== 'drama' && location.hash === '#create') cs.tool = t; } catch (e) {}
/* ---------- Templates: one-tap recipes that set up an existing tool (no extra cost) ---------- */
const HOL = {Christmas: 'Merry Christmas', Thanksgiving: 'Happy Thanksgiving', Easter: 'Happy Easter', 'New Year': 'Happy New Year', Hanukkah: 'Happy Hanukkah', "Valentine's Day": "Happy Valentine's Day", "Mother's Day": "Happy Mother's Day", "Father's Day": "Happy Father's Day"};
const TPL = [
  {id: 'card', icon: '💌', name: 'Holiday card', desc: 'A greeting card with your names on it.', tool: 'image', mode: 'pro', model: 'gptimg', style: 'illus', shape: 'tall',
   fields: [['hol', 'Holiday', Object.keys(HOL)], ['to', 'To', 'For example: Grandma and Grandpa'], ['from', 'From', 'For example: the Johnson family']],
   make: v => `A warm, joyful ${v.hol} greeting card with a festive scene and the words "${HOL[v.hol]}${v.to ? ', ' + v.to : ''}!" in elegant lettering${v.from ? `, and smaller underneath: "With love from ${v.from}"` : ''}`},
  {id: 'pcard', icon: '📸', name: 'Holiday card from your photo', desc: 'Upload a family photo and we turn it into a greeting card.', tool: 'edit', mode: 'pro', model: 'gptedit', style: 'photo', shape: 'tall', photo: 'your family photo',
   fields: [['hol', 'Holiday', Object.keys(HOL)], ['to', 'To', 'For example: Grandma and Grandpa'], ['from', 'From', 'For example: the Johnson family']],
   make: v => `Turn this photo into a warm, joyful ${v.hol} greeting card. Keep every person exactly as they look in the photo: the same faces, skin tones, hair and clothes. Add a festive ${v.hol} setting and border around them, and the words "${HOL[v.hol]}${v.to ? ', ' + v.to : ''}!" in elegant lettering${v.from ? `, and smaller underneath: "With love from ${v.from}"` : ''}`},
  {id: 'bday', icon: '🎂', name: 'Birthday video', desc: 'Cake, candles, balloons and confetti. Add their photo to put them in it.', tool: 'video', style: 'cinematic', shape: 'tall', secs: 5,
   fields: [['name', 'Name', 'For example: Grandma Rose'], ['age', 'Age (optional)', 'For example: 80']],
   make: v => `A joyful birthday celebration for ${v.name || 'someone special'}: a big cake with glowing candles${v.age ? ' and a gold number ' + v.age + ' balloon' : ''}, colorful balloons and confetti falling, warm party lights, gentle camera push-in`},
  {id: 'wish', icon: '🎤', name: 'Talking birthday wish', desc: 'Their photo says happy birthday out loud.', tool: 'avatar', photo: 'a face photo', voice: 'evie',
   fields: [['name', 'Who is it for?', 'For example: Maya']],
   make: v => `Happy birthday, ${v.name || 'my friend'}! I hope your day is full of fun, laughter and cake. Have the best year ever!`},
  {id: 'product', icon: '🛍️', name: 'Product photo', desc: 'Your product on a clean, pro background.', tool: 'edit', style: 'product', shape: 'square', photo: 'a product photo',
   fields: [['where', 'Background', ['a white marble counter', 'a plain white studio background', 'a sunny beach', 'a cozy kitchen counter', 'a wooden table with plants']]],
   make: v => `Place this product on ${v.where}, professional studio lighting, soft natural shadow, clean and sharp. Keep the product exactly the same`},
  {id: 'ad', icon: '📣', name: 'Product ad video', desc: 'A slow, premium camera move around your product.', tool: 'video', style: 'product', shape: 'tall', secs: 5, photo: 'a product photo', fields: [],
   make: () => 'Slow cinematic camera orbit around the product, soft studio light, gentle sparkle highlights, premium commercial look'},
  {id: 'home', icon: '🏡', name: 'Home tour', desc: 'A smooth walk-through video from a room photo.', tool: 'video', style: 'photo', shape: 'wide', secs: 5, photo: 'a photo of the room', fields: [],
   make: () => 'Smooth, slow camera glide forward through this room, natural daylight, real estate video, steady and calm'},
  {id: 'old', icon: '🖼️', name: 'Bring an old photo to life', desc: 'Gentle smiles, blinks and movement.', tool: 'video', style: 'photo', shape: 'square', secs: 5, photo: 'the old photo', fields: [],
   make: () => 'The people in this photo gently come to life: soft natural smiles, small head movements, blinking, a light breeze. Keep their faces exactly the same'},
  {id: 'pet', icon: '🐶', name: 'Pet as a cartoon', desc: 'Your pet as a cute 3D movie character.', tool: 'edit', style: 'd3', shape: 'square', photo: 'a photo of your pet', fields: [],
   make: () => 'Turn this pet into a cute 3D animated movie character with the same fur colors and markings, big expressive eyes, soft studio background'},
  {id: 'kids', icon: '🎬', name: "Kids' movie scene", desc: 'Your saved characters in a talking 3D scene.', tool: 'video', mode: 'pro', model: 'seed25', style: 'd3', shape: 'wide', secs: 10, chars: true,
   fields: [['what', 'What happens?', 'For example: Emma and Bailey find a glowing book in the attic. Emma says "Look, Bailey!"']],
   make: v => `${v.what || 'Two friends go on a happy adventure in a sunny park'}. 3D animated family-film style, bright and cheerful`},
];
/* ---------- Book author (book.php): a cover or a coloring book, as KDP files ---------- */
let bk = {kind: 'picture', busy: false, chars: new Set()};
const GENRES = ['Mystery', 'Thriller', 'Romance', 'Fantasy', 'Science fiction', 'Adventure', 'Historical', 'Literary', 'Horror', 'Comedy', 'Family drama', 'Inspirational'];
const TRIMS = [['5x8', '5 x 8 in'], ['6x9', '6 x 9 in (most novels)'], ['5.5x8.5', '5.5 x 8.5 in (our novels)'], ['8x10', '8 x 10 in'], ['8.5x8.5', '8.5 x 8.5 in (picture books)'], ['8.5x11', '8.5 x 11 in (workbooks)']];
function renderBook() {
  const box = $('bookBox');
  if (!box.dataset.built) {
    box.dataset.built = 1;
    box.innerHTML = `<div class="bk">
      <div class="row" role="group" aria-label="What to create"><button type="button" class="chip" data-bk="picture">Kids' picture book</button><button type="button" class="chip" data-bk="novel">Novel</button><button type="button" class="chip" data-bk="coloring">Coloring book (20 pages)</button><button type="button" class="chip" data-bk="cover">Book cover</button></div>
      <p class="bkn" id="bkWhat" style="margin:0"></p>
      <div class="two"><label>Book title<input id="bkTitle" maxlength="120" placeholder="For example: Ocean Friends to Color"></label>
      <label>Author name (as it shows on the cover)<input id="bkAuthor" maxlength="80" placeholder="For example: Joseph Smith"></label></div>
      <label>${aiHead('What is it about?', 'bkWrite')}<textarea id="bkAbout" maxlength="800" placeholder="For example: friendly sea animals for little kids: dolphins, turtles, octopus, a whale, under-the-sea scenes."></textarea></label>
      <label id="bkStyleL">Art style<select id="bkStyle"><option value="story">Storybook painting</option><option value="d3">3D animated movie</option><option value="cartoon">Bright cartoon</option></select></label>
      <div id="bkCharsL"><b>Your Brand Vault</b> <span class="bkn">(optional: tap up to 3 so they look the same on every page. Save from any picture with ★ Save to Brand Vault.)</span> <button type="button" class="lnk" data-vadd="char">+ Add a character photo</button><div class="cchips" id="bkChars" style="margin-top:8px"></div></div>
      <div class="two" id="bkNov"><label>Genre<select id="bkGenre">${GENRES.map(g => `<option>${g}</option>`).join('')}</select></label>
      <label>Readers<select id="bkReaders"><option value="adults">Adults</option><option value="teens">Teens (13 to 17)</option><option value="kids">Kids (8 to 12)</option></select></label>
      <label>Book size<select id="bkNTrim"><option value="5x8">5 x 8 in</option><option value="5.5x8.5">5.5 x 8.5 in</option><option value="6x9" selected>6 x 9 in (most novels)</option></select></label></div>
      <label id="bkAud">Who is it for?<select id="bkAudience"><option value="kids">Kids (big, simple pictures)</option><option value="adults">Adults (detailed patterns)</option></select></label>
      <div class="two" id="bkSize"><label>Book size<select id="bkTrim">${TRIMS.map(([v, l]) => `<option value="${v}"${v === '6x9' ? ' selected' : ''}>${l}</option>`).join('')}</select></label>
      <label>Number of pages<input id="bkPages" type="number" min="24" max="828" value="200" inputmode="numeric"><span class="bkn">Sets the spine width. Use your book's real page count.</span></label></div>
      <label>${aiHead('Back cover words', 'bkBlurbW')}<span class="bkn">(optional: leave empty and we'll write them)</span><textarea id="bkBlurb" maxlength="1200"></textarea></label>
      <button type="button" class="btn pri" id="bkGo" style="justify-self:start"></button>
      <p class="bkn" style="margin:0">Takes about 2 to 5 minutes. It shows up under Your creations. Check the spelling on the cover before you publish; you can create it again.</p></div>`;
  }
  const kinds = S.catalog.book || {cover: 300, coloring: 600};
  box.querySelectorAll('[data-bk]').forEach(b => b.setAttribute('aria-pressed', b.dataset.bk === bk.kind));
  const col = bk.kind === 'coloring', pic = bk.kind === 'picture', nov = bk.kind === 'novel';
  $('bkAud').hidden = !col; $('bkSize').hidden = col || pic || nov; $('bkStyleL').hidden = !pic; $('bkNov').hidden = !nov;
  for (const id of [...bk.chars]) if (!(S.chars || []).some(c => c.id === id)) bk.chars.delete(id);
  $('bkChars').innerHTML = (S.chars || []).length ? S.chars.map(c => `<span class="cchip" role="button" tabindex="0" data-bkch="${c.id}" aria-pressed="${bk.chars.has(c.id)}"><img src="${c.url}" alt="">${esc(c.name)}</span>`).join('') : '<span class="bkn">No saved characters yet. We\'ll draw the characters from your story.</span>';
  $('bkWhat').textContent = nov ? 'You get: a complete novel of about 40,000 words in 16 chapters, as a print-ready paperback interior (PDF), a Kindle eBook (EPUB), the paperback cover with spine and an eBook cover. You read and change the chapter plan first; then every chapter is written. Your characters (optional) go on the cover.'
    : pic ? 'You get: a 24-page full-color picture book, 8.5 x 8.5 in: 20 story pages with a picture on every page, a title page and "The End", plus the paperback cover and an eBook cover. You read the story first and can change any words before the pictures are created.'
    : col ? 'You get: 20 pictures to color on 8.5 x 11 in pages (each on its own page with a blank back), a title page, the paperback cover with spine, and an eBook cover.'
    : 'You get: the paperback cover (back, spine and front, sized for your page count) and an eBook cover, with the back cover words.';
  $('bkGo').disabled = bk.busy;
  $('bkGo').textContent = bk.busy ? 'Starting…' : S.signedIn ? `Create it · ${money(kinds[bk.kind])}` : 'Sign in to create it';
}
async function bookGo() {
  if (!S.signedIn) return openSignIn();
  const v = id => $(id).value.trim();
  if (v('bkTitle').length < 2) return toast('Please type the book\'s title.', 1);
  if (v('bkAuthor').length < 2) return toast('Please type the author name for the cover.', 1);
  if (v('bkAbout').length < 10) return toast('Please say in a sentence or two what the book is about.', 1);
  bk.busy = true; renderBook();
  const nov = bk.kind === 'novel';
  const r = await api('book', {kind: bk.kind, title: v('bkTitle'), author: v('bkAuthor'), about: v('bkAbout'), audience: nov ? $('bkReaders').value : $('bkAudience').value,
    genre: $('bkGenre').value, trim: nov ? $('bkNTrim').value : $('bkTrim').value, pages: $('bkPages').value, blurb: $('bkBlurb').value, style: $('bkStyle').value, chars: [...bk.chars].join(',')});
  bk.busy = false; renderBook();
  if (!r.ok) { toast(r.error, 1); if (r.topup) setTimeout(() => location.hash = '#pricing', 1200); return; }
  S.credits = r.credits; S.jobs.unshift(r.job); crender(); watch(r.job.id);
  toast(nov ? 'Planning your novel. In a minute or two you can read the chapter plan under Your creations.' : bk.kind === 'picture' ? 'Writing your story. In about a minute you can read it under Your creations.' : 'Started. Your book shows up under Your creations in a few minutes.');
}
/* A picture book's story, waiting to be read: every page's words can be changed before the pictures are created. */
const bkEdits = {};
const picEdits = {};
const picTile = j => `<div class="bkrev"><b>Check the opening picture</b><p class="bkn">Is everyone there and facing the right way? The video starts from this picture.</p>`
  + `<a href="${esc(j.pic)}" target="_blank" rel="noopener"><img src="${esc(j.pic)}" alt="Opening picture" style="width:100%;border-radius:10px;display:block"></a>`
  + `<label>Something to fix? (optional)<textarea data-picfix="${j.id}" maxlength="400" placeholder="Example: Emma and Sweetpooh face James, not the camera">${esc(picEdits[j.id] || '')}</textarea></label>`
  + `<div class="row"><button type="button" class="btn pri" data-picgo="${j.id}">Looks right: create the video</button>${j.picRedos > 0 ? `<button type="button" class="chip" data-picagain="${j.id}">New picture · ${money(S.catalog.check ?? 12)}</button>` : ''}<button type="button" class="chip" data-piccancel="${j.id}">Cancel and refund the video</button></div></div>`;
async function picReview(id, d) {
  if (d === 'cancel' && !confirm('Stop here and get the video credits back? The picture is kept.')) return;
  if (d === 'again' && !(picEdits[id] || '').trim() && !confirm('Create a new picture without changing the words?')) return;
  const r = await api('pic_review', {id, do: d, change: picEdits[id] || ''});
  if (!r.ok) { toast(r.error, 1); if (r.topup) setTimeout(() => location.hash = '#pricing', 1200); return; }
  delete picEdits[id]; S.credits = r.credits;
  const i = S.jobs.findIndex(j => j.id === id); if (i >= 0) S.jobs[i] = r.job;
  crender(); if (r.job.status === 'running') watch(id);
  toast(d === 'go' ? 'Creating the video from this picture. It takes about 2 to 6 minutes.' : d === 'again' ? 'Creating a new picture…' : 'Cancelled. The video credits are back.');
}
const reviewTile = j => { const nov = (j.labels || []).length > 0; return `<div class="bkrev"><b>${esc(j.kindName)}: ${nov ? 'read your chapter plan' : 'read your story'}</b><p class="bkn">${nov ? 'Change anything you like: each chapter is written from these words.' : 'Change any words you like, then create the pictures.'} ${esc(j.prompt.split(' · ')[0])}</p>`
  + j.story.map((t, i) => `<label>${nov ? esc(j.labels[i]) : `Page ${i + 1}`}<textarea data-bkrev="${j.id}" data-i="${i}" maxlength="${nov ? 1000 : 400}">${esc((bkEdits[j.id] || {})[i] ?? t)}</textarea></label>`).join('')
  + `<div class="row"><button type="button" class="btn pri" data-bkgo="${j.id}" data-nov="${nov ? 1 : ''}">${nov ? 'Write the book' : 'Create the pictures'}</button>${j.redos > 0 ? `<button type="button" class="chip" data-bkredo="${j.id}">Write it again (free, ${j.redos} left)</button>` : ''}<button type="button" class="chip" data-bkcancel="${j.id}">Cancel and refund</button></div></div>`; };
async function bookReview(id, d) {
  if (d === 'cancel' && !confirm('Cancel this book and get your credits back?')) return;
  const texts = d === 'go' ? [...document.querySelectorAll(`[data-bkrev="${id}"]`)].map(t => t.value) : [];
  const r = await api('book_review', {id, do: d, texts});
  if (!r.ok) return toast(r.error, 1);
  delete bkEdits[id]; S.credits = r.credits;
  const i = S.jobs.findIndex(j => j.id === id); if (i >= 0) S.jobs[i] = r.job;
  crender(); if (r.job.status === 'running') watch(id);
  toast(d === 'go' ? (r.job.model === 'novel' || /Novel/.test(r.job.kindName || '') ? 'Writing your novel: every chapter is drafted, then edited. It takes about 20 to 40 minutes.' : 'Creating the pictures. It takes about 3 to 5 minutes.') : d === 'redo' ? 'Writing a new story…' : 'Cancelled. Your credits are back.');
}
const bookTile = j => `<div class="ph" style="--pic:url(${j.url})"><a href="${j.url}" target="_blank" rel="noopener"><img src="${j.url}" alt="${esc(j.prompt)}" loading="lazy"></a></div>`
  + `<figcaption><b>${esc(j.kindName || 'Book')}</b>${j.demo ? ' · sample' : ''}<div class="bkf">${(j.files || []).map(([l, u]) => `<a href="${u}" target="_blank" rel="noopener">${esc(l)}</a>`).join('')}</div></figcaption>`;
function renderTpl() {
  const box = $('tplBox'); if (box.dataset.built) return; box.dataset.built = 1;
  box.innerHTML = '<div class="tpls">' + TPL.map(t => `<div class="card tpl"><div class="ti">${t.icon}</div><b>${t.name}</b><p class="td">${t.desc}</p>`
    + t.fields.map(([k, l, o]) => `<label>${l}${Array.isArray(o) ? `<select data-tf="${k}">${o.map(x => `<option>${esc(x)}</option>`).join('')}</select>` : `<input data-tf="${k}" placeholder="${esc(o)}" maxlength="200">`}</label>`).join('')
    + `<button type="button" class="btn pri" data-tpl="${t.id}">Use this</button></div>`).join('') + '</div>';
}
function useTpl(id, card) {
  const t = TPL.find(x => x.id === id); if (!t) return;
  const v = {}; card.querySelectorAll('[data-tf]').forEach(e => v[e.dataset.tf] = e.value.trim());
  cs.tool = t.tool; cs.mode = t.mode || 'simple'; cs.model = t.model || ''; if (t.style) cs.style = t.style; if (t.shape) cs.shape = t.shape; if (t.secs) cs.secs = t.secs;
  if (t.voice) cs.voice = t.voice; cs.sb = false; if (!t.chars) cs.chars.clear(); cs.needPhoto = t.photo || '';
  if (cs.start) { URL.revokeObjectURL(cs.start.url); cs.start = null; } cs.after = '';
  $('cIdea').value = t.make(v); crender();
  $('cForm').scrollIntoView({behavior: 'smooth', block: 'start'});
  toast(t.photo ? `Now add ${t.photo}, check the price, and tap Create.` : t.chars ? 'Tap your characters, check the words and price, then tap Create.' : 'All set. Check the words and price, then tap Create.');
}
/* ---------- Ad Pack (adpack.php, 2026-12-23): one product → 10, 20 or 30 ad pictures, each a normal picture ---------- */
let adBusy = false, adFile = null;
function adPrice() { return (+($('adN') ? $('adN').value : 10)) * (S.catalog.ad || 12) + ($('adVid') && $('adVid').value ? (S.catalog.advideo || 0) : 0); }
function renderAds() {
  const box = $('adBox'), vault = (S.chars || []), prods = vault.filter(c => c.kind === 'product'), logos = vault.filter(c => c.kind === 'logo'), people = vault.filter(c => c.kind === 'char'), vidOn = !!(S.beta && S.beta.advideo);
  const keep = box.dataset.built ? {prod: $('adProd').value, logo: $('adLogo').value, vid: $('adVid') ? $('adVid').value : ''} : {};
  box.innerHTML = `<div class="bk">
    <p class="bkn" style="margin:0"><b style="color:var(--ink)">You get:</b> ready-to-post ad pictures of your product, each with its own headline and scene, in the sizes you pick. Your product stays exactly as in its photo. Each ad lands in Your creations, where you can download it, fix it or bring it to life as a video.</p>
    <label${prods.length ? '' : ' hidden'}>Use a saved product, or add a new one <span class="bkn">(your products from the Brand Vault)</span><select id="adProd" style="width:100%;display:block">${prods.map(c => `<option value="${c.id}">${esc(c.name)}</option>`).join('')}<option value="">+ Add a new product photo</option></select></label>
    <div id="adNew"><label>Product photo <span class="bkn">(a clear photo of just the product; it is saved in your Brand Vault)</span><input type="file" id="adPhoto" accept="image/jpeg,image/png,image/webp"></label>
      <label id="adOkL" hidden style="display:flex;gap:8px;align-items:flex-start;font-weight:400"><input type="checkbox" id="adOk" style="width:auto;margin-top:4px"> I own this photo, or I have the right to use it.</label></div>
    <div class="two"><label>Product name<input id="adName" maxlength="60" placeholder="For example: Lavender soy candle"></label>
      <label>Offer <span class="bkn">(optional, written exactly)</span><input id="adOffer" maxlength="40" placeholder="For example: Free shipping"></label></div>
    <label>${aiHead('One line about it', 'adWrite')}<span class="bkn">(what it is and who it is for)</span><textarea id="adAbout" maxlength="240" placeholder="For example: Hand-poured candle that smells like a summer garden. Crafted in small batches for cozy nights at home."></textarea></label>
    <div class="two"><label>Logo <span class="bkn">(from your Brand Vault)</span><select id="adLogo" style="width:100%;display:block"><option value="">No logo</option>${logos.map(c => `<option value="${c.id}">${esc(c.name)}</option>`).join('')}</select><button type="button" class="lnk" data-vadd="logo" style="margin-top:4px">+ Add my logo (JPG or PNG)</button></label>
      <label>Sizes<select id="adSizes" style="width:100%;display:block"><option value="mix">A mix of all three</option><option value="tall">Tall · TikTok, Reels, Stories</option><option value="square">Square · feeds</option><option value="wide">Wide · Facebook, YouTube</option></select></label></div>
    <label>How many ads<select id="adN" style="width:100%;display:block">${[10, 20, 30].map(n => `<option value="${n}">${n} ads · ${money(n * (S.catalog.ad || 12))}</option>`).join('')}</select></label>
    ${vidOn ? `<label>Talking video <span class="bkn">(optional: a 15-second phone-style video of a saved person holding your product and talking about it)</span><select id="adVid" style="width:100%;display:block"><option value="">No video</option>${people.map(c => `<option value="${c.id}">${esc(c.name)} presents it · ${money(S.catalog.advideo || 0)}</option>`).join('')}</select>${people.length ? '' : '<span class="bkn">Save a person in your Brand Vault first.</span>'}</label>` : ''}
    <p class="bkn" style="margin:0">${S.brand && S.brand.colors && S.brand.colors.length ? 'Your brand colors are used for the headlines.' : 'Tip: save your brand colors in the Brand Vault (Image tool) and the headlines use them.'} Prices are fixed and shown before anything is created. If an ad fails, its credits come back.</p>
    <button type="button" class="btn pri" id="adGo" style="justify-self:start"></button></div>`;
  box.dataset.built = 1;
  if (keep.prod !== undefined && [...$('adProd').options].some(o => o.value === keep.prod)) $('adProd').value = keep.prod;
  if (keep.logo && [...$('adLogo').options].some(o => o.value === keep.logo)) $('adLogo').value = keep.logo;
  if (keep.vid && $('adVid') && [...$('adVid').options].some(o => o.value === keep.vid)) $('adVid').value = keep.vid;
  const sync = () => { const nw = $('adProd').value === ''; $('adNew').hidden = !nw; $('adOkL').hidden = !(nw && $('adPhoto').files[0]);
    const p = prods.find(c => c.id === $('adProd').value); if (p && !$('adName').value) $('adName').value = p.name;
    $('adGo').disabled = adBusy; $('adGo').textContent = adBusy ? 'Creating your ads…' : S.signedIn ? `Create ${$('adN').value} ads${$('adVid') && $('adVid').value ? ' + video' : ''} · ${money(adPrice())}` : 'Sign in to create ads'; };
  $('adProd').onchange = sync; $('adPhoto').onchange = sync; $('adN').onchange = sync; if ($('adVid')) $('adVid').onchange = sync; sync();
}
async function adsGo() {
  if (!S.signedIn) return openSignIn();
  const nw = $('adProd').value === '', f = new FormData(), price = adPrice();
  if (nw && !$('adPhoto').files[0]) return toast('Add a photo of your product.', 1);
  if (nw && !$('adOk').checked) return toast('Please confirm you own the photo.', 1);
  if ($('adName').value.trim().length < 2) return toast('Type the product name.', 1);
  if ($('adAbout').value.trim().length < 5) return toast('Add one line about the product.', 1);
  if ((S.credits || 0) < price) { toast(`This pack is ${money(price)}. Top up to keep going.`, 1); setTimeout(() => location.hash = '#pricing', 1200); return; }
  if (!confirm(`Create ${$('adN').value} ads${$('adVid') && $('adVid').value ? ' and a talking video' : ''} for ${money(price)} (${price.toLocaleString()} credits)?`)) return;
  for (const [k, id] of [['name', 'adName'], ['about', 'adAbout'], ['offer', 'adOffer'], ['logo', 'adLogo'], ['sizes', 'adSizes'], ['count', 'adN']]) f.append(k, $(id).value.trim());
  if (nw) { f.append('photo', $('adPhoto').files[0]); f.append('consent', '1'); } else f.append('product', $('adProd').value);
  if ($('adVid') && $('adVid').value) f.append('video', $('adVid').value);
  adBusy = true; renderAds(); toast('Writing headlines and starting your ads…');
  const r = await api('adpack', f, true);
  adBusy = false;
  if (!r.ok) { renderAds(); toast(r.error, 1); if (r.topup) setTimeout(() => location.hash = '#pricing', 1200); return; }
  S.credits = r.credits; if (r.chars) S.chars = r.chars; S.jobs = [...r.jobs, ...S.jobs];
  renderAds(); renderMine(); crender();
  r.jobs.forEach((j, i) => j.status === 'running' && setTimeout(() => watch(j.id), 1500 + i * 700));
  toast(r.back ? `Your ads are being created. ${r.back} credits came back for ads the AI did not take.` : 'Your ads are being created. They appear in Your creations in about a minute.');
  $('mine') && $('mine').scrollIntoView({behavior: 'smooth', block: 'start'});
}
/* ---------- Business suite (kit.php): digital card + matching letterhead + envelope, from one brand sheet (2026-12-22) ---------- */
const KITF = [['business', 'Business name', 'For example: Smith Family Realty', 80], ['name', 'Your name', 'For example: Dana Smith', 80], ['title', 'Your title', 'For example: Owner and Broker', 80],
  ['phone', 'Phone', 'For example: (404) 555-0123', 40], ['email', 'Email for the card', 'The email you want on your card', 120], ['website', 'Website', 'For example: smithrealty.com', 120],
  ['address', 'Business address', 'For example: 120 Main St, Suite 4, Atlanta, GA 30303', 160], ['slogan', 'Slogan (optional)', 'For example: Helping families find home', 120]];
// Social media for the card's buttons (Joseph, 2026-12-25). All optional: an @name or a link.
const KITS = [['instagram', 'Instagram'], ['tiktok', 'TikTok'], ['facebook', 'Facebook'], ['x', 'X (Twitter)'], ['youtube', 'YouTube'], ['linkedin', 'LinkedIn'], ['pinterest', 'Pinterest'], ['threads', 'Threads']];
let kitBusy = false;
const kitFields = (p, v = {}) => `<div class="two">${KITF.map(([k, l, ph, m]) => `<label>${k === 'slogan' && p === 'kf' ? aiHead(l, 'kfSloganW') : l}<input data-${p}="${k}"${k === 'slogan' && p === 'kf' ? ' id="kfSlogan"' : ''} maxlength="${m}" placeholder="${esc(ph)}" value="${esc(v[k] || '')}"${k === 'email' ? ' type="email"' : k === 'phone' ? ' type="tel"' : ''}></label>`).join('')}</div>
  <p class="bkn" style="margin:4px 0 0"><b style="color:var(--ink)">Your social media (optional)</b>: each one becomes a button on your digital card. Type your @name or paste the link.</p>
  <div class="two">${KITS.map(([k, l]) => `<label>${l}<input data-${p}="${k}" maxlength="150" placeholder="@yourname or link" value="${esc(v[k] || '')}" autocapitalize="off" autocorrect="off" spellcheck="false"></label>`).join('')}</div>
  <div class="two"><label>Main color<input type="color" data-${p}="c1" value="${esc(v.c1 || '#1f3a68')}"></label><label>Accent color<input type="color" data-${p}="c2" value="${esc(v.c2 || '#c9a227')}"></label></div>`;
function renderKit() {
  const box = $('kitBox');
  if (!box.dataset.built) {
    box.dataset.built = 1;
    box.innerHTML = `<div class="bk">
      <style>.kh{display:grid;gap:12px;margin-bottom:22px}.khf{display:block;text-decoration:none;color:#fff;border-radius:18px;padding:22px;background:linear-gradient(135deg,#ff6a3d 0%,#c2185b 55%,#5b2a9e 100%);box-shadow:0 8px 24px rgba(194,24,91,.35)}
.khf .tg{display:inline-block;background:rgba(255,255,255,.22);font-size:12px;font-weight:700;letter-spacing:.6px;padding:4px 10px;border-radius:20px;text-transform:uppercase}
.khf h3{margin:10px 0 6px;font-size:24px;line-height:1.2;color:#fff}.khf p{margin:0 0 14px;opacity:.95}.khf .pl{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:16px}
.khf .pl span{background:rgba(0,0,0,.25);border-radius:10px;padding:6px 10px;font-size:14px;font-weight:600}.khf .go{display:inline-block;background:#fff;color:#c2185b;font-weight:800;padding:11px 18px;border-radius:12px}
.khr{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px}.kht{display:block;text-decoration:none;color:inherit;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.12);border-radius:16px;padding:16px}
.kht .ic{font-size:26px}.kht b{display:block;font-size:17px;margin:6px 0 4px;color:var(--ink)}.kht span{display:block;font-size:14px;opacity:.8}.kht em{display:block;margin-top:10px;font-style:normal;font-weight:700;color:#ff8a5c}
.khh{font-size:20px;margin:6px 0 10px;color:var(--ink)}</style>
      <div class="kh">
        <a class="khf" href="business.html"><span class="tg">Done for you</span><h3>Ads created for you, every month</h3>
          <p>We create your ad pictures, voiceover videos and spokesperson videos, check every one, and post them for you.</p>
          <div class="pl"><span>Starter $499</span><span>Growth $1,500</span><span>Pro $5,000</span></div><span class="go">See the packages →</span></a>
        <div class="khr">
          <a class="kht" href="ai-ad-maker.html"><span class="ic">🧲</span><b>Ad Pack</b><span>One product photo becomes 10 to 30 ready-to-post ads.</span><em>10 ads for $1.50 →</em></a>
          <a class="kht" href="brand-vault.html"><span class="ic">⭐</span><b>Brand Vault</b><span>Your products, logo and colors, the same in every ad.</span><em>Free to use →</em></a>
          <a class="kht" href="business-suite.html"><span class="ic">💼</span><b>Business card set</b><span>Digital business card, letterhead and envelope.</span><em>$100, one time →</em></a>
        </div>
      </div>
      <h3 class="khh">Create your business card set</h3>
      <p class="bkn" style="margin:0"><b style="color:var(--ink)">You get:</b> your digital business card (designed for you by our card designer, with a link and QR code to share, hosted for as long as you like), plus a matching letterhead (print PDF and a Word file to type your letters in) and a matching #10 envelope (print PDF). Same colors, logo and details on all three.</p>
      ${kitFields('kf')}
      <div class="two"><label>Logo (optional, JPG or PNG)<input type="file" id="kfLogo" accept="image/png,image/jpeg"></label><label>Your headshot for the card (optional)<input type="file" id="kfPhoto" accept="image/png,image/jpeg"></label></div>
      <label>Anything else for the card? <span class="bkn">(optional: buttons you want, like Book now or Call me; a deadline)</span><textarea id="kfNotes" maxlength="1500"></textarea></label>
      <label style="display:flex;gap:8px;align-items:center;font-weight:400"><input type="checkbox" id="kfNoShow" style="width:auto"> Please don't show my card in your examples</label>
      <p class="bkn" style="margin:0">Fixed price: ${(S.catalog?.kit || 10000).toLocaleString()} credits (${money(S.catalog?.kit || 10000)}), shown before anything is created. Your letterhead and envelope are ready right away; your card usually takes 1 to 2 days, and every card is checked by a person before it goes out. Includes 2 free change rounds.</p>
      <button type="button" class="btn pri" id="kfGo" style="justify-self:start"></button></div>`;
  }
  $('kfGo').disabled = kitBusy;
  $('kfGo').textContent = kitBusy ? 'Creating your files…' : S.signedIn ? `Create my business look · ${money(S.catalog.kit || 10000)}` : 'Sign in to create it';
}
async function kitGo() {
  if (!S.signedIn) return openSignIn();
  const f = new FormData();
  document.querySelectorAll('[data-kf]').forEach(e => f.append(e.dataset.kf, e.value.trim()));
  if ((f.get('business') || '').length < 2 && (f.get('name') || '').length < 2) return toast('Please type your business name or your name.', 1);
  if (!f.get('phone') && !f.get('email')) return toast('Please add a phone number or an email for the card.', 1);
  if ((S.credits || 0) < (S.catalog.kit || 10000)) { toast(`The business suite is ${money(S.catalog.kit || 10000)}. Top up to keep going.`, 1); setTimeout(() => location.hash = '#pricing', 1200); return; }
  if (!confirm(`Create your business look for ${money(S.catalog.kit || 10000)} (${(S.catalog.kit || 10000).toLocaleString()} credits)?`)) return;
  f.append('notes', $('kfNotes').value.trim()); f.append('no_showcase', $('kfNoShow').checked ? '1' : '0');
  if ($('kfLogo').files[0]) f.append('logo', $('kfLogo').files[0]);
  if ($('kfPhoto').files[0]) f.append('photo', $('kfPhoto').files[0]);
  kitBusy = true; renderKit();
  const r = await api('kit', f, true);
  kitBusy = false; renderKit();
  if (!r.ok) { toast(r.error, 1); if (r.topup) setTimeout(() => location.hash = '#pricing', 1200); return; }
  S.credits = r.credits; S.jobs.unshift(r.job); crender();
  kitDone(r);
}
/* After the order: files come by email, and their App Planet USA account (made with the order) is where more cards are ordered. */
function kitDone(r) {
  const a = r.account || {}, d = document.createElement('dialog'); d.className = 'appsdlg';
  d.innerHTML = `<h2>🎉 Your order is in!</h2>
    <p>Your letterhead and envelope are ready now under Your creations, and we emailed them to <b>${esc(r.email || 'you')}</b>.</p>
    <p>Your digital business card is being designed now. When it's finished (usually 1 to 2 days), <b>we'll email you your completed card</b> with its link.</p>
    <div class="bkrev" style="margin:14px 0"><b>Want more cards for your team?</b><p class="bkn" style="margin:4px 0 0">Your App Planet USA account is set up with this email. Sign in there to see your card and order more cards in the same design for <b>$${esc(String(a.price || 50))} each</b>.</p></div>
    <div class="row" style="justify-content:flex-end;gap:8px;flex-wrap:wrap"><button type="button" class="btn" data-close>Not now</button>
    <a class="btn pri" href="${esc(a.portal || 'https://appplanetusa.com/portal/')}" target="_blank" rel="noopener">Open my account</a></div>`;
  document.body.appendChild(d);
  d.addEventListener('click', e => { if (e.target.closest('[data-close]') || e.target === d) d.close(); });
  d.addEventListener('close', () => { d.parentNode && d.parentNode.removeChild(d); $('mine').scrollIntoView({behavior: 'smooth', block: 'start'}); });
  d.showModal();
}
const kitOpen = new Set(), kitDraft = {};
document.addEventListener('input', e => { const w = e.target.closest('[data-kitform]'); if (w && e.target.dataset.kc) (kitDraft[w.dataset.kitform] ||= {})[e.target.dataset.kc] = e.target.value; });
const kitTile = j => `<div class="ph" style="--pic:url(${j.url})"><a href="${j.files && j.files[0] ? j.files[0][1] : j.url}" target="_blank" rel="noopener"><img src="${j.url}" alt="Your letterhead" loading="lazy"></a></div>`
  + `<figcaption class="kitw"><b>Business suite</b> · ${esc(j.prompt.split(' · ')[0])}<p class="bkn" style="margin:6px 0">${j.card && j.card[0] === 'ready' ? '✅ ' : '⏳ '}${esc(j.card ? j.card[1] : '')}</p>`
  + `<div class="bkf">${(j.files || []).map(([l, u]) => `<a href="${u}" target="_blank" rel="noopener">${esc(l)}</a>`).join('')}</div>`
  + (j.changesLeft > 0 ? (kitOpen.has(j.id) ? `<div class="bkrev bk" style="margin-top:10px" data-kitform="${j.id}"><b>Change something</b> <span class="bkn">(${j.changesLeft} free change round${j.changesLeft > 1 ? 's' : ''} left)</span>${kitFields('kc', Object.assign({}, j.sheet || {}, kitDraft[j.id] || {}))}`
      + `<label>Logo <span class="bkn">(only to replace it)</span><input type="file" id="kcLogo${j.id}" accept="image/png,image/jpeg"></label>`
      + `<label>What should change on the card?<textarea id="kcNote${j.id}" data-kc="note" maxlength="1500" placeholder="For example: a bigger name and a Book now button">${esc((kitDraft[j.id] || {}).note || '')}</textarea></label>`
      + `<div class="row"><button type="button" class="btn pri" data-kitsend="${j.id}">Send my changes</button><button type="button" class="chip" data-kitopen="${j.id}">Close</button></div></div>`
    : `<div class="row" style="margin-top:8px"><button type="button" class="chip" data-kitopen="${j.id}">Change something (${j.changesLeft} free left)</button></div>`) : '')
  + `</figcaption>`;
async function kitSend(id) {
  const f = new FormData(); f.append('id', id);
  document.querySelectorAll(`[data-kitform="${id}"] [data-kc]`).forEach(e => f.append(e.dataset.kc, e.value.trim()));
  if ($('kcLogo' + id).files[0]) f.append('logo', $('kcLogo' + id).files[0]);
  if (!confirm('Send these changes? This uses one of your free change rounds.')) return;
  const r = await api('kit_change', f, true);
  if (!r.ok) return toast(r.error, 1);
  kitOpen.delete(id); delete kitDraft[id]; const i = S.jobs.findIndex(x => x.id === id); if (i >= 0) S.jobs[i] = r.job; crender();
  toast('Done. Your letterhead and envelope are updated, and your note went to the card designer.');
}
/* ---------- Start here: pick a goal, not a tool (beginner review, 2026-12-22) ---------- */
// Each goal opens the right tool with words and settings filled in, or a ready template. "price" is the cheapest it can cost.
const GOALS = [
  {id: 'pic', icon: '🖼️', name: 'A picture from my words', sub: 'Art, scenes, logos, characters.', tool: 'image', style: 'cinematic', price: 5,
   idea: 'A cozy coffee shop on a rainy evening, warm lights, people reading by the window', tip: 'Change the words to what you want, then tap Create.'},
  {id: 'life', icon: '🎞️', name: 'Bring a photo to life', sub: 'Your photo becomes a moving video.', tool: 'video', price: 70, needPhoto: 'the photo to bring to life',
   idea: 'Gentle natural movement, soft smiles, a slow camera push-in', tip: 'Tap Add a photo, then tap Create.'},
  {id: 'bday', icon: '🎂', name: 'A birthday video', sub: 'Cake, candles and confetti, with their name.', tpl: 'bday', price: 70},
  {id: 'talk', icon: '🎤', name: 'A talking photo', sub: 'A face photo says your message out loud.', tool: 'avatar', price: 245, needPhoto: 'a face photo',
   idea: 'Hi! I just wanted to say I love you and I am so proud of you.', tip: 'Add a face photo, change the words, then tap Create.'},
  {id: 'biz', icon: '🛍️', name: 'A product photo for my business', sub: 'Your product on a clean, pro background.', tpl: 'product', price: 10},
  {id: 'adpack', icon: '🧲', name: 'A pack of ads for my product', sub: '10 to 30 ads: headlines, scenes and sizes for every app.', tool: 'ads', price: 120},
  {id: 'ad', icon: '📣', name: 'A video ad for my product', sub: 'A slow, premium camera move.', tpl: 'ad', price: 70},
  {id: 'card', icon: '💌', name: 'A holiday or greeting card', sub: 'With your names on it.', tpl: 'card', price: 12},
  {id: 'pet', icon: '🐶', name: 'My pet as a cartoon', sub: 'A cute 3D movie character.', tpl: 'pet', price: 10},
  {id: 'fix', icon: '🪄', name: 'Change something in a photo', sub: 'New background, outfit, colors.', tool: 'edit', price: 8, needPhoto: 'the photo to change',
   idea: 'Change the background to a sunny beach', tip: 'Add your photo, say what to change, then tap Create.'},
  {id: 'brand', icon: '💼', name: 'Your Business starts here!', sub: 'A digital business card, plus a matching letterhead and envelope.', tool: 'kit', price: 10000, fixed: true},
  {id: 'book', icon: '📚', name: 'A kids\' book or coloring book', sub: 'Ready to print or sell on Amazon.', tool: 'book', price: 600},
  {id: 'voice', icon: '🎵', name: 'A voiceover or a song', sub: 'Type the words or describe the music.', tool: 'voice', price: 35},
  {id: 'sharp', icon: '🔍', name: 'Create a sharper photo', sub: 'Bigger and clearer, no words needed.', tool: 'upscale', price: 5, needPhoto: 'the photo to sharpen'},
  {id: 'cut', icon: '✂️', name: 'Remove a background', sub: 'A clean cut-out of your photo.', tool: 'cutout', price: 5, needPhoto: 'your photo'}
];
function renderGoals() {
  const box = $('startBox'); if (box.dataset.built) return; box.dataset.built = 1;
  box.innerHTML = '<div class="goals">' + GOALS.map(g => `<button type="button" class="goal" data-goal="${g.id}"><span class="gi" aria-hidden="true">${g.icon}</span>`
    + `<span class="gt"><b>${esc(g.name)}</b><small>${esc(g.sub)}</small></span><span class="gp">${g.fixed ? '' : 'from '}${money(g.price)}</span></button>`).join('') + '</div>'
    + '<p class="note" style="margin-top:16px">New here? Every account starts with free credits, and if something fails your credits come back automatically.</p>';
}
function useGoal(id) {
  const g = GOALS.find(x => x.id === id); if (!g) return;
  if (g.tpl) {
    cs.tool = 'templates'; crender();
    const card = document.querySelector(`#tplBox [data-tpl="${g.tpl}"]`); const c = card && card.closest('.tpl');
    if (c) { c.classList.add('flash'); c.scrollIntoView({behavior: 'smooth', block: 'center'}); setTimeout(() => c.classList.remove('flash'), 2600); }
    toast('Fill in the box, then tap Use this.');
    return;
  }
  cs.tool = g.tool; cs.mode = 'simple'; cs.model = ''; cs.sb = false; cs.chars.clear(); cs.needPhoto = g.needPhoto || '';
  if (g.style) cs.style = g.style;
  if (cs.start) { URL.revokeObjectURL(cs.start.url); cs.start = null; } cs.after = '';
  if (g.idea) $('cIdea').value = g.idea;
  crender();
  const f = g.tool === 'book' ? $('bookBox') : g.tool === 'kit' ? $('kitBox') : g.tool === 'ads' ? $('adBox') : $('cForm'); f.scrollIntoView({behavior: 'smooth', block: 'start'});
  if (g.tip) toast(g.tip);
}
/* Home gallery: "Make one like this" opens the studio with the same kind of creation set up. */
const LIKE = [
  {tool: 'image', style: 'photo', shape: 'wide', idea: 'A bright modern living room with big windows, green plants and soft morning light, interior design photo'},
  {tool: 'image', style: 'd3', shape: 'wide', idea: 'A cheerful animated scene of two friends flying a kite on a green hill, bright colors'},
  {tool: 'image', style: 'product', shape: 'square', idea: 'A teddy bear superhero with a red cape and mask, studio product photo on a soft mint background'},
  {goal: 'book'}, {goal: 'book'},
  {tool: 'video', style: 'cinematic', shape: 'wide', idea: 'Kids dancing at a colorful birthday party with balloons and confetti, happy and bright'},
  {tool: 'image', style: 'd3', shape: 'square', idea: 'A friendly baby dinosaur, 3D cartoon character, big eyes, white background'},
  {goal: 'life'}
];
function useLike(i) {
  const l = LIKE[i]; if (!l) return;
  location.hash = '#create';
  if (l.goal) return setTimeout(() => useGoal(l.goal), 50);
  cs.tool = l.tool; cs.mode = 'simple'; cs.model = ''; cs.style = l.style; cs.shape = l.shape; cs.needPhoto = ''; cs.sb = false; cs.chars.clear();
  $('cIdea').value = l.idea;
  setTimeout(() => { crender(); $('cForm').scrollIntoView({behavior: 'smooth', block: 'start'}); toast('All set up. Change the words if you like, then tap Create.'); }, 50);
}
/* The model this creation will use, its lengths, and its price for the chosen length. */
// Simple mode: the first model, or with characters picked, the first model that can use them.
const cModelNow = tool => tool.models.length > 1 && cs.tool === 'voice' ? (tool.models.find(x => x.id === cs.model) || tool.models[0]) : cs.mode === 'pro' ? (tool.models.find(x => x.id === cs.model) || tool.models[0])
  : (cs.chars.size && !tool.models[0].chars && tool.models.find(x => x.chars)) || tool.models[0];
const cSecs = m => !m.secs ? 0 : m.secs[cs.secs] !== undefined ? cs.secs : +Object.keys(m.secs)[0];
const isKling = m => /^kling3/.test(m.id);
const sbTotal = () => cs.shots.filter(x => x.p.trim()).reduce((a, x) => a + x.s, 0);
const sbTier = t => t <= 5 ? 5 : t <= 10 ? 10 : 15;
const cPrice = m => {
  if (!m.secs) return m.price;
  const k = isKling(m), base = k && cs.sb ? (m.secs[sbTier(sbTotal() || 10)] ?? m.secs[15]) : m.secs[cSecs(m)];
  if (useExt(m)) { const pj = S.jobs.find(j => j.id === cs.after), cost = Math.ceil(m.ext * (Math.min(5, pj?.secs || 5) + cSecs(m)));
    return m.extx === 1 ? Math.max(1, cost) : Math.ceil(cost * m.extx); }   // extending a talking clip: its last 5 s + the new seconds
  return base + (m.chars && !m.noframe && cs.chars.size && !cs.start ? (S.catalog.frame ?? 10) : 0) + (useChk(m) ? (S.catalog.check ?? 12) : 0);   // + the opening picture with the characters
};
const useChk = m => !!(m.check && cs.tool === 'video' && cs.chars.size && !cs.start && $('cChk').checked);
const useExt = m => !!(m.ext && cs.tool === 'video' && cs.after && cs.start && $('cExt').checked);
/* "Is this too much for one clip?": counts the separate actions in a video idea. About one action per 5 seconds looks natural. */
/* ---------- Episode builder (episode.php): the person's own clips joined into one episode on our server ---------- */
const ep = {clips: [], busy: false, snd: {}};   // snd: sound settings per clip id
function renderEpisode() {
  const box = $('epBox');
  const done = S.jobs.filter(j => j.status === 'done' && !j.archived);
  const vids = done.filter(j => j.kind === 'video'), auds = done.filter(j => j.kind === 'audio'), pics = done.filter(j => j.kind === 'image');
  ep.clips = ep.clips.filter(id => vids.some(j => j.id === id));
  if (!box.dataset.built) {
    box.dataset.built = 1;
    box.innerHTML = `<div class="bk">
      <p class="bkn" style="margin:0">Joins videos you created here into one episode: a title card, your opening video, the clips in your order, rolling credits, then your end card. Music plays quietly under the clips and full on the title and credits. Create the clips first with Video or Talking avatar.</p>
      <div class="two"><label>Episode title<input id="epTitle" maxlength="80" placeholder="For example: Emma &amp; Bailey: The Snow Day"></label>
      <label>Line under the title <span class="bkn">(optional)</span><input id="epSub" maxlength="80" placeholder="For example: Episode 7"></label></div>
      <div><b>Clips, in order</b> <span class="bkn">(tap them in the order they play; tap again to take one out)</span><div class="epgrid" id="epClips" style="margin-top:8px"></div>
        <p class="bkn" id="epOlderBox" hidden style="margin:6px 0 0"><button type="button" class="lnk" id="epOlder">Show my older videos and songs</button></p>
        <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-top:10px"><button type="button" class="chip" id="epUp">＋ Upload your own clip, song or voiceover</button>
        <span class="bkn">Free. Videos up to 10 minutes, songs and voiceovers up to 15 minutes, up to 500 MB (MP4, MOV, WebM, MP3, M4A, WAV). Only upload what you own or have the right to use.</span></div>
        <div id="epUpBar" class="bkn" hidden style="margin-top:6px"></div>
        <input type="file" id="epUpFile" accept="video/*,audio/*,.mp4,.mov,.m4v,.webm,.mp3,.m4a,.wav" hidden></div>
      <div id="epSoundBox" hidden><b>Sound for each clip</b> <span class="bkn">(optional: music level, seconds to mute, and one of your own sounds, like a voiceover or song, starting at a set second)</span><div id="epSound" style="display:grid;gap:8px;margin-top:8px"></div></div>
      <div class="two"><label>Opening video <span class="bkn">(optional, like your theme song)</span><select id="epIntro"></select></label>
      <label>Music <span class="bkn">(optional)</span><select id="epMusic"></select></label></div>
      <label>Credits <span class="bkn">(optional: one line each; a line ending with : is bold; leave a blank line between roles)</span><textarea id="epCredits" maxlength="2500" placeholder="Written by:&#10;Your name&#10;&#10;Starring:&#10;Emma and Bailey"></textarea></label>
      <div class="two"><label>End card picture <span class="bkn">(optional)</span><select id="epEnd"></select></label>
      <label>End card words <span class="bkn">(optional)</span><input id="epEndText" maxlength="90" placeholder="For example: www.doglovers.space"></label></div>
      <button type="button" class="btn pri" id="epGo" style="justify-self:start"></button>
      <p class="bkn" style="margin:0">Takes about a minute for every few minutes of video. It shows up under Your creations.</p></div>`;
  }
  const opt = (list, none) => `<option value="">${none}</option>` + list.map(j => `<option value="${j.id}">${esc((j.prompt || '').slice(0, 60))}${j.secs ? ` (${j.secs} s)` : ''}</option>`).join('');
  for (const [id, list, none] of [['epIntro', vids, 'No opening video'], ['epMusic', auds, 'No music'], ['epEnd', pics, 'Plain dark end card']]) {
    const sel = $(id), was = sel.value; sel.innerHTML = opt(list, none); if (list.some(j => j.id === was)) sel.value = was;
  }
  $('epOlderBox').hidden = !S.jobsMore;
  $('epClips').innerHTML = vids.length ? vids.map(j => { const n = ep.clips.indexOf(j.id) + 1;
    return `<button type="button" class="epc" data-epc="${j.id}" aria-pressed="${n > 0}" title="${esc(j.prompt || '')}"><video src="${j.url}#t=0.1" muted playsinline preload="metadata"></video>${n ? `<b>${n}</b>` : ''}<span>${esc((j.prompt || '').slice(0, 40))}</span></button>`; }).join('')
    : '<span class="bkn">No videos yet. Create some with Video or Talking avatar, or upload your own clips below.</span>';
  // One row of sound settings per chosen clip, in play order.
  $('epSoundBox').hidden = !ep.clips.length;
  const aopt = `<option value="">No added sound</option>` + auds.map(j => `<option value="${j.id}">${esc((j.prompt || '').slice(0, 50))}${j.secs ? ` (${j.secs} s)` : ''}</option>`).join('');
  $('epSound').innerHTML = ep.clips.map((id, i) => { const x = ep.snd[id] || {}, j = vids.find(v => v.id === id);
    return `<div class="bk" data-eps="${id}" style="padding:10px;gap:6px"><b>Clip ${i + 1}</b> <span class="bkn">${esc((j?.prompt || '').slice(0, 60))}</span>
      <div class="two"><label>Music under this clip<select data-k="music"><option value="soft">Quiet (normal)</option><option value="song">Louder (a song)</option><option value="lead">The song leads (full music, clip sound low)</option><option value="off">No music</option></select></label>
      <label>Mute the clip's own sound <span class="bkn">(seconds, like 2-4)</span><input data-k="mute" maxlength="40" placeholder="For example: 2-4, 7-8"></label></div>
      <div class="two"><label>Add one of your sounds<select data-k="add">${aopt}</select></label>
      <label>Starts at second<input data-k="at" type="number" min="0" max="600" step="0.5" placeholder="0"></label></div>
      <label style="display:flex;gap:6px;align-items:center"><input data-k="rep" type="checkbox" style="width:auto"> Silence the clip's own sound while the added sound plays</label></div>`; }).join('');
  for (const row of $('epSound').querySelectorAll('[data-eps]')) { const x = ep.snd[row.dataset.eps] || {};
    for (const el of row.querySelectorAll('[data-k]')) { const v = x[el.dataset.k]; if (el.type === 'checkbox') el.checked = !!v; else if (v !== undefined && (el.tagName !== 'SELECT' || [...el.options].some(o => o.value === String(v)))) el.value = v; } }
  if (!$('epSound').dataset.on) { $('epSound').dataset.on = 1;
    $('epSound').addEventListener('input', e => { const row = e.target.closest('[data-eps]'), k = e.target.dataset.k; if (!row || !k) return;
      (ep.snd[row.dataset.eps] ||= {})[k] = e.target.type === 'checkbox' ? e.target.checked : e.target.value; }); }
  const price = S.catalog.episode ?? 25;
  $('epGo').disabled = ep.busy;
  $('epGo').textContent = ep.busy ? 'Starting…' : !S.signedIn ? 'Sign in to build it' : `Build the episode · ${ep.clips.length} clip${ep.clips.length === 1 ? '' : 's'} · ${price ? money(price) : 'free'}`;
}
async function episodeGo() {
  if (!S.signedIn) return openSignIn();
  if ($('epTitle').value.trim().length < 2) return toast('Please type the episode\'s title.', 1);
  if (!ep.clips.length) return toast('Tap the clips you want, in order.', 1);
  const total = ep.clips.reduce((t, id) => t + (S.jobs.find(j => j.id === id)?.secs || 0), 0);
  if (total > 870) return toast(`Your clips add up to ${Math.round(total / 60)} minutes. An episode can be up to 15 minutes with its title, credits and end card, so please use fewer clips.`, 1);
  ep.busy = true; renderEpisode();
  const r = await api('episode', {title: $('epTitle').value, sub: $('epSub').value, clips: ep.clips, intro: $('epIntro').value, music: $('epMusic').value,
    credits: $('epCredits').value, end: $('epEnd').value, endtext: $('epEndText').value,
    sound: Object.fromEntries(ep.clips.map(id => { const x = ep.snd[id] || {};
      return [id, {music: x.music || 'soft', mute: x.mute || '', adds: x.add ? [{id: x.add, at: +x.at || 0, rep: !!x.rep}] : []}]; }))});
  ep.busy = false; renderEpisode();
  if (!r.ok) { toast(r.error, 1); if (r.topup) setTimeout(() => location.hash = '#pricing', 1200); return; }
  S.credits = r.credits; S.jobs.unshift(r.job); crender(); watch(r.job.id);
  toast('Building your episode. It shows up under Your creations when it is ready.');
}
const ACTS = /\b(walk|walks|walking|run|runs|running|sit|sits|sitting|sat|stand|stands|stood|enter|enters|entering|leave|leaves|leaving|come|comes|coming|came|go|goes|going|went|greet|greets|greeting|take|takes|taking|took|order|orders|ordering|talk|talks|talking|chat|chats|chatting|turn|turns|turning|open|opens|opening|close|closes|pick|picks|picking|hand|hands|hug|hugs|hugging|wave|waves|waving|dance|dances|dancing|jump|jumps|jumping|eat|eats|eating|drink|drinks|drinking|pour|pours|pouring|laugh|laughs|laughing|kiss|kisses|throw|throws|catch|catches|drive|drives|driving|climb|climbs|fly|flies|flying|fall|falls|serve|serves|serving|bring|brings|brought|give|gives|gave|hold|holds|look|looks|cook|cooks|write|writes|read|reads|play|plays|playing|continue|continues|arrive|arrives)\b/gi;
function countActs(t) { const seen = new Set(); for (const w of (t.match(ACTS) || [])) seen.add(w.toLowerCase().replace(/(ing|s|ed)$/, '')); return seen.size; }
/* Photos: no question on each photo (Joseph, 2026-12-23). Each person is told once that every photo they add must be theirs
   to use (ownNotice below), and a short line under the photo button says it too. A copied voice still asks each time. */
document.addEventListener('change', e => {
  const i = e.target;
  if (!(i instanceof HTMLInputElement) || i.type !== 'file' || !i.files[0] || i.id !== 'chVoiceFile') return;
  if (!confirm('Is this your own voice, or did the speaker agree to have their voice copied?')) { i.value = ''; e.stopImmediatePropagation(); if (typeof crender === 'function') crender(); }
}, true);
function ownNotice() {
  try { if (localStorage.getItem('ownNote1')) return; } catch (e) { return; }
  const d = document.createElement('dialog'); d.className = 'appsdlg';
  d.innerHTML = `<h2 style="margin-top:0">Before you add photos</h2><p>Only add photos you own or have the right to use, and only of people who agreed to it.</p>
<p>Photos are checked. Nude, sexual or harmful pictures are never allowed, and accounts that break this rule are closed.</p>
<button type="button" class="btn pri" style="width:100%">I understand</button>`;
  d.querySelector('button').onclick = () => { try { localStorage.setItem('ownNote1', '1'); } catch (e) {} d.close(); d.remove(); };
  document.body.appendChild(d); d.showModal();
}
// "✨ Let AI help me write it": one helper for every tool's writing box (Joseph, 2026-12-24). Free; needs sign-in.
const AIW = '✨ Let AI help me write it';
const aiBtn = id => `<button type="button" class="chip aiw" id="${id}">${AIW}</button>`;
const aiHead = (label, id) => `<span style="display:flex;align-items:center;gap:10px;flex-wrap:wrap">${label} ${aiBtn(id)}</span>`;
async function aiWrite(btnId, boxId, kind, more, signedOut) {
  const btn = $(btnId), box = $(boxId), o = Object.assign({ kind, text: box.value }, more || {});
  if (kind === 'about' && !o.name) { toast('Type the product name first.', 1); $('adName').focus(); return; }
  const lbl = btn.textContent; btn.disabled = true; btn.textContent = 'Writing…';
  try {
    const r = await fetch('api.php?a=write', { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(o) });
    const j = await r.json().catch(() => ({}));
    if (j.signin) { if (signedOut) signedOut(); else openSignIn(); }
    else if (j.ok) { box.value = j.text; box.dispatchEvent(new Event('input', { bubbles: true })); if (kind === 'song') box.style.height = Math.min(box.scrollHeight + 6, 560) + 'px'; box.focus(); }
    else toast(j.error || 'Sorry, that did not work. Please try again.', 1);
  } catch (e) { toast('You seem to be offline. Please try again.', 1); }
  btn.disabled = false; btn.textContent = lbl;
}
function cWriteKind() {
  const tool = S.catalog.tools[cs.tool], m = tool ? cModelNow(tool) : {};
  if (cs.tool === 'avatar') return 'speech';
  if (cs.tool === 'voice') return m.voices ? 'speech' : m.id === 'music' ? 'music' : 'sfx';
  return cs.tool === 'edit' ? 'edit' : cs.tool === 'video' ? 'video' : 'image';
}
function cLocalHelp() {   // the old quick add-on, for visitors who are not signed in
  const p = $('cIdea');
  if (cs.tool === 'video') { if (!p.value.includes('slowly')) p.value = p.value.trim().replace(/[.,]$/, '') + ', moving slowly and naturally, relaxed real-life pace, gentle steady camera'; }
  else if (cs.tool === 'image' || cs.tool === 'edit') { if (!p.value.includes('golden hour')) p.value = p.value.trim() + ', golden hour light, rich detail, sharp focus'; }
  else openSignIn();
}
function form(o) { const f = new FormData(); for (const k in o) f.append(k, o[k]); return f; }
function crender() {
  try { sessionStorage.setItem('sparkTool', cs.tool); } catch (e) {}   // a refresh reopens the same tab (2026-12-22)
  const c = T.find(t => t[0] === cs.tool), tool = S.catalog.tools[cs.tool], tpl = cs.tool === 'templates', book = cs.tool === 'book', epi = cs.tool === 'episode', goal = cs.tool === 'start', kit = cs.tool === 'kit', ads = cs.tool === 'ads', dr = cs.tool === 'drama' && !!(S.beta && S.beta.drama), soon = !tool && !tpl && !book && !epi && !goal && !kit && !ads && !dr;
  const tb = t => `<button type="button" data-t="${t[0]}" aria-current="${t[0] === cs.tool ? 'page' : 'false'}">${t[1]}${S.catalog.tools[t[0]] || t[0] === 'templates' || t[0] === 'book' || t[0] === 'episode' || t[0] === 'start' || t[0] === 'kit' || t[0] === 'ads' ? '' : ' <small style="color:var(--mut)">soon</small>'}</button>`;
  const all = T.map(t => [t[0], tb(t)]);
  all.splice(1, 0, ['', '<a class="rktab" href="rocket.html">🚀 Rocket Ads</a>']);   // its own page, saved to the Home Screen (Joseph, 2026-12-28)
  if (S.signedIn) all.splice(1, 0, ['', '<button type="button" id="vaultGo" class="vlttab">★ Brand Vault</button>']);   // sidebar only (Joseph, 2026-12-25)
  all.push(...[].concat(
    S.signedIn ? [['', `<button type="button" id="refOpen" class="sharetab">🎁 Share &amp; earn</button>`]] : [],
    [['', `<a class="mvtab" href="${MOVIE}">Kids' movie <small>$39.99</small></a>`]],
    [['', `<button type="button" id="mcpTab" class="mcptab">Available MCPs${S.apps && S.apps.length ? ` <small>(${S.apps.length} connected)</small>` : ''}</button>`]],
    [['', '<a class="sblink" href="#tools">What you can create</a>']],
    [['', '<a class="sblink" href="#gallery">Examples</a>']],
    [['', '<a class="sblink" href="books.php">AI Books</a>']],   // under Examples (Joseph, 2026-12-27)
    [['', '<button type="button" id="helpTab">Help Center</button>']]));
  const half = Math.ceil(all.length / 2), shown = all.slice(0, half), extra = all.slice(half);
  if (extra.some(x => x[0] === cs.tool)) cs.more = true;
  $('ctools').innerHTML = shown.map(x => x[1]).join('')
    + `<button type="button" id="moreTog" class="more" aria-expanded="${!!cs.more}">${cs.more ? 'Fewer tools ▴' : 'More tools ▾'}</button>`
    + (cs.more ? extra.map(x => x[1]).join('') : '');
  $('cTitle').textContent = c[2]; $('cSub').textContent = c[3];
  const au = cs.tool === 'voice', av = cs.tool === 'avatar';
  $('cForm').hidden = soon || tpl || book || epi || goal || kit || ads || dr; $('dramaBox').hidden = !dr; $('kitBox').hidden = !kit; $('adBox').hidden = !ads; $('startBox').hidden = !goal; $('cSoon').hidden = !soon; if (soon) $('cSoon').innerHTML = cs.tool === 'drama' ? '<p style="margin:0"><b>Coming soon.</b> Mini Dramas is in testing now. <a href="mini-dramas.html">See what it creates</a>. Until it opens, create talking scenes in Video and join them with the Episode builder.</p>' : '<p style="margin:0"><b>Coming soon.</b> This tool is being built. Images, videos and photo edits are ready now.</p>'; $('tplBox').hidden = !tpl; $('bookBox').hidden = !book; $('epBox').hidden = !epi;
  $('bal').textContent = S.signedIn ? `$${(S.credits / 100).toFixed(2)} · ${S.credits} credits` : '';
  // #cMid holds the Top up button, centered on the second header row (Joseph, 2026-12-24); Available MCPs lives in the side tabs.
  const ps = S.pass && S.pass.plan ? `<button type="button" class="lnk" id="passMg">${S.pass.label} Pass${S.pass.ends && S.pass.until ? ` (ends ${new Date(S.pass.until * 1000).toLocaleDateString()})` : S.pass.late ? ' (update your card)' : ''}</button>` : '';
  $('cAcct').innerHTML = (S.signedIn ? `${ps}<button type="button" class="lnk" id="signout">Sign out</button><button type="button" class="lnk" id="delacct">Delete account</button>` : `<button type="button" class="lnk" id="signin2">Sign in</button>`);
  if (tpl) renderTpl();
  if (goal) renderGoals();
  if (book) renderBook();
  if (epi) renderEpisode();
  if (kit) renderKit();
  if (ads) renderAds();
  if (dr) drLoad();
  if (soon || tpl || book || epi || goal || kit || ads || dr) return renderMine();
  if (!tool.models.find(m => m.id === cs.model)) cs.model = tool.models[0].id;
  const m = cModelNow(tool), vid = cs.tool === 'video';
  if (!vid) { cs.start = null; cs.after = ''; $('cWarn').hidden = true; }
  $('cLabel').textContent = av ? 'Type what they should say' : cs.tool === 'edit' ? 'What should change?' : au && m.voices ? 'Type the words to say' : au && m.id === 'music' ? 'Describe the song or music' : au ? 'Describe the sound' : 'Describe what you want';
  $('kindBox').hidden = !au;
  if (au) $('kindBox').innerHTML = tool.models.map(x => `<button type="button" class="chip" data-kd="${x.id}" aria-pressed="${x.id === m.id}">${esc(x.name)}</button>`).join('');
  $('voiceBox').hidden = !m.voices;
  if (m.voices) {
    const vk = voiceKey(); if ($('cVoice').dataset.k !== vk) { $('cVoice').innerHTML = voiceOptions(cs.voice); $('cVoice').dataset.k = vk; }
    $('cVoice').value = cs.voice;
    $('cSpeeds').innerHTML = [['slow', 'A bit slower'], ['normal', 'Normal'], ['fast', 'A bit faster']].map(([id, n]) => `<button type="button" class="chip" data-spd="${id}" aria-pressed="${cs.speed === id}">${n}</button>`).join('');
  }
  $('cIdea').placeholder = av ? 'For example: Hi everyone! Welcome to my shop. Today I want to show you our brand-new spring collection.' : au && m.voices ? 'For example: Once upon a time, Emma and Bailey found a glowing book under the old oak tree.'
    : au && m.id === 'music' ? 'Want singing? Type what your song is about (for example: a birthday song for Emma, who loves her dog Bailey), then tap Write my song. For music only: a happy, bouncy tune with ukulele and hand claps, instrumental'
    : au ? 'For example: a big wooden door creaking open slowly'
    : cs.tool === 'edit' ? 'For example: change it to a snowy winter day'
    : vid && cs.after ? 'What happens next? For example: they sit down slowly at a table by the window'
    : vid && cs.start ? 'What should move? For example: she smiles and slowly turns toward the window'
    : vid ? 'For example: two women walk slowly into a cozy coffee shop on a rainy evening' : 'For example: a cozy coffee shop on a rainy evening, warm lights';
  $('cTip').textContent = av ? `At least 40 and up to ${m.maxlens ? m.maxlens[cSecs(m)] : m.maxlen} characters for ${cSecs(m)} seconds. A clear, front-facing face photo works best (JPG, PNG or WebP, under 8 MB).` : au && m.voices ? `Up to ${m.maxlen} characters (about a minute). Commas and periods add pauses.` : au ? 'Tip: say the mood, the instruments or the sound, and how long.' : vid ? 'Tip: one moment per clip, and say the pace (slowly, gently).' : 'Tip: say what, where, and the mood.';
  const kl = vid && isKling(m);
  if (!kl) cs.sb = false;
  $('sbMode').hidden = !kl;
  for (const b of document.querySelectorAll('[data-sb]')) b.setAttribute('aria-pressed', (b.dataset.sb === '1') === cs.sb);
  const np = !!tool.noprompt;
  $('cIdea').hidden = cs.sb || np; $('cLabel').hidden = cs.sb || np; $('sbShots').hidden = !cs.sb;
  $('cHelp').hidden = np; $('cSong').hidden = np || cWriteKind() !== 'music'; $('cTip').hidden = np; $('cStyleLbl').hidden = np || au || av; $('cStyles').hidden = np || au || av; $('cStylesPrev').hidden = np || au || av;
  if (cs.sb) renderShots();
  const ch = (cs.mode === 'simple' ? tool.models.some(x => x.chars) : !!m.chars) && (vid || cs.tool === 'image');
  $('charBox').hidden = !ch;
  if (ch && !S.signedIn) $('cChars').innerHTML = `<button type="button" class="chip" id="signin3">Sign in to save your characters, products and logo</button>`;   // otherwise visitors from the Brand Vault page find nothing
  if (ch && S.signedIn) {
    for (const id of [...cs.chars]) if (!(S.chars || []).some(c => c.id === id)) cs.chars.delete(id);
    $('cChars').innerHTML = (S.chars || []).map(c => `<span class="cchip" role="button" tabindex="0" data-ch="${c.id}" aria-pressed="${cs.chars.has(c.id)}"><img src="${c.url}" alt="">${esc(c.name)}${c.kind !== 'char' ? ` <small class="soft">${VKIND[c.kind] || ''}</small>` : `<button type="button" class="x" data-chvoice="${c.id}" aria-label="${c.voice ? 'Change' : 'Add'} ${esc(c.name)}'s voice" title="${c.voice ? 'Has a voice: tap to hear or change it' : 'Give them a voice'}">${c.voice ? '🔊' : '🎤'}</button>`}<button type="button" class="x" data-chdel="${c.id}" aria-label="Delete ${esc(c.name)}">×</button></span>`).join('')
      + `<button type="button" class="chip" id="charAdd">+ Character</button><button type="button" class="chip" id="prodAdd">+ Product</button><button type="button" class="chip" id="logoAdd">+ Logo</button><button type="button" class="chip" id="propAdd">+ Place or thing</button><button type="button" class="chip" id="brandEd">🎨 Brand colors${(S.brand && S.brand.colors || []).map(c => ` <span class="sw" style="background:${c}"></span>`).join('')}</button>`
      + (vid && cs.chars.size && !cs.start ? `<p class="soft" style="flex-basis:100%;margin:4px 0 0">${m.noframe ? 'Your characters go straight into the scene. Write what each one says in quotes to hear them talk.' : `We'll first create the opening picture with your characters in it (+${S.catalog.frame ?? 10} credits), then bring it to life.`}</p>` : '');
  }
  $('lenBox').hidden = !m.secs || cs.sb;
  if (m.secs) $('cLens').innerHTML = Object.entries(m.secs).map(([k, p]) => `<button type="button" class="chip" data-len="${k}" aria-pressed="${+k === cSecs(m)}">${k} seconds · ${money(p)}</button>`).join('');
  $('cStart').hidden = !(vid && cs.start);
  $('cChkL').hidden = !(vid && m.check && cs.chars.size && !cs.start);
  $('cChkP').textContent = money(S.catalog.check ?? 12);
  if (vid && cs.start) {
    if (cs.start.url !== $('cThumb').dataset.u) { $('cThumb').src = cs.start.url; $('cThumb').dataset.u = cs.start.url; }
    $('cStartT').textContent = cs.after ? 'Continuing your scene' : 'Starting picture added';
    $('cExtL').hidden = !(cs.after && m.ext);
    $('cStartP').textContent = useExt(m) ? 'The new clip carries on from the end of your video, with the same voices and movement.' : cs.after ? 'The new clip starts from the last moment of your video.' : 'Your video starts from this picture.';
  }
  fillRow($('cStyles'), [['none','No style'], ...styles].map(([id, n]) => styChip('data-cs', id, n, cs.style === id)).join(''));
  fillPrev($('cStylesPrev'), cs.style);
  $('cShapes').innerHTML = shapes.map(([id, n]) => `<button type="button" class="chip" data-sh="${id}" aria-pressed="${cs.shape === id}">${n}</button>`).join('');
  $('shapeBox').hidden = cs.tool === 'edit' || np || au || av;
  $('cPhoto').hidden = tool.photo === 'no' || (vid && !!cs.start);
  $('cEnd').hidden = !(vid && m.endpic);
  $('cEnd').textContent = $('cEndFile').files[0] ? 'End picture added ✓ (tap to remove)' : 'Add an end picture (optional)';
  $('cOwn').hidden = $('cPhoto').hidden;
  $('cPhoto').textContent = $('cFile').files[0] ? 'Photo added ✓ (tap to change)' : tool.photo === 'required' ? (av ? 'Add a face photo' : np ? 'Add your photo' : 'Add the photo to change') : 'Add a photo (optional)';
  $('mSimple').setAttribute('aria-pressed', cs.mode === 'simple'); $('mPro').setAttribute('aria-pressed', cs.mode === 'pro');
  $('proBox').hidden = cs.mode !== 'pro' || au; $('simpleBox').hidden = cs.mode === 'pro' || au;
  $('cModel').innerHTML = tool.models.map(x => `<option value="${x.id}" ${x.id === cs.model ? 'selected' : ''}>${esc(x.name)} · ${x.secs ? 'from ' : ''}${money(x.secs ? Math.min(...Object.values(x.secs)) : x.price)}</option>`).join('');
  $('simpleBox').innerHTML = np ? `We'll use <b>${esc(m.name)}</b>. Add your photo, then tap Create.` : `We'll use <b>${esc(m.name)}</b>, a great pick for this. Want to choose yourself? Switch to Pro at the top.`;
  // The advertised "from" price is the budget model; Simple mode picks the best one. Say so, with a one-tap switch.
  if (cs.mode !== 'pro' && !au && S.signedIn) {
    const cheap = tool.models.filter(x => x !== m && (!cs.chars.size || x.chars || !m.chars)).map(x => [x, cPrice(x)])
      .sort((a, b) => a[1] - b[1])[0];
    if (cheap && cheap[1] < cPrice(m)) $('simpleBox').innerHTML += ` <button type="button" class="lnk" data-cheap="${cheap[0].id}">Want it for less? Use ${esc(cheap[0].name)} · ${money(cheap[1])}</button>`;
  }
  const cfree = cFree();
  $('cGo').textContent = cs.busy ? 'Starting…' : S.signedIn ? `Create · ${money(cPrice(m))}` : cfree ? 'Create · free (your free try)' : 'Sign in to create';
  $('cGo').disabled = cs.busy;
  $('cHuman').hidden = !(cfree && S.human); if (cfree) needHuman('cHuman');
  renderMine();
}
let showArch = false, picking = false; const picked = new Set();
// Your creations: show 24 at a time, load pictures and videos only near the screen, and never redraw an unchanged list
// (182 tiles all loading at once made iPad Safari flash and reload the page, 2026-12-22).
let mineShow = 24, mineHtml = '', mineObs = null;
/* Load a tile's picture backdrop or video only when it comes near the screen. */
function mineLazy() {
  const els = $('mine').querySelectorAll('[data-src],[data-pic]');
  const show = el => { if (el.dataset.src) { el.src = el.dataset.src; el.removeAttribute('data-src'); } if (el.dataset.pic) { el.style.setProperty('--pic', `url("${el.dataset.pic}")`); el.removeAttribute('data-pic'); } };
  if (!('IntersectionObserver' in window)) return els.forEach(show);
  if (mineObs) mineObs.disconnect();
  mineObs = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { show(e.target); mineObs.unobserve(e.target); } }), {rootMargin: '600px 0px'});
  els.forEach(el => mineObs.observe(el));
}
/* Look at a picture on the page instead of a new tab (leaving the page made Safari reload it). */
function viewPic(url, alt) {
  const d = document.createElement('dialog'); d.className = 'picview';
  d.innerHTML = `<img src="${esc(url)}" alt="${esc(alt)}"><div class="row"><a class="btn" href="${esc(url)}" download>Download</a><button type="button" class="btn pri" data-close>Close</button></div>`;
  document.body.appendChild(d);
  d.addEventListener('click', e => { if (e.target.closest('[data-close]') || e.target === d) d.close(); });
  d.addEventListener('close', () => d.remove());
  d.showModal();
}
function renderMine() {
  const nArch = S.jobs.filter(j => j.archived).length;
  if (!nArch) showArch = false;
  const jobsAll = S.jobs.filter(j => !!j.archived === showArch), jobs = jobsAll.slice(0, mineShow);
  $('archTog').hidden = !nArch && !showArch;
  $('archTog').textContent = showArch ? '← Back to my creations' : `Archived (${nArch})`;
  const can = jobsAll.filter(j => j.status !== 'running');
  for (const id of [...picked]) if (!can.some(j => j.id === id)) picked.delete(id);
  if (!can.length) picking = false;
  $('pickTog').hidden = !can.length; $('pickTog').textContent = picking ? 'Cancel' : 'Select';
  $('pickBar').hidden = !picking;
  pickLabels(can.length);
  const fa = document.activeElement, fid = fa && fa.closest && fa.closest('.nvp') ? fa.closest('.nvp').id : '', fsel = fid && fa.tagName === 'TEXTAREA' ? [fa.selectionStart, fa.selectionEnd] : null;
  const mineNew = jobs.length ? jobs.map(j => `<figure data-id="${j.id}"${picking && picked.has(j.id) ? ' class="picked"' : ''}>${picking && j.status !== 'running' ? `<button type="button" class="pick" data-pick="${j.id}" aria-pressed="${picked.has(j.id)}" aria-label="Select">${picked.has(j.id) ? '✓' : ''}</button>` : ''}${j.status === 'done'
    ? j.kind === 'book' ? (j.tool === 'kit' ? kitTile(j) : bookTile(j)) : `<div class="ph"${j.kind === 'image' ? ` data-pic="${j.url}"` : ''}>${j.kind === 'video' ? `<video data-src="${j.url}#t=0.1" controls playsinline muted preload="metadata"></video>` : j.kind === 'audio' ? `<div class="aud"><span aria-hidden="true">♪</span><audio src="${j.url}" controls preload="none"></audio></div>` : `<a href="${j.url}" data-view="${j.url}"><img src="${j.url}" alt="${esc(j.prompt)}" loading="lazy"></a>`}</div><figcaption><a href="${j.dl || j.url}">Download</a> · ${esc(j.model)}${j.secs ? ' · ' + j.secs + 's' : ''}${j.demo ? ' · sample' : ''}</figcaption>${acts(j)}`
    : j.status === 'review' ? (j.pic ? picTile(j) : reviewTile(j))
    : j.status === 'running' ? `<div class="ph"><div class="busy">${j.progress ? esc(j.progress) + '…' : j.stage === 'check' ? 'Almost done: listening to check the words…' : j.stage === 'frame' ? 'Step 1 of 2: creating the opening picture with your characters…' : j.stage === 'video' ? 'Step 2 of 2: bringing it to life…' : 'Creating it with ' + esc(j.model) + '…'}</div></div>`
    : `<div class="ph"><div class="busy">Didn't work. ${j.cost ? j.cost + ' credits are back.' : ''}</div></div>`}${j.status !== 'running' && j.status !== 'review' && !picking ? `<div class="keep"><button type="button" data-arch="${j.id}">${j.archived ? 'Unarchive' : 'Archive'}</button><button type="button" data-del="${j.id}">Delete</button></div>` : ''}</figure>`).join('')
    : `<p class="note">${showArch ? 'Nothing archived.' : S.signedIn ? 'What you create shows up here.' : 'Sign in to see what you create here.'}</p>`;
  const left = jobsAll.length - jobs.length;
  $('mineMoreBox').hidden = left <= 0 && !S.jobsMore; $('mineMore').textContent = left > 0 ? `Show more (${left} more)` : 'Show older creations';
  if (mineNew === mineHtml) return;   // nothing changed: leave the tiles (and any playing video) alone
  // Keep the person's place: note the first tile on screen (and the next ones, in case it was just deleted), redraw, scroll back to it.
  const figs = [...$('mine').querySelectorAll('figure[data-id]')], i0 = figs.findIndex(f => f.getBoundingClientRect().bottom > 0);
  const anchors = i0 >= 0 ? figs.slice(i0, i0 + 6).map(f => [f.dataset.id, f.getBoundingClientRect().top]) : [];
  mineHtml = mineNew; $('mine').innerHTML = mineNew; mineLazy();
  for (const [id, top] of anchors) { const f = $('mine').querySelector(`figure[data-id="${id}"]`); if (f) { scrollBy(0, f.getBoundingClientRect().top - top); break; } }
  if (fid && $(fid)) { const el = $(fid).querySelector(fa.tagName === 'SELECT' ? 'select' : 'textarea'); if (el) { el.focus(); if (fsel) el.setSelectionRange(fsel[0], fsel[1]); } }
}
/* Storyboard rows: one per shot, typed into directly (no redraw while typing). */
function renderShots() {
  const box = $('sbShots');
  if (!box.dataset.built) {
    box.innerHTML = cs.shots.map((x, i) => `<div class="shot"><b>Shot ${i + 1}${i === 2 ? ' <span class="soft">(optional)</span>' : ''}</b>
      <textarea data-shot="${i}" placeholder="${['For example: two women walk slowly into a cozy coffee shop', 'For example: they sit down at a table by the window', 'For example: they smile and start chatting'][i]}"></textarea>
      <div class="row"><label class="soft" for="ss${i}">Length</label><select id="ss${i}" data-shots="${i}">${[2,3,4,5,6,7,8,9,10].map(n => `<option value="${n}" ${n === x.s ? 'selected' : ''}>${n} seconds</option>`).join('')}</select></div></div>`).join('')
      + `<p class="sbtot" id="sbTot"></p>`;
    box.dataset.built = '1';
  }
  for (const t of box.querySelectorAll('[data-shot]')) if (t.value !== cs.shots[+t.dataset.shot].p) t.value = cs.shots[+t.dataset.shot].p;
  const tot = sbTotal(), tool = S.catalog.tools.video, m = tool && cModelNow(tool);
  $('sbTot').textContent = tot > 15 ? `Total ${tot} seconds: please keep it to 15 or less.` : `Total ${tot || 0} seconds${m ? ' · ' + money(cPrice(m)) : ''}. One clip, so the same people stay in every shot.`;
  $('sbTot').style.color = tot > 15 ? '#EF4444' : '';
}
/* Buttons under each finished creation. */
const nvOpen = {};   // New voice boxes that are open, with what was typed (the list redraws while jobs run)
function vfixPrice(d, secs) { const r = (S.catalog?.vfix || {})[d]; return r ? Math.max(r[2], Math.ceil(Math.max(1, secs || 5) * r[0]) + r[1]) : 0; }
/* "Fix it" (beginner review): pick what's wrong, and the studio sets up a new try with the same words plus the fix. */
const FIXES = [['face','Faces or hands look wrong','Natural, realistic faces and hands with the right number of fingers.'],
  ['ask',"It's not what I asked for",'Follow the description closely: '],['color','Colors or light are off','Bright, natural colors and soft, even light.'],
  ['bg','Change the background','Background: '],['text','Words or letters are wrong','Keep any text short and spelled exactly: '],
  ['move','Movement looks strange','Smooth, slow, natural movement with a steady camera.']];
const fixBtn = j => j.ad && j.status === 'done' ? `<button type="button" data-adfix="${j.id}">🔧 Fix this ad</button>`
  : j.status === 'done' && j.prompt && (j.kind === 'image' || j.kind === 'video') && !['upscale','cutout','join'].includes(j.tool)
  ? `<button type="button" data-fix="${j.id}">🔧 Fix it</button>` : '';
function fixPanel(btn) {
  const old = document.querySelector('.fixp'); if (old) { const same = old.dataset.id === btn.dataset.fix; old.remove(); if (same) return; }
  const j = S.jobs.find(x => x.id === btn.dataset.fix); if (!j) return;
  const p = document.createElement('div'); p.className = 'fixp'; p.dataset.id = j.id;
  p.innerHTML = '<b>What would you like to fix?</b><div class="chips">' + FIXES.filter(f => f[0] !== 'move' || j.kind === 'video').map(f => `<button type="button" class="chip" data-fx="${f[0]}">${f[1]}</button>`).join('') + '</div>'
    + '<p class="note">We copy your words with the fix added. You check the price, then tap Create. Your first result stays saved.</p>';
  btn.closest('.acts').after(p);
}
function useFix(id, fx) {
  const j = S.jobs.find(x => x.id === id), f = FIXES.find(x => x[0] === fx); if (!j || !f) return;
  document.querySelector('.fixp')?.remove();
  const tool = j.kind === 'video' ? (j.tool === 'avatar' ? 'avatar' : 'video') : (j.tool === 'edit' ? 'edit' : 'image');
  cs.tool = tool; cs.mode = 'simple'; cs.model = ''; cs.sb = false; cs.needPhoto = tool === 'edit' || tool === 'avatar' ? 'the same photo again' : '';
  const base = (j.prompt || '').replace(/\s+$/, '');
  const open = f[2].endsWith(': ');
  $('cIdea').value = open ? base + '\n' + f[2] : base + ' ' + f[2];
  crender(); $('cForm').scrollIntoView({behavior: 'smooth', block: 'start'});
  const t = $('cIdea'); t.focus(); t.setSelectionRange(t.value.length, t.value.length);
  toast(open ? 'Finish the last line with what you want, check the price, then tap Create.' : 'Fix added to your words. Check the price, then tap Create.');
}
/* Problem desk (desk.php, 2026-12-26): "Something's wrong?" on every finished video. Our check looks at it; a free fix or
   redo happens only when the check finds a problem, otherwise the note under the video says what was checked. */
const WHY = [['lips', "Lips don't match the voice"], ['face', 'Face or body changed'], ['words', 'Wrong or missing words'], ['look', 'Looks wrong (hands, room, glitches)'], ['other', 'Something else']];
async function picRedoGo(id) {
  if (!confirm('Create this picture again, free? You keep this one too. (One free redo per picture, 3 a day.)')) return;
  const r = await api('pic_redo', {id});
  if (!r.ok) return toast(r.error, 1);
  const o = S.jobs.find(x => x.id === id); if (o) o.picRedo = false;
  S.jobs.unshift(r.job); crender(); renderMine && renderMine(); watch(r.job.id);
  toast(`Creating it again, free. ${r.left} free redo${r.left === 1 ? '' : 's'} left today.`);
}
const helpBtns = j => !j.help ? '' : `<button type="button" data-issue="${j.id}">🛟 Something's wrong?</button>`;
const deskNote = j => j.deskNote ? `<p class="note" style="margin:8px 0 0"><b>${j.deskStatus === 'rejected' ? 'Our check:' : 'Fixed:'}</b> ${esc(j.deskNote)}</p>`
  : j.redo ? '<p class="note" style="margin:8px 0 0">This is your free redo. Each creation gets one; to change this one, use Fix it to create a new version.</p>' : '';
function issuePanel(btn) {
  const old = document.querySelector('.fixp'); if (old) { const same = old.dataset.id === btn.dataset.issue; old.remove(); if (same) return; }
  const p = document.createElement('div'); p.className = 'fixp'; p.dataset.id = btn.dataset.issue;
  p.innerHTML = "<b>What's wrong with it?</b><div class=\"chips\">" + WHY.map(w => `<button type="button" class="chip" data-why="${w[0]}">${w[1]}</button>`).join('') + '</div>'
    + '<p class="note">Our system checks it within the hour (lip sync, face, words, glitches). If the check finds a problem, we fix it or create it again free, once per creation. If it finds nothing wrong, you\'ll see a note here saying what was checked.</p>';
  btn.closest('.acts').after(p);
}
async function issueGo(id, why) {
  const note = why === 'other' ? prompt('Tell us what looks wrong (optional):', '') : '';
  if (note === null) return;
  document.querySelector('.fixp')?.remove();
  const r = await api('issue', {id, why, note: note || ''});
  toast(r.ok ? "Thanks! Our system checks it within the hour. You'll see the result under the video." : r.error, !r.ok);
}
/* "Fix this ad" (Ad Pack): same product, logo, size and scene; a new headline and/or a short note. */
async function adFix(id) {
  const j = S.jobs.find(x => x.id === id); if (!j) return;
  const old = (j.prompt.match(/: (.*)$/) || [, ''])[1];
  const headline = prompt('New headline (leave it as it is to keep it):', old); if (headline === null) return;
  const note = prompt('Anything else to change? (optional, for example: brighter background, or bigger letters)', ''); if (note === null) return;
  const h = headline.trim() === old.trim() ? '' : headline.trim();
  if (!h && !note.trim()) return toast('Nothing to change. Type a new headline or what to change.', 1);
  const price = S.catalog.ad || 12;
  if (!confirm(`Create this ad again with your product${h ? ` and the headline "${h}"` : ''}? It costs ${money(price)}.`)) return;
  const r = await api('ad_redo', {id, headline: h, note: note.trim()});
  if (!r.ok) { if (r.topup) location.hash = '#pricing'; return toast(r.error, 1); }
  S.credits = r.credits; S.jobs.unshift(r.job); crender(); watch(r.job.id);
  toast('Creating your fixed ad. It shows up first in Your creations.');
}
function acts(j) {
  if (!S.signedIn) return `<div class="acts"><button type="button" id="signin3">Keep it and create more: sign in free</button></div>`;
  if (j.tool === 'upload') return `<div class="acts"><button type="button" data-t="episode">🎬 Use it in the Episode builder</button></div>`;   // the person's own file: no paid AI fixes
  if (j.kind === 'image') return `${j.redo ? '<p class="note" style="margin:8px 0 0">This is your free redo. Each picture gets one; to change this one, use Fix it.</p>' : ''}<div class="acts">${j.picRedo ? `<button type="button" data-picredo="${j.id}">🔁 Free redo</button>` : ''}${fixBtn(j)}<button type="button" data-life="${j.id}">▶ Bring this to life</button><button type="button" data-savech="${j.id}">★ Save to Brand Vault</button></div>`;
  if (j.kind !== 'video') return '';
  const scene = j.tool === 'avatar' || j.tool === 'vfix' ? '' : `<button type="button" data-next="${j.id}">➜ Continue this scene</button>${j.after && j.tool !== 'join' ? `<button type="button" data-join="${j.id}">Join scene into one video · 5¢</button>` : ''}`;
  const max = Math.max(1, j.secs || 5) * 16, vo = voiceOptions(nvOpen[j.id]?.voice);
  // Words check (talking scenes): what the clip says compared with the lines in quotes.
  const sp = j.speech, miss = sp ? sp.lines.filter(l => !l.ok) : [];
  const words = !sp ? '' : sp.ok ? `<p class="soft" style="margin:4px 0">✓ Words check: every line was heard.</p>`
    : `<p style="margin:4px 0;color:#b91c1c"><b>⚠ Words check:</b> ${sp.label ? 'the clip says a picture label out loud. ' : ''}${miss.length ? `We didn't clearly hear ${miss.map(l => '"' + esc(l.said) + '"').join(', ')}. ` : ''}<span class="soft">Heard: "${esc(sp.heard)}"</span></p>`;
  return `${words}${deskNote(j)}<div class="acts">${helpBtns(j)}${fixBtn(j)}${scene}<button type="button" data-sharp="${j.id}">✨ Sharpen · ${money(vfixPrice('sharpen', j.secs))}</button><button type="button" data-nv="${j.id}">🎤 New voice</button>${j.shape !== 'tall' ? `<button type="button" data-tall="${j.id}">📱 Create a tall version</button>` : ''}</div>
<div class="nvp" id="tall-${j.id}" hidden><p class="bkn" style="margin:0">Turn it into a tall 9:16 video for Shorts, Reels and TikTok:</p><div class="acts"><button type="button" data-tallgo="${j.id}" data-how="tall">AI fills in the top and bottom · ${money(vfixPrice('tall', j.secs))}</button><button type="button" data-tallgo="${j.id}" data-how="tallcrop">Smart crop that follows the speaker · ${money(vfixPrice('tallcrop', j.secs))}</button></div></div>
<div class="nvp" id="nv-${j.id}"${nvOpen[j.id] ? '' : ' hidden'}><textarea maxlength="${max}" rows="3" placeholder="What should they say? Their lips will follow your words. (up to ${max} characters)">${esc(nvOpen[j.id]?.text || '')}</textarea>
<div class="nvr"><select aria-label="Voice">${vo}</select><select class="nvm" aria-label="Quality">${(j.secs || 5) <= 10 ? [['voice', 'Best quality'], ['voicek', 'Budget']] .map(([k, n]) => `<option value="${k}"${(nvOpen[j.id]?.model || 'voice') === k ? ' selected' : ''}>${n} · ${money(vfixPrice(k, j.secs))}</option>`).join('') : `<option value="voice">Best quality · ${money(vfixPrice('voice', j.secs))}</option>`}</select><button type="button" data-nvgo="${j.id}">Create it</button></div></div>`;
}
/* The last moment of a finished video, as a picture (made on this device, free). */
function lastFrame(url) {
  return new Promise((ok, no) => {
    const v = document.createElement('video');
    v.muted = true; v.playsInline = true; v.preload = 'auto'; v.setAttribute('playsinline', '');
    v.style.cssText = 'position:fixed;left:-9999px;width:2px;height:2px';
    document.body.appendChild(v);
    const done = (f, x) => { v.remove(); clearTimeout(t); f(x); }, t = setTimeout(() => done(no, new Error('timeout')), 25000);
    v.addEventListener('loadedmetadata', () => { v.currentTime = Math.max(0, v.duration - 0.08); }, {once: true});
    v.addEventListener('seeked', () => {
      try {
        const c = document.createElement('canvas'); c.width = v.videoWidth; c.height = v.videoHeight;
        c.getContext('2d').drawImage(v, 0, 0);
        c.toBlob(b => b ? done(ok, b) : done(no, new Error('empty')), 'image/jpeg', 0.92);
      } catch (e) { done(no, e); }
    }, {once: true});
    v.addEventListener('error', () => done(no, new Error('load')), {once: true});
    v.src = url; v.load();
  });
}
function useStart(blob, after) {
  if (cs.start) URL.revokeObjectURL(cs.start.url);
  cs.start = {blob, url: URL.createObjectURL(blob)}; cs.after = after || '';
  cs.tool = 'video'; $('cFile').value = ''; $('cIdea').value = ''; cs.okWarn = false;
  if (location.hash !== '#create') location.hash = '#create'; else crender();
  scrollTo(0, 0); setTimeout(() => $('cIdea').focus(), 300);
}
async function bringToLife(id) {
  const j = S.jobs.find(x => x.id === id); if (!j) return;
  try { const r = await fetch(j.url); if (!r.ok) throw 0; useStart(await r.blob()); toast('Picture added. Now describe what should move.'); }
  catch (e) { toast('Could not load that picture. Please try again.', 1); }
}
async function continueScene(id) {
  const j = S.jobs.find(x => x.id === id); if (!j) return;
  toast('Getting the last moment of your video…');
  try { useStart(await lastFrame(j.url), id); toast('Ready. Describe what happens next.'); }
  catch (e) { toast('Could not read the end of that video on this device. Please try again.', 1); }
}
async function vfix(id, how) {
  const j = S.jobs.find(x => x.id === id); if (!j) return;
  const body = {id, do: how};
  if (how === 'sharpen') { if (!confirm(`Sharpen this video (1080p)? It costs ${money(vfixPrice('sharpen', j.secs))}.`)) return; }
  else if (how === 'tall' || how === 'tallcrop') { if (!confirm(`${how === 'tall' ? 'Create a tall version, with AI filling in the top and bottom' : 'Create a tall version with a smart crop that follows the speaker'}? It costs ${money(vfixPrice(how, j.secs))}.`)) return; }
  else {
    const p = $('nv-' + id); body.prompt = p.querySelector('textarea').value.trim(); body.voice = p.querySelector('select').value; body.do = p.querySelector('.nvm').value;
    if (body.prompt.length < 10) return toast('Please type what they should say (a full sentence).', 1);
  }
  const r = await api('vfix', body);
  if (!r.ok) { toast(r.error, 1); if (r.topup) setTimeout(() => location.hash = '#pricing', 1200); return; }
  S.credits = r.credits; S.jobs.unshift(r.job); crender(); watch(r.job.id);
  if (how === 'voice') delete nvOpen[id];
  toast(how === 'sharpen' ? 'Sharpening it. It takes a few minutes.' : how === 'tall' || how === 'tallcrop' ? 'Creating the tall version. It takes a few minutes.' : 'Creating the new voice and moving the lips. It takes a few minutes.');
}
async function joinScene(id) {
  if (!confirm('Join all the clips of this scene into one video? It costs 5 credits.')) return;
  const r = await api('join', {id});
  if (!r.ok) { toast(r.error, 1); if (r.topup) setTimeout(() => location.hash = '#pricing', 1200); return; }
  S.credits = r.credits; S.jobs.unshift(r.job); crender(); watch(r.job.id);
  toast('Joining your scene. It takes about a minute.');
}
async function manage(id, how) {
  const j = S.jobs.find(x => x.id === id); if (!j) return;
  if (how === 'delete' && !confirm('Delete this for good? It cannot be brought back. Download it first if you want to keep it.')) return;
  const r = await api('manage', {id, do: how});
  if (!r.ok) return toast(r.error, 1);
  if (how === 'delete') S.jobs = S.jobs.filter(x => x.id !== id); else j.archived = how === 'archive';
  renderMine();
  toast(how === 'delete' ? 'Deleted.' : how === 'archive' ? 'Archived. Find it under "Archived".' : 'Back in your creations.');
}
/* The Select bar's labels. Ticking a box only changes that box and these labels, so the list never jumps. */
function pickLabels(total) {
  if (!picking) return;
  if (total === undefined) total = S.jobs.filter(j => !!j.archived === showArch && j.status !== 'running').length;
  $('pickAll').textContent = picked.size === total ? 'Unselect all' : `Select all (${total})`;
  $('pickDel').textContent = `Delete (${picked.size})`; $('pickDel').disabled = !picked.size;
  $('pickArch').textContent = `${showArch ? 'Unarchive' : 'Archive'} (${picked.size})`; $('pickArch').disabled = !picked.size;
}
function pickOne(btn) {
  const id = btn.dataset.pick, on = !picked.has(id);
  on ? picked.add(id) : picked.delete(id);
  btn.setAttribute('aria-pressed', on); btn.textContent = on ? '✓' : '';
  btn.closest('figure').classList.toggle('picked', on);
  pickLabels();
}
/* Characters named in the idea are picked by themselves (up to 3), so "Emma and Bailey at the beach" uses the saved Emma and Bailey. */
function autoChars() {
  const text = cs.sb ? cs.shots.map(x => x.p).join(' ') : $('cIdea').value;
  let changed = false;
  for (const c of S.chars || []) {
    if (cs.chars.size >= maxChars() || cs.chars.has(c.id) || !c.name) continue;
    if (new RegExp('\\b' + c.name.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '\\b', 'i').test(text)) { cs.chars.add(c.id); changed = true; }
  }
  return changed;
}
function maxChars() { const tool = S.catalog.tools[cs.tool]; const m = tool ? cModelNow(tool) : null; return (m && m.maxchars) || 3; }
let addKind = 'char';
const VKIND = {product: 'product', logo: 'logo', prop: 'place/thing'};
const VASK = {char: 'Name this character (for example: Mia, Grandpa, Woman in red):', product: 'Name this product (for example: Lavender candle, Blue sneaker):',
  logo: 'Name this logo (for example: Shop logo):', prop: 'Name this place or thing (for example: Grandma\'s house, the school bus, the magic book):'};
/* Brand Vault: the brand name and up to 4 colors, used by the Ad Pack. Shown in the same panel as a character's voice. */
function openBrand() {
  const box = $('chVoice');
  if (voiceFor === 'brand' && !box.hidden) { box.hidden = true; voiceFor = ''; return; }
  voiceFor = 'brand';
  const b = S.brand || {name: '', colors: []}, cols = [...b.colors, '', '', '', ''].slice(0, 4);
  box.innerHTML = `<b>Your brand</b><p class="bkn" style="margin:0">Your Ad Pack uses these for the headline and accents. Leave a color empty to skip it.</p>
    <label>Business or brand name<input id="brName" maxlength="60" style="width:100%;display:block" value="${esc(b.name)}"></label>
    <div class="row">${cols.map((c, i) => `<label style="display:flex;align-items:center;gap:6px"><input type="checkbox" data-bron="${i}" ${c ? 'checked' : ''} style="width:auto"><input type="color" data-brc="${i}" value="${c || '#7c5cff'}" style="width:44px;height:32px;padding:0;border:0"></label>`).join('')}</div>
    <div class="acts"><button type="button" id="brSave">Save my brand</button></div>`;
  box.hidden = false;
  $('brSave').onclick = async () => {
    const colors = [...box.querySelectorAll('[data-brc]')].filter(x => box.querySelector(`[data-bron="${x.dataset.brc}"]`).checked).map(x => x.value).join(',');
    const r = await api('brand_set', {name: $('brName').value, colors});
    if (!r.ok) return toast(r.error || 'Could not save.', 1);
    S.brand = r.brand; voiceFor = ''; box.hidden = true; crender(); toast('Your brand is saved.');
  };
}
async function saveChar(jobId, file, kind = 'char') {
  const name = (prompt(VASK[kind] || VASK.char) || '').trim();
  if (!name) return;
  const f = form({name, kind}); if (jobId) f.append('job', jobId); else { f.append('photo', file); f.append('consent', '1'); }
  const r = await api('char_add', f, true);
  if (!r.ok) return toast(r.error, 1);
  S.chars = r.chars;
  const added = r.chars.find(c => c.name === name); if (added && cs.chars.size < maxChars()) cs.chars.add(added.id);
  crender();
  toast(`${name} is in your Brand Vault. Write "${name}" in your idea and ${kind === 'char' ? 'they' : 'it'}'ll be in it.`);
}
/* A character's voice: an uploaded recording or one of the person's voiceovers (the server keeps the first 6 s of talking). */
let voiceFor = '';
function openVoice(id) {
  const c = (S.chars || []).find(x => x.id === id), box = $('chVoice');
  if (!c || (voiceFor === id && !box.hidden)) { box.hidden = true; voiceFor = ''; return; }
  voiceFor = id;
  const auds = S.jobs.filter(j => j.kind === 'audio' && j.status === 'done' && !j.archived);
  box.innerHTML = `<b>${esc(c.name)}'s voice</b>
    ${c.voice ? `<p class="bkn" style="margin:0">Their voice now:</p><audio controls preload="none" src="${c.voice}" style="width:100%"></audio>` : '<p class="bkn" style="margin:0">In talking scenes (Seedance) they will always speak in this voice.</p>'}
    <div class="acts"><button type="button" id="vUp">${c.voice ? 'Replace with a recording' : 'Upload a recording'}</button>${c.voice ? '<button type="button" id="vDel">Remove the voice</button>' : ''}</div>
    ${auds.length ? `<label>Or use one of your voiceovers<select id="vJob" style="width:100%;display:block"><option value="">Pick one…</option>${auds.map(j => `<option value="${j.id}">${esc((j.prompt || '').slice(0, 50))}</option>`).join('')}</select></label>` : ''}
    <label>Who talks in it <span class="bkn">(only if the picture shows more than one, like "Emma")</span><input id="vSpk" maxlength="30" style="width:100%;display:block" value="${esc(c.speaker || '')}"></label>
    <p class="bkn" style="margin:0">Best: 3 to 6 seconds of just them talking clearly, with no music.</p>`;
  box.hidden = false;
  $('vUp').onclick = () => $('chVoiceFile').click();
  if ($('vDel')) $('vDel').onclick = () => saveVoice(null, '', true);
  if ($('vJob')) $('vJob').onchange = e => e.target.value && saveVoice(null, e.target.value);
}
async function saveVoice(file, job, remove) {
  const c = (S.chars || []).find(x => x.id === voiceFor); if (!c) return;
  if (remove ? !confirm(`Remove ${c.name}'s voice? The recording stays on file.`) : c.voice && !confirm(`Replace ${c.name}'s voice? Their videos from now on will use the new one.`)) { if ($('vJob')) $('vJob').value = ''; return; }
  const f = form({id: c.id, speaker: $('vSpk').value, remove: remove ? 1 : '', job: job || ''}); if (file) { f.append('voice', file); f.append('consent', '1'); }
  toast('Saving the voice…');
  const r = await api('char_voice', f, true);
  if (!r.ok) return toast(r.error, 1);
  S.chars = r.chars; voiceFor = ''; $('chVoice').hidden = true; crender();
  toast(remove ? `${c.name} has no voice now.` : `${c.name}'s voice is saved. Tap 🔊 to hear it.`);
}
/* "★ Brand Vault" in the top bar (Joseph, 2026-12-25: "Is there not supposed to be a button ... to access the users vault"):
   opens the studio on a tool that shows the vault (Image unless the current tool already does) and brings the vault into view. */
function openVault() {
  if (location.hash !== '#create' || $('charBox').hidden) cs.tool = (cs.tool === 'video' && !$('charBox').hidden) ? 'video' : 'image';
  if (location.hash !== '#create') location.hash = '#create'; else crender();
  setTimeout(() => { const b = $('charBox'); if (b.hidden) return;
    b.scrollIntoView({behavior: 'smooth', block: 'center'}); b.classList.add('flash'); setTimeout(() => b.classList.remove('flash'), 2600); }, 400);
}
async function delChar(id) {
  const c = (S.chars || []).find(x => x.id === id);
  if (!c || !confirm(`Delete ${c.name} from your Brand Vault? Existing creations are not changed.`)) return;
  const r = await api('char_del', {id});
  if (!r.ok) return toast(r.error, 1);
  S.chars = r.chars; cs.chars.delete(id); crender();
}
async function manageMany(how) {
  const ids = [...picked]; if (!ids.length) return;
  if (how === 'delete' && !confirm(`Delete ${ids.length} creation${ids.length > 1 ? 's' : ''} for good? They cannot be brought back. Download anything you want to keep first.`)) return;
  const r = await api('manage', {ids, do: how});
  if (!r.ok) return toast(r.error, 1);
  const done = new Set(r.done);
  if (how === 'delete') S.jobs = S.jobs.filter(x => !done.has(x.id)); else for (const j of S.jobs) if (done.has(j.id)) j.archived = how === 'archive';
  picked.clear(); picking = false; renderMine();
  toast(`${how === 'delete' ? 'Deleted' : how === 'archive' ? 'Archived' : 'Brought back'}: ${done.size}.`);
}
const cFree = () => !S.signedIn && S.freeLeft && cs.tool === 'image';
async function cCreate() {
  if (cFree()) {
    if ($('cIdea').value.trim().length < 3) return toast('Type a few words about the picture you want.', 1);
    cs.busy = true; crender();
    const r = await api('free', {prompt: $('cIdea').value + lookText(cs.tool), style: cs.style, shape: cs.shape, human: human.cHumanTok || ''});
    cs.busy = false;
    if (!r.ok) { if (r.signin) { S.freeLeft = 0; openSignIn(); } else toast(r.error, 1); crender(); if (window.turnstile && human.cHuman !== undefined) window.turnstile.reset(human.cHuman); return; }
    S.freeLeft = 0; S.jobs.unshift(r.job); crender(); watch(r.job.id);
    toast('Creating your free picture. It shows up below in about 10 seconds.');
    return;
  }
  if (!S.signedIn) return openSignIn(() => cCreate());
  const tool = S.catalog.tools[cs.tool], file = cs.tool === 'video' && cs.start ? cs.start.blob : $('cFile').files[0];
  if (tool.photo === 'required' && !file) return toast('Please add the photo you want to change.', 1);
  if (cs.needPhoto && !file) return toast(`This template needs ${cs.needPhoto}. Tap Add a photo first.`, 1);
  const m = cModelNow(tool), secs = cSecs(m);
  if (m.chars && autoChars()) { crender(); toast('Your characters named in the idea are added. Check the price, then tap Create.'); return; }
  const sb = cs.tool === 'video' && isKling(m) && cs.sb, shots = sb ? cs.shots.filter(x => x.p.trim()) : [];
  if (sb) {
    if (shots.length < 2) return toast('Describe at least 2 shots for a storyboard.', 1);
    if (sbTotal() > 15) return toast('A storyboard can be 15 seconds at most. Shorten a shot.', 1);
  }
  if (cs.tool === 'video' && !cs.okWarn) {
    const parts = sb ? shots.map(x => [x.p, x.s]) : [[$('cIdea').value, secs]];
    for (const [t, sec] of parts) {
      const n = countActs(t), ok = Math.ceil(sec / 5) + 1;
      if (n > ok) { $('cWarnS').textContent = sec; $('cWarnN').textContent = n; $('cWarn').hidden = false; $('cWarn').scrollIntoView({block: 'center'}); return; }
    }
  }
  $('cWarn').hidden = true; cs.okWarn = false;
  cs.busy = true; crender();
  const f = form({tool: cs.tool, model: m.id, prompt: (sb ? shots.map(x => x.p).join(' → ') : $('cIdea').value) + lookText(cs.tool), style: cs.style, shape: cs.shape, secs,
    after: cs.tool === 'video' ? cs.after : '', shots: sb ? JSON.stringify(shots) : '', chars: m.chars ? [...cs.chars].join(',') : '', voice: cs.voice, speed: cs.speed, extend: useExt(m) ? 1 : '', check: useChk(m) ? 1 : ''});
  if (file && tool.photo !== 'no') { f.append('photo', file, 'start.jpg'); f.append('consent', '1'); }   // asked when the photo was added
  if (cs.tool === 'video' && m.endpic && $('cEndFile').files[0]) f.append('endphoto', $('cEndFile').files[0], 'end.jpg');
  const r = await api('create', f, true);
  cs.busy = false;
  if (!r.ok) { crender(); toast(r.error, 1); if (r.topup) setTimeout(() => location.hash = '#pricing', 1200); return; }
  S.credits = r.credits; S.jobs.unshift(r.job);
  if (cs.start) { URL.revokeObjectURL(cs.start.url); cs.start = null; cs.after = ''; }
  $('cEndFile').value = '';
  crender(); watch(r.job.id);
}
/* Keep checking a running creation until it is done or failed. */
const watching = new Set();
function watch(id, cb) {
  if (watching.has(id)) return; watching.add(id);
  const tick = async () => {
    const r = await api('job&id=' + encodeURIComponent(id));
    if (r.ok) {
      const i = S.jobs.findIndex(j => j.id === id); if (i >= 0) S.jobs[i] = r.job;
      if (S.signedIn) S.credits = r.credits;
      if (cb) cb(r.job);
      crender();
      if (r.job.status === 'done' && window.installTip) setTimeout(window.installTip, 3000);
      if (r.job.status === 'running') return setTimeout(tick, r.job.kind === 'video' || r.job.kind === 'book' ? 5000 : 2500);
      if (r.job.status === 'review') toast(r.job.pic ? 'Your opening picture is ready. Check it under Your creations before the video is created.' : 'Your story is ready to read. Check it under Your creations, then tap Create the pictures.');
      if (r.job.status === 'failed' && r.job.tool !== 'upload') toast('That one didn\'t work. ' + (r.job.cost ? 'Your credits are back.' : ''), 1);
    } else return setTimeout(tick, 8000);
    watching.delete(id);
  };
  setTimeout(tick, 2000);
}

/* ---------- clicks ---------- */
document.addEventListener('click', e => {
  const t = e.target.closest('button,a'); if (!t) return;
  const d = t.dataset;
  if (d.pack) topUp(d.pack);
  else if (d.pass) passBuy(d.pass);
  else if (d.k) { st.kind = d.k; renderTry(); }
  else if (d.s) { st.style = d.s; renderTry(); }
  else if (d.vadd) { if (!S.signedIn) return openSignIn(); addKind = d.vadd; $('charFile').click(); }
  else if (d.adfix) adFix(d.adfix);
  else if (d.issue) issuePanel(t);
  else if (d.picredo) picRedoGo(d.picredo);
  else if (d.why) issueGo(t.closest('.fixp').dataset.id, d.why);
  else if (d.cheap) { cs.mode = 'pro'; cs.model = d.cheap; crender(); }
  else if (d.t === 'drama' && !(S.beta && S.beta.drama)) { location.href = 'mini-dramas.html'; }   // coming soon: the Mini Dramas page (the private build opens the tool)
  else if (d.t) { cs.tool = d.t; cs.needPhoto = ''; crender(); if (t.closest('#mine')) $('create').scrollIntoView({behavior: 'smooth', block: 'start'}); }
  else if (d.tpl) useTpl(d.tpl, t.closest('.tpl'));
  else if (d.goal) useGoal(d.goal);
  else if (d.kitopen) { if (kitOpen.has(d.kitopen)) kitOpen.delete(d.kitopen); else kitOpen.add(d.kitopen); renderMine(); }
  else if (d.kitsend) kitSend(d.kitsend);
  else if (d.like) useLike(+d.like);
  else if (d.cs) { cs.style = d.cs; crender(); }
  else if (d.look) { look = look === d.look ? '' : d.look; renderTry(); crender(); }
  else if (d.sh) { cs.shape = d.sh; crender(); }
  else if (d.kd) { cs.model = d.kd; crender(); }
  else if (d.spd) { cs.speed = d.spd; crender(); }
  else if (d.len) { cs.secs = +d.len; $('cWarn').hidden = true; crender(); }
  else if (d.life) bringToLife(d.life);
  else if (d.next) continueScene(d.next);
  else if (d.join) joinScene(d.join);
  else if (d.sharp) vfix(d.sharp, 'sharpen');
  else if (d.tall) { const b = $('tall-' + d.tall); if (b) b.hidden = !b.hidden; }
  else if (d.tallgo) vfix(d.tallgo, d.how);
  else if (d.nv) { const p = $('nv-' + d.nv); p.hidden = !p.hidden; if (p.hidden) delete nvOpen[d.nv]; else { nvOpen[d.nv] = nvOpen[d.nv] || {text: '', voice: p.querySelector('select').value}; p.querySelector('textarea').focus(); } }
  else if (d.nvgo) vfix(d.nvgo, 'voice');
  else if (d.arch) manage(d.arch, S.jobs.find(x => x.id === d.arch)?.archived ? 'unarchive' : 'archive');
  else if (d.del) manage(d.del, 'delete');
  else if (d.pick) pickOne(t);
  else if (d.savech) { const k = (prompt('Save this picture to your Brand Vault as:\n1 = character\n2 = product\n3 = logo\n4 = place or thing', '1') || '').trim(); if (k) saveChar(d.savech, null, ['char', 'product', 'logo', 'prop'][(+k || 1) - 1] || 'char'); }
  else if (d.chdel) { e.stopPropagation(); delChar(d.chdel); }
  else if (d.sb !== undefined) { cs.sb = d.sb === '1'; $('cWarn').hidden = true; crender(); }
  else switch (t.id) {
    case 'go': case 'again': tryCreate(); break;
    case 'tovid': cs.tool = 'video'; $('cIdea').value = $('prompt').value; location.hash = '#create'; break;
    case 'surprise': $('prompt').value = ideas[st.idea++ % ideas.length]; break;
    case 'help': { const p = $('prompt'); if (!p.value.includes('golden hour')) p.value = p.value.trim() + ', golden hour light, rich detail, sharp focus'; break; }
    case 'photo': cs.tool = st.kind; $('cIdea').value = $('prompt').value; location.hash = '#create'; break;
    case 'adWrite': aiWrite('adWrite', 'adAbout', 'about', { name: $('adName').value.trim() }); break;
    case 'kfSloganW': { const v = k => (document.querySelector(`[data-kf="${k}"]`) || {}).value || ''; aiWrite('kfSloganW', 'kfSlogan', 'slogan', { name: v('business').trim(), extra: (v('title') ? 'Title: ' + v('title') : '') }); break; }
    case 'bkWrite': aiWrite('bkWrite', 'bkAbout', 'book', { name: $('bkTitle').value.trim(), extra: 'Kind of book: ' + bk.kind + ($('bkGenre') && !$('bkNov').hidden ? ', genre: ' + $('bkGenre').value : '') }); break;
    case 'bkBlurbW': aiWrite('bkBlurbW', 'bkBlurb', 'blurb', { name: $('bkTitle').value.trim(), extra: 'Kind of book: ' + bk.kind + '. About: ' + $('bkAbout').value.trim() }); break;
    case 'cHelp': aiWrite('cHelp', 'cIdea', cWriteKind(), {}, cLocalHelp); break;
    case 'cSong': aiWrite('cSong', 'cIdea', 'song', { extra: 'Song length: ' + cSecs(cModelNow(S.catalog.tools[cs.tool])) + ' seconds' }, openSignIn); break;
    case 'cPhoto': $('cFile').click(); break;
    case 'cEnd': if ($('cEndFile').files[0]) { $('cEndFile').value = ''; crender(); } else $('cEndFile').click(); break;
    case 'cGo': cCreate(); break;
    case 'mineMore': mineShow += 24; if (S.jobsMore && mineShow > S.jobs.length - 24) loadOlder(); else renderMine(); break;
    case 'archTog': showArch = !showArch; picked.clear(); picking = false; renderMine(); break;
    case 'pickTog': picking = !picking; picked.clear(); hdh(); renderMine(); break;
    case 'pickAll': { const can = S.jobs.filter(j => !!j.archived === showArch && j.status !== 'running'), all = picked.size !== can.length;
      picked.clear(); if (all) for (const j of can) picked.add(j.id);
      for (const b of document.querySelectorAll('#mine [data-pick]')) { const on = picked.has(b.dataset.pick); b.setAttribute('aria-pressed', on); b.textContent = on ? '✓' : ''; b.closest('figure').classList.toggle('picked', on); }
      pickLabels(can.length); break; }
    case 'pickDel': manageMany('delete'); break;
    case 'vaultGo': openVault(); break;
    case 'charAdd': addKind = 'char'; $('charFile').click(); break;
    case 'propAdd': addKind = 'prop'; $('charFile').click(); break;
    case 'prodAdd': addKind = 'product'; $('charFile').click(); break;
    case 'logoAdd': addKind = 'logo'; $('charFile').click(); break;
    case 'brandEd': openBrand(); break;
    case 'pickDone': picking = false; picked.clear(); renderMine(); break;
    case 'pickArch': manageMany(showArch ? 'unarchive' : 'archive'); break;
    case 'cWarnGo': cs.okWarn = true; cCreate(); break;
    case 'cWarnEdit': $('cWarn').hidden = true; $('cIdea').focus(); break;
    case 'cUnstart': if (cs.start) URL.revokeObjectURL(cs.start.url); cs.start = null; cs.after = ''; crender(); break;
    case 'mSimple': case 'mPro': cs.mode = t.id === 'mPro' ? 'pro' : 'simple'; crender(); break;
    case 'siSend': sendCode(); break;
    case 'siVerify': verify(); break;
    case 'siBack': $('siStep1').hidden = false; $('siStep2').hidden = true; break;
    case 'siClose': $('signin').close(); break;
    case 'signin1': case 'signin2': openSignIn(); break;
    case 'aiApps': case 'mcpTab': openApps(); break;
    case 'helpTab': location.href = 'help.html'; break;
    case 'moreTog': cs.more = !cs.more; crender(); break;
    case 'signin3': openSignIn(); break;
    case 'passMg': passManage(); break;
    case 'refOpen': case 'refOpen2': openShare(); break;
    case 'shClose': $('shareDlg').close(); break;
    case 'shCopy': { const l = $('shLink').value; (navigator.clipboard ? navigator.clipboard.writeText(l) : Promise.reject()).then(() => { $('shCopy').textContent = 'Copied ✓'; }, () => { $('shLink').select(); document.execCommand('copy'); $('shCopy').textContent = 'Copied ✓'; }); break; }
    case 'shSend': navigator.share({title: 'Spark Studios', text: 'Create AI pictures, videos and books with Spark Studios. Join with my link and get $1 in extra credits:', url: $('shLink').value}).catch(() => {}); break;
    case 'signout': api('logout', {}).then(() => { location.hash = '#top'; load(); }); break;
    case 'delacct': {
      const left = S.credits ? `\n\nYour ${S.credits.toLocaleString()} credits will be lost. Credits can't be refunded.` : '';
      const t = prompt('Delete your account? This removes your email, all your creations and saved characters for good. It can\'t be undone.' + left + '\n\nType DELETE to confirm.');
      if (t === null) break;
      if (t.trim().toUpperCase() !== 'DELETE') { toast('Not deleted. Type DELETE to confirm.', 1); break; }
      api('delete_account', {confirm: 'DELETE'}).then(r => { if (r.ok) { toast('Your account was deleted.'); location.hash = '#top'; load(); } else toast(r.error || 'Please try again.', 1); });
      break; }
  }
});
$('cModel').addEventListener('change', e => { cs.model = e.target.value; crender(); });
let voiceAud = null;
/* Voice list: the person's own characters with a saved voice first ("c:<id>"), then the stock voices. */
const myVoices = () => (S.chars || []).filter(c => c.voice);
const voiceKey = () => myVoices().map(c => c.id).join(',') + '|' + (S.catalog?.voices || []).length;
function voiceOptions(sel) {
  const o = (id, n) => `<option value="${id}"${sel === id ? ' selected' : ''}>${esc(n)}</option>`;
  const mine = myVoices().map(c => o('c:' + c.id, c.name + ' (their own voice)')).join('');
  const stock = (S.catalog?.voices || []).map(([id, n]) => o(id, n)).join('');
  return mine ? `<optgroup label="Your characters">${mine}</optgroup><optgroup label="Voices">${stock}</optgroup>` : stock;
}
const voiceSample = id => id.startsWith('c:') ? ((S.chars || []).find(c => 'c:' + c.id === id)?.voice || '') : 'img/voices/' + encodeURIComponent(id) + '.mp3';
/* "Use my own voice" (Talking avatar, Voiceover): saves a voice-only entry in the Brand Vault (photo: the face photo if one
   is added, else a simple microphone picture), puts the recording on it, and picks it in the Voice list. */
$('ownVoice').addEventListener('click', () => { if (!S.signedIn) return openSignIn(); $('ownVoiceFile').click(); });
$('ownVoiceFile').addEventListener('change', async e => {
  const rec = e.target.files[0]; e.target.value = ''; if (!rec) return;
  if (rec.size > 15 * 1048576) return toast('That recording is too big. Please use one under 15 MB.', 1);
  if (!confirm('Is this your own voice, or did the speaker agree to have their voice copied?')) return;
  const name = (prompt('Whose voice is this? (for example: My voice, or Grandpa Joe)', 'My voice') || '').trim(); if (!name) return;
  let photo = $('cFile').files[0];
  if (!photo) {   // no face photo yet: a plain microphone picture stands in for the vault tile
    const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d');
    g.fillStyle = '#ede9fe'; g.fillRect(0, 0, 512, 512); g.font = '260px serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('🎤', 256, 270);
    photo = await new Promise(r => c.toBlob(b => r(new File([b], 'voice.png', {type: 'image/png'})), 'image/png'));
  }
  toast('Saving your voice…');
  const f = form({name, kind: 'char'}); f.append('photo', photo); f.append('consent', '1');
  const r = await api('char_add', f, true); if (!r.ok) return toast(r.error, 1);
  const c = r.chars.filter(x => x.name === name).pop(); if (!c) return toast('Could not save it. Please try again.', 1);
  const v = form({id: c.id, speaker: '', remove: '', job: ''}); v.append('voice', rec); v.append('consent', '1');
  const r2 = await api('char_voice', v, true); if (!r2.ok) return toast(r2.error, 1);
  S.chars = r2.chars; cs.voice = 'c:' + c.id; crender();
  toast(`${name} is saved. It's picked in the Voice list now, and it's there next time too.`);
});
$('cVoice').addEventListener('change', e => { cs.voice = e.target.value; if (voiceAud) { voiceAud.pause(); voiceAud = null; $('voicePlay').textContent = '▶ Hear this voice'; } });
$('voicePlay').addEventListener('click', () => {
  if (voiceAud) { voiceAud.pause(); voiceAud = null; $('voicePlay').textContent = '▶ Hear this voice'; return; }
  voiceAud = new Audio(voiceSample(cs.voice));
  voiceAud.onended = () => { voiceAud = null; $('voicePlay').textContent = '▶ Hear this voice'; };
  voiceAud.play().catch(() => {}); $('voicePlay').textContent = '■ Stop';
});
$('cExt').addEventListener('change', () => crender());
$('cChk').addEventListener('change', () => crender());
$('chVoiceFile').addEventListener('change', e => { const f = e.target.files[0]; e.target.value = ''; if (f) saveVoice(f, ''); });
$('cEndFile').addEventListener('change', () => { if ($('cEndFile').files[0] && !$('cFile').files[0] && !cs.start && !cs.chars.size) toast('Add a starting photo too: the video goes from it to the end picture.'); crender(); });
$('cFile').addEventListener('change', () => { const f = $('cFile').files[0];
  if (f && (f.size > 8 * 1048576 || (f.type && !/^image\/(jpeg|png|webp)$/.test(f.type)))) { toast(f.size > 8 * 1048576 ? 'That photo is too big. Please use one under 8 MB.' : 'Please use a JPG, PNG or WebP photo.', 1); $('cFile').value = ''; }
  if (cs.start) { URL.revokeObjectURL(cs.start.url); cs.start = null; cs.after = ''; } crender(); });
const charsLive = () => { const t = S.catalog.tools[cs.tool]; if (t && t.models.some(x => x.chars) && autoChars()) crender(); };
$('mine').addEventListener('input', e => { const t = e.target.closest('[data-bkrev]'); if (t) (bkEdits[t.dataset.bkrev] ||= {})[t.dataset.i] = t.value; const p = e.target.closest('[data-picfix]'); if (p) picEdits[p.dataset.picfix] = p.value; });
$('mine').addEventListener('click', e => {
  const vw = e.target.closest('[data-view]'); if (vw) { e.preventDefault(); return viewPic(vw.dataset.view, vw.querySelector('img')?.alt || ''); }
  const fb = e.target.closest('[data-fix]'); if (fb) return fixPanel(fb);
  const fx = e.target.closest('[data-fx]'); if (fx) return useFix(fx.closest('.fixp').dataset.id, fx.dataset.fx);
  const pb = e.target.closest('[data-picgo],[data-picagain],[data-piccancel]');
  if (pb) return picReview(pb.dataset.picgo || pb.dataset.picagain || pb.dataset.piccancel, pb.dataset.picgo ? 'go' : pb.dataset.picagain ? 'again' : 'cancel');
  const b = e.target.closest('[data-bkgo],[data-bkredo],[data-bkcancel]'); if (!b) return;
  bookReview(b.dataset.bkgo || b.dataset.bkredo || b.dataset.bkcancel, b.dataset.bkgo ? 'go' : b.dataset.bkredo ? 'redo' : 'cancel');
});
$('mine').addEventListener('input', e => { const p = e.target.closest('.nvp'); if (!p) return; const id = p.id.slice(3);
  nvOpen[id] = {text: p.querySelector('textarea').value, voice: p.querySelector('select').value, model: p.querySelector('.nvm').value}; });
$('mine').addEventListener('change', e => { const p = e.target.closest('.nvp'); if (p) nvOpen[p.id.slice(3)] = {text: p.querySelector('textarea').value, voice: p.querySelector('select').value, model: p.querySelector('.nvm').value}; });
$('cIdea').addEventListener('input', () => { $('cWarn').hidden = true; charsLive(); });
$('charFile').addEventListener('change', e => { const f = e.target.files[0]; e.target.value = ''; if (f) saveChar('', f, addKind); });
$('sbShots').addEventListener('input', e => {
  const t = e.target;
  if (t.dataset.shot !== undefined) cs.shots[+t.dataset.shot].p = t.value;
  $('cWarn').hidden = true; renderShots(); crenderPrice(); charsLive();
});
$('sbShots').addEventListener('change', e => { const t = e.target; if (t.dataset.shots !== undefined) { cs.shots[+t.dataset.shots].s = +t.value; renderShots(); crenderPrice(); } });
function crenderPrice() { const tool = S.catalog.tools[cs.tool]; if (tool && !cs.busy && S.signedIn) $('cGo').textContent = `Create · ${money(cPrice(cModelNow(tool)))}`; }
/* Character chips: tap to include in the video (up to 3, or 6 with Seedance). */
$('cChars').addEventListener('click', e => {
  const vb = e.target.closest('[data-chvoice]'); if (vb) return openVoice(vb.dataset.chvoice);
  const c = e.target.closest('[data-ch]'); if (!c || e.target.closest('[data-chdel]')) return;
  const id = c.dataset.ch;
  const mx = maxChars();
  if (cs.chars.has(id)) cs.chars.delete(id); else if (cs.chars.size >= mx) return toast(mx > 3 ? `Up to ${mx} characters, places and things in one video.` : 'Up to 3 with this model. Seedance (talking scenes) takes up to 6.', 1); else cs.chars.add(id);
  crender();
});
$('siEmail').addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); sendCode(); } });
$('siCode').addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); verify(); } });

/* Day / night switch: remembered on this device; otherwise follows the iPad's own setting. */
const isDark = () => { const t = document.documentElement.getAttribute('data-theme'); return t ? t === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches; };
function themeLabel() { for (const b of document.querySelectorAll('[data-theme-toggle]')) b.textContent = isDark() ? '☀ Day' : '☾ Night'; }
$('epBox').addEventListener('click', e => {
  const c = e.target.closest('[data-epc]');
  if (c) { const id = c.dataset.epc, i = ep.clips.indexOf(id); if (i >= 0) ep.clips.splice(i, 1); else if (ep.clips.length < 40) ep.clips.push(id); else toast('Up to 40 clips.', 1); renderEpisode(); return; }
  if (e.target.closest('#epGo')) episodeGo();
  if (e.target.closest('#epOlder')) loadOlder();
  if (e.target.closest('#epUp')) { if (!S.signedIn) return openSignIn(); if (!upBusy) $('epUpFile').click(); }
});
$('epBox').addEventListener('change', e => { if (e.target.id === 'epUpFile') { const f = e.target.files[0]; e.target.value = ''; if (f) uploadOwn(f); } });
/* The person's own video or song (episode.php "Your own uploads"): sent in pieces, then converted on our server. Free. */
let upBusy = false;
async function uploadOwn(f) {
  const bar = $('epUpBar'), mb = n => (n / 1048576).toFixed(n < 10485760 ? 1 : 0) + ' MB';
  if (f.size > 500 * 1048576) return toast('That file is bigger than 500 MB. Please trim it or save it smaller first.', 1);
  if (!/\.(mp4|mov|m4v|webm|mkv|3gp|mp3|m4a|wav|aac|ogg|oga|flac)$/i.test(f.name)) return toast('Please pick a video (MP4, MOV, WebM) or a song or voiceover (MP3, M4A, WAV).', 1);
  if (!confirm(`Upload "${f.name}" (${mb(f.size)})?\n\nI own this file, or I have the right to use it, and anyone in it agreed.`)) return;
  upBusy = true; bar.hidden = false; bar.textContent = 'Starting the upload…';
  const done = msg => { upBusy = false; bar.textContent = msg || ''; bar.hidden = !msg; };
  const st = await api('up_start', {name: f.name, size: f.size, consent: 1});
  if (!st.ok) { done(); return toast(st.error, 1); }
  let n = 0, pos = 0;
  while (pos < f.size) {
    const fd = new FormData(); fd.append('id', st.id); fd.append('n', n); fd.append('part', f.slice(pos, pos + st.chunk), 'part');
    let r;
    for (let tries = 0; tries < 4; tries++) { r = await api('up_chunk', fd, true); if (r.ok) break; await new Promise(x => setTimeout(x, 1500 * (tries + 1))); }
    if (!r.ok) { done(); return toast(r.error || 'The upload stopped. Please try again.', 1); }
    n = r.next; pos = r.got;
    bar.textContent = `Uploading ${f.name}: ${Math.floor(pos * 100 / f.size)}% (${mb(pos)} of ${mb(f.size)}). Keep this page open.`;
  }
  const r = await api('up_done', {id: st.id});
  if (!r.ok) { done(); return toast(r.error, 1); }
  done('Uploaded. Getting it ready: it appears with your clips in a minute or two.');
  S.jobs.unshift(r.job); crender();
  watch(r.job.id, j => { if (j.status === 'done') { done(); toast(`${j.prompt} is ready. Tap it to add it to your episode.`); } else if (j.status === 'failed') { done(); toast(j.error || 'We could not use that file.', 1); } });
}
$('kitBox').addEventListener('click', e => { if (e.target.closest('#kfGo')) kitGo(); });
$('adBox').addEventListener('click', e => { if (e.target.closest('#adGo')) adsGo(); });
$('bookBox').addEventListener('click', e => {
  const k = e.target.closest('[data-bk]'); if (k) { bk.kind = k.dataset.bk; renderBook(); return; }
  const ch = e.target.closest('[data-bkch]');
  if (ch) { const id = ch.dataset.bkch; if (bk.chars.has(id)) bk.chars.delete(id); else if (bk.chars.size < 3) bk.chars.add(id); else toast('Up to 3 characters.', 1); renderBook(); return; }
  if (e.target.closest('#bkGo')) bookGo();
});
document.addEventListener('click', e => {
  if (!e.target.closest('[data-theme-toggle]')) return;
  const t = isDark() ? 'light' : 'dark';
  document.documentElement.setAttribute('data-theme', t);
  try { localStorage.setItem('spark-theme', t); } catch (x) {}
  themeLabel();
});
themeLabel();

function route() {
  const c = location.hash === '#create'; $('create').hidden = !c; $('home').hidden = c;
  if (c) { scrollTo(0, 0); crender(); return; }
  const el = location.hash.length > 1 && document.getElementById(location.hash.slice(1));   // e.g. Top up → #pricing, after the home page is shown again
  if (el) requestAnimationFrame(() => el.scrollIntoView());
}
addEventListener('hashchange', route);

/* Older creations: 'me' sends the newest 60; the rest come 100 at a time (Show more, the Episode builder's "older videos"). */
let olderNext = 60, olderBusy = false;
async function loadOlder() {
  if (olderBusy || !S.jobsMore) return; olderBusy = true;
  const r = await api('jobs_older&skip=' + olderNext); olderBusy = false;
  if (!r.ok) return toast(r.error || 'Could not load older creations. Please try again.', 1);
  const have = new Set(S.jobs.map(j => j.id));
  S.jobs.push(...r.jobs.filter(j => !have.has(j.id))); S.jobsMore = r.more; olderNext = r.next;
  crender();
}
/* Mini Dramas, private build: drama.js is loaded only for accounts the server allows (S.beta.drama). */
function drLoad() {
  if (window.renderDrama) return window.renderDrama();
  if (drLoad.started) return; drLoad.started = 1;
  // drama.js lives outside this closure: it gets only these helpers (S, cs and ep are read fresh each time).
  window.SparkAPI = {$, api, esc, toast, watch, saveChar, crender, load, get S() { return S; }, get cs() { return cs; }, get ep() { return ep; }};
  const s = document.createElement('script'); s.src = 'drama.js?v=3'; s.onload = () => window.renderDrama(); document.head.appendChild(s);
}
async function load() {
  const r = await api('me');
  if (r.ok) S = r;
  passButtons();
  $('hdAcct').innerHTML = S.signedIn ? `<a href="#create" style="font-weight:600">${S.credits} credits</a>` : `<button type="button" class="lnk" id="signin1">Sign in</button>`;
  $('demoNote').hidden = !S.demo;
  renderTry(); crender();
  for (const j of S.jobs) if (j.status === 'running') watch(j.id);
  goNext();
  if (S.signedIn) ownNotice();
  if (new URLSearchParams(location.search).get('signin') === 'rocket') { if (S.signedIn) location.href = 'rocket.html'; else openSignIn(() => { location.href = 'rocket.html'; }); }   // from Rocket Ads
  // Arriving from a search page (sparkstudiosai.com/<page>.html): ?goal=<id> opens the studio with that goal set up.
  const g = new URLSearchParams(location.search).get('goal');
  const bkq = new URLSearchParams(location.search).get('bk');   // book pages: ?goal=book&bk=cover|picture|novel|coloring
  if (g && GOALS.some(x => x.id === g)) { history.replaceState(null, '', location.pathname + '#create'); route(); setTimeout(() => { useGoal(g); if (g === 'book' && ['cover', 'picture', 'novel', 'coloring'].includes(bkq)) { bk.kind = bkq; renderBook(); } }, 60); }
  if (S.human && !window.turnstile && !document.getElementById('tsjs')) {
    const s = document.createElement('script'); s.id = 'tsjs'; s.async = true;
    s.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?onload=sparkTs&render=explicit';
    window.sparkTs = () => { renderTry(); if ($('signin').open) needHuman('siHuman'); }; document.head.appendChild(s);   // sign-in opened before the check loaded (Rocket Ads link)
  }
}
const q = new URLSearchParams(location.search);
if (/^[a-z0-9]{5,12}$/i.test(q.get('r') || '')) { try { localStorage.setItem('sp-r', JSON.stringify({r: q.get('r'), t: Date.now()})); } catch (x) {} }   // a friend's share link
if (q.get('paid') === '1') toast('Thank you! Your credits are in your account.');
if (q.get('paid') === 'wait') { toast('Thank you! Your credits will show in a minute.'); setTimeout(load, 15000); }
if (q.has('paid')) history.replaceState(null, '', location.pathname + location.hash);
const hdh = () => document.documentElement.style.setProperty('--hdh', (document.querySelector('#create header')?.offsetHeight || 120) + 'px');
addEventListener('resize', hdh); setTimeout(hdh, 300);
route();
// From the Top up page (topup.html): ?buy=p25 or ?buy=creator opens that payment (after sign-in if needed).
const buy = q.get('buy');
load().then(() => { if (!buy) return; history.replaceState(null, '', location.pathname + '#pricing'); route(); $('pricing') && $('pricing').scrollIntoView({block: 'start'});
  if (packs.some(x => x[0] === buy)) topUp(buy); else if (passes.some(x => x[0] === buy)) passBuy(buy); });
})();

/* Home-screen app: register the service worker, and show a one-time tip on how to install. */
(function () {
  if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(() => {});
  const standalone = window.matchMedia('(display-mode: standalone)').matches || navigator.standalone;
  let seen = false; try { seen = localStorage.getItem('installTip') === 'no'; } catch (e) {}
  if (standalone || seen) return;
  const ios = /iPad|iPhone|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  const safari = ios && !/CriOS|FxiOS|EdgiOS/.test(navigator.userAgent);
  let promptEv = null;
  function show(msg, btn) {
    if (document.getElementById('installTip')) return;
    const d = document.createElement('div'); d.id = 'installTip';
    d.style.cssText = 'position:fixed;left:12px;right:12px;bottom:calc(12px + env(safe-area-inset-bottom));z-index:60;max-width:520px;margin:0 auto;background:var(--bg);color:var(--ink);border:2px solid var(--acc);border-radius:16px;padding:12px 14px;display:flex;gap:10px;align-items:center;box-shadow:0 10px 30px rgba(15,23,42,.18);font-size:15px';
    d.innerHTML = '<img src="img/apple-touch-icon.png" alt="" width="36" height="36" style="border-radius:9px;flex:none"><div style="flex:1"><b>Get the Spark Studios app</b><br><span style="color:var(--mut)">' + msg + '</span></div>'
      + (btn ? '<button type="button" id="installGo" style="background:var(--acc);color:#fff;border:0;border-radius:10px;padding:10px 14px;font:inherit;font-weight:700;cursor:pointer">Install</button>' : '')
      + '<button type="button" id="installNo" aria-label="Close" style="background:none;border:0;color:var(--mut);font-size:22px;cursor:pointer;padding:4px 6px">×</button>';
    document.body.appendChild(d);
    const close = () => { d.remove(); try { localStorage.setItem('installTip', 'no'); } catch (e) {} };
    d.querySelector('#installNo').onclick = close;
    const go = d.querySelector('#installGo');
    if (go) go.onclick = () => { if (promptEv) { promptEv.prompt(); promptEv.userChoice.finally(close); } };
  }
  window.addEventListener('beforeinstallprompt', e => { e.preventDefault(); promptEv = e; });
  window.installTip = () => { if (safari) show('Tap the Share button <b>⬆︎</b>, then <b>Add to Home Screen</b>.', false); else if (promptEv) show('Open it from your home screen, like any app.', true); };
})();
