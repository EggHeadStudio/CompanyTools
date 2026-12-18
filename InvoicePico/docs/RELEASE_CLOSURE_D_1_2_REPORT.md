# Release D.1.2 — Premium UX simplification

> **Later owner clarification — 0.9.42:** the manual selector now contains only Draft/Sent/Cancelled, with calculated financial status in a separate badge. This supersedes the disabled Paid/Overdue option requirement below. The full acceptance figures below describe the historical 0.9.41 checkpoint. See [current clarification and targeted acceptance](INVOICE_LIFECYCLE_SELECTOR_CLARIFICATION.md).

18 December 2026. **Scoped engineering acceptance COMPLETE / PASS. Commercial release remains BLOCKED.** Shell/cache **0.9.41**, unchanged Core **1.0.0**, baseline `465a9f9`. No commit, push or publication.

## Implemented changes

- Start an invoice directly. Edit company identity inside its editor and create/select a saved customer in a contextual dialog using the existing models. Manual invoice lines require no catalog. Current draft, customer, values and independent document language remain intact.
- Replace only the exact original untouched placeholder on the first catalog selection. Session-only provenance captures every original line field and records edits even when a value remains zero. Provenance is scoped to workspace/document and survives same-tab reload. Unknown/old/restored drafts and blocked session storage conservatively retain rows. No persisted document, database schema or encrypted format was changed.
- Remove redundant dashboard Create/Scan copies while retaining global Create, contextual empty states, mobile Create, attention, financial cards and recent work. Keep named document action groups and meaningful identity/customer/due/status/amount hierarchy. Top and bottom invoice PDF shortcuts both say **Download PDF**.
- Keep editor essentials visible. Group payment profile/reference/codes, appearance/visibility/layout/signature, regulatory evidence and adjustments/notes in native disclosures. Optional header actions use a named More disclosure. Closing/opening sections moves no values and creates no parallel form.
- Reorganize Settings into Company, Payment settings, Document appearance, Language & Region, Advanced settings, plus the single existing Data & Storage owner. Keep one submit action and transactional saved state. Swedish OCR agreement data remains present when closed or when FI is selected. Interface Language in Settings and the header shares the original persistent preference; selecting it does not create false unsaved company changes.
- Backups owns encrypted-file export/verification/restore/recovery; Settings owns diagnostics. Preserve the actionable failed-save recovery banner and first-click Reload saved version behavior. Add clear links between the owners.
- Add real `#/app/more` navigation for all existing destinations. Mobile navigation uses it; original deep links remain valid. Return focus to the selected More destination. No account route, new identity service or new capability was invented.
- Enlarge preview page/zoom targets to **44 ×44 CSS px**, retaining the existing panel dimensions, full-A4 fit, 1× minimum, 3× maximum, mouse/touch pan and multipage controls. A shared viewport `ResizeObserver` refits after media/layout changes settle; this fixes the verified desktop-to-mobile transition that could leave the page using a stale height. Editor and Settings both assert actual page bounds after all eight widths and the final mobile reset. Bound/wrap grouped Settings controls and numeric document payment states at narrow widths, including German 320px.
- Reproduce D11-019 with the actual original renderer. Replace exactly one `join(' ? ')` display separator with a supported middle dot. Controlled PDF remains one searchable A4 page with exact IBAN/BIC, Unicode content, amounts and unchanged document snapshot. All layout/encoding algorithms remain byte-for-byte unchanged apart from that expression.

## Files changed

Runtime and configuration: `src/app.js` (contextual actions, disclosure/navigation integration and shared preview observation), new `src/workspace-ux.js` (UI grouping and workspace-scoped original-row provenance), new `src/i18n-d1-2.js` plus `src/i18n.js` (three headings in 23 locales), `styles.css` (grouped layouts, targets and narrow-screen bounds), `src/pdf.js` (one separator expression), `src/app-config.js` and `sw.js` (matching 0.9.41 shell/offline modules), and `package.json` (syntax coverage for the two modules).

New focused tests: `tests/d1_2_ux.test.mjs`, `tests/browser_d1_2_ux.py`, `tests/browser_d1_2_workflows.py`, `tests/browser_d1_2_pdf_separator.py`, `tests/browser_d1_2_performance.py`. Shared native-disclosure test support is `tests/ux_controls.py`; final acceptance orchestration and independent proof are `tests/run_d1_2_acceptance.py`, `tests/run_d1_2_matrix.py` and `tests/verify_d1_2_acceptance.py`. Existing browser tests follow the reorganized visible UI; existing catalog-count checks reflect the three new headings. The final ledger records each executed test and its hash. Exact changed paths are retained in [changed-files.json](evidence/d1_2/final/changed-files.json).

