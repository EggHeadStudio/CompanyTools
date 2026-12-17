# Release Closure C.4 — Integrated data reliability acceptance

**Baseline:** `f836c9c1351330fd80abeedeb10a01fbe5d0ae67` (C.3). **Execution date:** 16–17 December 2026, local Windows/Chromium environment. **Status:** C-phase local engineering acceptance **COMPLETE**, with external release blockers documented separately.

## Scope and baseline

The working tree was clean before this task. C.1/C.2/C.3 reports, storage model, backup specifications, Core API/architecture/integration guide, B-final acceptance and current status were read alongside the implementation and publishing workflow.

Fresh baseline execution passed **161 application tests**, **19 Core tests**, both syntax checks, and C.1 storage, C.2 recovery and C.3 integration browser suites. This is newly executed baseline evidence, not a quotation of the earlier C.3 result: [baseline-results.json](evidence/c4/baseline-results.json).

Work is limited to verified diagnostic/UI defects, isolated acceptance harnesses and evidence/documentation. Core stays **1.0.0**, shell becomes **v0.9.36**, IndexedDB remains `invoicepico-local-v1`, schema **1**, store `workspaces`. Invoice mathematics, financial operations, PDF layout algorithms, payment references/barcodes/QR, backup v1/v2 crypto and validation formats, legal contract bodies, tier definitions and production integrations are unchanged.

## Corrections implemented

| Finding | Correction and evidence |
|---|---|
| Read-only integrity scan accepted an explicitly unsupported document/reminder record version | Report `unsupported-version` for document `schemaVersion` and reminder `snapshotVersion` when present and not 1. New test first reproduced the omission, then passed. No records are repaired, removed or migrated |
| Editing an import password could cancel an already displayed review on blur, between pointer interaction and submit | Cancel the previous job/review on password **input**, and on file **change**. Re-verification of the same legacy file now requires and accepts a fresh explicit Verify action. No crypto/restore bypass; review remains invalidated when credentials actually change |
| Late C.1/C.2 dictionaries were merged after reverse lookup construction | Merge C.1/C.2/C.4 catalogs before building reverse source lookup, preserving source identity during repeated language changes |
| Branding prefixes, recurring summary/history, reminder/payment/credit labels combined translations with dates or user data | Separate the actual translated labels from branding, dates, document numbers, initials and user-entered reasons/references. Interface switching keeps those labels current and user text unchanged |
| Missing application labels in dashboard, recurring and issued-credit views | Reuse existing precise keys where available (`Applied credit`, `Discount (%)`); add five natural translations in every locale: `Local preview`, `Pending period`, recurring introduction, copy-from-invoice instruction and `Reversed credit application` |
| Browser localization gate inspected only the final text node because of indentation | Restore the English comparison **inside** the loop over every visible text node. Retain attribute/overflow/error checks. Run the entire current matrix rather than passing on the historical audit |
| Visual review found native select labels retained the previous language; ordinary visible text-node checks did not inspect native options | Add explicit source markers to 24 literal and seven generated option groups (recurrence, payment filters/methods, reminder channel, SEPA, signature and payment/country settings). Preserve option values, RF suffixes and independent date prefixes. Add a source-marker unit guard, direct expected-label/required-key checks to every global matrix case, and a focused runtime/options preservation suite |
| Issued-credit status extended 1–9 px outside a 320 px viewport in four locales | Let only the credit-card heading/status wrap within its available width; preserve the rest of the layout. Targeted coverage reruns all 23 locales at eight widths, followed by the full final matrix |
| Actual C.3 → C.4 update activated the new SW cache but retained C.3 modules from still-fresh HTTP cache | Reproduce using actual archived C.3 code, `Cache-Control: public, max-age=3600` and content ETags. Install shell requests with `cache: 'reload'` so the new SW receives current static bytes and refreshes the browser HTTP cache. The same test changes from runtime 0.9.35/1,161 keys after activation to 0.9.36/1,166 keys, preserving exact IndexedDB content and v2 readability. [Before-fix evidence](evidence/c4/update-diagnostic-before-fix.json). No financial/storage schema changes |
| Visual credit review exposed inherited translations containing lost Unicode letters, including whole Greek/Ukrainian phrases reduced to question marks | Repair **428 damaged effective catalog values**, plus **21 incorrectly phrased Loading statuses**, through the existing C.4 catalog layer: **449 existing values** across all 22 non-English locales. Preserve source keys/placeholders; add an independent catalog-quality check to Node and global browser gates. A single correct Turkish descriptive question is explicitly recognized by its exact source/value, rather than treating every question mark as corruption. [Per-locale counts](evidence/c4/catalog-repairs.json) and diagnostic captures retain before-fix values |
| Credit balance/history lacked the existing shared presentation classes, concatenating labels, dates and amounts | Apply the established balance/history component classes, with scoped wrapping for long credit labels. Check 184 locale/width combinations for both overflow and intersecting label/amount boxes |
| Narrow headers could overlap branding, language and theme controls, and tablet actions could exceed the available width | Bound the brand/breadcrumb width with ellipsis, keep action controls separate, and compact the informational privacy pill/language control at tablet widths. Preserve the logo link and its complete accessible name. Add actual rectangle-intersection checks for header controls to all application matrix cases and the 184-case focused regression |

