# InvoicePico — Release Closure B.2.1 Report

**Engineering implementation: COMPLETE.** Finnish domestic, Estonian domestic and ISO 11649 RF references are generated and validated locally. Payment-profile selection, collision checks, document lifecycle, preview/PDF, encrypted backups and all 23 interface locales are integrated. No Git commit or push was made.

## Implemented schemes and profile matrix

| Payment profile | Available reference choices |
|---|---|
| FI | No reference, Finnish domestic (FI), ISO 11649 RF, unstructured text |
| EE | No reference, Estonian domestic (EE), ISO 11649 RF, unstructured text |
| DE | No reference, ISO 11649 RF, unstructured text |
| NL | No reference, ISO 11649 RF, unstructured text |
| SE / other | No reference, ISO 11649 RF, unstructured text; Swedish OCR is not implemented |

This matrix describes reference handling only. It does not claim complete country-specific invoicing, tax or banking compliance. Dutch domestic references and Swedish OCR remain unsupported. No barcode or QR code was added.

## Authoritative rules and vectors

| Scheme | Verified rules used | Published vector |
|---|---|---|
| Finnish domestic | 7–3–1 weights from right to left; 3–19 digit base and 4–20 digit complete reference; no leading zero in the canonical reference; display groups of five | Base `123456` → `1234561` |
| Estonian domestic | 7–3–1 weights from right to left; 1–19 digit base and 2–20 digit complete reference; display groups of four | Base `12131295` → `121312952` |
| ISO 11649 RF | `RF` prefix, two check digits and a 1–21 character A–Z/0–9 body; total 5–25 characters; exact incremental Mod 97 arithmetic; display groups of four from the left | Base `2348236` → `RF332348236`; `RF98 REF 1234` validates |

Sources consulted:

