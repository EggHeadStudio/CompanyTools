# InvoicePico — Release Closure B.3.3.2

## Status

**Engineering implementation and local acceptance: PASS.** Finnish barcode, virtual barcode, and EPC QR are rendered on invoice page 1. Country layout presets and a versioned, local, explicitly unverified regulatory-evidence record are integrated with the existing document, backup and PDF paths.

This is not statutory invoice issuance or a compliance certification. InvoicePico has no tax-authority, certification, invoice-registration, electronic-signature or e-invoice integration. The country requirements matrix documents that boundary and the official-source findings: [`COUNTRY_INVOICE_REQUIREMENTS_MATRIX.md`](COUNTRY_INVOICE_REQUIREMENTS_MATRIX.md).

## Implementation

### First-page payment codes

The renderer determines valid payment representations before pagination and reserves room on the first invoice page for the enabled Finnish barcode, virtual barcode and EPC QR. Long invoices paginate their line items while keeping payment codes on page 1. The old separate payment-code page path was removed. Payment text fields, totals, signatures and continuation text retain their existing handling; content that cannot safely share the reserved area continues to another page. QR and barcode controls remain independently governed by their saved visibility flags. No code is drawn on non-invoice pages or repeated on continuation pages.

The shared preview and PDF renderer remain the source of layout. The payment-code symbols stay vector-rendered in PDFs, and the searchable text layer remains available. The B.3.3.2 acceptance found the codes on page 1 for both a short invoice and a 28-line invoice, for all five country layouts.

### Country layouts

Added `Standard`, `Finnish`, `Estonian`, `German`, `Dutch` and `Swedish` visual layout presets. Presets use the shared renderer and add restrained decorative accents. Workspace selection supplies the default for new documents; an invoice can store a distinct layout in its branding snapshot. Issued documents retain their snapshot. The setting is not gated by subscription tier and does not change tax jurisdiction, document language, currency, calculations, payment profile or the existing Classic/Modern/Compact layout selection.

### Regulatory evidence and safe limits

Added an explicit version-1 local evidence record for Mexico, Argentina, Colombia, Brazil, Chile, Portugal, India and Saudi Arabia. It can hold document type, authority/system identifier, authorization/document identifier, series, timestamp, payload reference, authority-provided text, HTTPS verification URL and notes. The sanitizer strips active markup, rejects non-HTTPS URLs and forces `verificationStatus: unverified` with no validated timestamp, even if imported input claims otherwise.

Invoice editor and settings explain that no authorized government integration is configured and that the ordinary PDF is not a cleared fiscal invoice. Manual evidence does not imply official approval. Issuing freezes the evidence snapshot; visible evidence is rendered as searchable text on a continuation page. Optional field visibility and existing backup/restore serialization are preserved. No legal contract body, calculation, PDF font layer, schema, payment integration or backup encryption format was changed.

### Localization and offline shell

Added 29 B.3.3.2 localization entries in each of the 23 supported locales (667 locale values), including the updated first-page payment status messages. The new catalog is loaded by the current translation merge and included in the offline service-worker shell. Cache version is `invoicepico-shell-v0.9.23`.

## Research summary

Official-source review confirms that several targeted regimes depend on authorization, registered/certified software, digital signatures, authority-assigned identifiers, electronic transmission or validation, and authority-specific QR/XML data. A visually plausible PDF, QR, barcode, identifier or user-entered evidence alone does not establish those conditions. Source-by-source scope, caveats and links are in the [country requirements matrix](COUNTRY_INVOICE_REQUIREMENTS_MATRIX.md). Chile's linked technical guide is dated 2021; current rules and applicability remain to be verified before any implementation. Rules in all jurisdictions can change and depend on taxpayer and transaction context.

## Acceptance results

| Check | Result |
|---|---|
| `npm.cmd run check` | PASS |
| `npm.cmd test` | PASS — 87/87 |
| B.3.3.2 browser acceptance | PASS — five country layouts; QR and both Finnish barcode forms on page 1 for short and 28-line invoices; searchable unverified regulatory appendix; 320, 375, 390, 430, 768, 1024, 1440 and 1920 px without horizontal overflow |
| B.3.1 Finnish payment-code browser regression | PASS — preview update, vector PDF dimensions/quiet zones, all three plans/layouts, visibility, issue lock and eight widths |
| B.3.2 EPC QR/PDF/browser regression | PASS — QR decoded independently; profiles, persistence, offline/PDF workflow and eight widths |
| B.3.3.1 searchable PDF regression | PASS — all five document types, all three plans and tested layouts; selectable/searchable Unicode text and mobile download |
| Regulatory evidence safety | PASS — forged verified status and validation time are discarded; PDF says `unverified`; active markup and non-HTTPS links are rejected |
| Backup persistence | PASS — encrypted model backup/restore and imported workspace preserve country layouts and unverified evidence |
| Localization | PASS — required B.3.3.2 strings exist in all 23 locales; full 7,176-case browser locale matrix was not rerun |
| Country-law/certification acceptance | NOT CLAIMED — no authority integrations, certification or jurisdiction-specific issuance workflow |

The browser acceptance uses local Chromium/Edge and a local development server. It is not a live GitHub Pages deployment check or a physical mobile-device test. The browser workstream runs under the repository's `/CompanyTools/InvoicePico/` base path in its existing regressions; B.3.3.2 introduces no new network assets.

## Remaining issues and explicit limits

- Calibrated barcode print-quality measurement and physical financial-institution reader acceptance remain blocked under B.3.1.
- EPC QR acceptance by a real banking app or PSP remains unverified under B.3.2.
- No Mexican CFDI/PAC, Argentine ARCA, Colombian DIAN, Brazilian NF-e/SEFAZ, Chilean SII, Portuguese certified-software/AT, Indian IRP/GSTN or Saudi ZATCA issuance is implemented.
- No native-speaker/legal review of every translated jurisdiction-specific explanation was performed for this release.
- Country layouts are visual templates only; they are not national invoice formats.
- All authority-specific legal requirements, taxpayer applicability and current schemas need fresh primary-source and qualified local review before implementation.

No Git commit or push was made.
