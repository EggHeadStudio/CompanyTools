# Release Closure D.1 — Commercial foundation

**17 December 2026. D.1 commercial foundation: COMPLETE; owner decisions and external approvals remain pending; commercial release stays BLOCKED.** D.2 has not started. No Git commit, push, deployment, account creation, domain purchase, provider activation or business-data upload was performed.

## Actual baseline and scope

Work began on clean commit **`7883718ddd6bfdabe03abd0dc1776d559460e8fc`** (`C_4 done`). Fresh tests before code edits passed **167/167 InvoicePico**, **19/19 CompanyToolsCore** and both syntax checks. The C.4 source/evidence was inspected, including the actual catalog, API, database/backup identities, billing scaffold, legal/privacy registers, commercial blockers, hosting workflow and assembler. [Baseline evidence](evidence/d1/baseline.json).

Confirmed baseline: Core **1.0.0**, compatibility `1.x`; shell/app config **0.9.36**; private npm development metadata **0.9.0**; **1,166 source keys in each of 23 locales**; Simple/Advanced/Entrepreneur demo tiers; IndexedDB **`invoicepico-local-v1`, schema 1, store workspaces**; backup v1/v2 identities. The earlier C.4 36-suite/8,464-case results were verified as historical evidence, not initially claimed as new D.1 executions. D.1 subsequently reran the relevant suites and the whole current matrix, as recorded below.

Current shell/config is **0.9.37** so existing users receive the updated runtime files. The SW asset paths, HTTP-cache refresh rule, data schema, encrypted formats, plan definitions and Core API are unchanged. No production authentication, live payments or cloud document storage was activated.

## Identity, decisions and market boundaries

| Concept | Actual state |
|---|---|
| Parent brand | EggHeadStudio, existing umbrella branding; not proof of registered merchant identity |
| Working product name | InvoicePico, retained provisionally |
| Final commercial name | Unconfirmed; no approved finalist shortlist found in current repository documentation |
| Legal seller / merchant | Unconfirmed; no country, registration, tax ID, address or monitored contact invented |

Workspace organization profiles and sample invoice companies are document-issuer data, not the software merchant. GitHub ownership and logos do not verify a legal business. Public machine configuration contains non-sensitive statuses/null decisions only; private identity evidence must remain outside the public repository/static artifact.

Deliverables:

- [Commercial decision register](D_COMMERCIAL_DECISION_REGISTER.md): identity, merchant, commercial model, markets and production-service records, status/evidence/date/impact/action/owner; unknowns remain pending.
- [Owner decisions](D_OWNER_DECISIONS_REQUIRED.md): eight concise groups covering brand, seller, markets/customers, commercial policy, hosting/domain, auth, payment/merchant model and privacy/legal/operations ownership.
- [Name clearance framework](PRODUCT_NAME_CLEARANCE_FRAMEWORK.md): exact/similar/spoken marks, goods/services/classes, pending/registered entries, FI/EU/non-EU scope, domains, software use, native-language review and candidate evidence template. Official PRH/EUIPO/TMview/WIPO/ICANN starting points checked; no candidate-specific clearance, replacement name, registration or domain availability approval asserted.
- [Market and claims matrix](D_MARKET_SCOPE_AND_CLAIMS_MATRIX.md): actual FI/EE/DE/NL/SE visual presets versus translation, currency/reference/PDF mechanisms, fiscal/official integration, independent review and launch authority. All initial sales/seller/buyer country decisions remain pending. No UI language or preset approves a country.

Existing currency allowlist and calculations remain unchanged. No national tax algorithm, fiscal integration, subscription price or unsupported workflow was enabled. Existing legal contract bodies remain byte-identical.

## Implemented configuration and executable gates

`src/release-readiness.js` now owns **COMMERCIAL_STATE**, a detached, deeply frozen strict declaration. Unknown/missing keys, unknown states, invalid types, unsupported schema and service-activation settings fail closed. It separates identity, markets, 13 prerequisite gates/evidence references, channel, approval and inactive services. LEGAL_CONFIGURATION retains its existing blank legal-display fields; its brand labels derive from the declaration and its old checklist cannot approve this build.

Defaults: **DEMO**, commercial approval **false**, auth **NOT_IMPLEMENTED**, billing **DISABLED**, entitlements **DEMO_ONLY**, API base empty and Firebase disabled. No browser preference, localStorage payment flag or workspace plan establishes approval. `BILLING_CONFIG` is derived/frozen, and checkout/portal reject before network access even with forged tokens or tiers.

