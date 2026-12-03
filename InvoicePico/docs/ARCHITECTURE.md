# InvoicePico — Architecture (v0.9)

## Design principles
1. Privacy: invoices are generated and saved locally. No uploads to InvoicePico servers.
2. Zero recurring platform cost for document usage: GitHub Pages serves JS/CSS/manifest/icons.
3. Business logic in `src/model.js` is independent of DOM and tested with Node built-ins.
4. `src/pdf.js` creates A4 PDF directly from Canvas pages, no third-party runtime dependencies. PDF content is rasterized; export to selectable PDF/UBL is a future production requirement.
5. `src/db.js` uses one IndexedDB object store keyed by workspace ID. Each workspace contains documents, clients, catalog and settings.
6. `src/backup.js` exports a JSON envelope of PBKDF2-SHA256 (240,000 iterations) + AES-256-GCM encrypted workspace data, with random salt and IV per export. Password never leaves the browser and cannot be recovered.
7. App route handling is hash-based (`#/app/...`) to avoid GitHub Pages fallback route failures.
8. Reduced-motion mode disables view transitions and other animations.

## Workflow
`Client / Catalog → Document → Local autosave → PDF → encrypted .ipbackup → manual restore on a second device`.

## Premium design tokens
- Brand: #7c55ee / #9b64ff / #613ce2
- Surface: #f8f8fc and #ffffff
- Ink: #1d1930
- Dark hero: #100e1b
- Motion: document View Transition API, CSS 3D perspective/zoom and keyframe fallback.

## Data retention and privacy
- IndexedDB is per browser, per user profile and per origin. Private mode, browser clearing, or iOS storage eviction may delete it.
- Requesting persistent storage (where available) is a mitigation, not a backup.
- The user must download a backup and protect the passphrase. App does not administer statutory retention.
- No analytics trackers, no remote fonts, no remote UI libraries, no uploads of contacts/documents.
- PWA Service Worker only caches a fixed list of same-origin static app files; no user documents, API responses or personal data.
- `showSaveFilePicker` / directory picker availability varies by browser. Manual download and file import are the cross-browser solution.

## Known technical debt before production
- IndexedDB versioning and dataset migrations need fixtures and tests for 100k+ records, conflict prevention across multiple tabs, and recovery after partial writes.
- Current UI has friendly autosave but no immutable signed/issued document revision log.
- Finance model uses decimal * display currency amount rounded to cents; currencies with 0 or 3 decimal minor units require additional per-currency rounding rules.
- PDF text is rasterized; accessibility, searchable text and structured e-invoice export must be implemented for production country packs.
- Need invoice PDF visual snapshots on iOS Safari and other browsers, large-document stress tests, tax jurisdiction test vectors and accessibility audit.
- Company Tools future products should share a separated authentication/license service without forcing private invoice data to an EggHeadStudio backend.