- [Finance Finland — Forming a Finnish reference number](https://www.finanssiala.fi/wp-content/uploads/2021/03/Forming_a_Finnish_reference_number.pdf)
- [Estonian Banking Association — Reference number 7–3–1 method](https://pangaliit.ee/arveldused/viitenumber/7-3-1meetod) and its [reference specification](https://pangaliit.ee/arveldused/viitenumber)
- [Finance Finland — ISO 11649 RF structure, valid from 18 November 2024](https://www.finanssiala.fi/wp-content/uploads/2024/04/structure-of-the-rf-creditor-reference-iso-11649.pdf)
- [Finance Finland — RF check calculation and examples](https://www.finanssiala.fi/wp-content/uploads/2021/03/Kansainvalisen_viitenumeron_rakenne_ja_tarkisteen_laskenta.pdf)
- [Dutch Payments Association — payment-reference guidance and RF example](https://www.betaalvereniging.nl/en/knowledge-base/special-accounts-and-services/payment-reference/)

RF references are not guaranteed to be accepted by every recipient bank or every domestic payment channel. The editor says to check acceptance with the recipient's bank. The Dutch national reference specification is not implemented because its authoritative technical rules were not available in the cited public guidance.

## Generation, validation and document lifecycle

- The editor has localized payment-profile and reference-scheme selectors, a reference input, an explicit Generate reference button for implemented schemes, and an inline status. Manual invalid entries remain visible, are marked invalid on the input, and prevent issuing the document. Unstructured text is clearly labelled as unvalidated.
- FI and EE generation applies the documented 7–3–1 check digit and validates each country's own length constraints. FI rejects leading zeroes. RF generation and validation use incremental modulo 97, avoiding imprecise JavaScript integer arithmetic for long references. The reference input does not impose a short HTML `maxlength`; overlong manual values remain intact and are reported invalid.
- Domestic values are stored without presentation whitespace. RF values are stored uppercase without whitespace. PDF and live preview use their standard grouping; entered values are not silently truncated or given a replacement check digit.
- Generation uses a persisted workspace numeric sequence (first base `1000000000`), not customer names, amounts, dates or random values. A read/write IndexedDB transaction reserves the sequence and checks existing references for the same scheme before saving. Concurrent reservations serialize in IndexedDB; ordinary workspace writes preserve the higher reserved sequence. Browser checks covered parallel reservations and a subsequent stale snapshot save.
- Replacing a reference requires confirmation. Draft references can be edited. Issuing the document validates the selected scheme and freezes the reference; historical imported non-drafts are migrated as frozen. Interface-language changes do not generate or alter references.
- Duplicating an invoice keeps the separate customer reference but clears the payment reference and resets the scheme to “No payment reference”. The duplicate does not inherit the original payment identifier.
- Preview and Classic, Modern and Compact PDFs display the localized scheme label and formatted value when its existing B.1 visibility setting is enabled. Hiding the field does not delete its stored value. Invoice totals and calculation code were not changed.
- The payment-reference sequence and document reference fields survive save/reload and encrypted backup/restore. IndexedDB schema version and backup encryption format were not changed.

## Localization and subscription levels

Added 20 translated interface strings in each of the 23 supported locales, raising the catalog from 767 to **787 entries per locale**. Placeholder sets are checked for every new string. The existing i18n system is used; Interface Language, Document Language, formatting locale, payment profile and currency remain independent. Native-speaker review has not been performed.

Simple, Advanced and Entrepreneur browser workflows all generated a verified FI reference. Existing plan pricing and unrelated plan capabilities were not changed.

## Verification

| Check | Result |
|---|---|
| Unit tests (`npm test`) | **64/64 passed**, including official vectors, independent Mod 97 comparison, limits, invalid characters/check digits, profile matrix, sequence collisions, import migration, encrypted backup and translation completeness/placeholders |
| Project syntax/check (`npm run check`) | Passed, including new reference, localization and IndexedDB modules |
| B.2.1 browser acceptance | Passed at `/CompanyTools/InvoicePico/`: FI, EE and RF UI workflows; invalid input and issue prevention; issued-reference lock; duplicate clearing; preview/PDF visibility; all three PDF layouts; all three plans; concurrent allocation and stale-save sequence preservation; widths 320, 375, 390, 430, 768, 1024, 1440 and 1920 px |
| B.1 browser regression | Passed: reference separation, visibility, frozen issued appearance, backup/reload, 23 interface-language changes, all three PDF layouts and eight widths |
| A.4 PDF regression | Passed: 40 PDFs, 8 document languages, 5 document types and all three invoice layouts |
| A.4 offline/PWA regression | Passed under `/CompanyTools/InvoicePico/`: all 23 locales and both new modules cached offline, old app-shell cache removed, local IndexedDB data retained |
| In-memory browser workflow | Passed: editor, calculations, PDF export, OCR flow, backup, mobile and legal navigation; no browser errors or mobile overflow |
| `git diff --check` | Passed |

These are local browser checks using the GitHub Pages subpath structure. A live GitHub Pages deployment or bank acceptance was not tested.

## Changed files

- `src/payment-reference.js` — verified generation, validation, normalization and formatting.
- `src/model.js`, `src/db.js` — profile options, sequence/collision helpers, atomic local reservations, additive import handling and frozen-reference state.
- `src/app.js`, `src/pdf.js`, `styles.css` — editor controls, inline validation, lifecycle, preview/PDF output and mobile layout.
- `src/i18n-b2-1.js`, `src/i18n.js` — 23-locale strings in the existing catalog.
- `sw.js`, `package.json` — offline shell and source checks.
- `tests/payment-reference.test.mjs`, `tests/browser_b2_1_payment_references.py`, `tests/core.test.mjs`, `tests/browser_b1_invoice_fields.py`, `tests/browser_i18n_a4_offline.py`, `tests/browser_in_memory.py`.
- `docs/DEVELOPMENT_STATUS.md` and this report.

## Limits and next release work

- The reference checks establish format and checksum validity only; they do not establish bank acceptance or full national invoice compliance.
- Dutch domestic reference, Swedish OCR, payment barcodes and EPC QR codes are not implemented. Swedish OCR belongs to B.2.2; payment barcode/QR work remains B.3.
- Existing unstructured references remain manually entered and are not verified against a national scheme.
- No changes were made to invoice calculations, PDF layout algorithms, OCR engine, signature geometry, legal contract bodies, subscription prices or payment integrations.
- **No commit or push was performed.** B.2.2 was not started.
