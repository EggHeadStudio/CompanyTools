# Release Closure C.1 — local data reliability

## Status

**Scoped local engineering acceptance: COMPLETE / PASS.** Verified 2026-12-15. This is not a commercial-launch, live-deployment or physical-device approval.

Scope: storage-health visibility, committed-write status, failure retention/retry, stale-save protection, connection lifecycle and read-only diagnostics in the existing local-first application. No C.2 migration or backup format redesign was started. No Git commit or push was performed.

## Baseline and implementation

The B.4.4.2 baseline used database `invoicepico-local-v1`, schema version 1 and one `workspaces` object store. Financial operations already used single-workspace transactions and operation-specific idempotency. Generic saves could replace newer documents/settings; autosave cleared pending state early and `flushSave()` swallowed failures. The old editor success indicator did not reliably express transaction completion.

C.1 adds:

- `src/storage-health.js`: shared session metadata, independent Storage API capability checks, approximate origin usage/quota, explicit persistence requests, save states, connection state and read-only integrity inspection.
- `src/db.js`: transaction completion/abort tracking, safe open/blocked/version-change/closed-connection handling, a reversible storage probe, optional workspace revision metadata, bounded baseline merges and protected financial links. The IndexedDB schema remains version 1.
- `src/app.js`: compact Settings → Data & Storage, header/editor save indicators, retained dirty state, failure actions, deliberate discard confirmation, encrypted export through the existing implementation and honest backup-preparation timestamps.
- Payment-reference reservation now flushes pending edits and reconciles the committed workspace revision. This prevents a later save from conflicting with the same tab's own successful reference allocation.
- `src/model.js`: import sanitation discards the old origin's local concurrency revision when creating the existing new workspace copy. Financial/document identities and the encrypted container format are unchanged.
- `src/i18n-c1.js`: 40 fully populated C.1 phrases in all 23 locales, with one pre-existing catalog key reused. The merged catalog has **1,124 keys per locale**.
- Service-worker shell **v0.9.33**, including both new modules for offline use.

The detailed [local storage reliability model](LOCAL_STORAGE_RELIABILITY_MODEL.md) documents data locations, autosave versus explicit saves, transaction semantics, origin boundaries, recovery and known limits.

## Save, failure and stale-tab semantics

“Saved locally” follows a completed browser transaction. Queueing a request, starting debounce, clicking Save or receiving request success does not establish completion. New edits arriving during a pending write remain dirty and are rebased onto the committed snapshot. Failed status transitions restore the visible prior document status.

Quota/abort/security/version/connection failures retain workspace edits in memory and submitted form values in the DOM where possible. Retry does not create an independent financial operation. Customer/catalog retries keep their record identity; payment, credit, reminder and recurring transactions retain existing operation IDs. There is no infinite retry, database reset, automatic repair or origin transfer.

Generic writes compare revisions inside the same read/write transaction. Independent record/metadata changes can merge from a bounded baseline. Overlapping changes, expired baselines, newly introduced document-number collisions and stale resurrection of deleted workspaces fail for review. Stored payment, credit, reminder and recurring histories remain authoritative. Generic saves cannot remove protected source documents or alter financial fields with linked financial events.

Database `versionchange` closes the old connection. Blocked requests terminate with guidance rather than silently waiting forever; late connections are closed. Failed/closed connections can be retried deliberately. A database with a genuinely newer schema is not downgraded or recreated.

## Storage, diagnostics and backup meanings

Persistence is requested only through a user action. The service distinguishes already granted, granted, denied/not granted, unsupported and unknown/error outcomes. Lack of persistence does not block ordinary use. The actual isolated Chromium test returned **not granted → denied**; grant/unsupported/exception branches use explicit controlled mocks. No physical Safari/Firefox permission outcome is claimed.

