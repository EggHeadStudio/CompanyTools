# Release D.1.1 — Product reality and critical corrections

**D.1.1 local engineering acceptance COMPLETE.** Final-source evidence passes the checks below. This is not professional linguistic approval, physical-device certification or commercial release approval. Commercial activation remains **BLOCKED**. No Git commit, push or external deployment is authorized or performed.

## 1. Verified repository baseline

Started from clean `3f6188c1aacfbfbb0283e9577436082c5787a237` (`D.1 done`). Fresh baseline: **178/178 application**, **19/19 Core**, both syntax checks, no whitespace errors. [Baseline execution](evidence/d1_1/baseline-unit-static-results.json).

Baseline facts: Core 1.0.0/public v1; shell/config 0.9.37; private package metadata 0.9.0; 23 locales ×1,166 source keys; Simple/Advanced/Entrepreneur local demo tiers; IndexedDB `invoicepico-local-v1`, schema 1; authenticated backup v1/v2. D.1's historical 37-suite/8,464-case results were inspected as historical evidence, not claimed as new executions.

Current shell/config is **0.9.38**. Existing storage/crypto/financial identities, Core contract and tier definitions remain unchanged. The catalog now has **1,167 entries per locale**: one actual new UI message, no copied-English gap filling.

## 2. Actual browser environment

Windows 11; Node 24.20.0; Python 3.12.10; Playwright Chromium **156.0.8078.4** and installed Edge **159.0.4402.55**. [Environment](evidence/d1_1/browser-environment.json). Tests launch native ES modules from a quiet repository-root HTTP server at `http://127.0.0.1:8766/InvoicePico/`, with sibling CompanyToolsCore, real IndexedDB and separate disposable synthetic profiles. The assembled `/CompanyTools/InvoicePico/` tree is exercised by existing publication/offline suites.

No personal browser profile or customer data was used. Firefox/WebKit binaries, physical iOS/Android, device keyboards, installed-device PWA and native screen-reader users are **NOT TESTED**. Native print/file chooser UI and hardware camera/bank readers are not certified by headless browser tests.

## 3. Discovered route inventory

| Area | Actual routes / variants |
|---|---|
| Public entry | `/` and `/home` landing alias, `/signin`, `/withdrawal`, `/privacy` legal-view alias, `/legal` |
| Public legal documents | `/legal/{terms,privacy,data-backups,billing,consumer-rights,cookies-storage,responsible-computing,company}` |
| Application | `/app/{dashboard,documents,recurring,clients,catalog,scan,backups,settings,billing,help,legal}` |
| Recurring deep link | `/app/recurring/:templateId`, same list component with target focused/scrolled |
| App legal documents | `/app/legal/` plus the same eight slugs |
| Actual document editor route | `/app/doc/:documentId`; invoice, quote, receipt, credit note and payroll-statement variants; missing-ID fallback |
| Dynamic states | Customer/item/recurring editor, recurring review, payments/reversals, linked credits/allocation/reversal, reminders/send history, OCR party/field review, signature controls, backup progress/verify/legacy/restore review, storage failures/conflicts |

Pricing is a landing section, not a separate invented route. Payment history, correction and PDF preview are editor components, not fictional standalone routes. InvoicePico has no production login/account/password/checkout endpoint to test. Canonical legal clauses remain intentionally English.

The focused route inventory covers **272 tier/state/width visits** and **10,773 rendered control occurrences** before joining additional dynamically observed states. The final [inventory JSON](evidence/d1_1/control-inventory.json), [CSV](evidence/d1_1/control-inventory.csv) and [coverage summary](evidence/d1_1/control-coverage-summary.json) distinguish each occurrence from representative operation-kind verification. Counts are refreshed by the inventory builder; do not infer exhaustive physical-device coverage from them.

## 4. Interactive-control coverage method

Each inventory row records route/state, tier, viewport, label/type, operation signature, intended action, prerequisite/disabled state, necessity/duplicate guidance, observed activation, assertion scope and evidence references. Source action handlers are separately listed so conditional/error-only controls cannot silently disappear from the inventory. Navigation links, native options, checkboxes, files/dates, modal forms, icon actions, preview/signature controls and row actions are included.

