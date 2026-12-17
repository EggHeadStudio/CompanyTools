# CompanyToolsCore architecture — C.3

This inventory records the C.3 extraction. Core's public v1 API remains 1.0.0; C.4 advances the app shell to v0.9.36 and the app catalog to 1,166 keys without moving domain rules into Core. Current integrated acceptance and D-phase boundaries are in [C.4](RELEASE_CLOSURE_C_4_REPORT.md).

## Baseline and repository structure

InvoicePico is a static native JavaScript ES module application. `index.html` loads `src/app.js` with `type="module"`; app modules use relative imports. The npm scripts run Node tests/syntax checks, not a browser bundler. Locally vendored UMD pdf-lib 1.17.1 and fontkit 1.1.1 are loaded by the PDF subsystem; local Noto Sans fonts support searchable text. OCR's existing optional engine behavior is unchanged. No new framework, runtime package resolver, CDN or crypto dependency is introduced.

Before C.3, the repository contained `.github/workflows/deploy.yml`, `InvoicePico/` and its development launcher. CI assembled selected InvoicePico files, `src`, `assets` and optional `locales` into a Pages artifact. It did not publish arbitrary repository siblings. Simply adding a sibling import would therefore have broken deployment.

After C.3:

```text
CompanyToolsCore/
  package.json                 private ESM; Core 1.0.0
  src/v1/
    index.js                   explicit public exports
    config.js                  validated immutable app configuration
    i18n.js                    pure lookup/formatting/negotiation
    storage.js                 capabilities/estimates/persistence/categories
    operations.js              cancellable operation, sanitized diagnostics
    backup.js                  app-owned adapter contract; no crypto
    ui.js                      escaped text primitive
  tests/                       focused Node tests
    harness/                   independent developer-only consumer
scripts/build-static.mjs        shared artifact assembler for CI/tests
InvoicePico/
  src/app-config.js             product identity, native language metadata
  src/...                      existing application and business resources
  docs/...                     existing documentation convention
```

No empty speculative packages or future product modules were created. Documentation stays under InvoicePico's existing `docs` convention; the Core README links to it.

## Responsibility and extraction inventory

| Classification | Existing capability | Decision / owner |
|---|---|---|
| A — application-specific | `model.js`, payment ledger/credit/quote rules, recurring scheduling, reminders | InvoicePico; unchanged calculations, IDs, event semantics and schedules |
| A — application-specific | 23 catalog resources, seller jurisdiction, document language, regulatory evidence, plan definitions | InvoicePico; catalogs never imported by Core |
| B — reusable | Language negotiation/metadata lookup, translation fallback/interpolation | Core i18n; called by existing public `i18n.js` wrappers |
| B — reusable | Quota normalization, Storage API capabilities/persistence, storage error categories | Core storage; called by InvoicePico's existing health service |
| B — reusable | Repeated escaped text helper in app/backup review | Core UI; identical escaping in both consumers |
| B — reusable | Local async cancellation/status and safe diagnostic projection | Core operations; fallback backup jobs use the operation, harness exercises errors |
| C — potentially reusable, coupled | `storage-health.js` session metadata, save tracker, workspace merge/integrity inspection | State and financial link checks remain InvoicePico; only isolated general helpers extracted |
| C — potentially reusable, coupled | Theme/branding CSS tokens, dialogs, navigation, preview and editor layout | Retained; product-specific selectors/overrides make a CSS move unjustified. Escaped text is the small shared UI primitive |
| D — security-critical | `backup-crypto.js`, `backup-validation.js`, worker wire protocol, restore remapping | Retained byte-for-byte; only adapter declaration and fallback orchestration consume Core |
| D — security-critical | `db.js` transaction wrappers, revisions, stale-tab merges, event idempotency | Retained; DB constants read the validated app configuration, without schema or transaction changes |
| E — better unchanged | PDF renderer/pagination, OCR engine, signature geometry, legal contracts, payment reference/FI barcode/EPC QR algorithms | No extraction; domain behavior and externally unresolved acceptance gates stay as before |

Each extraction removes the corresponding app implementation or duplicate while preserving the existing wrapper API. Generic formatters are available to the independent harness; InvoicePico financial/date formatting is deliberately retained in its model to preserve rounding/date semantics.

## Dependency direction and initialization

`InvoicePico → CompanyToolsCore/src/v1`; Core imports only local Core leaves. Its barrel lists explicit exports. Graph tests reject external/product imports and cycles. Core imports have no browser API access, registration, permission prompt, storage mutation or network request; a fresh-process test installs throwing browser API getters before import.

