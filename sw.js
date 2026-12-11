// Pixeleon offline cache. The game is one file with everything inlined, so caching a handful of files makes it work offline.
// Strategy: answer from the cache at once, and refresh the cache from the network in the background (stale-while-revalidate),
// so an update shows up on the next launch. Bump VERSION to drop old caches.
const VERSION = 'pixeleon-v3';
const FILES = ['./', 'index.html', 'manifest.webmanifest', 'privacy.html', 'terms.html', 'icons/icon-192.png', 'icons/icon-512.png', 'icons/maskable-512.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(FILES)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k !== VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== location.origin) return;
  const net = fetch(req).then(res => {
    if (res && res.ok) { const copy = res.clone(); caches.open(VERSION).then(c => c.put(req, copy)); }
    return res;
  });
  e.respondWith(caches.match(req, { ignoreSearch: true }).then(hit => hit || net));
  e.waitUntil(net.then(() => {}, () => {})); // keep the worker alive for the background refresh; offline is fine
});