Optional Playwright observation records actual click/change/submit/pointer activity and resulting route/dialog/status. It does not replace app handlers, network, DB or assertions. **An activation event is not a functional PASS.** Named successful workflow suites and focused assertions verify operation results, persisted state, rejection, cancellation and idempotency. Disabled, unavailable hardware/native-system UI, external destinations and unactivated per-occurrence cases retain explicit NOT TESTED reasons. Shared operations are exercised in representative eligible states rather than falsely claiming every repeated document-row instance was clicked.

## 5. Executed realistic journeys

[Actual journey results and PDFs](evidence/d1_1/user-journeys.json). Simple starts through the public blank-workspace form. Advanced/Entrepreneur begin with an empty production-model fixture of that existing tier; this fixture setup is identified and is not a paid account operation. Subsequent navigation and editing use visible controls, including mobile More links.

| Journey | Actual operation and independent result |
|---|---|
| A — first invoice | Blank organization → profile → customer → catalog service → new invoice → selected customer/catalog → remove untouched initial blank row → quantity/tax/dates/FI reference → committed save → downloaded searchable A4 PDF → issue/reload same identity |
| B — returning user | Reuse saved customer and service, review/export a distinct new draft. **Seven deliberate UI actions** in the measured route/selection/remove/save/export scope. No re-entered organization/customer/service data |
| C — international document | Finnish interface, Finnish seller/account/profile, German customer, German invoice labels and EUR; interface changes preserve customer, document language and financial values. Export/reopen retains German document language |
| D — settlement/history | €251 total → €100 recorded payment → €25.10 issued/applied credit → **€125.90 outstanding** → overdue reminder → exact authoritative balances/history after reload. These are manually recorded, not bank-verified payments |
| E — recurring | Existing invoice → monthly template → explicit next-period review → generated ordinary draft/PDF; repeated same-period operation returns the same invoice, no duplicate or automatic sending |
| F — recovery | Real downloaded encrypted file → verification with no DB writes → explicit new-workspace restore → equality after documented workspace-link remapping/optional-null normalization → offline restart with same documents and financial history |
| G — mobile | Repeat essential A–F actions with 390px Chromium touch emulation and actual visible links; physical devices remain NOT TESTED |

Older synthetic issue/due dates plus reload model the returning/overdue perspective; no claim that a real user waited weeks during the test. Existing B/C suites additionally verify quote conversion, payment/credit reversals, reminders, financial races and v1/v2 recovery.

## 6–10. Product findings, severity and implemented corrections

See the retained [quality backlog](D_PRODUCT_QUALITY_BACKLOG.md) for stable IDs, reproduction, expected/actual behavior, root cause, status, files, evidence, tests and next batch. Findings: **0 P0, 7 P1, 10 P2, 2 P3**. All seven confirmed P1 findings are fixed and verified by the final-source acceptance below. Six P2 presentation/review items remain open, one P2 commercial prerequisite is blocked, and two P3 observations remain open (short viewport settlement and a visible payment-detail separator). Three P2 findings have focused corrections.

| Correction | Cause and concrete implementation |
|---|---|
| Catalog prefixes | Named stored values were malformed. Explicit translations replace them in the existing catalog; no runtime character stripping |
| Print truthfulness | `noopener` return semantics produced a false blocked-popup report. Open a blank window during the user action, clear its opener, navigate the actual generated PDF; distinguish a truly blocked window and close a failed-generation window |
| Modal keyboard operation | Shared helper lacked accessible title, focus boundary and return focus. Add title association, both Tab directions, Escape/cancel behavior and opener restoration |
| Field naming | Some visible labels lacked programmatic associations, including OCR saved-customer selector. Associate existing label text without changing explicitly named controls or saved data |
| Essential mobile navigation | Hidden sidebar left Catalog unreachable. Add localized Catalog/Recurring/Scan links at the top of mobile Settings, preserving the existing More route and desktop layout |
| Pilot terminology | Correct named FI/ET/SV business/context mistakes, including Swedish quote and Finnish staff identifier; maintain placeholders and independent document language |
| OCR confirmation | Native `confirm()` bypassed localization. Reuse the existing translated update label with the unchanged customer name; verify only checked fields are persisted |
| Unsupported document explanation | Existing tier rejection used a hard-coded English sentence. Add one properly interpolated key in all 23 locales; rejection, tier and workspace contents remain unchanged |
| Open-dialog language switching | Expanded coverage reproduced pretranslated labels joined to punctuation/data remaining in the old language. Bind 27 existing label fragments explicitly; identify specific user-owned line/customer/template text separately. Keep the dialog, unsaved fields and persisted financial records unchanged |
| Storage recovery click | A field blur triggered an identical storage-health notice replacement between pointerdown and click. Rebuild the notice only when message/language changes, preserving the pressed button; verify actual desktop click and touch tap restore the saved record |

