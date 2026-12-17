# D-phase readiness handoff

**Prepared:** 16 December 2026. **Status:** implementation handoff only; D-phase work has not started. Local C-phase acceptance and external commercial gates are separate. See [final acceptance](RELEASE_CLOSURE_C_FINAL_ACCEPTANCE.md) and [C.4 evidence](RELEASE_CLOSURE_C_4_REPORT.md).

**D.1 update, 17 December 2026:** [D.1 commercial foundation is complete](RELEASE_CLOSURE_D_1_REPORT.md); [D.2 is not started](D_2_STAGING_IMPLEMENTATION_HANDOFF.md). The original C.4 handoff below retains its checkpoint context. Current shell/config is 0.9.37; stable Core/database/backup contracts remain unchanged. Production auth/billing/hosting and owner/external approvals remain unresolved; commercial launch stays BLOCKED. Use the current [decision register](D_COMMERCIAL_DECISION_REGISTER.md) and D.2 handoff rather than interpreting the original “not started” wording as the latest status.

## Architecture and invariants to preserve

- Native static ES modules, hash routes, no runtime bundler/framework. Serve the repository root during development; InvoicePico imports sibling `CompanyToolsCore/src/v1/` modules.
- Core **1.0.0**, compatibility `1.x`, explicit exports and app-owned catalog/storage/backup adapters. No import-time I/O or business rules. Keep old-major paths compatible; breaking changes need a separately planned major.
- `scripts/build-static.mjs` assembles an empty artifact with `InvoicePico/` beside `CompanyToolsCore/src/v1/`. CI calls this same assembler. Public app path is `/CompanyTools/InvoicePico/`; local path is `/InvoicePico/`. The developer harness, docs and backup fixtures are excluded. Shell **v0.9.36** caches static transitive modules only.
- IndexedDB **`invoicepico-local-v1`, schema 1, store `workspaces`**. Local records are not account-authorized cloud records. Transaction completion, revisions, stale-tab guards and per-operation idempotency remain authoritative. Do not silently rename/migrate the database when branding or hosting changes.
- C.2 v1/v2 backup profiles are app-owned and unchanged: v1 PBKDF2-SHA256 240,000; v2 600,000, AES-256-GCM, header AAD/encrypted manifest, strict schema/financial validation, review and atomic new-workspace restore. Passwords are not retained/recoverable by a server. File verification is not proof of future retention, publisher identity or historical truth.
- Interface language, document language, formatting locale, currency, jurisdiction and payment profile are independent. Current catalog: **1,166 keys × 23 locales**. Three demo tiers remain Simple, Advanced, Entrepreneur; they are not production entitlements.
- Preserve calculations, issued snapshots, quote links, append-only payment/credit/reversal histories, reminder snapshots and recurring occurrences. Preserve all frozen backup and independently decoded PDF/payment-code tests.

## Decisions and evidence needed before implementation

| Prerequisite | Required input / acceptance |
|---|---|
| Product/company identity | Confirm final product name/brand clearance, legal seller, jurisdiction, contact/support channels, business details and commercial terms. Current labels are provisional; do not infer a verified legal entity from a logo |
| Target markets | Explicit supported countries, customer categories, tax/payroll/fiscal claims and authority workflows. Visual country presets are not compliance certification |
| Domains/origins | Choose staging/production origins, HTTPS, static security headers, service-worker scope and rollback policy. Account for same-origin access to IndexedDB; app namespaces are not authorization |
| Data handling | Approve a real data-flow/subprocessor/retention model. Existing business data stays local; hosting/authentication must not silently enable uploads or synchronization |
| Authentication | Select a supported provider, server verification/session/revocation/account-recovery/deletion requirements and authorization boundaries. Demo workspace selection is not authentication |
| Billing | Confirm provider, currencies/prices/taxes/consumer terms, backend-trusted entitlements and sandbox acceptance. Existing `BILLING_CONFIG.enabled` remains false; no live payment keys or endpoints are active |
| Legal/privacy | Qualified review of provider details, policies, consumer withdrawal/cancellation, contact and incident/access/deletion workflows, durable confirmations and language policy. Existing authoritative drafts are not professional legal approval |
| External validation | Physical iOS/Android and installed PWA updates, real browsers/assistive technology, accessibility, independent security and native-speaker review, printed-barcode calibration and real bank/QR tests |

## Proposed implementation order with review gates

