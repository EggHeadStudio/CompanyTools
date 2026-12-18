"""Fail closed when any final D.1.1 result or protected-source proof is incomplete."""
import datetime,hashlib,json,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];REPO=ROOT.parent;OUT=ROOT/'docs/evidence/d1_1'
def read(name):return json.loads((OUT/name).read_text(encoding='utf-8'))
source=read('final-source.json');assert len(source['files'])==62
assert all(hashlib.sha256((REPO/n).read_bytes()).hexdigest()==v for n,v in source['files'].items())
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()==source['baselineCommit']
units=read('unit-static-results.json');assert len(units)==4 and all(e['exitCode']==0 for e in units)
def count(gate):
 lines=next(e['summary'] for e in units if e['gate']==gate)
 values=[int(m[1]) for line in lines if (m:=re.search(r'\btests\s+(\d+)\s*$',line))]
 assert len(values)==1;return values[0]
assert count('application unit')==181 and count('Core unit')==19
regression=read('regression-results.json');assert len(regression)==37 and len({e['script'] for e in regression})==37 and all(e['exitCode']==0 for e in regression)
focused=read('focused-results.json');assert len(focused)==7 and len({e['script'] for e in focused})==7 and all(e['exitCode']==0 for e in focused)
matrix=read('global/I18N_SOURCE_AUDIT.json');groups=read('global-groups.json');assert groups['runtimeUnchanged'] and all(e['exitCode']==0 for e in groups['results'])
assert matrix['localeCount']==23 and matrix['sourceKeyCount']==1167 and len(matrix['screens'])==50
assert matrix['responsiveMatrixCombinations']==9200 and matrix['widths']==[320,375,390,430,768,1024,1440,1920]
assert set(matrix['catalogKeysPerLocale'].values())=={1167} and matrix['unsavedDraftAndFinancialDataPreserved']
def empty(value):return all(empty(v) for v in value.values()) if isinstance(value,dict) else not value
for key in ['missingCatalogKeys','emptyTranslationKeys','placeholderMismatches','corruptCatalogValues','untranslatedCandidatesByScreenAndLocale','untranslatedAttributesByScreenAndLocale','untranslatedOptionsByScreenAndLocale','overflow','layoutCollisions','pageErrors']:assert empty(matrix[key]),key
if matrix.get('activeStorageFailureRestorations')!=8:
 # Original final run is supplemented by the explicitly stricter one-state run.
 # A fresh full run of the current harness instead records eight restorations.
 supplement=read('global-storage-active/I18N_SOURCE_AUDIT.json');assert supplement['responsiveMatrixCombinations']==184 and list(supplement['screens'])==['/app/settings#storage-failure']
 for key in ['missingCatalogKeys','emptyTranslationKeys','placeholderMismatches','corruptCatalogValues','untranslatedCandidatesByScreenAndLocale','untranslatedAttributesByScreenAndLocale','untranslatedOptionsByScreenAndLocale','overflow','layoutCollisions','pageErrors']:assert empty(supplement[key]),key
 assert matrix['supplementalConditionalVerification']['exitCode']==0
assert set(json.loads((OUT/'global-routes.json').read_text()))==set(matrix['screens'])
keys=json.loads(subprocess.check_output(['node','--input-type=module','-e',"import {TRANSLATION_SOURCE_KEYS as K} from './src/i18n.js';console.log(JSON.stringify(K))"],cwd=ROOT,text=True,encoding='utf-8'))
assert all(set(catalog)<=set(keys) for catalog in read('baseline-catalogs.json').values())
protected=read('protected-source.json');assert len(protected)==28 and all(e['unchanged'] for e in protected)
for entry in protected:
 data=(REPO/entry['file']).read_bytes()
 if not entry['binary']:data=data.replace(b'\r\n',b'\n')
 assert hashlib.sha256(data).hexdigest()==entry['sha256Normalized']
gates=read('release-gates.json');assert gates['commercial']['exitCode']==2 and gates['commercial']['result']['commercialRelease']=='BLOCKED'
assert gates['demo']['exitCode']==0 and gates['artifact']['exitCode']==0 and gates['artifact']['fileCount']==94 and not gates['artifact']['evidenceIncluded']
journeys=read('user-journeys.json');assert len(journeys)==4 and all(set('ABCDEF')<=set(j) and j['D']['summary']['outstandingMinorUnits']==12590 for j in journeys)
exact=read('exact-rendering.json');assert not exact['pageErrors'] and len(exact['financialDialogSwitching'])==4 and len(exact['explicitDiscardConfirmations'])==4
conditional=read('conditional-actions.json');assert {x['touch'] for x in conditional if x.get('reloadStoredWorkspace')}=={True,False}
assert len([x for x in conditional if x.get('everyPageReachable') and x['previewPages']==4])==2
ocr=read('ocr-image-actions.json');assert ocr['actualBundledOcrExtractedEmail'] and ocr['actualRetryExtractedEmail'] and not ocr['pageErrors']
performance=read('performance-product.json');assert len(performance['runs'])==3 and all(not r['ocrAssetsWithoutOcrUse'] and r['editorDomPreservedOnLanguageChange'] for r in performance['runs'])
coverage=read('control-coverage-summary.json');assert coverage['renderedTierStateWidths']==272 and coverage['distinctRenderedStates']==46 and coverage['rawRenderedOccurrences']>=10700
assert coverage['runtime']=={n:hashlib.sha256((ROOT/'src'/n).read_bytes()).hexdigest() for n in ['app.js','i18n.js','i18n-a3-2.js']}
assert set(['preview-zoom','preview-page','reload-stored-workspace','retry-storage-startup','retry-ocr','rotate-scan','capture-camera'])<=set(coverage['activatedActionKinds'])
subprocess.run(['git','diff','--check'],cwd=REPO,check=True,capture_output=True)
report={'status':'PASS - scoped D.1.1 local engineering acceptance','atUtc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'baselineCommit':source['baselineCommit'],'runtimeFingerprint':'final-source.json','applicationTests':181,'coreTests':19,'existingBrowserSuites':37,'focusedBrowserSuites':7,'matrixStates':50,'matrixCombinations':9200,'optionChecks':matrix['optionTranslationChecks'],'locales':23,'keysPerLocale':1167,'protectedFilesUnchanged':28,'commercialRelease':'BLOCKED','artifactFiles':94,'artifactIncludesEvidence':False,'controlInventory':{k:coverage[k] for k in ['rawRenderedOccurrences','renderedTierStateWidths','distinctRenderedStates','activatedActionKinds','unactivatedHandlers']},'performanceMediansMs':performance['medianMs'],'notTested':['Physical iOS/Android and device keyboard','Physical camera and bank/print acceptance','Native screen reader','Firefox/WebKit binaries unavailable','Native browser-UI zoom; CDP scale/reflow recorded separately','Live hosting/provider/paid-account/commercial acceptance'],'noCommitOrPush':True}
(OUT/'final-attestation.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report,indent=2))