The audit's narrowly documented identical-language exceptions include French `Active`, Estonian `Bankgiro number`, and `Finland` in Swedish/Norwegian/Danish/Dutch. A.2 also documents Romanian `Card`, the correct payment-card noun, after newly working option translation exposed that identical spelling. A.3.2 additionally documents `Estonia` in Spanish, Italian, Polish and Romanian, plus the same four `Finland` pairs. Exact expected-label checks still run. These are valid words, not missing translations. Recurrence date examples and payment dates retain the independently selected formatting locale. Only their data spans are excluded. Legal contract bodies, document-language content and user-entered values keep their existing separate treatment; actual application controls remain checked.

Production files changed: `src/app.js`, `src/storage-health.js`, `src/i18n.js`, new `src/i18n-c4.js`, `src/app-config.js`, `sw.js`, `styles.css`; `package.json` adds the new module to syntax validation. No Core production file is changed. Existing browser assertions were updated only for the current cache/module/key inventory. Additional test changes fix the audit indentation, add current states and keep C.4 evidence separate from historical reports.

## Final executions

| Final check | Actual result |
|---|---|
| InvoicePico unit tests | **167/167 PASS** |
| Core unit tests | **19/19 PASS** |
| Application/Core syntax | **2/2 PASS** |
| Browser regressions | **36/36 PASS**, completed across seven documented invocations on unchanged runtime source |
| Global matrix | **8,464 PASS** = 46 states x 23 locales x 8 widths |
| Native option checks in global matrix | **69,368 PASS** |
| Focused options / geometry | **7,521 labels** in 12 states; **184** credit/header layout cases PASS |
| Catalog quality | **1,166 keys/locale**, no missing/empty/placeholder/encoding findings; **449 existing values repaired** |
| Visible UI / attributes / options / collisions / overflow / page errors | **0 unresolved findings** |
| Visual review | **16 captures PASS** across eight required screen groups, mobile and desktop |
| Quiet measurements / protected source comparison | **3/3 commands PASS**; **17 protected modules unchanged** |
| Final runtime fingerprint | **60/60 files unchanged** since the last production edit |

| Area | Result | Supporting evidence |
|---|---|---|
| A. Local persistence and integrity | **PASS** | C.1 reruns, six separate-tab races, commit/retry/interruption checks |
| B. Encrypted backup and recovery | **PASS** | Frozen v1, authenticated v2, independent decrypt, atomic rollback, six offline recovery chains |
| C. CompanyToolsCore compatibility | **PASS** | 19 Core tests, API/import checks, independent consumer, three-tier integration |
| D. Static artifact and offline | **PASS** | Built published paths, exact import targets, offline workflows, actual C.3-to-C.4 update |
| E. Regression and UX | **PASS** | 36 completed suites, 8,464 global cases, 16 reviewed images, quiet measurements; Chromium scope |

Fresh machine-readable evidence: [unit/static](evidence/c4/unit-static-results.json), [36 suites](evidence/c4/regression-results.json), [global matrix](evidence/c4/global/I18N_SOURCE_AUDIT.json), [visual review](evidence/c4/visual-review.json), [closure checks](evidence/c4/acceptance-attestation.json).

