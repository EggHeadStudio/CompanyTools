# D.1.4.1 — Actual capability and demo-tier matrix

19 December 2026. **Implemented local demo behavior, not paid entitlements.** Model/runtime guards are the source of truth. No capability, price, quota or financial behavior was changed.

[Machine contract, exact guards and corrected discrepancies](evidence/d1_4_1/capability-inventory.json). The focused browser suite compares actual Landing/Billing feature lists, real demo selection and rendered customization controls in every tier. Existing financial suites exercise the common workflows.

| Implemented capability | Simple | Advanced | Entrepreneur | Guard / qualification |
|---|---|---|---|---|
| invoice | Yes | Yes | Yes | Existing document lifecycle/validation still applies. |
| quote | Yes | Yes | Yes | Existing document lifecycle/validation still applies. |
| receipt | Yes | Yes | Yes | Existing document lifecycle/validation still applies. |
| credit | Yes | Yes | Yes | Existing document lifecycle/validation still applies. |
| payslip | No | No | Yes | Manual statement template; no statutory payroll engine. |
| lineDiscounts | Yes | Yes | Yes | Common implemented behavior; existing validation and lifecycle guards apply. |
| invoiceDiscounts | Yes | Yes | Yes | Common implemented behavior; existing validation and lifecycle guards apply. |
| additionalFees | Yes | Yes | Yes | Common implemented behavior; existing validation and lifecycle guards apply. |
| vatTax | Yes | Yes | Yes | Common implemented behavior; existing validation and lifecycle guards apply. |
| paymentReferences | Yes | Yes | Yes | Conditional on actual profile/account/currency/reference/agreement; never universal bank acceptance. |
| nationalBanking | Yes | Yes | Yes | Conditional on actual profile/account/currency/reference/agreement; never universal bank acceptance. |
| paymentTracking | Yes | Yes | Yes | Local records, no bank synchronization. |
| paymentReminders | Yes | Yes | Yes | Common implemented behavior; existing validation and lifecycle guards apply. |
| recurringTemplates | Yes | Yes | Yes | Manual generation of drafts, no automatic sending. |
| customers | Yes | Yes | Yes | Common implemented behavior; existing validation and lifecycle guards apply. |
| productsAndServices | Yes | Yes | Yes | Common implemented behavior; existing validation and lifecycle guards apply. |
| pdfExport | Yes | Yes | Yes | Common implemented behavior; existing validation and lifecycle guards apply. |
| ocrContactRecognition | Yes | Yes | Yes | Common implemented behavior; existing validation and lifecycle guards apply. |
| encryptedBackups | Yes | Yes | Yes | Encrypted exported v1/v2 files; no cloud archive. |
| localStorage | Yes | Yes | Yes | Common implemented behavior; existing validation and lifecycle guards apply. |
| countryDocumentLayouts | Yes | Yes | Yes | Common implemented behavior; existing validation and lifecycle guards apply. |
| logoCustomization | No | Yes | Yes | Existing capability unchanged. |
| documentAccent | No | Yes | Yes | Existing capability unchanged. |
| logoSizePlacement | No | No | Yes | Existing capability unchanged. |
| documentStylePresets | No | No | Yes | Existing capability unchanged. |
| signatureMark | No | No | Yes | Visual mark; suppressed for payroll statements. |
| workspaceAccent | No | No | Yes | Existing capability unchanged. |

## Corrected claims

| Previous visible claim/location | Actual guard / rendered behavior | Final explanation / verification |
|---|---|---|
| Quotes and credit notes under Advanced | Simple already supports both kinds | Common Simple capabilities, inherited by other tiers; actual cards and model asserted |
| Line and invoice discounts under Advanced | No Simple restriction in editor/model | Common Simple capabilities; unchanged amount/tax tests |
| Camera contact import under Advanced | Scan route/engine has no tier gate | Common capability, still subject to browser/device support |
| Document layout previews under Entrepreneur | Live A4 preview exists in every tier | Replaced by the actual Entrepreneur Classic / Modern / Compact style choices; previews not advertised as exclusive |
| Unlimited invoices and receipts | No purchased quota is enforced, but browser/backup safety limits exist | List Invoice and Receipt without promising unlimited storage |

Advanced now differentiates the actual custom company logo and document colors. Entrepreneur adds manual payroll statements, logo size/placement, the three style presets, workspace styling and a visual signature area. The public Landing and Billing cards share one small presentation definition; demo-entry cards use those same distinguishing features. A preview is not a purchasable subscription.

The declared profile-count metadata (1 /2 /10) is **not a secured subscription quota** and is not promoted as a purchased limit. Simple still supports valid references/codes, manual payments/reminders and manually generated recurring drafts; these were not restricted to fit marketing copy. National instructions remain conditional on their original eligibility rules.

All tiers keep owned-data access, encrypted exports, verification, restore and local storage. Manual payroll is not statutory payroll processing, local payment history is not bank synchronization, and backup files are not cloud storage. No account portal, authentication, checkout, renewals, paid trial, collection or server entitlement is implemented.

## Evidence and limits

- New independent contract assertions: `tests/d1_4_1_product_clarity.test.mjs`.
- Actual rendered availability and shared claims: `tests/browser_d1_4_1_product_ux.py`.
- Existing document/financial/banking/branding regression suites remain required.
- Final fresh execution totals and source fingerprints: [release report](RELEASE_CLOSURE_D_1_4_1_REPORT.md).
- Future commercial packaging, seller identity, approved pricing and server authorization remain owner/provider/security/legal decisions. **Commercial readiness remains BLOCKED.**
