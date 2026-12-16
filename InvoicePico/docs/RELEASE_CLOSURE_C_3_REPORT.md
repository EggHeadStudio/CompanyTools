# Release Closure C.3 — CompanyToolsCore foundation

**Acceptance date:** 16 December 2026, Europe/Helsinki.  
**Result:** COMPLETE for scoped local engineering acceptance. C.4 was not started. No Git commit, push or live deployment was performed.

## Baseline and actual implementation

The initial worktree was clean at C.2 commit `420280c50844bed210f21e6df5caf33d9210cb80`. Relevant B-final/C.1/C.2 reliability, format, compatibility and development-status reports were reviewed against the implementation. A fresh pre-integration run passed **156/156 Node tests**, static checks, C.1 storage acceptance, C.2 real-file recovery, two-origin migration and atomic/legacy/performance tests. Initial startup/navigation/localization/health/offline measurements were captured before app integration. [Baseline evidence](evidence/c3/baseline-results.json), [initial measurements](evidence/c3/performance-baseline.json).

InvoicePico uses native ES modules with relative imports and no browser bundler/framework. Existing local PDF dependencies remain pdf-lib 1.17.1 and fontkit 1.1.1 plus local Noto Sans fonts. The old Pages assembler copied only the selected app tree, so sibling Core imports required an explicit publishing change.

**CompanyToolsCore 1.0.0** now supplies seven versioned runtime modules in `CompanyToolsCore/src/v1/`: explicit barrel, configuration, localization, storage, operations, backup contract and escaped-text UI primitive. The Core package is private and has zero runtime dependencies. It has no application imports, database open, registration, permission prompt, global state manager or import-time I/O.

InvoicePico actually consumes:

- Validated application identity/configuration, including its unchanged 23 native language definitions and existing database/backup identities.
- Translation lookup/interpolation and language negotiation/metadata helpers, through its existing public i18n API. Its 1,161 application phrases remain app resources.
- Storage capability checks, estimate normalization, explicit persistence handling and error classification, through C.1's existing health service.
- Identical shared HTML text escaping in both app and backup-review markup.
- The application-owned backup adapter declaration and a shared cancellable operation for the no-worker fallback. The C.2 worker/crypto implementation remains local to InvoicePico.

The [architecture inventory](COMPANYTOOLSCORE_ARCHITECTURE.md) classifies reusable, coupled, application-specific, security-critical and better-unchanged components. The [public API contract](COMPANYTOOLSCORE_API_CONTRACT.md) documents all exports, failures/side effects, adapter ownership and the `1.x` compatibility policy. The [integration guide](COMPANYTOOLSCORE_INTEGRATION_GUIDE.md) and [Core README](../../CompanyToolsCore/README.md) show how another tool could consume it without importing invoice resources.

## Conservative boundaries and compatibility

No financial calculations, transaction semantics, quote conversion, reminders, recurring schedules, reference generation, Swedish OCR, Finnish barcode, EPC QR, signature geometry, PDF pagination, prices, legal contracts or regulatory evidence semantics were moved into Core or changed. Nine protected financial/PDF/backup source modules match C.2 by SHA-256 after newline normalization. [Source comparison](evidence/c3/protected-source-comparison.json).

IndexedDB remains **`invoicepico-local-v1`, schema 1, `workspaces`**. Only the location of its identity constants changes: the adapter reads them from app configuration. All transactions/revision merges/idempotency and final-commit status remain app-controlled. No data migration, renaming or automatic workspace rewrite was introduced.

Crypto extraction was deliberately rejected: its wire-format/manifest/domain-validator coupling makes moving it unnecessary risk for this release. V1 retains PBKDF2-SHA-256 240,000 iterations/AES-256-GCM; v2 retains 600,000 iterations, exact authenticated header semantics and manifest validation. No backup format/version/profile/validator change was made. Independent Node decryption, frozen v1 import, real v2 export/verify/new-workspace restore and exact history tests pass.

The shared adapter checks requested app identity before calling a product implementation; that implementation must still authenticate the exact format and all business relationships. It does not create a universal importer or allow encrypted JSON from another app to bypass C.2. The independent harness has a synthetic nonfinancial verifier and **no encryption/export implementation**; its encrypt callback deliberately throws. It demonstrates the contract, not another secure backup product.

App IDs/database namespaces prevent accidental collisions, not access by other same-origin scripts. Core's diagnostic projection strips arbitrary messages/stacks/codes; text interpolation is never trusted HTML. No backend, account synchronization, upload, new CDN or external publishing service was added.

## Static artifact and offline behavior

