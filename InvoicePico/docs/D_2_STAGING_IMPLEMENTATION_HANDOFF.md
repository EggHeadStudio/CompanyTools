# D.2 staging implementation handoff

**Prepared 17 December 2026. D.2 NOT STARTED. Commercial launch BLOCKED.** This document describes the next reviewable work; it does not authorize an external account change, deployment, domain purchase, auth service or payment activation.

## Inputs required from owner

Use the [eight owner decision groups](D_OWNER_DECISIONS_REQUIRED.md). For staging, at minimum approve its specific scope, host/account ownership, hostname/base prefix, access policy, budget, operator and rollback/incident responsibility. A provisional demo brand may remain for a privately approved staging test; it must not be presented as a cleared commercial identity. Final seller/market/legal/pricing/provider decisions are prerequisites to corresponding account/billing/commercial work, not invented answers to unblock staging.

## Ordered engineering work after a separate D.2 request

1. Re-read D.1 state, pending register and exact final evidence. Agree whether D.2 is hosting/security only; do not infer payment/auth implementation from a staging request.
2. Produce a concrete staging deployment configuration using the existing empty-directory assembler. Keep `InvoicePico/` next to `CompanyToolsCore/src/v1/`. Choose an explicit origin/base prefix; do not rely on current GitHub paths implicitly.
3. Design host response headers/CSP against the real generated app, workers and local font/PDF/OCR dependencies. Review runtime GET cache exclusions **before** adding any auth/account endpoint. No secrets in static assets or browser build variables.
4. Configure separate staging service accounts/secrets only when authorized; choose infrastructure after terms, DPA, region, cost/abuse and operational review. The old Firebase/Stripe/Worker scaffold is not a provider decision or safe production baseline.
5. Before any real deployment, present the exact artifact hash, paths, headers, access policy, costs and rollback steps for review. Existing GitHub Pages CI remains demo-only. No commercial PASS can be obtained from D.1 flags; a production promotion workflow needs independently reviewed server architecture and approval evidence.
6. Once separately authorized and deployed, inspect actual HTTPS, headers, asset MIME, cache/scope, old-to-new update, interrupted/offline behavior, local IndexedDB/save/backup/PDF/financial integrity and base paths on staging. Test Firefox/WebKit/Safari and physical iOS/Android installed PWA in addition to available Chromium automation.
7. Test complete rollback to previous artifact/cache and recovery without database/schema changes. Keep the old origin accessible: manual encrypted export/verify/review/restore/inspect is the supported domain migration, not redirects or background cross-origin copying.
8. Produce actual staging evidence, remaining failures and scoped acceptance. Auth/billing sandbox, legal operations and commercial launch remain separately gated phases. Do not turn successful hosting into approval for accounts, subscriptions or country-law claims.

## Invariants and acceptance contract

- Stable id `invoicepico`; IndexedDB `invoicepico-local-v1`, schema 1/store workspaces; v1/v2 backup wire IDs/AAD unchanged; no account-driven record rewrite.
- Core 1.0.0 public v1 API, all 23 catalogs/1,166 current keys, independent document language/currency/locale, three unchanged demo tiers.
- Preserve calculations, reference schemes/OCR/barcodes/EPC, PDF layout/pagination, issued snapshots, event/credit/reminder/recurring/quote histories.
- Run current app/Core tests/checks and complete affected browser regressions on final source. Rerun global locale/width matrix if UI/routes/i18n materially change. Do not reuse historical counts as new executions.
- Build validates local imports, exact artifact bytes, required shell files, secret patterns and non-public file exclusion; `--demo --artifact` must pass. `--commercial` must remain BLOCKED while prerequisites are incomplete.
- A staging hostname can host the current DEMO channel. Setting the declaration to STAGING is deliberately rejected by today's demo-publication policy; a distinct staging-channel contract needs its own reviewed implementation/tests. Never set commercial approval to bypass it.
- Prove old workspaces reopen unchanged; v2 export/verify/atomic restore and frozen v1 readability; no API uploads of document data; no production credential/account/payment activation.

## Current commands and exit semantics

```powershell
# Repository root
node scripts/check-commercial-readiness.mjs --commercial --json
# Expected today: exit 2, Commercial release BLOCKED (not an engineering failure)
node scripts/check-commercial-readiness.mjs --demo
# Expected: exit 0 only for safe inactive demo configuration
node scripts/build-static.mjs EMPTY_ARTIFACT_DIRECTORY
node scripts/check-commercial-readiness.mjs --demo --artifact EMPTY_ARTIFACT_DIRECTORY
```

Exit 1 is malformed invocation, source/artifact error or unsafe demo. A demo pass does not mean release documents are approved; missing documents are still listed as commercial prerequisites. The checker cannot authenticate self-declared evidence, certify absence of every secret, scan Git history or enforce user authorization. It deliberately offers no commercial success path until a separately reviewed production implementation exists.