First-invoice friction is concrete: profile/customer/catalog setup crosses screens; selecting the first catalog item appends beside an empty row; several advanced banking/fiscal controls appear before they are needed. Repeated header/page/quick actions and Save/Export synonyms are mapped in D.1.2. These are not substitutes for the implemented corrections above and were not broadly redesigned here.

## 11–12. Uppercase investigation and pilot translation review

**REPRODUCED and corrected**, not merely NOT REPRODUCED. Baseline examples and `t()` values match the malformed actual text. The investigation inspected source catalogs/lookup, repeated switching/rerender, `textContent`/`innerText`/HTML, native options, accessible attributes, CSS pseudo-content/text-transform and initial/icon sources. The demonstrated cause is stored A.3.2 values. The historical generation process that originally created them is not established.

[Baseline text](evidence/d1_1/pilot-rendered-text.json), [before catalog](evidence/d1_1/baseline-catalogs.json), [implemented before/after values](evidence/d1_1/translation-changes.json), [exact lookup/DOM evidence](evidence/d1_1/exact-rendering.json), [native OCR prompts](evidence/d1_1/control-actions.json). Exploratory parameter-only probe mismatches were instrumentation limitations, not product defects; final tests handle or separately validate interpolation.

**462 existing values corrected**, plus **23 entries for one new source key**: 485 catalog additions/changes. Two English hard-coded controller messages were localized. All 23 locales have 1,167 entries with unchanged original source keys and valid placeholders. Per-locale change counts below include that one new entry; they are not claims of complete native review.

| Locale | Completed entries | Existing/new values changed |
|---|---:|---:|
| en | 1,167 | 1 |
| fi | 1,167 | 39 |
| et | 1,167 | 32 |
| sv | 1,167 | 44 |
| nb | 1,167 | 20 |
| da | 1,167 | 20 |
| de | 1,167 | 18 |
| es | 1,167 | 18 |
| tr | 1,167 | 16 |
| fr | 1,167 | 19 |
| it | 1,167 | 17 |
| nl | 1,167 | 17 |
| pl | 1,167 | 17 |
| pt-PT | 1,167 | 19 |
| pt-BR | 1,167 | 17 |
| uk | 1,167 | 21 |
| cs | 1,167 | 22 |
| sk | 1,167 | 22 |
| hu | 1,167 | 22 |
| ro | 1,167 | 22 |
| el | 1,167 | 18 |
| lt | 1,167 | 22 |
| lv | 1,167 | 22 |

English, Finnish, Estonian and Swedish received contextual engineering review across rendered public/navigation/document/customer/catalog/payment/settings/backup/help and dynamic financial states. Clear mistakes were corrected; ambiguous legal/financial/payroll wording and all 19 other complete catalogs need native/specialist review. [D.1.3 handoff/glossary](D_1_3_LOCALIZATION_QA_HANDOFF.md) records that boundary. No authoritative legal contract was automatically translated or rewritten.

## 13–16. Payments, copy, tiers, branding and shared portal

[D.1.4 handoff](D_1_4_COMMERCIAL_UX_HANDOFF.md) contains the actual-versus-proposed tier matrix, payment concept map, display-brand strategy, portal responsibility map and verified-merchant/service dependencies. [Capability snapshot](evidence/d1_1/implemented-capabilities.json), [catalog copy inventory](evidence/d1_1/demo-copy-catalog-inventory.json), [source copy occurrences](evidence/d1_1/demo-copy-source-inventory.json), [branding occurrences](evidence/d1_1/branding-source-inventory.json).

Seller country, bank country, customer country, currency, document language, payment profile, reference scheme, visual layout and tax jurisdiction are independent. Existing FI/EE/RF/Swedish OCR references, Finnish v4/v5/virtual barcodes and EPC QR are assessed through their actual constraints and B-suite tests. No new standard, encoder or authority integration was added; a visual preset does not approve national compliance or sale.

Current Simple already includes quotes/credits/discounts despite some Advanced differentiation copy. No current capability, price or profile metadata was changed. Future packaging must preserve historical documents, correction/history, export, backup and privacy access after downgrade. Current profile counts are metadata, not secured subscription enforcement.

