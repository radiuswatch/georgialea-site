// The host's bot check answers background sends (the order form, the tracker) with 409 until the browser has its "humans" cookie;
// the home page is served from cache, so a new visitor never gets it there. Set it here, as the host's own check script does.
try { document.cookie = 'humans_21909=1; path=/; max-age=31536000; SameSite=Lax'; } catch (e) {}
// Emma and Bailey movie order form: 4 steps, photo resized in the browser (also turns iPhone HEIC into JPEG).
(() => {
  const d = document.getElementById('wiz'), f = document.getElementById('f'), err = document.getElementById('err');
  const steps = [...f.querySelectorAll('.step')], next = document.getElementById('next'), back = document.getElementById('back');
  let step = 1, photoBlob = null;
  const show = n => {
    step = n; steps.forEach(s => s.hidden = +s.dataset.step !== n);
    document.getElementById('barfill').style.width = Math.min(n, 4) * 25 + '%';
    next.textContent = n === 4 ? 'Create my free preview' : n === 3 ? 'Next → Your email' : n === 2 ? 'Next → Add a photo' : 'Next → Choose the occasion';
    document.getElementById('actions').hidden = document.getElementById('fine').hidden = n === 5;
    back.style.visibility = n > 1 && n < 5 ? 'visible' : 'hidden'; err.textContent = ''; f.scrollTop = 0; d.scrollTop = 0;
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
    show(1); d.showModal();
  }));
  // The big hero button: straight into the form with the dinosaur adventure (the one the ads show).
  const hg = document.getElementById('heroGo');
  if (hg) hg.addEventListener('click', () => { const c = document.querySelector('.card[data-adv="' + hg.dataset.adv + '"]'); if (c) c.click(); });
  document.getElementById('close').onclick = () => d.close();
  back.onclick = () => step > 1 && show(step - 1);
  const v = n => (f.elements[n]?.value || '').trim();
  const checks = {
    1: () => !v('name') ? "Enter your child's first name." : !/^[\p{L}\p{M}' .-]+$/u.test(v('name')) ? 'Use letters only for the name.'
      : !v('hero') ? 'Choose boy or girl.' : !v('relationship') ? 'Choose your relationship.' : '',
    2: () => !v('occasion') ? 'Choose the occasion.' : '',
    3: () => !photoBlob ? 'Add a photo of your child.' : !f.elements.consent.checked ? "Please confirm you have permission to use this photo." : '',
    4: () => !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v('email')) ? 'Enter a valid email address.' : '',
  };
  f.addEventListener('input', () => err.textContent = ''); f.addEventListener('change', () => err.textContent = '');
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
      document.getElementById('droptext').hidden = true;
    } catch { photoBlob = null; err.textContent = "We couldn't read that photo. Please try a JPG or PNG."; }
  });
  next.onclick = async () => {
    const m = checks[step](); if (m) { err.textContent = m; return; }
    if (step < 4) return show(step + 1);
    next.disabled = true; next.textContent = 'Sending…';
    const fd = new FormData(f); fd.delete('photo'); fd.set('photo', photoBlob, 'photo.jpg');
    try {
      const r = await fetch('start.php', { method: 'POST', body: fd }), j = await r.json();
      if (!j.ok) throw new Error(j.error || 'Something went wrong.');
      document.getElementById('donetext').textContent = `Thank you! We're making ${v('name')}'s free preview now. We'll email it to ${v('email')}, usually within 24 hours.`;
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
