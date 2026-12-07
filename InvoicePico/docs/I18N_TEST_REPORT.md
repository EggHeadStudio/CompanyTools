# Internationalization test report

**Reviewed:** 7 December 2026

## Automated catalog coverage

The existing catalog exposes 23 locales and 113 source keys. Current tests confirm that all 113 catalog keys have a non-empty value in each locale: **113/113 keys for each of 23 locales**. This measures the shared translation catalog only. It does not measure rendered UI coverage.

New OCR, scan-review and signature feature labels have entries in all 23 dictionaries. Common document labels, status labels, navigation labels and several PDF terms are also present. The interface still contains extensive application-owned English literals outside the translated catalog, especially on landing, settings, editor, document-kind, validation, account and help views. Quotes, receipts, credit notes and payroll views have not received a complete rendered translation audit. No native-speaker review has been performed.

This report does **not** claim 100% application UI coverage. The Batch 004.1 full-localization requirement remains incomplete.

## Tested behavior

- Supported locale metadata, regional language detection and English fallback.
- Non-empty catalog values for 113 shared keys in all 23 dictionaries.
- Shared Interface Language preference storage and independence from default/per-document language.
- Per-document language and amount/currency preservation through model operations and encrypted backup/restore.
- Locale-aware PDF date/number/currency formatting in code paths; only a representative PDF sample was visually reviewed.
- Localized keys for Scan & Autofill, reviewed application actions, signature controls and Compact.

## Required follow-up

Build a rendered-view inventory and translate all application-owned visible strings, including dynamic notifications, modals, validation, empty/loading states, accessibility names and every document editor. Add view-level assertions that detect untranslated English literals without treating user data or canonical English legal drafts as UI. Review translations with qualified speakers, especially financial/legal terminology and Greek/Cyrillic font rendering. Until then, these dictionaries provide partial interface support, not a fully localized release.

## Commands

```sh
npm test
npm run check
python tests/browser_batch_004_1.py
```

The browser test expects the app served at `/InvoicePico/` on local port 8766 (or `INVOICEPICO_TEST_URL`). It validates a narrow feature workflow, not all locales or views.