1. **Approve identity, markets and scope.** Resolve owner decisions above; define explicit release claims and excluded countries/features. Do not activate accounts, payments or production contracts while seller/terms are unresolved.
2. **Design the production security/data model.** Threat-model origins, static supply chain, local data, session/auth boundaries, permissions, backup UX and incident response. Define what an account can access and how local workspaces remain distinct. Plan reviewable migrations only if needed.
3. **Build a staging hosting path.** Preserve the tested static tree and relative imports; review HTTPS/security headers/cache behavior and rollback. Validate real-device PWA installation/update and older backup readability. No production deployment is authorized by this handoff.
4. **Implement and test authentication/account controls in staging.** Verify tokens/session state server-side; test revocation, recovery, authorization, account closure and failure/offline modes. Do not reinterpret a browser-local workspace as a secure account resource or upload it automatically.
5. **Implement billing in sandbox.** Bind approved server-owned price IDs to backend-verified entitlements; validate signed webhooks, idempotency/replay, out-of-order events, cancellation/refund policy and reconciliation with account state. Client-selected demo plans must never grant commercial access. Protect secrets server-side and test provider outages. Live activation requires separate approval.
6. **Finish legal/privacy/release workflows.** Supply verified seller/support channels, reviewed contracts and required consumer functions with confirmations/receipts. Match disclosures to actual hosting/auth/payment/data flows. Decide document retention/export/deletion and accessibility requirements with qualified reviewers.
7. **Run staging release acceptance.** Reuse the complete A/B/C gates on final source. Add actual Firefox/WebKit/Safari/physical-device, installed-PWA, accessibility and independent security evidence. Obtain country/tax review and any required barcode/bank/authority evidence. Recheck all 23 locales and sensitive financial terminology with native speakers.
8. **Request explicit commercial-release authorization.** Present final staging evidence, remaining exclusions, operational support/incident ownership and rollback/recovery plan. Publish/activate production services only after approval. Keep the old origin's data available until a user has verified an exported file and inspected a restored new-origin copy.

## Manual domain/device migration remains the supported path

A future custom Cloudflare domain is not assumed to exist. Redirects cannot grant it access to the GitHub Pages origin's IndexedDB. Users must export an encrypted file at the old origin, retain its password separately, verify/review/restore at the new origin and inspect records/PDFs before deleting old data. This is manual portability, not cloud sync or automatic migration. See [recovery guide](BACKUP_RECOVERY_AND_MIGRATION_GUIDE.md).

## Prioritized remaining risks

| Severity / item | Evidence and component | Impact / next phase | Blocks local C closure? | Blocks commercial release? |
|---|---|---|---|---|
| High — production identity/auth/billing/legal absent | Demo-only identity; billing disabled; legal/provider prerequisites unresolved | No secure commercial account/contract/entitlement path. D phases 1–6 | No, explicitly out of scope | Yes |
| High — external security/device/accessibility acceptance absent | C.4 uses isolated local browser automation; physical/live/independent reviews not performed | Unknown production/device/assistive-technology behavior. D staging acceptance | No | Yes until required evidence |
| High — country/bank claims unverified | Existing B-phase gates: calibrated FI print quality, real bank reader/QR and unsupported authority workflows | Cannot claim bank certification or universal fiscal/tax compliance. External specialists/market scope decision | No | Yes for those claims/markets |
| Medium — native-speaker review absent | Catalog completeness/placeholder/browser checks are engineering evidence only | Terminology can still need professional correction. D localization QA | No | Yes for language-release approval |
| Medium — large data/device limits | Local 10,000-record measurements, bounded file/record limits; heap is not peak | Some work remains on main thread; no universal phone-speed guarantee. Reassess on target devices | No observed critical regression | Depends on target acceptance |
| Scoped limitation — optional OCR engine not precached | Existing shell deliberately omits optional engine binaries | Offline OCR is not promised; keep disclosure and test target engine availability | No | Blocks any unsupported complete-offline-OCR claim |
| Inherent local-storage/recovery limits | Browser/profile deletion, physical failure, uncommitted edits and lost file/password are outside transaction guarantees | Retain separate encrypted files/passwords and check restored copies; no absolute durability claim | No | Must be disclosed and operationally addressed |
| Low — local test-fixture timing sensitivity | C.4 retains initial startup timeouts and resumed runs; missing demo-navigation/frame waits were corrected and local server accept queues increased | Keep startup/network diagnostics and deterministic readiness waits in CI; repeat real staging/device first-load acceptance | No; all final-source cases completed | No standalone blocker; production availability acceptance is still required |

This is a bounded list of observed gaps/limits, not a speculative feature backlog. No D-phase code, cloud deployment, account backend, payment activation, cross-app synchronization, second product, Git commit or push was performed.