Documentation: this report, `D_1_2_UX_ACCEPTANCE_MATRIX.md`, `D_1_2_BEFORE_AFTER_WORKFLOWS.md`, `D_PRODUCT_QUALITY_BACKLOG.md`, `DEVELOPMENT_STATUS.md`, and isolated before/preliminary/final evidence under `docs/evidence/d1_2/`. Historical evidence is preserved; none of this directory enters the static build.

## Hotfixes retained

Paid and Overdue remain automatic disabled options in the actual lifecycle dropdown. **Paid is green** in Documents and agrees with editor, Payment Tracking, dashboard, cash chart and filters. Cash settlement, credits and mixed coverage remain distinct; draft/cancelled/reversed/integrity cases retain the existing authoritative financial resolver. No second stored status or balance calculation was introduced.

Record payment still pre-fills exact positive outstanding minor units in the opening UI locale, supports editable partial amounts, preserves edits across language changes, shows existing invoice/customer/reference context and leaves optional bank transaction reference blank. Review/explicit confirmation, zero/excess/stale/duplicate protection and immutable issued snapshots pass again. Actual UI payment → Paid everywhere → reload → reversal is executed in all six tier/device contexts.

## Localization

Three new section headings have natural translations in every supported locale: **69 entries**, bringing each merged catalog to **1,171 keys**. Other labels reuse existing source keys. Placeholders and the exact Lithuanian/Latvian currency hints are validated. Technical completeness is not professional linguistic or legal approval.

| Locale | Completed source keys | New D.1.2 translations |
|---|---:|---:|
| en | 1171 | 3 |
| fi | 1171 | 3 |
| et | 1171 | 3 |
| sv | 1171 | 3 |
| nb | 1171 | 3 |
| da | 1171 | 3 |
| de | 1171 | 3 |
| es | 1171 | 3 |
| tr | 1171 | 3 |
| fr | 1171 | 3 |
| it | 1171 | 3 |
| nl | 1171 | 3 |
| pl | 1171 | 3 |
| pt-PT | 1171 | 3 |
| pt-BR | 1171 | 3 |
| uk | 1171 | 3 |
| cs | 1171 | 3 |
| sk | 1171 | 3 |
| hu | 1171 | 3 |
| ro | 1171 | 3 |
| el | 1171 | 3 |
| lt | 1171 | 3 |
| lv | 1171 | 3 |

The fresh global gate covers **55 actual states ×23 locales ×8 widths = 10,120 combinations**, with **54,096 exact option comparisons**. It includes More, compact and expanded editor/Settings sections, both new contextual dialogs and existing dynamic financial/backup/failure states. No untranslated required UI text, attribute, option, catalog corruption, missing key, placeholder mismatch, control collision, page error or horizontal overflow remains in that gate. Legal contract bodies, user data and document content retain their existing documented ownership exclusions; no broad English ignore or detection reduction was added.

## Executed final acceptance

| Check | Result |
|---|---|
| Application unit / syntax | **209/209 PASS** / PASS |
| Core unit / syntax/public API | **19/19 PASS** / PASS; independent consumer/harness also passes |
| Browser regression suites | **50/50 PASS**, including both hotfix suites and all relevant existing A/B/C/D suites |
| Financial status regression | **78 cases** in three tiers × desktop/touch; all 23 locales on Paid/Overdue; original snapshots and exact ledgers retained |
| Global current matrix | **10,120 combinations**, 55 states, 23 locales, eight widths; unsaved drafts/financial data retained |
| Before/after returning workflow | **7 →6 deliberate actions** in all four measured contexts; full A–E events, routes and dialogs recorded |
| Protected source | **27/28 unchanged**; remaining PDF file differs by exactly the permitted presentation separator |
| Bank codes / references / searchable PDF / pagination | Existing independent extraction/decoding/lifecycle regressions PASS; no encoder or financial algorithm change |
| v1/v2 backups / failures / conflicts / recovery | PASS on native IndexedDB and real encrypted files |
| Offline / PWA update / published path | PASS on both development and assembled `/CompanyTools/InvoicePico/` structure; exact data retained through actual cache update |
| Demo / static artifact / commercial gates | PASS 0 / PASS 0, **98 files** / expected **BLOCKED 2** |
| Python / whitespace | PASS / `git diff --check` PASS |
| Reviewed screenshots/PDFs | **17 final artifacts** listed with hashes; before and preliminary evidence retained |

