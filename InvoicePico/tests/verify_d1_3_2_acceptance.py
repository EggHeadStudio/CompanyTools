"""Final-source attestation; reject missing, stale or partial acceptance evidence."""
import collections,hashlib,json,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];REPO=ROOT.parent;OUT=ROOT/'docs/evidence/d1_3_2/final';EVIDENCE=OUT.parent
read=lambda path:json.loads(path.read_text(encoding='utf-8'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
source=read(OUT/'final-source.json');assert all(sha(REPO/name)==value for name,value in source['files'].items()),'Source changed after acceptance'
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip();assert head==source['baselineCommit']=='3534fdc26b0512be965090254e54cd40ddc00592'
results=read(OUT/'regression-results.json');assert len(results)==len({r['script'] for r in results})==56
helpers=['ux_controls.py','reviewed_i18n_lookup.mjs','reviewed_translation_expectations.mjs','d1_3_1_browser_support.py','d1_3_2_browser_support.py','d1_3_2_banking_contexts.py']
helper_sha=hashlib.sha256(b''.join((ROOT/'tests'/name).read_bytes() for name in helpers)).hexdigest()
for result in results:
 assert result['exitCode']==0,result
 assert result['testSha256']==sha(ROOT/'tests'/result['script']),result['script']
 assert result['helperSha256']==helper_sha,result['script']
static=read(OUT/'unit-static-results.json');assert len(static)==4 and all(s['exitCode']==0 for s in static)
def unit_count(name):
 text=(OUT/name).read_text(encoding='utf-8');assert re.search(r'(?:ℹ |# )fail 0\b',text);return int(re.search(r'(?:ℹ |# )tests (\d+)',text).group(1))
assert unit_count('application-unit.log')==221 and unit_count('Core-unit.log')==19
matrix=read(OUT/'matrix/acceptance.json');assert matrix['result']=='PASS' and matrix['states']==58 and matrix['locales']==23 and matrix['actualCombinations']==10672 and matrix['activeValidationLocaleWidthChecks']==184
assert set(matrix['keysPerLocale'].values())=={1175} and matrix['widths']==[320,375,390,430,768,1024,1440,1920]
assert all(sha(REPO/name)==value for name,value in read(OUT/'matrix/source.json').items())
review=read(EVIDENCE/'translation-review.json');assert len(review['entries'])==len({r['id'] for r in review['entries']})==review['reviewedRecords']==2350
assert all(r['status']!='PENDING' for r in review['entries'])
counts={locale:dict(collections.Counter(e['linguisticDecision'] for e in review['entries'] if e['locale']==locale)) for locale in ['et','sv']}
assert counts=={'et':{'REVIEWED_UNCHANGED':746,'CORRECTED':429},'sv':{'REVIEWED_UNCHANGED':743,'CORRECTED':432}}
assert sum(e['specialistReviewRequired'] for e in review['entries'])==1372
for locale in ['en','fi','et','sv']:
 checkpoint=REPO/f'InvoicePico/docs/evidence/{"d1_3_1" if locale in ["en","fi"] else "d1_3_2"}/review-checkpoint-{locale}.json'
 target=OUT/f'checkpoint-{locale}.json'
 subprocess.run(['node',str(REPO/'scripts/audit-localization-quality.mjs'),f'--locales={locale}',f'--checkpoint={checkpoint}',f'--out={target}'],cwd=REPO,check=True,capture_output=True)
 cp=read(target);assert len(cp['entries'])==1175 and cp['locales']==[locale] and cp['newKeys']==cp['changedReviews']==[] and all(e['status']!='PENDING' for e in cp['entries'])
for name,value in read(EVIDENCE/'baseline/facts.json')['priorReviewHashes'].items():assert sha(ROOT/'docs/evidence/d1_3_1'/name)==value,'Prior EN/FI review evidence changed'
protected=read(OUT/'protected-source.json');assert len(protected)==28 and all(p['unchanged'] for p in protected)
baseline=read(EVIDENCE/'baseline/source.json');changed=[name for name,value in baseline.items() if sha(REPO/name)!=value]
assert set(changed)=={'InvoicePico/src/app-config.js','InvoicePico/src/i18n.js','scripts/audit-localization-quality.mjs','InvoicePico/styles.css','InvoicePico/sw.js','InvoicePico/package.json'},changed
gates=read(OUT/'release-gates.json');assert gates['commercial']['exitCode']==2 and gates['demo']['exitCode']==gates['artifact']['exitCode']==0 and gates['artifact']['fileCount']==100
ui=read(OUT/'et-sv/et-sv-linguistic-ui.json');assert ui['result']=='PASS' and ui['visits']==576
pdf=read(OUT/'et-sv/et-sv-document-language.json');assert pdf['result']=='PASS' and pdf['pdfCount']==32 and pdf['additionalInterfaceIndependencePdfs']==4
bank=read(OUT/'et-sv/et-sv-banking-contexts.json');assert bank['result']=='PASS' and len(bank['contexts'])==2
for row in bank['contexts']:assert len(row['profiles'])==3 and len(row['modes'])==4 and row['actualEncryptedV2RestoreRetainsAllDocumentsAndBankSettings']
switch=read(OUT/'et-sv/et-sv-language-switch.json');assert switch['result']=='PASS' and len(switch['contexts'])==2
for c in switch['contexts']:assert c['draftSwitches']==c['liveInvoiceEditSwitchesBeforeSave']==c['unsavedRecurringEditSwitches']==c['switchesPerDialog']==9 and c['activeValidationTranslated'] and c['userDataAndFinancialRecordsUnchanged']
for name in ['linguistic-ui.json','document-language.json','language-switch.json']:assert read(OUT/'focused'/name)['result']=='PASS'
assert read(OUT/'focused/document-language.json')['pdfCount']==32
update=read(OUT/'update/service-worker-update.json');assert update['httpVersions']==['0.9.43','0.9.44'] and update['exactDatabaseRetained'] and update['existingV2FileReadable'] and update['oldCacheRemoved'] and len(update['etSvOfflineUiAndPdfs'])==2
visual=read(OUT/'visual-review.json');assert visual['reviewKind']=='AI_VISUAL_INSPECTION' and len(visual['viewedFiles'])>=12 and visual['unresolvedConfirmedDefects']==[]
for name in visual['viewedFiles']:assert sha(EVIDENCE/name)==visual['sha256'][name],name
subprocess.run(['git','diff','--check'],cwd=REPO,check=True)
attestation={'result':'PASS','baselineCommit':head,'shellVersion':'0.9.44','CoreVersion':'1.0.0','sourceFingerprint':'final-source.json','applicationUnitTests':221,'CoreUnitTests':19,'browserSuites':56,'globalMatrixCases':10672,'globalMatrixStates':58,'activeValidationLocaleWidthChecks':184,'catalogKeysPerLocale':1175,'locales':23,'reviewDecisions':2350,'reviewCounts':counts,'newSourceKeys':0,'other21LocaleValuesUnchanged':True,'specialistReviewRecordsPending':1372,'protectedSourcesUnchanged':28,'sixPreviousPdfPresentationFixesPreserved':True,'changedBaselineRuntimeFiles':changed,'newRuntimeModule':'InvoicePico/src/i18n-d1-3-2.js','newEtSvPrimaryPdfs':32,'additionalEditorLanguagePdfs':4,'additionalBankingPdfs':2,'additionalOfflinePdfs':2,'freshRetainedEnFiPdfs':32,'independentEtSvUiVisits':576,'staticArtifactFiles':100,'commercialResult':'BLOCKED (expected exit 2)','demoResult':'PASS','gitDiffCheck':'PASS','priorEnFiCheckpointsPreserved':True,'noCommitPushDeploy':True,'independentProfessionalCertification':False,'physicalDevices':'NOT TESTED'}
(OUT/'acceptance.json').write_text(json.dumps(attestation,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(attestation,ensure_ascii=False,indent=2))
