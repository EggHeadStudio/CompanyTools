# InvoicePico development status

**Status reviewed:** 9 December 2026

**Current translation catalog:** 767 complete entries in each of 23 locales after Release Closure B.1 (747 entries at the A.4 acceptance checkpoint).

## Release Closure A.4 — final engineering localization acceptance

**Engineering localization acceptance: PASS.** All 23 supported locales contain 747 catalog entries. The completed global browser audit covered 39 screen/state groups at eight widths (7,176 locale/state/width combinations) and reported zero untranslated application-owned strings or accessibility attributes, horizontal overflow cases, or browser page errors. Focused A.1–A.3.2, PDF, offline/PWA, in-memory workflow and 44 unit-test checks passed.

The first aggregate run exposed two stale verifier assertions; both were fixed and passed when rerun individually. A later aggregate rerun passed through A.3.2 and was interrupted during its repeated global matrix. Thus acceptance is based on the completed first global run plus completed targeted reruns; one post-fix aggregate invocation did not finish end-to-end. See [`RELEASE_CLOSURE_A_4_FINAL_REPORT.md`](RELEASE_CLOSURE_A_4_FINAL_REPORT.md) and [`RELEASE_CLOSURE_A_4_TEST_RESULTS.json`](RELEASE_CLOSURE_A_4_TEST_RESULTS.json).

### Remaining release tracks

- **B — independent linguistic QA:** not complete. All 23 machine-assisted locales need native-speaker/professional review, especially invoicing, tax, payroll, payment, cancellation and regional Portuguese terminology.
- **C — commercial production readiness:** blocked. Seller/jurisdiction and market details, production authentication and checkout, legal review, customer-rights and incident workflows, hosting/security verification and country-specific compliance remain unresolved. No production readiness claim is made.
- **Deployment/device verification:** the GitHub Pages subpath and offline behavior were simulated locally; live deployment, installation on real devices, safe-area and touch behavior were not checked.

No new B/C/D scope was started, no commit or push was made, and no changes were made to protected calculations, database schema, backup encryption format, OCR algorithm, signature geometry, legal contract bodies, payment integrations or hero artwork.

## Release Closure B.1 — professional invoice fields and payment-reference foundation

**Engineering implementation: PASS.** Invoice number, customer reference / purchase order and payment reference are separate. Customer references render in live preview and exported PDFs. Optional visibility works with workspace defaults, document overrides and frozen issued-document appearance; required identity, address, tax/registration and bank fields remain conservatively visible. The same visibility resolver drives preview and all three PDF layouts.

The FI/DE/EE/NL/SE payment-profile registry supports account-country and seller-country suggestions plus workspace and per-document choices. Only no-reference and unstructured manual entry are selectable; no national validation, generator, barcode or QR is claimed. New data persists through save/reload, duplication, language switching and encrypted-backup round trip. All three demo tiers keep core invoice fields and visibility controls. The reported payment-terms digit corruption was not reproduced in the focused browser regression.

The catalog now contains 767 entries per locale. Final checks passed: 52/52 unit tests, syntax checks, B.1 browser acceptance across all eight requested widths and 23 locale switches, B.1 Classic/Modern/Compact PDF visibility checks, A.3.2 settings/localization regression, A.4 PDF and offline/PWA regressions, in-memory workflow and `git diff --check`. The complete earlier A.4 7,176-case global matrix was not repeated for this release; its acceptance record is preserved. Details are in [`RELEASE_CLOSURE_B_1_REPORT.md`](RELEASE_CLOSURE_B_1_REPORT.md).

### Remaining B.2 work

- Implement and validate national reference standards with authoritative rules and test vectors before exposing them as functional schemes.
- Add payment-reference generation and supported barcode/QR encoders only after validation.
- Add country-specific mandatory-field rules and perform native-speaker review for the 23 interface locales.
