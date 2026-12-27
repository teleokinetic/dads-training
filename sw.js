/* Offline shell. Bump CACHE with every ship so his phone picks up the change. */
const CACHE = 'dad-v1.0.0';
const CLIPS = ['turn', 'rock', 'fold', 'bal', 'box', 'bridge', 'pivot', 'hinge', 'split', 'carry'];
const CORE = ['./', 'index.html', 'styles.css', 'app.js', 'program.js', 'manifest.webmanifest'];
const REST = ['fonts/barlow-condensed-500.woff2', 'fonts/barlow-condensed-600.woff2', 'icons/icon-180.png', 'icons/icon-192.png', 'icons/icon-512.png', ...CLIPS.flatMap((c) => [`clips/${c}.webp`, `clips/${c}.jpg`, `clips/${c}.mp4`])];
const fresh = (u) => new Request(u, { cache: 'reload' });
self.addEventListener('install', (e) => e.waitUntil(caches.open(CACHE).then(async (c) => { await c.addAll(CORE.map(fresh)); await Promise.allSettled(REST.map((u) => c.add(fresh(u)))); }).then(() => self.skipWaiting())));
self.addEventListener('activate', (e) => e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k.startsWith('dad-') && k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== self.location.origin || e.request.headers.has('range')) return;
  if (e.request.mode === 'navigate') { e.respondWith(fetch(e.request).catch(() => caches.match('index.html'))); return; }
  e.respondWith(caches.match(e.request).then((hit) => hit || fetch(e.request).then((r) => { if (r.ok) { const k = r.clone(); caches.open(CACHE).then((c) => c.put(e.request, k)); } return r; })));
});
