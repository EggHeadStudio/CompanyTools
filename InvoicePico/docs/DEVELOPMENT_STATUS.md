# InvoicePico development status

**Last updated:** 7 December 2026

## Batch 004 implementation status

- Replaced the optional native `TextDetector` path with a same-origin Tesseract.js 7.0.0 worker/core and local English, Finnish, Estonian, Swedish, German, French, Spanish and Turkish models. Assets total about 40.9 MB and include upstream license notices and `assets/tesseract/SHA256SUMS.txt`.
- Smart Scan now has explicit camera start/capture/stop, image upload/drop, rotation, crop controls, OCR-language choice, paste/manual entry, deterministic field suggestions and a review-before-save form. Labeled seller/buyer invoice blocks can be selected. Physical-device camera behavior remains untested.
- Added centralized demo-plan branding capabilities; Advanced and Entrepreneur have local logo/accent controls, Entrepreneur has size/placement and workspace-accent controls. PDF snapshots capture plan/style and Simple uses seller-name header plus subtle product footer.
- Workspace migration initializes brand settings and snapshots legacy documents before future edits. Existing encrypted backups already serialize the workspace object, so branding and document snapshots remain in the backup.
- Batch 004 **is not fully complete**: the interface is not translated across all 23 locales; signature editor/rendering, direct scan-to-open-document application, and complete PDF template/visual QA remain unfinished. See the dedicated reports for specifics.

## Batch 003 implementation

- Eight English canonical legal-information drafts, now `draft-2026-12-07`; details, rights limitations, consumer withdrawal and ordinary cancellation are separated.
- Public Legal & Privacy pages and app settings route remain directly addressable through hash URLs and GitHub Pages project subpath.
- Public consumer withdrawal/cancellation information route is available at `#/withdrawal`; it makes clear that there is no contract, request endpoint or receipt service in the demo.
- Demo prices no longer show an assumed euro/month offer; card labels say “Demo preview / not for sale.” Billing page explicitly states no price, purchase, trial, renewal, checkout or live subscription.
- New central `LEGAL_CONFIGURATION` holds blank legal identity and commercial choices. Release checklist returns `BLOCKED`, `REVIEW`, `PASS` or `N/A`; it is a risk tracker, not certification.
- Local “document review” acknowledgement remains editable preview-only data. It is not consent, contract acceptance, payment entitlement or secure evidence.
- Added consumer-rights/withdrawal, privacy processing, third-party/transfer, responsibility, security/license, commercial blocker and legal gap documents. Updated prior data-flow, checklist, environmental evidence and this status.
- Stripe, Firebase and Cloudflare remain inactive; no live payment or mandatory backend introduced.

## Test status

- `npm.cmd test`: 38/38 passed.
- `npm.cmd run check`: passed across all JS modules and service worker.
- `python -u tests/browser_in_memory.py`: passed public legal routes and withdrawal page, app release checklist, local review controls, keyboard skip link, document/PDF/backup/OCR flows and mobile layout. No page errors or mobile/legal horizontal overflow.
- Local HTTP deployment-path check at `/InvoicePico/`: new release-readiness module loaded; service worker controlled the subpath; public consumer-rights route worked after reload/offline; no external requests/page errors; mobile withdrawal page had no horizontal overflow. This does not verify the live GitHub deployment.
- `git diff --check`: passed; only Windows line-ending normalization notices were reported.
- Local synthetic image OCR run in desktop Chromium through `/InvoicePico/` recognized “Northstar Design Oy” using the bundled English model and produced an editable contact review form. This manual one-run check is not a permanent automated OCR image test.
- These tests cover software behavior only and do not establish legal compliance.

## Existing product language status

- Interface language preference is shared across landing page and application; default and per-document languages stay independent.
- There are 23 locale options, but every view is not fully translated. Common labels are broadly translated; remaining interface copy falls back to English.
- Legal clauses are canonical English drafts; the UI informs readers when the selected interface language differs. No reviewed translation is designated authoritative.

## Release status

**Blocked for commercial release.** Seller identity, B2B/B2C model, target territories, provider processing facts, actual support/privacy channels, payment/MoR roles, server-verified contract evidence, cancellation/withdrawal service and qualified legal review remain unresolved. See `COMMERCIAL_RELEASE_BLOCKERS.md`.

## Technical limits

This work did not test the live GitHub deployment, hosting logs/headers, iOS/Safari storage, real PWA installation, production payments, physical-device camera use, all OCR models on target devices, cross-device backup across all browsers, or screen-reader use. `sw.js` has runtime same-origin GET caching beyond its precache list; no workspace API currently exists, and sensitive GET APIs must be excluded before introduction. Future integrations require renewed data-flow, security and legal review.

