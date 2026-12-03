/* InvoicePico: same-origin offline application shell; never caches API requests, credentials or user documents. */
const CACHE = 'invoicepico-shell-v0.9.0';
const SHELL = ['./','./index.html','./styles.css','./manifest.webmanifest','./assets/logo.svg','./assets/icon-192.png','./assets/icon-512.png','./src/app.js','./src/backup.js','./src/db.js','./src/model.js','./src/pdf.js','./src/ocr.js','./src/stripe.js','./src/icons.js'];
self.addEventListener('install', event => {event.waitUntil(caches.open(CACHE).then(cache => cache.addAll(SHELL)).then(() => self.skipWaiting()));});
self.addEventListener('activate', event => {event.waitUntil(Promise.all([caches.keys().then(keys => Promise.all(keys.filter(k=>k!==CACHE).map(k=>caches.delete(k)))),self.clients.claim()]));});
self.addEventListener('fetch', event => {
  const request = event.request;
  if(request.method!=='GET'|| new URL(request.url).origin!==self.location.origin || new URL(request.url).pathname.includes('/api/')) return;
  event.respondWith(caches.match(request).then(hit=>hit || fetch(request).then(response => {if(response.ok){const copy=response.clone(); caches.open(CACHE).then(cache=>cache.put(request,copy));} return response;})));
});
