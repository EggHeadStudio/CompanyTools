# Release Closure C.2 — encrypted backups and safe recovery

**Acceptance date:** 16 December 2026 (Europe/Helsinki).  
**Result:** COMPLETE for the requested local engineering scope. No Git commit, push or deployment was performed. C.3 and C.4 were not started.

## Implemented workflow

1. Settings → Data & Storage opens encrypted backup creation or selected-file verification. The existing Backups screen provides both workflows on Simple, Advanced and Entrepreneur.
2. Normal export checks unsubmitted forms, flushes pending/retried saves, reads an authoritative committed workspace and validates it before encryption. A save failure, changed workspace or superseded operation prevents a misleading committed export. Download wording reports preparation and a download request, not proof that external storage retained the file.
3. Selecting a file and entering its password performs **file-only verification**. It does not import records, change the active workspace, overwrite interface preferences or publish the foreign file's integrity result as current storage health.
4. An escaped, localized review displays supported record counts, version/date, legacy/session warnings and limited diagnostics. A separate confirmation restores into a **new workspace**. Legacy and session exports require acknowledgement. Repeated files are blocked unless the user deliberately confirms another copy.
5. Restore commits one complete workspace in one IndexedDB transaction. It rereads and validates committed records before activation; the completion notice offers Documents and a separate restored-record check. Financial history and document-language settings survive reload and offline restart.

Session recovery remains a distinct, explicitly labelled export of the in-memory workspace. It does not pretend to be a committed export. Unsubmitted DOM form fields are excluded, with a specific warning before continuing. Cancellation before commit aborts pending work; after a transaction has committed it cannot undo that commit. Superseded jobs cannot activate their result over a later user action.

## Baseline and format decision

The repository was initially clean. Baseline verification passed **143/143 unit tests** and the C.1 storage browser suite. The previous C.1 report's 25-suite acceptance was read; the complete A/B/C regression list was rerun after implementation as recorded below, rather than claimed as a fresh pre-change baseline.

The original v1 container already used PBKDF2-SHA-256 (240,000 iterations), random 16-byte salt/12-byte IV and AES-256-GCM. It included the complete workspace and optional interface language. Its header was profile-checked but not GCM AAD; it lacked an authenticated manifest and complete pre-write shape/relationship validation. The generic import sanitizer could filter or normalize unsupported records. Immediate import lacked a separate file-only check/review. In-memory export could race saves or omit unsubmitted forms. These are confirmed implementation findings, not claims that AES-GCM was broken.

The existing Web Crypto primitives remain. New exports use **v2**, PBKDF2-HMAC-SHA-256 **600,000 iterations**, AES-256-GCM with 128-bit tag, fresh CSPRNG salt/IV and ordered security-relevant header semantics authenticated as AAD. The version boundary distinguishes the authenticated header/manifest and stronger new-export profile without reinterpreting historical files. V1 continues to use its original exact decryption profile; future/unsupported profiles fail closed. No old file is rewritten.

Sensitive manifest information is inside the authenticated ciphertext: schema/build, backup ID, creation time, scope, required capabilities, included collections and counts. No company/customer names, totals or invoice numbers appear in the plaintext header or generated filename. The filename is a generic InvoicePico timestamp. Every decoded manifest must agree with the actual supported records.

Passwords are never persisted or uploaded. Crypto runs in a local module worker where available, with local Web Crypto fallback when workers are absent. Workers terminate on completion/cancellation; temporary byte buffers are cleared where practical. JavaScript strings/clones/garbage collection prevent guaranteed memory zeroization. No plaintext fallback, raw-password AES key, external crypto service or new crypto dependency was introduced.

See [format specification](ENCRYPTED_BACKUP_FORMAT_SPEC.md) for precise JSON/AAD, PBKDF2 profiles, limits and primary guidance, and [security/compatibility assessment](BACKUP_SECURITY_AND_COMPATIBILITY.md) for baseline findings and boundaries.

## Data validation and transactional restore

The backup includes organization/settings/branding, customers, products, all five supported document types, issued snapshots, numbering/reference state, payment/reversal events, credit allocations/reversals, reminder/send snapshots and recurring templates/generated-document links. Stored raster logo and bounded vector signatures are included. Transient camera images, unsent forms, shell caches, browser permissions, connections and passwords are excluded.

