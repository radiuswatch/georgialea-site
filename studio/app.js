/* Spark Studio page: sign-in, balance, top-ups, the free try and the Create screen, all talking to api.php. */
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
const tools = [['Book author','Novels, kids\' picture books and coloring books. Answer a few questions and get the plan, every chapter, the cover and the pictures, in a print-ready file for Amazon KDP.','Coming soon'],['Images from words','Describe it and get photos, art, logos and characters in any style.','From 5¢'],['Videos from words or photos','Turn an idea or a still photo into a moving clip.','From 50¢'],['Edit any photo','Change the background, the outfit, the lighting or the season in plain words.','From 8¢'],['Voiceovers and music','Natural voices in many languages, plus background music for your videos.','Coming soon'],['Talking avatars','Add a face photo, type the words, and it talks with natural lip sync.','Coming soon'],['Upscale and clean up','Make pictures sharp up to 4K and remove backgrounds in one click.','Coming soon'],['Product shots and ads','Put your product in a beautiful scene, ready for your store or social post.','From 8¢'],['One-click templates','Holiday cards, home tours, kids\' movie scenes and more, with every step done for you.','Coming soon']];
const fig = (src, alt, cap, vid) => `<figure><div class="ph" style="--pic:url(${src})">${vid ? `<video src="${vid}" poster="${src}" controls playsinline preload="none"></video>` : `<img src="${src}" alt="${alt}">`}</div>${cap ? `<figcaption>${cap}</figcaption>` : ''}</figure>`;
$('toolgrid').innerHTML = tools.map(([h, p, c]) => h === 'Book author'
  ? `<div class="card tool wide book"><div class="covers">${fig('img/book-novel.jpg','Novel cover','Novel')}${fig('img/book-coloring.jpg','Coloring book cover','Coloring book')}</div><div><span class="tag">Coming soon</span><h3>${h}</h3><p>${p}</p><ul class="bprices"><li>Cover <b>$3</b></li><li>Coloring book <b>$6</b></li><li>Picture book <b>$9.50</b></li><li>Novel <b>$29.50</b></li></ul></div></div>`
  : h === 'One-click templates' ? `<div class="card tool wide slim"><div><h3>${h}</h3><p>${p}</p></div><span class="price">${c}</span></div>`
  : h === 'Talking avatars' ? `<div class="card tool wide"><div class="pair">${fig('img/avatar2-poster.jpg','','Voice: Pixie','img/avatar2.mp4')}${fig('img/avatar3-poster.jpg','','Voice: Zoe','img/avatar3.mp4')}</div><div><h3>${h}</h3><p>${p}</p><span class="price">${c}</span></div></div>`
  : `<div class="card tool"><h3>${h}</h3><p>${p}</p><span class="price">${c}</span></div>`).join('');
const why = [['1 credit = 1¢','A 50-credit video costs 50 cents. No guessing what a credit is worth.'],['$0 a month','No subscription. Top up only when you want to create.'],['Failed? Free.','If a creation fails, your credits come back automatically.'],['Simple mode','Just say what you want. We choose the model and settings for you.'],['Pro mode','Pick the model yourself when you want full control.'],['A real person to ask','Stuck? Ask a person and get help from someone who knows the tools.']];
$('whygrid').innerHTML = why.map(([h, p]) => `<div class="card why"><h3>${h}</h3><p>${p}</p></div>`).join('');
const cmp = [['Price','Monthly plan, often $10–$100+','Pay as you go from $10'],['Credits','Worth different amounts per plan, can expire','1 credit = 1¢, never expire'],['Failed jobs','Credits often lost','Refunded automatically'],['Getting started','Many settings to learn first','Simple mode picks for you'],['Help','Email or chatbot','A real person to ask']];
$('cmp').innerHTML = cmp.map(r => `<tr><td><b>${r[0]}</b></td><td>${r[1]}</td><td>${r[2]}</td></tr>`).join('');
const costs = [['Image','from 5¢'],['Photo edit','from 8¢'],['5-second video','from 50¢'],['Talking avatar','soon'],['Voiceover','soon'],['Books, cover to novel','soon']];
$('costs').innerHTML = costs.map(([a, b]) => `<li><span>${a}</span><b>${b}</b></li>`).join('');
const packs = [['p10','$10','1,000 credits','','',100,''],['p25','$25','2,500 + 125 bonus credits','Most popular','pop',105,'5% bonus'],['p50','$50','5,000 + 500 bonus credits','','',110,'10% bonus'],['p100','$100','10,000 + 1,500 bonus credits','Best value','',115,'15% bonus']];
$('packs').innerHTML = packs.map(([id, p, c, t, k, r, b]) => `<div class="card pack ${k}"><span class="tag"${t ? '' : ' style="visibility:hidden" aria-hidden="true"'}>${t || 'Top-up'}</span><div class="big">${p}</div><p class="rate"><b>${r}</b> credits per $1</p><p class="bonus${b ? '' : ' none'}">${b || 'Standard rate'}</p><p style="color:var(--mut);margin:4px 0 16px">${c}</p><button type="button" class="btn pri" data-pack="${id}" style="width:100%">Top up ${p}</button><p class="packmsg" id="pm-${id}" role="status"></p></div>`).join('');

