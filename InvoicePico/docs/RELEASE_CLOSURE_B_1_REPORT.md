# InvoicePico — Release Closure B.1 Report

**Engineering implementation: PASS.** B.1 invoice-reference, field-visibility, payment-profile foundation, persistence and localization work is implemented. No Git commit or push was made.

## Delivered

- Kept the existing `document.number` invoice number and `document.reference` customer reference / purchase order as separate values. Added a distinct `paymentReference` object with a scheme and value. The editor labels the three concepts separately.
- Connected customer references to the live preview and PDF. B.1 browser checks confirm `PO-12345678` appears when enabled and disappears when hidden in Classic, Modern and Compact PDFs.
- Added optional visibility controls for customer and seller email and phone, seller website, customer reference, payment reference, payment terms, notes and additional information. Hiding a field does not disable its editor input or delete its stored value. Essential party identity and address, tax/registration identifiers, invoice number/date and bank details remain visible because country-specific requirements have not been implemented.
- Added workspace defaults for new documents and per-document overrides. New documents capture their creation-time defaults; draft overrides persist; issued documents use a saved visibility snapshot and lock the controls. Updating workspace defaults does not rewrite existing documents.
- Reused the same effective-visibility resolver in the editor preview and PDF renderer. Empty optional values produce no label or blank section. PDF invoice layout algorithms and calculations were not rewritten.
- Added FI, DE, EE, NL and SE payment-profile registry entries. The profile can use an explicit workspace or per-document choice; automatic suggestion uses the payment account's IBAN country when recognized, then the seller country. Interface language and currency do not choose a banking standard.
- Exposed only “no payment reference” and manually entered unstructured text. Basic length/control-character checks are provided without asserting national validity. Unsupported imported schemes retain their entered value safely. No generator, barcode or QR action is exposed.
- Added localized B.1 controls and status text to all 23 interface languages. The catalog now has 767 entries per locale (747 before B.1; 20 B.1 keys added).
- Added additive initialization and import sanitization for the new fields. Existing storage and encrypted-backup formats remain usable; no IndexedDB schema or backup-encryption format change was made. Duplicate documents retain both reference values and their visibility settings.
- Kept core invoice fields and visibility available in Simple, Advanced and Entrepreneur tiers. Existing premium capability distinctions, prices and payment integrations are unchanged.
- Updated the service-worker shell cache and included the B.1 translation module for offline use.

## Payment terms investigation

The reported `Payment due within 14 days.65463` value was not reproduced. The B.1 browser regression enters the exact terms string, switches through all 23 interface languages, reloads and duplicates the invoice, and confirms the value remains unchanged. No cleanup or rewrite of stored user text was introduced.

## Verification

| Check | Result |
|---|---|
| Baseline unit suite before B.1 | 44/44 passed |
| Final unit suite | 52/52 passed, including references, visibility snapshots, all three plans, profile resolution, encrypted-backup round trip and locale coverage |
| `npm run check` and JavaScript syntax checks | Passed |
| B.1 browser acceptance | Passed: editor, preview, visible/hidden fields, issued-document freeze, defaults, reload, duplicate, language switching, unchanged terms/calculations, and 320/375/390/430/768/1024/1440/1920 px |
| B.1 PDF acceptance | Passed: customer/payment references and visibility in Classic, Modern and Compact; hidden customer/seller details and notes omitted; total remained €125.50 |
| A.3.2 regression | Passed: 6 routes × 23 locales and 240 responsive checks, including settings overflow and translated accessibility labels |
| A.4 PDF regression | Passed: 40 PDFs across 8 document languages and 5 document types, including all 3 invoice layouts |
| A.4 offline/PWA regression | Passed under `/CompanyTools/InvoicePico/`: all 23 locales available offline, updated app-shell cached, prior cache removed, IndexedDB retained |
| In-memory workflow regression | Passed, including document editing, PDF output, scan, backup, mobile layout and legal navigation |
| `git diff --check` | Passed |

Browser captures were reviewed for the responsive editor and the Modern PDF; the B.1 browser test also captured Classic and Compact PDF output. The earlier A.4 global 7,176-case localization matrix was not repeated for this change; its existing acceptance record remains in [`RELEASE_CLOSURE_A_4_FINAL_REPORT.md`](RELEASE_CLOSURE_A_4_FINAL_REPORT.md). Relevant settings, PDF, offline, in-memory and B.1 browser regressions were rerun.

## Changed files

- `src/model.js`, `src/app.js`, `src/pdf.js`, `src/i18n.js`, new `src/i18n-b1.js`
- `styles.css`, `sw.js`, `package.json`
- `tests/core.test.mjs`, new `tests/browser_b1_invoice_fields.py`, `tests/browser_i18n_a4_offline.py`, `tests/browser_in_memory.py`

## B.2 and known limits

- Finnish domestic, ISO 11649 RF, Swedish OCR and other national reference algorithms, official validation vectors and generators remain B.2 work. Their profile registry entries are explicitly marked unimplemented.
- Country-specific mandatory-field rules, invoice compliance claims, barcode/QR encoders and country templates remain out of scope. Essential seller/customer, tax, registration and bank data are conservatively retained in rendered documents.
- Interface strings are catalog-complete and tested; native-speaker review has not been performed.
- No calculation, OCR, signature, PDF layout engine, billing-price, legal-contract, backend or cloud-integration changes were made.