See [acceptance matrix](D_1_2_UX_ACCEPTANCE_MATRIX.md), [workflow comparison](D_1_2_BEFORE_AFTER_WORKFLOWS.md), [independent attestation](evidence/d1_2/final/acceptance.json), [50-suite ledger](evidence/d1_2/final/regression-results.json), [matrix proof](evidence/d1_2/final/matrix/acceptance.json) and [bank-separator proof](evidence/d1_2/final/pdf/separator.json).

## Performance observations

Three measured native runs cover startup, Documents, create, contextual customer, catalog, committed save, language change, issue/status, payment dialog, preview zoom/fit, PDF export, return to editor, Settings and disclosure opening. Numbers are median elapsed automation milliseconds including two paint frames. Machine/browser load is not controlled against the baseline; no percentage speedup or physical-phone claim is made. Workflow action/route reductions above are directly measured.

| Operation | Median ms |
|---|---:|
| `startupMs` | 1,464.8 |
| `documentsMs` | 148.5 |
| `createDraftMs` | 283.9 |
| `createAndSelectCustomerMs` | 347.3 |
| `firstCatalogSelectionMs` | 120.9 |
| `committedSaveMs` | 133.4 |
| `languageSwitchMs` | 76.6 |
| `paymentDisclosureMs` | 111.7 |
| `issueAndCommitMs` | 359.8 |
| `openPaymentMs` | 252.1 |
| `previewZoomAndFitMs` | 182.5 |
| `exportPdfMs` | 485.4 |
| `returnToEditorMs` | 185.9 |
| `settingsMs` | 198.3 |
| `settingsPaymentDisclosureMs` | 72.8 |

## Test adaptation and preliminary findings

The first full trial exposed real narrow-layout/transition/storage-access issues plus obsolete expectations for removed duplicate controls. Subsequent preflights corrected the missing-workspace/form guard, narrow grouped-control bounds, names for user-owned document action context, shared-language dirty-state handling and blocked session-storage access. Initial-row state was additionally scoped to restored workspace copies. Visual review then exposed a shared A4 preview resizing defect: the window resize event could precede the final wrapper layout. Observing the actual wrapper fixes it without changing PDF fitting calculations or pagination. The focused text-enlargement test waits until every captured text element actually reaches twice its original computed font size, accounting for CSS transitions. Final tests run again after the last runtime change; interrupted/preliminary runs under `preliminary-*` are not counted as acceptance.

Legacy UI tests now open the actual native ancestor summaries using normal clicks before operating the original controls; assertions, amounts, records, languages and detection thresholds are retained. The Settings unsaved-data comparison excludes only its intentionally changing shared UI-language selector, which now has explicit two-way/no-false-dirty regression coverage. Tests follow the real single Save button, real More index and Settings-owned diagnostics. OCR's existing four-rotation assertion waits for the actual settled transform instead of sampling an intermediate CSS transition; the OCR engine is unchanged. Current source and test/helper fingerprints are attested, and historical generated evidence is preserved separately.

## Boundaries, limitations and D.1.3 handoff

No unresolved implementation defect remains in the scoped automated acceptance. Physical iOS/Android, device keyboards/cameras, native screen readers, native browser-chrome zoom, OS print/file UI and installed-device PWA certification are **NOT TESTED**. Chromium/Edge touch/CDP emulation, landscape and scoped 200% text checks are reported separately from those environments.

D.1.3 still owns native/specialist semantic review and professional terminology acceptance across all locales. D11-008/009/010/011 remain future D.1.4/commercial work; D11-014 remains the historical unestablished transient observation. D11-007/013/019 have concrete corrections and fresh evidence here. No legal contract body, tier/pricing/capability definition, IndexedDB identity/schema, backup v1/v2 wire format, Core API, encoder, OCR engine, signature geometry, PDF layout algorithm, hero artwork or provider integration was changed. Save, native Print, Download PDF and explicit issue retain separate meanings. No D.1.3/D.1.4 implementation, commit, push, deployment or commercial activation.
