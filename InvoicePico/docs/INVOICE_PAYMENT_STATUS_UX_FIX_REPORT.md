# Invoice status and payment entry UX correction

18 December 2026. **Focused engineering acceptance PASS; commercial release BLOCKED.** This correction is complete before D.1.2. No D.1.2 redesign, provider activation, Git commit or push.

## Baseline and reproduced causes

Started from clean `527dfde` (`D.1.1 done`). Existing application/Core checks and financial model were read before implementation. Baseline shell/config 0.9.38, 23 catalogs with 1,167 keys each; Core 1.0.0, unchanged IndexedDB identity/schema and encrypted v1/v2 formats.

The invoice header rendered only the editable lifecycle selector. The existing authoritative `calculateInvoiceFinancialSummary` already knew the cash, credit, outstanding and overdue states, but this information appeared separately in Payment tracking. The payment form explicitly initialized `amount` to an empty string, used the workspace date/currency locale to parse it, and did not display the invoice/customer/allocation reference beside the entry. Its currency hint occupied a separate grid cell, making the amount row confusing on desktop.

[Actual baseline values](evidence/invoice-payment-status-ux/before.json), [before paid header](evidence/invoice-payment-status-ux/before-paid-header-fi.png), [before dialog](evidence/invoice-payment-status-ux/before-payment-dialog-fi.png).

## Effective status rules

The existing editable Draft / Sent / Cancelled selector remains. A separate integrated read-only live indicator in the same header uses **only the existing authoritative financial resolver**. There is no second balance or due-date calculation.

| Condition supplied by the existing resolver/lifecycle | Header presentation |
|---|---|
| Draft | Draft; never overdue |
| Cancelled | Cancelled; never overdue |
| Inconsistent financial data | Payment data needs review; no false Paid |
| Fully covered by actual recorded payments | Paid |
| Fully covered by applied credit | Settled by credit; not a cash payment |
| Fully covered by cash and credit | Settled by payment and credit |
| Issued, outstanding and overdue | Overdue, with a secondary partial-payment/credit label where applicable |
| Partial cash / credit / combined coverage | Partially paid / Partially credited / Partially covered |
| Otherwise unpaid, including zero-total without a payment | Unpaid |

Paid and Overdue are never editable lifecycle options. The change handler also rejects forged/manual legacy Paid/Overdue values. Existing cancellation guards are retained. The presentation helper does not mutate the invoice or history. It refreshes on financial commits, reversals, credit operations, editor summary updates, reload and language changes.

## Payment dialog and exact amount handling

The dialog now presents invoice number and saved customer snapshot, outstanding balance, a full-width editable received amount, payment date/method, existing invoice payment reference, optional bank transaction reference, note, Review payment and the existing explicit native confirmation.

- Opening pre-fills the exact outstanding **integer minor-unit** balance. A presentation-only formatter uses BigInt to split whole/fractional units and Intl for locale formatting, without introducing financial rounding or changing model arithmetic.
- Finnish EUR 100,050 minor units displays as `1 000,50` (the browser formatter uses a non-breaking grouping space). JPY follows its existing zero-decimal rule. All 16 supported currencies and 23 interface locales are covered by exact parser round trips, including safe-integer limits.
- The active interface locale is captured when the dialog opens and is also passed to the existing parser. This numeric format remains stable for that dialog when Interface Language changes, so an already edited value is preserved and not reinterpreted. Document Language, currency and the independent workspace date/currency preference do not change.
- Zero, negative, malformed and excessive amounts are rejected. Opening or dismissing confirmation writes nothing. A zero-balance entry attempt explains that there is no outstanding balance.
- Duplicate submissions are guarded while the form is submitting; the existing operation ID and IndexedDB idempotency/serialization remain authoritative for repeated operations and stale retries.
- If a stale operation is rejected, the current authoritative workspace/balance/header are reread, while the open form and its edited amount/note remain intact. The user can correct and retry; no automatic payment or overwrite is performed.

## Identity and reference findings

| Existing concept | Actual field / handling |
|---|---|
| Stable internal customer identity | Customer `id`, linked by invoice `clientId`; retained internally, not presented as an official customer number |
| User-facing customer number | No dedicated customer-number field or defined numbering system exists. A generic customer `reference` field exists; it is not repurposed as an official customer number |
| Invoice number | Invoice `number`; clearly displayed read-only in payment context |
| Invoice allocation/payment reference | Existing `paymentReference.value` and scheme; displayed read-only when present. No new reference is generated or allocated |
| Actual bank transaction reference | Payment event `transactionReference`; optional and initially empty. Only user-provided information is stored here |

When no payment reference exists, the invoice number and customer remain the matching context. No new allocation input, schema migration, customer number or bank/provider identifier was introduced. Historical bank references retain their existing meaning. Manual-payment and unverified-bank disclaimers remain visible.

## Localization and visuals

The status/context/form labels reuse existing source keys. One actual zero-balance explanation is translated in all 23 catalogs, bringing each to **1,168** entries. The affected existing Lithuanian/Latvian currency-help entries were corrected (their wording had been swapped). Explicit source spans prevent stale labels in an open dialog; numeric input and user data remain untouched.

