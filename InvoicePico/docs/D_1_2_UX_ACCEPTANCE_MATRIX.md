# D.1.2 — UX acceptance matrix

> **Later owner clarification — 0.9.42:** the manual selector now contains only Draft/Sent/Cancelled, with calculated financial status in a separate badge. This supersedes the disabled Paid/Overdue option requirement below. The full acceptance figures below describe the historical 0.9.41 checkpoint. See [current clarification and targeted acceptance](INVOICE_LIFECYCLE_SELECTOR_CLARIFICATION.md).

18 December 2026. Final-source engineering acceptance. PASS is scoped to the executable evidence; it does not mean commercial release or physical-device certification.

| Area | Status | Evidence / practical scope |
|---|---|---|
| Baseline and hotfix preservation | PASS | Fresh baseline 202 app / 19 Core tests and both six-context browser suites; immutable before-workflow archive. |
| First invoice and contextual issuer | PASS | Direct draft; existing seller fields/validation in a contextual dialog; draft retained. |
| Customer creation inside editor | PASS | Existing customer model and validation; save selects customer; language changes preserve fields; cancellation/error behavior retained. |
| Initial catalog row | PASS | Exact original state plus edit provenance; zero edits, appends, reload and restored-workspace separation tested. |
| Dashboard hierarchy | PASS | One desktop global primary Create; redundant invoice/scan copies removed; financial cards, attention and recent documents retained. |
| Documents and financial status | PASS | Identity/customer/due/status/amount/actions retained; named document action groups; green Paid, filters and dashboard share the resolver. |
| Editor essentials and optional sections | PASS | Customer/lines/totals/status/save/PDF stay available; payment, appearance, regulatory and adjustments use native disclosures. |
| Save / Print / PDF / issue | PASS | Completed IndexedDB writes; retained print-popup regression; consistent Download PDF shortcuts; explicit issue remains separate. |
| Settings and shared language preference | PASS | One form, five disclosures plus Data & Storage; one Save; both UI selectors share one preference and do not dirty company fields. |
| Swedish agreement retention | PASS | Closed controls remain in the same form; FI profile does not reset OCR mode or fixed lengths. |
| Storage and Backups ownership | PASS | Settings owns diagnostics; Backups owns encrypted file workflows; links both ways; failed-save/reload-first-click regressions retained. |
| Mobile More and navigation | PASS | All real destinations reached with visible controls at 390px; native focus restoration and unchanged deep links. |
| Preview touch targets and A4 | PASS | 44×44 controls; existing fit/min/max3×/pan/pages; full A4 fit at eight widths and after desktop-to-mobile resize in editor and Settings; actual viewport ResizeObserver; no PDF geometry changes. |
| D11-019 PDF bank separator | PASS | Original renderer reproduces question marks; exact one-expression middle-dot correction; IBAN/BIC, Unicode and A4 verified. |
| 23-language technical coverage | PASS | 55 states ×23×8 = 10,120; 54,096 exact option checks; all text/attribute/layout gates retained. |
| Three tiers and financial integrity | PASS | Simple/Advanced/Entrepreneur; 78 financial status cases across six tier/device contexts; original issued snapshots retained. |
| Banking codes and document lifecycles | PASS | Existing reference/Finnish barcode/EPC/searchable PDF/pagination/quote/payment/credit/reminder/recurring browser suites pass. |
| Storage failures and encrypted backups | PASS | Existing C.1–C.4 failures, races, conflicts, verification, atomic restore and v1/v2 compatibility pass. |
| CompanyToolsCore | PASS | 19 unit tests, syntax/public API checks and independent browser consumer/harness; no Core API changes. |
| Offline and PWA update | PASS | Development and /CompanyTools/InvoicePico/ artifact paths; real SW update, retained IndexedDB, offline PDF and backup/recovery. |
| Responsive and accessibility | PASS | 320/375/390/430/768/1024/1440/1920; long labels, native disclosures, keyboard/modal focus, landscape, touch and scoped 200% text enlargement. |
| Final regression suites | PASS | 209 application tests, 19 Core tests, both syntax gates, 50 browser suites and final whitespace/Python checks. |
| Screenshots reviewed | PASS | 17 final artifacts visually inspected; before captures retained separately. |
| Performance evidence | PASS | Three native measured runs plus before/after workflow events; no unsupported speedup claim. |
| Static demo artifact | PASS | 98 files; sibling Core included; docs/tests/evidence excluded; no nonlocal runtime imports. |
| Commercial activation | BLOCKED | Expected commercial preflight exit 2; no provider/auth/checkout activation or launch approval. |
| Physical iOS/Android, native screen readers and OS dialogs | NOT TESTED | Chromium/Edge headless and touch/CDP emulation do not certify hardware, browser chrome, native keyboards, printing or installation. |
| Native/specialist semantic localization acceptance | NOT TESTED | D.1.3 handoff; canonical legal contract bodies remain unchanged. |
| Git commit / push / publication | PASS | None performed; HEAD remains 465a9f9. |

