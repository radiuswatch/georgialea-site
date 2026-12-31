/* App Planet phone kit (rule 25, Joseph 2026-12-31: "We will use these on every build").
 * Adds to any site: a Share button (the address bar is hidden once a page is saved to the Home Screen) and
 * "Save to your Home Screen" steps at the bottom for iPhone/iPad and Android.
 * Use: <script src="/phone-kit.js?v=1" data-accent="#ea580c" data-name="Stack & Sear" defer></script>
 * Optional: data-ink (button text colour, default white) and data-heading (step headings colour, default the accent).
 * plus, in <head>: <link rel="manifest" href="/manifest.json"> and <link rel="apple-touch-icon" href="/apple-touch-icon.png">.
 * Push notifications are a separate, site-specific part (see movie/push.php, movie/sw.js). */
(function () {
  'use strict';
  if (window.__apPhoneKit) return; window.__apPhoneKit = 1;
  if (/^\/admin/.test(location.pathname)) return;
  var d = document, me = d.currentScript || d.querySelector('script[src*="phone-kit.js"]');
  var accent = (me && me.getAttribute('data-accent')) || '#16a34a';
  var ink = (me && me.getAttribute('data-ink')) || '#fff';          // button text colour (for light accents)
  var heading = (me && me.getAttribute('data-heading')) || accent;  // colour of the iPhone/Android headings
  var name = (me && me.getAttribute('data-name')) ||
    ((d.querySelector('meta[name="apple-mobile-web-app-title"]') || {}).content) ||
    (d.title || 'this site').split(/\s[|·–—-]\s/)[0].trim();
  var standalone = navigator.standalone === true || (window.matchMedia && matchMedia('(display-mode: standalone)').matches);
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };

  var css = d.createElement('style');
  css.textContent =
    '.apk-share{position:fixed;left:14px;bottom:calc(14px + env(safe-area-inset-bottom,0px));z-index:2147483000;display:flex;align-items:center;gap:7px;' +
    'border:0;border-radius:999px;padding:10px 15px 10px 12px;background:' + accent + ';color:' + ink + ';font:600 15px/1 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;' +
    'box-shadow:0 6px 20px rgba(0,0,0,.25);cursor:pointer;-webkit-tap-highlight-color:transparent}' +
    '.apk-share svg{width:18px;height:18px;flex:none}.apk-share:active{transform:scale(.96)}' +
    '.apk-toast{position:fixed;left:50%;bottom:calc(70px + env(safe-area-inset-bottom,0px));transform:translateX(-50%);z-index:2147483001;background:#111827;color:#fff;' +
    'padding:10px 16px;border-radius:10px;font:500 14px/1.3 system-ui,-apple-system,sans-serif;box-shadow:0 6px 20px rgba(0,0,0,.3)}' +
    '.apk-home{box-sizing:border-box;max-width:860px;margin:28px auto 84px;padding:22px 20px;border-radius:18px;background:#fff;color:#1f2937;' +
    'border:2px solid ' + accent + ';font:400 15px/1.5 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;text-align:left}' +
    '.apk-home h2{margin:0 0 6px;font:700 21px/1.25 system-ui,-apple-system,sans-serif;color:#111827;text-align:center}' +
    '.apk-home>p{margin:0 0 14px;text-align:center;color:#4b5563}.apk-cols{display:grid;grid-template-columns:1fr 1fr;gap:16px}' +
    '.apk-cols h3{margin:0 0 6px;font:700 16px/1.3 system-ui,-apple-system,sans-serif;color:' + heading + '}' +
    '.apk-cols ol{margin:0;padding-left:20px}.apk-cols li{margin:4px 0}' +
    '@media (max-width:640px){.apk-cols{grid-template-columns:1fr}.apk-home{margin:22px 12px 84px}}' +
    '@media print{.apk-share,.apk-home{display:none}}';
  d.head.appendChild(css);

  function toast(t) {
    var el = d.createElement('div'); el.className = 'apk-toast'; el.textContent = t; d.body.appendChild(el);
    setTimeout(function () { el.remove(); }, 2200);
  }
  function share() {
    var url = location.href.split('#')[0], data = { title: name, text: name, url: url };
    if (navigator.share) { navigator.share(data).catch(function () {}); return; }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(url).then(function () { toast('Link copied. Paste it anywhere to share.'); },
        function () { window.prompt('Copy this link to share it:', url); });
    } else window.prompt('Copy this link to share it:', url);
  }

  function build() {
    if (d.querySelector('.apk-share')) return;
    var b = d.createElement('button');
    b.type = 'button'; b.className = 'apk-share'; b.setAttribute('aria-label', 'Share this page');
    b.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
      '<path d="M12 3v12"/><path d="M7 8l5-5 5 5"/><path d="M5 12v7a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-7"/></svg><span>Share</span>';
    b.addEventListener('click', share);
    d.body.appendChild(b);

    if (standalone) return;   // already saved to the Home Screen: no need for the steps
    var s = d.createElement('section');
    s.className = 'apk-home'; s.id = 'save-to-home-screen';
    s.innerHTML =
      '<h2>📲 Save ' + esc(name) + ' to your Home Screen</h2>' +
      '<p>One tap brings you back anytime, just like an app.</p>' +
      '<div class="apk-cols">' +
      '<div><h3>iPhone or iPad (Safari)</h3><ol>' +
      '<li>Tap the <b>Share</b> button (the square with an arrow pointing up).</li>' +
      '<li>Scroll down and tap <b>Add to Home Screen</b>.</li>' +
      '<li>Tap <b>Add</b>. Open ' + esc(name) + ' from your Home Screen.</li></ol></div>' +
      '<div><h3>Android (Chrome)</h3><ol>' +
      '<li>Tap the <b>&#8942;</b> menu (three dots) at the top right.</li>' +
      '<li>Tap <b>Add to Home screen</b> (or <b>Install app</b>).</li>' +
      '<li>Tap <b>Add</b>. Open ' + esc(name) + ' from your Home Screen.</li></ol></div>' +
      '</div>';
    d.body.appendChild(s);
  }
  if (d.readyState === 'loading') d.addEventListener('DOMContentLoaded', build); else build();
})();