Final runtime fingerprints are recorded in [final-source.json](evidence/c4/final-source.json). Final acceptance finished against these fingerprints. Earlier interrupted correction runs are diagnostic evidence, not final-source acceptance; their entries are preserved in `intermediate-regression-results*.json`.

**Final-source invocation record:** invocation 1 passed suite **1** (C.2 recovery) and stopped in suite **2** at the initial published-origin language selector, after a 30-second startup timeout. [Original results](evidence/c4/final-invocation-1-results.json) retain the failure. No runtime source was changed or assertion disabled. Startup diagnostics were added to the test; its complete standalone rerun passed, then invocation 2 passed **2–8**. The initial startup timeout's cause was not reproduced/determined.

Invocation 2 stopped in **9** (A.3.1): a geometry read 10 ms after viewport resize reported document overflow while its following element inspection found no offenders. The global stricter 8,464-case matrix passed. The focused harness now waits two animation frames for viewport layout before applying the **same** width assertion to every original case; its complete standalone rerun passed. [Invocation 2 results](evidence/c4/final-invocation-2-results.json) retain the initial failure. Invocation 3 resumes at **9–36** without runtime changes. The final combined output records all actual final-source results; later invocations continue the same final-source suite as recorded below.

Invocation 3 passed **9–12**, then B.2.1 (**13**) reported 322 px document scroll width immediately after setting a 320 px viewport; its card remained within bounds. That older loop had no layout wait. The same two-frame synchronization was added before the unchanged width/card assertions. The complete standalone B.2.1 rerun passed all eight widths and all financial/reference checks. [Invocation 3 results](evidence/c4/final-invocation-3-results.json) retain the earlier measurement. Invocation 4 resumes at **13–36**, with no runtime changes. All successful entries are retained in the final combined results.

Invocation 4 passed **13–23**. B.4.4.1 (**24**) passed Simple/Advanced then timed out opening the Entrepreneur recurring page: its setup clicked the asynchronous demo opener and immediately assigned a new hash, without awaiting the opener's dashboard navigation. The harness now waits for the dashboard URL/app main before navigating, preserving every scheduling/history assertion. [Invocation 4 results](evidence/c4/final-invocation-4-results.json) retain the failure. Invocation 5 resumes at **24–36** with unchanged runtime source.

Invocation 5 passed **24–28**, including all three recurring tiers. Published-path offline test **29** timed out waiting for SW re-registration while its local server logged Windows-aborted connections. Its fixture now uses a quiet threaded server with a 128-connection accept queue; all cache/resource/data assertions and the 20-second controller deadline remain unchanged. [Invocation 5 results](evidence/c4/final-invocation-5-results.json) retain the earlier failure. Invocation 6 resumes at **29–36**, with unchanged runtime source.

Invocation 6 passed **29–35**. The first startup in performance suite **36** timed out on the language selector. Diagnostic listeners were added; a complete standalone 25/1,000/10,000-record rerun passed without reproducing the startup failure. The common local test server and paired benchmark servers were configured with the same 128-connection accept queue. [Invocation 6 results](evidence/c4/final-invocation-6-results.json) retain the failure. Invocation 7 passed **36**. The final combined runner result is **36/36 PASS**, assembled from successful final-source ranges **1; 2–8; 9–12; 13–23; 24–28; 29–35; 36**. Runtime fingerprints stayed unchanged throughout these resumptions. Initial startup timeout causes remain unconfirmed; they were not relabelled as successful runs.

Candidate invocations before the final corrections exposed legitimate identical terms: A.2 Romanian `Card`, and A.3.2 `Finland`/`Estonia` in the exact documented locale pairs. Their expected-label checks remained enabled; only those locale/word exceptions were added. Candidates are preserved in `intermediate-invocation-*-results.json`. A B.2.2 candidate encountered a destroyed navigation context while the SW source was being corrected; it is retained in `intermediate-regression-results-6.json`, not counted as a final pass. A later candidate/global pass preceded the discovered catalog corruption and credit/header presentation corrections and is preserved as intermediate evidence. **After the last production edit the full runner restarts at suite 1**, as does the full global matrix with its new encoding/collision checks. Final invocation completion/resumption, if needed, is stated in the final execution results above.

