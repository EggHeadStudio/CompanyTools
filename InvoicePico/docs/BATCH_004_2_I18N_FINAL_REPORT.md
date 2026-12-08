# InvoicePico Batch 004.2 - 23-language localization report

> **Superseded status:** The current Release Closure A implementation and validation results are in [`RELEASE_CLOSURE_A_STATUS.md`](RELEASE_CLOSURE_A_STATUS.md). This earlier batch report retains the findings as they stood before the catalog-completion work.

**Reviewed:** 8 December 2026  
**Result: Incomplete.** No commit or push was made.

## Work completed

- Audited the shared locale catalog and expanded its source inventory from **113 English keys to 296 source phrases**. The previous count omitted 183 Finnish-only catalog keys and therefore understated the remaining work.
- Added explicit inventory exports (`CORE_TRANSLATION_SOURCE_KEYS`, `TRANSLATION_SOURCE_KEYS`, `TRANSLATION_KEY_COUNTS`, `MISSING_TRANSLATION_KEYS`) so locale-only entries and missing target translations remain visible instead of silently appearing covered.
- Fixed DOM language switching to retain canonical source text for existing text nodes and `aria-label`, `title` and `placeholder` attributes. This allows Finnish -> Ukrainian -> English switching without treating the previous translation as a new source string.
- Added a browser audit that inspects 20 public/application screens and workflow states across all 23 locales and seven viewport widths. It records visible English-source candidates, attributes, missing catalog entries, placeholder mismatches, overflow, screenshots and browser errors in [`I18N_SOURCE_AUDIT.json`](I18N_SOURCE_AUDIT.json).
- Added wrapping for long quick-action labels; the responsive audit now reports no horizontal overflow.

## Catalog coverage

Each locale currently has 113 shared keys. Finnish has all 296 discovered source keys. The other 22 locales lack the 183 phrases that exist only in the Finnish catalog. There are zero empty values and zero interpolation-placeholder mismatches in existing entries. Plural category selection is verified for each locale using its locale-specific Intl rules; this does not verify translated plural-form wording. The remaining 113 values have not received native-speaker review.

| Locale | Catalog entries | Missing source keys | Visible untranslated candidates* | Attribute candidates* |
|---|---:|---:|---:|---:|
| `en` | 296/296 | 0 | n/a | n/a |
| `fi` | 296/296 | 0 | 293* | 22 |
| `et` | 113/296 | 183 | 403* | 27 |
| `sv` | 113/296 | 183 | 403* | 27 |
| `nb` | 113/296 | 183 | 403* | 27 |
| `da` | 113/296 | 183 | 403* | 27 |
| `de` | 113/296 | 183 | 403* | 27 |
| `es` | 113/296 | 183 | 403* | 27 |
| `tr` | 113/296 | 183 | 403* | 27 |
| `fr` | 113/296 | 183 | 405* | 27 |
| `it` | 113/296 | 183 | 404* | 27 |
| `nl` | 113/296 | 183 | 403* | 27 |
| `pl` | 113/296 | 183 | 403* | 27 |
| `pt-PT` | 113/296 | 183 | 403* | 27 |
| `pt-BR` | 113/296 | 183 | 404* | 27 |
| `uk` | 113/296 | 183 | 403* | 27 |
| `cs` | 113/296 | 183 | 403* | 27 |
| `sk` | 113/296 | 183 | 403* | 27 |
| `hu` | 113/296 | 183 | 403* | 27 |
| `ro` | 113/296 | 183 | 403* | 27 |
| `el` | 113/296 | 183 | 403* | 27 |
| `lt` | 113/296 | 183 | 403* | 27 |
| `lv` | 113/296 | 183 | 403* | 27 |

The 183 missing keys for each affected locale are enumerated in `missingCatalogKeys` in the audit JSON. The exact runtime source candidates and their affected screens are listed under `untranslatedCandidatesByScreenAndLocale` and `untranslatedAttributesByScreenAndLocale`.

\* Distinct unchanged English-source candidates detected across the 20 rendered states, after excluding known brand/acronym terms and content explicitly excluded from localization. These include some generated dates, sample document identifiers and dynamic data; review the JSON before treating every candidate as an interface defect. They are an audit inventory, not a claim that every candidate is application-owned copy.

## Hard-coded UI candidates found and resolved

The rendered audit found 293 distinct unchanged English-source candidates in Finnish, 403 in most other locales, 404 in Italian and Brazilian Portuguese, and 405 in French across the sampled screens. Accessibility attribute candidates range from 22 to 27 per locale. Exact strings and affected routes are in the audit JSON. These counts need manual classification because candidates include generated dates, sample document identifiers and some dynamic values.

