# D.1.3 — Contextual localization quality handoff

17-18 December 2026. D.1.1 provides an **engineering pilot for English, Finnish, Estonian and Swedish**, plus technical checks across 23 locales. It is not native-speaker approval, professional legal translation or banking certification.

## Proven rendering defect

The reported extra uppercase character was **REPRODUCED**. Examples in the baseline native application: Finnish `EVie salattu varmuuskopio`, `Esalattu .ipbackup-tiedosto`, `Ariippumaton…`; Swedish `EKrypterad .ipbackup-fil`; Estonian `Eeksportige…`. See [baseline rendered text](evidence/d1_1/pilot-rendered-text.json), [baseline catalog](evidence/d1_1/baseline-catalogs.json), [before image](evidence/d1_1/before-app-backups-390.png), and [source/lookup/DOM result](evidence/d1_1/exact-rendering.json).

The malformed prefixes already existed in the **A.3.2 catalog values** and were returned by `t()`. The DOM displayed them faithfully. No evidence showed CSS pseudo-content, text-transform, icon initials, cache accumulation, entities or DOM replacement adding a character. Historical translation-generation tooling was not available to establish how those stored values were originally created. D.1.1 replaces named catalog entries explicitly; it adds no runtime prefix stripping and no general alphabet filter. English, proper names, standard identifiers, user content and canonical contract bodies are preserved.

`browser_d1_1_i18n_rendering.py` compares actual text nodes, accessible attributes and native options with the source lookup through repeated switches at 390/1440px. Unit expectations independently pin the repaired values. The global matrix additionally covers financial dialogs previously absent from its route inventory.

## Pilot corrections and remaining review

The expanded matrix also reproduced a separate **runtime binding** problem: dialogs opened in a non-English language retained labels assembled together with punctuation/data when the interface changed. D.1.1 uses explicit existing source-key spans for 27 financial/recurring label fragments and identifies specific user-owned descriptions/customer/template names separately. Future dialogs must keep translated labels, punctuation, numeric values and user content as distinct nodes. Test opening in Latvian, switching through all locales, and preserving unsaved fields and persisted records. Do not repair this with prefix trimming, substring replacement or an English-detection exclusion.

Native file/date-picker system labels follow the browser/OS language and are separate from application-owned labels. The application labels and option text are checked; a headless English browser's native file button is not a failed Finnish catalog entry or a physical-device certification.

The complete source/current/proposed/context record is [translation-changes.json](evidence/d1_1/translation-changes.json). “After” is the implemented proposal. Review confidence is high for the clear prefix, wrong-word and duplicated-word corrections below; professional review remains required for financial/legal nuance.

| Context/source | Baseline example | Engineering correction / rationale |
|---|---|---|
| Swedish New quote | Nytt citat | Ny offert; commercial quotation, not a quotation from text |
| Finnish Employee / staff ID | Työntekijä/henkilötunnus | Työntekijän tunnus; do not solicit a national personal identity number for a staff identifier |
| Finnish company name | Yrityksen / yrityksen nimi | Yrityksen nimi; duplicated noun |
| Swedish company name | Företags-/företagsnamn | Företagsnamn; duplicated noun |
| Image-resize help, FI/ET/SV | Described resizing the device | Describes resizing the image locally; same size limit |
| Swedish paid-invoice chart | Betala fakturor | Betalda fakturor; chart is historical, not a payment instruction |
| Finnish contact/catalog counts | Ungrammatical counted plural | Count-label formulation with `{count}` retained |
| Swedish settings/preview labels | English Document/Custom/Workspace/Interface Language fragments | Contextual Swedish labels; document/interface preference independence retained |
| FI/ET/SV plan inclusions | Translated “Simple” as ordinary adjective | References the actual existing localized plan name |
| Date/currency locale options | Eenglish / German / French fragments | Explicit language names with unchanged option values |
| Backup password/storage requests | Backup/password and protected/persistent terminology mixed | Clarifies backup password and persistent browser storage; no security guarantee added |
| English pilot | Reviewed rendered public entry, nav, editors, financial history, settings, backups and help | Source terminology retained; “issue”, “sent”, “save”, “print” and “preview” need a product-wide terminology decision in D.1.2/D.1.3 |

### Working pilot glossary

