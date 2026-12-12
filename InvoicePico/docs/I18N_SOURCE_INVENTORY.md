# InvoicePico localization source inventory

The full machine-readable inventory is [`I18N_SOURCE_AUDIT.json`](I18N_SOURCE_AUDIT.json). It records catalog coverage, placeholder checks, rendered public/application routes, translated accessibility attributes, responsive overflow and page errors.

Current acceptance covers **993 source keys in each of 23 locales** and 39 route/state groups at eight widths (320, 375, 390, 430, 768, 1024, 1440 and 1920 px): **7,176 combinations**. The latest browser run found no missing or empty catalog values, placeholder mismatches, untranslated application-owned strings or attributes, horizontal overflow, or page errors. Dynamic document canvas labels are intentionally excluded from the interface-language comparison because they follow each document's saved Document Language; user-entered invoice data and legal contract bodies are also excluded.

See [`RELEASE_CLOSURE_B_4_2_REPORT.md`](RELEASE_CLOSURE_B_4_2_REPORT.md) for the latest acceptance evidence and [`BATCH_004_2_I18N_FINAL_REPORT.md`](BATCH_004_2_I18N_FINAL_REPORT.md) for historical localization work.
