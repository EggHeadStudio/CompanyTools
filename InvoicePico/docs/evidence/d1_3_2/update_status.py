"""Update current project status only from the completed D.1.3.2 acceptance."""
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent;DOCS=HERE.parents[1]
a=json.loads((HERE/'final/acceptance.json').read_text(encoding='utf-8'));assert a['result']=='PASS'
p=DOCS/'DEVELOPMENT_STATUS.md';s=p.read_text(encoding='utf-8')
old='**Current translation catalog:** 1,175 source keys in each of 23 locales after D.1.3.1 (four new sources /92 values; 1,171 after D.1.2). Counts are reported from the actual merged catalog.'
new='**Current translation catalog:** 1,175 source keys in each of 23 locales after D.1.3.2 (zero new sources in this batch; D.1.3.1 added four sources /92 values). Counts are reported from the actual merged catalog.'
assert old in s;s=s.replace(old,new)
old='## Current D.1.3.1 closure — 0.9.43';assert old in s
new='''## Current D.1.3.2 closure — 0.9.44

**Scoped Estonian/Swedish linguistic engineering acceptance COMPLETE; commercial activation BLOCKED.** Every selected catalog entry has an explicit AI-assisted contextual decision: **1,175 ET +1,175 SV =2,350 reviews**, **429 ET /432 SV existing corrections**, **1,489 unchanged accepted values**, **zero new sources**. The other 21 dictionaries remain bit-for-value unchanged. Independent native/professional certification is not claimed; **1,372 sensitive record flags** remain separately pending.

Final-source **221 app /19 Core tests**, both syntax gates, **56 browser suites**, **58×23×8 =10,672 matrix cases**, **184 active validation checks**, **32 primary ET/SV PDFs +4 editor-language downloads +2 banking PDFs +2 offline PDFs**, and the retained **32 EN/FI PDFs** pass. Actual 0.9.43→0.9.44 interrupted/offline update, IndexedDB retention, v1/v2 backups, Core harness and safe 100-file static artifact pass. Calculated Paid/Overdue and financial/banking algorithms remain intact; all 28 protected sources and the six prior PDF presentation fixes are preserved. Swedish tablet document-list action overflow uses the existing card layout up to 900px.

[Release report](RELEASE_CLOSURE_D_1_3_2_REPORT.md), [complete decisions](evidence/d1_3_2/translation-review.json), [final attestation](evidence/d1_3_2/final/acceptance.json), [every correction](D_1_3_2_ET_SV_TRANSLATION_CHANGELOG.md), [ET/SV glossary](D_1_3_2_ET_SV_TERMINOLOGY_GLOSSARY.md), [specialist register](D_1_3_2_SPECIALIST_REVIEW_REGISTER.md). Previous EN/FI checkpoints are byte-preserved and reconcile stably. Physical devices and independent professional acceptance remain pending. No next-language batch, D.1.4, commit, push or deployment.

## Previous D.1.3.1 closure — 0.9.43'''
s=s.replace(old,new);p.write_text(s,encoding='utf-8')
p=DOCS/'D_PRODUCT_QUALITY_BACKLOG.md';s=p.read_text(encoding='utf-8')
old='**EN/FI ENGINEERING PORTION COMPLETE D.1.3.1**: 1,175 decisions each and working glossary; **OPEN** for other 21 locale semantic reviews and independent native/legal/accounting/bank approval'
new='**EN/FI COMPLETE D.1.3.1; ET/SV COMPLETE D.1.3.2 (engineering)**: 1,175 explicit decisions per reviewed locale; 861 ET/SV corrections and final 56-suite/10,672-case acceptance. **OPEN** for the other 19 locale semantic reviews and independent native/legal/accounting/bank approval'
assert old in s;s=s.replace(old,new)
s+='''
## D.1.3.2 — Implemented contextual localization findings

| ID / severity | Reproduction / actual defect | Implemented correction | Verification / scope |
|---|---|---|---|
| D132-001 **P2** (sensitive business meanings require professional review) | Read complete ET/SV catalogs and actual public/document/payment/privacy/backup contexts: literal grammar, inconsistent credit/customer terminology, cash-withdrawal sense for consumer rights, misleading local-first/OCR descriptions | **FIXED**: 429 ET +432 SV existing values, zero new sources; every one of 2,350 entries explicitly reviewed | Exact review/changelog, literal independent UI/PDF assertions, 221 app/19 Core/56 browser/10,672 matrix cases; native/professional approvals remain pending |
| D132-002 **P2** | Populated Swedish Documents table at 768px: longer statuses push action controls beyond viewport into sideways scrolling | **FIXED**: existing document cards used up to 900px; other tables retain previous breakpoints | Exact control/overflow geometry at all eight widths and final matrix; no hidden controls or reduced font size |

[D.1.3.2 report](RELEASE_CLOSURE_D_1_3_2_REPORT.md), [final source acceptance](evidence/d1_3_2/final/acceptance.json), [specialist register](D_1_3_2_SPECIALIST_REVIEW_REGISTER.md). A historical copied-English test falsely rejected native Swedish **Status**; only that exact locale/key pair is recognized in the existing native-identical list, with an independent literal assertion. Other detection remains active. Existing unrelated open observations, including D11-014, are retained.
'''
p.write_text(s,encoding='utf-8');print('Updated actual current development status and resolved backlog entries')
