"""Final fail-closed attestation for the focused status/payment UX release."""
import datetime,hashlib,json,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];REPO=ROOT.parent;OUT=ROOT/'docs/evidence/invoice-payment-status-ux'
def read(name):return json.loads((OUT/name).read_text(encoding='utf-8'))
source=read('final-source.json');assert all(hashlib.sha256((REPO/n).read_bytes()).hexdigest()==v for n,v in source['files'].items())
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()==source['baselineCommit']
units=read('unit-static-results.json');assert len(units)==4 and all(e['exitCode']==0 for e in units)
def count(gate):
 values=[int(m[1]) for line in next(e['summary'] for e in units if e['gate']==gate) if (m:=re.search(r'\btests\s+(\d+)\s*$',line))];assert len(values)==1;return values[0]
assert count('application unit')==198 and count('Core unit')==19
assert read('python-syntax-results.json')['exitCode']==0
quiet=read('focused/performance-product.json');assert len(quiet['runs'])==3
assert all(not r['ocrAssetsWithoutOcrUse'] and r['editorDomPreservedOnLanguageChange'] for r in quiet['runs'])
browser=read('regression-results.json');assert len(browser)==45 and len({e['script'] for e in browser})==45 and all(e['exitCode']==0 for e in browser)
matrix=read('matrix/I18N_SOURCE_AUDIT.json');assert matrix['localeCount']==23 and matrix['sourceKeyCount']==1168 and set(matrix['catalogKeysPerLocale'].values())=={1168}
assert matrix['responsiveMatrixCombinations']==552 and matrix['widths']==[320,375,390,430,768,1024,1440,1920]
assert set(matrix['screens'])=={'/app/doc/invoice','/app/doc/invoice#payment-summary','/app/doc/invoice#payment-modal'}
def empty(v):return all(empty(x) for x in v.values()) if isinstance(v,dict) else not v
for key in ['missingCatalogKeys','emptyTranslationKeys','placeholderMismatches','corruptCatalogValues','untranslatedCandidatesByScreenAndLocale','untranslatedAttributesByScreenAndLocale','untranslatedOptionsByScreenAndLocale','overflow','layoutCollisions','pageErrors']:assert empty(matrix[key]),key
assert matrix['unsavedDraftAndFinancialDataPreserved']
focused=read('focused-browser.json');cases=[r for r in focused if 'tier' in r];assert len(cases)==6 and {(r['tier'],r['touch']) for r in cases}=={(t,b) for t in ['simple','advanced','entrepreneur'] for b in [False,True]}
assert all(r['statusCases']==13 and r['locales']==23 and r['remainingMinorUnits']==75050 and r['paidMinorUnits']==100050 and not r['duplicateEvents'] and r['snapshotsUnchanged'] and not r['pageErrors'] for r in cases)
assert focused[-1]['staleTwoTabReviewRejected'] and focused[-1]['editedFieldsRetained'] and focused[-1]['retryExactlyOneEvent']
protected=read('protected-source.json');assert len(protected)==28 and all(e['unchanged'] for e in protected)
for entry in protected:
 data=(REPO/entry['file']).read_bytes()
 if '/assets/' not in entry['file']:data=data.replace(b'\r\n',b'\n')
 assert hashlib.sha256(data).hexdigest()==entry['sha256']
gates=read('release-gates.json');assert gates['commercial']['exitCode']==2 and gates['commercial']['result']['commercialRelease']=='BLOCKED'
assert gates['demo']['exitCode']==0 and gates['artifact']['exitCode']==0 and gates['artifact']['fileCount']==96
subprocess.run(['git','diff','--check'],cwd=REPO,capture_output=True,check=True)
report={'status':'PASS - focused invoice status and payment entry UX','atUtc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'baselineCommit':source['baselineCommit'],'runtimeFingerprint':'final-source.json','applicationTests':198,'coreTests':19,'browserSuites':45,'statusScenarios':13,'tierDeviceContexts':6,'dialogLocaleContexts':138,'affectedMatrixCombinations':552,'optionChecks':matrix['optionTranslationChecks'],'locales':23,'keysPerLocale':1168,'originalInvoiceSnapshotsUnchanged':True,'existingFinancialAndStorageModulesUnchanged':28,'encryptedBackupVersions':[1,2],'offlinePublishedPathAndUpdate':'PASS','commercialRelease':'BLOCKED','artifactFiles':96,'notTested':['Physical iOS/Android and device keyboards','Actual bank/provider verification','Native assistive technology or physical print/file UI'],'noCommitOrPush':True,'D1_2Started':False}
(OUT/'final-attestation.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report,indent=2))
