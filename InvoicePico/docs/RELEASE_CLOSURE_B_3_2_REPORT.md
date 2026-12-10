# InvoicePico — Release Closure B.3.2
## EPC / SEPA payment QR code

**Engineering implementation: COMPLETE.** The EPC invoice QR feature now generates standard SCT payment data and QR symbols locally. Existing B.3.1 barcode verification remains **BLOCKED** pending physical print-quality measurement and bank-reader testing.

## Standard and implementation

- Applied **EPC069-12 v3.1 (March 2024)** for invoice-based SEPA Credit Transfer capture. The EPC document library was checked for a later version specifically superseding v3.1; none was listed as of 10 December 2026. Merchant/point-of-interaction EPC024-22, Swiss QR-bill, and national bank barcodes are separate formats.
- The encoder creates version `002`, UTF-8 character-set `1`, `SCT` payloads with the prescribed LF-delimited field order, required empty intermediate positions, and no trailing separator. It validates the 331-byte EPC limit before encoding.
- The vendored Project Nayuki encoder produces QR symbols locally at error-correction level M, capped at version 13, with a four-module quiet zone. No invoice data is sent to a QR service. License attribution is in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
- The supported SEPA destinations follow EPC409-09 v8.0. IBAN country length and MOD-97 are checked. Non-EEA destinations require a BIC; BIC is never guessed. Country eligibility does not prove that the receiving PSP participates in SCT.
- Amount comes from the existing invoice calculation, is represented exactly in cents, must be positive and within EPC's EUR bounds, and is never converted. Only EUR invoices produce a payment QR.

## Remittance and payment-profile behavior

- A valid ISO 11649 RF reference goes in structured remittance. The separate message field stays empty; an existing RF reference controls the mode automatically.
- Finnish and Estonian domestic references are not treated as RF. Users can select an explicit unstructured SEPA message; the UI explains that it is not structured and may require manual matching. Selecting that mode without a message, or entering a message while another mode is selected, prevents QR generation.
- Swedish Bankgirot OCR is rejected as a separate payment instruction. FI printable/virtual barcodes and EPC QR may coexist only when their shared account, amount, and reference information agree. Invalid or contradictory data displays an unavailable state, never a placeholder QR.
- The editor reads the seller/payee snapshot, IBAN/BIC, existing invoice total, currency, profile, and invoice reference. Interface language and document language do not alter encoded payment data.

## UI, persistence, rendering, and offline behavior

- The invoice editor includes a compact remittance-mode selector, message field, live availability status, readable QR, read-only payload, and copy action. EPC visibility defaults off for all subscription tiers and follows the existing workspace-default, per-document override, and issued-document snapshot system.
- Remittance mode and message persist with the document, survive duplication and encrypted backup/restore, and are not stored as a QR bitmap. Issued invoices retain their own payment data and visibility.
- The shared A4 renderer places valid payment codes in the lower area of the invoice's last page when the invoice content leaves enough room. The QR occupies the lower-left area; the Finnish bank barcode is at lower right, with its virtual digits directly beneath. A separate payment-code page is retained as a fallback for documents whose content or signature needs the reserved area. PDF tests exercised Classic, Modern, and Compact layouts across all three plan variants.
- The service-worker shell cache was versioned to `v0.9.19` and includes the new translations, validator, and QR encoder.

## Acceptance results

| Area | Result |
|---|---|
| EPC payload and official v1/v2 fixtures | PASS |
| IBAN checksum/length, destination and BIC rules | PASS |
| EUR cents and invalid amount handling | PASS |
| RF vs unstructured remittance and domestic-reference distinction | PASS |
| QR ECC M, version ≤13, byte limit, UTF-8, quiet zone | PASS |
| Independent QR decoding from editor image and exported PDF | PASS |
| FI, EE, DE, NL and SE profile selection workflows | PASS |
| Three plan defaults and document visibility snapshots | PASS |
| Classic, Modern and Compact PDF rendering | PASS |
| Finnish barcode coexistence and mismatch blocking | PASS |
| Save/reload, duplication, issued-document retention, backup | PASS |
| 23-locale UI catalog | PASS — 866 entries per locale |
| Responsive B.3.2 browser run | PASS — 320, 375, 390, 430, 768, 1024, 1440, 1920 px |
| Offline/PWA cache and data retention | PASS |
| Localization/responsive browser matrix | PASS — 7,176 combinations, zero untranslated candidates, overflow, or page errors |
| Existing Node tests | PASS — 83/83 |
| Existing syntax checks | PASS |
| Existing browser regressions | PASS — B.1, B.2.1, B.2.2, B.3.1, A.4 PDF, offline/PWA, in-memory |
| `git diff --check` | PASS |

The B.3.2 browser test independently decoded the generated SVG and a QR rendered into the exported PDF using OpenCV. Nine PDF render combinations (three plans × three layouts) placed the QR on the invoice's first page for the short-invoice fixture; that fixture also placed the Finnish barcode and virtual digits on that page. UI checks also covered the five existing payment profiles, interface/document language independence, backup persistence, and all eight viewport widths.

## External verification and remaining work

- **Banking-app acceptance is unverified.** Independent decoding proves the QR payload can be recovered from the tested image and PDF; it does not prove support by every banking application or receiving PSP. No universal compatibility claim is made.
- **B.3.1 remains BLOCKED** until a calibrated ISO/IEC 15416 verifier measures a printed sample against the requested grade and a physical bank reader is tested. The Finance Finland v5 example-3 discrepancy also remains open for external clarification. No physical certification was simulated.
- **Long-content fallback:** documents that do not leave enough safe room after totals, terms, notes, or signature retain a separate payment-code page. This avoids covering invoice content or colliding with the footer.
- No Git commit or push was performed.

## Sources

- [EPC069-12 v3.1, SCT QR Code Guidelines (official PDF)](https://www.europeanpaymentscouncil.eu/sites/default/files/kb/file/2024-03/EPC069-12%20v3.1%20Quick%20Response%20Code%20-%20Guidelines%20to%20Enable%20the%20Data%20Capture%20for%20the%20Initiation%20of%20an%20SCT.pdf)
- [EPC409-09 v8.0, EPC List of SEPA Scheme Countries (official PDF)](https://www.europeanpaymentscouncil.eu/sites/default/files/kb/file/2025-12/EPC409-09%20EPC%20List%20of%20SEPA%20Scheme%20Countries%20v8.0.pdf)
- [Project Nayuki QR Code generator and source repository](https://github.com/nayuki/QR-Code-generator)
