# InvoicePico — Release Closure B.4.3.1

**Status: COMPLETE for the scoped local workflow.** This implementation adds linked credit notes and a separate credit-allocation ledger. It does not process refunds or claim universal tax compliance. B.4.3.2 has not been started.

## Implementation

- An issued invoice can create an independent credit-note draft with its own ID and number, original-invoice ID/number/date, customer and seller snapshots, correction reason, copied eligible lines, and the original tax/discount treatment. Partial and full line quantities are supported. Quantity and cumulative credit checks prevent crediting above the original eligible quantity or total. Credited amounts use a consistent positive-credit convention and are shown as **TOTAL CREDIT**.
- Issuing the credit note freezes an issuance snapshot. The source invoice, its total, and its archived snapshot are not rewritten. Source line descriptions, prices, discounts and tax rates remain tied to the invoice. Invalid or unverified regulatory provenance is preserved as unverified, not copied as an approval.
- Payment events and credit allocations remain separate append-only records. One shared financial resolver computes invoice total, cash payments, applied credit, and outstanding amount in integer minor units. Example verified: €1,250 invoice − €500 payment − €300 credit = €450 outstanding. Credits do not become cash receipts or revenue.
- Credit application is explicit, confirmed, currency- and customer-matched, limited by both the issued note's unapplied amount and current invoice balance. Fully paid invoices cannot receive an allocation; excess credit remains unapplied. No refund is created.
- Allocation reversal requires a reason, preserves the original event, and does not cancel the issued note. Repeated operations are protected by stable operation IDs. IndexedDB read/write transactions serialize competing cash and credit writes; the browser race accepted one of two balance-competing operations and left a non-negative balance. Cross-workspace use was rejected.
- The invoice editor shows separate totals and linked credit notes. The credit-note editor links back to the source invoice and shows issued, applied, unapplied and outstanding amounts. Documents and dashboard use the shared balance resolver.
- Searchable Unicode PDFs show the note's own identity, original invoice reference, original issue date when available, corrected items/taxes and correction reason. Credit notes omit bank details, payment references, payment terms and QR/barcode payment instructions. Existing issuance snapshots remain unchanged.
- Credit-note workflows are available on Simple, Advanced and Entrepreneur. All **32 B.4.3.1 source phrases** are populated in all **23 interface locales**. The complete catalog has **1,025 keys per locale** with zero missing translations. User-entered reasons and customer data remain untouched.
- The service-worker shell is `invoicepico-shell-v0.9.26`; the translation module is included in the shell and browser bundles.

## Acceptance matrix

| Area | Result |
|---|---|
| Credit-note creation and independent numbering | PASS |
| Partial/full quantities, discounts and VAT context | PASS |
| Original invoice reference and source preservation | PASS |
| Credit application and separate payment ledger | PASS |
| Outstanding balance and unapplied-credit handling | PASS |
| Settled-by-credit vs. cash-paid distinction | PASS |
| Append-only correction and reversal | PASS |
| Concurrency, duplicate operations and workspace isolation | PASS |
| Editor, documents and dashboard integration | PASS |
| Searchable PDF and payment-instruction suppression | PASS |
| Issued snapshots preserved | PASS |
| Simple, Advanced and Entrepreneur | PASS |
| 23-locale catalog and B.4.3.1 browser workflow | PASS |
| Encrypted backup/restore | PASS |
| Offline/PWA regression | PASS |
| Responsive B.4.3.1 browser acceptance | PASS |
| Existing regression tests | PASS |

## Verification

- `npm test`: **113/113 passed**. Includes partial and full credits, mixed VAT/discount arithmetic, eligible quantity limits, positive credit convention, separate settlement, excess-credit cap, reversal, plan availability, sanitizer and encrypted backup round trip.
- `npm run check`: passed. `git diff --check`: passed.
- `tests/browser_b4_3_1_credit_notes.py`: passed on all three plans. The workflow recorded a partial payment, created/issued/applied a linked credit, reloaded, navigated in both directions, reversed the application, restored an encrypted backup and independently searched the PDF text. The 23 interface languages and 320, 375, 390, 430, 768, 1024, 1440 and 1920 px widths were checked. Competing payment/credit and credit-allocation requests, repeated operation IDs and cross-workspace use were checked.
- A.2 editor localization passed for 23 locales and five document editors; A.3.1 and A.3.2 passed. The global localization/responsive browser matrix passed **7,176 combinations**; catalog unit checks confirmed all 1,025 keys per locale after this batch.
- A.4 searchable PDF acceptance passed for **60 PDFs** across 12 document languages, five document types and all three invoice layouts. Credit-note cases explicitly assert that no IBAN, payment reference or payment terms are emitted.
- A.4 offline/PWA acceptance passed under `/CompanyTools/InvoicePico/`: all locales and the new module were available offline, prior shell cache was removed, and IndexedDB data remained. The in-memory workflow passed with no browser errors or mobile overflow.
- B.1, B.2.1, B.2.2, B.3.1, B.3.2, B.3.3.1, B.3.3.2, B.4.1, B.4.1 pagination and B.4.2 browser regressions passed. The B.3.1 fixture now pins due dates so its expected payment barcode does not drift with the calendar. The B.3.2 shell assertion was advanced to v0.9.26.

## Legal and operational limits

The correction document identifies the original invoice, in line with the referenced EU VAT Directive and Finnish Tax Administration guidance. Requirements can vary by jurisdiction and transaction type; this implementation does not claim that generic credit notes satisfy every country's tax, fiscal-clearance or structured e-invoicing rules. See the [EU VAT Directive, Articles 219 and 226](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX%3A02006L0112-20250414) and [Finnish Tax Administration guidance on VAT invoicing](https://www.vero.fi/syventavat-vero-ohjeet/ohje-hakusivu/48090/laskutusvaatimukset-arvonlisaverotuksessa3/).

Refund processing, customer credit wallets, cross-invoice transfers, bank reconciliation, statutory authority clearance, certified accounting records and professional legal/accounting review remain outside this batch. The remaining planned scope is B.4.3.2; it was not started.

## Source changes

`src/model.js`, `src/db.js`, `src/app.js`, `src/pdf.js`, `src/i18n.js`, new `src/i18n-b4-3-1.js`, `styles.css`, `sw.js`, `package.json`, new focused unit/browser tests, regression-test updates and `docs/DEVELOPMENT_STATUS.md`.

No Git commit or push was made.
