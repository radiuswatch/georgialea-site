// Spark Studios home-screen app. Keeps the page shell for when the network drops; everything else
// (sign-in, credits, creations, payments) always goes to the server and is never cached.
const VERSION = 'spark-137';
const SHELL = ['./', 'app.js?v=107', 'rocket.html', 'img/rocket-180.png', 'img/favicon.svg', 'img/apple-touch-icon.png'];
self.addEventListener('install', e => { e.waitUntil(caches.open(VERSION).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== 'GET' || u.origin !== location.origin || /\.php|\/m\/|\/admin\//.test(u.pathname)) return;
  // Network first, so updates show at once; the saved copy is only used when offline.
  e.respondWith(fetch(r).then(res => { if (res.ok && SHELL.some(s => u.href === new URL(s, self.registration.scope).href)) { const c = res.clone(); caches.open(VERSION).then(x => x.put(r, c)); } return res; })
    .catch(() => caches.match(r).then(m => m || caches.match('./'))));
});
