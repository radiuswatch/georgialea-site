/* Mini Dramas tool (drama.php). PRIVATE BUILD: app.js loads this file only for accounts the server allows
   (S.beta.drama); everyone else keeps the coming-soon page. Gets app.js helpers through window.SparkAPI
   ($, api, esc, S, cs, ep, crender, toast, watch, saveChar). Steps: 1 story -> 2 cast -> 3 shots (create, picture OK, cast check) -> 4 episode.
   Props: key objects saved as "place or thing" pictures so they look the same in every shot. Quick mode (drQuick): one price
   confirmation, then the missing cast and prop pictures are created and saved and every shot is created. */
'use strict';
const A = window.SparkAPI, {$, api, esc, toast, watch, saveChar, crender} = A;
const DR = {list: null, cur: null, busy: '', checking: new Set(), portrait: {}, open: new Set()};
const drMoney = c => `$${(c / 100).toFixed(2)}`;
const drVault = kind => (A.S.chars || []).filter(c => (c.kind || 'char') === kind);

async function drCall(body) {
  const r = await api('drama', body);
  if (!r.ok) toast(r.error || 'Something went wrong.', 1);
  if (r.ok && r.drama) DR.cur = r.drama;
  if (r.ok && r.dramas) DR.list = r.dramas;
  if (r.credits !== undefined) A.S.credits = r.credits;
  return r;
}

window.renderDrama = function () {
  const box = $('dramaBox');
  if (DR.list === null && !DR.busy) { DR.busy = 'list'; drCall({do: 'list'}).then(() => { DR.busy = ''; window.renderDrama(); }); }
  if (!DR.cur) return drRenderStart(box);
  drRenderDrama(box);
  drAutoCheck();
};

function drRenderStart(box) {
  if (box.dataset.view === 'start' && box.querySelector('#drIdea')) { drRenderList(); return; }
  box.dataset.view = 'start';
  box.innerHTML = `<div class="bk">
    <p class="soft" style="margin:0"><b>Private preview.</b> Only your account can see Mini Dramas until it opens to everyone.</p>
    <label><b>1. Your story idea</b><textarea id="drIdea" maxlength="1200" placeholder="For example: A billionaire finds out the young man who has shined his shoes for 5 years is his long-lost son."></textarea></label>
    <div class="two"><label>Length<select id="drMin"><option value="1">About 1 minute (9 to 12 shots)</option><option value="2">About 2 minutes (18 to 22 shots)</option></select></label>
    <label>Feeling <span class="bkn">(optional)</span><input id="drTone" maxlength="60" placeholder="For example: heartfelt, suspense, romance"></label></div>
    <div style="display:flex;gap:10px;flex-wrap:wrap"><button type="button" class="btn pri" id="drWrite">✨ Write my script · free</button>
    <button type="button" class="btn" id="drQuickNew">⚡ Quick mode: create the whole drama</button></div>
    <p class="bkn" style="margin:0">Quick mode writes the script, creates and saves your cast and props, then creates every shot. You see the full price before anything is charged, and talking shots still show you their opening picture first.</p>
    <div id="drList"></div></div>`;
  drRenderList();
}

function drRenderList() {
  const el = $('drList'); if (!el) return;
  const L = DR.list || [];
  el.innerHTML = L.length ? `<b>Your Mini Dramas</b><div style="display:grid;gap:6px;margin-top:6px">${L.map(d => `<div class="row" style="display:flex;gap:10px;align-items:center;flex-wrap:wrap">
      <button type="button" class="lnk" data-dropen="${d.id}">${esc(d.title)}</button><span class="bkn">${d.done} of ${d.shots} shots done</span>
      <button type="button" class="lnk" data-drdel="${d.id}" style="margin-left:auto">Delete</button></div>`).join('')}</div>` : '';
}

function drShotPrice(s) {
  const t = A.S.catalog.tools.video, m = t && t.models.find(x => x.id === (s.kind === 'talk' ? 'seed25' : 'kling3pro'));
  if (!m) return 0;
  const base = m.secs && m.secs[s.secs] !== undefined ? (Array.isArray(m.secs[s.secs]) ? m.secs[s.secs][0] : m.secs[s.secs]) : m.price;
  return base + (s.kind === 'talk' ? A.S.catalog.check : A.S.catalog.frame);
}