The D.1 contract deliberately has **no commercial READY/PASS path**, including when someone supplies fake externally-reviewed statuses/references or fills names/countries. Production activation is not implemented. A future real approval/activation path requires a separately reviewed server architecture, implementation and evidence contract; a client boolean is not authorization.

| Mechanism / actual command from repository root | Result / meaning |
|---|---|
| `node scripts/check-commercial-readiness.mjs --commercial --json` | **BLOCKED, native Node exit 2**; missing owner decisions, unverified gates, absent server authorization/activation and disabled billing are listed |
| `node scripts/check-commercial-readiness.mjs --demo` | **PASS, exit 0** for safe inactive demo configuration; does not approve commerce |
| Same demo command with `--artifact DIRECTORY` | **PASS** for the actual **94-file** assembled public tree |
| Invalid arguments / unsafe demo / missing required source inputs | Nonzero failure; no activation |

The Node preflight inspects current validated config, persisted identity contracts, inactive billing, the explicit CI demo command, shell/config version agreement, required release-document presence, public file boundaries and credential patterns. Artifact bytes must match their corresponding source files, including the generated root page; required entry files must exist. It rejects injected env/backup/docs/maps, modified billing assets and recognized credential shapes without echoing credential values. Symlinks/import escape/non-local production imports are also guarded by the assembler.

Document existence is not approval; missing documents are reported as commercial prerequisites while normal safe demo development remains possible. Pattern scanning does not prove absence of all secrets, inspect all Git history, authenticate an approval reference or certify live security. Public/client flags do not enforce paid access. [Actual built-artifact gate evidence](evidence/d1/release-gates.json).

`scripts/build-static.mjs` performs the demo safety assertion before succeeding. `.github/workflows/deploy.yml` explicitly repeats `--demo --artifact publish`. Existing user-controlled GitHub Pages demo publication remains available; this workflow cannot treat DEMO as paid-launch approval. No production promotion workflow or Cloudflare deployment was created.

## Public claims and architecture

Landing/pricing/sign-in/billing already disclose local demo access, no sale price/trial/payment/renewal, no secured accounts and disabled checkout. Those premium surfaces and functionality remain intact. One help answer overstated “no third-party scripts” despite locally vendored PDF/OCR libraries. It now reuses the already translated IndexedDB/backup explanation from the landing FAQ. **Zero new catalog keys; all 1,166 retained**, no copied-English filler or legal-body translation. The changed answer is positively checked in all 23 languages with the first FAQ open.

Current-source corrections to older nonhistorical readiness material distinguish searchable Unicode PDF, local pdf-lib/fontkit/Noto/Tesseract dependencies and authenticated v2 backup from older raster/native-OCR/240,000-only descriptions. Dated original review context is retained. No canonical contract clause was rewritten.

[Architecture foundation](D_PRODUCTION_ARCHITECTURE_FOUNDATION.md) documents static hosting → selected future identity → independently verifying backend → provider/webhook → server-owned entitlement metadata. Business documents, contacts, histories, notes and PDFs remain local by default; encrypted file portability remains independent of login. It covers shared profiles, same-origin/XSS access, logout without document deletion, loss/recovery, cache integrity, script exposure, forged sessions/plans, webhook ordering/replay, downtime, secrets and support boundaries.

[Security decisions](D_PRODUCTION_SECURITY_DECISIONS.md) compares managed identity, another OIDC service, self-hosting and restricted staging access. No provider is selected because it appears in the old scaffold. Official provider documentation/processing terms were checked as research, not proof of this owner's accepted contracts, region, account availability or compliance. Session/revocation/recovery/deletion, server authorization, HTTPS/headers/CSP, dependency/log/secrets controls, retention and operational ownership remain required future work.

Display name/logo/domain can later change through reviewed work; stable app/database/backup IDs, AES-GCM header semantics, event IDs, issued snapshots, document numbers and ownership must not change for branding. New-domain migration remains explicit encrypted export → verify → review → restore → inspect; redirects cannot access another origin's IndexedDB.

## Final automated and real-browser results

All results below were actually executed on the final runtime/build fingerprints. [62-file fingerprint](evidence/d1/final-source.json), [unit/static gates](evidence/d1/unit-static-results.json), [37-suite results](evidence/d1/regression-results.json), [full global matrix](evidence/d1/global/I18N_SOURCE_AUDIT.json), [strict final attestation](evidence/d1/acceptance-attestation.json).