Demo text is inventoried as necessary evaluation disclosure, internal state, repeated presentation, sample data or verified-merchant-dependent disclosure. No global replacement or fake production wording was introduced. The assembled CompanyTools root currently redirects to InvoicePico; the proposed shared product/account/subscription portal is **not implemented**. Display branding remains provisional; stable app/DB/backup/AAD/Core identities are preserved.

## 17–19. Responsive, accessibility and visual review

Eight required widths: 320, 375, 390, 430, 768, 1024, 1440, 1920. Focused geometry additionally checks input/select/textarea containment in six important views across every tier. The inventory includes desktop/mobile instances. Touch workflows, native date controls through existing tests, dialog keyboard behavior, accessible names/status roles, repeated language switching, long synthetic names, empty states and reduced motion are exercised.

[Product behavior/geometry](evidence/d1_1/product-audit.json), [visual observations](evidence/d1_1/visual-observations.json), [actual visual-review index](evidence/d1_1/visual-review-index.json). Readable browser crops cover EN/FI/ET/SV/DE/EL/UK; before/after evidence exists for prefixes, modal behavior, label association and navigation. Actual images are visually inspected, including A4 fit, long translated text and mobile links. Default primary-button/link contrast is measured in light/dark; user-selected colors and whole-site certification are not implied. A CDP 2× output scale with a reduced CSS viewport is recorded separately from native browser-UI zoom.

Two preliminary two-frame viewport sweeps observed 322px at 320px. Independent settled Chromium/Edge probes and final settled geometry are retained; no persistent CSS cause or “fixed CSS” claim is invented. A.3.1/B.2.1 now wait for fonts +120ms +two paint frames before measuring; the original viewport/card and 1px bounds are unchanged. Original failure logs remain in evidence. Broader small-target, virtual-cursor, physical keyboard/device and screen-reader review is still required; no WCAG/EAA certification is claimed.

## 20. Exact tests added or adjusted

- `d1_1_product_quality.test.mjs`: three tests for explicit catalog repairs/placeholder integrity, pilot terminology and the complete interpolated tier explanation.
- `browser_d1_1_i18n_rendering.py`: real source/lookup/DOM/attribute/option equality, repeated switching, 390/1440px.
- `browser_d1_1_user_journeys.py`: A–G through actual native modules, IndexedDB, downloaded searchable A4 PDFs, financial settlement, idempotency, real file verification/restore and offline reload; visible navigation used.
- `browser_d1_1_product_audit.py`: rendered route/control inventory for all tiers at desktop/mobile, seven modal kinds, actual Print popup/current PDF/blocked branch, eight-width field containment and names.
- `browser_d1_1_control_actions.py`: previously uncovered shortcuts/filters/clipboard/signature/storage/acknowledgement/native-print/camera-denial/scroll/sign-out actions and 23-locale native OCR/tier-refusal checks.
- `browser_d1_1_conditional_actions.py`: actual 1x-3x zoom, exact pan bounds/fit reset, all four pages, touch dragging, OCR cancel/replace, reminder cancellation, dirty-field recovery click/tap and startup retry.
- `browser_d1_1_ocr_image.py`: actual bundled OCR on a generated card, retry, crop, rotation and browser synthetic-camera retake/stop/capture; physical camera remains NOT TESTED.
- `browser_d1_1_visual_review.py`, `browser_d1_1_performance.py`: readable visual/contrast/scale evidence and scoped measured operations without invented speedups.
- `browser_i18n_coverage.py`: four actual financial-dialog states added to the existing global matrix; no broad English ignore or detector disable.
- Existing C.3 key-count and actual-update expectations increase from 1,166 to **1,167** for the one real new key. Original missing-key/placeholder/API/update checks remain.
- The D.1.1 runner preserves original historical evidence and stores fresh reruns separately. The optional observational trace is disabled for measured performance suites. Independent suites may run concurrently under a single preservation parent; no shared browser profiles or assertion shortcuts.

## 21–22. Final executed acceptance results

