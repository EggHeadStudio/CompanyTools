# Unified invoice status display

18 December 2026 — **focused engineering acceptance PASS**, shell **0.9.40**. D.1.2 has not started.

## Cause and correction

The Documents table and mobile cards rendered their prominent badge from the persisted lifecycle (`sent`), then appended a separately calculated payment label underneath. The editor deliberately excluded Paid/Overdue options. This produced the reported blue **Lähetetty** badge above **Maksetut laskut**, even though the financial resolver correctly reported full payment.

The existing presentation helper now feeds the editor's actual dropdown, Payment Tracking, desktop/mobile Documents and dashboard Recent documents. **Paid and Overdue are always present in the same dropdown as disabled informational options.** The current automatic option is selected. Partial payments and credit settlements receive their own selected informational option. Forged changes are rejected without writes; selecting the unchanged lifecycle resets the current automatic display. Valid lifecycle changes and existing cancellation rules remain.

Visual review also exposed an inherited mobile rule giving this nested selector only 46% of its label's width. A scoped automatic width/minimum width fixes the clipped caption. The native browser regression now measures the rendered selected caption and checks field containment, in addition to checking its actual text/value.

At 320px, a long customer name could also force the invoice card beyond its grid column. Only invoice cards now allow their existing customer-name ellipsis to shrink within that column; stored customer data is untouched.

| Authoritative state | Shared presentation |
|---|---|
| Draft / Cancelled | Draft / Cancelled, never Overdue |
| Issued, unpaid and not overdue | Sent |
| Actual cash payments cover the invoice | **Paid / Maksettu**, green |
| Issued, past due, positive outstanding | **Overdue / Myöhässä**, warning red; partial detail retained |
| Partial cash or credit coverage | Existing Partially paid / credited / covered labels |
| Fully covered by credits | Settled by credit; distinct from cash Paid |
| Fully covered by cash and credits | Settled by payment and credit |
| Reversal | Current resolver result immediately replaces the prior presentation |

No competing balance/date calculation was added. The existing financial resolver remains authoritative.

## Dashboard, chart and filters

Dashboard aggregation had passed only invoice documents to a resolver which also needs the linked credit notes. It now receives all workspace documents. Cash received, outstanding receivables and applied credits include issued invoices; drafts and cancelled invoices do not become receivables. The existing cash chart reads effective recorded payments from the same resolver, so credits never become cash revenue and reversed payments disappear from the curve.

Payment filters compare the resolver's settlement category. Cash Paid, full credit and mixed settlement are distinct categories; credit-settled invoices no longer appear as Unpaid. The existing Overdue filter is a due-date dimension and may also match a partial-payment invoice. No categories, cards or charts were added.

## Screenshots and executable results

Baseline screenshots were reproduced from unchanged HEAD `843ce07`, served from an isolated archive: [editor before](evidence/unified-invoice-status/before-editor-fi.png), [Documents before](evidence/unified-invoice-status/before-documents-fi.png).

Final rendered screenshots were visually inspected:

| Corrected state | Desktop | Mobile/touch |
|---|---|---|
| Editor: selected **Maksettu** | [1440px](evidence/unified-invoice-status/after-editor-paid-fi-1440.png) | [390px, full readable caption](evidence/unified-invoice-status/after-editor-paid-fi-390.png) |
| Documents: green **Maksettu** | [1440px](evidence/unified-invoice-status/after-documents-paid-fi-1440.png) | [390px](evidence/unified-invoice-status/after-documents-paid-fi-390.png) |
| Documents: warning **Myöhässä** | [1440px](evidence/unified-invoice-status/after-documents-overdue-fi-1440.png) | [390px](evidence/unified-invoice-status/after-documents-overdue-fi-390.png) |