/* ---------- messages ---------- */
function toast(text, bad) {
  const t = $('toast'); t.textContent = text; t.className = bad ? 'bad' : ''; t.hidden = false;
  clearTimeout(toast.t); toast.t = setTimeout(() => t.hidden = true, 6000);
}

/* ---------- sign-in ---------- */
let afterSignIn = null, human = {};
function needHuman(where) {
  if (!S.human || !window.turnstile || human[where] !== undefined) return;
  human[where] = window.turnstile.render('#' + where, {sitekey: S.human, callback: t => human[where + 'Tok'] = t});
}
function openSignIn(then) {
  afterSignIn = then || null;
  $('siStep1').hidden = false; $('siStep2').hidden = true; $('siErr').textContent = '';
  $('signin').showModal(); $('siEmail').focus();
  needHuman('siHuman');
}
async function sendCode() {
  const email = $('siEmail').value.trim();
  $('siSend').disabled = true;
  const r = await api('send_code', {email, human: human.siHumanTok || ''});
  $('siSend').disabled = false;
  if (!r.ok) { $('siErr').textContent = r.error; return; }
  $('siStep1').hidden = true; $('siStep2').hidden = false; $('siErr').textContent = ''; $('siTo').textContent = email; $('siCode').value = ''; $('siCode').focus();
}
async function verify() {
  const r = await api('verify', {email: $('siEmail').value.trim(), code: $('siCode').value});
  if (!r.ok) { $('siErr').textContent = r.error; return; }
  $('signin').close();
  await load();
  toast(r.gift ? `You're in! ${r.gift} free credits are in your account.` : 'You\'re signed in.');
  if (afterSignIn) { const f = afterSignIn; afterSignIn = null; f(); }
}

/* ---------- top-ups ---------- */
let opening = false;
async function topUp(pack) {
  if (!S.signedIn) return openSignIn(() => topUp(pack));
  const m = $('pm-' + pack), say = (t, bad) => { for (const x of document.querySelectorAll('.packmsg')) x.textContent = ''; m.textContent = t; m.className = 'packmsg' + (bad ? ' bad' : ''); };
  if (!S.payments) return say('Top-ups open very soon.', 1);
  if (opening) return;
  opening = true; say('Opening the secure payment page…');
  const r = await api('checkout', {pack});
  opening = false;
  if (r.ok) location.href = r.url; else say(r.error || 'Something went wrong. Please try again.', 1);
}