`scripts/build-static.mjs` is now the common assembler for the GitHub Actions workflow and published-path browser simulations. It uses an empty destination, copies only production app files and Core `src`, checks static relative import targets and rejects symlinks. It excludes the developer harness, tests, docs and npm package trees. It does not delete or overwrite a nonempty destination.

Actual tested structure: `/CompanyTools/InvoicePico/` beside `/CompanyTools/CompanyToolsCore/src/v1/`. Local development serves the repository root and opens `/InvoicePico/`. Both resolve the same relative module imports; serving only InvoicePico's folder is no longer sufficient. No runtime npm package resolution is required.

App shell **v0.9.35** includes app configuration and every Core runtime module. Offline restart successfully imports Core and supports storage health, translations, financial history, encrypted recovery and searchable PDF/payment-code behavior. Old shell removal preserves IndexedDB. No financial records, decrypted workspaces, backup passwords or keys are put into Cache API/SW messages. Cache availability was verified in the real published artifact, not assumed from source paths.

## Test results

| Gate | Actual result |
|---|---|
| Existing C.2 baseline app tests | 156/156 PASS before extraction |
| Current app tests | **161/161 PASS**, including five new C.3 integration tests; zero failed/skipped |
| Core tests | **19/19 PASS**, explicit exports/config, import guards, dependency/cycle checks, locales/placeholders/formatting, storage/errors, cancellation, app-specific backup contract |
| Static module checks | Application and Core PASS |
| Browser aggregate | **32/32 PASS** in one completed aggregate invocation |
| Whitespace | `git diff --check` PASS |

[Unit/static evidence](evidence/c3/unit-static-results.json), [complete browser aggregate](evidence/c3/regression-results.json).

The 32 browser scripts comprise all 30 C.2 regression entries plus C.3 integration and measurement scripts. They include C.1 storage and localized failure/stale-tab acceptance, C.2 encrypted-file verification/new-workspace restore/two-origin migration/legacy/atomic/export-save-state tests, A.1/A.2/A.3.1/A.3.2 and A.4 PDF/offline, B.1 through B.4.4.2, branding/signature workflows, in-memory and smoke checks. No old financial/security assertion was removed. Old tests only learned the new shell version, required Core resources, complete static assembler and additional modules in the isolated in-memory loader.

The C.3 primary workflow passes **six times: three tiers × development/published paths**. Each run creates/saves an invoice through the UI, checks committed save state, switches UI language, records a payment, creates/issues/applies a credit, downloads a real v2 file, verifies without database writes, explicitly restores to a fresh workspace, compares issued/history records, exports a PDF checked independently with PyMuPDF, reloads and restarts offline with Core/health available. Expected independent balances are total **125,000**, paid **50,000**, credit **30,000**, outstanding **45,000 minor units**. Unicode notes survive a language switch; document language/currency and financial values retain their own state. [Workflow and independent harness evidence](evidence/c3/browser-core-integration.json).

The harness loads independently at `CompanyToolsCore/tests/harness/`, uses `core-harness` and its own catalog/formatting/storage/error/operation/adapter paths, rejects unrelated synthetic content, requests no InvoicePico module and creates no database. A separate fresh-process unit test imports Core with throwing browser API getters, proving that import itself does not inspect/mutate storage or initialize browser services. Core graph checks prohibit app/external imports and cycles.

All three plans retain reliability/backup features. **23 locales, 1,161 keys each, no new phrases**: integration tests check every key's placeholders and catalog completeness; existing C.1/C.2 matrices cover the actual app health/review UI across all locales and **eight widths** (320, 375, 390, 430, 768, 1024, 1440, 1920). The C.2 review matrix alone contains 552 plan/locale/width cases and 230 localized state cases; C.1 has its additional failure/dirty/conflict coverage. Finnish, English, Estonian, Swedish, German, Greek and Ukrainian are included. No new overflow or page error was observed. The [Finnish mobile capture](evidence/c3/core-mobile-fi.png) was inspected. The historical 7,544-case B-final global matrix was **not rerun** or presented as new C.3 evidence.

## Measurements

After the full aggregate finished, C.2 HEAD production files were extracted to a temporary directory without checking out/resetting the worktree. C.2 and C.3 were served sequentially with the same local Python server/Chromium method, fresh isolated profiles, viewport and no CPU/network throttling. Three samples per version; medians below. Startup/restart includes the fixed `networkidle` wait. Catalog initialization is measured as fresh-worker module fetch/parse/evaluation with browser caches warm, not pure catalog evaluation. Results are observations, not a statistically established speed improvement.

