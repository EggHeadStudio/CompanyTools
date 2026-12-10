# InvoicePico — Release Closure B.3.1

## Status

**Implementation: complete. Print-quality acceptance: BLOCKED.** The app generates Finnish bank barcode versions 4 and 5, the matching 54-digit virtual barcode, and Code 128 Set C output from current invoice data. PDF dimensions and quiet zones are verified in-browser. No calibrated ISO/IEC 15416 print verifier or physical bank barcode reader was available, so the Finance Finland quality class and real-world scan reliability are unverified. This release does not claim that the resulting invoice is an official Finance Finland credit-transfer form.

## Standard applied

The implementation follows Finance Finland's [Bank Bar Code Guide v5.3](https://www.finanssiala.fi/wp-content/uploads/2021/03/Bank_bar_code_guide.pdf), corrected 21 October 2019. Finance Finland's [technical documents index](https://www.finanssiala.fi/en/topics/payment-services-in-finland/payment-technical-documents/) continues to list guide v5.3. Sections 9 and 10 define v4 and v5 data; sections 6–8 and 11–12 define Code 128 Set C, print dimensions, human-readable text separation and the Modulo 103 checksum. The guide specifies use on its defined credit-transfer form. InvoicePico places codes in the lower area of an invoice page when space permits, with a separate page as fallback, and does not claim official form status.

The canonical payload has exactly 54 numeric digits. Version 4 carries a Finnish IBAN, EUR amount, reserved `000`, a Finnish domestic reference padded to 20 digits and due date `YYMMDD`. Version 5 carries a Finnish IBAN, EUR amount, a numeric RF field padded to 23 digits after its two check digits and due date. An absent due date is `000000`. Only numeric RF references are representable; alphanumeric RF references remain unchanged in the invoice and produce no barcode.

The Code 128 symbol uses Start C (105), the 27 pairs of the payload, its weighted Modulo 103 check character and the stop pattern. The source of truth is the existing calculated invoice total in cents plus the saved account, reference, currency and due date; no barcode-specific financial calculation is performed.

## Independent Finance Finland examples

The following expected payloads are fixed in `tests/payment-code-fi.test.mjs`; the expected digits and check values are not calculated by the production encoder in the test. “Guide row” refers to sections 13.1 and 13.2.

| Guide row | Version | FI IBAN | EUR amount | Reference | Due date | 54-digit payload | Code 128 check |
|---|---:|---|---:|---|---|---|---:|
| v4 #1 | 4 | FI79 4405 2020 0360 82 | 4,883.15 | 868516259619897 | 2010-06-12 | `479440520200360820048831500000000868516259619897100612` | 40 |
| v4 #2 | 4 | FI58 1017 1000 0001 22 | 482.99 | 559582243294671 | 2012-01-31 | `458101710000001220004829900000000559582243294671120131` | 55 |
| v4 #3 | 4 | FI02 5000 4640 0013 02 | 693.80 | 69875672083435364 | 2011-07-24 | `402500046400013020006938000000069875672083435364110724` | 14 |
| v4 #4 | 4 | FI15 6601 0001 5306 41 | 7,444.54 | 7758474790647489 | 2019-12-19 | `415660100015306410074445400000007758474790647489191219` | 63 |
| v4 #5 | 4 | FI16 8000 1400 0502 67 | 935.85 | 78777679656628687 | none | `416800014000502670009358500000078777679656628687000000` | 30 |
| v4 #6 | 4 | FI73 3131 3001 0000 58 | 0.00 | 868624 | 2013-08-09 | `473313130010000580000000000000000000000000868624130809` | 68 |
| v4 #7 | 4 | FI83 3301 0001 1007 75 | 150,000.20 | 92125374252539897737 | 2016-05-25 | `483330100011007751500002000092125374252539897737160525` | 45 |
| v4 #8 | 4 | FI39 3636 3002 0924 92 | 1.03 | 590738390 | 2023-03-11 | `439363630020924920000010300000000000000590738390230311` | 9 |
| v4 #9 | 4 | FI92 3939 0001 0033 91 | 0.02 | 1357914 | 2099-12-24 | `492393900010033910000000200000000000000001357914991224` | 30 |
| v5 #1 | 5 | FI79 4405 2020 0360 82 | 4,883.15 | RF09868516259619897 | 2010-06-12 | `579440520200360820048831509000000868516259619897100612` | 74 |
| v5 #2 | 5 | FI58 1017 1000 0001 22 | 482.99 | RF06559582243294671 | 2010-01-31 | `558101710000001220004829906000000559582243294671100131` | 31 |
| v5 #3* | 5 | FI02 5000 4640 0013 02 | 693.80 | RF61698756720839 | 2011-07-24 | `502500046400013020006938061000000000698756720839110724` | 34 |
| v5 #4 | 5 | FI15 6601 0001 5306 41 | 7,444.54 | RF847758474790647489 | 2019-12-19 | `515660100015306410074445484000007758474790647489191219` | 16 |
| v5 #5 | 5 | FI16 8000 1400 0502 67 | 935.85 | RF6078777679656628687 | none | `516800014000502670009358560000078777679656628687000000` | 15 |
| v5 #6 | 5 | FI73 3131 3001 0000 58 | 0.00 | RF10868624 | 2013-08-09 | `573313130010000580000000010000000000000000868624130809` | 91 |
| v5 #7 | 5 | FI83 3301 0001 1007 75 | 150,000.20 | RF7192125374252539897737 | 2016-05-25 | `583330100011007751500002071092125374252539897737160525` | 80 |
| v5 #8 | 5 | FI39 3636 3002 0924 92 | 1.03 | RF66590738390 | 2023-03-11 | `539363630020924920000010366000000000000590738390230311` | 10 |
| v5 #9 | 5 | FI92 3939 0001 0033 91 | 0.02 | RF951357914 | 2099-12-24 | `592393900010033910000000295000000000000001357914991224` | 33 |

\* The text extracted from guide section 13.2, invoice 3 lists only 26 data pairs (52 digits) while the same guide requires 54 digits, and its printed checksum 59 does not match that incomplete sequence. The test uses the invoice's printed IBAN, amount, reference and date, applies the section 10 23-digit RF-field rule, and expects the resulting 54-digit payload and its independently calculated check value 34. The other eight v5 vectors and all nine v4 vectors match the guide's stated checks.

## Implementation and persistence

- `src/payment-code-fi.js` validates FI IBAN mod-97, EUR, exact cent amounts, valid dates and existing Finnish/RF reference validators. It blocks incompatible profiles, missing or invalid references, alphanumeric RF values, out-of-range values and invalid dates rather than emitting a substitute code.
- Code generation and decoding share a canonical 54-digit payload. The read-only editor field contains only those digits; the copy action copies the unformatted value. The editor recalculates its display immediately when account profile, reference, amount, currency or due date changes.
- Two independent optional fields were added to the existing B.1 visibility system: printable barcode and virtual code. Both workspace defaults start hidden. New documents inherit defaults; drafts can override them; issued documents use their saved visibility snapshot. Existing documents without the fields remain valid with both options hidden.
- Both options are available for Simple, Advanced and Entrepreneur. Existing Classic, Modern and Compact PDF paths use the same generator. The live preview uses the same paginated page renderer and places codes at the bottom of the invoice's last page when there is enough room; otherwise it shows a separate payment-code page.
- PDF bar modules and checksum are true vector rectangles. The browser test measures a 92.7 mm symbol width, 11.5 mm height, horizontal centering and 20 mm side quiet zones at A4 output dimensions. A white quiet-zone rectangle is placed behind vector bars to cover the PDF's raster page layer. No human-readable data is adjacent to the symbol.
- The payment-code area labels show the same IBAN, amount, reference and due date encoded in the symbol. Any fallback page clearly says that it is not an official Finance Finland credit-transfer form.
- Visibility settings pass existing IndexedDB sanitation, snapshots, duplication, issued-document handling and encrypted backup round-trip tests. No database schema or backup-encryption format change was needed.
- All 26 new B.3.1 translation keys are present in each of the 23 supported locales. UI and accessibility strings use Interface Language; printed document labels continue to use Document Language. Encoded digits are never translated.
- `sw.js` cache is `invoicepico-shell-v0.9.18` and precaches both new local modules for offline startup.

## Verification

- **Unit tests:** 72/72 pass, including all 18 guide test cases (v5 #3 reconstructed to the guide's stated 54-digit field lengths), exact payload assertions, Code 128 checks, payload decoding, negative cases, date behavior, maximum-length numeric RF and all 23 locale keys.
- **Project syntax:** `npm.cmd run check` passes, including `src/i18n-b3-1.js` and `src/payment-code-fi.js`.
- **B.3.1 browser:** passes v4 editor generation, immediate recalc after amount/reference changes, clipboard copy, independent visibility, preview page navigation, all three PDF layouts, measured print dimensions, workspace default inheritance, issued visibility lock, all three plans, offline reload and widths 320, 375, 390, 430, 768, 1024, 1440 and 1920 px.
- **Global localization browser matrix:** passes all 23 locales, 39 captured application/page states, eight widths (7,176 combinations), 838 catalog keys per locale, placeholder checks, unsaved-draft and calculation preservation; zero missing catalog entries, empty values, placeholder mismatches, untranslated visible text or accessibility attributes, horizontal overflows, and page errors. The test refreshed `docs/I18N_SOURCE_AUDIT.json` and eight representative 390 px screenshots.
- **Existing regressions:** B.1 browser and B.2.1 browser pass; B.2.2 browser exits successfully; A.4 PDF acceptance passes 40 PDFs over eight document languages, five document kinds and three invoice layouts; A.4 offline/PWA acceptance passes at the GitHub Pages subpath.
- **Whitespace check:** `git diff --check` passes (Git only reports the repository's configured LF-to-CRLF working-copy warnings).

## Remaining limitations and next work

1. **BLOCKED: calibrated print-quality acceptance.** The Finance Finland guide requires quality class at least 1.5/10/670 under ISO/IEC 15416. Vector output and physical dimensions are verified, but a calibrated verifier, printed sample and real-bank-reader test were unavailable. Do not advertise guaranteed scannability or official-form compliance until that validation is completed.
2. The public guide's v5 invoice 3 text/checksum conflict is documented above and should be confirmed with Finance Finland before using that sample as a conformance fixture.
3. Independent native-speaker review remains outstanding, as already recorded for all machine-assisted locale catalogs.
4. B.3.2 has not been started; its scope requires its own supplied prompt. EPC/SEPA QR is explicitly outside B.3.1.

No Git commit or push was performed.
