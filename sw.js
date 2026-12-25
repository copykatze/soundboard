// Service Worker für die Soundboard-App: macht die App installierbar und offline nutzbar.
// Bei jeder neuen App-Version VERSION erhöhen, dann werden alte Zwischenspeicher gelöscht.
const VERSION = 'soundboard-5.4';
const CORE = ['./', './index.html', './manifest.json', './icon-192.png', './icon-512.png',
              './icon-maskable-512.png', './apple-touch-icon.png', './favicon.png'];
// Fremde Dateien, die einmal geladen und dann aufbewahrt werden (ZIP-Bibliothek, Schrift)
const EXTERNAL = /^https:\/\/(cdnjs\.cloudflare\.com|fonts\.googleapis\.com|fonts\.gstatic\.com)\//;

self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(CORE)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k !== VERSION).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if(req.method !== 'GET') return;
  const url = new URL(req.url);
  // Die App selbst: erst aus dem Netz (damit Updates sofort ankommen), offline aus dem Speicher
  if(req.mode === 'navigate' || (url.origin === location.origin && url.pathname.endsWith('/index.html'))){
    e.respondWith(fetch(req).then(r => {
      const copy = r.clone(); caches.open(VERSION).then(c => c.put('./index.html', copy)); return r;
    }).catch(() => caches.match('./index.html')));
    return;
  }
  // Symbole, Manifest, ZIP-Bibliothek, Schrift: aus dem Speicher, sonst laden und aufbewahren
  if(url.origin === location.origin || EXTERNAL.test(req.url)){
    e.respondWith(caches.match(req).then(hit => hit || fetch(req).then(r => {
      if(r.ok || r.type === 'opaque'){ const copy = r.clone(); caches.open(VERSION).then(c => c.put(req, copy)); }
      return r;
    })));
  }
});
