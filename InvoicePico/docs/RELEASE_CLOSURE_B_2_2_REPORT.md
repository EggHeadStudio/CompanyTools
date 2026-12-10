# Release Closure B.2.2 — Swedish Bankgirot OCR References

**Engineering acceptance: COMPLETE**
**Reviewed:** 10 December 2026
**Deployment and independent language review:** not performed

## Result

The existing Swedish Bankgirot OCR implementation has completed the B.2.2 engineering acceptance scope. OCR1–OCR4 workflows, safe settings reset, country profiles, all three demo tiers and PDF layouts, encrypted backup/restore, 23-locale UI strings, offline shell behavior and responsive workflows are covered by the browser/regression checks below. No B.3 work, Git commit or push was performed.

## Implementation changes

- Added a small reset action for Swedish payment settings. It asks for confirmation, restores the automatic profile and clears the Swedish OCR agreement/fixed-length configuration. It preserves company data, bank details, numbering and existing documents.
- OCR1 invalid-checksum issuing now requires an explicit confirmation. The saved document retains an audit marker, and the reference remains invalid in editor status/accessibility text and generated PDF. The application does not promise that a bank will accept it.
- Changing a payment profile when the current reference is incompatible now requires an explicit choice; the current value is not silently converted. The decision is recorded on the local draft and surfaced for review. Editing clears the review marker.
- Localized OCR agreement choices and their descriptions update immediately when Interface Language changes. Added localized reset, profile-switch, generation, Bankgiro validation/help, fixed-length validation and OCR1 override text. B.2.2 now provides 25 translated keys in each of 23 locales (575 locale-key values); no missing values, replacement characters or lossy question-mark substitutions were found by the focused checks.
- PDF rendering includes a clear, localized invalid-OCR1 warning for documents issued after the explicit override.
- Updated A4 preview accessibility labels to include the visible customer/payment references and OCR1 invalid state. Updated browser checks to use the current A4 canvas preview.
- Added required B.2.2 localization asset to the app-shell list and bumped the service-worker cache to `invoicepico-shell-v0.9.16`.

## Acceptance matrix

| Area | Result |
|---|---|
| OCR1 browser workflow | **PASS** — valid generation, manual invalid reference, explicit issue confirmation, reopen and rendered PDF warning; checksum remains invalid |
| OCR2 browser workflow | **PASS** — strict validation and invalid issue prevention |
| OCR3 browser workflow | **PASS** — min/normal/max lengths, independently checked vector, length digit and check digit validation, no truncation |
| OCR4 browser workflow | **PASS** — required fixed lengths, generation limits, missing/invalid values and no sequence truncation |
| Safe settings reset | **PASS** — cancel/apply, reload and preservation of issued document, reference, agreement snapshot and company/bank data |
| Five payment profiles | **PASS** — FI, EE, DE, NL and SE options and FI→SE, SE→DE, EE→NL, NL→FI, SE→FI→SE switches; no silent conversion |
| Simple/Advanced/Entrepreneur | **PASS** — reference workflows and validations available in all three tiers |
| Classic/Modern/Compact PDFs | **PASS** — rendered text checked for references, destination and payment labels; amount and layout checks retained |
| Encrypted backup/restore | **PASS** — actual UI export/restore, wrong password rejection, issued and draft preservation, sequence continuity |
| 23-locale UI acceptance | **PASS** — OCR controls, descriptions, preview accessible names and validation states checked through language switching; B.2.2 translation module has 25 keys per locale |
| Offline/PWA | **PASS** — deployed-subpath fixture, offline settings/reference/PDF/language workflow, cache update and IndexedDB retention |
| Responsive acceptance | **PASS** — settings/editor checked at 320, 375, 390, 430, 768, 1024, 1440 and 1920 px, across Swedish, Finnish, English and German |
| Existing regression tests | **PASS** — 67/67 Node tests, syntax checks, B.1/B.2.1, A.3.2/A.4 PDF, offline and in-memory regressions |

## Verification record

- `npm.cmd test`: **67/67 passed**.
- `npm.cmd run check`: **passed**.
- `tests/browser_b2_2_swedish_ocr.py`: **passed**, exit code 0. The browser test is silent on success.
- `tests/browser_b2_1_payment_references.py`: **passed**.
- `tests/browser_b1_invoice_fields.py`: **passed**.
- `tests/browser_i18n_a3_2.py`: **passed**; 6 routes × 23 locales and 240 responsive route/locale/width checks.
- `tests/browser_i18n_a4_pdf.py`: **passed**; 40 rendered PDFs, 8 document locales, 5 document kinds, 3 invoice layouts.
- `tests/run_a4_offline_github_path.py`: **passed** at `/CompanyTools/InvoicePico/`; all 23 locales cached, service-worker update verified, IndexedDB retained, OCR WASM not cached.
- `tests/browser_in_memory.py`: **passed**.
- `git diff --check`: **passed**.

The B.2.2 browser workflow covers OCR1 override persistence and PDF text, OCR2 rejection, OCR3 boundaries and independent vectors, OCR4 fixed-length/no-truncation behavior, five-country transitions, all plans/layouts, backup/restore through the app UI, offline generation/export, language switching and the eight responsive widths. Existing FI/EE/RF vectors and lifecycle checks remain green.

## Standards and limitations

Bankgirot's [OCR reference-control page](https://www.bankgirot.se/en/services/incoming-payments/bankgiro-receivables/ocr-reference-control/) describes agreement-dependent OCR controls and reference length. Its [incoming-payments user manual](https://www.bankgirot.se/globalassets/dokument/anvandarmanualer/bankgiroinbetalningar_anvandarmanual_sv.pdf) documents Modulus 10 and the length digit, including the `12345682` example. The implementation and local tests do not verify Bankgiro ownership or actual acceptance by any bank. Bank integration, barcodes and QR payment codes remain outside this release.

The GitHub Pages base path and offline behavior were tested in a local deployment fixture; the live hosted site and physical iOS/Android/desktop devices were not tested. Translations are engineering-reviewed for coverage and format, but independent native-speaker review remains outstanding. These limitations do not change the local engineering acceptance result.

No remaining B.2.2 engineering defects were found by the listed checks. No Git commit or push was made.
