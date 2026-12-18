"""All discovered states, same existing matrix assertions, two disjoint processes."""
import concurrent.futures, hashlib, json, os, subprocess, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidence/d1_1';REPO=ROOT.parent
runtime=json.loads((OUT/'final-source.json').read_text(encoding='utf-8'))['files']
def unchanged():return all(hashlib.sha256((REPO/n).read_bytes()).hexdigest()==v for n,v in runtime.items())
assert unchanged()
env=os.environ.copy();env['INVOICEPICO_I18N_OUTPUT']=str(OUT/'global-discovery');env['INVOICEPICO_I18N_ROUTE_LIST']=str(OUT/'global-routes.json');env.pop('INVOICEPICO_I18N_ONLY_ROUTES',None)
script=ROOT/'tests/browser_i18n_coverage.py';run=subprocess.run([sys.executable,'-X','utf8','-u',str(script)],cwd=ROOT,env=env,capture_output=True,text=True,encoding='utf-8',errors='replace')
(OUT/'global-discovery.log').write_text(run.stdout+'\n'+run.stderr,encoding='utf-8');assert run.returncode==0
routes=json.loads((OUT/'global-routes.json').read_text());assert len(routes)==len(set(routes))
def group(index):
 selected=routes[index::2];group_env=env.copy();group_env.pop('INVOICEPICO_I18N_ROUTE_LIST');group_env['INVOICEPICO_I18N_ONLY_ROUTES']=','.join(selected);group_env['INVOICEPICO_I18N_OUTPUT']=str(OUT/f'global-group-{index+1}')
 start=time.perf_counter();print('START matrix group',index+1,len(selected),'states',flush=True)
 result=subprocess.run([sys.executable,'-X','utf8','-u',str(script)],cwd=ROOT,env=group_env,capture_output=True,text=True,encoding='utf-8',errors='replace');(OUT/f'global-group-{index+1}.log').write_text(result.stdout+'\n'+result.stderr,encoding='utf-8')
 print('END matrix group',index+1,result.returncode,flush=True)
 return {'group':index+1,'routes':selected,'exitCode':result.returncode,'seconds':round(time.perf_counter()-start,1)}
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(group,range(2)))
(OUT/'global-groups.json').write_text(json.dumps({'results':results,'runtimeUnchanged':unchanged(),'coverageHarnessSha256':hashlib.sha256(script.read_bytes()).hexdigest()},indent=2),encoding='utf-8')
reports=[json.loads((OUT/f'global-group-{i}/I18N_SOURCE_AUDIT.json').read_text(encoding='utf-8')) for i in [1,2]]
merged=dict(reports[0]);dict_fields=['screens','untranslatedCandidatesByScreenAndLocale','untranslatedAttributesByScreenAndLocale','untranslatedOptionsByScreenAndLocale'];list_fields=['overflow','representativeScreenshots','pageErrors','layoutCollisions']
for key in reports[0]:
 if key in dict_fields:merged[key]={k:v for r in reports for k,v in r[key].items()}
 elif key in list_fields:merged[key]=[v for r in reports for v in r[key]]
 elif key in ['responsiveMatrixCombinations','optionTranslationChecks','activeStorageFailureRestorations']:merged[key]=sum(r[key] for r in reports)
 else:assert reports[0][key]==reports[1][key],key
assert set(merged['screens'])==set(routes)
assert sum(len(r['screens']) for r in reports)==len(routes)
assert merged['responsiveMatrixCombinations']==len(routes)*len(merged['widths'])*merged['localeCount']
merged['executionGroups']='../global-groups.json';target=OUT/'global';target.mkdir(exist_ok=True);(target/'I18N_SOURCE_AUDIT.json').write_text(json.dumps(merged,ensure_ascii=False,indent=2),encoding='utf-8')
assert unchanged(),'Runtime changed during matrix'
assert all(r['exitCode']==0 for r in results),'Matrix group failed; retain complete findings and logs'
print('PASS global matrix:',len(routes),'states;',merged['responsiveMatrixCombinations'],'combinations;',merged['optionTranslationChecks'],'option checks',flush=True)