### Reproduction

Serve the **repository root**, not only the app directory. A quiet local HTTP server on port 8766 was used; tests default to `http://127.0.0.1:8766/InvoicePico/`.

```powershell
# InvoicePico directory; npm.cmd avoids local PowerShell script policy issues
python -X utf8 tests/run_c4_unit_static.py
python -X utf8 tests/run_c4_acceptance.py
$env:INVOICEPICO_I18N_OUTPUT='docs/evidence/c4/global'
python -X utf8 tests/browser_i18n_coverage.py
# Run after the other workloads finish, for a quieter sequential comparison
python -X utf8 tests/run_c4_comparison.py
```

All browser contexts and business records are synthetic and isolated. Tests use disposable output directories/artifacts, never the user's browser profile. No Git commit, push or live deployment is performed.

## A. Persistence, integrity and concurrency

C.1's existing suite covers normal/debounced saves, commit/abort/quota/unavailable/closed/blocked lifecycle cases, failed-state visibility, retry, cancelled navigation, explicit discard, stale conflicts, unrelated safe merges, preservation of payment history and deletion without resurrection. Persistence permission is an explicit user action; unsupported/denied/unknown outcomes remain separate, capacity is an estimate and persistence is not an external backup.

The C.4 harness adds a **real pending transaction** while a second edit arrives. It checks that Saved appears only after the newest value is committed. A subsequent immediate reload deliberately confirms leaving: the last committed version must survive, while preservation of the newer uncommitted edit is not promised. No process-crash durability claim is made.

`browser_c4_reliability.py` uses separate tabs and a third tab holding a native IndexedDB read/write transaction. Both contenders are asserted pending before release. Scenarios:

1. Payment/payment.
2. Payment/credit allocation.
3. Credit allocation/reversal.
4. Reminder/new payment.
5. Recurring generation/generation.
6. Quote conversion/conversion.

Transactions/revisions remain authoritative. Tests assert nonnegative canonical balances, clean read-only integrity, one recurring occurrence/conversion and appropriate rejection when the available amount is consumed. Closing a tab during a queued payment followed by retry leaves exactly one operation event. Real worker encryption cancellation produces `backup-cancelled` without database mutation.

Diagnostics cover invalid relationships, orphan events, invalid reversal source, missing reminder invoice, duplicate recurring periods, ownership and unsupported versions. Tests compare fixture content before/after. This is consistency checking, not certified accounting validation.

During test authoring an async Playwright predicate returned a truthy Promise before its inner condition resolved. The new critical pending/save-state waits now read a preloaded module synchronously. A misleading early test result was **not** treated as an application autosave defect. Invalid new quote test data was corrected to satisfy the existing issue guard; the guard was retained.

Evidence: [reliability-races.json](evidence/c4/reliability-races.json), fresh C.1 output copied into the C.4 evidence directory, and application unit output.

## B. Encrypted backup, recovery and migration

- Frozen v1: PBKDF2-SHA256 **240,000**, AES-GCM; legacy fixture imported/reloaded without invented manifest provenance.
- v2: PBKDF2-SHA256 **600,000**, AES-256-GCM, ordered header AAD and encrypted manifest. `c4_independent_decrypt.mjs` uses only Node crypto/fs/assert and independently checks authentication, app identity and manifest counts; it imports neither app nor Core.
- Existing C.2 and new C.4 tests reject wrong passwords, ciphertext/header changes, truncation, future formats/types, broken relationships, duplicate IDs, size limits and prototype-control properties. Authenticated Unicode/HTML-looking notes remain literal and escaped; they do not execute.
- File-only Verify compares business records, preferences and active workspace before/after. It neither writes records nor creates/switches a workspace. Restore still requires explicit review/confirmation, including historical v1 acknowledgement and repeated-file safeguards.
- Atomic failure checks include pre-cancellation, validation, quota/add failure, cancellation inside the transaction, stale occupied destination and competing same-operation restores. No partial workspace or overwrite is accepted. A committed transaction cannot be undone by cancelling its Promise.