| Gate | Final result |
|---|---|
| Application unit tests | **181/181 PASS**, zero failures/skips; baseline 178, three new tests |
| CompanyToolsCore unit tests | **19/19 PASS**, public v1 unchanged |
| Syntax/static checks | Application and Core **PASS**; `git diff --check` PASS |
| Full relevant existing browser regressions | **37/37 PASS in the final complete run**, no failed-suite resumption required |
| New focused native-browser suites | **7/7 PASS**, with the recorded harness resumption below |
| Global localization matrix | **50 states x23 locales x8 widths = 9,200 accepted combinations**, **104,144 option checks** |
| Active storage-failure variant | Recreated on each width and re-executed: **184 cases / 12,880 option checks**, no findings; replaces the initial failure-variant restoration |
| Catalogs | **1,167 entries each x23**; no missing/empty keys, placeholder/corrupt-value findings, or dropped baseline source keys |
| Exact current-DOM translation checks | **522 route/locale/width visits, 38,217 text/attribute/option comparisons**, plus four financial dialogs opened in Latvian and switched 27 times each with unsaved fields intact |
| Three-tier input geometry | **144 route/width/tier cases**, zero containment failures; 272 control-inventory visits |
| Essential workflows | A-F in three desktop tiers and a touch context (journey G); exact ledger/recovery assertions |
| Preview controls | Four pages, 1x-3x zoom, exact pan bounds/reset, mouse/touch; every page reachable |
| OCR | Actual bundled OCR extracts the synthetic email twice; rotation/crop/retry and synthetic-browser camera controls pass; physical camera NOT TESTED |
| Integrity and protection | **28 protected files unchanged**; exact financial records, v1/v2 recovery, Core and published-path offline/update regressions PASS |
| Publication safety | Commercial **BLOCKED / exit 2**; demo and 94-file artifact **PASS / exit 0**; evidence/tests excluded |

Evidence: [unit/static](evidence/d1_1/unit-static-results.json), [37-suite ledger](evidence/d1_1/regression-results.json), [seven focused suites](evidence/d1_1/focused-results.json), [global audit](evidence/d1_1/global/I18N_SOURCE_AUDIT.json), [conditional restoration](evidence/d1_1/conditional-state-restoration.json), [runtime fingerprints](evidence/d1_1/final-source.json), [final attestation](evidence/d1_1/final-attestation.json).

### Exact execution history and test corrections

- The final 37-suite run passed in full on one unchanged 62-file runtime/build fingerprint. Earlier interrupted/source-superseded runs and cold-start failures remain preliminary evidence and are not added to final PASS totals. The prior resumption ledger is explicitly named `pre-final-source-resumptions.json`.
- The new exact-dialog test initially left a dirty dialog open because Playwright dismissed its native discard confirmation by default. The harness now explicitly accepts and asserts that confirmation, then waits for actual modal removal. Its failed log is retained. The successful focused run resumes from the third script, preserving the first two passing results on the same runtime; all seven final entries pass.
- The first quiet measurement selected a hidden responsive duplicate document link. The harness now selects the visible link and still performs a real click; no forced click or app change. All three quiet samples were rerun successfully. The original failure is retained.
- Global detection, natural-identical exceptions, overflow tolerances and assertions were not weakened. Fifty discovered states ran in two disjoint 25-state processes with the same original detector and all locales/widths. A subsequent harness inspection found that navigation could clear the initially created synthetic storage failure. That one variant was explicitly recreated and rerun for all 184 combinations; native options were asserted unchanged by injection. The accepted distinct matrix remains 9,200; execution including the superseded variant was 9,384. Both raw group reports, their original harness hash and the stricter supplemental report/hash are retained.
- Font/paint-settlement and initial-load diagnostics are scoped test changes described above. No persistent overflow cause or speculative cold-start product fix is claimed. Historical generated files were restored only after preserving rerun bytes. Observational traces were losslessly archived with round-trip/hash verification; the inventory rebuilds from those ZIP files.

The global gate has **zero remaining detected untranslated application-owned strings, attributes or options**, collisions, horizontal overflows and page errors in the recorded scope. This is technical coverage, not a claim that all 23 catalogs are professionally approved.

A concrete semantic exception remains open under P2 D11-012: the existing Lithuanian/Latvian wording for `Use the invoice currency` is swapped. The final lookup and exact wording are documented in D.1.3; currency values and calculations remain correct. This demonstrates the limit of technical English/key detection and is not hidden behind the passing matrix.

### Reproduce the acceptance

Serve the repository root at port 8766 in one terminal (keep the sibling Core path available):

```powershell
python -u -c "from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler; ThreadingHTTPServer.request_queue_size=128; ThreadingHTTPServer(('127.0.0.1',8766),SimpleHTTPRequestHandler).serve_forever()"
```