No broad hard-coded copy was moved into dictionaries in this batch. The concrete issues fixed were the cross-language DOM source-retention bug and a long-label overflow on narrow screens. Remaining source candidates are unresolved; legal contract content and user-entered/document data were intentionally excluded from automatic translation.

## Rendered screen inventory

| Route / state | Visible text nodes | Unique text nodes |
|---|---:|---:|
| `/` | 122 | 115 |
| `/signin` | 26 | 26 |
| `/app/dashboard` | 90 | 77 |
| `/app/documents` | 69 | 54 |
| `/app/clients` | 36 | 33 |
| `/app/catalog` | 38 | 33 |
| `/app/scan` | 65 | 53 |
| `/app/backups` | 54 | 53 |
| `/app/settings` | 77 | 75 |
| `/app/billing` | 86 | 75 |
| `/app/help` | 49 | 47 |
| `/app/legal` | 114 | 101 |
| `/app/doc/invoice` | 89 | 88 |
| `/app/doc/quote` | 89 | 88 |
| `/app/doc/receipt` | 89 | 88 |
| `/app/doc/credit` | 90 | 89 |
| `/app/doc/payslip` | 68 | 67 |
| `/app/clients#new-client-modal` | 47 | 44 |
| `/app/catalog#new-item-modal` | 45 | 40 |
| `/app/scan#review` | 67 | 55 |

The audit includes landing, sign-in, dashboard, documents, clients, products/services, scan and review, backups, settings, billing, help, legal interface, invoice/quote/receipt/credit/payroll editors, and client/item creation modals. It does not exercise every validation, notification, subscription, branding, signature-editor, camera, or restore interaction. Legal contract bodies and document/user-entered content were excluded from candidate detection.

## Browser and responsive results

- 23 locales; widths 320, 375, 390, 430, 768, 1024 and 1440 px.
- Horizontal overflow: **0 occurrences**.
- Browser page errors: **0**.
- Empty catalog values: **0** across 23 locales; interpolation placeholder mismatches: **0**.
- Plural category selection: exercised for every locale and relevant category rules (including one/few/many/other/zero where applicable); localized plural copy remains unreviewed.
- Language switching retained the unsaved line description, invoice number, document language, currency, tax rate, unit price, quantity and calculated totals during English, Finnish, Ukrainian, then English.
- Browser coverage command exits with **status 1 by design** while required catalog keys or rendered English candidates remain. It is not a passing localization gate.
- Representative dashboard screenshots at 390 px:

- [`i18n-visual-checks/dashboard-en-390.png`](i18n-visual-checks/dashboard-en-390.png)
- [`i18n-visual-checks/dashboard-fi-390.png`](i18n-visual-checks/dashboard-fi-390.png)
- [`i18n-visual-checks/dashboard-et-390.png`](i18n-visual-checks/dashboard-et-390.png)
- [`i18n-visual-checks/dashboard-de-390.png`](i18n-visual-checks/dashboard-de-390.png)
- [`i18n-visual-checks/dashboard-es-390.png`](i18n-visual-checks/dashboard-es-390.png)
- [`i18n-visual-checks/dashboard-tr-390.png`](i18n-visual-checks/dashboard-tr-390.png)
- [`i18n-visual-checks/dashboard-uk-390.png`](i18n-visual-checks/dashboard-uk-390.png)
- [`i18n-visual-checks/dashboard-el-390.png`](i18n-visual-checks/dashboard-el-390.png)

## Commands run

- `npm.cmd test`: **42/42 passed**.
- `npm.cmd run check`: passed.
- `python tests/browser_batch_004_1.py`: passed; OCR field preservation, financial invariants, signature draw/undo/reload, seven responsive widths and no page errors.
- `python tests/browser_i18n_coverage.py`: audit completed; **failed localization coverage gate** as expected because of missing translations and rendered source candidates. Responsive overflow and page-error checks passed.

## Work still required

Batch 004.2 is not complete. All 23 locales still need verified translations for the full source inventory, and hard-coded text paths remain across rendered screens. Specifically incomplete or not separately validated: full landing/public copy, all editor controls and validation/preview workflows, dynamic notifications, Smart Scan controls and errors, branding and signature editors, modal/form states, language-by-language terminology quality, plural behavior in every rendering path, and complete keyboard/accessibility attribute localization. The exact current inventory is in `I18N_SOURCE_AUDIT.json`; do not infer 100% UI coverage from dictionary counts.

No translation API, backend, billing change, legal contract rewrite, or hero artwork change was introduced. No commit or push was performed.
