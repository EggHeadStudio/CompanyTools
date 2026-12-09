# InvoicePico — Release Closure A.3.2 Report

**Status: COMPLETE for Settings, Backups, Billing, Help, and Legal & Privacy interface localization.** No commit or push was made.

## Localization completed

- The A.3.2 source-scope inventory contains **292 keys**. Of these, **246 were new** to the catalog and **46 were already present** in the preceding 500-key catalog. The resulting catalog had **746/746** entries in each of the 23 supported interface languages, with no missing keys, empty translations, or placeholder mismatches. The earlier wording that said all 292 were added was inaccurate; the per-locale 746 total was correct.
- Localized the settings form and live preview controls, backup export/restore workflows, plan and billing preview, help content, legal navigation and metadata, dialogs, validation, notifications, and relevant accessible names and option labels.
- Localized country names with the browser's locale-aware `Intl.DisplayNames`; country codes, currency codes, and technical format identifiers remain unchanged.
- Interface-language changes preserve the current route, unsaved settings and backup fields, document preview language and content, calculations, and local UI state where practical. The live preview continues to use Document Language independently of Interface Language.
- Added targeted wrapping for long backup and legal labels and adjusted the billing card columns at tablet widths to prevent long translated text from causing horizontal overflow.
- Added the A.3.2 module to the service-worker shell and advanced the cache version to `0.9.8`.
- Canonical legal clause bodies remain in their authoritative English source and are explicitly excluded from automatic translation.

Translations are machine-assisted drafts with targeted manual corrections. They have not received native-speaker review.

## Completed catalog entries by locale

| Locale | Entries | Locale | Entries | Locale | Entries |
|---|---:|---|---:|---|---:|
| English (`en`) | 746/746 | Finnish (`fi`) | 746/746 | Estonian (`et`) | 746/746 |
| Swedish (`sv`) | 746/746 | Norwegian Bokmål (`nb`) | 746/746 | Danish (`da`) | 746/746 |
| German (`de`) | 746/746 | Spanish (`es`) | 746/746 | Turkish (`tr`) | 746/746 |
| French (`fr`) | 746/746 | Italian (`it`) | 746/746 | Dutch (`nl`) | 746/746 |
| Polish (`pl`) | 746/746 | Portuguese (Portugal) (`pt-PT`) | 746/746 | Portuguese (Brazil) (`pt-BR`) | 746/746 |
| Ukrainian (`uk`) | 746/746 | Czech (`cs`) | 746/746 | Slovak (`sk`) | 746/746 |
| Hungarian (`hu`) | 746/746 | Romanian (`ro`) | 746/746 | Greek (`el`) | 746/746 |
| Lithuanian (`lt`) | 746/746 | Latvian (`lv`) | 746/746 |  |  |

## Browser and regression results

- **A.3.2 rendered localization gate: PASS.** Six routes (Settings, Backups, Billing, Help, Legal & Privacy, and Terms) were checked in all 23 locales, including rendered copy, options, placeholders, and accessible names. No unresolved application-owned strings remained in the audited scope after excluding documented technical identifiers and legal contract bodies.
- **Dynamic workflows: PASS.** Language switching preserved the route and unsaved settings while keeping the German document preview independent. Form validation, settings save notices, backup password fields and localized delete confirmations were checked. A synthetic encrypted workspace backup was exported and restored through the UI; company, client, currency, document language, calculations, branding, layout, signature, and interface preference were preserved. Canonical legal body text remained unchanged.
- **Responsive sweep: PASS.** Settings, Backups, Billing, Help, and Legal were checked at 320, 375, 390, 430, 768, 1024, 1440, and 1920 pixels in English, Finnish, Estonian, German, Greek, and Ukrainian (240 route/language/width combinations). No horizontal overflow remained. Mobile and desktop screenshots were inspected.
- **A.1 browser regression: PASS.** Public localization, 23 locales, responsive layouts, language switching, route and sign-in draft retention, and workspace creation notice.
- **A.2 browser regression: PASS.** 23 locales, five document editors, eight widths, document/interface language independence, unsaved values, totals, and PDF export.
- **A.3.1 browser regression: PASS.** 23 locales, four routes, client/item dialogs, OCR review, and eight responsive widths.
- **In-memory workflow regression: PASS.** No browser errors; document, PDF, backup, billing-preview, and responsive checks passed.
- **Unit tests: PASS, 43/43.** `npm test`.
- **Static syntax check: PASS.** `npm run check`.

## Remaining work

No unresolved application-owned strings or responsive issues remain in A.3.2's audited scope. Later release work such as A.4 remains outside this closure. Translation drafts still need native-speaker review before a language-quality sign-off. The app's legal contract bodies remain English source text and unchanged.