[After Finnish desktop header](evidence/invoice-payment-status-ux/after-paid-header-fi-1440.png), [after mobile header](evidence/invoice-payment-status-ux/after-paid-header-fi-390.png), [after desktop dialog](evidence/invoice-payment-status-ux/after-payment-dialog-fi-1440.png), [after mobile dialog](evidence/invoice-payment-status-ux/after-payment-dialog-fi-390.png). The native rendered Finnish paid header and dialogs were visually inspected. Final-run [English desktop](evidence/invoice-payment-status-ux/after-dialog-en-1440.png), [Finnish mobile](evidence/invoice-payment-status-ux/after-dialog-fi-390.png), [Estonian mobile](evidence/invoice-payment-status-ux/after-dialog-et-390.png) and [Swedish mobile](evidence/invoice-payment-status-ux/after-dialog-sv-390.png) dialogs were also inspected: labels, accents, amount, reference separation and review action are readable without overlapping controls. Both desktop/mobile screenshots for all four pilot languages are retained. Physical iOS/Android and native device keyboards are not available in this environment.

## Files and protected boundaries

- `src/app.js`: integrated automatic header indicator, reference context, prefill/parser locale, validation/submission guard, non-destructive stale-state refresh.
- `src/invoice-payment-ui.js`: pure status presentation and exact input formatting; no financial resolver replacement.
- `src/i18n-payment-ux.js`, `src/i18n.js`: one 23-language explanation and the affected LT/LV correction.
- `styles.css`: scoped invoice-header and payment-dialog layout/contrast/wrapping.
- `src/app-config.js`, `sw.js`: shell 0.9.39 and both local modules in the offline shell.
- `package.json`: syntax checks include the new modules.
- New tests: `tests/invoice-payment-status-ux.test.mjs`, `tests/invoice_payment_status_fixture.mjs`, `tests/browser_invoice_payment_status_ux.py`, `tests/run_invoice_payment_status_acceptance.py`, `tests/verify_invoice_payment_status_acceptance.py`.
- Existing `tests/c3_core_integration.test.mjs`, `tests/d1_1_product_quality.test.mjs` and `tests/browser_c4_update.py`: key-count assertions increase by exactly one. `tests/browser_in_memory.py`: includes the two actual new modules and isolates the translation pack's private constants in its historical concatenated harness.
- Existing D.1.1 browser scripts `browser_d1_1_conditional_actions.py`, `browser_d1_1_control_actions.py`, `browser_d1_1_i18n_rendering.py`, `browser_d1_1_ocr_image.py`, `browser_d1_1_performance.py`, `browser_d1_1_product_audit.py`, `browser_d1_1_user_journeys.py`, `browser_d1_1_visual_review.py`: optional evidence directory so historical evidence is preserved. Assertions and detection thresholds are retained.
- This report, `docs/DEVELOPMENT_STATUS.md` and fresh evidence under `docs/evidence/invoice-payment-status-ux/`; historical tracked evidence is restored after execution and fresh reruns are copied into this release's evidence directory.

No changes to financial calculations, ledger/credit algorithms or events, invoice/reference numbering, barcodes/EPC QR, PDF algorithms, issued snapshots, IndexedDB identity/schema, backup wire formats, Core public API, subscription plans, legal documents or commercial safeguards.

## Final executed acceptance

**PASS on final runtime 0.9.39.** The independent [final attestation](evidence/invoice-payment-status-ux/final-attestation.json) verifies the [runtime/build fingerprints](evidence/invoice-payment-status-ux/final-source.json), unchanged baseline HEAD `527dfdeeeb5d9a188aeb70a97dce221c3f909e6b`, complete passing ledgers, protected modules, publication gates and whitespace check.

