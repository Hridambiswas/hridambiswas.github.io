// Keeps the models, pictures and voices on the visitor's machine, so they are downloaded once. Change the number when one of those files changes (also in app/utsuro.js).
const KEEP = 'files-1';
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(n => n.startsWith('files-') && n !== KEEP).map(n => caches.delete(n)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => { const u = new URL(e.request.url); if (e.request.method !== 'GET' || u.origin !== location.origin || !/^\/(utsuro|city|people|katana|ui)\//.test(u.pathname)) return; e.respondWith(caches.open(KEEP).then(c => c.match(u.pathname)).then(r => r || fetch(e.request)).catch(() => fetch(e.request))); });