Pre-write validation rejects unsupported collections/versions/capabilities, malformed identifiers and dates/currencies, duplicate operations, nonfinite/invalid financial values, dangling/cross-workspace relationships, inconsistent reversal links, credit-note/customer/currency disagreements, overpayment/negative balances, inconsistent reminder arithmetic and broken recurring links. Canonical financial resolvers and the C.1 read-only checker are reused; no second calculation model or silent event filtering is used. Historical reminder amounts are checked internally rather than incorrectly replaced with today's balance.

Limits cover selected bytes (64 MiB), plaintext bytes (47 MiB), nesting, traversal nodes, strings, records, lines, object fields and signature geometry. Prototype-control keys, SVG/external logos and unknown financial event fields/types are rejected. Imported ordinary Unicode text remains escaped text. Raster type/size checks do not constitute an independent audit of every image decoder.

Restore clones its input before asynchronous validation and rechecks cancellation after opening the database. A single existing-schema transaction checks operation identity, duplicate fingerprint and destination collisions before `add`; completion is reported only after transaction completion. Quota errors and aborts leave no partial workspace. Same-operation retries are idempotent; another file with that operation ID conflicts. Explicit additional copies require user approval in the application.

Only workspace ownership changes. Document/event IDs, financial values, original references, dates, links and historical snapshots are retained. The isolated v1 adapter supplies absent supported nonfinancial defaults; it does not invent payments, reminder events or recurring occurrences. Restored validated workspaces bypass the old bulk startup sanitizer so reload does not silently normalize their preserved histories. Future model migrations must explicitly review this compatibility marker. IndexedDB remains `invoicepico-local-v1`, schema 1, one `workspaces` store.

The public legacy `decryptBackup()` compatibility API retains its earlier payment-reference formatting behavior for existing callers/tests. The reviewed UI restore uses `verifyBackup()` and lossless remapping, preserving raw stored reference strings. A frozen v1 fixture produced independently with Node crypto verifies the legacy path; current exports are also independently decrypted using Node crypto and the documented AAD, not just round-tripped through the same implementation.

## Acceptance matrix

PASS below means the scoped local implementation and cited checks passed. It is not a production security certification or guarantee of indefinite recovery.

| Area | Result | Evidence |
|---|---|---|
| Existing backup-format audit | PASS | Confirmed baseline findings above and compatibility assessment |
| Cryptographic parameter review | PASS | Exact v1/v2 profiles, primary guidance, local benchmarks |
| Authenticated encryption | PASS | Independent Node decrypt; wrong-password/ciphertext/header mutation cases |
| Safe salt/nonce handling | PASS | CSPRNG calls, exact sizes, distinct repeated exports |
| Backup version compatibility | PASS | Supported v1/v2; unsupported future/profile rejection |
| Encrypted manifest | PASS | Independent decryption, count/capability mismatch rejection |
| Complete backup generation | PASS | Full synthetic model and exact committed pre-export comparison |
| Save-state consistency before export | PASS | Pending-edit inclusion, failed-save block, preserved dirty settings |
| Backup file verification | PASS | Real selected encrypted files and structural checks |
| Verification without database writes | PASS | Database, active workspace and preferences compared before/after |
| Corrupted/tampered file rejection | PASS | Modified header/ciphertext, truncated and malformed cases |
| Wrong-password handling | PASS | Combined password/integrity message; unchanged records |
| Untrusted-file input validation | PASS | Limits, prototype keys, types, assets and malformed-model rejection |
| Financial relationship validation | PASS | Canonical balances, reversals, credits, reminders and recurring links |
| Restore preview | PASS | Explicit review/counts/confirmation, escaped output, mobile screenshots |
| Atomic restore into new workspace | PASS | Native IndexedDB add/commit, no overwrite path |
| Existing workspaces preserved | PASS | Exact comparisons on success, failure, cancellation and another origin |
| Workspace ID/link remapping | PASS | New ownership, original record IDs and relationships retained |
| Payment and credit history preserved | PASS | Exact events plus independent expected balances, reload/offline |
| Reminder snapshots preserved | PASS | Historical sent snapshot retained exactly |
| Recurring-template history preserved | PASS | Active/archived templates, two occurrences and generated links |
| Issued snapshots preserved | PASS | Exact saved document comparison before export and after restore/reload |
| Failed restore rollback | PASS | Actual quota exception and native transaction abort; zero partial record |
| Legacy backup compatibility | PASS | Frozen independently encrypted v1 file, actual UI/editor/reload |
| Cross-origin manual migration simulation | PASS | Two different local server ports, source isolation, transferred encrypted file |
| Post-restore integrity check | PASS | Committed reread/validation and separate user-triggered check |
| Searchable PDF after restore | PASS | Independent PyMuPDF extraction and OpenCV EPC QR decoding |
| Three subscription tiers | PASS | Simple, Advanced, Entrepreneur real UI export/restore/PDF/offline |
| 23-locale interface coverage | PASS | 37 new keys × 23; review label assertions; localized state tests |
| Large backup performance | PASS | 25/1,000/10,000-record measured runs, no arbitrary device-speed promise |
| Offline/PWA | PASS | v0.9.34 worker/modules cached; restored history/offline restart and update retention |
| Responsive browser acceptance | PASS | 552 plan/locale/width cases, eight widths; no overflow/page errors |
| C.1 and B-phase regressions | PASS | All 30 scoped browser scripts and 156 unit tests |

