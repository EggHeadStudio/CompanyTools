# InvoicePico — Release Closure A.4 Final Report

**Engineering localization acceptance: PASS.** Release Closure A is complete for the current browser application. No commit or push was made.

## Catalog and key-count reconciliation

All 23 supported locales contain the same 747 non-empty translation keys. There are no missing keys or placeholder mismatches. Plural category selection and regional locale handling are covered by unit and browser tests.

| Locale | Entries | Locale | Entries | Locale | Entries |
|---|---:|---|---:|---|---:|
| English (`en`) | 747/747 | Finnish (`fi`) | 747/747 | Estonian (`et`) | 747/747 |
| Swedish (`sv`) | 747/747 | Norwegian Bokmål (`nb`) | 747/747 | Danish (`da`) | 747/747 |
| German (`de`) | 747/747 | Spanish (`es`) | 747/747 | Turkish (`tr`) | 747/747 |
| French (`fr`) | 747/747 | Italian (`it`) | 747/747 | Dutch (`nl`) | 747/747 |
| Polish (`pl`) | 747/747 | Portuguese (Portugal) (`pt-PT`) | 747/747 | Portuguese (Brazil) (`pt-BR`) | 747/747 |
| Ukrainian (`uk`) | 747/747 | Czech (`cs`) | 747/747 | Slovak (`sk`) | 747/747 |
| Hungarian (`hu`) | 747/747 | Romanian (`ro`) | 747/747 | Greek (`el`) | 747/747 |
| Lithuanian (`lt`) | 747/747 | Latvian (`lv`) | 747/747 |  |  |

The A.3.2 source-scope inventory listed 292 keys, but 46 were already present in the preceding 500-key catalog. A.3.2 therefore added 246 keys and correctly brought the catalog to 746. A.4 added the translated `Editor` label, bringing the current count to 747. The A.3.2 report has been corrected to distinguish scope keys from newly added keys.

## Global rendered-interface acceptance

The browser audit covered 39 screen, editor, dialog and OCR-review states across all 23 locales and eight widths: 320, 375, 390, 430, 768, 1024, 1440 and 1920 pixels (7,176 state/locale/width combinations). The completed global run found:

- 0 untranslated application-owned text candidates.
- 0 untranslated accessible-name, title or placeholder candidates.
- 0 horizontal-overflow cases.
- 0 browser page errors.
- No missing or empty catalog entries and no interpolation-placeholder mismatches.

The audit included landing, sign-in, dashboard/navigation, all five document editors, document/customer/catalog/scan screens, OCR review, Settings, backup/restore, billing, help, legal navigation and legal details. Legal contract bodies remain in their canonical English source and are deliberately outside automatic interface translation.

The final copy corrections were followed by fresh A.2, A.3.1, A.3.2, PDF and unit-test runs. The A.2/A.3.2 tests cover the editor and legal/settings scopes affected by those corrections. The final rerun of the aggregate command was interrupted during its redundant second global matrix before it could replace the already passing global audit artifact; no failing application finding was reported by that interrupted run. The current audit artifact records the completed matrix, zero findings, the 23-locale catalog and `/CompanyTools/InvoicePico/` base path.

## Corrections made

- Kept sign-in copy fragments individually translatable, including demo descriptions and plan details.
- Split the workspace plan/status, storage usage and release-readiness status into translated dynamic components so values remain localized after an in-place language change.
- Added localized status labels and corrected the Brazilian Portuguese “Backups” entry.
- Connected the public legal-page heading/summary and the general editor heading to translated interface strings. The legal contract text itself remains unchanged.
- Repaired the PDF payment-detail separator that rendered as mojibake.
- Fixed a Finnish-formatting versus German-document-language regression. Formatting locale now comes from the workspace region setting; document labels still come from each document’s language. The company country, amounts and customer-entered content remain independent.
- Corrected a stray English article in the local-storage guide in the 22 non-English locales and corrected three clear Ukrainian customer/invoice reference terms.
- Fixed narrow-screen overflow caused by minimum-width sign-in columns in Norwegian and Danish and by the long Ukrainian legal back link.
- Added all translation dependencies to the service-worker app shell and advanced its cache to `invoicepico-shell-v0.9.10`.

The A.4 browser inventory found no remaining verified untranslated application-owned strings. Exact, narrow exceptions in the audit are brand names, technical/banking identifiers, ISO codes, native language names and documented natural-identical terms. User data and canonical English legal clauses are excluded by source boundaries, not broad test suppression.

## Language separation and state preservation

The A.4 scenario used Finnish Interface Language, German Document Language, Finnish formatting locale (`fi-FI`) and Finland as the company country. The application heading stayed Finnish, document headings stayed German, and the preview and PDF used Finnish number/date formatting. Currency stayed EUR and the computed total stayed €125.00 in value (locale-formatted in output).

Language switching through Finnish → Estonian → German → Greek → Ukrainian → English kept the open route, invoice number, unsaved line description and German Document Language. The earlier A.1–A.3.2 tests also cover customer/item forms and dialogs, OCR review, unsaved settings, totals, signatures and backup preferences.

