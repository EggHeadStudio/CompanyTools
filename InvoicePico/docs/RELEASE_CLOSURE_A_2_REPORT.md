# InvoicePico - Release Closure A.2 Report

**Status: COMPLETE for the existing document editor scope.** No commit or push was made.

## Implementation

- Added 60 new source keys to the shared catalog, bringing it from 374 to 434 keys in every locale. The A.2 editor phrase set has 99 keys in total, including existing shared terms. All 23 locales have 434/434 non-empty entries; the catalog reports zero missing entries.
- Connected shared document fields, customer fields, line controls, actions, status and discount options, preview controls, editor notices, signature controls, payslip fields, validation errors and confirmation messages to the existing interface-language system. Dropdown labels update in place when Interface Language changes while each selected option and all document field values remain intact.
- Corrected eight existing locale/key pairs that had fallen back to their English source: Swedish and Danish `Medium`, Danish `Download PDF`, German `Disc %`, Czech/Slovak/Greek `Email`, and Romanian `TOTAL CREDIT`.
- Kept generated document content and the editor totals in the document-language boundary. The interface-language scan excludes document content, user-entered and example data, ISO currency codes, and native language names. A German Document Language preview remains German while the editor interface changes to Finnish, Estonian, Ukrainian, or English.
- Adjusted the mobile editor action layout so translated labels wrap at word boundaries and the primary PDF action has a full-width row. Added the editor translation module to the service worker app-shell precache and advanced its cache version so installed/offline clients can load it. No invoice or payroll calculation logic, PDF layout algorithm, schema, backup format, or subscription capability definitions changed.

Translations are machine-assisted drafts and have not received native-speaker review.

## Editor acceptance gate

The dedicated browser test checks rendered text, accessibility labels, titles, placeholders, and keyed select options on all five existing editor routes for all 23 languages. It also checks language switching, input and selection retention, document-language independence, totals, line-add/remove and payroll-row actions, the mobile preview toggle, validation text, delete confirmation, and a PDF export.

| Editor | Translation | Browser gate | Status |
|---|---|---|---|
| Invoice | PASS | PASS, 23 locales | COMPLETE |
| Quote | PASS | PASS, 23 locales | COMPLETE |
| Receipt | PASS | PASS, 23 locales | COMPLETE |
| Credit Note | PASS | PASS, 23 locales | COMPLETE |
| Payslip | PASS | PASS, 23 locales | COMPLETE |

**Verified unresolved application-owned strings in the five editor views: 0.** The scoped gate accepts only documented natural-identical forms: French `Signature`, Dutch `Percentage (%)`, and the word `Subtotal` in Spanish, Portuguese (Portugal), Portuguese (Brazil), and Romanian. Names, addresses, user-entered descriptions, example catalog names, currency codes, and native language names remain as supplied.

The existing model/editor does not contain quote offer-validity or receipt payment-method fields. No new fields or payment events were introduced; those controls remain outside this localization implementation because they do not exist in the current editor.

## State, responsive and PDF results

- Invoice regression retained the selected customer, document number, two line items, quantities, prices, tax, discount, notes, German Document Language, selected options, and a drawn signature through Finnish -> Estonian -> Ukrainian -> English switching. Totals and route remained unchanged.
- Equivalent unsaved-field and total-retention checks passed for quote, receipt, credit note and payslip. Their Document Language stayed German while the interface switched.
- Responsive browser coverage passed for every editor at 320, 375, 390, 430, 768, 1024, 1440 and 1920 px in English, Finnish, Estonian, German, Greek and Ukrainian. No horizontal page overflow or clipped editor action was found. Invoice and payslip screenshots were visually inspected in all six languages.
- PDF smoke passed with a generated download (148,579 bytes). The browser preview showed German-generated labels while the interface language was Finnish; the existing in-memory PDF regression also passed. Financial values were unchanged.

## Verification

- `npm.cmd test`: 43/43 passed.
- `npm.cmd run check`: passed.
- `node --check src/i18n-a2-editor.js`: passed.
- Service worker smoke: cache `invoicepico-shell-v0.9.6` activated and the new locale module was present in its precache.
- `python -X utf8 tests/browser_i18n_a1.py`: passed, including 23 locales, eight viewport widths and language-switch state checks.
- `python -X utf8 tests/browser_i18n_a2.py`: passed, all five editors, all 23 locales, eight viewport widths and dynamic/editor regressions.
- `python -X utf8 tests/browser_in_memory.py`: passed, including calculations, German PDF generation, scan, backup and mobile regression checks.

## Files changed

- `src/i18n-a2-editor.js` - A.2 locale values.
- `src/i18n.js` - shared catalog merge and targeted locale corrections.
- `src/app.js` - shared editor field/option/accessibility translations and document-language boundary.
- `styles.css` - mobile editor action layout.
- `sw.js` - cache version and offline shell entry for the new translation module.
- `tests/browser_i18n_a2.py` - dedicated A.2 browser acceptance gate.
- `tests/browser_in_memory.py` - include the A.2 translation module in the existing in-memory browser bundle.

## Remaining scope

There are no verified untranslated application-owned strings in the five A.2 editor views. Release Closure A.3 and A.4 remain open. The previously noted billing-page mobile overflow remains outside A.2 for later QA. Canonical legal contract bodies remain in their original language.