function drJob(s) { return s.job ? A.S.jobs.find(j => j.id === s.job) : null; }

function drRenderDrama(box) {
  const d = DR.cur;
  const keep = box.dataset.view === 'drama:' + d.id;   // keep what the person is typing: rebuild only the parts that change
  if (!keep) {
    box.dataset.view = 'drama:' + d.id;
    box.innerHTML = `<div class="bk">
      <p style="margin:0"><button type="button" class="lnk" id="drBack">← All Mini Dramas</button> <span class="soft">· Private preview</span></p>
      <label><b>Title</b><input id="drTitle" maxlength="80" value="${esc(d.title)}"></label>
      <p class="bkn" style="margin:0">${esc(d.logline || '')}</p>
      <div><b>2. Your cast</b> <span class="bkn">(each actor is a saved Brand Vault character, so the face and the voice stay the same in every shot)</span><div id="drCast" style="display:grid;gap:10px;margin-top:8px"></div><p class="bkn" id="drCastNote" style="margin:8px 0 0"></p></div>
      <div><b>Places</b> <span class="bkn">(optional: save a place picture as "place or thing" in your Brand Vault to keep the same set)</span><div id="drPlaces" style="display:grid;gap:8px;margin-top:8px"></div></div>
      <div><b>Props</b> <span class="bkn">(key objects saved as "place or thing" in your Brand Vault, so the same ring, car or letter shows in every shot)</span><div id="drProps" style="display:grid;gap:8px;margin-top:8px"></div></div>
      <div id="drQuickBox"></div>
      <div><b>3. Shots</b> <span class="bkn">(edit any words, then Save. Each shot is checked: the opening picture waits for your OK, the words are checked, and the cast is checked face by face, and the lips are checked against the voice. A shot that fails the cast check is created again once at no charge.)</span>
        <div id="drShots" style="display:grid;gap:10px;margin-top:8px"></div></div>
      <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center"><button type="button" class="btn" id="drSave">Save script changes</button>
        <button type="button" class="btn pri" id="drAll"></button></div>
      <div><b>4. Your episode</b><p class="bkn" id="drEpNote" style="margin:4px 0"></p><button type="button" class="btn pri" id="drEp">Build the episode</button></div></div>`;
  }
  drRenderCast(); drRenderProps(); drRenderShots(keep); drRenderQuick();
  const missing = drCastMissing();
  $('drCastNote').innerHTML = missing.length ? `<b style="color:#e0353b">Step 2 first:</b> create and save ${missing.map(esc).join(', ')}. Shots unlock when every actor has a saved picture, so nobody in your episode is guessed.` : '<span style="color:#1a9e55">✓ Your whole cast is saved. Shots are unlocked.</span>';
  const todo = d.shots.filter(s => !(s.check && s.check.pass) && !drBusyShot(s)).length;
  $('drAll').textContent = missing.length ? 'Create your cast first (step 2)' : todo ? `Create all ${todo} remaining shots · ${drMoney(d.quote)}` : 'All shots are created';
  $('drAll').disabled = !todo || !!DR.busy || missing.length > 0;
  const ready = d.shots.every(s => s.check && s.check.pass);
  $('drEp').disabled = !ready;
  $('drEpNote').textContent = ready ? 'Every shot passed. The Episode builder opens with your shots in order; add music, titles and "To be continued", then create it.'
    : `${d.shots.filter(s => s.check && s.check.pass).length} of ${d.shots.length} shots are done and checked.`;
}