In a second terminal, from `InvoicePico/`, with the recorded Node/Python/Playwright dependencies installed:

```powershell
python tests/run_d1_1_parallel.py
python tests/run_d1_1_global.py
python tests/run_d1_1_focused.py
python tests/d11_final_static.py
python tests/browser_d1_1_performance.py
python tests/d11_control_inventory.py
python tests/d11_final_attestation.py
```

Run the quiet measurement after other browser jobs finish. The current matrix harness recreates the active storage failure on every width and records all eight restorations directly; the retained release evidence documents the original run plus its stricter supplemental verification. Scripts use separate synthetic profiles and do not send mail, activate providers, commit or push.


## 23–25. Offline, backups, compatibility and release gates

No change to financial calculations, reference/barcode/QR encoders, PDF layout algorithms, OCR engine, signature geometry, IndexedDB/schema, issued snapshots, event semantics, encrypted v1/v2 wire profile, Core v1 or D.1 commercial guards. [Protected-source comparison](evidence/d1_1/protected-source.json) explicitly checks 28 protected modules/artworks against baseline; other runtime edits are the scoped UI/i18n/CSS/shell changes listed above.

Recovery comparison permits only the existing new-workspace link remap and omission of absent optional OCR agreement objects; all actual records/financial amounts then compare exactly. No event/history was dropped to pass a test. v1/v2 compatibility, atomic restore, same/different-origin and published-path offline/update evidence comes from the freshly executed C suites, not a redesign here.

[Release gates](evidence/d1_1/release-gates.json): commercial command must return **BLOCKED/exit 2**; demo/build/artifact checks **PASS/exit 0**. Actual public artifact contains 94 files and excludes docs/tests/evidence. Production authentication remains NOT IMPLEMENTED, billing DISABLED, server entitlements NOT IMPLEMENTED and cloud document sync absent. Owner/legal/security/provider prerequisites are not simulated away.

## Performance and product efficiency

[Measured operations](evidence/d1_1/performance-product.json) distinguish startup, dashboard, draft creation, committed save, language change, already-live preview, PDF export and editor reopen. End-to-end automation latency includes paint waits, not a user-device benchmark. Existing C large-workspace results retain their actual test-load scope. No controlled before/after speedup is claimed.

Source/browser inspection: the editor retains its DOM during language switching; dashboard/documents currently rerender on language change. A body mutation observer walks translatable nodes and attaches missing labels; follow-up optimization must measure this before changing it. Preview rendering is separate from searchable PDF export; OCR assets are not needed until OCR use. Existing commit/write coordination and failure tests guard duplicate writes/false saves. No performance rewrite was made at the expense of correctness.



Three quiet headless samples on the recorded Windows host; median end-to-end automation latency, including two paint frames:

| Operation | Median ms |
|---|---:|
| Landing startup | 1555.2 |
| Open dashboard | 294.3 |
| Create draft | 216.8 |
| Committed save | 124.5 |
| Interface language switch | 62.4 |
| Already-live preview ready | 39.3 |
| Export PDF | 560.4 |
| Reopen editor | 196.8 |

## 26–28. Open work, next steps and repository actions

The backlog retains repeated controls/advanced settings, payment presentation, current tier/copy mismatch, display-brand indirection, independent language review, small touch targets, the blocked commercial portal the transient settlement observation and the cosmetic payment-detail separator. No confirmed open P0/P1 may be hidden in those follow-ups. D.1.2 should start with first-invoice guidance/catalog empty-row behavior, grouped advanced editor/settings controls and navigation/CTA hierarchy, using the concrete screen/control non-regression list in its handoff. D.1.3 handles native/specialist review; D.1.4 handles payment/tier/brand/portal design dependent on D.1 decisions.

**No Git commit, push, deployment, provider activation, paid account, automatic delivery, hidden cloud sync, merchant/name guess or database/crypto migration was performed.** Initially clean historical test artifacts are restored after preserving fresh rerun bytes; production source changes remain reviewable in the working tree.

## Mandatory acceptance matrix

Final rows are completed only from executed evidence. Physical/native/provider limitations remain explicit in the sections above even when local engineering rows pass.