/* ---------- the free try (home page) ---------- */
const styles = [['photo','Photo'],['cinematic','Cinematic'],['d3','3D cartoon'],['anime','Anime'],['illus','Illustration'],['product','Product']];
const kinds = [['image','Image'],['video','Video'],['edit','Edit a photo']];
const ideas = ['A cozy coffee shop on a rainy evening, warm lights, people reading by the window','A red sports car on a mountain road at sunset','A golden retriever astronaut floating in space, playful','A modern living room with big windows and plants, bright morning','A fantasy castle on a cliff above the clouds'];
let st = {kind: 'image', style: 'cinematic', job: null, busy: false, idea: 0};
const price = (tool, model) => { const t = S.catalog.tools[tool]; if (!t) return 0; const m = t.models.find(x => x.id === model) || t.models[0]; return m.price; };
function renderTry() {
  $('kinds').innerHTML = kinds.map(([id, n]) => `<button type="button" class="tab" data-k="${id}" aria-pressed="${st.kind === id}">${n}<small>${id === 'image' && S.freeLeft ? 'free' : 'from ' + money(price(id))}</small></button>`).join('');
  $('styles').innerHTML = styles.map(([id, n]) => `<button type="button" class="chip" data-s="${id}" aria-pressed="${st.style === id}">${n}</button>`).join('');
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
    ? `<div><b>Making your ${j && j.kind === 'video' ? 'video' : 'image'}…</b><div class="bar"><i></i></div><p class="note">Pictures take about 10 seconds; videos 1 to 3 minutes.</p></div>`
    : j && j.status === 'done' ? (j.kind === 'video' ? `<video src="${j.url}#t=0.1" autoplay muted loop playsinline controls preload="metadata"></video>` : `<img src="${j.url}" alt="${esc(j.prompt)}">`)
    : j && j.status === 'failed' ? `<div><b>It didn't work this time.</b><p class="note">${S.signedIn ? 'Your credits are back. ' : ''}Try different words.</p></div>`
    : `<img src="img/cinematic.jpg" alt="Example: cinematic forest scene">`;
  if (j && j.status === 'done') { $('dl').href = j.url + '&dl=1'; }
}
async function tryCreate() {
  const free = st.kind === 'image' && S.freeLeft && !S.signedIn;
  if (!free && !S.signedIn) return openSignIn(() => tryCreate());
  if (st.kind !== 'image') { cs.tool = st.kind; $('cIdea').value = $('prompt').value; location.hash = '#create'; return; }
  st.busy = true; renderTry();
  const prompt = $('prompt').value;
  const r = free ? await api('free', {prompt, style: st.style, shape: 'wide', human: human.tryHumanTok || ''})
                 : await api('create', form({tool: 'image', prompt, style: st.style, shape: 'wide'}), true);
  st.busy = false;
  if (!r.ok) { renderTry(); if (r.signin) { S.freeLeft = 0; renderTry(); openSignIn(); } else if (r.topup) { toast(r.error, 1); location.hash = '#pricing'; } else toast(r.error, 1); if (window.turnstile && human.tryHuman !== undefined) window.turnstile.reset(human.tryHuman); return; }
  if (free) S.freeLeft = 0; else S.credits = r.credits;
  st.job = r.job; renderTry(); watch(r.job.id, j => { st.job = j; renderTry(); });
}

