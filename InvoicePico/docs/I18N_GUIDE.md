# InvoicePico language support

## Language settings

InvoicePico stores two independent language choices:

- **Interface language** is shared by the public landing page and the application. The landing header and application header write the same `invoicepico_interface_language` preference, so the choice follows navigation and returning to the landing page. It is also included in newly exported encrypted backups when supported.
- **Default document language** is stored in workspace settings and is available under **Settings → Language & Region**. It is used when creating a document.
- **Document language** is stored on each document as `documentLanguage`. The editor can override it for one document. It controls generated document labels, dates, number formatting, and PDF labels. It does not change the interface, amounts, calculations, or text entered by the user.

The interface language is detected from the browser on first use and then persisted. Unsupported or missing values fall back to English. Older workspaces and backups without document language fields also fall back to English.

## Supported locale codes

`en`, `fi`, `et`, `sv`, `nb`, `da`, `de`, `es`, `tr`, `fr`, `it`, `nl`, `pl`, `pt-PT`, `pt-BR`, `uk`, `cs`, `sk`, `hu`, `ro`, `el`, `lt`, and `lv`.

Language names are shown in their native form. English is the fallback language and the source-key dictionary. The document formatter maps codes to BCP 47 locales in `src/i18n.js`.

## Translation coverage and adding translations

The locale list and language preference plumbing are complete, but the interface dictionaries are not full translations of the product. Most non-English locales currently cover common navigation and document labels only; Finnish has additional partial page translations. Untranslated interface text remains in English. Do not present this as complete 23-language localization.

Add or edit source-key translations in `COMMON` in `src/i18n.js`. Keep English keys stable, preserve `{parameter}` placeholders, and add translations for every new user-visible interface string. `t(key, language, params)` falls back to English when a translation is absent. `hasTranslation` can be used to audit coverage. `translateDom` translates matching UI text and attributes while skipping user-entered document content marked with `data-document-content` or `data-no-i18n`.

For new locales, add a native name, code, and valid `Intl` locale in `LANGUAGES`, then add its dictionary. Verify that `Intl.NumberFormat` and `Intl.DateTimeFormat` accept the chosen locale in supported browsers.

## Offline and backup behavior

The service worker shell includes `src/i18n.js`. Its existing network-first update strategy refreshes the shell when a new version is available online. Saved workspace settings and per-document language are part of the existing workspace backup. The encrypted backup also carries the shared interface preference for clients that support that field; old backup files remain readable.

## Current PDF limitation

PDF text is rasterized through the browser canvas and uses the platform's system font fallback. Greek and Cyrillic glyph availability therefore depends on the device fonts; fonts are not embedded in the PDF. Verify output on the target device before sending a document.
