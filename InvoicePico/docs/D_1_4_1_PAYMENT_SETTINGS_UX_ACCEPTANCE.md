# D.1.4.1 — Payment settings UX acceptance

19 December 2026. Presentation changes reuse the existing controls, form, validation, model and banking engines. Final executed results are recorded in the [release report](RELEASE_CLOSURE_D_1_4_1_REPORT.md) and [browser evidence](evidence/d1_4_1/final/product-ux/acceptance.json).

## Information hierarchy

1. **Workspace settings → Payment settings:** ordinary holder/payee, IBAN, BIC and payment-profile fields first, with concise account-ownership and profile-independence explanations.
2. **Bankgirot OCR agreement:** native expandable section containing Bankgiro destination, agreement mode, permitted lengths and existing eligibility/ownership warnings. Selecting Sweden opens it. Changing a profile never closes a focused section, destroys a control, clears entered values or disables form submission of retained agreement data.
3. **Payment reference:** a separate native explanation distinguishes document number, buyer/order reference, transfer-matching reference and bank-transaction reference. It directs reference/terms selection to each document; no unsupported workspace reference/terms default was invented.
4. **Invoice editor → Payment settings:** profile and reference controls stay together. The reference explanation is beside them. Swedish overrides, Finnish payment codes and EPC/SEPA instructions have their own compact native disclosures. Existing validation/eligibility messages remain inside the relevant section.
5. **Document appearance:** visual country preset and field visibility remain separate from actual bank configuration. Currency, formatting locale, interface language and document language remain independent settings.

Refreshing the reference card retains the open Swedish section and restores focus to the actual selected control. Native summaries support keyboard activation, preserve programmatic labels and use the existing mobile/touch styles.

## Banking behavior retained

| Mechanism | Retained condition/behavior |
|---|---|
| FI domestic | Original numeric generation, validation, allocation/collision rules |
| EE domestic | Original Estonian algorithm and profile eligibility; no inference from interface language |
| ISO RF | Original structured reference validation and existing remittance limitations |
| Bankgirot OCR 1–4 | SE profile, SEK, destination and existing bank-provided agreement; fixed lengths and OCR1 explicit invalid-checksum confirmation remain enforced |
| Finnish bank/virtual barcode | Original FI account/EUR/supported reference/date/amount restrictions; first-page PDF placement unchanged |
| EPC/SEPA QR | Separate original eligibility, remittance, payload and PDF behavior; no universal national barcode claim |
| Unsupported/saved values | Retained original review/reset/confirmation behavior; no silent conversion/deletion |

No account ownership, bank agreement, bank synchronization, accounting certification or bank-app acceptance is asserted.

## Direct acceptance journeys

- Ordinary setup through the actual blank-workspace form, common bank details, a customer/line and actual downloaded searchable A4 invoice, without opening national agreement controls.
- FI profile/domestic reference, optional bank/virtual codes and actual exported PDF.
- EE profile/domestic reference with saved values in actual exported PDF.
- Sweden, bankgiro, OCR agreement and preserved eligibility; the retained comprehensive Swedish suites additionally cover modes 1–4 and explicit OCR1 confirmation.
- OTHER/international profile with ISO RF and its actual exported PDF.
- Existing synthetic issued reference-bearing invoice, partial payment, reversed payment, credit allocation, recurring links and per-document languages: changing defaults/save/reload retains issued records and financial histories.
- Actual v2 export, verification and restore into a new workspace: company/payment settings, documents and financial/recurring relationships retained, with only required workspace-ID remapping.
- EN↔FI, ET↔SV, FI→SV→FI, ET→EN→ET and DE↔EN while payment controls are expanded: unsaved bank/agreement values, document language and issued records preserved.
- Three tiers ×six languages ×seven routes ×eight widths, plus focused dark/light Settings and keyboard/name checks. The complete global matrix retains its prior states and adds one meaningful unsaved Swedish setup state.

## Explicit existing-model observation

The original Settings save collector omits `receiptPaymentInfo` from its rendered visibility fields. Existing initialization materializes its default `true` on reload and increments the storage revision. The focused test asserts that precise existing normalization and exact equality for every other saved field. This batch does not change receipt defaults, schemas or storage algorithms. Editable drafts continue to receive company/appearance updates according to the pre-existing Settings contract; issued documents and references remain frozen.

Physical iPhone/Safari/Android, native screen-reader users and bank-app/printed-code acceptance remain independently pending. Browser viewport/touch emulation is not physical-device certification.