| Executed check | Actual final result |
|---|---|
| InvoicePico `npm test` | **198/198 PASS**, including 17 new focused tests |
| InvoicePico `npm run check` | **PASS**, including both new runtime modules |
| CompanyToolsCore tests/checks | **19/19 PASS**, syntax **PASS** |
| Required existing + focused browser suites | **45/45 PASS** across the documented final-source run and port-configuration resumption |
| Status scenarios | **13 scenarios in each of six tier/device contexts**, including unpaid, paid, partial, overdue, overdue partial, draft, cancelled, full credit, mixed cash/credit, cash reversal, credit reversal, partial credit and partial mixed coverage |
| Three-tier compatibility | Simple, Advanced, Entrepreneur; actual desktop 1440px and mobile/touch 390px browser contexts |
| Dialog localization/edit preservation | **138 locale/tier/device contexts**: 23 languages in each of six contexts; current amount/note nodes preserved on language changes |
| Affected UI matrix | **552/552 PASS**: three screen/state groups × 23 locales × eight widths (320, 375, 390, 430, 768, 1024, 1440, 1920) |
| Matrix translation options | **26,312 checks**, no untranslated text/attributes/options, missing/empty keys, placeholder/corruption failures, layout collisions, horizontal overflows or page errors |
| Exact editable amount formatting | **1,840 parser round trips**: 23 locales × 16 currencies × five integer values, including safe-integer limits; Finnish `1 000,50` and JPY fractional rules checked |
| Partial/full/reversal financial workflow | Confirmed 25,000 minor-unit partial leaves **75,050**; confirmed remaining payment totals **100,050** and immediately shows Paid; cash/credit reversals update the header without rewriting invoice snapshots |
| Two-tab stale review and duplicate submits | **PASS**: stale full payment rejected, edited amount/note retained, refreshed outstanding shown, corrected retry creates exactly one additional event; repeated submit does not duplicate entries |
| References and issued snapshots | **PASS**: invoice/customer/current reference retained; missing reference generates nothing; optional bank reference starts empty and stores only user-entered text; original invoice snapshots remain exactly unchanged |
| Encrypted backups, storage/conflicts, PDF/banking codes | Existing B/C/D regression assertions **PASS**, including v1/v2, credit allocation/reversal, reminders, recurring templates, conflict/retry and PDF/reference/barcode/EPC behavior |
| Offline/PWA, cache update and published path | **PASS**, including actual old-to-new service-worker/cache activation with existing data preserved and subsequent offline restart |
| Protected source comparison | **28/28 unchanged** against baseline HEAD, including financial/storage/crypto/reference/PDF/Core and protected assets |
| Publication preflight | Demo **PASS/exit 0**; assembled artifact **PASS/exit 0**, **96 files**, no docs/tests/evidence published; commercial **BLOCKED/expected exit 2** |
| Quiet existing D.1.1 product measurement | **Three fresh runs PASS**; draft/save/language switch/preview/PDF/reopen work, editor DOM retained, no OCR assets loaded without OCR use; no before/after speedup or physical-device performance claim |
| Python syntax and Git whitespace | **PASS**; unchanged historical A.2 test emits two Python 3.12 escape-sequence warnings in the full compile log, without a syntax failure |

Executable details: [unit/static ledger](evidence/invoice-payment-status-ux/unit-static-results.json), [45-suite ledger and durations](evidence/invoice-payment-status-ux/regression-results.json), [focused workflow](evidence/invoice-payment-status-ux/focused-browser.json), [affected matrix](evidence/invoice-payment-status-ux/matrix/I18N_SOURCE_AUDIT.json), [protected-source comparison](evidence/invoice-payment-status-ux/protected-source.json), [publication gates](evidence/invoice-payment-status-ux/release-gates.json), [quiet measurement](evidence/invoice-payment-status-ux/focused/performance-product.json), [Python compile](evidence/invoice-payment-status-ux/python-syntax-results.json), [final focused Python syntax](evidence/invoice-payment-status-ux/focused-python-syntax.json).

The first final-source aggregate invocation completed all suites but the older smoke script attempted its default port 8765, where no server was running. The runner was corrected to supply the actual shared server URL on port 8766. A guarded resumption reran the same smoke assertions, all four unit/static gates, protected-source and publication checks; all passed without runtime changes. The original failing log is preserved under `preliminary-attempts`; [initial aggregate log](evidence/invoice-payment-status-ux/acceptance.log) and [successful resumption](evidence/invoice-payment-status-ux/acceptance-resume.log) make this explicit. Earlier fixture revision-guard and synthetic-button placement failures, and interrupted runs superseded by the final capitalization fix, remain preliminary evidence and are not counted as passes. No detection, existing assertion or threshold was disabled or weakened.

**No unresolved defect was found in the focused engineering acceptance scope.** Broader D.1.1 backlog and environmental limits below remain open.

### Reproduction

Serve the repository root on `http://127.0.0.1:8766/` before running the browser scripts. From the repository root, `python -X utf8 -u InvoicePico/tests/run_invoice_payment_status_acceptance.py` executes the unit/static checks, 45 browser suites and protected-source/publication gates. The runner explicitly supplies the shared test URL; the older smoke script otherwise defaults to port 8765. `--resume-failed` retains passing suite results and requires the same runtime fingerprint; it does not skip failed assertions.

The separate affected matrix uses the existing `browser_i18n_coverage.py` with `INVOICEPICO_I18N_ONLY_ROUTES=/app/doc/invoice,/app/doc/invoice#payment-summary,/app/doc/invoice#payment-modal` and an absolute `INVOICEPICO_I18N_OUTPUT` pointing to this release's `matrix` evidence directory. All existing detection and assertions remain active. Run `python -X utf8 InvoicePico/tests/verify_invoice_payment_status_acceptance.py` only after both runs complete; it rejects missing/failed results or changed runtime sources.

## Remaining limits and next work

Physical mobile devices, actual bank/provider verification, OS print/file dialogs and native assistive-technology certification are not tested. Browser touch emulation and actual local IndexedDB transactions are distinguished from those environments. This batch does not approve the 23 catalogs linguistically or resolve all lower-priority D.1.1 UX/terminology findings. The LT/LV help example specifically affected here is corrected; broader review remains D.1.3 work.

Authentication, billing and cloud services remain inactive; commercial release remains BLOCKED. No external publication, Git commit or push. D.1.2 is not started.
