"""Write closure only from the fresh independent PASS attestation."""
import json,subprocess,hashlib
from pathlib import Path
E=Path(__file__).resolve().parent;ROOT=E.parents[2];REPO=ROOT.parent;OUT=E/'final'
read=lambda p:json.loads(p.read_text(encoding='utf-8'));acceptance=read(OUT/'acceptance.json');assert acceptance['result']=='PASS';facts=read(E/'baseline/facts.json');source=read(OUT/'final-source.json');assert all(hashlib.sha256((REPO/n).read_bytes()).hexdigest()==v for n,v in source['files'].items())
tracked=subprocess.check_output(['git','diff','--name-only'],cwd=REPO,text=True).splitlines();new=subprocess.check_output(['git','ls-files','--others','--exclude-standard'],cwd=REPO,text=True).splitlines();(E/'changed-files.json').write_text(json.dumps({'modifiedTracked':tracked,'addedUntracked':new,'noCommitPushDeploy':True},indent=2),encoding='utf-8')
baseline_source=read(E/'baseline/source.json');changed=[n for n,h in baseline_source.items() if hashlib.sha256((REPO/n).read_bytes()).hexdigest()!=h];added=[n for n in source['files'] if n not in baseline_source];(OUT/'runtime-change-manifest.json').write_text(json.dumps({'changedBaselineFiles':changed,'addedRuntimeFiles':added,'preservedProtectedSources':28},indent=2),encoding='utf-8')
report=f'''# Release D.1.4.1 — Product clarity and payment settings

19 December 2026. **Scoped engineering acceptance COMPLETE. Commercial readiness remains BLOCKED.** This remains a local-first demo. Independent native-language, banking/accounting/legal/privacy/security and physical-device approval is not claimed.

## Baseline and final source

- Baseline/current HEAD: `{facts['head']}`. Initial tracked working tree was clean; the captured status contains this task's own newly created evidence directory. No owner changes were discarded.
- Baseline shell/cache **0.9.44** → final **0.9.45**. CompanyToolsCore remains **1.0.0**. The pre-existing npm package version remains 0.9.0; app-config/sw carry the shell release.
- Baseline **23×1,175** merged keys → final **23×1,179**. Four new complete payment explanations /92 translated values. All **27,025 existing values are exact** with the approved display names.
- Fresh baseline: **221 app /19 Core tests**, application/Core syntax PASS. Final results below are new executions against the final modified production source.
- [Baseline facts](evidence/d1_4_1/baseline/facts.json), [baseline source hashes](evidence/d1_4_1/baseline/source.json), [baseline test logs](evidence/d1_4_1/baseline/unit-static.json), [final fingerprints](evidence/d1_4_1/final/final-source.json), [exact runtime changes](evidence/d1_4_1/final/runtime-change-manifest.json), [all changed/added files](evidence/d1_4_1/changed-files.json).
- The initial filesystem hash inventory omitted the two hero images. Their [immutable baseline Git-blob hashes](evidence/d1_4_1/baseline/additional-protected-assets.json) were recovered afterward from the captured HEAD and independently matched against the prior committed D.1.3.2 manifest and unchanged current bytes; they are not represented as initial filesystem measurements.

## Implemented product changes

### D11-008 — Payment settings: FIXED in this UI scope

Common bank/payee, IBAN, BIC and profile controls precede specialized configuration. The Bankgirot destination/agreement/lengths and their existing warnings are in one native expandable section. Selecting Sweden opens it; other selections never close a focused section or discard partially entered values. Separate concise explanations distinguish invoice number, buyer/order reference, payment reference and bank-transaction reference. Per-document terms/reference selection is explained without inventing new workspace defaults.

The invoice editor groups profile/reference controls, keeps existing validation visible and uses separate native disclosures for Swedish agreement overrides, Finnish payment codes and EPC/SEPA instructions. Reference-card refresh preserves the open agreement and returns focus to the actual selected control. Visual country layout and field visibility remain separate from bank configuration; language, document language, formatting locale, profile and currency remain independent.

No banking/reference/QR/barcode encoder or eligibility rule changed. FI/EE/RF, Bankgirot OCR1–4 including its explicit soft-control exception, data collisions, saved-value protection, Finnish FI/EUR/reference restrictions and separate EPC rules retain their original tests and implementations. No bank agreement or ownership verification is created or claimed.

[Payment UX and seven journeys](D_1_4_1_PAYMENT_SETTINGS_UX_ACCEPTANCE.md), [actual browser acceptance](evidence/d1_4_1/final/product-ux/acceptance.json).

### D11-009 — Current demo-tier claims: FIXED

The [27-capability contract](D_1_4_1_CAPABILITY_AND_TIER_MATRIX.md) comes from unchanged `PLANS` and runtime guards, with actual three-tier rendering checks. Invoice/quote/credit/receipt, discounts/fees/tax, references/codes, manual payments/reminders, recurring drafts, customers/catalog, OCR, PDF and local data/backup features remain common. Advanced differentiates logo/document colors. Entrepreneur adds manual payroll, logo sizing/placement, three style presets, workspace styling and a visual signature area.

Quotes, credits, discounts and contact OCR are no longer presented as Advanced-exclusive. Live A4 previews are not presented as an Entrepreneur-exclusive feature; the card instead names actual Classic/Modern/Compact layout choices. Invoice/Receipt labels replace the unqualified unlimited wording. Landing, Billing and demo selection share the same small presentation definition. Profile metadata 1/2/10 is not advertised as a purchased quota.

No actual capability was removed/enabled to fit copy. No prices, paid trial, purchase, renewal, cloud archive, bank sync or certified payroll were introduced. Future commercial packaging/quotas/pricing remain owner decisions.

### D11-010 — Display-branding foundation: FIXED in the defined scope

A frozen three-field `DISPLAY_BRANDING` module owns the current product/family/studio display names. Actual navigation/header/footer/about/demo/title/PWA metadata/boot/offline/root redirect consumers use it. Twenty-nine existing complete-message sources use explicit locale-specific templates through the normal catalog merge and Core interpolator, including the Simple PDF software footer. Stable source keys and all shipped wording remain exact. No global runtime replacement touches translations, user content or canonical legal text.

The synthetic ExampleProduct/ExampleFamily/ExampleStudio test checks actual rendered navigation/help/title and an exported searchable PDF, retained business text/issued records, an existing v2 backup and technical identities. Metadata tests assert HTML escaping and unchanged manifest routes/icons. A separate unbranded reload control establishes the existing initializer's storage-revision housekeeping; branded reload must have the same revision delta and exact content equality.

[Branding API, classified inventory and future-name limits](D_1_4_1_DISPLAY_BRANDING_CONTRACT.md). Repository/directory names, IDs, published base, database/schema/store, storage keys, workspace/document numbers, crypto/backup contexts, Core APIs, issuer/company identity and legal contracting identity remain unchanged. Current artwork/icons are untouched. Choosing new names, grammatical inflection review for those names, artwork and legal approval remain pending owner work.

## Localization review and language independence

Every locale has 1,179 non-empty complete entries with preserved placeholders. Four payment messages are explicitly context-reviewed in EN/FI/ET/SV; the other 19 retain **pending semantic-review status**. They receive necessary translated values, not silent English filler or claimed professional approval.

The historical four reviewed checkpoints remain byte-preserved. New checkpoints reconcile stably twice with zero pending new/changed records. Per reviewed locale: 29 display bindings and 26 tier/display placements received explicit contextual decisions; four new explanations were reviewed. Another 852 existing records retain their original decisions after exact file/excerpt/value comparison proved line-number-only relocation. Sixteen additional reused tier labels have a separate explicit context register. This is scoped context work, not another full-language batch.

[Decisions](evidence/d1_4_1/localization-context-decisions.json), [reused labels](evidence/d1_4_1/reused-tier-context-review.json), [checkpoint reconciliation](evidence/d1_4_1/checkpoint-reconciliation.json). Qualified banking/legal/native review remains independently pending for sensitive explanations.

EN↔FI, ET↔SV, FI→SV→FI, ET→EN→ET and DE↔EN are tested inside expanded payment settings with unsaved holder/account/BIC/profile/agreement values. Actual document languages, currency and issued financial records remain intact. Existing EN/FI/ET/SV editor/modal/restore switching suites also run afresh.

## Final-source executed acceptance

| Gate | Fresh result |
|---|---|
| InvoicePico npm test | **227/227 PASS**, zero failures/skips |
| InvoicePico npm run check | **PASS** |
| CompanyToolsCore npm test / npm run check | **19/19 PASS / PASS** |
| Independent Core harness | **PASS**, no InvoicePico import or database creation |
| Existing/new browser suites | **57/57 PASS** |
| Complete localization/responsive matrix | **59×23×8 =10,856 PASS** |
| Active validation locale/width checks | **184 PASS** |
| Direct new product geometry journeys | **1,008 PASS** across three tiers, six languages, seven routes and eight widths; additional dark/light checks |
| Financial/reference/barcode/QR/payment/credit/recurring/status tests | **PASS**, protected implementations unchanged |
| Unicode searchable PDF/styles/languages/pagination/first-page codes | **PASS**, all existing suites; six additional direct product PDFs |
| v1/v2 backup, actual v2 restore, relationship/idempotency/recovery tests | **PASS** |
| Actual shell update/offline | **0.9.44→0.9.45 PASS**, interrupted update, cache replacement, exact retained DB, old v2 file and offline ET/SV PDF generation |
| Static artifact | **{acceptance['artifactFiles']} files PASS**, correct `/CompanyTools/InvoicePico/` structure; no docs/tests/evidence/private/decrypted data |
| Demo safety / commercial gate | **PASS/0 / BLOCKED/2** as required |
| git diff --check | **PASS** |

Core is JavaScript and has no separate configured TypeScript gate; the existing syntax/API-contract/unit/harness checks ran. The full previous 58 matrix states/assertions remain, plus one meaningful unsaved Swedish agreement setup state. Text/attribute/option/layout/overflow detection and tolerances remain. A.1 adds only eight already-established native-identical Modern/Compact locale pairs, with independent literal assertions. A.1/A.3.2 recognize the `/` punctuation separator; no real English control is broadly ignored.

[Independent attestation](evidence/d1_4_1/final/acceptance.json), [units/syntax](evidence/d1_4_1/final/unit-static-results.json), [57 suite results](evidence/d1_4_1/final/regression-results.json), [matrix](evidence/d1_4_1/final/matrix/acceptance.json), [protected sources](evidence/d1_4_1/final/protected-source.json), [PWA update](evidence/d1_4_1/final/update/service-worker-update.json), [release gates](evidence/d1_4_1/final/release-gates.json), [actually viewed screenshots/PDF pages](evidence/d1_4_1/final/visual-review.json).

The early interrupted attempt is retained under `preliminary-attempt-01` and its interrupted tail. It is not accepted final evidence. Existing selectors that assumed a flat/first help element or an always-open barcode card were updated to follow the named control/native disclosures while preserving their original bank value and one-pixel geometry assertions. Test fixture setup accounts explicitly for existing visibility-default normalization and workspace-ID remapping, never suppressing financial/content differences.

## Preservation, unresolved boundaries and next work

All **28 protected sources** are unchanged, including PDF engine and the six prior presentation corrections, banking/reference encoders, model/status calculations, database, backups/crypto, OCR, legal bodies and Core. Manual lifecycle remains Draft/Sent/Cancelled only. Green Paid, Overdue, partial/credit/mixed states, dashboard and chart behavior pass the retained owner-approved regressions.

D11-014's prior transient German 320px overflow was not reproduced in the final settled matrix; no invented CSS fix or physical-device certification is claimed. It remains a historical observation. The existing receipt visibility/default and initializer revision normalization are documented separately; this task did not alter schema or storage behavior. **D11-011 remains BLOCKED**: no shared production CompanyTools account portal is implemented.

Remaining external blockers: verified seller/contracting identity, approved markets/product packaging/pricing, production authentication and server-owned entitlement architecture, providers/operations, legal/privacy/security/native/banking approval, calibrated barcode-print/physical-reader qualification and physical iOS/Safari/Android/assistive-technology acceptance. Nineteen full semantic locale reviews remain pending: nb, da, de, es, tr, fr, it, nl, pl, pt-PT, pt-BR, uk, cs, sk, hu, ro, el, lt, lv. No next language batch was started. Future display names need owner approval and locale-specific grammar review.

Recommended next milestone: owner-scoped D.1.4.2 commercial implementation specification and entitlement/identity boundaries, after the required seller/packaging/provider decisions. Do not treat this release as commerce activation.

**No Git commit, push or deployment occurred.**
'''
(ROOT/'docs/RELEASE_CLOSURE_D_1_4_1_REPORT.md').write_text(report,encoding='utf-8')
status=ROOT/'docs/DEVELOPMENT_STATUS.md';old=status.read_text(encoding='utf-8');old=old.replace('**Status reviewed:** 18 December 2026','**Status reviewed:** 19 December 2026',1).replace('## Current D.1.3.2 closure','## Previous D.1.3.2 closure',1);start=old.index('**Current translation catalog:**');end=old.index('\n\n',start);old=old[:start]+'**Current translation catalog:** 1,179 keys ×23 locales. D.1.4.1 adds four complete payment explanations /92 translated values; all original values are preserved.'+old[end:];position=old.index('## Previous D.1.3.2 closure');current='''## Current D.1.4.1 closure — 0.9.45

**Scoped product/UI engineering acceptance COMPLETE; commercial readiness BLOCKED.** Payment settings now prioritize ordinary account details, with accessible Bankgirot/reference/code disclosures and retained values/focus. Shared demo-tier copy follows the actual unchanged capability guards. A frozen display-only branding configuration owns current visible product/family/studio names while protecting all technical, business and legal identities.

Fresh final-source **227 app /19 Core tests**, both syntax gates, independent Core harness, **57 browser suites**, **59×23×8 =10,856 global cases**, **184 active validations**, **1,008 direct new product layout visits**, banking/financial/Unicode PDF/backup/recovery and actual **0.9.44→0.9.45 offline update PASS**. All 28 protected sources, Core 1.0.0, schemas and v1/v2 formats remain unchanged. Four reviewed checkpoints reconcile; 19 full semantic locale reviews and external professional/physical-device approvals remain pending. D11-008/009/010 are resolved in this defined scope; D11-011 stays blocked and D11-014 remains the historical unreproduced observation. No commit, push, deployment, account portal or commerce activation.

[Release report](RELEASE_CLOSURE_D_1_4_1_REPORT.md), [actual capability matrix](D_1_4_1_CAPABILITY_AND_TIER_MATRIX.md), [payment UX](D_1_4_1_PAYMENT_SETTINGS_UX_ACCEPTANCE.md), [display branding contract](D_1_4_1_DISPLAY_BRANDING_CONTRACT.md), [independent acceptance](evidence/d1_4_1/final/acceptance.json).

''';status.write_text(old[:position]+current+old[position:],encoding='utf-8')
backlog=ROOT/'docs/D_PRODUCT_QUALITY_BACKLOG.md';text=backlog.read_text(encoding='utf-8');text=text.replace('**OPEN**, D.1.4; no encoder/reference/history changes','**FIXED AND VERIFIED D.1.4.1 (UI scope)**: common account details first, contextual native Bankgirot/reference/code disclosures, preserved values/focus and seven actual journeys. Banking engines/history unchanged; external bank approval pending').replace('**OPEN**, D.1.4; current capabilities/prices must not be silently changed','**FIXED AND VERIFIED D.1.4.1 (current demo copy)**: 27-capability guard/runtime inventory, shared Landing/Billing/demo descriptions, no revoked features or unqualified unlimited/exclusive-preview claims. Future commercial packaging/pricing pending').replace('**OPEN**, D.1.4; preserve storage/crypto/Core identities','**FIXED AND VERIFIED D.1.4.1 (display foundation)**: frozen three-field config, explicit localized full messages, metadata generation and actual synthetic-name/data/backup/PDF tests. Owner-approved future names/artwork/legal identity remain pending');text+='''
## D.1.4.1 closure — 19 December 2026

D11-008/009/010 are fixed within the explicitly documented UI/current-demo/display-foundation scope. [Fresh evidence and remaining boundaries](RELEASE_CLOSURE_D_1_4_1_REPORT.md): 227 app /19 Core tests, 57 browser suites, 10,856 global cases and 1,008 direct product-layout visits PASS. All protected banking/financial/PDF/storage/backup/Core/legal implementations remain unchanged. D11-011 stays BLOCKED; D11-012 retains the other 19 semantic reviews and independent specialist approval; D11-014 was not reproduced and is not falsely declared a fixed CSS defect.

Existing-model observations: receiptPaymentInfo defaults materialize on reload, and the synthetic fixture's initializer can increment only its storage revision. The branded reload is compared against an unbranded control; all actual content/history identities remain exact. No storage/schema change was introduced. Physical devices, commercial identity/pricing/providers/entitlements and future-name grammar/artwork approval remain pending. No commit/push/deploy.
''';backlog.write_text(text,encoding='utf-8')
tracked=subprocess.check_output(['git','diff','--name-only'],cwd=REPO,text=True).splitlines();new=subprocess.check_output(['git','ls-files','--others','--exclude-standard'],cwd=REPO,text=True).splitlines();(E/'changed-files.json').write_text(json.dumps({'modifiedTracked':tracked,'addedUntracked':new,'noCommitPushDeploy':True},indent=2),encoding='utf-8')
print('Wrote closure report/status/backlog from independent PASS')