function drRenderCast() {
  const d = DR.cur, chars = drVault('char'), places = drVault('prop');
  $('drCast').innerHTML = d.cast.map((c, i) => {
    const pick = chars.find(x => x.id === c.char), pj = DR.portrait[c.name] ? A.S.jobs.find(j => j.id === DR.portrait[c.name]) : null;
    return `<div class="card" style="padding:10px;display:flex;gap:10px;align-items:flex-start;flex-wrap:wrap">
      ${pick ? `<img src="${pick.url}" alt="" style="width:64px;height:84px;object-fit:cover;border-radius:8px">` : ''}
      <div style="flex:1;min-width:220px"><b>${esc(c.name)}</b> <span class="bkn">${esc(c.role)}</span><p class="bkn" style="margin:2px 0">${esc(c.look)}</p>
        <p class="bkn" style="margin:2px 0">Voice: ${esc(c.voice)}</p>
        <label class="bkn">Saved character <select data-drcast="${i}"><option value="">Pick one…</option>${chars.map(x => `<option value="${x.id}"${x.id === c.char ? ' selected' : ''}>${esc(x.name)}</option>`).join('')}</select></label>
        ${pick && !pick.voice ? `<p class="bkn" style="margin:4px 0;color:#e0353b">${esc(pick.name)} has no saved voice yet. Add one in your Brand Vault so they always sound the same (talking shots need it).</p>` : ''}
        ${!pick ? (pj ? (pj.status === 'done' ? `<p class="bkn" style="margin:4px 0"><img src="${pj.url}" alt="" style="width:64px;height:84px;object-fit:cover;border-radius:8px;vertical-align:middle"> <button type="button" class="chip" data-drsave="${pj.id}" data-drname="${i}">★ Save as ${esc(c.name)}</button></p>`
          : `<p class="bkn" style="margin:4px 0">Creating ${esc(c.name)}'s picture…</p>`) : `<button type="button" class="chip" data-drportrait="${i}">Create ${esc(c.name)} · ${drMoney(drImgPrice())}</button>`) : ''}
      </div></div>`;
  }).join('');
  $('drPlaces').innerHTML = d.places.map((p, i) => `<div class="row" style="display:flex;gap:10px;align-items:center;flex-wrap:wrap"><b>${esc(p.name)}</b><span class="bkn" style="flex:1;min-width:200px">${esc(p.look)}</span>
    <select data-drplace="${i}"><option value="">No saved picture</option>${places.map(x => `<option value="${x.id}"${x.id === p.char ? ' selected' : ''}>${esc(x.name)}</option>`).join('')}</select></div>`).join('') || '<span class="bkn">No places in this script.</span>';
}

function drRenderProps() {
  const d = DR.cur, things = drVault('prop'), P = d.props || [];
  $('drProps').innerHTML = P.map((p, i) => {
    const pick = things.find(x => x.id === p.char), pj = DR.portrait['prop:' + p.name] ? A.S.jobs.find(j => j.id === DR.portrait['prop:' + p.name]) : null;
    return `<div class="row" style="display:flex;gap:10px;align-items:center;flex-wrap:wrap">
      ${pick ? `<img src="${pick.url}" alt="" style="width:56px;height:56px;object-fit:cover;border-radius:8px">` : ''}<b>${esc(p.name)}</b><span class="bkn" style="flex:1;min-width:200px">${esc(p.look)}</span>
      <select data-drprop="${i}"><option value="">No saved picture</option>${things.map(x => `<option value="${x.id}"${x.id === p.char ? ' selected' : ''}>${esc(x.name)}</option>`).join('')}</select>
      ${!pick ? (pj ? (pj.status === 'done' ? `<img src="${pj.url}" alt="" style="width:56px;height:56px;object-fit:cover;border-radius:8px"> <button type="button" class="chip" data-drpropsave="${pj.id}" data-drname="${i}">★ Save as ${esc(p.name)}</button>`
        : `<span class="bkn">Creating the picture…</span>`) : `<button type="button" class="chip" data-drproppic="${i}">Create picture · ${drMoney(drImgPrice())}</button>`) : ''}</div>`;
  }).join('') || '<span class="bkn">No props in this script.</span>';
}

/* Quick mode box: one button that does everything left; "approve all" when opening pictures are waiting. */
function drRenderQuick() {
  const d = DR.cur, el = $('drQuickBox'); if (!el) return;
  const waiting = d.shots.map(s => drJob(s)).filter(j => j && j.status === 'review' && j.pic);
  const left = d.shots.filter(s => !(s.check && s.check.pass) && !drBusyShot(s)).length;
  el.innerHTML = (DR.busy === 'quick' ? `<p class="bkn" style="margin:0"><b>⚡ Quick mode:</b> ${esc(DR.quickStep || 'working…')}</p>`
    : left ? `<button type="button" class="btn" id="drQuick">⚡ Quick mode: create everything left · ${drMoney(drQuickPrice(d))}</button>` : '')
    + (waiting.length ? `<div class="card" style="padding:10px;margin-top:8px"><b>${waiting.length} opening picture${waiting.length > 1 ? 's' : ''} waiting for your OK.</b> <span class="bkn">Look at each one under its shot, or:</span>
      <button type="button" class="btn pri" id="drOkAll" style="margin-top:6px">They all look right: create the videos</button></div>` : '');
}
function drMissingProps() { const ids = new Set(drVault('prop').map(c => c.id)); return (DR.cur.props || []).filter(p => !p.char || !ids.has(p.char)); }
function drQuickPrice(d) { return (drCastMissing().length + drMissingProps().length) * drImgPrice() + d.quote; }

/* Waits until a job is no longer running (watch() keeps A.S.jobs up to date). */
function drWait(id, ms = 300000) {
  watch(id);
  return new Promise(res => { const t0 = Date.now(); const tick = () => { const j = A.S.jobs.find(x => x.id === id);
    if (j && !['running', 'new'].includes(j.status)) return res(j); if (Date.now() - t0 > ms) return res(j || null); setTimeout(tick, 3000); }; setTimeout(tick, 3000); });
}

/* Creates one picture (actor portrait or prop), saves it in the Brand Vault and gives it to that role. */
async function drMakeSaved(kind, i) {
  const d = DR.cur, c = kind === 'char' ? d.cast[i] : d.props[i];
  const prompt = kind === 'char' ? `Photo-real portrait of ${c.name}: ${c.look}. Head to waist, facing the camera, natural expression, soft even light, plain light background.`
    : `Photo-real product-style picture of one object, ${c.name}: ${c.look}. The whole object, centered, soft even light, plain light background, no people, no text.`;
  const r = await api('create', {tool: 'image', model: 'gptimg', shape: kind === 'char' ? 'tall' : 'square', style: 'photo', prompt});
  if (!r.ok) throw new Error(r.error || `The picture of ${c.name} did not work.`);
  A.S.credits = r.credits; A.S.jobs.unshift(r.job); DR.portrait[(kind === 'char' ? '' : 'prop:') + c.name] = r.job.id;
  const j = await drWait(r.job.id);
  if (!j || j.status !== 'done') throw new Error(`The picture of ${c.name} did not work${j && j.status === 'failed' ? ' (your credits are back)' : ''}.`);
  return drSaveToVault(kind, i, j.id);
}
async function drSaveToVault(kind, i, jobId) {
  const d = DR.cur, c = kind === 'char' ? d.cast[i] : d.props[i], f = new FormData();
  f.append('name', c.name.slice(0, 30)); f.append('kind', kind); f.append('job', jobId);
  const r = await api('char_add', f, true);
  if (!r.ok) throw new Error(r.error || `${c.name} could not be saved.`);
  A.S.chars = r.chars;
  const added = [...r.chars].reverse().find(x => x.name === c.name.slice(0, 30) && (x.kind || 'char') === kind);
  if (added) { const s = drCollect(); (kind === 'char' ? s.cast : s.props)[i].char = added.id; await drCall({do: 'save', id: DR.cur.id, script: JSON.stringify(s)}); }
}

/* Quick mode: one confirmation with the full price, then pictures, saving and every shot, in order. */
async function drQuick() {
  const d = DR.cur, cast = drCastMissing(), props = drMissingProps();
  const todo = d.shots.filter(s => !(s.check && s.check.pass) && !drBusyShot(s)).length;
  const parts = [cast.length ? `${cast.length} cast picture${cast.length > 1 ? 's' : ''}` : '', props.length ? `${props.length} prop picture${props.length > 1 ? 's' : ''}` : '', todo ? `${todo} shots` : ''].filter(Boolean);
  if (!parts.length) return toast('Everything is already created.');
  if (!confirm(`Quick mode creates ${parts.join(', ')} for ${drMoney(drQuickPrice(d))} in all. Talking shots still show you their opening picture first. Go ahead?`)) return;
  DR.busy = 'quick';
  const step = t => { DR.quickStep = t; drRenderQuick(); };
  try {
    if (!(await drSave(true))) throw new Error('The script could not be saved.');
    const jobs = [];
    DR.cur.cast.forEach((c, i) => { if (cast.includes(c.name)) jobs.push(['char', i]); });
    (DR.cur.props || []).forEach((p, i) => { if (props.some(x => x.name === p.name)) jobs.push(['prop', i]); });
    if (jobs.length) { step(`creating ${jobs.length} picture${jobs.length > 1 ? 's' : ''} for your cast and props (about a minute)…`);
      for (const [k, i] of jobs) await drMakeSaved(k, i); }   // one at a time: each save rewrites the script
    if (drCastMissing().length) throw new Error('Some of the cast could not be saved. Create them in step 2, then try again.');
    step('creating your shots…');
    const list = DR.cur.shots.map((s, i) => [s, i]).filter(([s]) => !(s.check && s.check.pass) && !drBusyShot(s));
    for (const [, i] of list) { step(`creating shot ${i + 1} of ${DR.cur.shots.length}…`); if (!(await drCreateShot(i, true))) throw new Error(`Shot ${i + 1} could not be started.`); }
    toast('Everything is being created. Opening pictures of talking shots will wait for your OK here.');
  } catch (err) { toast(err.message, 1); }
  DR.busy = ''; DR.quickStep = ''; $('dramaBox').dataset.view = ''; window.renderDrama();
}

function drImgPrice() { const t = A.S.catalog.tools.image, m = t && t.models.find(x => x.id === 'gptimg'); return m ? m.price : 12; }
function drBusyShot(s) { const j = drJob(s); return j && (j.status === 'running' || j.status === 'review' || j.status === 'new'); }

function drShotState(s) {
  const j = drJob(s), st = s.status || (j && j.status) || '';
  if (s.check) return s.check.pass ? `<span style="color:#1a9e55">✓ Cast check passed</span>${s.check.notes.length ? ` <span class="bkn">(${esc(s.check.notes.join(' '))})</span>` : ''}`
    : `<span style="color:#e0353b">✗ Cast check: ${esc(s.check.problems.join(' ') || 'the cast does not match')}</span>${(s.redos || 0) >= 1 && s.tries >= 2 ? ' <span class="bkn">Edit the words if needed and create it again.</span>' : ''}`;
  if (!s.job) return '<span class="bkn">Not created yet</span>';
  if (st === 'review') return '<span>Opening picture ready: check it below.</span>';
  if (st === 'running' || st === 'new') return '<span class="bkn">Creating…</span>';
  if (st === 'failed') return '<span style="color:#e0353b">That one did not work; your credits are back.</span>';
  if (st === 'done') return DR.checking.has(s.job) ? '<span class="bkn">Checking the cast…</span>' : '<span class="bkn">Waiting for the cast check…</span>';
  return '';
}

function drRenderShots(keep) {
  const d = DR.cur, el = $('drShots');
  if (!keep || el.children.length !== d.shots.length) {
    el.innerHTML = d.shots.map((s, i) => `<div class="card" style="padding:10px;display:grid;gap:6px" data-shot="${i}">
      <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap"><b>Shot ${i + 1}</b><span class="tag">${s.kind === 'talk' ? 'Talking' : 'Moving'}</span>
        <span class="bkn">${esc(s.who.join(', '))}${s.place ? ' · ' + esc(s.place) : ''}${s.props && s.props.length ? ' · ' + esc(s.props.join(', ')) : ''} · ${s.secs} s</span><span class="drst" style="margin-left:auto"></span></div>
      <label class="bkn">What the camera sees<textarea data-drf="action" maxlength="300" rows="2">${esc(s.action)}</textarea></label>
      ${s.kind === 'talk' ? `<label class="bkn">${esc(s.speaker)} says<input data-drf="line" maxlength="160" value="${esc(s.line)}"></label>` : ''}
      <div class="drvid"></div>
      <div><button type="button" class="chip drgo" data-drshot="${i}"></button></div></div>`).join('');
  }
  d.shots.forEach((s, i) => {
    const card = el.children[i], j = drJob(s), busy = drBusyShot(s);
    card.querySelector('.drst').innerHTML = drShotState(s);
    const vid = card.querySelector('.drvid'), pic = j && j.status === 'review' && j.pic ? j.id + j.pic : '';
    if (pic) { if (vid.dataset.pic !== pic) { vid.dataset.pic = pic; vid.innerHTML = `<p class="bkn" style="margin:0 0 6px">Check the opening picture: is everyone there and facing the right way? The video starts from it.</p>
      <img src="${esc(j.pic)}" alt="Opening picture" style="width:160px;border-radius:8px;display:block">
      <div class="row" style="margin-top:6px"><button type="button" class="btn pri" data-drpic="go" data-job="${j.id}">Looks right: create the video</button>${j.picRedos > 0 ? `<button type="button" class="chip" data-drpic="again" data-job="${j.id}">New picture · ${drMoney(A.S.catalog.check ?? 12)}</button>` : ''}</div>`; } }
    else { vid.dataset.pic = ''; vid.innerHTML = j && j.status === 'done' && j.url ? `<video src="${j.url}" controls playsinline preload="metadata" style="width:160px;border-radius:8px"></video>` : ''; }
    const b = card.querySelector('.drgo'), passed = s.check && s.check.pass;
    b.hidden = busy || passed || (j && j.status === 'done' && !s.check);
    b.textContent = s.job ? `Create again · ${drMoney(drShotPrice(s))}` : `Create · ${drMoney(drShotPrice(s))}`;
    b.disabled = !!DR.busy || drCastMissing().length > 0;
  });
}
/* Actors without a saved character (the cast step must be finished before any shot is created). */
function drCastMissing() { const ids = new Set(drVault('char').map(c => c.id)); return DR.cur.cast.filter(c => !c.char || !ids.has(c.char)).map(c => c.name); }

/** Reads the edited words from the page into the script. */
function drCollect() {
  const d = JSON.parse(JSON.stringify(DR.cur));
  d.title = $('drTitle').value;
  document.querySelectorAll('#drShots [data-shot]').forEach(card => {
    const s = d.shots[+card.dataset.shot];
    card.querySelectorAll('[data-drf]').forEach(f => { s[f.dataset.drf] = f.value; });
  });
  return d;
}

async function drSave(quiet) {
  const r = await drCall({do: 'save', id: DR.cur.id, script: JSON.stringify(drCollect())});
  if (r.ok && !quiet) toast('Saved.');
  if (r.ok) $('dramaBox').dataset.view = '';
  window.renderDrama();
  return r.ok;
}

async function drCreateShot(i, quiet) {
  const p = await drCall({do: 'plan', id: DR.cur.id, shot: i});
  if (!p.ok) return false;
  const r = await api('create', p.plan);
  if (!r.ok) { toast(r.error || 'That did not work.', 1); return false; }
  A.S.credits = r.credits; A.S.jobs.unshift(r.job);
  await drCall({do: 'link', id: DR.cur.id, shot: i, job: r.job.id});
  if (r.job.status === 'running') watch(r.job.id);
  if (!quiet) toast(`Shot ${i + 1} is being created.`);
  crender();
  return true;
}

/** Every finished shot gets the cast check once; a first failure is refunded and created again automatically. */
function drAutoCheck() {
  const d = DR.cur; if (!d) return;
  d.shots.forEach((s, i) => {
    const j = drJob(s);
    if (!j || j.status !== 'done' || s.check || DR.checking.has(s.job)) return;
    DR.checking.add(s.job);
    drCall({do: 'check', id: d.id, shot: i}).then(async r => {
      DR.checking.delete(s.job);
      if (r.ok && r.redo) { toast(`Shot ${i + 1} had the wrong cast. Its credits are back and it is being created again.`, 1); await drCreateShot(i, true); }
      window.renderDrama();
    });
  });
}

async function drCreateAll() {
  if (!(await drSave(true))) return;
  const todo = DR.cur.shots.map((s, i) => [s, i]).filter(([s]) => !(s.check && s.check.pass) && !drBusyShot(s));
  if (!todo.length) return;
  if (!confirm(`Create ${todo.length} shots for ${drMoney(DR.cur.quote)}? Talking shots show you their opening picture first.`)) return;
  DR.busy = 'all'; window.renderDrama();
  for (const [, i] of todo) { if (!(await drCreateShot(i, true))) break; }
  DR.busy = ''; window.renderDrama();
  toast('Your shots are being created. Opening pictures wait for your OK under Your creations.');
}

function drToEpisode() {
  const d = DR.cur;
  A.ep.clips = d.shots.map(s => s.job);
  A.cs.tool = 'episode'; crender();
  setTimeout(() => { const t = $('epTitle'); if (t && !t.value) t.value = d.title; const e = $('epEndText'); if (e && !e.value) e.value = 'To be continued...'; crender(); }, 50);
  $('create').scrollIntoView({behavior: 'smooth', block: 'start'});
}

document.addEventListener('click', async e => {
  const t = e.target.closest('#dramaBox button'); if (!t) return;
  const d = t.dataset;
  if (d.drpic) {   // approve the opening picture of a talking shot, or ask for a new one (same as Your creations)
    if (d.drpic === 'again' && !confirm('Create a new picture for this shot?')) return;
    t.disabled = true;
    const r = await api('pic_review', {id: d.job, do: d.drpic, change: ''});
    if (!r.ok) { t.disabled = false; return toast(r.error || 'That did not work.', 1); }
    A.S.credits = r.credits; const k = A.S.jobs.findIndex(j => j.id === d.job); if (k >= 0) A.S.jobs[k] = r.job;
    if (r.job.status === 'running') watch(d.job);
    toast(d.drpic === 'go' ? 'Creating the video from this picture. It takes about 2 to 6 minutes.' : 'Creating a new picture…');
    return crender();
  }
  if (t.id === 'drWrite') {
    const idea = $('drIdea').value.trim();
    if (idea.length < 10) return toast('Tell us the story idea in a sentence or two.', 1);
    t.disabled = true; t.textContent = 'Writing your script… (about 30 seconds)';
    const r = await drCall({do: 'write', idea, minutes: +$('drMin').value, tone: $('drTone').value});
    if (r.ok) { DR.list = null; $('dramaBox').dataset.view = ''; }
    else { t.disabled = false; t.textContent = '✨ Write my script · free'; }
    window.renderDrama();
  }
  else if (t.id === 'drQuickNew') {
    const idea = $('drIdea').value.trim();
    if (idea.length < 10) return toast('Tell us the story idea in a sentence or two.', 1);
    t.disabled = true; t.textContent = 'Writing your script… (about 30 seconds)';
    const r = await drCall({do: 'write', idea, minutes: +$('drMin').value, tone: $('drTone').value});
    if (!r.ok) { t.disabled = false; t.textContent = '⚡ Quick mode: create the whole drama'; return; }
    DR.list = null; $('dramaBox').dataset.view = ''; window.renderDrama();
    drQuick();
  }
  else if (t.id === 'drQuick') drQuick();
  else if (t.id === 'drOkAll') {
    const waiting = DR.cur.shots.map(s => drJob(s)).filter(j => j && j.status === 'review' && j.pic);
    if (!confirm(`Create the videos from all ${waiting.length} opening pictures?`)) return;
    t.disabled = true;
    for (const j of waiting) { const r = await api('pic_review', {id: j.id, do: 'go', change: ''});
      if (!r.ok) { toast(r.error || 'That did not work.', 1); break; }
      A.S.credits = r.credits; const k = A.S.jobs.findIndex(x => x.id === j.id); if (k >= 0) A.S.jobs[k] = r.job; if (r.job.status === 'running') watch(j.id); }
    toast('Creating the videos. It takes about 2 to 6 minutes.'); crender(); window.renderDrama();
  }
  else if (d.drproppic !== undefined) {
    const p = DR.cur.props[+d.drproppic];
    if (!confirm(`Create a picture of ${p.name} for ${drMoney(drImgPrice())}? Then save it to your Brand Vault.`)) return;
    const r = await api('create', {tool: 'image', model: 'gptimg', shape: 'square', style: 'photo',
      prompt: `Photo-real product-style picture of one object, ${p.name}: ${p.look}. The whole object, centered, soft even light, plain light background, no people, no text.`});
    if (!r.ok) return toast(r.error || 'That did not work.', 1);
    A.S.credits = r.credits; A.S.jobs.unshift(r.job); DR.portrait['prop:' + p.name] = r.job.id; watch(r.job.id); window.renderDrama();
  }
  else if (d.drpropsave) {
    try { await drSaveToVault('prop', +d.drname, d.drpropsave); toast(`${DR.cur.props[+d.drname].name} is saved in your Brand Vault and used in this episode.`); }
    catch (err) { toast(err.message, 1); }
    window.renderDrama();
  }
  else if (d.dropen) { await drCall({do: 'get', id: d.dropen}); window.renderDrama(); }
  else if (d.drdel) { if (confirm('Delete this Mini Drama script? Your created shots stay in Your creations.')) { await drCall({do: 'delete', id: d.drdel}); window.renderDrama(); } }
  else if (t.id === 'drBack') { DR.cur = null; DR.list = null; $('dramaBox').dataset.view = ''; window.renderDrama(); }
  else if (t.id === 'drSave') drSave();
  else if (t.id === 'drAll') drCreateAll();
  else if (t.id === 'drEp') drToEpisode();
  else if (d.drshot !== undefined) {
    const i = +d.drshot, s = DR.cur.shots[i];
    if (!confirm(`Create shot ${i + 1} for ${drMoney(drShotPrice(s))}?`)) return;
    if (await drSave(true)) { DR.busy = 'shot'; await drCreateShot(i); DR.busy = ''; window.renderDrama(); }
  }
  else if (d.drportrait !== undefined) {
    const c = DR.cur.cast[+d.drportrait];
    if (!confirm(`Create a picture of ${c.name} for ${drMoney(drImgPrice())}? Then save it to your Brand Vault.`)) return;
    const r = await api('create', {tool: 'image', model: 'gptimg', shape: 'tall', style: 'photo',
      prompt: `Photo-real portrait of ${c.name}: ${c.look}. Head to waist, facing the camera, natural expression, soft even light, plain light background.`});
    if (!r.ok) return toast(r.error || 'That did not work.', 1);
    A.S.credits = r.credits; A.S.jobs.unshift(r.job); DR.portrait[c.name] = r.job.id; watch(r.job.id); window.renderDrama();
  }
  else if (d.drsave) {   // saved under the actor's own name and given to that role at once: no naming, no picking
    const c = DR.cur.cast[+d.drname], f = new FormData();
    f.append('name', c.name); f.append('kind', 'char'); f.append('job', d.drsave);
    const r = await api('char_add', f, true);
    if (!r.ok) return toast(r.error || 'That did not work.', 1);
    A.S.chars = r.chars;
    const added = [...r.chars].reverse().find(x => x.name === c.name);
    if (added) { const s = drCollect(); s.cast[+d.drname].char = added.id; await drCall({do: 'save', id: DR.cur.id, script: JSON.stringify(s)}); }
    toast(`${c.name} is saved in your Brand Vault and cast in this episode.`); window.renderDrama();
  }
});

document.addEventListener('change', async e => {
  const t = e.target;
  if (t.dataset.drcast !== undefined || t.dataset.drplace !== undefined || t.dataset.drprop !== undefined) {
    const s = drCollect();
    if (t.dataset.drcast !== undefined) s.cast[+t.dataset.drcast].char = t.value;
    else if (t.dataset.drprop !== undefined) s.props[+t.dataset.drprop].char = t.value;
    else s.places[+t.dataset.drplace].char = t.value;
    const r = await drCall({do: 'save', id: DR.cur.id, script: JSON.stringify(s)});
    if (r.ok) window.renderDrama();
  }
});