| Executed check on the final runtime | Result |
|---|---|
| Focused unit tests | **21/21 PASS**, included in the application total |
| InvoicePico `npm test` / `npm run check` | **202/202 PASS** / **PASS** |
| CompanyToolsCore tests/checks | **19/19 PASS** / **PASS** |
| New real Chromium consistency suite | **PASS**, all three tiers × desktop/touch = six contexts; **78 status-case checks** |
| Actual confirmed payment and reversal | **PASS** in each context: Sent → full payment → Paid in Payment Tracking/dropdown/green Documents/recent row → reload → reversal reopens the balance; dashboard cash/outstanding/chart and filters agree |
| All 23 interface languages | **276 Paid/Overdue locale/state/device contexts**, **552 editor/list view checks**; both automatic options present and disabled, current value correctly selected; rendered captions checked for readable width |
| Responsive invoice status/list checks | **48 contexts** across 320, 375, 390, 430, 768, 1024, 1440, 1920px; field containment, no horizontal overflow and readable selected Finnish Paid caption |
| Existing relevant browser regressions | **12/12 PASS** across the documented final-source run and guarded resumption: payments, credit allocation, reminders, storage/conflicts, encrypted backups, user journeys, localization, controls, prior payment UX, offline/published path, cache update and in-memory workflows |
| Existing exact localization regression | **522 locale/state/width visits**, **38,218 text/attribute/option comparisons PASS**; catalogs remain 1,168 keys × 23 languages |
| Financial protection | **28/28 protected sources unchanged**; original issued invoice snapshots remain exactly unchanged through UI payment/status/reversal tests; backup v1/v2 and existing concurrency/duplicate/stale protections pass |
| Python syntax / `git diff --check` | **PASS** |

Proof: [final acceptance](evidence/unified-invoice-status/acceptance.json), [runtime fingerprints](evidence/unified-invoice-status/source.json), [unit/static ledger](evidence/unified-invoice-status/static-results.json), [new browser cases](evidence/unified-invoice-status/browser-results.json), [12-suite ledger](evidence/unified-invoice-status/regression-results.json), [protected files](evidence/unified-invoice-status/protected.json), [existing localization log](evidence/unified-invoice-status/logs/browser_d1_1_i18n_rendering.py.log).

The first final-source regression invocation exposed two stale UI expectations (the old plural payment caption and a formerly unique detail selector now present in both header and Payment Tracking), plus an asynchronous camera-error assertion made before its toast appeared. Tests now assert the actual effective badge and dropdown together, check both partial-detail locations, and await the existing visible camera-error condition. Financial assertions and detection remain intact. Those three suites then passed on the **same unchanged runtime** in the [guarded resumption](evidence/unified-invoice-status/regression-resume.log); the [initial log](evidence/unified-invoice-status/regression-acceptance.log) and preliminary logs are retained. Earlier layout/probe attempts are preserved separately and excluded from final acceptance.

**No unresolved defect remains in the requested status-display scope.**

## Changed files and boundaries

- `src/app.js`: shared badge/dropdown rendering and refresh, Documents/mobile/recent rows, Payment Tracking, filters, dashboard resolver inputs and issued-only aggregation.
- `src/invoice-payment-ui.js`: pure dropdown options and filter mapping using the existing resolver result.
- `styles.css`: scoped existing status colors and wrapping for badges and the selected dropdown value.
- `src/app-config.js`, `sw.js`: shell/cache **0.9.40** so existing installations receive the fix.
- New `tests/unified-invoice-status.test.mjs`, `tests/browser_unified_invoice_status.py`, `tests/run_unified_invoice_status_acceptance.py`, `tests/verify_unified_invoice_status_acceptance.py`.
- `tests/browser_invoice_payment_status_ux.py` and its fixture assert the newly required effective dropdown/options, with a fresh evidence directory; the partial detail is checked separately in the header and Payment Tracking. `tests/browser_b4_2_payments.py` checks the actual Paid/partial badge and dropdown together instead of the superseded plural caption. All amount, history, race, backup and snapshot assertions are retained.
- `tests/browser_d1_1_control_actions.py`: await the actual visible asynchronous camera-denial toast before retaining the existing recovery assertions; no camera/OCR application code changed.
- This report, `DEVELOPMENT_STATUS.md` and fresh evidence under `docs/evidence/unified-invoice-status/`.

All status captions reuse existing translations in all **23 locales**, with **1,168 keys per locale**. No catalog, financial algorithm, payment/credit history, issued snapshot, numbering/reference/barcode, database schema, backup v1/v2 format, Core API, subscription capability, legal document or unrelated application feature was changed. Normal confirmed test transactions append records through the existing ledger APIs.

Physical phones and native assistive technology are not certified by these Chromium desktop/touch tests. No commit, push, publication or commercial activation. D.1.2 is not started.