| Check | Executed result |
|---|---|
| InvoicePico unit tests | **178/178 PASS**, including **11 new D.1 tests** |
| CompanyToolsCore unit/public API tests | **19/19 PASS** |
| App/Core syntax checks | **2/2 PASS** |
| Relevant existing full browser runner + D.1 | **37/37 PASS**, across documented final-source resumptions |
| Fresh global localization/responsive matrix | **8,464 PASS** = 46 states × 23 locales × 8 widths |
| Global native option checks | **69,368 PASS** |
| Catalog | **1,166 per locale**; no missing/empty/placeholder/corrupt-value findings |
| Text / attributes / options / collisions / overflow / page errors | **0 unresolved findings** |
| D.1 focused browser | **6 environment/tier runs**; **736** four-route/23-locale/eight-width cases; fake flags blocked, no mutating/payment/auth requests |
| Changed help answer | Exact expected translation in all 23 locales; two mobile/desktop images visually reviewed |
| Source preservation | **26 protected modules unchanged** (LF-normalized comparison), including all seven Core modules, finance/storage/crypto/PDF/OCR/i18n/legal |
| Artifact / offline / actual update | PASS: both URL trees, all three tiers, published-path PWA, actual 0.9.36 → 0.9.37 update, interrupted/offline fallback, exact DB retention and existing v2 readability |
| Storage/recovery/finance | PASS: six real separate-tab contention cases; frozen v1 and v2 verification/atomic restore; six offline full-history recovery chains with independent Node decryption/PDF checks |
| Large-workspace regression | PASS: 25/1,000/10,000 synthetic records; raw results retained, not a quiet comparative benchmark or phone-speed claim |
| `git diff --check` | PASS |

Widths: **320, 375, 390, 430, 768, 1024, 1440, 1920**. Independent interface/document language, unsaved content, routes/modals/customer/currency/totals and preferences are covered by current A/B/C suites/global checks. The global 8,464 total above is a **new D.1 execution**, not reused historical C.4 evidence. The focused D.1 script's scope field says it does not itself execute the separate global script.

Browser environment: Windows, Node **24.20.0**, Python **3.12.10**, Playwright Chromium **156.0.8078.4** and installed Edge used by applicable existing suites. Firefox/WebKit binaries unavailable: **NOT TESTED**. Physical iOS/Android, installed-device PWA and live production remain **NOT TESTED**. [Environment](evidence/d1/browser-environment.json).

Further evidence: [focused demo safety](evidence/d1/demo-safety-browser.json), [protected source](evidence/d1/protected-source.json), [actual SW update](evidence/d1/update/service-worker-update.json), [fresh recovery](evidence/d1/rerun-historical/evidence/c4/full-recovery.json), [real contention](evidence/d1/rerun-historical/evidence/c4/reliability-races.json), [visual review](evidence/d1/visual-review.json). Fresh reruns of old output paths were copied under `evidence/d1/rerun-historical/`; original tracked A/B/C evidence was restored. Original acceptance reports were not rewritten.

### Failures, harness corrections and resumptions

An initial candidate run completed suites 1–3 before the final help-copy correction; it was stopped and **not counted** as final-source acceptance. Final execution restarted at suite 1. Runtime/build fingerprints then remained unchanged:

1. Invocation 1 passed **1–15**, failed **16** because the QR harness hard-coded shell 0.9.36. It now compares the exact active cache to validated app-config version 0.9.37; all QR/PDF checks remain. [Original results](evidence/d1/final-invocation-1-results.json), [diagnostic](evidence/d1/final-invocation-1-diagnostic.json).
2. Invocation 2 passed **16–26**, failed **27** because the artificial import-stripping single-script harness initialized Stripe before its new COMMERCIAL_STATE dependency. Actual native-module browser runs already worked. The harness now orders dependencies and uses its existing module-scope wrapper pattern. [Results](evidence/d1/final-invocation-2-results.json), [failure log](evidence/d1/final-invocation-2-bundle-failure.log).
3. An extra invocation of **27** started before the harness fix had applied (the preceding edit used the wrong working directory). It repeated that failure and is retained in [invocation 3](evidence/d1/final-invocation-3-results.json); it is not counted as a pass.
4. Invocation 4 passed **27–33**, then **34** timed out waiting 30 seconds for an initial SW controller after fixture reload in the development Entrepreneur context; Simple/Advanced had passed. Added diagnostic listeners only. No runtime, timeout or recovery assertion changed. [Results](evidence/d1/final-invocation-4-results.json), [original timeout](evidence/d1/final-invocation-4-recovery-timeout.log).
5. Invocation 5 passed **34–37**, including all six recovery chains and actual old/new SW update. The controller timeout did not recur; its root cause remains unconfirmed and staging/device first-load acceptance is still required.

