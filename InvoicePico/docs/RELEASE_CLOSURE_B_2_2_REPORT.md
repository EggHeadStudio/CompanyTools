# Release Closure B.2.2 - Swedish Bankgirot OCR References

**Status: implementation in progress; release acceptance is not complete.**

## Implemented

- Added Swedish Bankgirot Modulus 10 generation and validation to the existing payment-reference engine. Whitespace is treated as presentation; non-digits, incorrect check digits and out-of-range references remain invalid.
- Added OCR 1 (soft check-digit), OCR 2 (hard check-digit), OCR 3 (variable length digit) and OCR 4 (agreement-defined fixed lengths). OCR 4 requires one or two configured lengths; generation refuses to truncate an allocated sequence to fit.
- Verified the official manual example `12345682`; its body `1234568` produces check digit `2`. The independently known Luhn vector `79927398713` is also covered by the same Modulus 10 arithmetic.
- Added Swedish workspace settings for Bankgiro destination, agreement mode, permitted fixed lengths and the existing payment profile. OCR is exposed only for profile SE when a 7 to 8 digit manually supplied Bankgiro number, SEK currency and agreement mode are present. This checks only the documented number shape; ownership and account validity are not checked. An IBAN is not treated as a Bankgiro destination.
- Added a per-invoice agreement-mode override, while fixed lengths are inherited from the workspace. Issued documents freeze the agreement snapshot. OCR 1 invalid check digits remain marked invalid and require explicit confirmation before issuing.
- Reused the current workspace sequence allocator and atomic IndexedDB transaction. Generated values are checked against existing documents. Duplicates clear the payment reference and agreement snapshot.
- Added conditional Bankgiro destination display to live preview and the existing shared PDF rendering path. The Bankgiro label follows Document Language. No barcode or QR payment code was added.
- Preserved the existing encrypted backup format; added import sanitization for the Bankgiro destination and agreement snapshots. Bumped the offline shell cache to `invoicepico-shell-v0.9.13`.
- Added twelve translated strings in all 23 interface locales (799 catalog keys per locale, based on the recorded 787-key B.2.1 baseline).

## Standards sources

Checked 10 December 2026. Bankgirot's [OCR reference-control page](https://www.bankgirot.se/en/services/incoming-payments/bankgiro-receivables/ocr-reference-control/) describes the bank-agreement control modes and 2 to 25 digit range. The [Bankgirot incoming-payments user manual](https://www.bankgirot.se/globalassets/dokument/anvandarmanualer/bankgiroinbetalningar_anvandarmanual_sv.pdf), cover dated October 2023, sections 5.2.1 through 5.2.3, describes Modulus 10 and the length digit, including `12345682`. The [Bankgirot FAQ](https://www.bankgirot.se/en/services/incoming-payments/bankgiro-receivables/faq/) describes Bankgiro numbers as 7 or 8 digits. No account ownership validation is claimed.

## Verification

- Node suite: **67/67 passed** after the final OCR 4 no-truncation guard and localization coverage test.
- `npm run check`: passed after the final OCR 4 guard.
- `tests/browser_b2_2_swedish_ocr.py`: passed. It configures SE/SEK/Bankgiro/OCR2, verifies persistence across reload, generates a reference, switches Interface Language while preserving the value, and checks overflow at 320, 375, 390, 430, 768, 1024, 1440 and 1920 px in Swedish, Finnish, English and German.
- Updated A4 preview canvas accessible names to include the current page and visible payment reference in Document Language. The B.2.1 browser test now asserts this accessible content (including visibility toggling) and passes its FI/EE/RF, lifecycle, all-plan, all-layout and width coverage.

## Outstanding acceptance work

- Add or run browser coverage for OCR1 confirmation, OCR3/OCR4 UI workflows, all five profile switches, all three plans, per-invoice overrides, all three PDF layouts, encrypted backup/restore through the UI and offline startup. A settings reset-to-safe-defaults control is also not implemented.
- The twelve added catalog strings are checked across all 23 locales. Some agreement-mode option descriptions and less common validation paths remain English; full application-owned string localization acceptance is therefore not met.
- The B.2.1 preview assertion is now updated and passes. The focused B.2.2 browser test is not a substitute for the full B.2.2 acceptance matrix.

No B.3 work, Git commit or push was performed.
