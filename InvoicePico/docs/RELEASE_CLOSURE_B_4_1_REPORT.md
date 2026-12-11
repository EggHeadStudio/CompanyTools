# InvoicePico — Release Closure B.4.1

**Engineering implementation and local acceptance: PASS**  
**Reviewed:** 11 December 2026  
**Service-worker shell:** `invoicepico-shell-v0.9.24`

## Delivered

### Quote validity and local lifecycle

- Quote documents store `validUntil` as a document date and optional `validityNotes` separately from general notes. Existing valid-until dates are retained by import sanitation; new quote duplicates get the fresh default validity date and draft history.
- Date validation checks real calendar dates and requires validity on or after the issue date. Expiry is derived from the saved issue/status/date without rewriting the historical status.
- Quotes support draft, issued / ready to send, accepted, declined, expired (derived), and converted states. Issue, acceptance and decline are recorded as local user-declared actions; the UI expressly says InvoicePico does not send or verify delivery or acceptance.
- Issued quotes preserve their dates and validity notes and lock those controls. Status history is bounded and stored with the quote.
- Quote PDF labels use Document Language while date formatting uses the workspace formatting locale. Validity notes remain searchable text. Browser acceptance switched Interface Language while keeping Document Language and validity unchanged, reloaded the draft, and confirmed PDF output.

### Quote-to-invoice conversion

- Conversion is available from the accepted quote and requires confirmation. One IndexedDB read/write transaction creates a draft invoice and updates the source quote.
- The invoice receives a fresh ID and invoice number; the original quote remains stored. The invoice keeps `sourceQuoteId` and `sourceQuoteNumber`; the quote stores generated invoice IDs. Repeated/concurrent conversion calls return the existing linked invoice instead of creating another.
- Customer, seller snapshot, currency, document language, commercial lines, quantities, prices, discounts, VAT, shipping, reference, terms, notes, branding and visibility settings are carried over. The existing calculation engine is reused and the converted total is checked against the quote.
- The converted invoice starts as an unpaid draft with a fresh due date. Quote number/validity, previous payment reference, barcode/QR payload, issued lock, and any claimed verified authorization are not copied as new invoice data. Regulatory material is retained only as unverified source provenance.
- Deleting a source quote is not required for invoice access; duplicate quotes have no source/conversion links. Encrypted backup round-trip retains both sides of the relation and status history.

### Receipt payment details

- Receipt payment methods are manually recorded as not specified, bank transfer, cash, card, mobile payment or other, with an optional short note/reference.
- Preview and searchable PDF render the selected method and note when the receipt payment-information visibility setting is enabled. Empty notes are omitted.
- The editor warns users not to enter card numbers or security codes and states that the information is not processed or verified. Receipt entry does not alter invoice balances or create a payment ledger.

### Plans, localization and mobile layout

- Core quote creation, lifecycle and conversion remain available on Simple, Advanced and Entrepreneur. Existing plan differences for branding remain intact.
- Added 36 B.4.1 translation entries in each of 23 locales, bringing the merged source catalog to **931 keys per locale** (34 new unique source keys; two reused keys). Unit checks verify complete nonempty locale coverage.
- The mobile overflow fix constrains only the quote editor's document-details status control at small widths, using a dedicated card class supported without `:has()`.
- Service-worker shell cache advanced to v0.9.24 and precaches `src/i18n-b4-1.js`.

## Acceptance results

| Area | Result |
|---|---|
| Quote validity, issue/acceptance history and date preservation | PASS |
| Quote-to-invoice conversion and total consistency | PASS |
| Repeat conversion protection and source/invoice links | PASS |
| Fresh numbering and payment-reference/code safety | PASS |
| Receipt method and searchable PDF details | PASS |
| Simple, Advanced and Entrepreneur | PASS |
| 23-locale catalog completeness | PASS — 931 keys per locale |
| Browser localization/responsive matrix | PASS — 6,808 combinations, 37 states × 8 widths × 23 locales |
| Encrypted backup relation round-trip | PASS |
| Offline/PWA under `/CompanyTools/InvoicePico/` | PASS |
| Focused B.4.1 browser workflow | PASS |
| Existing payment, PDF and country-layout regressions | PASS |
| Unit tests | PASS — 94/94 |
| Syntax and whitespace checks | PASS |

The focused B.4.1 browser workflow covered all three plans at 320, 375, 390, 430, 768, 1024 and 1440 px. It checked save/reload of validity fields; Interface Language switching while Document Language stayed English; issued-field locking; searchable quote validity text; quote conversion and source navigation; repeat conversion returning the same invoice; fresh quote duplication; receipt preview and PDF payment labels; and browser error/overflow checks. The eight-width localization matrix additionally covered 1920 px.

