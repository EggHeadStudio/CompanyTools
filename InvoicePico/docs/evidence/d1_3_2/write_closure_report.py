"""Write closure only after independent final attestation is PASS."""
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent;DOCS=HERE.parents[1]
a=json.loads((HERE/'final/acceptance.json').read_text(encoding='utf-8'));assert a['result']=='PASS'
b=json.loads((HERE/'baseline/facts.json').read_text(encoding='utf-8'));sources=json.loads((HERE/'baseline/source.json').read_text(encoding='utf-8'))
text=f'''# Release Closure D.1.3.2 — Estonian and Swedish linguistic QA

18 December 2026. **Scoped AI-assisted engineering acceptance COMPLETE; commercial activation remains BLOCKED.** Independent native-speaker, accounting, payroll, legal, privacy/security and banking approval is not claimed. Physical devices were not tested.

## 1. Actual baseline and final source

- Baseline/current Git HEAD: `{b['head']}`. No commit, push or deployment was performed.
- Initial tracked working tree was clean. The baseline status snapshot contains only this task's newly created evidence directory; no owner changes were discarded.
- Actual baseline shell **0.9.43**, final shell/cache **0.9.44**; CompanyToolsCore remains **1.0.0**. The pre-existing npm package version is unchanged; app-config/sw carry the shell release.
- Actual merged catalog: **1,175 stable sources ×23 locales** before and after this batch. **Zero new sources, zero added translations.**
- Fresh baseline **215 application /19 Core tests** and both syntax gates passed; these are distinct from final-source results below.
- [{len(sources)} baseline source hashes](evidence/d1_3_2/baseline/source.json), [baseline facts](evidence/d1_3_2/baseline/facts.json), [baseline test logs](evidence/d1_3_2/baseline/unit-static.json), [final source fingerprint](evidence/d1_3_2/final/final-source.json), [independent acceptance](evidence/d1_3_2/final/acceptance.json).

## 2. Complete linguistic implementation

| Locale | Entries explicitly reviewed | Corrected existing values | Reviewed unchanged | New sources | Sensitive entries independently pending |
|---|---:|---:|---:|---:|---:|
| Estonian `et` | 1,175 | **429** | 746 | 0 | 686 |
| Swedish `sv` | 1,175 | **432** | 743 | 0 | 686 |
| Total | **2,350** | **861** | **1,489** | **0** | **1,372** |

All actual values were directly read in twelve manageable groups. Explicit contextual decisions preceded implementation. Each group passed key/value/placeholder and unchanged-other-language checks. Scripts only persisted those decisions and enumerated evidence; they did not automatically approve catalog entries. Rendered review found additional Estonian address consistency corrections, which were incorporated before the full final-source run.

The new static `src/i18n-d1-3-2.js` merges normally after the previous reviewed packs and before reverse-alias construction. Stable keys, interpolation placeholders and existing runtime behavior are preserved. No second translation engine, repair regex or new dependency was introduced.

- [Complete initial inventory](evidence/d1_3_2/baseline-inventory.json).
- [Complete explicit decisions](evidence/d1_3_2/translation-review.json), including original/final values, baseline/current revisions, contexts, reasons, confidence, review groups and specialist limitations.
- [Every correction and reason](D_1_3_2_ET_SV_TRANSLATION_CHANGELOG.md); [machine-readable changes](evidence/d1_3_2/translation-changes.json).
- [Working terminology, EN/FI references and primary sources](D_1_3_2_ET_SV_TERMINOLOGY_GLOSSARY.md).
- [Independently pending specialist register](D_1_3_2_SPECIALIST_REVIEW_REGISTER.md).

### Representative corrections

| Meaning | Original issue | Implemented decision |
|---|---|---|
| Credit note | Inconsistent Swedish Kreditnota | **Kreditfaktura**, consistently used for the existing correcting document |
| Discount | Swedish `skiva` meant disc/slice | **Rabatt** |
| Consumer rights | ET Väljavõtmine / SV Uttag described taking money out | **Taganemisõigus / Ångerrätt**, with subscription termination distinguished |
| Local-first storage | Literal primary/first storage constructions | **Andmed salvestatakse vaikimisi seadmesse / Data lagras lokalt som standard** |
| Original invoice reference | Could be confused with payment reference | **Algse arve number / Ursprungsfakturans nummer** |
| Payment reversal | Could imply a bank refund | **Tühista maksekirje / Återför betalningspost** for the local ledger entry |
| Cash chart | Legacy Revenue wording could imply accounting revenue | **Registreeritud maksete ülevaade / Översikt över registrerade betalningar** |
| Legal navigation | Swedish Lagligt implied lawfulness | **Juridisk information** |
| Demo examples | Company name Lumen Works and quote type were translated incorrectly | Preserve **Lumen Works** and use **Offert** |
| Camera OCR | Obsolete TextDetector-only restriction and literal phrasing | Describe actual bundled local text recognition, distinct from Bankgirot OCR |

Estonian uses informal singular actions and Seaded consistently. Swedish uses standard Sweden Swedish compounds, sentence case and direct actions. Saved numeric/date formatting and native browser date-picker chrome remain independent from UI language. Brands, user-entered names/descriptions, saved free-text terms and authoritative legal bodies are preserved.

## 3. Banking and financial meaning

The review distinguishes Finnish domestic, Estonian domestic, ISO 11649 RF, Swedish Bankgirot OCR 1–4 and unstructured references. Estonian viitenumber/kontrolljärk follows the cited Banking Association terminology. Swedish Bankgirot descriptions use **mjuk/hård kontroll, checksiffra, längdsiffra, variabel/fast längd**, and refer to an existing bank agreement rather than claiming the app establishes one.

Actual ET/SV browser controls were exercised for FI/EE/OTHER reference choices, SE+SEK+Bankgiro eligibility, all four OCR agreement modes, invalid checksum warnings, valid generation, language changes, reload, searchable bank PDF exports and encrypted v2 restoration. Generated values, document languages, settings and all documents survived restoration. The existing full Bankgirot suite additionally preserves OCR 1 explicit-confirmation behavior and invalid/length/collision handling.

Finnish bank barcode v4/v5 and its virtual representation remain Finnish national mechanisms. The existing **EPC/SEPA QR** remains a separate payment instruction with unchanged eligibility. No universal barcode selector was added. Bank/account ownership and national compliance remain unverified.

Manual invoice lifecycle remains Draft/Sent/Cancelled. Calculated Paid stays green; Overdue, partial/credit/mixed states, dashboard and chart calculations are retained. No user can manually assign Paid without the required transaction or assign Overdue. All **28 protected sources are unchanged**, including financial/reference/barcode/QR/OCR/PDF/storage/backup/Core/legal/signature logic. The six previous PDF presentation corrections remain exactly preserved.

## 4. Dynamic language and real browser contexts

New focused UI coverage: **576 tier ×language ×route ×width visits**, covering Simple/Advanced/Entrepreneur, both selected languages, public landing/sign-in, dashboard, documents, customers, settings, backups, billing, help, OCR, mobile More and invoice editor. Additional dynamic checks cover payment, credit creation, payment reversal, recurring-template editor, bank settings and restored records. All eight widths **320,375,390,430,768,1024,1440,1920** are exercised with DOM geometry.

Desktop and touch-emulated switching includes **EN→ET, ET↔SV, FI→SV, ET→EN→ET, SV→FI→SV**. Nine-step sequences retain live invoice edits before Save, document language, route and DOM nodes; unsaved recurring-template edits; payment/credit/reminder/reversal fields; active validation; authenticated backup review and restore review. Saved financial histories, customer information, references and issued snapshots remain unchanged by switching. Native manual selectors contain only allowed lifecycle options. Source-invoice/quote links and parameterized non-EUR chart captions update correctly.

These are real runtime checks of the corrected catalogs and preserved D.1.3.1 bindings. This batch required no app.js binding changes. The focused suites assert independent literal ET/SV wording; they do not derive expected corrections from the active dictionaries.

An actual Swedish tablet document-table action overflow was fixed narrowly by using the existing document-card presentation up to 900px. Other tables retain their previous behavior. The new focused geometry helper uses the established matrix's font-ready/120ms settled-viewport timing and unchanged one-pixel assertions. It does not ignore overflow or hide offending controls.

Evidence: [focused UI](evidence/d1_3_2/final/et-sv/et-sv-linguistic-ui.json), [language switching](evidence/d1_3_2/final/et-sv/et-sv-language-switch.json), [banking contexts](evidence/d1_3_2/final/et-sv/et-sv-banking-contexts.json), [visual inspection record](evidence/d1_3_2/final/visual-review.json).

## 5. PDF acceptance and independent document language

**32 primary new ET/SV PDFs** pass: two languages ×five kinds ×three layouts, plus two reminders. The primary kinds are invoice, quote, receipt, managed credit note linked to a real source invoice, and manual payroll template. Classic, Modern and Compact all retain A4 geometry and searchable Unicode text.

Independent assertions cover exact headings, seller/customer and employer/employee roles, issue/due dates, VAT/tax, subtotal/total amounts, terms headings, bank instructions, payment references, source invoice number, outstanding balance and reminder headings. Text-span bounds remain inside A4; reminder payment headings do not overlap neighboring text. The 30 primary generated documents plus six linked source invoices survive encrypted backup verification with their saved languages and contents.

**Four additional actual editor downloads** verify Finnish UI/Estonian document, Swedish UI/Finnish document, Estonian UI/Swedish document and English UI/Swedish document. Switching and encrypted backup retain the saved document language and issued snapshots. **Two additional bank PDFs** and **two offline PDFs** bring this batch's new evidence to **40 PDFs**. The historical EN/FI suite also regenerates all **32 EN/FI PDFs** against final source.

All primary PDFs are text-extracted, rendered to PNG and checked for Unicode, A4 bounds and financial values. Representative actual screenshots and PDF images were opened and visually inspected; the exact file list/hashes are in the visual record. UI-owned strings are separated from user data and independently saved formatting/document language.

Evidence: [PDF cases and four combinations](evidence/d1_3_2/final/et-sv/et-sv-document-language.json), [PDF/PNG/text files](evidence/d1_3_2/final/et-sv/pdf), [retained EN/FI PDFs](evidence/d1_3_2/final/focused/document-language.json).

## 6. Checkpoints and all-language compatibility

Both selected locales have a complete final checkpoint with **zero pending/new/changed review records**. ET/SV and the prior EN/FI checkpoints reconcile twice stably. Historical EN/FI review/checkpoint/acceptance files are byte-preserved. The other **21 locale values** are unchanged; all **23×1,175 catalogs** remain complete with exact placeholders.

The existing audit CLI remains `--locales=et,sv --checkpoint=<file> --out=<file>`. A demonstrated reusable gap was addressed only in audit detection: confirmed malformed ET/SV prefixes and exact known status expectations now produce review findings. Detection never edits or approves text. The browser coverage gate retains its text/attribute/option/layout assertions. Its existing exact native-identical-pair list adds only Swedish `Status`, the normal native noun, with an independent literal regression and recorded linguistic justification. The old A.3.1 copied-source check receives the same precise correction; every other pair retains its original check. No real untranslated control is suppressed.

Nineteen remaining identical-spelling detector findings are explicitly justified individually: ordinary Swedish terms, country names, proper names, postal Post and technical N/A (mapped to translated Not applicable in the UI). They remain visible in detection; no general English ignore was added. [Finding dispositions](evidence/d1_3_2/reviewed-detector-findings.json), [checkpoint reconciliation](evidence/d1_3_2/checkpoint-reconciliation.json), [final CLI checkpoints](evidence/d1_3_2/final/checkpoint-et.json).

## 7. Complete final-source engineering gates

| Gate | Actual final result |
|---|---|
| InvoicePico npm test | **221/221 PASS**, including six new D.1.3.2 tests |
| InvoicePico npm run check | **PASS** |
| Core npm test | **19/19 PASS** |
| Core npm run check | **PASS** |
| Existing browser suites | **53/53 PASS**, including D.1.1/D.1.2/D.1.3.1 and unified status |
| New ET/SV browser suites | **3/3 PASS** |
| Independent Core developer harness | **PASS**, existing integration suite |
| Financial/reference/barcode/QR/payment/credit/recurring/PDF regressions | **PASS** |
| IndexedDB identity/schema, conflicts/recovery, encrypted backup v1/v2 | **PASS** |
| Current global localization/responsive matrix | **58×23×8 =10,672 PASS** |
| Active validation locale/width checks | **184 PASS** |
| Real old-shell update | **0.9.43→0.9.44 PASS**, interrupted/offline update included |
| Offline ET/SV UI and searchable PDF generation | **PASS**, exact database retained and existing v2 file readable |
| Safe static /CompanyTools/InvoicePico/ artifact | **100 files PASS**, no docs/tests/evidence/private review data |
| Commercial gate | **BLOCKED**, expected exit 2 |
| Demo/artifact gates | **PASS**, exit 0 |
| git diff --check | **PASS** |

The full regression and matrix runs were performed after the final production-source change. Source/test/helper fingerprints reject stale results; targeted reruns are retained in the logs. Expensive global acceptance was not repeated for each dictionary group. A cold-context diagnostic captured **ERR_CONNECTION_REFUSED** for three real JavaScript modules while Python 3.12's default five-connection listen queue served concurrent suites. The task-owned local test server was restarted with a 256-entry queue; application source and test assertions were unchanged. The interrupted suites and the precise Swedish Status test were rerun. [Network diagnostic](evidence/d1_3_2/cold-start-diagnostic.json), [local server configuration](evidence/d1_3_2/server-configuration.json). Preliminary fixture/timing/locator issues were corrected; they were not relabeled as product fixes. [Exact suite results](evidence/d1_3_2/final/regression-results.json), [unit/syntax results](evidence/d1_3_2/final/unit-static-results.json), [matrix](evidence/d1_3_2/final/matrix/acceptance.json), [protected files](evidence/d1_3_2/final/protected-source.json), [release gates](evidence/d1_3_2/final/release-gates.json), [actual update](evidence/d1_3_2/final/update/service-worker-update.json).

## 8. Scope, unresolved work and handoff

**No confirmed unresolved D.1.3.2 P0/P1 or serious misleading selected-language application-owned terminology remains.** This does not close unrelated open product backlog entries or independently pending professional approvals. No physical iPhone/Safari/Android certification is claimed; viewport and touch coverage is Chromium emulation. No live GitHub deployment was changed or remotely certified.

The **1,372 sensitive record flags** and complete native-speaker acceptance remain independently pending. Canonical contract bodies, seller identifiers/contacts, commercial safeguards, integrations, subscription entitlements, authentication and billing state were preserved. No financial, tax, document-numbering, payment, barcode/QR, OCR, signature, pagination, IndexedDB, backup-format or Core algorithm changed.

Next language handoff, only after an owner-supplied scope: the catalog order's next unreviewed pair is **nb, da**. Remaining engineering-review locales are **nb, da, de, es, tr, fr, it, nl, pl, pt-PT, pt-BR, uk, cs, sk, hu, ro, el, lt, lv**. Reuse the current 1,175-key inventory, review process, four completed locale checkpoints, glossary and final evidence. Begin their decisions as pending; never carry ET/SV approval into a different language. No next pair or D.1.4 work has been started.

**No Git commit, push or deployment.**
'''
(DOCS/'RELEASE_CLOSURE_D_1_3_2_REPORT.md').write_text(text,encoding='utf-8')
print('Published final D.1.3.2 report from PASS attestation')