Proof: [independent final attestation](evidence/d1_2/final/acceptance.json), [50-suite ledger](evidence/d1_2/final/regression-results.json), [complete matrix](evidence/d1_2/final/matrix/acceptance.json), [source fingerprints](evidence/d1_2/final/final-source.json), [protected files](evidence/d1_2/final/protected-source.json), [reviewed images](evidence/d1_2/final/visual-review.json).

## Required owner checklist

PASS uses the scoped evidence and limitations above. Accessibility means the executed keyboard/focus/contrast/text/touch checks, not certification. Existing PDF/banking output excludes the explicitly permitted separator correction. The final row verifies that the commercial gate correctly remains BLOCKED/2.

| Area | Result |
|---|---|
| Baseline and focused status fix verified | PASS |
| Real browser UX evaluated | PASS |
| First invoice simplified | PASS |
| New customer creation in editor | PASS |
| Manual invoice rows | PASS |
| Placeholder replacement | PASS |
| Edited rows preserved | PASS |
| Returning-user flow | PASS |
| Dashboard simplified | PASS |
| Documents list simplified | PASS |
| Paid dropdown option preserved | PASS |
| Overdue dropdown option preserved | PASS |
| GREEN Paid badge in Documents | PASS |
| Overdue badge in Documents | PASS |
| Editor/Payment Tracking/Documents consistency | PASS |
| Dashboard/chart/filter financial consistency | PASS |
| Payment reversal updates all views | PASS |
| Credit-only settlement correctly distinguished | PASS |
| Outstanding amount prefill | PASS |
| Editable partial payment amount | PASS |
| Correct invoice and bank reference distinction | PASS |
| No duplicate payment events | PASS |
| Invoice editor progressive disclosure | PASS |
| Payment details logically grouped | PASS |
| Workspace defaults preserved | PASS |
| Document overrides preserved | PASS |
| Settings reorganized | PASS |
| Backup/Storage responsibilities clarified | PASS |
| Redundant CTAs addressed | PASS |
| Correct Save/Print/PDF/Issue behavior | PASS |
| Mobile More navigation | PASS |
| Preview touch targets | PASS |
| PDF payment separator | PASS |
| Existing PDF/banking output unchanged | PASS |
| Accessibility | PASS |
| Three existing tiers | PASS |
| All 23 locales technically complete | PASS |
| Lithuanian/Latvian helper corrected | PASS |
| All eight responsive widths | PASS |
| No confirmed P0/P1 defects | PASS |
| New focused tests | PASS |
| Full relevant existing regressions | PASS |
| IndexedDB integrity | PASS |
| Encrypted v1/v2 compatibility | PASS |
| CompanyToolsCore compatibility | PASS |
| Offline/PWA | PASS |
| Static deployment artifact | PASS |
| Visual before/after evidence | PASS |
| Commercial release remains safely blocked | PASS |