| Metric | C.2 baseline | C.3 |
|---|---:|---:|
| Cold landing, ms | 1,552.2 | 1,566.9 |
| Settings navigation, ms | 207.3 | 213.5 |
| Fresh localization module import, ms | 340.5 | 268.9 |
| 2,300 translation lookups, ms | 2.1 | 2.4 |
| Storage-health check, ms | 7.5 | 6.0 |
| Offline Settings restart, ms | 1,015.1 | 1,100.5 |
| Optional main-context heap estimate, bytes | 11,900,000 | 11,900,000 |

[Final C.2 measurement samples](evidence/c3/performance-baseline-comparison.json), [final C.3 samples](evidence/c3/performance-after-comparison.json). Initial and aggregate-run samples are retained separately. The final paired comparison was repeated after parallel regression/measurement activity had ended to avoid reporting their concurrent-load timings as the primary comparison. One early archived-baseline startup wait timed out and is not counted as a passing measurement; the complete paired rerun succeeded. Browser/OS cache/load variability and only three samples limit conclusions. Heap is an optional browser estimate, not peak memory or a worker/device-memory guarantee.

Raw JS sizes from the initial working-tree baseline versus the final working tree:

| Bytes | Before | After |
|---|---:|---:|
| InvoicePico `src` JS, including vendor | 4,119,436 | 4,119,918 |
| Shared Core JS | 0 | 12,546 |
| Total | 4,119,436 | 4,132,464 |
| Vendor JS subset | 1,283,539 | 1,283,539 |

Net growth **13,028 bytes (~0.32%)**, due to validated configuration/adapter/operation contracts and public generic helpers/tests-harness support code, partly offset by extracted implementations. Tests/docs/harness are not runtime bytes. No heavy framework or duplicated third-party library was added. Archived Git production files can differ slightly in newline bytes (their baseline counts are retained in the comparison JSON); the size table uses the same working-tree convention on both sides. No compressed-bundle improvement is claimed because there is no bundle. The small startup/navigation increases and observed offline-restart cost are reported rather than hidden behind a claim that extraction is inherently faster.

## Required acceptance matrix

PASS means implemented and locally tested within the stated scope; it is not production/device/security certification.

| Area | Result |
|---|---|
| Architecture inventory | PASS |
| Core/application responsibility boundary | PASS |
| Actual shared modules implemented | PASS |
| Core public exports | PASS |
| Core independent of InvoicePico | PASS |
| InvoicePico consumes shared modules | PASS |
| App identity and configuration | PASS |
| Shared localization utilities | PASS |
| Shared storage utilities | PASS |
| Shared operation/error handling | PASS |
| Backup adapter contract | PASS |
| Existing v1/v2 backup compatibility | PASS |
| Financial model unchanged | PASS |
| IndexedDB identity/schema preserved | PASS |
| Static deployment compatibility | PASS |
| Offline/PWA core availability | PASS |
| Second-app compatibility harness | PASS |
| Namespace/cross-app boundary tests | PASS |
| Startup and bundle measurements | PASS |
| Three subscription tiers | PASS |
| 23-locale interface coverage | PASS |
| Responsive browser acceptance | PASS |
| C.1 reliability regressions | PASS |
| C.2 backup/recovery regressions | PASS |
| B-phase financial/PDF regressions | PASS |
| No critical application regression | PASS |

## Corrections during implementation and remaining limits

- An initial translation extraction read a later local default constant during catalog initialization; imported app configuration now supplies that fallback. The unit/browser gates pass after the correction. No initialization assertion was disabled.
- The static import checker initially matched ordinary translation text containing the word “import”; it now checks actual line-anchored static import/export declarations and still rejects nonlocal/escaping/missing targets. Browser tests separately prove runtime resources load.
- New test authoring mistakes (legacy result property/fixture number and financial resolver argument list) were corrected against the existing API. Production financial/crypto code and old assertions were not altered to accommodate them.
- **NOT TESTED:** physical iOS/Android/touch/PWA installation, live GitHub Pages or Cloudflare deployment, independent native-speaker/legal/security review, physical barcode verifier/bank reader and real banking-app acceptance. Local emulation, source checks and PDF/QR decoding do not satisfy these external gates.
- Shared namespaces do not isolate same-origin code; backup verification does not guarantee future retention or honest business content; a cancelled promise cannot undo committed writes. No universal restore or cross-app migration was introduced.
- Core v1 must remain compatible for existing consumers. Breaking changes require a new major/path and per-app acceptance; Core never automatically migrates app databases. Future tools own all catalogs/schema/crypto/adapters.
- C.4's detailed brief was not supplied, so its exact product scope remains undefined and **unstarted**. No authentication, subscription backend, cloud deployment, synchronization, new tax rules or second commercial product was implemented under a speculative C.4 interpretation.

No critical data-loss, financial, backup or deployment regression remains observed in the scoped tests. No Git commit or push was performed.
