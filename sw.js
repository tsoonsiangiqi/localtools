// Offline support: cache the site, libraries and the AI model after first use.
const CACHE = 'pdffoto-v8';
const CORE = ['./', 'index.html', 'remove-background.html', 'compress-image.html', 'merge-pdf.html', 'jpg-to-pdf.html',
  'id-photo.html', 'my-files.html', 'assets/idphoto.js', 'assets/convert.js', 'assets/pdftools.js', 'assets/analytics.js', 'image-converter.html', 'assets/specs.json', 'assets/style.css', 'assets/common.js', 'assets/vendor/pdf-lib.min.js', 'favicon.svg', 'manifest.json'];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(CORE)).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET') return;
  const sameOrigin = u.origin === location.origin;
  const heavy = /cdn\.jsdelivr\.net|staticimgly\.com/.test(u.host);
  if (!sameOrigin && !heavy) return; // never touch ads/analytics
  if (sameOrigin) {
    // Network first for pages so updates show up; fall back to cache offline.
    e.respondWith(fetch(e.request).then(r => { const c = r.clone(); caches.open(CACHE).then(x => x.put(e.request, c)); return r; })
      .catch(() => caches.match(e.request, { ignoreSearch: true })));
  } else {
    // Cache first for versioned libraries and model files.
    e.respondWith(caches.match(e.request).then(hit => hit || fetch(e.request).then(r => {
      if (r.ok) { const c = r.clone(); caches.open(CACHE).then(x => x.put(e.request, c)); }
      return r;
    })));
  }
});
