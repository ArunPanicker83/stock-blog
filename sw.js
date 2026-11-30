/* InvestPulse offline support: pages network-first (always fresh when online, last copy offline);
   fonts, logos and icons cache-first. Third-party requests (e.g. TradingView) are never touched. */
const CACHE = 'ipulse-v1';
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(['/', '/fonts/fonts.css', '/favicon.svg'])).catch(() => {})); self.skipWaiting(); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== 'GET' || u.origin !== location.origin) return;
  const asset = /^\/(fonts|logos|icons)\//.test(u.pathname) || u.pathname === '/favicon.svg';
  if (asset) {
    e.respondWith(caches.match(r).then(hit => hit || fetch(r).then(res => { if (res.ok) { const cp = res.clone(); caches.open(CACHE).then(c => c.put(r, cp)); } return res; })));
    return;
  }
  e.respondWith(fetch(r).then(res => { if (res.ok && (r.mode === 'navigate' || u.pathname.endsWith('.html') || u.pathname.endsWith('/'))) { const cp = res.clone(); caches.open(CACHE).then(c => c.put(r, cp)); } return res; })
    .catch(() => caches.match(r, { ignoreSearch: true }).then(hit => hit || caches.match('/'))));
});
