# Internationalization test report

> **Latest browser coverage (B.4.4.2):** The current audit in [`I18N_SOURCE_AUDIT.json`](I18N_SOURCE_AUDIT.json) covers 41 screens/states × 23 locales × eight widths, for 7,544 executed combinations. The recurring-template route and create dialog are included. The gate passed with 1,085 keys in every locale, zero missing/empty values or placeholder mismatches, zero untranslated visible text/attributes, zero horizontal overflow and zero browser page errors. A.4's 7,176-case count below remains its historical checkpoint. Independent native-speaker review remains pending.

The historical status below predates Release Closure A.

**Reviewed:** 8 December 2026

## Current status

Batch 004.2 localization is **incomplete**. The source inventory now contains 296 phrases, up from the formerly reported 113. All 23 dictionaries contain the shared 113 keys; Finnish contains all 296 discovered keys, while every other locale has 113 and is missing the 183 Finnish-only catalog entries. No empty catalog values or interpolation placeholder mismatches were found. Locale-specific plural selection works in tests, but translated plural wording remains unreviewed. The rendered audit still detects unchanged English-source text and accessibility attributes. Dictionary coverage is not equivalent to application coverage.

The full exact inventory is in [`I18N_SOURCE_AUDIT.json`](I18N_SOURCE_AUDIT.json), with a readable summary in [`I18N_SOURCE_INVENTORY.md`](I18N_SOURCE_INVENTORY.md). The final report is [`BATCH_004_2_I18N_FINAL_REPORT.md`](BATCH_004_2_I18N_FINAL_REPORT.md).

## Automated results

- `npm.cmd test`: **42/42 passed**.
- `npm.cmd run check`: passed.
- `python tests/browser_batch_004_1.py`: passed language switching, existing draft/customer preservation, unchanged calculations, signature workflow and seven viewport widths.
- `python tests/browser_i18n_coverage.py`: audit completed but its localization gate **fails** because source keys and rendered text/attributes remain untranslated. It reports 0 overflow cases and 0 page errors over 20 representative views, 23 locales and seven widths.
- Interface switching English, Finnish, Ukrainian, then English preserved the unsaved description, invoice number, document language, currency, tax rate and computed totals.

The browser inventory is representative, not exhaustive: validation and toast variants, complete branding/signature workflows, live camera usage, all restore interactions and native-speaker review remain outstanding.

No 100% localization claim is made. See Batch 004.2 report for exact counts, tested screens, screenshots and limitations.