Final successful ranges are **1–15; 16–26; 27–33; 34–37**, not one uninterrupted first-attempt run. Logs are retained under `evidence/d1/logs/`. A separate new D.1 browser candidate twice read a transient 2–3 px scroll extent while later element rectangles/direct loading fit. Its harness now waits for fonts and the same 120 ms viewport settlement used by existing A.3.2 before unchanged assertions; the complete 736-case standalone and final runner executions passed. [Diagnostics](evidence/d1/diagnostic-initial-browser-runs.json). No CSS change, English ignore, threshold relaxation or suppressed application control was used.

## Source and test inventory

Production/config/build files changed: `src/release-readiness.js`, `src/stripe.js`, the single FAQ answer in `src/app.js`, version in `src/app-config.js`/`sw.js`, `package.json` scripts, new `scripts/commercial-readiness.mjs` and `scripts/check-commercial-readiness.mjs`, assembler and `.github/workflows/deploy.yml`.

New tests: `d1_launch_readiness.test.mjs`, `browser_d1_demo_safety.py`, `run_d1_acceptance.py`. Existing harness changes: `core.test.mjs` checks actual frozen billing values instead of a source regex; `browser_b3_2_epc_qr.py` current cache version; `browser_in_memory.py` dependency/scope preservation; `browser_c4_update.py` actual previous/current committed versions and archived build dependencies; `browser_c4_full_recovery.py` timeout diagnostics only. No assertion was disabled. A/B/C production algorithms and CompanyToolsCore were not rewritten.

Eight required D.1 documents were created. README, development status, commercial blockers, integration/readiness material and dated technical correction notes were updated. Existing privacy/legal analysis is still unapproved; current notes do not supply legal acceptance.

## Mandatory acceptance matrix

| Area | Result |
|---|---|
| C.4 baseline confirmed | PASS — actual source, evidence and fresh baseline units/static |
| Identity separation | PASS |
| Product-name review framework | PASS — process, not clearance |
| Commercial decision register | PASS |
| Owner-input gaps identified | PASS |
| Market-scope boundaries | PASS — none commercially approved |
| Centralized demo/release configuration | PASS |
| Commercial release defaults blocked | PASS |
| Automated release checker | PASS — commercial BLOCKED is expected |
| No fake entitlement activation | PASS |
| Existing billing remains disabled | PASS |
| Public-facing claim review | PASS — precise existing translated FAQ reused |
| Production architecture foundation | PASS — design only |
| Security/data-flow model | PASS — not certification |
| Brand-independent data compatibility | PASS |
| Static deployment compatibility | PASS — local actual artifact |
| CompanyToolsCore compatibility | PASS |
| Existing financial data unchanged | PASS |
| Encrypted v1/v2 backups preserved | PASS |
| Three demo tiers functional | PASS |
| 23-locale compatibility | PASS |
| Offline/PWA | PASS — scoped local Chromium evidence |
| Relevant regressions | PASS — documented resumptions |
| D.2 implementation handoff | PASS — D.2 not started |

## External decision status and exact next prerequisites

| External decision / gate | Status |
|---|---|
| Final product brand | PENDING_OWNER_DECISION |
| Trademark clearance | PENDING_EXTERNAL_REVIEW |
| Legal seller identity | PENDING_OWNER_DECISION |
| Initial sales countries / customer categories | PENDING_OWNER_DECISION |
| Legal/tax/privacy review | PENDING / BLOCKED for commercial activation |
| Production hosting | NOT IMPLEMENTED; GitHub Pages is the existing demo |
| Production authentication | NOT IMPLEMENTED |
| Live billing | DISABLED |
| Commercial launch | BLOCKED |

Physical devices, independent security/accessibility/native-speaker review, calibrated FI barcode printing, actual bank-app QR acceptance and country-specific fiscal/legal approval remain open. No universal legal, bank, security, accessibility, payroll or permanent-storage certification is asserted. The unexplained first-install controller timeout is retained as a staging acceptance risk, not hidden by the successful rerun.

[D.2 handoff](D_2_STAGING_IMPLEMENTATION_HANDOFF.md) requires explicit scope, owner-approved host/account/hostname/base path, staging access/budget/operator/rollback responsibility, security-header/cache design and a concrete reviewable artifact before any deployment. Auth/payment/commercial work additionally needs the corresponding identity/market/provider/privacy/legal decisions. A staging hostname can retain DEMO mode; today's preflight rejects a channel-only switch to STAGING/PRODUCTION. No owner decision is converted into external legal verification.

**Conclusion: D.1 commercial foundation is complete. Owner decisions and external approvals remain pending; commercial release stays BLOCKED. No D.2 implementation, Git commit or push occurred.**