The new end-to-end recovery scenario executes real database APIs for all **three tiers** in both development and a freshly built **published-path artifact**: customer/product, issued invoice, partial/final payment and reversal, issued credit and allocation/reversal, reminder/manual-send history, recurring draft and idempotent retry, accepted quote/conversion, branding, document language and FI country layout. It then goes offline, records another payment, exports, independently decrypts, verifies, restores, reloads and exports searchable PDF.

Independent expected amounts after the offline payment and restore: total **100000**, effective cash **35000**, applied credit **10000**, outstanding **55000** minor units. The earlier reminder snapshot stays **65000**. Recurring and quote conversion each remain single. A separate discount/VAT draft is independently expected at **1073.03**. JSON-representable document/event/snapshot/link histories are compared exactly after remapping workspace ownership. Undefined JS properties are omitted by the actual JSON format; explicit nulls remain compared.

Passwords are checked absent from URL, localStorage, IndexedDB, console and cache content. A random workspace canary is checked absent from static cached bodies. No business-data POST/upload is expected or observed by the harness. Verification proves authenticated readability and supported structure, not publisher identity, financial truth or future storage retention.

The C.2 migration test runs two distinct local origins/ports. Origin B cannot directly read A's workspace; the only transfer is the selected encrypted file, with zero-write review followed by new-workspace restore, reload, history check and PDF. Origin A is retained. This models user-controlled GitHub Pages → future-domain migration. **Physical old/new device migration and an actual future Cloudflare origin are not tested.**

Evidence: [full-recovery.json](evidence/c4/full-recovery.json), C.2 rerun artifacts and unit/static results.

## C. Core compatibility and isolation

Core stays **1.0.0** at `CompanyToolsCore/src/v1/index.js`. Its 19 tests and app integration checks cover the frozen public export contract, config immutability/unknown fields, no import side effects or InvoicePico imports, local acyclic dependencies, placeholder/interpolation/escaping, invalid date/currency inputs, unsupported storage APIs, redacted errors, operation cancellation and app-ID rejection before backup callbacks.

The independent developer consumer uses its own app ID/catalog/database namespace, no InvoicePico financial imports, no InvoicePico database, and a clearly synthetic verifier. It is not a second commercial app or a cryptographic implementation. Core namespacing is **not authorization or same-origin security isolation**. App-owned schema, crypto and backup validation remain mandatory; no universal importer/shared customer storage is introduced.

## D. Static artifact, offline workflows and updates

The unchanged CI assembler creates sibling `InvoicePico/` and `CompanyToolsCore/src/v1/` under the served `/CompanyTools/` root. Fresh artifacts are tested with exact case-sensitive relative imports and service-worker resources even on Windows, no runtime npm/CDN resolution, tests, harness, docs/evidence, fixtures, secrets or symlinks. Existing destination overwrite remains rejected. The actual generated tree is used by browser recovery tests.

Offline acceptance includes shell/Core/locale/PDF transitive resources, startup, documents, financial event recording, encrypted export, Verify, restore, PDF and storage health. Static caches do not contain decrypted business records, passwords or keys. **Optional OCR engine binaries are not precached; complete offline OCR is not accepted.**

The C.4 update server assembles **actual committed C.3 source** from the baseline archive and the final current artifact at the same local origin, with deliberately fresh one-hour HTTP caching and content-based ETags. It first serves shell/app **0.9.35** with **1,161** catalog keys, retains committed data and a v2 file, then simulates unavailable update HTTP/network while the old app restarts offline. It subsequently serves **0.9.36** with **1,166** keys: the new cache activates with fresh static assets, old cache is removed, IndexedDB remains exactly equal, the pre-update file remains readable and Core **1.0.0** loads offline. This is a local service-worker lifecycle test, not physical installed-PWA approval.

Evidence: [service-worker-update.json](evidence/c4/service-worker-update.json), Core integration, published-path/offline suites and unit artifact tests. **Live GitHub Pages, production Cloudflare and physical PWA installation: NOT TESTED.**

## E. Financial, localization and responsive regressions

The full runner includes A.1–A.4, B.1–B.4.4.2, searchable/Unicode PDF, country presets/regulatory guards, five payment profiles, independent QR decoding, first-page code placement, long-document pagination, quote lifecycle/conversion, payments/reversals, credits/allocations, historical reminders, recurring templates, settings/signatures, in-memory workflows, offline and C.1–C.4.

