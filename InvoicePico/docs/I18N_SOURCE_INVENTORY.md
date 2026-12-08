# InvoicePico localization source inventory

The full machine-readable inventory is [`I18N_SOURCE_AUDIT.json`](I18N_SOURCE_AUDIT.json). It includes exact missing catalog keys per locale and unchanged English-source candidates grouped by rendered route and locale.

The inventory contains 296 source phrases across 23 locale dictionaries. The first 113 are shared across all dictionaries. Finnish contributes 183 additional source entries; the other 22 locales currently lack those 183 values. The audit covers 20 representative public/application screens and states at 320, 375, 390, 430, 768, 1024 and 1440 px.

`untranslatedCandidatesByScreenAndLocale` and `untranslatedAttributesByScreenAndLocale` are source candidates, not an automatic declaration that every value needs translation. They include some generated dates, sample document values and other dynamic strings. User-entered content, document preview content and legal contract body text are excluded. Review each route-specific list before changing a source.

The browser gate currently fails while catalog or runtime candidates remain. Responsive overflow and browser error checks pass. See [`BATCH_004_2_I18N_FINAL_REPORT.md`](BATCH_004_2_I18N_FINAL_REPORT.md) for scope, results and remaining work.
