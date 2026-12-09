# InvoicePico release status

**Overall localization status: Incomplete. Release Closures A.1, A.2, and A.3.1: Complete.** No commit or push was made.

## A.1

The public landing page, sign-in/demo page, dashboard and shared navigation use the common interface-language preference across all 23 supported locales. The A.1 browser gate passed with zero unchanged application-owned candidates, and it verified route and sign-in draft retention. Details: [RELEASE_CLOSURE_A_1_REPORT.md](RELEASE_CLOSURE_A_1_REPORT.md).

## A.2

All existing invoice, quote, receipt, credit note and payslip editor controls are connected to the shared translation system. The catalog now has 434 complete entries in each of 23 locales, including 60 new A.2 source keys. The A.2 browser gate passed for all five editor routes and all locales, with zero verified untranslated application-owned editor strings. Interface/document language independence, unsaved values, totals, signature data, PDF generation and responsive layouts passed. Translation text is machine-assisted and has not received native-speaker review.

Details: [RELEASE_CLOSURE_A_2_REPORT.md](RELEASE_CLOSURE_A_2_REPORT.md).

## A.3.1

Documents, Clients, Items & Services, and Scan & Import are localized across all 23 supported languages. The catalog contains 500/500 entries per locale. The A.3.1 browser gate passed across all locales and targeted dynamic workflows; the responsive sweep passed at eight widths across six visual locales. A.1, A.2, in-memory browser, unit, and syntax regressions passed. Translation drafts remain machine-assisted and have not received native-speaker review.

Details: [RELEASE_CLOSURE_A_3_1_REPORT.md](RELEASE_CLOSURE_A_3_1_REPORT.md).

## Still open

- Release Closure A.3.2 and A.4: other application screens still need localization implementation and coverage.
- Billing-page mobile overflow remains for later billing/settings QA; it is outside A.2.
- Canonical English legal contract bodies remain untranslated and unchanged.
