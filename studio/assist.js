/* "Ask Sparky": the studio's helper chat. A round button at the bottom right opens a small chat that answers
 * how-to and price questions from the studio's own guides (api.php?a=ask, assist.php). It never makes anything
 * or spends credits. The conversation is kept only in this tab (sessionStorage). */
(() => {
  if (window.__askSpark) return; window.__askSpark = 1;
  const KEY = 'askSpark1', api = (document.currentScript && document.currentScript.dataset.api) || 'api.php';
  const css = `
#askB{position:fixed;right:16px;bottom:calc(16px + env(safe-area-inset-bottom,0px));z-index:45;border:0;border-radius:999px;padding:12px 18px 12px 14px;
 background:linear-gradient(135deg,#2563eb,#7c5cff);color:#fff;font:600 15px/1 system-ui,-apple-system,sans-serif;box-shadow:0 8px 24px rgba(37,99,235,.35);
 display:flex;align-items:center;gap:8px;cursor:pointer}
#askB svg{width:20px;height:20px}
#askP{position:fixed;right:16px;bottom:calc(76px + env(safe-area-inset-bottom,0px));z-index:46;width:min(380px,calc(100vw - 32px));height:min(560px,calc(100vh - 120px));
 background:#fff;color:#0f172a;border-radius:18px;box-shadow:0 20px 50px rgba(15,23,42,.28);display:none;flex-direction:column;overflow:hidden;font:15px/1.45 system-ui,-apple-system,sans-serif}
#askP.on{display:flex}
#askP header{display:flex;align-items:center;justify-content:space-between;padding:12px 14px;background:linear-gradient(135deg,#2563eb,#7c5cff);color:#fff}
#askP header b{font-size:16px} #askP header small{display:block;opacity:.85;font-size:12px;font-weight:400}
#askP header button{background:rgba(255,255,255,.2);border:0;color:#fff;width:32px;height:32px;border-radius:50%;font-size:18px;cursor:pointer}
#askL{flex:1;overflow-y:auto;padding:14px;display:flex;flex-direction:column;gap:10px;background:#f8fafc}
.askM{max-width:85%;padding:9px 12px;border-radius:14px;white-space:pre-wrap;word-wrap:break-word}
.askM.u{align-self:flex-end;background:#2563eb;color:#fff;border-bottom-right-radius:4px}
.askM.s{align-self:flex-start;background:#fff;border:1px solid #e2e8f0;border-bottom-left-radius:4px}
.askM.s a{color:#2563eb}
.askM.w{color:#64748b;font-style:italic}
#askC{display:flex;flex-wrap:wrap;gap:6px;padding:0 14px 10px;background:#f8fafc}
#askC button{border:1px solid #c7d2fe;background:#eef2ff;color:#3730a3;border-radius:999px;padding:6px 10px;font:13px system-ui,sans-serif;cursor:pointer}
#askF{display:flex;gap:8px;padding:10px;border-top:1px solid #e2e8f0;background:#fff}
#askF input{flex:1;min-width:0;border:1px solid #cbd5e1;border-radius:12px;padding:10px 12px;font:16px system-ui,sans-serif}
#askF button{border:0;border-radius:12px;padding:0 14px;background:#2563eb;color:#fff;font:600 15px system-ui,sans-serif;cursor:pointer}
#askF button:disabled{opacity:.5}
.askN{font-size:11px;color:#94a3b8;text-align:center;padding:0 10px 8px;background:#fff}
@media (max-width:520px){#askP{right:8px;left:8px;width:auto;bottom:calc(72px + env(safe-area-inset-bottom,0px));height:calc(100vh - 110px)}}
html[data-theme="dark"] #askP{background:#0f172a;color:#e2e8f0} html[data-theme="dark"] #askL,html[data-theme="dark"] #askC{background:#111827}
html[data-theme="dark"] .askM.s{background:#1e293b;border-color:#334155} html[data-theme="dark"] #askF,html[data-theme="dark"] .askN{background:#0f172a;border-color:#334155}
html[data-theme="dark"] #askF input{background:#1e293b;color:#e2e8f0;border-color:#334155}`;
  const st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);

  const b = document.createElement('button');
  b.id = 'askB'; b.type = 'button'; b.setAttribute('aria-label', 'Ask Sparky, the studio helper');
  b.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/></svg><span>Ask Sparky</span>';
  const p = document.createElement('div');
  p.id = 'askP'; p.setAttribute('role', 'dialog'); p.setAttribute('aria-label', 'Ask Sparky');
  p.innerHTML = '<header><div><b>Ask Sparky</b><small>Questions about the studio, tools and prices</small></div><button type="button" aria-label="Close">×</button></header>'
    + '<div id="askL" aria-live="polite"></div><div id="askC"></div>'
    + '<form id="askF"><input maxlength="600" placeholder="Ask anything about Spark Studios" aria-label="Your question"><button>Send</button></form>'
    + '<div class="askN">Sparky answers from our guides. For account or payment help, <a href="help.html#contact">contact us</a>.</div>';
  document.body.append(b, p);
  const L = p.querySelector('#askL'), C = p.querySelector('#askC'), F = p.querySelector('#askF'), I = F.querySelector('input'), S = F.querySelector('button');
  let hist = []; try { hist = JSON.parse(sessionStorage.getItem(KEY) || '[]'); } catch (e) {}
  const save = () => { try { sessionStorage.setItem(KEY, JSON.stringify(hist.slice(-20))); } catch (e) {} };

  // Plain text in, with the studio's own links made clickable (text is never inserted as HTML).
  const fill = (el, t) => {
    const re = /(help\.html#[a-z0-9-]+|help\.html|https?:\/\/sparkstudiosai\.com[^\s)]*|sparkstudiosai\.com\/[^\s).,]*)/gi;
    let last = 0, m;
    while ((m = re.exec(t))) {
      el.append(t.slice(last, m.index));
      const a = document.createElement('a'); let h = m[0];
      if (/^sparkstudiosai/i.test(h)) h = 'https://' + h;
      a.href = h; a.textContent = m[0]; el.append(a); last = m.index + m[0].length;
    }
    el.append(t.slice(last));
  };
  const add = (role, text, cls) => { const d = document.createElement('div'); d.className = 'askM ' + (cls || (role === 'user' ? 'u' : 's')); fill(d, text); L.append(d); L.scrollTop = L.scrollHeight; return d; };
  const chips = ['How do I create a video from a photo?', 'How much does a talking photo cost?', 'How do credits work?', 'How do I use it in ChatGPT?'];
  const start = () => {
    L.textContent = ''; C.textContent = '';
    add('spark', "Hi! I'm Sparky. Ask me how to create something, what it costs, or where to find a button.");
    hist.forEach(h => add(h.role, h.text));
    if (!hist.length) chips.forEach(c => { const x = document.createElement('button'); x.type = 'button'; x.textContent = c; x.onclick = () => ask(c); C.append(x); });
  };
  async function ask(q) {
    q = (q || '').trim(); if (!q || S.disabled) return;
    C.textContent = ''; add('user', q); I.value = ''; S.disabled = true;
    const w = add('spark', 'Thinking…', 's w');
    try {
      const r = await fetch(api + '?a=ask', { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ q, history: hist.slice(-6) }) });
      const j = await r.json().catch(() => ({}));
      w.remove();
      const t = j.answer || j.error || 'Sorry, I could not answer just now. Please try again.';
      add('spark', t);
      if (j.ok) { hist.push({ role: 'user', text: q }, { role: 'spark', text: t }); save(); }
    } catch (e) { w.remove(); add('spark', 'You seem to be offline. Please try again in a moment.'); }
    S.disabled = false; I.focus();
  }
  F.addEventListener('submit', e => { e.preventDefault(); ask(I.value); });
  const open = on => { p.classList.toggle('on', on); b.setAttribute('aria-expanded', on ? 'true' : 'false'); if (on) { if (!L.childElementCount) start(); setTimeout(() => I.focus(), 50); } };
  b.onclick = () => open(!p.classList.contains('on'));
  p.querySelector('header button').onclick = () => open(false);
  document.addEventListener('keydown', e => { if (e.key === 'Escape') open(false); });
  window.askSpark = q => { open(true); if (q) ask(q); };
})();
