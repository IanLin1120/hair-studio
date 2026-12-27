/* 網頁版離線支援：優先用最新版，連不上或超過 6 秒就用上次存好的。版本清單與 APK 直接走網路 */
const C = 'hs-web-2', PAGE = './';
self.addEventListener('install', e => { self.skipWaiting(); e.waitUntil(caches.open(C).then(c => c.addAll([PAGE, 'manifest.webmanifest', 'icon-180.png', 'icon-192.png', 'icon-512.png']))); });
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x.startsWith('hs-web-') && x !== C).map(x => caches.delete(x)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const q = e.request, u = new URL(q.url), base = new URL('./', self.location).pathname; if (q.method !== 'GET' || u.origin !== location.origin) return; const n = u.pathname.slice(base.length);
  const put = (k, r) => { if (r.ok) { const c = r.clone(); e.waitUntil(caches.open(C).then(x => x.put(k, c))); } return r; };
  if (q.mode === 'navigate' && (n === '' || n === 'index.html')) { const net = fetch(q).then(r => put(PAGE, r)); net.catch(() => {});
    e.respondWith(caches.match(PAGE).then(old => old ? Promise.race([net.catch(() => old), new Promise(r => setTimeout(() => r(old.clone()), 6000))]) : net)); return; }
  /* 頭模與臉部偵測檔：用過一次就留著，之後離線可用 */ if (/^(m|r)\//.test(n)) { e.respondWith(caches.match(q).then(o => o || fetch(q).then(r => put(q, r)))); return; }
  if (/^(icon-\w+\.png|manifest\.webmanifest|hairstyles\.json)$/.test(n)) e.respondWith(fetch(q).then(r => put(n, r)).catch(() => caches.match(n)));
});
