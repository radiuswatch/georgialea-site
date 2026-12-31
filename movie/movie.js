// The host's bot check answers background sends (the order form, the tracker) with 409 until the browser has its "humans" cookie;
// the home page is served from cache, so a new visitor never gets it there. Set it here, as the host's own check script does.
try { document.cookie = 'humans_21909=1; path=/; max-age=31536000; SameSite=Lax'; } catch (e) {}
// Emma and Bailey movie order form: 4 steps, photo resized in the browser (also turns iPhone HEIC into JPEG).
(() => {
  const d = document.getElementById('wiz'), f = document.getElementById('f'), err = document.getElementById('err');
  const steps = [...f.querySelectorAll('.step')], next = document.getElementById('next'), back = document.getElementById('back');
  let step = 1, photoBlob = null;
  // Extra children (2026-12-31): child 2 and 3 have their own name, boy/girl and photo. Hidden fields are disabled so they are not sent.
  const extra = {}, kidOn = i => !document.getElementById('kid' + i).hidden, maxKids = document.querySelectorAll('.kidx').length + 1;
  const kidSync = () => {
    let n = 1; for (let i = 2; i <= maxKids; i++) if (kidOn(i)) n = i;
    const add = document.getElementById('kidadd'); if (add) add.hidden = n >= maxKids;
    for (let i = 2; i <= maxKids; i++) {
      const on = kidOn(i); document.getElementById('kp' + i).hidden = !on;
      document.querySelectorAll('#kid' + i + ' input').forEach(x => x.disabled = !on);
      const nm = (f.elements['name' + i]?.value || '').trim(); document.querySelector('#kp' + i + ' .kpn').textContent = nm || 'child ' + i;
      const rm = document.querySelector('#kid' + i + ' .kidrm'); if (rm) rm.hidden = i !== n;   // remove the last one first
    }
    const cw = document.getElementById('consentwho'); if (cw) cw.textContent = n > 1 ? "these children's photos" : "this child's photo";
    suitSync();
  };
  const kidAdd = document.getElementById('kidadd');
  if (kidAdd) kidAdd.onclick = () => { for (let i = 2; i <= maxKids; i++) if (!kidOn(i)) { document.getElementById('kid' + i).hidden = false; kidSync(); gate(); f.elements['name' + i].focus(); break; } };
  document.querySelectorAll('.kidrm').forEach(b => b.onclick = () => {
    const i = +b.dataset.rm; document.getElementById('kid' + i).hidden = true; delete extra[i]; setTimeout(gate);
    document.querySelectorAll('#kid' + i + ' input').forEach(x => { if (x.type === 'radio') x.checked = false; else x.value = ''; });
    const kp = document.getElementById('kp' + i); kp.querySelector('img').hidden = true; kp.querySelector('.drop > span').hidden = false; kidSync();
  });
  f.addEventListener('input', e => { if (/^name\d$/.test(e.target.name || '')) kidSync(); });
  const show = n => {
    step = n; steps.forEach(s => s.hidden = +s.dataset.step !== n);
    document.getElementById('barfill').style.width = Math.min(n, 4) * 25 + '%';
    next.textContent = n === 4 ? 'Create my free preview' : n === 3 ? 'Next → Your email' : n === 2 ? 'Next → Add a photo' : 'Next → Choose the occasion';
    document.getElementById('actions').hidden = document.getElementById('fine').hidden = n === 5;
    back.style.visibility = n > 1 && n < 5 ? 'visible' : 'hidden'; err.textContent = ''; f.scrollTop = 0; d.scrollTop = 0;
    if (typeof gate === 'function') gate();
  };
  document.querySelectorAll('.card').forEach(c => c.addEventListener('keydown', e => { if (e.target === c && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); c.click(); } }));
  // Adventure scene clips (e.g. the dinosaur card): play inside the card instead of opening the form.
  document.querySelectorAll('.card .pv').forEach(b => b.addEventListener('click', e => {
    e.stopPropagation(); const card = b.closest('.card'), old = card.querySelector('.advmedia img, .advmedia video');
    const v = Object.assign(document.createElement('video'), { src: b.dataset.clip, controls: true, autoplay: true, playsInline: true });
    v.setAttribute('playsinline', ''); v.addEventListener('click', ev => ev.stopPropagation());
    if (old.tagName === 'IMG') v.poster = old.src; old.replaceWith(v); v.play().catch(() => {});
    card.querySelectorAll('.pv').forEach(x => x.classList.toggle('on', x === b)); b.closest('.advmedia').classList.add('playing');
  }));
  document.querySelectorAll('.card').forEach(c => c.addEventListener('click', () => {
    document.getElementById('adventure').value = c.dataset.adv;
    document.getElementById('advname').textContent = '✦ ' + c.dataset.title;
    suitSync(); show(1); d.showModal();
  }));
  // The big hero button: straight into the form with the dinosaur adventure (the one the ads show).
  const hg = document.getElementById('heroGo');
  if (hg) hg.addEventListener('click', () => { const c = document.querySelector('.card[data-adv="' + hg.dataset.adv + '"]'); if (c) c.click(); });
  document.querySelectorAll('[data-go]').forEach(x => x.addEventListener('click', () => { const c = document.querySelector('.card[data-adv="' + x.dataset.go + '"]'); if (c) c.click(); }));
  document.getElementById('close').onclick = () => d.close();
  back.onclick = () => step > 1 && show(step - 1);
  const v = n => (f.elements[n]?.value || '').trim();
  // Super suit color (Super Hero Adventure only): the three colors for a boy or a girl, under each child's boy/girl choice
  function suitSync() {
    const adv = document.getElementById('adventure').value, sh = adv === 'superhero' || adv === 'race';
    f.querySelectorAll('.suitname').forEach(x => x.textContent = adv === 'race' ? 'Racing suit' : 'Super suit');
    f.querySelectorAll('.suittip').forEach(x => x.textContent = adv === 'race' ? '🏁 Their first letter goes on their racing suit.' : '⭐ Their first letter goes on the gold star on their chest.');
    ['', ...Array.from({length: maxKids - 1}, (_, k) => String(k + 2))].forEach(sfx => {
      const box = document.getElementById('suits' + sfx); if (!box) return;
      const on = sfx === '' || kidOn(+sfx), g = (f.querySelector('input[name="hero' + sfx + '"]:checked') || {}).value || '';
      box.hidden = !(sh && on && g);
      box.querySelectorAll('label').forEach(l => { const fit = !box.hidden && l.dataset.kid.split(' ').includes(g), inp = l.querySelector('input');
        l.hidden = !fit; inp.disabled = !fit; if (!fit) inp.checked = false; });
    });
  }
  function suitMissing(sfx) { return ['superhero', 'race'].includes(document.getElementById('adventure').value) && !f.querySelector('input[name="suit' + sfx + '"]:checked'); }
  const checks = {
    1: () => !v('name') ? "Enter your child's first name." : !/^[\p{L}\p{M}' .-]+$/u.test(v('name')) ? 'Use letters only for the name.'
      : !v('hero') ? 'Choose boy or girl.' : suitMissing('') ? (document.getElementById('adventure').value === 'race' ? 'Choose a racing suit color.' : 'Choose a super suit color.') : kidCheck() || (!v('relationship') ? 'Choose your relationship.' : ''),
    2: () => !v('occasion') ? 'Choose the occasion.' : '',
    3: () => !photoBlob ? 'Add a photo of your child.' : extraMissing() || (!f.elements.consent.checked ? "Please confirm you have permission to use the photos." : ''),
    4: () => !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v('email')) ? 'Enter a valid email address.' : '',
  };
  function kidCheck() {
    for (let i = 2; i <= maxKids; i++) { if (!kidOn(i)) continue; const n = v('name' + i);
      if (!n) return `Enter child ${i}'s first name, or tap Remove.`; if (!/^[\p{L}\p{M}' .-]+$/u.test(n)) return `Use letters only for child ${i}'s name.`;
      if (!(f.querySelector('input[name="hero' + i + '"]:checked'))) return `Choose boy or girl for ${n}.`;
      if (suitMissing(i)) return `Choose a ${document.getElementById('adventure').value === 'race' ? 'racing' : 'super'} suit color for ${n}.`; }
    return '';
  }
  function extraMissing() { for (let i = 2; i <= maxKids; i++) if (kidOn(i) && !extra[i]) return `Add a photo of ${v('name' + i)}.`; return ''; }
  // Next stays greyed out until everything needed on this page is filled in (Joseph, 2026-12-31). A tap still says what is missing.
  const gate = () => { const ok = step > 4 || !checks[step](); next.classList.toggle('off', !ok); next.setAttribute('aria-disabled', ok ? 'false' : 'true'); };
  f.addEventListener('input', () => { err.textContent = ''; gate(); }); f.addEventListener('change', e => { if (/^hero\d?$/.test(e.target.name || '')) suitSync(); err.textContent = ''; gate(); });
  f.message.addEventListener('input', () => document.getElementById('mcount').textContent = f.message.value.length);
  // "Let AI help me write it": writes (or improves) the end message from the name, relationship and occasion
  const aiw = document.getElementById('aiw');
  if (aiw) aiw.addEventListener('click', async () => {
    const label = aiw.textContent; aiw.disabled = true; aiw.textContent = '✨ Writing…';
    const pick = n => (f.querySelector('input[name="' + n + '"]:checked') || {}).value || '';
    const fd = new FormData(); fd.append('name', f.name.value); fd.append('relationship', pick('relationship'));
    fd.append('occasion', pick('occasion')); fd.append('text', f.message.value);
    try {
      const j = await (await fetch('write.php', {method: 'POST', body: fd})).json();
      if (j.ok) { f.message.value = j.text.slice(0, 150); f.message.dispatchEvent(new Event('input')); }
      else alert(j.error || 'Sorry, that did not work. Please try again.');
    } catch (e) { alert('Sorry, that did not work. Please try again.'); }
    aiw.disabled = false; aiw.textContent = label;
  });
  const toJpeg = async file => {
    const bmp = await createImageBitmap(file);
    if (bmp.width < 300 || bmp.height < 300) throw new Error('small');
    const s = Math.min(1, 2000 / Math.max(bmp.width, bmp.height));
    const c = Object.assign(document.createElement('canvas'), { width: Math.round(bmp.width * s), height: Math.round(bmp.height * s) });
    c.getContext('2d').drawImage(bmp, 0, 0, c.width, c.height);
    return await new Promise(r => c.toBlob(r, 'image/jpeg', 0.9));
  };
  document.querySelectorAll('.xphoto').forEach(inp => inp.addEventListener('change', async e => {
    const file = e.target.files[0], i = +inp.dataset.i; if (!file) return; err.textContent = '';
    try { extra[i] = await toJpeg(file); const box = inp.closest('.drop'), t = box.querySelector('img');
      t.src = URL.createObjectURL(extra[i]); t.hidden = false; box.querySelector(':scope > span').hidden = true; gate(); }
    catch (x) { delete extra[i]; err.textContent = x.message === 'small' ? 'That photo is too small. Please use a clearer photo.' : "We couldn't read that photo. Please try a JPG or PNG."; }
  }));
  document.getElementById('photo').addEventListener('change', async e => {
    const file = e.target.files[0]; if (!file) return;
    err.textContent = '';
    try {
      const bmp = await createImageBitmap(file);
      const s = Math.min(1, 2000 / Math.max(bmp.width, bmp.height));
      if (bmp.width < 300 || bmp.height < 300) { err.textContent = 'That photo is too small. Please use a clearer photo.'; return; }
      const c = Object.assign(document.createElement('canvas'), { width: Math.round(bmp.width * s), height: Math.round(bmp.height * s) });
      c.getContext('2d').drawImage(bmp, 0, 0, c.width, c.height);
      photoBlob = await new Promise(r => c.toBlob(r, 'image/jpeg', 0.9));
      const t = document.getElementById('thumb'); t.src = URL.createObjectURL(photoBlob); t.hidden = false;
      document.getElementById('droptext').hidden = true; gate();
    } catch { photoBlob = null; err.textContent = "We couldn't read that photo. Please try a JPG or PNG."; }
  });
  next.onclick = async () => {
    const m = checks[step](); if (m) { err.textContent = m; return; }
    if (step < 4) return show(step + 1);
    next.disabled = true; next.textContent = 'Sending…';
    const fd = new FormData(f); fd.delete('photo'); fd.set('photo', photoBlob, 'photo.jpg');
    for (let i = 2; i <= maxKids; i++) if (kidOn(i) && extra[i]) fd.set('photo' + i, extra[i], 'photo' + i + '.jpg');
    try {
      const r = await fetch('start.php', { method: 'POST', body: fd }), j = await r.json();
      if (!j.ok) throw new Error(j.error || 'Something went wrong.');
      const who = [v('name'), ...[2, 3].filter(i => i <= maxKids && kidOn(i)).map(i => v('name' + i))];
      const all = who.length > 1 ? who.slice(0, -1).join(', ') + ' and ' + who.at(-1) : who[0];
      document.getElementById('donetext').textContent = `Thank you! We're creating ${all}'s free preview now. We'll email it to ${v('email')}, usually within 24 hours.`;
      document.getElementById('donelink').href = j.url; show(5); if (window.mvT) mvT('start');
    } catch (e) { err.textContent = e.message || 'Could not send. Please try again.'; }
    finally { next.disabled = false; if (step === 4) next.textContent = 'Create my free preview'; }
  };
  document.getElementById('privacy').onclick = e => { e.preventDefault(); d.close(); document.querySelector('.faq details').open = true; document.querySelector('.faq').scrollIntoView(); };
})();

// Style preview buttons on the landing page: swap the picture for its 5 s clip (loaded only on tap).
document.querySelectorAll('.styles .play').forEach(b => b.addEventListener('click', () => {
  const m = b.parentElement, img = m.querySelector('img');
  const v = Object.assign(document.createElement('video'), { src: b.dataset.clip, poster: img.src, controls: true, playsInline: true, autoplay: true });
  v.setAttribute('playsinline', ''); m.replaceChildren(v); v.play().catch(() => {});
}));