## Test evidence and exact scope

- **156/156 Node tests**, zero failures/skips; 13 new C.2 tests in addition to the 143-test baseline. Static module checks and `git diff --check` pass. [Unit/static results](evidence/c2/unit-static-results.json).
- **30/30 browser suites** passed. The first aggregate invocation completed 29 suites; the added export-safety suite was run with the runner's checked resume mechanism. All earlier required successes were retained. This is not a claim that one uninterrupted 30-suite process ran. [Aggregate results](evidence/c2/regression-results.json).
- A subsequent affected eight-suite rerun passed, including C.2 workflows, two origins, atomic/performance, localized states, smoke, in-memory and GitHub-path offline. After final shape-validation guards, the four real C.2 workflow/origin/atomic/export scripts and all unit/static checks passed again. [Eight-suite rerun](evidence/c2/final-regressions.json), [final four-suite rerun](evidence/c2/final-core-rerun.json).
- C.2 responsive review coverage: **552 cases = 3 plans × 23 locales × 8 widths** (320, 375, 390, 430, 768, 1024, 1440, 1920 px). All required review translation keys resolve, not only the main button. [Recovery results](evidence/c2/browser-backup-recovery.json).
- C.2 localized states: **230 cases**, comprising 23 real encrypted exports and nine controlled worker-error variants per locale. Controlled variants are explicitly mocks; real authentication, tamper, save failure, quota and abort behavior are exercised separately. [Localized results](evidence/c2/localized-state-results.json), [export safety](evidence/c2/export-safety.json).
- Catalog: **1,161 entries per locale**, including **37 new C.2 entries in each of 23 locales**, with no missing C.2 keys. This verifies engineering coverage; independent native-speaker review remains outstanding.
- The full synthetic recovery fixture has seven documents (five invoices, one quote, one credit note), two customers, two products, three payment/reversal events, three credit events, one historical sent reminder and two templates with generated links. Independent expected main-invoice values: total 100,000, paid 25,000, applied credit 10,000, outstanding **65,000 minor units**. Exact JSON comparisons preserve snapshots, signatures, branding, reference strings, differing document languages and user notes through save/reopen/offline.
- Two distinct ports provide genuinely different origins, with `/InvoicePico/` as source and a published-style `/CompanyTools/InvoicePico/` destination. The source's IndexedDB is inaccessible at the destination; selected-file verification writes nothing; explicit restore succeeds, source remains unchanged and destination opens offline. No POST/business-data upload was observed. [Origin results](evidence/c2/origin-migration.json).
- Existing C.1 storage/localized-state suites, A.1/A.2/A.3.1/A.3.2, A.4 PDF/offline, B.1 through B.4.4.2, branding/signature workflows, smoke and in-memory regressions pass. A.4 PDF includes its existing 60-PDF language/type matrix. The historical 7,544-case B-final global localization matrix was **not rerun** and is not presented as fresh C.2 evidence. [C.1 rerun details](evidence/c2/c1-regression-browser.json), [PDF pagination rerun](evidence/c2/pdf-pagination-regression.json).
- Screenshots inspected: [mobile restore review](evidence/c2/restore-review-mobile-fi.png), [desktop restore review](evidence/c2/restore-review-desktop-fi.png), [mobile Backups](evidence/c2/backup-mobile-fi.png).

