"""Final-source focused native-browser acceptance with explicit per-script logs."""
import hashlib,json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidence/d1_1'
SCRIPTS=['browser_d1_1_product_audit.py','browser_d1_1_user_journeys.py','browser_d1_1_i18n_rendering.py','browser_d1_1_control_actions.py','browser_d1_1_visual_review.py','browser_d1_1_conditional_actions.py','browser_d1_1_ocr_image.py']
fingerprints=json.loads((OUT/'final-source.json').read_text(encoding='utf-8'))['files']
def unchanged():return all(hashlib.sha256((ROOT.parent/n).read_bytes()).hexdigest()==v for n,v in fingerprints.items())
assert unchanged()
env=os.environ.copy();env['PYTHONPATH']=str(ROOT/'tests/d11_instrumentation');env['D11_CONTROL_TRACE']=str(OUT/'focused-traces-final')
start=SCRIPTS.index(sys.argv[1]) if len(sys.argv)>1 else 0
results=json.loads((OUT/'focused-results.json').read_text(encoding='utf-8'))[:start] if start else []
assert len(results)==start and all(r['exitCode']==0 and r['script']==SCRIPTS[i] for i,r in enumerate(results))
for script in SCRIPTS[start:]:
 old=OUT/('focused-'+script+'.log')
 if start and old.exists():
  saved=OUT/'failed-attempts';saved.mkdir(exist_ok=True);(saved/old.name).write_bytes(old.read_bytes())
 print('START',script,flush=True);start=time.perf_counter();run=subprocess.run([sys.executable,'-X','utf8','-u',str(ROOT/'tests'/script)],cwd=ROOT,env=env,capture_output=True,text=True,encoding='utf-8',errors='replace')
 (OUT/('focused-'+script+'.log')).write_text(run.stdout+'\n'+run.stderr,encoding='utf-8');results.append({'script':script,'exitCode':run.returncode,'seconds':round(time.perf_counter()-start,1)});(OUT/'focused-results.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
 print('PASS' if run.returncode==0 else 'FAIL',script,results[-1]['seconds'],flush=True)
 if run.returncode:print((run.stdout+'\n'+run.stderr)[-6000:],flush=True);raise SystemExit(run.returncode)
 assert unchanged()
print('PASS all',len(SCRIPTS),'focused final-source browser suites',flush=True)
