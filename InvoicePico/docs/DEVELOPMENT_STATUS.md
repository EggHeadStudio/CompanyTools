# Development status

## Implemented in this batch

- Seven English canonical legal-information drafts, versioned and marked for legal review.
- Public Legal & Privacy routes and footer; in-app Legal & Privacy section from Settings.
- Factual local-first storage, backup, billing preview and host-log disclosures based on `DATA_FLOW_AUDIT.md`.
- Lightweight by Design landing section with qualified, non-quantified claims.
- Subscription review controls and local-only, non-tamper-resistant test acknowledgment record. Payment remains disabled.
- Last successful backup status on the backup screen; restore remains a new-workspace operation.
- Legal UI titles translated in the current 23 locale dictionaries; legal clauses remain in canonical English unless reviewed translations are supplied.
- 31 automated tests and JavaScript/service-worker syntax checks pass; local GitHub Pages subpath simulation, real IndexedDB, service worker/offline legal route and desktop/mobile legal layouts were checked.

## Existing product language status

- The Interface Language preference is shared across the landing page and application, while default and per-document languages stay independent.
- The application has 23 locale options, but full translations of every public and authenticated screen are not complete. Common labels are translated broadly and Finnish has additional partial coverage; untranslated interface copy falls back to English.
- Legal document content remains English by design until reviewed translations exist. The selected invoice/document language never changes legal text.

## Release status

**Not ready for commercial release.** Legal identity placeholders and hosting/payment processing facts remain unresolved; documents need review by a qualified professional familiar with Finnish/EU software contracts and privacy law. See `LEGAL_RELEASE_CHECKLIST.md`.

## Technical limits

Source review and local tests do not verify live GitHub Pages traffic and provider processing, actual browser/OS OCR behavior, cross-device backup workflows, iOS/Safari persistence, or PWA installation. Future Stripe/Firebase/Cloudflare integration requires a fresh data-flow audit, updated privacy notice and provider agreements before activation. Full non-English legal translations are not provided or treated as authoritative.
