# InvoicePico - Release Closure A.1 FINAL

**Status: COMPLETE for the A.1 scope.** No commit or push was made.

## Implementation

- Bound the public landing page and sign-in/demo page copy to the shared `t()` interface-language system. This covers navigation, hero, benefits, feature cards, demo-plan cards, trust messages, FAQ questions and answers, footer labels, sign-in instructions, workspace creation, accessibility labels, placeholders, and sign-in success/error notices.
- Added 59 source phrases to the translation catalog since the 315-key source snapshot. All 23 locales now contain 374/374 catalog entries; no catalog keys are missing.
- The A.1 public screen inventory has 118 source keys. The browser check found zero unchanged application-owned strings or accessibility attributes on landing/sign-in. Dashboard/shared navigation was also checked for all 23 locales.
- Interface-language changes update the current page without a reload and retain the route and typed business name. Demo selection and local workspace creation remain local-only.
- Brand names and the compact brand lockup remain as proper names. The legal contract bodies remain in their canonical English source and were not translated.

Translations were produced with machine assistance and have not received native-speaker review. No native review is claimed.

## Verification

- `npm.cmd test`: 43/43 passed.
- `npm.cmd run check`: passed.
- `python tests/browser_i18n_a1.py`: passed; 23 locales, landing/sign-in text and accessibility-attribute scan, dashboard/shared-key coverage, route and unsaved-field retention, and localized workspace creation notice.
- Responsive browser coverage: passed at 320, 375, 390, 430, 768, 1024, 1440, and 1920 px in English, Finnish, Estonian, German, Greek, and Ukrainian. No horizontal overflow was found; the desktop/mobile hero assets loaded at the expected breakpoints. Desktop and mobile screenshots were visually inspected.
- `python tests/browser_in_memory.py`: passed; language switching, existing app workflows, PDF generation, scan, and mobile layouts completed without browser errors.

Natural identical terms accepted by the scoped gate are `FAQ` in locales where it is standard usage, `Product` in Dutch, and `Privacy` in Italian and Dutch, plus the previously scoped dashboard terms `Status`, `Client`, `Actions`, and French `Entrepreneur`.

## Remaining outside A.1

- Broader A.2-A.4 application views still contain untranslated interface copy; the global coverage gate was not run or marked passing in this closure.
- The previously reported billing-page mobile overflow remains open for later billing/settings QA. It was not changed here.
