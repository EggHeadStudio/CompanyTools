/* InvoicePico offline shell. App shell requests refresh from the network and fall back to cache offline. */
const OFFLINE_PRODUCT_NAME = "InvoicePico";
const CACHE = 'invoicepico-shell-v0.9.45';
const SHELL = ['./src/i18n-d1-3-2.js','./src/i18n-d1-3-1.js','./src/workspace-ux.js','./src/i18n-d1-2.js','./src/invoice-payment-ui.js','./src/i18n-payment-ux.js','./src/i18n-c4.js','../CompanyToolsCore/src/v1/index.js','../CompanyToolsCore/src/v1/config.js','../CompanyToolsCore/src/v1/i18n.js','../CompanyToolsCore/src/v1/storage.js','../CompanyToolsCore/src/v1/operations.js','../CompanyToolsCore/src/v1/backup.js','../CompanyToolsCore/src/v1/ui.js','./src/display-branding.js','./src/i18n-display-branding.js','./src/tier-presentation.js','./src/payment-settings-ui.js','./src/i18n-d1-4-1.js','./src/app-config.js','./','./index.html','./styles.css','./manifest.webmanifest','./assets/logo.svg','./assets/icon-180.png','./assets/icon-192.png','./assets/icon-512.png','./assets/fonts/NotoSans-Regular.ttf','./assets/fonts/NotoSans-Bold.ttf','./src/vendor/pdf-lib-1.17.1.min.js','./src/vendor/fontkit-1.1.1.umd.min.js','./src/i18n-c2.js','./src/backup-validation.js','./src/backup-crypto.js','./src/backup-file.js','./src/backup-worker.js','./src/backup-jobs.js','./src/backup-ui.js','./src/storage-health.js','./src/i18n-c1.js','./src/app.js','./src/i18n.js','./src/i18n-extra.js','./src/i18n-generated.js','./src/i18n-a1-public.js','./src/i18n-a2-editor.js','./src/i18n-a3-1.js','./src/i18n-a3-2.js','./src/i18n-b1.js','./src/i18n-b2-1.js','./src/i18n-b2-2.js','./src/i18n-b3-1.js','./src/i18n-b3-2.js','./src/i18n-b3-3-2.js','./src/i18n-b4-1.js','./src/i18n-b4-2.js','./src/i18n-b4-3-1.js','./src/i18n-b4-3-2.js','./src/i18n-b4-4-1.js','./src/recurring-invoices.js','./src/payment-reminders.js','./src/payment-reference.js','./src/payment-code-fi.js','./src/payment-code-epc.js','./src/qrcodegen-nayuki.js','./src/legal.js','./src/release-readiness.js','./src/backup.js','./src/db.js','./src/model.js','./src/pdf.js','./src/ocr.js','./src/stripe.js','./src/icons.js'];

self.addEventListener('install', event => {
  event.waitUntil(caches.open(CACHE).then(cache => cache.addAll(SHELL.map(file => new Request(file, {cache: 'reload'})))).then(() => self.skipWaiting()));
});

self.addEventListener('activate', event => {
  event.waitUntil(Promise.all([
    caches.keys().then(keys => Promise.all(keys.filter(key => key.startsWith('invoicepico-shell-') && key !== CACHE).map(key => caches.delete(key)))),
    self.clients.claim()
  ]));
});

self.addEventListener('message', event => {
  if(event.data?.type === 'SKIP_WAITING') self.skipWaiting();
});

self.addEventListener('fetch', event => {
  const request = event.request;
  const url = new URL(request.url);
  if(request.method !== 'GET' || url.origin !== self.location.origin || url.pathname.includes('/api/')) return;

  event.respondWith((async () => {
    try {
      const response = await fetch(request);
      if(response.ok) {
        try {
          const cache = await caches.open(CACHE);
          await cache.put(request, response.clone());
        } catch { /* A successful network response still works if storage is unavailable. */ }
      }
      return response;
    } catch {
      const cached = await caches.match(request);
      if(cached) return cached;
      if(request.mode === 'navigate') {
        const shell = await caches.match('./index.html');
        if(shell) return shell;
      }
      return new Response(`Offline. Reconnect and reload ${OFFLINE_PRODUCT_NAME}.`, {status: 503, headers: {'Content-Type':'text/plain; charset=utf-8'}});
    }
  })());
});
