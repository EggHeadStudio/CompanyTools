"""Write closure documentation only after the independent attestation passes."""
import json,re,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent;DOCS=HERE.parents[1];APP=DOCS.parent;REPO=APP.parent
a=json.loads((HERE/'final/acceptance.json').read_text(encoding='utf-8'));assert a['result']=='PASS'
matrix=json.loads((HERE/'final/matrix/acceptance.json').read_text(encoding='utf-8'))
report=f'''# Release Closure D.1.3.1 — English/Finnish linguistic engineering acceptance

18 December 2026 · **COMPLETE within the engineering scope below. Commercial activation remains BLOCKED.**

This is a complete **AI-assisted contextual review** of English and Finnish, not independent native-speaker, accounting, tax, legal or bank certification. Specialist approval gaps remain explicitly pending. This environment did not expose a selector for the owner's requested GPT-6.2 Sol High model; no model switch or model-specific certification is claimed.

## 1. Actual baseline and final source

Repository `EggHeadStudio/CompanyTools`, application `InvoicePico/`, sibling `CompanyToolsCore/`. Actual baseline commit **`{a['baselineCommit']}`**, shell/cache **0.9.42**, Core **1.0.0**, **1,171 merged keys ×23 locales**. Initial working tree had only the new D.1.3.1 evidence directory untracked; prior work was preserved. Baseline app **209** and Core **19** tests, syntax checks and the unified-status browser baseline passed. [Source snapshot/hashes](evidence/d1_3_1/baseline/source.json), [baseline gates](evidence/d1_3_1/baseline/unit-static.json), [original merged inventory](evidence/d1_3_1/baseline/inventory.json).

Final shell/cache **0.9.43**, unchanged Core **1.0.0**, **1,175 keys per locale**. [Independent final attestation](evidence/d1_3_1/final/acceptance.json) and [final source fingerprint](evidence/d1_3_1/final/final-source.json) identify the actual tested files. The historical 0.9.41 50-suite/10,120-case run is not reused as current acceptance. Interrupted/pre-correction attempts are retained and explicitly superseded.

## 2. Complete semantic review and exact counts

| Locale | Baseline values individually reviewed | Accepted unchanged | Existing values corrected | New values reviewed | Final review decisions |
|---|---:|---:|---:|---:|---:|
| English | 1,171 | 1,059 | 112 | 4 | 1,175 |
| Finnish | 1,171 | 820 | 351 | 4 | 1,175 |
| **Total** | **2,342** | **1,879** | **463** | **8** | **2,350** |

All 21 other locales retain **every original catalog value** (24,591 unchanged value comparisons). Each receives only the four necessary new sources: **84** new values across those locales. Overall there are **92** new source/locale values, alongside the 463 corrected existing EN/FI values. All 23 locales have 1,175 technically complete keys; the other 21 dictionaries have **not** received complete semantic approval in this release.

The [complete review manifest](evidence/d1_3_1/translation-review.json) contains an explicit decision for every key/locale, original/current/proposed value, context and category, placeholders, terminology references, rationale, confidence, provenance and specialist flag. Twelve manageable groups were directly read and reviewed, followed by cross-context amendments and explicit new-message/PDF review. Scripts enumerated and stored evidence; they did not automatically approve language. English and Finnish per-locale checkpoints are retained. Current reconciliation detects no unreviewed new/changed EN/FI entries.

**732 locale records (366 concepts)** retain independent specialist-review flags; this is separate from completed grammatical/engineering decisions. [Dedicated legal/professional wording register](D_1_3_1_LEGAL_WORDING_REGISTER.md), [complete CSV table](evidence/d1_3_1/legal-wording-register.csv).

### Context and ownership method

Review included interface labels, actions, native options, notifications, validation, accessibility attributes, document labels and application-authored demo examples. Actual user names, addresses, descriptions, units, notes, amounts and references remain user-owned. Canonical English legal bodies are excluded from translation and remain unchanged. Source locations and catalog ownership are recorded; a missing exact literal match is not treated as proof that a dynamically used or legacy key is unused. Legacy catalog-only values are semantically reviewed and unit-locked without pretending they are all reachable browser controls.

Confirmed remaining serious or high-confidence EN/FI application-owned translation defects in this reviewed scope: **0**. Independent professional interpretation/approval remains pending as documented; technical completeness alone does not establish linguistic correctness.

## 3. Implemented language and contextual corrections

- **Customer** is the consistent English label for the existing saved `clients` entity. Quote/Tarjous and Credit note/Hyvityslasku retain their business meanings.
- Original invoice reference displays **Original invoice number / Alkuperäisen laskun numero**, because the actual field is the source invoice number, not its bank payment reference.
- Payment reversal is **Reverse recorded payment / Kumoa maksukirjaus**. It corrects the local ledger and does not imply a bank refund.
- Issuing/finalisation uses Finnish **vahvistaminen** in explanatory copy. Owner-specified Sent/Lähetetty remains the manual lifecycle caption; Issued as a date remains Päivätty.
- The chart describes **recorded payments**, including partial receipts by payment date, rather than accounting turnover or invoice face values. Its complete `{{currency}}` message works with non-EUR workspaces without changing calculations.
- Billing uses one complete `{{plan}}` paragraph instead of English sentence fragments. The selected tier name retranslates in place; no trial, purchase, payment, renewal or real subscription becomes available.
- Finnish storage, OCR, payroll, consumer-rights and privacy terminology is corrected: *paikallinen tallennus*, *palkkaerä*, *peruuttaminen ja irtisanominen*, *rekisterinpitäjä / henkilötietojen käsittelijä*. Malformed leading letters and reversed unsupported/cancel meanings are corrected.
- English uses coherent international British conventions; Finnish uses natural cases, compound words and concise actions. Standard identifiers and proper names are preserved. The credit/source-quote action links and credit summary now bind only application-owned labels; linked document numbers and amounts remain specific user-data spans. Settings translates its static demo-tier name, and the read-only recurring source field uses a noun label and an unspecified-value caption. Literal question-mark separators are removed. Demo-entry buttons separate the tier name from the workspace descriptor with a middle dot, avoiding broken Finnish compounds without changing the product names or catalog identities. The only copied-English scanner findings in reviewed FI are the explicitly justified technical N/A identifier and country name Chile.
- Outdated raster-only PDF, TextDetector-only OCR and mandatory separate-payment-page claims are corrected to current capabilities.

[Exact 463 old/new corrections and reasons](D_1_3_1_TRANSLATION_CHANGELOG.md), [working terminology glossary](INVOICEPICO_TERMINOLOGY_GLOSSARY.md), [style guide](LOCALIZATION_STYLE_GUIDE.md).

### Examples

| Original | Implemented | Why |
|---|---|---|
| Paikallinen ensimmäinen varastointi | Paikallinen tallennus | Correct storage concept |
| Nosto & peruutus | Peruuttaminen ja irtisanominen | Consumer withdrawal is not withdrawing money |
| Tuettu InvoicePico-salattu varmuuskopio. | Tätä InvoicePicon salattua varmuuskopiota ei tueta. | Preserve unsupported/rejected meaning |
| Liikevaihdon yhteenveto | Kirjattujen maksujen yhteenveto | Match the existing cash-receipts chart |
| Myyjä / Asiakas on payroll PDF | Työnantaja / Työntekijä | Correct document-party roles |
| Payroll period separated with `?` | Palkkakausi / Pay period with an en dash | Correct label and malformed separator |

## 4. Document/PDF acceptance

**32 new independently asserted PDFs**: EN/FI ×five document types ×Classic/Modern/Compact (30), plus two payment reminders. Actual files, extracted searchable text and rendered page images are retained under [PDF evidence](evidence/d1_3_1/final/focused/pdf/). Checks cover exact titles, critical labels, amounts, A4 bounds, Unicode, payroll roles/date ranges, reminder heading separation, user content and backup language retention. Existing searchable-PDF, international glyph, long-document, bank-code and pagination matrices also pass in the complete browser suite.

Visual inspection found and corrected: a missing reminder binding (`Applied credits` did not exist; reuse existing translated **Applied credit**), overlapping payment/reference headings, and payroll invoice-party labels plus a literal question-mark date separator. There are exactly **six documented PDF presentation expressions**: the reminder label and two 28px heading advances, two payroll party-label bindings, and its pay-period label/en-dash expression. [Exact patch ledger](evidence/d1_3_1/pdf-presentation-replacements.json). A full-file baseline comparison permits only those six expressions. General invoice layout/pagination, financial arithmetic, barcode and QR generation remain unchanged; reminder heading spacing is explicitly changed, not concealed as unchanged geometry.

The new **EMPLOYER** and **Pay period** sources are supplied in all 23 locales; **EMPLOYEE** reuses its existing source. All literal/shared document labels are checked against every supported dictionary. Interface Language, Document Language, formatting locale, currency and jurisdiction remain independent. Finnish UI retains a German draft language; EN/FI PDFs retain their own labels; saved documents, issued snapshots and encrypted backup round trips preserve their content. Country names, terms and descriptions entered by users are not translated automatically.

## 5. Real browser, switching, responsive and tier acceptance

Chromium/Playwright used isolated synthetic workspaces and a repository-root HTTP server. The final global matrix executes **{matrix['states']} states ×23 locales ×8 widths = {matrix['actualCombinations']:,} cases**, with **{matrix['optionTranslationChecks']:,}** option-translation comparisons. Its added credit/invoice source-action states expose the linked-document captions to ordinary translation detection. Its active-payment-validation state is recreated and its message checked for **184** locale/width visits so a toast timeout cannot silently remove coverage. Existing text/attribute/option/layout/overflow detection remains enabled.

Widths: **320,375,390,430,768,1024,1440,1920px**. The new independent EN/FI UI suite executes **576 route/tier/locale/width visits**, plus financial-dialog and recurring-template geometry sweeps. Simple, Advanced and Entrepreneur retain their existing capabilities and unavailable-feature explanations. No production pricing, entitlement or packaging redesign is introduced.

Actual reviewed views include landing/plan sections, demo entry, dashboard/chart, Documents, customer/catalog/OCR interfaces, all editors, payment/credit/reversal/reminder/recurring dialogs, settings, backups/authenticated restore review, mobile More and PDF previews. [Independent UI results](evidence/d1_3_1/final/focused/linguistic-ui.json), [switching results](evidence/d1_3_1/final/focused/language-switch.json), [viewed screenshot register](evidence/d1_3_1/final/visual-review.json).

EN ↔ FI and FI → Swedish → FI preserve routes, existing DOM controls, unsaved values, document language, customer, financial records and modal state. Tests include visible validation, native lifecycle selection, non-EUR chart captions, recorded payments and restore review. No stale dialog labels or malformed prefixes remain in the exercised views.

Three real responsive defects found by the stronger geometry checks were fixed narrowly: credit-note creation at 320px (notice/row intrinsic sizing), long demo captions forcing public plan cards beyond the 768px viewport, and a German source-invoice link overflowing the 320px Edge viewport after its label and identifier were separated correctly. The last fix wraps the source-link label and identifier within their button; a focused 368-case source-link matrix and the complete final matrix verify it. Critical text is wrapped; no content is deleted or made unreadably small. Before/after credit-dialog, source-link diagnostic and PDF evidence is retained. Physical iOS/Android, native browser chrome, hardware keyboards/camera and assistive-technology user testing remain **NOT TESTED**.

## 6. Status and financial/data preservation

Manual lifecycle choices remain exactly **Draft / Sent / Cancelled**, with no disabled Paid/Overdue options. Automatic Paid remains green in Documents, editor and Payment Tracking; Overdue, partial/credit distinctions, dashboard totals and cash-chart results retain the existing resolver. No payment-free manual Paid transition or manual Overdue assignment is possible. There are no duplicate lifecycle badges/subtitles reintroduced by this release.

Final evidence includes 78 unified-status cases across six tier/device contexts, all 23 status locales/eight widths, real partial/full payment/reversal and credit workflows, stale-tab/duplicate-operation guards, filters and chart assertions. Source hashes preserve model, status resolver, payment references, Finnish barcode, EPC QR, DB/schema, v1/v2 backup/crypto, recurring schedules, OCR engine, signature geometry, canonical legal bodies, subscriptions and all Core v1 code. **27 protected files are unchanged**, with the remaining PDF file restricted to the exact six presentation expressions above.

## 7. Exact final engineering results

| Gate | Actual final result |
|---|---|
| InvoicePico `npm test` | **215 PASS**, zero failures/skips |
| InvoicePico `npm run check` | **PASS** |
| CompanyToolsCore unit tests | **19 PASS**, zero failures/skips |
| CompanyToolsCore syntax/public API check | **PASS** |
| Existing browser regression list plus three new suites | **53/53 PASS**, final source/test fingerprints checked |
| Complete current global localization/responsive matrix | **58×23×8 =10,672 PASS** |
| Active validation message checks within that matrix | **184 PASS** |
| New EN/FI PDF cases | **32 PASS** |
| Existing financial/bank/storage/backup/PDF/OCR regressions | **PASS** within the 53-suite run |
| Independent Core developer harness | **PASS** |
| Offline/PWA and real HTTP cache update | **PASS** |
| Safe demo preflight | **PASS**, exit 0 |
| Built static demo artifact | **PASS**, {a['staticArtifactFiles']} files; no docs/tests/evidence included |
| Commercial preflight | **BLOCKED**, expected exit 2 |
| `git diff --check` | **PASS** |

[Unit/static logs](evidence/d1_3_1/final/unit-static-results.json), [53-suite results](evidence/d1_3_1/final/regression-results.json), [global matrix](evidence/d1_3_1/final/matrix/acceptance.json), [release gates](evidence/d1_3_1/final/release-gates.json).

The current-source service-worker test serves a real committed 0.9.42 build before 0.9.43, with fresh HTTP caching and an interrupted offline update. It verifies retained exact IndexedDB content, readable existing v2 backups, new cache activation/old cache removal, Core offline and corrected/new EN/FI strings offline. v1 compatibility is covered by the existing backup suites. Publication checks use the built `/CompanyTools/InvoicePico/` directory structure on local HTTP, **not an undeclared live deployment**.

## 8. Source changes, regression expectations and reusable workflow

Runtime files: `src/i18n-d1-3-1.js` (new explicit static catalog pack), `src/i18n.js` (normal merge), `src/app.js` (complete billing/chart messages and six exact context/ownership expressions), `src/pdf.js` (six exact presentation expressions), `styles.css` (scoped responsive fixes), `src/app-config.js`/`sw.js` (0.9.43 and precache), and `package.json` (syntax checks). No new dependency or application feature.

New reusable audit: `scripts/audit-localization-quality.mjs`. It enumerates merged values, missing/empty entries, placeholders, copied-English candidates, prefixes/encoding/control/format/whitespace findings, known/duplicate statuses and explicit per-locale review revisions. New keys or changed values/contexts remain PENDING; unchanged recorded reviews carry their provenance. It never grants semantic/legal approval. [Review process](D_1_3_LOCALIZATION_REVIEW_PROCESS.md).

New regression files: `d1_3_1_localization_quality.test.mjs`, `browser_d1_3_1_linguistic_ui.py`, `browser_d1_3_1_language_switch.py`, `browser_d1_3_1_document_language.py`, full acceptance/matrix runners and an independent final verifier. Important expected corrections are literal independent assertions; historical expected values are superseded only by explicit frozen review decisions, not the current runtime catalog. Snapshot tests distinguish stable source keys from changed English display text and explicitly identify the Documents customer-column source. The French plan name **Entrepreneur** is the single justified identical parameter value; exact DOM targets remain checked. No global English ignore, threshold relaxation or disabled detector was introduced.

## 9. Required acceptance matrix

| Area | Result |
|---|---|
| Current 0.9.42 baseline verified | PASS |
| Complete merged catalog inventory | PASS |
| Every English and Finnish key reviewed | PASS —1,175 each, explicit AI-assisted decisions |
| EN/FI grammar, naturalness and professional working terminology | PASS within recorded engineering scope; independent certification not claimed |
| Lifecycle/payment/credit vocabulary and contextual actions/errors | PASS |
| No malformed leading characters/stale switching labels | PASS |
| Exact placeholders and user-owned content preserved | PASS |
| English/Finnish document labels and searchable PDF output | PASS |
| Interface/document language independence | PASS |
| Glossary/style guide/reusable checkpoint workflow | PASS |
| All three existing tiers and all 23 technical catalogs | PASS |
| Eight widths and accessible application labels | PASS |
| Full relevant browsers and current global matrix | PASS |
| Financial model/status clarification/data/schema/backup/Core preservation | PASS |
| Offline update and safe static artifact | PASS |
| No confirmed P0/P1 regression in tested scope | PASS |
| Independent specialist approval gaps documented | PASS —732 records remain pending approval |
| Commercial activation | BLOCKED, expected |
| Native devices and independent professional certification | NOT TESTED / not claimed |

## 10. Exact unresolved scope and next handoff

- Independent specialist approval is **pending**, not silently approved: legal/privacy roles, contracts/consumer disclosures, accounting/payroll/reminder suitability, banking agreements and market-specific regulatory meaning. See the complete dedicated register.
- Full semantic QA of **et, sv, nb, da, de, es, tr, fr, it, nl, pl, pt-PT, pt-BR, uk, cs, sk, hu, ro, el, lt, lv** remains for owner-selected later groups, **1,175 current values each**. Their technical compatibility passes here. No next language batch is started.
- D11-009/010 commercial packaging/branding, D11-011 production identity, broader D.1.4 work and qualified native review remain open/blocked. This release does not claim production subscriptions, merchant verification or legal/bank certification.
- All source changes are local. **No Git commit, push or deployment occurred.** HEAD remains the actual baseline commit above.
'''
(DOCS/'RELEASE_CLOSURE_D_1_3_1_REPORT.md').write_text(report,encoding='utf-8')
p=DOCS/'DEVELOPMENT_STATUS.md';s=p.read_text(encoding='utf-8')
s=re.sub(r'\*\*Current translation catalog:\*\*[^\n]*', '**Current translation catalog:** 1,175 source keys in each of 23 locales after D.1.3.1 (four new sources /92 values; 1,171 after D.1.2). Counts are reported from the actual merged catalog.',s,count=1)
s=s.replace('## Current status-selector clarification — 0.9.42','## Retained status-selector clarification — 0.9.42',1)
section='''## Current D.1.3.1 closure — 0.9.43

**Scoped English/Finnish linguistic engineering acceptance COMPLETE; commercial activation BLOCKED.** All 1,175 keys in each selected locale have explicit AI-assisted contextual decisions: **2,350 reviews**, **112 EN /351 FI existing corrections**, **1,879 unchanged accepted values**, and **eight new EN/FI source reviews**. Other 21 original dictionaries retain every existing value and receive only four necessary new sources. Qualified native/legal/accounting/bank approval is not claimed; 732 sensitive locale records retain a pending specialist flag.

Final-source **215 app /19 Core tests**, both syntax gates, **53 browser suites**, **58×23×8 =10,672** current matrix cases, **184 active validation checks**, and **32 new EN/FI PDFs** pass. Status selector remains manual Draft/Sent/Cancelled, with green calculated Paid and correct Overdue/credit/cash behaviour. Backup v1/v2, conflicts/recovery, Core harness, real 0.9.42→0.9.43 offline/cache update and safe static artifact pass. Financial/storage/bank/OCR/signature/legal/Core sources are preserved; the PDF file has six exact documented label/heading/date-separator presentation fixes. Responsive credit-dialog, public demo-card and linked-document button defects are corrected narrowly.

[Release report](RELEASE_CLOSURE_D_1_3_1_REPORT.md), [complete review](evidence/d1_3_1/translation-review.json), [final attestation](evidence/d1_3_1/final/acceptance.json), [glossary](INVOICEPICO_TERMINOLOGY_GLOSSARY.md), [style guide](LOCALIZATION_STYLE_GUIDE.md), [review workflow](D_1_3_LOCALIZATION_REVIEW_PROCESS.md), [specialist register](D_1_3_1_LEGAL_WORDING_REGISTER.md). Physical devices and independent professional certification remain outside this acceptance. No next locale batch, D.1.4 work, commit, push or deployment.

'''
marker='## Retained status-selector clarification — 0.9.42';assert marker in s;s=s.replace(marker,section+marker,1);p.write_text(s,encoding='utf-8')
p=DOCS/'D_PRODUCT_QUALITY_BACKLOG.md';s=p.read_text(encoding='utf-8')
old='**OPEN**, D.1.3, named reviewer/glossary per locale';new='**EN/FI ENGINEERING PORTION COMPLETE D.1.3.1**: 1,175 decisions each and working glossary; **OPEN** for other 21 locale semantic reviews and independent native/legal/accounting/bank approval'
assert old in s;s=s.replace(old,new,1)
s+='''
## D.1.3.1 scoped closure — 18 December 2026

| ID | Confirmed finding | Implemented / verified result |
|---|---|---|
| D131-001 | Complete EN/FI contextual review found malformed, literal, misleading or inconsistent values | **FIXED AND VERIFIED**: 112 English +351 Finnish existing values corrected; every final key has an explicit AI-assisted decision. Independent professional approval remains pending. |
| D131-002 | Fragmented billing sentence and raw currency-specific chart caption | **FIXED AND VERIFIED**: complete parameterized messages in all 23 locales; no runtime/financial/currency change from UI switching. |
| D131-003 | Credit creation overflow at 320px; translated public demo captions overflow at 768px | **FIXED AND VERIFIED**: scoped row/notice/card sizing and wrapping; actual geometry and screenshots; no threshold relaxation. |
| D131-004 | Reminder PDF missing Applied credits translation and overlapping payment/reference headings | **FIXED AND VERIFIED**: existing Applied credit key reused; two explicit heading gaps; independently extracted/visually reviewed PDF. |
| D131-005 | Payroll PDF used invoice party roles and a literal question-mark period separator | **FIXED AND VERIFIED**: employer/employee roles and pay-period/en-dash expression, with two necessary new headings in all 23 locales. No manual payroll/financial behaviour change. |
| D131-006 | Linked credit/quote captions stayed English after switching; Settings showed an English static tier; recurring source used an action caption | **FIXED AND VERIFIED**: five exact label/ownership expressions, granular user-data spans, proper separators, compact source-link wrapping and two additional source-action matrix states. Existing financial values/links remain unchanged. |
| D131-007 | Demo-entry tier name and workspace descriptor formed awkward Finnish compounds | **FIXED AND VERIFIED**: a middle-dot separator distinguishes each tier name from the descriptor in all locales; independent exact EN/FI button assertions and the complete matrix pass. |

[D.1.3.1 report](RELEASE_CLOSURE_D_1_3_1_REPORT.md), [final source attestation](evidence/d1_3_1/final/acceptance.json). Current local proof: 215 app /19 Core tests, 53 browser suites, 10,672 final-source global cases, 184 active validation checks and 32 new EN/FI PDFs. D11-012 remains open beyond its completed EN/FI AI-assisted engineering portion; D11-008/009/010/011/014 and D.1.4/commercial prerequisites are not silently closed. No production or professional certification is asserted.
''';p.write_text(s,encoding='utf-8')
print('Wrote gated final report, current development status and only specifically resolved backlog findings')