Final catalog: **1,166 keys in each of 23 locales** (baseline 1,161 plus five new keys), plus **449 repaired existing translation values**; no copied-English filler. The global matrix covers the rich Entrepreneur fixture at all eight widths, with independent three-tier backup/storage/financial suites. The exact final route/state inventory, case count, attribute/text/options, damaged-value/collision findings and screenshots are recorded in [global audit](evidence/c4/global/I18N_SOURCE_AUDIT.json). Do not multiply the global matrix by three: tier-specific suites are separate evidence.

Widths: **320, 375, 390, 430, 768, 1024, 1440, 1920**. Current states add authenticated v2 review, legacy review, storage failure, issued invoice/payment/reminder history and issued-credit history to the previous route/editor/dialog/OCR matrix. Language switching asserts preservation of route, open modal/input, selected customer, document language, currency, quantities, tax and calculated values. Native select labels are now directly checked against their required source key or Intl region name in every case; native option rectangles are not used to infer visibility. Browser-native file chooser wording is controlled by the browser/OS.


### Existing catalog repairs by locale

Every locale retains 1,166 keys; five new keys per locale are additional to these repairs. Counts include the Loading status correction where applicable.

| Locale | Existing values repaired |
|---|---:|
| en | 0 |
| fi | 11 |
| et | 12 |
| sv | 20 |
| nb | 12 |
| da | 17 |
| de | 10 |
| es | 22 |
| tr | 28 |
| fr | 28 |
| it | 6 |
| nl | 1 |
| pl | 18 |
| pt-PT | 25 |
| pt-BR | 25 |
| uk | 30 |
| cs | 26 |
| sk | 27 |
| hu | 30 |
| ro | 23 |
| el | 29 |
| lt | 21 |
| lv | 28 |
| Total | **449** |

### Current route/state inventory

| Group | Exact states | Count |
|---|---|---:|
| Public | `/`, `/signin`, `/withdrawal`, `/privacy`, `/legal` | 5 |
| Public legal shells | `/legal/{terms,privacy,data-backups,billing,consumer-rights,cookies-storage,responsible-computing,company}` | 8 |
| App routes | `/app/{dashboard,documents,recurring,clients,catalog,scan,backups,settings,billing,help,legal}` | 11 |
| App legal shells | `/app/legal/` with the same eight slugs above | 8 |
| Recurring dialog | `/app/recurring#new-template-modal` | 1 |
| Editors | `/app/doc/{invoice,quote,receipt,credit,payslip}` | 5 |
| Contact/product dialogs | `/app/clients#new-client-modal`, `/app/catalog#new-item-modal` | 2 |
| OCR review | `/app/scan#review` | 1 |
| C-phase populated/failure states | `/app/backups#verified-review`, `/app/backups#legacy-review`, `/app/doc/invoice#payment-summary`, `/app/doc/credit#credit-summary`, `/app/settings#storage-failure` | 5 |
| Executed inventory | 46 states × 23 locales × 8 widths; final execution PASS | 46 |

Representative mobile/desktop images are captured for editor, document list, Data & Storage, verified file, scrolled restore confirmation, recurring template and payment/credit summary. Final visual review results are recorded below with the final execution results. Viewport screenshots show scrollable pages, not an assertion that all content fits one screen.

### Engines and devices

Chromium is available and exercised. Playwright's Firefox and WebKit executables are absent: **NOT TESTED**, no new browser downloads. Physical iPhone/Android, installed-PWA behavior, touch/safe areas and assistive-technology acceptance are **NOT TESTED**. Chromium viewport checks do not prove Safari/Firefox/device compatibility.

## Performance and resource boundaries

### Quiet paired C.3/C.4 measurements

Three fresh profiles per version, same local host/server configuration, sequential execution after other workloads ended. Values are medians in milliseconds unless labelled otherwise.

