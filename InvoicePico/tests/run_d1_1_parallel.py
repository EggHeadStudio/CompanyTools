"""Final-source full acceptance, independent suites in three workers.

No assertion changes or shared browser profiles. Historical evidence is captured
and restored once by this parent, so concurrent per-suite restoration cannot
overwrite another test's output. Performance suites execute after the workers.
"""
import ast, concurrent.futures, hashlib, json, os, subprocess, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];REPO=ROOT.parent;OUT=ROOT/'docs/evidence/d1_1';OUT.mkdir(parents=True,exist_ok=True)
tree=ast.parse((ROOT/'tests/run_c4_acceptance.py').read_text(encoding='utf-8'))
SCRIPTS=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='SCRIPTS' for t in n.targets))+['browser_d1_demo_safety.py']
files=list((REPO/'CompanyToolsCore/src').rglob('*.js'))+list((ROOT/'src').rglob('*.js'))+[ROOT/'styles.css',ROOT/'sw.js',ROOT/'index.html',ROOT/'manifest.webmanifest',REPO/'scripts/build-static.mjs',REPO/'scripts/commercial-readiness.mjs',REPO/'scripts/check-commercial-readiness.mjs',REPO/'.github/workflows/deploy.yml']
fingerprints={str(p.relative_to(REPO)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
source=OUT/'final-source.json';source.write_text(json.dumps({'baselineCommit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip(),'files':fingerprints},indent=2))
env=os.environ.copy();env.update({'C3_MEASURE_LABEL':'current','C3_MEASURE_OUTPUT':'docs/evidence/d1_1','INVOICEPICO_UPDATE_OUTPUT':str(OUT/'update'),'PYTHONPATH':str(ROOT/'tests/d11_instrumentation'),'D11_CONTROL_TRACE':str(OUT/'control-traces-final')});env.setdefault('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
tracked=subprocess.check_output(['git','ls-files','InvoicePico/docs/evidence','InvoicePico/docs/i18n-visual-checks'],cwd=REPO,text=True).splitlines();original={name:(REPO/name).read_bytes() for name in tracked if (REPO/name).is_file()};results=[]
def run(script):
 index=SCRIPTS.index(script)+1;started=time.perf_counter();print(f'[{index}/37] START {script}',flush=True);suite_env=env.copy()
 if 'performance' in script or 'measure' in script:suite_env.pop('D11_CONTROL_TRACE',None)
 r=subprocess.run([sys.executable,'-X','utf8','-u',str(ROOT/'tests'/script)],cwd=ROOT,env=suite_env,capture_output=True,text=True,encoding='utf-8',errors='replace')
 log=OUT/'logs'/f'{index:02d}-{script}.log';log.parent.mkdir(exist_ok=True);log.write_text(r.stdout+'\n'+r.stderr,encoding='utf-8')
 entry={'index':index,'script':script,'exitCode':r.returncode,'seconds':round(time.perf_counter()-started,1),'sourceFingerprint':'final-source.json'}
 print(f'[{index}/37] {"PASS" if r.returncode==0 else "FAIL"} {script} ({entry["seconds"]} s)',flush=True)
 if r.returncode:print((r.stdout+'\n'+r.stderr)[-5000:],flush=True)
 return entry
def persist():
 (OUT/'regression-results.json').write_text(json.dumps(sorted(results,key=lambda r:r['index']),indent=2),encoding='utf-8')
try:
 parallel=[s for s in SCRIPTS if 'performance' not in s and 'measure' not in s]
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
  futures=[pool.submit(run,s) for s in parallel]
  for future in concurrent.futures.as_completed(futures):results.append(future.result());persist()
 for script in SCRIPTS:
  if script not in parallel:results.append(run(script));persist()
 assert all(hashlib.sha256((REPO/name).read_bytes()).hexdigest()==digest for name,digest in fingerprints.items()),'Runtime changed during final acceptance'
 assert len(results)==37 and all(r['exitCode']==0 for r in results),'One or more full acceptance suites failed; retain logs and fix'
 print('PASS all 37 final-source suites; parallel independent profiles, sequential measurements',flush=True)
finally:
 copies=[]
 for name,before in original.items():
  file=REPO/name
  if not name.startswith('InvoicePico/docs/evidence/d1_1/') and file.read_bytes()!=before:
   copy=OUT/'rerun-historical'/Path(name).relative_to('InvoicePico/docs');copy.parent.mkdir(parents=True,exist_ok=True);copy.write_bytes(file.read_bytes());copies.append(str(copy.relative_to(OUT)));file.write_bytes(before)
 (OUT/'historical-evidence-preservation.json').write_text(json.dumps({'originalTrackedFilesRestored':True,'freshCopies':copies,'singleParentRestoration':True},indent=2),encoding='utf-8')
