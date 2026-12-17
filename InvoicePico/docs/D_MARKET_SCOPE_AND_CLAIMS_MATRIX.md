# Market scope and claims matrix

**17 December 2026. Initial sales countries, seller countries and buyer countries: PENDING_OWNER_DECISION. All commercial launch authorization: BLOCKED.** The developer's location is not evidence of seller establishment. The five existing visual presets do not establish statutory compliance.

## Engineering capabilities versus approval

| Proposed / existing technical context | UI / document language | Currency handling evidence | References / PDF presentation | Fiscal/e-invoice obligation assessment | Official integration / independent review / launch |
|---|---|---|---|---|---|
| Finland (technical preset, not approved market) | fi and other independent document languages | EUR in existing math/payment/PDF fixtures | Finnish domestic reference; numeric RF; Finnish barcode v4/v5 + virtual barcode; EPC EUR QR subject to input rules; FI visual PDF | PENDING: assess actual seller/buyer/use case, invoicing, retention, structured e-invoicing and sector rules | None / PENDING_EXTERNAL_REVIEW / BLOCKED |
| Estonia (technical preset) | et | EUR fixtures | Estonian 7-3-1 reference, RF/EPC where compatible; EE visual PDF | PENDING country-specific assessment; no authority submission/clearance | None / PENDING_EXTERNAL_REVIEW / BLOCKED |
| Sweden (technical preset) | sv | SEK supported by current model/reference tests; no new tax acceptance | Agreement-aware Bankgirot OCR 1–4, Bankgiro field; SE visual PDF; no bank ownership verification | PENDING actual Bankgiro agreement, tax/records/e-invoice assessment | None / PENDING_EXTERNAL_REVIEW / BLOCKED |
| Germany (technical preset) | de | EUR existing general arithmetic fixtures | DE visual PDF, generic RF/EPC constraints | PENDING B2B/B2C, structured invoice and transition/applicability assessment; PDF layout alone is insufficient | None / PENDING_EXTERNAL_REVIEW / BLOCKED |
| Netherlands (technical preset) | nl | EUR existing general arithmetic fixtures | NL visual PDF, generic RF/EPC constraints | PENDING fiscal/e-invoice/retention assessment | None / PENDING_EXTERNAL_REVIEW / BLOCKED |
| Other EU/EEA | Some of the 23 languages; no country inference | Only existing allowlist/model behavior; not tax/settlement acceptance | Standard PDF; selected compatible payment references, not every national scheme | PENDING country-by-country; no blanket EU authorization | None / PENDING_EXTERNAL_REVIEW / BLOCKED |
| UK, US, Canada, Australia, New Zealand (historical exploration only) | en; additional translations may exist | GBP/USD/CAD/AUD/NZD in current formatter/model allowlist; not independent country tax acceptance | Standard PDF; no national certified tax/payroll/fiscal adapter | PENDING explicit owner market choice and specialist scope | None / PENDING_EXTERNAL_REVIEW / BLOCKED |
| Any other country / unlisted use | Translation does not confer support | No newly enabled currencies | No new scheme/layout/authority integration in D.1 | Unsupported for commercial claims until explicit scoped review | None / NOT REVIEWED / BLOCKED |

This matrix inventories implemented mechanisms and review questions. It is not a statement of current national law. Counsel/tax specialists must use current authoritative national sources for the actual transaction/customer category before approving a market; no tax/legal approval was researched or fabricated in D.1. Existing detailed questions remain in [country requirements](COUNTRY_INVOICE_REQUIREMENTS_MATRIX.md), [legal gaps](LEGAL_GAP_ANALYSIS.md) and [consumer rights](CONSUMER_RIGHTS_AND_WITHDRAWAL.md).

UI and document languages remain independent: en, fi, et, sv, nb, da, de, es, tr, fr, it, nl, pl, pt-PT, pt-BR, uk, cs, sk, hu, ro, el, lt, lv. Availability means catalog/runtime support, not native-speaker, contractual-language or market approval. Current source inventory is 1,166 interface keys per locale; document dictionaries have their existing separate label inventory.

Existing currency allowlist: EUR, GBP, USD, CAD, AUD, NZD, CHF, SEK, NOK, DKK, PLN, JPY, INR, SGD, AED, ZAR. D.1 neither adds currencies nor changes rounding. Formatter support, exact minor-unit validation (including rejection of nonrepresentable JPY amounts), invoice arithmetic fixtures and bank settlement/tax acceptance are different evidence. No universal legal/tax correctness is inferred from Intl formatting.

## Public-claims review of current source

| Surface | Verified wording / behavior | D.1 disposition |
|---|---|---|
| Landing and plan cards | Demo preview / not for sale; factual local documents, PDFs, backups; no sale prices | Retain premium presentation; no new UI copy |
| Sign-in | Local test workspaces, not secured accounts; no card/password or purchase | Retain; no registration activation |
| In-app billing | No trial, payment, renewal or subscription; local demo tier switching; checkout button disabled | Retain; derive inactive adapter from central state |
| Local legal review | Editable local demonstration, not contract or privacy consent | Retain; never promote local acknowledgement to evidence |
| Documents/settings/help | No certified tax/statutory payroll/e-invoice/authority workflow; review local requirements | Retain truthful scope; manual payroll is not certified calculation. Replace the help answer's overbroad “no third-party scripts” wording with the existing translated IndexedDB/backup explanation: libraries are bundled locally, not absent |
| Payment/reminder tools | User-recorded payment, manual send declaration; no automatic delivery or bank reconciliation | Preserve and test; not verified settlement |
| Backups/storage/privacy | Local records can be lost; encrypted file transfer is not cloud sync; no remote recovery of lost password | Preserve; no permanent storage promise |
| Legal/contact/support | English canonical implementation drafts; seller/contacts pending | No canonical contract rewrite or fabricated contacts |

Existing notices already distinguish demo from commercial operation. One help answer overstated the absence of third-party scripts despite locally vendored PDF/OCR code; it now reuses the already translated, accurate IndexedDB/backup answer from the landing FAQ. All 1,166 source keys remain; no new translation is needed. Historical documentation had stale raster-PDF/backup/dependency descriptions; current-source corrections are recorded separately. No new routes, prices, badges or translation keys were introduced.

## Approval record required per launch market

Record country/customer category, seller/buyer scope, permitted currencies, document types, mandatory fields/numbering/rounding/retention, fiscal/structured-e-invoice obligations, official integration evidence or explicit unsupported use, applicable contract/privacy/accessibility language, reviewer/date/expiry, residual exclusions and owner authorization. An unreviewed country must never become approved because its layout or language was selected. Current approved-country arrays remain empty.