The localization matrix reported zero missing or empty catalog keys, placeholder mismatches, untranslated UI text candidates, horizontal overflow cases, or browser page errors. The matrix also exercised an unsaved draft while changing interface language and verified that its route, content, Document Language and financial data remained stable.

Browser regression scripts passed for B.1 invoice fields, B.2.1 references, B.2.2 Swedish OCR, B.3.1 Finnish payment barcodes, B.3.2 EPC QR, B.3.3.1 searchable PDFs and B.3.3.2 country layouts/regulatory evidence. A.4 PDF acceptance passed with 60 PDFs across 12 document languages and five document types. A.4 offline/PWA acceptance passed under the GitHub Pages base path: all locales and B.4.1 translations were cached, the prior shell cache was removed, and IndexedDB data remained. The in-memory UI/PDF/backup workflow passed; that harness explicitly does not establish real IndexedDB persistence.

The focused PDF pagination browser test used short, unique descriptions and verified searchable text, each line exactly once, payment-code labels on page 1, totals and page footers, and no blank continuation pages:

| Invoice lines | Pages | Lines by page |
|---:|---:|---|
| 1 | 1 | 1 |
| 10 | 3 | 2, 6, 2 |
| 28 | 6 | 2, 6, 6, 6, 6, 2 |
| 30 | 6 | 2, 6, 6, 6, 6, 4 |
| 100 | 18 | 2, then sixteen pages of 6, then 2 |

Page capacity depends on descriptions and payment-code/footer material. The existing A.4 PDF benchmark separately observed 1-, 30- and 100-line fixtures at 2, 10 and 27 pages; those fixtures include different content and are not directly comparable with the focused short-description fixture. No broad PDF density rewrite was made. Some whitespace remains and should be considered during the later global PDF layout QA.

## Completion matrix

| Area | Result |
|---|---|
| Quotation validity | PASS |
| Quote status lifecycle | PASS |
| Quote-to-invoice conversion | PASS |
| Duplicate conversion protection | PASS |
| Correct invoice numbering | PASS |
| Financial value consistency | PASS |
| Source document linking | PASS |
| Payment reference safety | PASS |
| Receipt payment method | PASS |
| Searchable PDF output | PASS |
| Three subscription tiers | PASS |
| 23-locale UI acceptance | PASS |
| Backup/restore | PASS |
| Offline/PWA | PASS |
| Responsive acceptance | PASS |
| Existing regression tests | PASS |

## Scope and known limitations

- Acceptance is local engineering verification only. No live GitHub Pages deployment or physical-device installation was performed.
- Local “accepted” and “issued” quote states do not prove customer consent, email delivery or receipt. InvoicePico still has no acceptance-verification or delivery integration.
- Receipt payment information is user-entered and unverified; no reconciliation, payment processing, invoice balance tracking, reminders or ledger was added.
- Native-speaker review, physical Finnish barcode print-quality/bank-reader acceptance, real banking-app EPC acceptance, and country-specific legal/tax authority approval remain external gates. This work does not claim production legal, tax or payment compliance.
- Broader PDF density/layout optimization remains for the later PDF QA phase.
- No Git commit or push was performed.

## Changed files

- `src/model.js` — quote statuses, validity validation, conversion mapping and receipt payment-method sanitation.
- `src/db.js` — atomic, repeat-safe quote-to-invoice conversion and reciprocal source links.
- `src/app.js` — quote lifecycle and duplicate behavior, conversion UI, document links, receipt fields and plan availability.
- `src/pdf.js` — searchable quote validity and receipt payment details.
- `src/i18n.js`, `src/i18n-b4-1.js` — merged B.4.1 strings and 23 locale translations.
- `styles.css` — narrow mobile document-details/status layout.
- `sw.js`, `package.json` — offline shell version/module list and syntax-check coverage.
- `tests/b4_1.test.mjs`, `tests/browser_b4_1.py`, `tests/browser_b4_1_pagination.py` — lifecycle, encrypted-backup, browser-flow and page-count checks.
- `tests/browser_b3_2_epc_qr.py`, `tests/browser_i18n_a4_offline.py`, `tests/browser_in_memory.py` — keep existing regression harnesses aligned with the new shell version, cached localization module and flattened test bundle.
- `docs/DEVELOPMENT_STATUS.md` — current key total and B.4.1 status.