## PDF and visual checks

The PDF smoke suite generated 40 document-language/type combinations: English, Finnish, Estonian, German, Spanish, Turkish, Greek and Ukrainian across invoice, quote, receipt, credit note and payslip. It also checked the classic, modern and compact invoice layouts (64 renderings total counting the layout cases).

The checks confirmed localized document labels, Finnish-formatted dates and amounts, unchanged invoice numbers/currency/payment details, exact calculations, accented Latin, Greek and Cyrillic sample content, and no replacement characters. Screenshots were visually inspected in Finnish, Greek and Ukrainian. Dashboard screenshots were visually inspected in English, Finnish, Estonian, German, Greek and Ukrainian. The scoped A.1–A.3.2 sweeps cover the required widths and representative locales for their respective screens.

PDF text remains intentionally rasterized in this validation build and is not selectable/searchable. PDF typography and country-specific regulatory layouts remain Release B work.

## Responsive, offline and backup results

- Responsive global matrix: 39 states × 23 locales × 8 widths; no horizontal page overflow. Scoped editor, settings, billing and scan sweeps also passed at those widths.
- PWA/offline test ran at the `/CompanyTools/InvoicePico/` subpath. The service-worker shell contained all localization modules, all 23 locales switched offline, an old shell cache was removed, IndexedDB data remained intact, and no large OCR engine binary was precached.
- Encrypted backup export/restore passed in an isolated synthetic workspace. Company, client, product, invoice amount, document language, currency, branding, signature and interface preference survived. Wrong-password and malformed-backup tests fail safely. No real user workspace was used.

The local server mapped the checkout to the requested GitHub Pages base path. A live GitHub Pages deployment, production device installation and real-device safe-area/touch behavior were not tested.

## Regression results

| Gate | Result |
|---|---|
| `npm.cmd test` | PASS — 44/44 |
| `npm.cmd run check` | PASS |
| A.1 public/sign-in/dashboard | PASS — 23 locales; eight widths |
| A.2 document editors | PASS — 23 locales, five editors; eight widths |
| A.3.1 documents/clients/catalog/scan | PASS — 23 locales; dialogs and OCR review; eight widths |
| A.3.2 settings/backups/billing/help/legal | PASS — six routes, 23 locales; 240 responsive checks |
| Global rendered localization matrix | PASS — 39 states, 23 locales, eight widths; zero candidates/overflow/errors |
| In-memory workflow regression | PASS — PDF, scan, backup, billing preview and mobile checks |
| A.4 PDF/format-locale smoke | PASS — 40 locale/type combinations plus invoice layouts |
| A.4 PWA/offline localization | PASS — 23 locales, cache upgrade and IndexedDB retention |
| Python test syntax / `git diff --check` | PASS |

The first aggregate run exposed two stale test assertions, not application defects: A.3.2 did not include dynamic interpolation parameters in its expected snapshot, and the PDF test compared CSS-uppercased visible text with source casing. Both test harnesses were corrected and rerun successfully.

## Separate release statuses

### A. Engineering localization acceptance — PASS

The rendered application-owned interface is localized in all 23 supported locales for the audited screens and states. No verified untranslated application-owned strings remain.

### B. Linguistic quality assurance — NOT COMPLETE

Translations remain machine-assisted drafts with targeted editorial fixes. No independent native-speaker or professional linguistic review was performed. All 23 locales need that review, especially invoicing/tax terms, payroll terminology, credit notes, payment references, cancellation wording and regional Portuguese usage.

### C. Commercial production readiness — BLOCKED

The release-readiness checklist still has 12 blocked items, two review items, one pass and one not-applicable item. The owner has not supplied/verified the seller identity, jurisdiction, company identifiers, sales territories, customer model, payment contracting entity or monitored contacts. There is no authenticated production account, trusted contract-acceptance record, live checkout, consumer withdrawal/cancellation endpoint or privacy-rights/incident workflow. Legal pages remain implementation drafts. Country-specific invoice, e-invoicing, tax, payroll and accessibility compliance is not certified. Hosting-provider processing details, production headers and independent deployment security review are unverified.

No Cloudflare migration, new authentication/payment integration, Release B features or legal-contract translation was started.

## Changed files

- `src/app.js`, `src/i18n.js`, `src/pdf.js`, `styles.css`, `sw.js`
- `tests/core.test.mjs`, `tests/browser_i18n_coverage.py`, `tests/browser_i18n_a3_2.py`
- `tests/browser_i18n_a4_pdf.py`, `tests/browser_i18n_a4_offline.py`, `tests/run_release_a4_acceptance.py`
- `docs/I18N_SOURCE_AUDIT.json`, `docs/RELEASE_CLOSURE_A_4_TEST_RESULTS.json`, responsive screenshots, `docs/RELEASE_CLOSURE_A_3_2_REPORT.md`
- `docs/RELEASE_CLOSURE_A_STATUS.md`, `docs/DEVELOPMENT_STATUS.md`

No commit or push was performed.
