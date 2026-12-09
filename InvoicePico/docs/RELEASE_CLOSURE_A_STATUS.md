# InvoicePico release status

**Overall localization status: Incomplete. Release Closure A.1: Complete.** No commit or push was made.

## A.1 completion

The landing page, sign-in/demo page, dashboard, and shared navigation use the common interface-language preference across all 23 supported locales. The A.1 browser gate now scans rendered text and accessibility attributes on the full landing and sign-in views, checks dashboard/shared source keys, and passes with zero unchanged application-owned source candidates. Language switching retains the current route and typed sign-in business name.

The catalog contains 374 source keys in each locale, with no missing entries. A.1 added 59 source phrases since the earlier 315-key snapshot. Translation prose is machine-assisted and has not received native-speaker review.

Verification: `npm.cmd test` 43/43 passed; `npm.cmd run check` passed; `python tests/browser_i18n_a1.py` passed across 23 locales; `python tests/browser_in_memory.py` passed. A.1 responsive checks covered 320, 375, 390, 430, 768, 1024, 1440, and 1920 px in English, Finnish, Estonian, German, Greek, and Ukrainian, with no horizontal overflow.

Full details: [`RELEASE_CLOSURE_A_1_REPORT.md`](RELEASE_CLOSURE_A_1_REPORT.md).

## Still open

- A.2-A.4 screens outside this closure still need localization implementation and coverage.
- Billing-page mobile overflow remains for later billing/settings QA; it is outside A.1.
- Canonical English legal contract bodies remain untranslated and unchanged.
