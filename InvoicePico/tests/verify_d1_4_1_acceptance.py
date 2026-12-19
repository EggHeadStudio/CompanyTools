"""Reject partial, stale or misleading D141 acceptance; no historical counts reused."""
import hashlib,json,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];REPO=ROOT.parent;E=ROOT/'docs/evidence/d1_4_1';OUT=E/'final'
read=lambda p:json.loads(p.read_text(encoding='utf-8'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
source=read(OUT/'final-source.json');baseline=read(E/'baseline/facts.json');head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip();assert head==source['baselineCommit']==baseline['head']
assert all(sha(REPO/name)==digest for name,digest in source['files'].items()),'Runtime changed after acceptance'
assert 'scripts/display-metadata.mjs' in source['files']
results=read(OUT/'regression-results.json');assert len(results)==len({r['script'] for r in results})==57
helpers=['ux_controls.py','reviewed_i18n_lookup.mjs','reviewed_translation_expectations.mjs','d1_3_1_browser_support.py','d1_3_2_browser_support.py','d1_3_2_banking_contexts.py'];helper_sha=hashlib.sha256(b''.join((ROOT/'tests'/name).read_bytes() for name in helpers)).hexdigest()
for row in results:
 assert row['exitCode']==0,row
 assert row['testSha256']==sha(ROOT/'tests'/row['script']),row['script']
 assert row['helperSha256']==helper_sha,row['script']
static=read(OUT/'unit-static-results.json');assert len(static)==4 and all(s['exitCode']==0 for s in static)
def unit_count(name):
 text=(OUT/name).read_text(encoding='utf-8');assert re.search(r'(?:ℹ |# )fail 0\b',text);return int(re.search(r'(?:ℹ |# )tests (\d+)',text).group(1))
assert unit_count('application-unit.log')==227 and unit_count('Core-unit.log')==19
matrix=read(OUT/'matrix/acceptance.json');assert matrix['result']=='PASS' and matrix['states']==59 and matrix['locales']==23 and matrix['actualCombinations']==10856 and matrix['activeValidationLocaleWidthChecks']==184;assert set(matrix['keysPerLocale'].values())=={1179}
old_routes=read(ROOT/'docs/evidence/d1_3_2/final/matrix-routes.json');routes=read(OUT/'matrix-routes.json');assert set(routes)==set(old_routes)|{'/app/settings#payment-setup'}
assert all(sha(REPO/name)==digest for name,digest in read(OUT/'matrix/source.json').items())
for name,digest in baseline['priorReviewHashes'].items():assert sha(REPO/name)==digest,'Historical review changed: '+name
cp=read(E/'checkpoint-reconciliation.json');assert cp['result']=='PASS' and cp['priorFourCheckpointsBytePreserved']
for locale in ['en','fi','et','sv']:
 assert cp['locales'][locale]['records']==1179 and cp['locales'][locale]['pending']==0 and cp['locales'][locale]['existingTranslationsChanged']==0 and cp['locales'][locale]['secondReconciliationStable']
 target=OUT/f'checkpoint-{locale}.json';run=subprocess.run(['node',str(REPO/'scripts/audit-localization-quality.mjs'),'--locales='+locale,'--checkpoint='+str(E/f'review-checkpoint-{locale}.json'),'--out='+str(target)],cwd=REPO,capture_output=True,text=True);assert run.returncode==0,run.stderr;current=read(target);assert len(current['entries'])==1179 and current['newKeys']==current['changedReviews']==[] and all(e['status']!='PENDING' for e in current['entries'])
protected=read(OUT/'protected-source.json');assert len(protected)==28 and all(e['unchanged'] for e in protected)
stable=read(E/'stable-identities.json');assert all(e['baseline']==e['current']==sha(REPO/e['file']) for e in stable['protectedSources'])
product=read(OUT/'product-ux/acceptance.json');assert product['result']=='PASS';r=product['results'];assert len(r['tiers'])==3 and len(r['banking'])==4 and r['responsive']['visits']==1008 and r['responsive']['darkAndLightPaymentSettings'];assert r['syntheticBrand']['actualRenderedNavigationHelpAndPdfChanged'] and r['ordinaryJourney']['validSearchablePdfDownloaded'] and r['existingAndRestored']['v2ActuallyVerifiedAndRestored']
assert len(list((OUT/'product-ux').glob('*.pdf')))==6
update=read(OUT/'update/service-worker-update.json');assert update['httpVersions']==['0.9.44','0.9.45'] and update['newRuntime']=={'version':'0.9.45','keys':1179};assert update['exactDatabaseRetained'] and update['existingV2FileReadable'] and update['oldCacheRemoved'] and len(update['etSvOfflineUiAndPdfs'])==2
assert update['newPaymentExplanationsOffline'] and update['correctedTierClaimsOffline']
gates=read(OUT/'release-gates.json');assert gates['commercial']['exitCode']==2 and gates['commercial']['result']['commercialRelease']=='BLOCKED';assert gates['demo']['exitCode']==gates['artifact']['exitCode']==0
visual=read(OUT/'visual-review.json');assert visual['actuallyViewed'] and len(visual['files'])>=10
for row in visual['files']:assert row['sha256']==sha(E/row['file'])
diff=subprocess.run(['git','diff','--check'],cwd=REPO,capture_output=True,text=True);assert diff.returncode==0,diff.stdout+diff.stderr
acceptance={'result':'PASS','baselineCommit':head,'shellVersion':'0.9.45','CoreVersion':'1.0.0','applicationTests':227,'CoreTests':19,'browserSuites':57,'matrixStates':59,'matrixCases':10856,'activeValidationCases':184,'keysPerLocale':1179,'locales':23,'newKeys':4,'newTranslations':92,'existingTranslationsChanged':0,'protectedSourcesUnchanged':28,'directProductUiVisits':1008,'newProductPdfs':6,'artifactFiles':gates['artifact']['fileCount'],'commercial':'BLOCKED','demo':'PASS','physicalDevices':'NOT TESTED','independentSpecialistApproval':'PENDING','noCommitPushDeploy':True}
(OUT/'acceptance.json').write_text(json.dumps(acceptance,indent=2),encoding='utf-8');print(json.dumps(acceptance,indent=2))
