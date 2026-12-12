// Musichi : garde une copie de l'app sur le téléphone pour qu'elle s'ouvre sans internet.
// La page est rechargée depuis le réseau quand il y en a (mises à jour), sinon depuis la copie.
const C = 'musichi-v2-2';
const SHELL = ['./', './index.html', './manifest.json', './logo.svg', './icon-192.png', './icon-512.png', './apple-touch-icon.png', './intro.mp4',
  'https://cdnjs.cloudflare.com/ajax/libs/jsmediatags/3.9.5/jsmediatags.min.js',
  'https://fonts.googleapis.com/css2?family=Unbounded:wght@700;800&display=swap'];
const KEEP = /^(cdnjs\.cloudflare\.com|fonts\.googleapis\.com|fonts\.gstatic\.com)$/;

self.addEventListener('install', e => {
  e.waitUntil(caches.open(C).then(c => Promise.all(SHELL.map(u => fetch(u, { cache: 'no-cache' }).then(r => { if (r.ok) return c.put(u, r) }).catch(() => {})))).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== C).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});

function fromNet(req, timeout) {
  return new Promise((res, rej) => {
    const t = timeout ? setTimeout(() => rej(new Error('lent')), timeout) : 0;
    fetch(req).then(r => { clearTimeout(t); res(r) }, err => { clearTimeout(t); rej(err) });
  });
}

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const u = new URL(req.url);
  const same = u.origin === self.location.origin;
  if (!same && !KEEP.test(u.hostname)) return; // YouTube, Google API, pochettes : toujours en direct
  if (req.mode === 'navigate' || (same && /\.html?$|\/$/.test(u.pathname))) {
    // la page : réseau d'abord (4 s max), sinon la copie
    e.respondWith(fromNet(req, 4000).then(r => {
      if (r.ok) { const cp = r.clone(); caches.open(C).then(c => c.put(req, cp)) }
      return r;
    }).catch(() => caches.match(req, { ignoreSearch: true }).then(r => r || caches.match('./index.html'))));
    return;
  }
  // le reste (icônes, police, lecteur de tags) : la copie tout de suite, mise à jour en arrière-plan
  e.respondWith(caches.match(req).then(hit => {
    const net = fetch(req).then(r => { if (r.ok || r.type === 'opaque') { const cp = r.clone(); caches.open(C).then(c => c.put(req, cp)) } return r }).catch(() => hit);
    return hit || net;
  }));
});