InvoicePico app configuration imports the Core config leaf, owns all 23 native language metadata entries and declares existing DB/backup identities. `i18n.js` consumes that metadata while retaining all application phrases and DOM translation machinery. Catalog initialization invokes translation helpers during module evaluation; fallback uses the already initialized imported config to avoid a temporal-dead-zone read of a later local constant.

`backup.js` defines the InvoicePico adapter using its existing verifier/encryptor. The worker continues using C.2 crypto directly. The no-worker fallback calls that adapter through a cancellable Core operation. No new universal importer, application state manager or initialization-order-dependent registration exists.

## Storage, security and backup boundaries

Database identity remains **`invoicepico-local-v1`, version 1, store `workspaces`**. No database rename, migration or bulk data rewrite occurs. Core knows none of the workspace/financial schema; the app supplies authoritative reads, reversible probes, transaction rules and final committed-save status.

App IDs and namespaces prevent accidental naming collisions. They do not form a security sandbox on one origin. Another same-origin script can access IndexedDB; stronger origin separation and any later auth/security architecture require their own scope. Core does not upload data, share customers or synchronize tools.

Backup v1/v2 identities, exact PBKDF2/AES-GCM profiles, AAD, manifest, validators and frozen compatibility fixture remain C.2-owned. The shared backup contract declares app identity/format/versions and requires app-owned callbacks. A requested adapter-owner mismatch fails before callbacks. The callback must still authenticate the file and enforce its exact format/schema; declaring a compatible cipher or calling a contract does not make arbitrary JSON trustworthy. The harness's synthetic verifier rejects unrelated content and offers no encryption/export. No InvoicePico backup can pass as harness data.

Common `publicError` output includes only approved names and caller-whitelisted static codes. It excludes arbitrary messages, stacks and record content. Raw operation rejections remain available to trusted app handlers and must not be directly rendered as public diagnostics. Text interpolation returns ordinary text; callers must use `escapeHtml` or DOM `textContent` for presentation.

## Static deployment and offline

CI now calls `node scripts/build-static.mjs publish`. The same assembler is used by published-path browser tests and the C.2 destination-origin simulation. It copies production app assets and `CompanyToolsCore/src`, creates the existing root redirect, rejects symlink trees/nonempty destinations, and checks static relative module targets. It excludes Node tests, the harness, documentation and npm packages. It does not delete a destination or rely on symbolic links.

Published shape:

```text
<origin>/CompanyTools/InvoicePico/index.html
<origin>/CompanyTools/InvoicePico/src/app-config.js
<origin>/CompanyTools/CompanyToolsCore/src/v1/…
```

All Core imports are relative and same-origin; neither `/CompanyTools/` nor an npm package name is hardcoded in import URLs. `basePath` documents the current deployment, while relative resources also work under local `/InvoicePico/`. App config is not a router rewrite. Serving only InvoicePico's folder is insufficient now; serve the repository root or the complete generated artifact.

InvoicePico shell **v0.9.35** precaches `app-config.js` and all seven Core modules. A controlled app client's same-origin subresource requests can use its service worker even though the sibling resource is outside the registration path. Tests actually restart offline, import Core and run health/backup/PDF workflows; path reasoning alone is not the acceptance evidence. The shell still contains static resources only, never workspace records, decrypted backups, passwords or keys. Updates remove old InvoicePico shell caches without altering IndexedDB.

## Compatibility, measurements and remaining work

Core is private **1.0.0**, compatibility `1.x`. The API contract defines the version policy; future tools provide their own metadata/catalogs/adapters. There is one developer test consumer, not a second implemented commercial product. Per-app storage/crypto/restore policy is never supplied by a global registry.

The [C.3 completion report](RELEASE_CLOSURE_C_3_REPORT.md) records before/after raw sizes, repeated local startup/navigation/lookup/health/offline measurements, three-plan/23-locale/responsive acceptance, B/C regressions and physical/live-test limitations. No performance benefit is assumed from moving code; new contracts and validation have a measurable small cost. Vendor/font assets are not duplicated.

C.4 was not started. Its implementation brief is not part of C.3, so no exact product feature list can be asserted. Remaining external release gates include the previously documented physical-device/live deployment, native-speaker/legal/security, physical barcode/bank reader and banking-app checks. These are carried forward, not implemented under an invented C.4 scope. No Git commit or push was performed.
