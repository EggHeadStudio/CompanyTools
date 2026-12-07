# Legal implementation report — Batch 003

**Date:** 7 December 2026

**Scope:** source, current product flow and existing Batch 002 documents. This report is not a legal opinion, certification or live-host audit.

## Inspected

Reviewed `src/legal.js`, data-flow, release checklist, prior implementation report, development status, responsible-computing evidence, landing page, settings, demo billing/acceptance, auth placeholder, IndexedDB, PDF, payroll templates, OCR, backup/restore, service worker, translation system, static GitHub Pages paths, license and Cloudflare/Stripe integration scaffold. Added a more complete issue-by-issue analysis in `LEGAL_GAP_ANALYSIS.md`.

## Main gaps found

- The selected real seller, jurisdiction, customer type (B2B/B2C), launch markets, support/privacy contact and payment/MoR structure are unknown. The all-rights-reserved source LICENSE identifies a copyright label, not a seller.
- Public/demo prices showed `€/month` despite no purchase price, billing interval, taxes, seller or checkout being active.
- Legal terms did not yet distinguish ordinary cancellation from statutory withdrawal in enough detail. No withdrawal endpoint exists. A client-only record would not be a valid submission/receipt.
- GitHub Pages visitor-processing details and host role/location/retention/transfers are not provable from repository source. There is no configured rights contact or incident workflow.
- Service worker precaches a fixed shell **and** runtime-caches same-origin successful GET requests except paths containing `/api/`; it is not strictly shell-only. Current app has no workspace-data GET route, but this broader scope must be managed.
- No CSP is present in source and production response headers are unverified. EAA scope/exemption depends on owner facts. No independent accessibility or security audit is in evidence.
- ODR platform links must not be used; it was discontinued 20 July 2025.

## Changes implemented

- Updated all legal material to draft version `draft-2026-12-07`; added Consumer Rights & Withdrawal page, revised Terms liability/consumer wording, and updated Company Information with pending fields that do not present invented facts.
- Added central `LEGAL_CONFIGURATION` with blank unknown business details and undecided customer/MoR model.
- Added `src/release-readiness.js`, an explicit `PASS / REVIEW / BLOCKED / N/A` checklist exposed in public and in-app Legal & Privacy. Current overall status is `BLOCKED`; no automated legal-compliance badge is generated.
- Added public `#/withdrawal` information page, reachable from sign-in, legal footer and billing. It clearly states that no request can be submitted or receipt generated. No fake/local withdrawal request is recorded.
- Removed public and in-app `€/month` demo pricing displays. Pricing cards now say “Demo preview / not for sale.” Billing review controls are explicitly local demo review, not contract or GDPR consent; live checkout remains unavailable.
- Added data processing register, services/transfers inventory, consumer-rights/withdrawal implementation contract, responsibility matrix, security/license audit, blockers and detailed gap analysis. Updated Batch 002 report/checklist/data flow/development status and responsible-computing evidence.
- Updated worker cache version and precached release validator module.
- Existing encrypted manual backup, separate-workspace restore, local-only documents, manual payroll limitation, local OCR and no live payments remain intact.

## Tests and verification

- `npm.cmd test`: 32/32 passed.
- `npm.cmd run check`: passed for all JavaScript modules and service worker.
- `python -u tests/browser_in_memory.py`: passed public legal routes and withdrawal page, app release checklist, local review controls, skip-link keyboard focus, document/PDF/backup/OCR flows and mobile layout. Browser harness reported no page errors, no mobile document-width overflow and no legal-page overflow.
- Local HTTP deployment-path check at `/InvoicePico/`: new release-readiness module loaded, service worker controlled the subpath, public consumer-rights route worked after reload/offline, no external requests or page errors were seen, and the 390px mobile withdrawal page had no horizontal overflow. This is a local simulation, not live GitHub Pages validation.
- `git diff --check`: passed; Git reported only Windows LF-to-CRLF normalization notices.
- Tests check legal route inventory/version, blank identity fields, release gate status, withdrawal disclosure, demo prices not looking like an offer, no app upload/tracking/active checkout, and existing backup/document-language behavior. A source/test pass does not prove lawfulness.

## Files and status

Changed code: `src/legal.js`, new `src/release-readiness.js`, `src/app.js`, `sw.js`, `package.json`, `styles.css`, core/browser tests. Docs created: `LEGAL_GAP_ANALYSIS.md`, `PRIVACY_PROCESSING_REGISTER.md`, `THIRD_PARTY_SERVICES_AND_TRANSFERS.md`, `CONSUMER_RIGHTS_AND_WITHDRAWAL.md`, `RESPONSIBILITY_MATRIX.md`, `SECURITY_AND_LICENSE_AUDIT.md`, `COMMERCIAL_RELEASE_BLOCKERS.md`. Updated: `DATA_FLOW_AUDIT.md`, `LEGAL_RELEASE_CHECKLIST.md`, `RESPONSIBLE_COMPUTING_EVIDENCE.md`, `DEVELOPMENT_STATUS.md` and this report.

**Commercial release remains blocked. No live payment, Firebase, Cloudflare or authenticated backend was activated. No commit or push was performed.** Owner inputs and professional review required are itemized in `COMMERCIAL_RELEASE_BLOCKERS.md` and the final handoff.
