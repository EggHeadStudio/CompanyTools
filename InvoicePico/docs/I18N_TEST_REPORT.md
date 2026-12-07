# Internationalization test report

## Automated checks

Run from the `InvoicePico` directory:

```sh
npm test
npm run check
python -u tests/browser_in_memory.py
```

Latest local run after Batch 004 work: 38 Node tests passed; JavaScript syntax checks passed; the in-memory Edge browser flow reached landing, sign-in, dashboard, invoice editor, PDF generation, scan/import, backup, billing, and payroll editor. The run reported no browser page errors and no mobile horizontal overflow.

The browser harness uses a fake IndexedDB and does not verify real browser persistence, service-worker updates, GitHub Pages routing, or installation behavior. The screenshot and PDF artifacts are written to the system temporary directory.

## Localization scope

Automated tests cover supported locale metadata, common label keys, browser preference selection/persistence, document-language defaults and overrides, legacy fallback, and encrypted backup round-tripping. The browser flow verifies functional rendering and PDF generation in English.

Batch 004 added English-only Smart Scan and branding controls; it did not complete their translation or audit every other user-visible string. Interface language and document language remain separate, but the definition of complete 23-locale interface coverage is **not met**. This is not a complete translation audit. Most full interface pages remain partly or largely English in non-English locales. Only common navigation/document labels are broadly translated; Finnish has additional partial interface coverage. No human linguistic review or full visual review of all 23 locales has been performed. Document language labels are broader than interface coverage, but still require native-speaker review before production use.

## Known output constraints

Generated PDF text is rasterized using browser canvas and system fonts. The automated test confirms PDF generation, not font completeness or print-quality correctness for every script/device.