| Area | Result | Evidence / limit |
|---|---|---|
| Actual application launched in real browser | **PASS** | Native ES modules, real IndexedDB, isolated Chromium/Edge profiles |
| All major routes discovered | **PASS** | Public/app/legal routes and five editor variants; 46 inventoried logical states |
| Interactive-control inventory completed | **PASS** | 10,773 rendered occurrences, 272 visits; dynamic descriptors and all 96 action kinds classified |
| Primary controls actually activated | **PASS** | 94 action kinds observed activated; two additionally asserted by existing real-browser suites; outcomes separately verified |
| First invoice workflow | **PASS** | Actual empty-workspace creation, committed save, searchable A4 export, issue/reload |
| Returning-user workflow | **PASS** | Saved customer/service reused; seven deliberate actions in recorded scope |
| International document workflow | **PASS** | Finnish interface, German document, independent country/profile/currency preserved |
| Payment and credit workflow | **PASS** | Payment, issued credit/allocation, reminder/history; EUR125.90 exact balance |
| Recurring invoice workflow | **PASS** | Explicit review, generated ordinary draft and idempotent retry |
| Backup/restore workflow | **PASS** | Real file download/verify/no-write/new-workspace restore and offline equality |
| Mobile essential workflows | **PASS** | Chromium touch journey G and eight widths; physical devices NOT TESTED |
| Extra-uppercase-character root cause | **PASS** | Stored malformed catalog values verified in source, lookup and DOM |
| Confirmed translation rendering defects corrected | **PASS** | Explicit catalog repair and financial/recurring source bindings; no detector suppression |
| Finnish pilot terminology review | **PASS** | Contextual engineering review and clear corrections; native/specialist approval pending |
| English pilot terminology review | **PASS** | Contextual engineering review; issue/sent/save terminology decisions recorded |
| Estonian pilot terminology review | **PASS** | Contextual engineering review and clear corrections; native/specialist approval pending |
| Swedish pilot terminology review | **PASS** | Contextual engineering review and clear corrections; native/specialist approval pending |
| Duplicate UI controls identified | **PASS** | Repeated CTA/save/storage/profile scopes mapped in D.1.2 |
| Information architecture assessment | **PASS** | Current route/action hierarchy and implementation-ready proposal documented |
| Country/payment-profile assessment | **PASS** | Independent country/profile/reference/layout/tax mechanisms assessed |
| Subscription-feature inventory | **PASS** | Actual three-tier capabilities versus future proposal; no entitlement change |
| Demo/production-copy inventory | **PASS** | 42 catalog keys plus classified source occurrences and migration plan |
| Branding-replacement assessment | **PASS** | Display literals inventoried; stable technical/crypto identities protected |
| CompanyTools portal assessment | **PASS** | Current redirect and unimplemented portal/commercial dependencies documented |
| All confirmed P0 defects resolved | **PASS** | No confirmed P0 defects found |
| All confirmed P1 defects resolved | **PASS** | Seven confirmed P1 defects fixed and retested |
| New functional regression tests | **PASS** | Three new unit tests, seven native-browser suites and strict final attestation |
| Screenshot evidence reviewed | **PASS** | Readable before/after crops and freshly exported FI/DE A4 pages inspected |
| Three existing tiers | **PASS** | Simple/Advanced/Entrepreneur native workflows and capability guards pass |
| All 23 locale technical checks | **PASS** | 23 x1167 catalogs; full technical matrix and active-failure supplement pass |
| Eight responsive widths | **PASS** | 320,375,390,430,768,1024,1440,1920 CSS px |
| Storage and financial integrity | **PASS** | Protected modules, exact ledger/snapshot/restore and failure/race regressions pass |
| Encrypted v1/v2 compatibility | **PASS** | Fresh C.2/C.4 compatibility/atomic/file-verification regressions pass |
| CompanyToolsCore compatibility | **PASS** | 19 Core tests and independent-consumer browser regression pass |
| Offline/PWA | **PASS** | Local published GitHub Pages path, offline restart, update and recovery pass; physical installation NOT TESTED |
| Full relevant existing regressions | **PASS** | All 37 existing relevant browser suites plus application/Core unit and syntax checks pass |
| Safe inactive commercial release gates | **PASS** | Expected commercial BLOCKED; safe demo/artifact PASS; no provider activated |

**Unavailable/external environments:** physical iOS/Android, device keyboards, physical camera/print/bank acceptance, native screen readers, unavailable Firefox/WebKit binaries, native browser-UI zoom, live hosting/provider and paid-account acceptance are **NOT TESTED**. Commercial activation is **BLOCKED**. These limits are not silently included in a local PASS row.
