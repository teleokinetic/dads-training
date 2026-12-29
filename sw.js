/* Offline copy. Bump CACHE with every ship so his phone picks up the change.
   Each version lives whole in its own cache and is always served from there, so
   the app opens without waiting for wifi and never mixes two versions. A new
   one is used only once all of it has arrived: at the next launch, or when the
   page asks ('take over') because he came back to it and is on home. */
const CACHE = 'dad-v1.5.0';
const CLIPS = ['turn', 'rock', 'fold', 'bal', 'box', 'machine', 'calf', 'pulldown', 'lowrow', 'incline', 'crunch', 'pushdown', 'curl', 'pull', 'step', 'highrow', 'press', 'carry', 'dogs', 'tread', 'climb', 'bike', 'ellip'];
const CORE = ['./', 'index.html', 'styles.css', 'app.js', 'program.js', 'manifest.webmanifest'];
const REST = ['fonts/barlow-condensed-500.woff2', 'fonts/barlow-condensed-600.woff2', 'icons/icon-180.png', 'icons/icon-192.png', 'icons/icon-512.png', ...CLIPS.flatMap((c) => [`clips/${c}.webp`, `clips/${c}.jpg`, `clips/${c}.mp4`])];
const get = (u) => fetch(new Request(u, { cache: 'reload' }));
const open = () => caches.open(CACHE);

// GitHub stamps every file of a ship with the same time. For the first minutes
// its servers can still hand out some older files: then wait for next time.
async function core(c) {
  const rs = await Promise.all(CORE.map(get)); if (rs.some((r) => !r.ok)) throw new Error('missing file');
  const at = rs.map((r) => Date.parse(r.headers.get('last-modified'))).filter((t) => t), late = Math.max(...at);
  if (at.length && Date.now() - late < 15 * 6e4 && late - Math.min(...at) > 2 * 6e4) throw new Error('half published');
  await Promise.all(rs.map((r, i) => c.put(CORE[i], r)));
}
// Fetches whatever isn't here yet, so a cut-off download carries on where it
// stopped. True when nothing was dropped (a file that doesn't exist is skipped).
async function fill(c) {
  const all = await Promise.all(REST.map(async (u) => { if (await c.match(u)) return true; try { const r = await get(u); if (r.ok) await c.put(u, r); return r.ok || r.status === 404; } catch (e) { return false; } }));
  return all.every(Boolean);
}
self.addEventListener('install', (e) => e.waitUntil((async () => {
  const older = (await caches.keys()).some((k) => k.startsWith('dad-') && k !== CACHE), c = await open();
  const full = await fill(c); if (older && !full) throw new Error('try again next time'); // the version he has still works
  await core(c);
})()));
self.addEventListener('activate', (e) => e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k.startsWith('dad-') && k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('message', (e) => { if (e.data === 'fill') e.waitUntil(open().then(fill)); if (e.data === 'take over') self.skipWaiting(); });
self.addEventListener('fetch', (e) => {
  const u = new URL(e.request.url), root = new URL('./', self.location).pathname;
  if (e.request.method !== 'GET' || u.origin !== self.location.origin || e.request.headers.has('range')) return;
  if (e.request.mode === 'navigate') { if (u.pathname === root || u.pathname === root + 'index.html') e.respondWith(open().then((c) => c.match('index.html')).catch(() => null).then((hit) => hit || fetch(e.request))); return; }
  e.respondWith(open().then((c) => c.match(e.request, { ignoreSearch: true })).catch(() => null).then((hit) => hit || fetch(e.request).then((r) => { if (r.ok) { const k = r.clone(); e.waitUntil(open().then((c) => c.put(e.request, k)).catch(() => {})); } return r; })));
});
