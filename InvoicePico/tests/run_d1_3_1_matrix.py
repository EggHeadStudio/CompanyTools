"""Run every discovered current state, all 23 locales and all eight widths.

Disjoint route groups use the existing complete detection loop unchanged.
Final acceptance rejects missing groups, duplicate states or changed runtime.
"""
import concurrent.futures,hashlib,json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];REPO=ROOT.parent
BATCH=os.environ.get('INVOICEPICO_ACCEPTANCE_BATCH','d1_3_1');assert BATCH in ['d1_3_1','d1_3_2','d1_4_1'];OUT=ROOT/f'docs/evidence/{BATCH}/final/matrix';OUT.mkdir(parents=True,exist_ok=True)
routes=json.loads((OUT.parent/'matrix-routes.json').read_text(encoding='utf-8'))
assert len(routes)==len(set(routes))
files=list((ROOT/'src').rglob('*.js'))+list((REPO/'CompanyToolsCore/src').rglob('*.js'))+[ROOT/'styles.css',ROOT/'sw.js',ROOT/'tests/browser_i18n_coverage.py',ROOT/'tests/ux_controls.py']
fingerprint={str(p.relative_to(REPO)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
resume='--resume-failed' in sys.argv
if resume:assert json.loads((OUT/'source.json').read_text())==fingerprint,'Runtime changed; rerun the complete matrix'
else:(OUT/'source.json').write_text(json.dumps(fingerprint,indent=2),encoding='utf-8')
groups=[routes[i::3] for i in range(3)]
def run(index):
 group=groups[index];directory=OUT/f'group-{index}';directory.mkdir(exist_ok=True)
 if resume and (directory/'result.json').exists():
  result=json.loads((directory/'result.json').read_text())
  if result['exitCode']==0:return result
 env=os.environ.copy();env.pop('INVOICEPICO_I18N_ROUTE_LIST',None)
 env.update({'INVOICEPICO_I18N_ONLY_ROUTES':','.join(group),'INVOICEPICO_I18N_OUTPUT':str(directory),'INVOICEPICO_TEST_URL':'http://127.0.0.1:8766/InvoicePico/'})
 start=time.perf_counter();print('START matrix group',index,len(group),'states',flush=True)
 with (directory/'browser.log').open('w',encoding='utf-8') as log:
  result=subprocess.run([sys.executable,'-X','utf8','-u',str(ROOT/'tests/browser_i18n_coverage.py')],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
 entry={'group':index,'routes':group,'exitCode':result.returncode,'seconds':round(time.perf_counter()-start,1)}
 (directory/'result.json').write_text(json.dumps(entry,indent=2),encoding='utf-8');print('END matrix group',index,result.returncode,flush=True);return entry
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:results=list(pool.map(run,range(3)))
(OUT/'results.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
assert all(r['exitCode']==0 for r in results),'Matrix group failed; inspect retained exact findings'
assert fingerprint=={str(p.relative_to(REPO)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},'Runtime changed during acceptance'
reports=[json.loads((OUT/f'group-{i}/I18N_SOURCE_AUDIT.json').read_text(encoding='utf-8')) for i in range(3)]
seen=[r for report in reports for r in report['screens']]
assert len(seen)==len(set(seen)) and set(seen)==set(routes)
for report in reports:
 for key in ['untranslatedCandidatesByScreenAndLocale','untranslatedAttributesByScreenAndLocale','untranslatedOptionsByScreenAndLocale','layoutCollisions','overflow','pageErrors']:assert not report[key],(key,report[key])
 for key in ['missingCatalogKeys','emptyTranslationKeys','placeholderMismatches','corruptCatalogValues']:assert not any(report[key].values()),key
 assert report['localeCount']==23 and report['widths']==[320,375,390,430,768,1024,1440,1920]
summary={'result':'PASS','states':len(seen),'locales':23,'widths':reports[0]['widths'],'actualCombinations':sum(r['responsiveMatrixCombinations'] for r in reports),'optionTranslationChecks':sum(r['optionTranslationChecks'] for r in reports),'keysPerLocale':reports[0]['catalogKeysPerLocale'],'groups':results,'unsavedDraftAndFinancialDataPreserved':all(r['unsavedDraftAndFinancialDataPreserved'] for r in reports),'activeStorageFailureRestorations':sum(r['activeStorageFailureRestorations'] for r in reports),'detection':'Existing exact text/attribute/option/layout/overflow gates; no new exclusions'}
assert summary['actualCombinations']==len(routes)*23*8
summary['activeValidationLocaleWidthChecks']=sum(r['activeValidationLocaleWidthChecks'] for r in reports)
assert summary['activeValidationLocaleWidthChecks']==23*8
(OUT/'acceptance.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print('PASS complete current matrix',summary['actualCombinations'],flush=True)
