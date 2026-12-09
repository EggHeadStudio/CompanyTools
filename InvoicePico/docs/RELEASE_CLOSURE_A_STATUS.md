# InvoicePico Release Closure A — implementation status

**Date:** 8 December 2026  
**Status: Incomplete.** No commit or push was made.

## Translation catalog

The catalog now contains all **296 source entries in every supported locale**. Finnish's existing 183 additional entries were added to Estonian and the other 21 non-English locales. The 183 Estonian entries were authored as a separate static group; the 183 entries for the other 20 locales were generated as static translations. There are no missing keys, empty entries, or interpolation-placeholder mismatches.

| Locale | Entries | Missing | Locale | Entries | Missing |
|---|---:|---:|---|---:|---:|
| English (`en`) | 296/296 | 0 | Finnish (`fi`) | 296/296 | 0 |
| Estonian (`et`) | 296/296 | 0 | Swedish (`sv`) | 296/296 | 0 |
| Norwegian Bokmål (`nb`) | 296/296 | 0 | Danish (`da`) | 296/296 | 0 |
| German (`de`) | 296/296 | 0 | Spanish (`es`) | 296/296 | 0 |
| Turkish (`tr`) | 296/296 | 0 | French (`fr`) | 296/296 | 0 |
| Italian (`it`) | 296/296 | 0 | Dutch (`nl`) | 296/296 | 0 |
| Polish (`pl`) | 296/296 | 0 | Portuguese (Portugal, `pt-PT`) | 296/296 | 0 |
| Portuguese (Brazil, `pt-BR`) | 296/296 | 0 | Ukrainian (`uk`) | 296/296 | 0 |
| Czech (`cs`) | 296/296 | 0 | Slovak (`sk`) | 296/296 | 0 |
| Hungarian (`hu`) | 296/296 | 0 | Romanian (`ro`) | 296/296 | 0 |
| Greek (`el`) | 296/296 | 0 | Lithuanian (`lt`) | 296/296 | 0 |
| Latvian (`lv`) | 296/296 | 0 |  |  |  |

The generated locale group has not had a native-speaker terminology review. A complete catalog is not proof of complete application localization.

## Hard-coded interface text

**Verified hard-coded UI strings fully resolved in this closure: 0.** The current browser gate still reports unchanged English source text in every one of its 20 screen states. This is the work that remains; it must not be treated as completed merely because the translation catalogs are full.

The browser report lists **306–312 distinct visible English-source candidates per non-English locale** and **28–29 accessibility attribute candidates per locale** across those states:

| Locale(s) | Visible candidates per locale | Attribute candidates per locale |
|---|---:|---:|
| `fi`, `et`, `sv`, `nb`, `de`, `tr`, `pl`, `uk`, `sk`, `hu`, `el`, `lt`, `lv` | 306 | 28 |
| `es`, `nl`, `pt-PT` | 307 | 28 |
| `it`, `pt-BR`, `cs` | 308 | 28 |
| `fr`, `ro` | 309 | `fr`: 29; `ro`: 28 |
| `da` | 312 | 29 |

These are exact unchanged-source candidates from the existing browser gate, not a fully classified count of application-owned strings. Some are example/document values or intentionally English legal material. User-entered form values, document content, and nodes marked `data-no-i18n` are excluded. The candidate lists and affected routes are in [`I18N_SOURCE_AUDIT.json`](I18N_SOURCE_AUDIT.json). The remaining application-owned copy and accessibility labels still need to be moved into the shared catalog and translated; legal contract bodies must remain in their canonical English source.

Examples still present in the source-candidate inventory include landing-page feature copy, sign-in instructions and demo-workspace labels, scan/review controls, settings labels and helper text, billing disclosures and controls, document-editor labels, and legal-page navigation/status copy. The full route-by-locale lists are the exact backlog; the candidate inventory also contains technical terms and example values that need classification before being counted as defects.

## Runtime and browser results

- The existing browser script exercised 23 locales and 20 route/workflow states, including all five document editors, client and item modals, and scan review.
- The language-switch regression preserved the current route, an open client modal and its unsaved value, and an invoice draft's unsaved description, number, customer selection, document language, currency, tax rate, quantity, unit price, and calculated totals during Finnish → Ukrainian → English switching.
- Responsive widths checked: 320, 375, 390, 430, 768, 1024, and 1440 px. The final run reports **0 horizontal-overflow cases** and **0 browser page errors**. A Greek settings-page overflow at 320 px was fixed by allowing long settings/footer buttons to wrap.
- The localization coverage gate **fails** because visible English-source candidates and accessibility attributes remain across all 20 states. It was not weakened or configured to ignore those findings.

## Test results

- `npm.cmd test`: **43/43 passed**.
- `npm.cmd run check`: passed.
- `python tests/browser_i18n_coverage.py`: **failed the required localization gate**; 23 locales and 20 states were inspected, 0 overflow cases, 0 page errors, language-switch data preservation passed.

## Remaining work

The 296-entry catalog is complete structurally, but the release definition of done is not met. The required work is the untranslated application-owned copy and accessibility text listed in the browser report, plus independent review of generated translations. No localization-completion claim is made.

## Release Closure A.1 progress — 9 December 2026

**Status: Incomplete.** Shared application navigation and the dashboard have explicit bindings and a passing scoped gate. The landing page and sign-in/demo selection still need full copy and accessibility localization; this is not an A.1 completion claim.

- Added translations for 17 dashboard/shared source phrases, three tier labels, and two accessibility labels in the 22 non-English locales, plus the `test workspace` key for all 23 locales. The resulting 23 phrases provide 506 non-English locale values. Eleven identical words are accepted in the scoped gate as valid locale forms (`Status` in seven locales, `Client` in French and Romanian, `Actions` in French, and `Entrepreneur` in French). The current catalog union contains 315 keys in each locale.
- Added explicit bindings for the dashboard chart label, document type, table actions, plan/demo labels, shared branding labels, and skip/navigation accessibility text. Added a persistent language selector to sign-in and aligned it within the auth header.
- `tests/browser_i18n_a1.py`: dashboard/shared key gate passed with 0 unresolved values. Browser interaction checks passed in 23 locales, with route and unsaved sign-in field preserved; widths 320–1440 px passed for dashboard, landing, and sign-in in Finnish, German, Estonian, Greek, and Ukrainian.
- `npm.cmd test`: 43/43 passed. `npm.cmd run check`: passed.
- The requested existing 23-locale/20-state browser coverage run completed with the global gate failing: untranslated candidates remain across all 20 states and 14 mobile-width overflow cases remain on the out-of-scope billing page. It recorded 0 browser errors and preserved the invoice draft during language switching. Details are in [`RELEASE_CLOSURE_A_1_REPORT.md`](RELEASE_CLOSURE_A_1_REPORT.md).

Remaining: localize and gate all visible landing-page hero, feature, pricing, trust, FAQ and footer copy, plus the sign-in explanation, workspace-creation controls, and their accessible labels. The scoped test checks representative runtime strings on those two views, but it does not yet scan every visible string there.