| Concept | English | Finnish | Estonian | Swedish |
|---|---|---|---|---|
| Commercial request/offer | Quote | Tarjous | Pakkumine | Offert |
| Invoice | Invoice | Lasku | Arve | Faktura |
| Credit document | Credit note | Hyvityslasku | Kreeditarve | Kreditnota |
| Manual payment record | Payment recorded | Kirjattu maksu | Registreeritud makse | Registrerad betalning |
| Open receivable | Outstanding balance | Avoin saldo | Tasumata jääk | Utestående saldo |
| Recurrence | Recurring invoice template | Toistuvan laskun pohja | Korduva arve mall | Mall för återkommande faktura |
| Staff identifier | Employee ID | Työntekijän tunnus | Töötaja tunnus | Anställningsnummer |
| Encrypted recovery file | Encrypted backup | Salattu varmuuskopio | Krüptitud varukoopia | Krypterad säkerhetskopia |
| UI preference | Interface language | Käyttöliittymän kieli | Liidese keel | Gränssnittsspråk |
| Document preference | Document language | Asiakirjan kieli | Dokumendi keel | Dokumentspråk |

This is a review guide, not an instruction to mass-replace all occurrences. Existing issued documents, user descriptions, addresses, contractual text and stored reference values must not be rewritten.

[Per-language working glossaries](evidence/d1_1/localization-working-glossaries.json) provide the current catalog terms for all 23 locales and an explicit review status for each. The 19 additional glossaries are starting material, not approved native translations. Review regional credit-document terminology (for example Swedish Kreditnota/Kreditfaktura), statutory payroll and issue/sent terminology with qualified reviewers before making commercial claims.

## Review the other 19 languages in contextual groups

**Concrete D11-012 priority:** the existing payment-help key `Use the invoice currency` has swapped Lithuanian/Latvian wording: `lv` currently returns `Naudokite sąskaitos valiutą`, while `lt` returns `Izmantojiet rēķina valūtu`. This was confirmed with the final shipped lookup, not inferred from a missing-key test. Correct these contextual entries and inspect adjacent B.4.2 locale values in D.1.3. It is an open P2 wording defect in a secondary currency-help line; the currency value and payment arithmetic are unaffected. A complete technical catalog cannot detect this kind of cross-language semantic error. Neither language has native approval in D.1.1.

1. Norwegian Bokmål, Danish, German, Dutch.
2. French, Spanish, Italian, European Portuguese, Brazilian Portuguese.
3. Polish, Czech, Slovak, Hungarian, Romanian.
4. Ukrainian, Greek, Turkish, Lithuanian, Latvian.

For **each language** create a separate glossary using the concepts above and record native reviewer, qualification, date, exact source/build, accepted/rejected wording and unresolved terms. The 19 unreviewed glossaries are **NOT APPROVED**; D.1.1's targeted malformed-value repairs are not a contextual review of those complete catalogs. Do not infer native quality from 1,167 nonempty entries or passing browser checks. D.1.1 adds one complete parameterized tier-requirement message to the 1,166-key baseline and reuses an existing key for the previously English-only native OCR confirmation.

## Required review workflow

- Review rendered landing, pricing, sign-in, all navigation, empty/populated lists, five editors where available, customer/catalog, payments, credits, reminders, recurring, settings, OCR review, storage failures, file verification/restore, billing, help, legal interface and all dynamic confirmations/errors.
- Record source key, current translation, proposed translation, screenshot/state, intended action, placeholder/plural rules, confidence and reviewer status. Use screenshots plus actual operation, including cancellation/error branches.
- Resolve source ambiguities before translating: issue is not automatic email; recorded payment is not verified settlement; template is not an issued invoice; country layout is not tax clearance; protected storage is not a backup; local demo tier is not a paid entitlement.
- Have qualified reviewers examine VAT, credit allocation/reversal, payroll, bank references, consumer/withdrawal and legal-source wording. Preserve the authoritative English legal clauses unless separately authorized and professionally reviewed.
- Keep interpolation, Unicode, diacritics, currencies and regional Portuguese distinct. Avoid count grammar that only works for 2; retain the current parameter contract and add plural categories where actual copy requires them.
- Run all unit/key/placeholder tests, exact real-DOM switching checks, independent UI/document-language PDFs, 23-language/eight-width matrix, long labels, native options, accessible names and unsaved draft/modal preservation. Do not make a gate pass by discarding genuine source candidates.

## Protected boundaries

No financial arithmetic, payment-reference/barcode/QR encoders, document-language snapshots, currency or customer data may change in a linguistic batch. Never translate user data to make a matrix look clean. Preserve legal contract bodies and stable technical IDs. Native approval, physical-device review and full assistive-technology testing remain separate recorded acceptance steps.