Usage and quota are approximate values for the entire origin, including shell caches and other same-origin tools. Missing/zero/invalid values remain unknown; percentages are bounded and calculated only with valid quota. The 85% warning advises review and encrypted backup, without deleting anything or claiming imminent data loss. A failed recheck clears previously successful readability instead of displaying stale capability evidence.

Explicit integrity checks inspect IDs, supported types/numbers/currencies, basic numeric values, quote/credit relationships, payment and credit reversals, reminder sources, workspace/currency links, recurring versions, duplicate periods and generated-invoice backlinks. Reports contain issue codes, counts and limited IDs, never automatic repairs. Fixtures prove input JSON remains unchanged. A failed inspection replaces a previous clean result with an unavailable result and unknown coverage, rather than continuing to display the old clean result. This is not a certified accounting audit, bank reconciliation, legal validation or exhaustive historical snapshot verification. Unsupported/malformed structures can require review or prevent inspection.

“Last encrypted backup prepared” records locally observed preparation of an encrypted export. It does not prove that the file was kept elsewhere or can be restored. Legacy timestamps are not promoted to that evidence. The existing PBKDF2/AES-GCM container and backup workflow remain in place. IndexedDB remains the existing browser-profile database; C.1 does not introduce encryption at rest for that database. Session export includes the in-memory workspace; a never-submitted form still needs to be retained/reviewed on the open page. No plaintext fallback backup, telemetry, remote logging, credentials in storage, or business data in service-worker caches was added.

## Verification evidence

Tests use isolated browser contexts and synthetic data; failure injection does not touch the user's browser profile.

| Check | Result |
|---|---|
| Node unit tests | **143/143 PASS**; 13 C.1 tests plus the 130-test baseline |
| Static module checks | PASS (`npm.cmd run check`) |
| Whitespace/error check | PASS (`git diff --check`) |
| Data & Storage layout | **552 PASS**: 3 plans × 23 locales × 8 widths |
| Unsaved/failure/conflict/unavailable states | **92 PASS**: 4 states × 23 locales |
| Additional localized state rendering | **322 PASS**: 14 states × 23 locales at 390px; controlled permission/estimate variants |
| Actual IndexedDB failure injection | PASS: synchronous quota exception, real transaction abort, retained editor/form values and safe retry |
| Financial failure injection | PASS: payment, reminder, recurring generation, quote conversion and credit creation leave stored workspace unchanged; failed credit application creates no phantom event |
| Idempotency | PASS: repeated payment operation stores one event |
| Multi-tab | PASS: conflicting document edit rejected; independent metadata merge preserves newer document/payment history |
| Deleted workspace | PASS: a stale revision cannot recreate it |
| Connection lifecycle | PASS: actual blocked upgrade, versionchange close, VersionError reporting and closed-connection retry in isolated profiles |
| Read-only diagnostics | PASS: combined positive historical fixture, independently corrupted relationships, encrypted backup round trip and no input mutation |
| Full A/B browser regression runner | **25/25 PASS**; final affected UI/storage suites also rerun successfully |

The eight widths are **320, 375, 390, 430, 768, 1024, 1440 and 1920px**. The C.1 matrix reports no horizontal overflow or page errors. Locale coverage: en, fi, et, sv, nb, da, de, es, tr, fr, it, nl, pl, pt-PT, pt-BR, uk, cs, sk, hu, ro, el, lt and lv. Simple, Advanced and Entrepreneur use the same reliability controls.

Evidence:

- [C.1 browser acceptance](evidence/c1/browser-acceptance.json)
- [Localized state results](evidence/c1/localized-state-results.json)
- [Unit/static results](evidence/c1/unit-static-results.json)
- [A/B regression execution](evidence/c1/regression-results.json)
- [Final affected UI checks](evidence/c1/final-ui-regressions.json), [modal checks](evidence/c1/final-modal-regression.json) and [storage checks](evidence/c1/final-storage-regressions.json)
- [Pagination regression measurements](evidence/c1/pdf-pagination-regression.json)
- [Finnish mobile panel](evidence/c1/storage-mobile-fi.png)

