# InvoicePico release status

**Localization status: Release Closures A.1, A.2, A.3.1, and A.3.2 are complete.** The later A.4 scope remains open. No commit or push was made.

## A.1

The public landing page, sign-in/demo page, dashboard and shared navigation use the common interface-language preference across all 23 supported locales. The A.1 browser gate passed with zero unchanged application-owned candidates, and it verified route and sign-in draft retention. Details: [RELEASE_CLOSURE_A_1_REPORT.md](RELEASE_CLOSURE_A_1_REPORT.md).

## A.2

All existing invoice, quote, receipt, credit note and payslip editor controls are connected to the shared translation system. The catalog has 434 complete entries in each of 23 locales at the A.2 milestone, including 60 A.2 source keys. The A.2 browser gate passed for all five editor routes and all locales, with zero verified untranslated application-owned editor strings. Interface/document language independence, unsaved values, totals, signature data, PDF generation and responsive layouts passed. Translation text is machine-assisted and has not received native-speaker review.

Details: [RELEASE_CLOSURE_A_2_REPORT.md](RELEASE_CLOSURE_A_2_REPORT.md).

## A.3.1

Documents, Clients, Items & Services, and Scan & Import are localized across all 23 supported languages. The catalog contained 500/500 entries per locale at the A.3.1 milestone. The A.3.1 browser gate passed across all locales and targeted dynamic workflows; the responsive sweep passed at eight widths across six visual locales. A.1, A.2, in-memory browser, unit, and syntax regressions passed. Translation drafts remain machine-assisted and have not received native-speaker review.

Details: [RELEASE_CLOSURE_A_3_1_REPORT.md](RELEASE_CLOSURE_A_3_1_REPORT.md).

## A.3.2

Settings, Backups, Billing, Help, and Legal & Privacy interface content are localized across all 23 supported languages. The catalog now contains 746/746 entries per locale, including 292 A.3.2 source keys. The A.3.2 browser gate passed across six routes and 23 locales; dynamic settings, encrypted backup export/restore, delete confirmations, and legal-body preservation passed. Its responsive sweep passed across five routes, six visual locales, and eight widths, with no horizontal overflow. Unit tests passed 43/43 and the syntax check passed.

Details: [RELEASE_CLOSURE_A_3_2_REPORT.md](RELEASE_CLOSURE_A_3_2_REPORT.md).

## Remaining scope

- Release Closure A.4 remains outside this task.
- Canonical English legal contract bodies remain untranslated and unchanged.
- Translation drafts across the completed closures are machine-assisted and still need native-speaker review before a language-quality sign-off.