One final evidence-capture command stopped because the Windows console could not encode a Unicode test-success character after the Node tests completed. The runner was repeated with UTF-8 output and completed; this was not suppressed as an application failure. Older tracked C.1/PDF evidence files rewritten by regression scripts were restored to their historical contents, with fresh measurements retained separately under `evidence/c2/`.

## Performance

Latest local Chromium synthetic measurements, milliseconds unless bytes are specified. The larger cases retain the complete financial-history fixture and add long-text customer/document records. These are one-run measurements under concurrent local test load, not service-level limits.

| Records | Preparation | Encrypt worker total | File bytes | Verify/decrypt total | Restore validation + transaction | Post-restore check |
|---|---:|---:|---:|---:|---:|---:|
| 25 | 11 | 958 | 57,588 | 761 | 20 | 4 |
| 1,000 | 45 | 783 | 1,267,725 | 777 | 78 | 60 |
| 10,000 | 355 | 1,123 | 12,487,742 | 2,476 | 593 | 304 |

The large case recorded PBKDF2 derivation at 117 ms for encryption / 172 ms for verification, 252 ms pre-encryption validation, 285 ms encryption/encoding, 11 ms decryption and 598 ms structural verification. A periodic main-thread probe continued (232 ticks), with a maximum observed 380 ms gap. Snapshot cloning and final main-thread validation/commit still cause short pauses; the interface is not claimed to be continuously frame-smooth for arbitrary data/device sizes. Chromium's optional heap estimate was 19.3 MB; it is **not peak memory**, excludes a reliable worker-peak measurement and is not a phone-memory guarantee. [Complete atomic/performance evidence](evidence/c2/atomic-performance.json).

## Boundaries and remaining work

- **NOT TESTED:** physical iOS/Android and desktop installation, live GitHub Pages/custom-domain deployment, physical storage destruction/recovery, independent security penetration review and native-speaker review. Browser mobile emulation and local published-path simulation do not establish these.
- File verification establishes supported authenticated readability/structure at that moment. Restore testing establishes observed local recovery, not future file availability, bank settlement, historical truth, publisher identity or protection against malware/browser extensions.
- V1 backups cannot provide a manifest/build provenance they never contained. Missing provenance remains unknown and legacy review is explicit. Unsupported or inconsistent records are blocked for investigation rather than silently discarded.
- Cancellation after transaction completion cannot roll back that completed workspace. The UI prevents a cancelled/superseded job from activating over a later action. A fully committed copy can remain and be inspected; it is not a partial restore.
- Browser transaction completion/persistence permission is not proof of survival after power loss, profile deletion, site-data clearing or device loss. Keep the encrypted file and password safely, separately, and check a restored copy before deleting the original data.
- C.3 and C.4 remain unstarted; their scope is not invented here. No cloud synchronization, production auth, Cloudflare/Firebase/Stripe deployment or automatic migration was added. Existing external legal, bank-reader/print-quality, real-bank QR and commercial-launch gates remain unchanged.
- Financial calculation code, payment/reference/barcode/QR algorithms, PDF pagination, subscription definitions and canonical legal contract bodies were not changed. The backup container advances; IndexedDB schema remains 1.

User instructions for both old-to-new-computer transfer and GitHub Pages to a **future** custom domain are in the [recovery and migration guide](BACKUP_RECOVERY_AND_MIGRATION_GUIDE.md). No production domain or authentication service is assumed to exist. No critical data-loss or unauthorized-overwrite defect was observed in the scoped acceptance tests. **No automatic Git commit or push was performed.**