/* ---------- Create screen ---------- */
const T = [['image','Image','Make an image','Photos, art, logos and characters from your words.'],['video','Video','Make a video','Describe a scene, or add a photo to bring it to life. 5 seconds.'],['edit','Edit a photo','Edit a photo','Add a photo and type what to change.'],['avatar','Talking avatar','Make a talking avatar','Add a face photo, then type what it should say.'],['voice','Voice and music','Make a voiceover or song','Type the words or describe the music.'],['upscale','Upscale','Upscale a photo or video','Sharpen to 4K and fix blur.'],['cutout','Remove background','Remove a background','Get a clean cut-out in one tap.'],['book','Book author','Write a book','Novels, picture books and coloring books, with the cover and a print-ready file.'],['templates','Templates','Start from a template','Pick one, add a photo, done.']];
const shapes = [['square','Square'],['tall','Tall (phone)'],['wide','Wide']];
let cs = {mode: 'simple', tool: 'image', model: '', style: 'photo', shape: 'wide', busy: false};
function form(o) { const f = new FormData(); for (const k in o) f.append(k, o[k]); return f; }
function crender() {
  const c = T.find(t => t[0] === cs.tool), tool = S.catalog.tools[cs.tool], soon = !tool;
  $('ctools').innerHTML = T.map(t => `<button type="button" data-t="${t[0]}" aria-current="${t[0] === cs.tool ? 'page' : 'false'}">${t[1]}${S.catalog.tools[t[0]] ? '' : ' <small style="color:var(--mut)">soon</small>'}</button>`).join('');
  $('cTitle').textContent = c[2]; $('cSub').textContent = c[3];
  $('cForm').hidden = soon; $('cSoon').hidden = !soon;
  $('bal').textContent = S.signedIn ? `$${(S.credits / 100).toFixed(2)} · ${S.credits} credits` : '';
  $('cAcct').innerHTML = S.signedIn ? `<button type="button" class="lnk" id="signout">Sign out</button>` : `<button type="button" class="lnk" id="signin2">Sign in</button>`;
  if (soon) return renderMine();
  if (!tool.models.find(m => m.id === cs.model)) cs.model = tool.models[0].id;
  const m = cs.mode === 'pro' ? tool.models.find(x => x.id === cs.model) : tool.models[0];
  $('cLabel').textContent = cs.tool === 'edit' ? 'What should change?' : 'Describe what you want';
  $('cIdea').placeholder = cs.tool === 'edit' ? 'For example: make it a snowy winter day' : 'For example: a cozy coffee shop on a rainy evening, warm lights';
  $('cStyles').innerHTML = [['none','No style'], ...styles].map(([id, n]) => `<button type="button" class="chip" data-cs="${id}" aria-pressed="${cs.style === id}">${n}</button>`).join('');
  $('cShapes').innerHTML = shapes.map(([id, n]) => `<button type="button" class="chip" data-sh="${id}" aria-pressed="${cs.shape === id}">${n}</button>`).join('');
  $('shapeBox').hidden = cs.tool === 'edit';
  $('cPhoto').hidden = tool.photo === 'no';
  $('cPhoto').textContent = $('cFile').files[0] ? 'Photo added ✓ (tap to change)' : tool.photo === 'required' ? 'Add the photo to change' : 'Add a photo (optional)';
  $('mSimple').setAttribute('aria-pressed', cs.mode === 'simple'); $('mPro').setAttribute('aria-pressed', cs.mode === 'pro');
  $('proBox').hidden = cs.mode !== 'pro'; $('simpleBox').hidden = cs.mode === 'pro';
  $('cModel').innerHTML = tool.models.map(x => `<option value="${x.id}" ${x.id === cs.model ? 'selected' : ''}>${esc(x.name)} · ${money(x.price)}</option>`).join('');
  $('simpleBox').innerHTML = `We'll use <b>${esc(tool.models[0].name)}</b>, a great pick for this. Want to choose yourself? Switch to Pro at the top.`;
  $('cGo').textContent = cs.busy ? 'Starting…' : S.signedIn ? `Create · ${money(m.price)}` : 'Sign in to create';
  $('cGo').disabled = cs.busy;
  renderMine();
}
function renderMine() {
  const jobs = S.jobs;
  $('mine').innerHTML = jobs.length ? jobs.map(j => `<figure>${j.status === 'done'
    ? `<div class="ph" style="--pic:${j.kind === 'video' ? 'none' : 'url(' + j.url + ')'}">${j.kind === 'video' ? `<video src="${j.url}#t=0.1" controls playsinline muted preload="metadata"></video>` : `<a href="${j.url}" target="_blank" rel="noopener"><img src="${j.url}" alt="${esc(j.prompt)}" loading="lazy"></a>`}</div><figcaption><a href="${j.url}&dl=1">Download</a> · ${esc(j.model)}${j.demo ? ' · sample' : ''}</figcaption>`
    : j.status === 'running' ? `<div class="ph"><div class="busy">Making it with ${esc(j.model)}…</div></div>`
    : `<div class="ph"><div class="busy">Didn't work. ${j.cost ? j.cost + ' credits are back.' : ''}</div></div>`}</figure>`).join('')
    : `<p class="note">${S.signedIn ? 'What you make shows up here.' : 'Sign in to see what you make here.'}</p>`;
}
async function cCreate() {
  if (!S.signedIn) return openSignIn(() => cCreate());
  const tool = S.catalog.tools[cs.tool], file = $('cFile').files[0];
  if (tool.photo === 'required' && !file) return toast('Please add the photo you want to change.', 1);
  cs.busy = true; crender();
  const f = form({tool: cs.tool, model: cs.mode === 'pro' ? cs.model : '', prompt: $('cIdea').value, style: cs.style, shape: cs.shape});
  if (file && tool.photo !== 'no') f.append('photo', file);
  const r = await api('create', f, true);
  cs.busy = false;
  if (!r.ok) { crender(); toast(r.error, 1); if (r.topup) setTimeout(() => location.hash = '#pricing', 1200); return; }
  S.credits = r.credits; S.jobs.unshift(r.job); crender();
  watch(r.job.id);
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
      if (r.job.status === 'running') return setTimeout(tick, r.job.kind === 'video' ? 5000 : 2500);
      if (r.job.status === 'failed') toast('That one didn\'t work. ' + (r.job.cost ? 'Your credits are back.' : ''), 1);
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
  else if (d.k) { st.kind = d.k; renderTry(); }
  else if (d.s) { st.style = d.s; renderTry(); }
  else if (d.t) { cs.tool = d.t; crender(); }
  else if (d.cs) { cs.style = d.cs; crender(); }
  else if (d.sh) { cs.shape = d.sh; crender(); }
  else switch (t.id) {
    case 'go': case 'again': tryCreate(); break;
    case 'tovid': cs.tool = 'video'; $('cIdea').value = $('prompt').value; location.hash = '#create'; break;
    case 'surprise': $('prompt').value = ideas[st.idea++ % ideas.length]; break;
    case 'help': { const p = $('prompt'); if (!p.value.includes('golden hour')) p.value = p.value.trim() + ', golden hour light, rich detail, sharp focus'; break; }
    case 'photo': cs.tool = st.kind; $('cIdea').value = $('prompt').value; location.hash = '#create'; break;
    case 'cHelp': { const p = $('cIdea'); if (!p.value.includes('golden hour')) p.value = p.value.trim() + ', golden hour light, rich detail, sharp focus'; break; }
    case 'cPhoto': $('cFile').click(); break;
    case 'cGo': cCreate(); break;
    case 'mSimple': case 'mPro': cs.mode = t.id === 'mPro' ? 'pro' : 'simple'; crender(); break;
    case 'siSend': sendCode(); break;
    case 'siVerify': verify(); break;
    case 'siBack': $('siStep1').hidden = false; $('siStep2').hidden = true; break;
    case 'siClose': $('signin').close(); break;
    case 'signin1': case 'signin2': openSignIn(); break;
    case 'signout': api('logout', {}).then(() => { location.hash = '#top'; load(); }); break;
  }
});
$('cModel').addEventListener('change', e => { cs.model = e.target.value; crender(); });
$('cFile').addEventListener('change', crender);
$('siEmail').addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); sendCode(); } });
$('siCode').addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); verify(); } });