| Metric | C.3 baseline | Final C.4 |
|---|---:|---:|
| Cold landing | 1,200.9 | 1,291.2 |
| Settings navigation | 183.3 | 199.6 |
| Offline Settings restart | 979.9 | 952.2 |
| 2,300 translation lookups | 2.0 | 2.7 |
| Storage health | 7.1 | 7.9 |
| Fresh-module worker import (warm fetch caches) | 299.1 | 263.2 |
| Optional main-context heap (bytes) | 11,900,000.0 | 12,700,000.0 |

Cold landing increased **90.3 ms (7.5%)** in this small run; no serious new slowdown was observed. Lower offline/import timings are not claimed as a proven improvement. Optional heap is not peak/leak measurement. Raw source-byte totals include archive/worktree line-ending differences. LF-normalized sizes are: app JS **4,113,973 -> 4,148,489 bytes** (+34,516, about 0.84%); vendor JS **1,283,539 bytes unchanged**; shared Core **12,546 bytes unchanged**. [Normalized comparison](evidence/c4/source-size-normalized.json). No framework/dependency was added.

### Large workspace storage / PDF / restart

One unthrottled sample per size, isolated profiles. Cold landing precedes seeding; PDF/browser/font warm-up and noise explain non-monotonic times. These are not mobile capacity promises. All times are ms.

| Records | Landing | Load | Health | Integrity | Save commit | PDF | Offline restart |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 25 | 1348.8 | 2.2 | 9.3 | 1.2 | 5.7 | 543.0 | 1012.4 |
| 1000 | 1217.8 | 4.7 | 8.1 | 1.0 | 9.0 | 517.8 | 979.1 |
| 10000 | 1045.9 | 18.5 | 33.8 | 7.4 | 71.6 | 410.9 | 950.2 |

### Encrypted recovery workload

Fresh quiet rerun of C.2 worker/atomic tests, complementary fixtures; times are ms. Total encryption/verification includes worker startup, transfer and validation beyond the individual crypto phases.

| Records | Prepare | Encrypt total | KDF | Encrypt/encode | Verify/decrypt total | Restore/commit | Post-check | Max UI tick gap |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 25 | 5 | 512 | 131 | 2 | 418 | 19 | 3 | 19 |
| 1000 | 31 | 465 | 105 | 27 | 471 | 45 | 20 | 32 |
| 10000 | 266 | 1033 | 119 | 312 | 1891 | 442 | 225 | 299 |

The 10,000-record encrypted file was **12,487,742 bytes**. Its measured verification KDF/decryption/structural phases were **103/9/420 ms**. Main-thread work can still pause frames (observed gap up to **299 ms**), with existing progress/cancellation feedback; perfectly smooth low-end-phone performance is not claimed. Full per-phase values and atomic flags: [quiet C.2 data](evidence/c4/rerun-historical/c2/atomic-performance.json), [quiet commands](evidence/c4/quiet-measurement-results.json).

[large-workspaces.json](evidence/c4/large-workspaces.json) covers isolated 25/1,000/10,000 logical records: cold landing, workspace read, storage health, read-only integrity, committed save, PDF and offline restart. Fresh C.2 worker metrics cover preparation, KDF/encryption, verification/decryption, restore/commit and post-restore validation. These are complementary fixtures; they are not one combined statistical benchmark.

`run_c4_comparison.py` exports the committed C.3 baseline into a disposable directory and measures baseline/current sequentially with three fresh profiles each. It does not reset or checkout the working tree. Protected finance/PDF/payment/crypto sources are compared after line-ending normalization. Timings are local, unthrottled and hardware/load-dependent; no mobile throughput, peak-memory or universal 10,000-record claim is made. Worker progress/cancellation and a ticking main-thread timer establish responsiveness; they are not a formal heap-retention audit.

## Remaining release boundaries and handoff

Prioritized actual risks and the implementation order are in [D-phase handoff](D_PHASE_READINESS_HANDOFF.md). External gates stay separate: live hosting, physical devices/PWA, independent security/accessibility/native-language review, legal/tax/jurisdiction approval, Finnish calibrated print quality, real bank readers/QR and final seller/terms. D-phase identity, hosting, authentication and billing remain future work; no D feature is implemented or activated.

See [C-final acceptance](RELEASE_CLOSURE_C_FINAL_ACCEPTANCE.md) for all 33 engineering rows and eight external gates. No Git commit or push, publishing trigger, live payment activation or business-data upload was performed.
