"""Independent final attestation. Never manufacture a pass from partial evidence."""
import collections,hashlib,json,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];REPO=ROOT.parent;OUT=ROOT/'docs/evidence/d1_3_1/final';EVIDENCE=OUT.parent
read=lambda path:json.loads(path.read_text(encoding='utf-8'))
source=read(OUT/'final-source.json')
assert all(hashlib.sha256((REPO/name).read_bytes()).hexdigest()==sha for name,sha in source['files'].items()),'Source changed after acceptance'
results=read(OUT/'regression-results.json');assert len(results)==53 and len({r['script'] for r in results})==53
helper_sha=hashlib.sha256(b''.join((ROOT/'tests'/name).read_bytes() for name in ['ux_controls.py','reviewed_i18n_lookup.mjs','reviewed_translation_expectations.mjs','d1_3_1_browser_support.py'])).hexdigest()
for result in results:
 assert result['exitCode']==0,result
 assert result['testSha256']==hashlib.sha256((ROOT/'tests'/result['script']).read_bytes()).hexdigest(),result['script']
 assert result['helperSha256']==helper_sha,result['script']
static=read(OUT/'unit-static-results.json');assert len(static)==4 and all(s['exitCode']==0 for s in static)
def unit_count(name):
 text=(OUT/name).read_text(encoding='utf-8');tests=int(re.search(r'(?:ℹ |# )tests (\d+)',text).group(1));assert re.search(r'(?:ℹ |# )fail 0\b',text);return tests
app_tests=unit_count('application-unit.log');core_tests=unit_count('Core-unit.log');assert app_tests==215 and core_tests==19
matrix=read(OUT/'matrix/acceptance.json');assert matrix['result']=='PASS' and matrix['states']==58 and matrix['locales']==23 and matrix['actualCombinations']==10672 and matrix['activeValidationLocaleWidthChecks']==184
assert set(matrix['keysPerLocale'].values())=={1175} and matrix['widths']==[320,375,390,430,768,1024,1440,1920]
matrix_source=read(OUT/'matrix/source.json');assert all(hashlib.sha256((REPO/name).read_bytes()).hexdigest()==sha for name,sha in matrix_source.items())
review=read(EVIDENCE/'translation-review.json');assert review['sourceKeys']==1175 and len(review['entries'])==2350 and len({r['id'] for r in review['entries']})==2350
assert all(r['status']!='PENDING' for r in review['entries'])
counts={locale:dict(collections.Counter(e['linguisticDecision'] for e in review['entries'] if e['locale']==locale)) for locale in ['en','fi']};assert counts=={'en':{'REVIEWED_UNCHANGED':1059,'CORRECTED':112,'ADDED_REVIEWED':4},'fi':{'REVIEWED_UNCHANGED':820,'CORRECTED':351,'ADDED_REVIEWED':4}}
assert sum(e['specialistReviewRequired'] for e in review['entries'])==732
for locale in ['en','fi']:
 checkpoint=read(OUT/('checkpoint-'+locale+'.json'));assert checkpoint['sourceKeys']==1175 and checkpoint['locales']==[locale]
 assert len(checkpoint['entries'])==1175 and checkpoint['newKeys']==checkpoint['changedReviews']==[]
 assert all(entry['status']!='PENDING' for entry in checkpoint['entries'])
protected=read(OUT/'protected-source.json');assert len(protected)==28 and sum(p['unchanged'] for p in protected)==27
assert all(p['unchanged'] or p['file']=='InvoicePico/src/pdf.js' and p['presentationOnlyPdfFix'] for p in protected)
baseline=read(EVIDENCE/'baseline/source.json');permitted={'InvoicePico/src/app-config.js','InvoicePico/src/app.js','InvoicePico/src/i18n.js','InvoicePico/src/pdf.js','InvoicePico/styles.css','InvoicePico/sw.js','InvoicePico/package.json'}
changed=[name for name,sha in baseline.items() if hashlib.sha256((REPO/name).read_bytes()).hexdigest()!=sha];assert set(changed)==permitted,changed
gates=read(OUT/'release-gates.json');assert gates['commercial']['exitCode']==2 and gates['demo']['exitCode']==gates['artifact']['exitCode']==0
pdf=read(OUT/'focused/document-language.json');assert pdf['result']=='PASS' and pdf['pdfCount']==32
ui=read(OUT/'focused/linguistic-ui.json');assert ui['result']=='PASS' and ui['visits']==576
switch=read(OUT/'focused/language-switch.json');assert switch['result']=='PASS' and len(switch['contexts'])==2
for context in switch['contexts']:assert context['activeValidationTranslated'] and context['nonEurChartSwitches']==4 and context['sourceLinkSwitchChecks']==8 and context['settingsPlanCaptionChecks']==2 and context['userDataAndFinancialRecordsUnchanged']
copy_proof=read(OUT/'app-copy-only-proof.json');assert copy_proof['result']=='PASS' and copy_proof['inlineFinancialLogicUnchanged'] and len(copy_proof['exactParagraphReplacements'])==2 and len(copy_proof['exactContextReplacements'])==6
assert copy_proof['finalWholeFileSha256']==hashlib.sha256((ROOT/'src/app.js').read_text(encoding='utf-8').encode()).hexdigest()
visual=read(OUT/'visual-review.json');assert visual['reviewKind']=='AI_VISUAL_INSPECTION' and len(visual['viewedFiles'])>=12 and visual['unresolvedConfirmedDefects']==[]
for name in visual['viewedFiles']:
 assert (EVIDENCE/name).is_file(),name
 assert hashlib.sha256((EVIDENCE/name).read_bytes()).hexdigest()==visual['sha256'][name],name
subprocess.run(['git','diff','--check'],cwd=REPO,check=True)
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip();assert head==source['baselineCommit']=='ed06bb617991cc8bf261d58acda9d3c851192ec2'
attestation={'result':'PASS','baselineCommit':head,'shellVersion':'0.9.43','CoreVersion':'1.0.0','sourceFingerprint':'final-source.json','applicationUnitTests':app_tests,'CoreUnitTests':core_tests,'browserSuites':len(results),'globalMatrixCases':matrix['actualCombinations'],'globalMatrixStates':matrix['states'],'activeValidationLocaleWidthChecks':matrix['activeValidationLocaleWidthChecks'],'catalogKeysPerLocale':1175,'locales':23,'reviewDecisions':2350,'reviewCounts':counts,'specialistReviewRecordsPending':732,'protectedSourcesUnchanged':27,'exactPdfPresentationFixes':6,'changedBaselineRuntimeFiles':changed,'newRuntimeModule':'InvoicePico/src/i18n-d1-3-1.js','newENFIPdfChecks':pdf['pdfCount'],'independentENFIUIVisits':ui['visits'],'staticArtifactFiles':gates['artifact']['fileCount'],'commercialResult':'BLOCKED (expected exit 2)','demoResult':'PASS','gitDiffCheck':'PASS','noCommitPushDeploy':True,'independentProfessionalCertification':False,'physicalDevices':'NOT TESTED'}
(OUT/'acceptance.json').write_text(json.dumps(attestation,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(attestation,ensure_ascii=False,indent=2))