/* Day / night switch: remembered on this device; otherwise follows the iPad's own setting. */
const isDark = () => { const t = document.documentElement.getAttribute('data-theme'); return t ? t === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches; };
function themeLabel() { for (const b of document.querySelectorAll('[data-theme-toggle]')) b.textContent = isDark() ? '☀ Day' : '☾ Night'; }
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

async function load() {
  const r = await api('me');
  if (r.ok) S = r;
  $('hdAcct').innerHTML = S.signedIn ? `<a href="#create" style="font-weight:600">${S.credits} credits</a>` : `<button type="button" class="lnk" id="signin1">Sign in</button>`;
  $('demoNote').hidden = !S.demo;
  renderTry(); crender();
  for (const j of S.jobs) if (j.status === 'running') watch(j.id);
  if (S.human && !window.turnstile && !document.getElementById('tsjs')) {
    const s = document.createElement('script'); s.id = 'tsjs'; s.async = true;
    s.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?onload=sparkTs&render=explicit';
    window.sparkTs = () => renderTry(); document.head.appendChild(s);
  }
}
const q = new URLSearchParams(location.search);
if (q.get('paid') === '1') toast('Thank you! Your credits are in your account.');
if (q.get('paid') === 'wait') { toast('Thank you! Your credits will show in a minute.'); setTimeout(load, 15000); }
if (q.has('paid')) history.replaceState(null, '', location.pathname + location.hash);
route(); load();
})();