Performance is measured on synthetic local fixtures, not a device-wide guarantee. The final sample measured health/integrity at 21/3 ms for 25 records, 70/7 ms for 1,000 records, 321/180 ms for 10,000 records. Measurements include a run alongside another browser suite; the exact values are recorded in the browser evidence. Checks yield periodically during larger inspections; there is no continuous scan.

### Regression adjustments and defects found

The existing localization snapshot now waits for asynchronous health inspection before taking its baseline. Dirty customer/catalog modal tests explicitly confirm deliberate discard and verify the localized prompt. The payment-reference issuance test waits for the committed issued state and verifies no enabled generation action remains; a rendered issued view may remove that action. Quote locking assertions now wait for the committed rendered state. The concurrent reference fixture inserts each new document before allocating its next number, so it no longer constructs three identical document numbers. Existing financial, localization and preservation assertions remain enabled.

The final UI checks also cover unsaved Settings fields through theme/logo actions, Escape without an open modal and cancelled navigation. Applying reviewed OCR fields now clears form-dirty state only after the committed write and propagates save failures.

The tests found and closed premature save-state clearing, swallowed flush failures, duplicate abort cleanup, stale localized panel headings/labels and the reference-reservation revision reconciliation defect. Failure injection also verified that a failed issuance remains a draft in both the editor and database.

## Required acceptance matrix

| Area | Result |
|---|---|
| IndexedDB availability detection | PASS |
| Storage health service | PASS |
| Persistent-storage capability | PASS |
| Explicit persistence request | PASS — actual deny; other outcomes controlled |
| Quota estimate handling | PASS |
| Accurate save-state tracking | PASS |
| Write failure detection | PASS |
| Unsaved-change preservation | PASS — session/DOM and navigation checks |
| Safe save retry | PASS |
| Transaction-abort protection | PASS |
| Multi-tab stale-save protection | PASS |
| Database version-change handling | PASS |
| Read-only integrity diagnostics | PASS — documented supported checks |
| Non-destructive failure recovery | PASS |
| Backup-status guidance | PASS |
| No plaintext data leakage | PASS — no new plaintext persistence/network path; existing encryption tests |
| Existing financial events preserved | PASS - transaction/merge/backup fixtures and full relevant B regressions |
| Three subscription tiers | PASS |
| 23-locale interface coverage | PASS — scoped C.1 matrix and catalog validation |
| Encrypted backup regression | PASS - C.1 and existing aggregate workflows |
| Offline/PWA | PASS - C.1 offline reload, module cache and `/CompanyTools/InvoicePico/` update/retention checks |
| Responsive browser acceptance | PASS — isolated browser emulation |
| Full relevant B-phase regressions | PASS |

## Limits and C.2 boundary

Browser transaction completion is not proof of physical disk durability, an external backup, or survival after device loss, explicit site-data clearing or sudden process failure. Native leave-page protection is best effort. Session-only failure metadata and last-write timestamps are not durable audit evidence. Bounded baselines deliberately reject stale writes when a safe merge cannot be established.

Browser tests do not constitute physical iOS/Android, native-speaker, banking-app, print-reader or live GitHub Pages acceptance. The historical B-phase 7,544-case global matrix is not relabeled as a newly rerun C.1 global matrix; C.1 adds the explicit scoped cases above and reruns the listed A/B workflows.

The GitHub Pages development origin and a future custom Cloudflare hostname have separate browser storage. Relative application paths work under `/CompanyTools/InvoicePico/`; redirects and repository publication cannot transfer IndexedDB. C.2 still owns independently verified encrypted backup portability, guided recovery/import review, backup version/format redesign and explicit origin migration. Cloud hosting/authentication, Stripe, cloud backups, synchronization and new financial workflows remain outside C.1. Canonical legal contract bodies were not changed.
