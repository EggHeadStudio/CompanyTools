# InvoicePico — architecture overview (C-phase)

Current evidence: [C.4](RELEASE_CLOSURE_C_4_REPORT.md), [C-phase acceptance](RELEASE_CLOSURE_C_FINAL_ACCEPTANCE.md), [Core architecture](COMPANYTOOLSCORE_ARCHITECTURE.md). Serve the repository root; the app imports sibling Core v1 modules. Current shell: v0.9.36. Core: 1.0.0. Database: `invoicepico-local-v1`, schema 1.

## Design principles
1. Privacy: invoices are generated and saved locally. No uploads to InvoicePico servers.
2. Zero recurring platform cost for document usage: GitHub Pages serves JS/CSS/manifest/icons.
3. Business logic in `src/model.js` is independent of DOM and tested with Node built-ins.
4. `src/pdf.js` retains the A4 layout renderer and exports selectable/searchable Unicode text using locally vendored pdf-lib/fontkit and Noto Sans. Structured e-invoicing and PDF/A/PDF/UA certification are not provided.
5. `src/db.js` uses one IndexedDB object store keyed by workspace ID. Each workspace contains documents, clients, catalog and settings.
6. `src/backup.js` retains the C.2 app-owned v2 profile: PBKDF2-SHA256 (600,000 iterations), AES-256-GCM, authenticated header and encrypted manifest. Original v1 (240,000 iterations) remains readable. Verification is separate from explicit atomic new-workspace restore. Passwords are not persisted or uploaded; keeping the file/password remains the user's responsibility.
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
- C.1–C.4 cover current schema-1 commits, tab conflicts, atomic rollback and recovery with isolated fixtures. A future schema migration or much larger dataset needs its own migration/scale acceptance; no 100,000-record claim is made.
- Issued appearance/data snapshots and append-only financial history are present. They are not a cryptographically signed accounting audit log or proof of historical truth.
- Preserve existing supported-currency calculations. Any new currency rounding or jurisdiction-specific accounting rules require explicit design, independent vectors and regression acceptance.
- Searchable/selectable Unicode PDF is implemented locally. Structured e-invoicing, PDF/A/PDF/UA certification and production accessibility remain separate future requirements.
- Current local tests cover long-document pagination and 25/1,000/10,000-record workloads. Actual iOS Safari/Firefox/WebKit, physical devices, assistive technology and qualified jurisdiction review remain external acceptance gaps.
- Production authentication/licensing is future D-phase work. Shared Core namespaces are not authorization and must not silently enable document uploads or cross-app data sharing.
