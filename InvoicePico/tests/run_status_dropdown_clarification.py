"""Focused lifecycle-selector acceptance; preserve earlier release evidence."""
import concurrent.futures,hashlib,json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];REPO=ROOT.parent
OUT=ROOT/'docs/evidence/status-dropdown-clarification';OUT.mkdir(parents=True,exist_ok=True)
previous=json.loads((ROOT/'docs/evidence/d1_2/final/final-source.json').read_text(encoding='utf-8'))
fingerprints={name:hashlib.sha256((REPO/name).read_bytes()).hexdigest() for name in previous['files']}
resume='--resume-failed' in sys.argv
if resume:assert json.loads((OUT/'source.json').read_text(encoding='utf-8'))['files']==fingerprints,'Runtime changed; rerun all focused suites'
changed=[name for name,digest in fingerprints.items() if previous['files'][name]!=digest]
assert set(changed)=={'InvoicePico/src/app.js','InvoicePico/src/invoice-payment-ui.js','InvoicePico/styles.css','InvoicePico/src/app-config.js','InvoicePico/sw.js'},changed
(OUT/'source.json').write_text(json.dumps({'files':fingerprints,'changedSinceD12':changed,'previousCheckpoint':'../d1_2/final/final-source.json'},indent=2),encoding='utf-8')
env=os.environ.copy();env.update({'INVOICEPICO_TEST_URL':'http://127.0.0.1:8766/InvoicePico/','INVOICEPICO_UNIFIED_STATUS_OUTPUT':str(OUT/'unified'),'INVOICEPICO_PAYMENT_UX_OUTPUT':str(OUT/'payment'),'INVOICEPICO_WORKFLOW_OUTPUT':str(OUT/'workflows'),'INVOICEPICO_UX_OUTPUT':str(OUT/'ux'),'INVOICEPICO_UPDATE_OUTPUT':str(OUT/'update')})
scripts=['browser_unified_invoice_status.py','browser_invoice_payment_status_ux.py','browser_d1_2_ux.py','browser_d1_2_workflows.py','browser_b4_2_payments.py','browser_b4_3_1_credit_notes.py','browser_i18n_a2.py','browser_smoke.py','run_a4_offline_github_path.py','browser_c4_update.py']
tracked=subprocess.check_output(['git','ls-files','InvoicePico/docs/evidence','InvoicePico/docs/i18n-visual-checks'],cwd=REPO,text=True).splitlines()
original={name:(REPO/name).read_bytes() for name in tracked if (REPO/name).is_file()}
def run(script):
 start=time.perf_counter();print('START',script,flush=True)
 log=OUT/(script+'.log')
 if log.exists():
  attempts=OUT/'preliminary-attempts';attempts.mkdir(exist_ok=True);(attempts/(str(time.time_ns())+'-'+log.name)).write_bytes(log.read_bytes())
 digest=hashlib.sha256((ROOT/'tests'/script).read_bytes()).hexdigest()
 result=subprocess.run([sys.executable,'-X','utf8','-u',str(ROOT/'tests'/script)],cwd=ROOT,env=env,capture_output=True,text=True,encoding='utf-8',errors='replace')
 log.write_text(result.stdout+'\n'+result.stderr,encoding='utf-8')
 print('PASS' if result.returncode==0 else 'FAIL',script,flush=True)
 if result.returncode:print((result.stdout+result.stderr)[-5000:],flush=True)
 return {'script':script,'exitCode':result.returncode,'seconds':round(time.perf_counter()-start,1),'sha256':digest}
results=json.loads((OUT/'browser-results.json').read_text(encoding='utf-8')) if resume else []
pending=[script for script in scripts if not any(row['script']==script and row['exitCode']==0 and row['sha256']==hashlib.sha256((ROOT/'tests'/script).read_bytes()).hexdigest() for row in results)]
try:
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
  for future in concurrent.futures.as_completed([pool.submit(run,script) for script in pending]):
   row=future.result();results[:]=[old for old in results if old['script']!=row['script']]+[row];(OUT/'browser-results.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
finally:
 for name,data in original.items():
  file=REPO/name
  if file.exists() and file.read_bytes()!=data:
   copy=OUT/'regression-evidence'/Path(name).relative_to('InvoicePico/docs');copy.parent.mkdir(parents=True,exist_ok=True);copy.write_bytes(file.read_bytes());file.write_bytes(data)
static=[]
for name,cwd,command in [('app-syntax',ROOT,['npm.cmd','run','check']),('core-unit',REPO/'CompanyToolsCore',['npm.cmd','test']),('core-syntax',REPO/'CompanyToolsCore',['npm.cmd','run','check'])]:
 result=subprocess.run(command,cwd=cwd,capture_output=True,text=True,encoding='utf-8',errors='replace');(OUT/(name+'.log')).write_text(result.stdout+'\n'+result.stderr,encoding='utf-8');static.append({'gate':name,'exitCode':result.returncode});print(name,result.returncode,flush=True)
(OUT/'static-results.json').write_text(json.dumps(static,indent=2),encoding='utf-8')
assert fingerprints=={name:hashlib.sha256((REPO/name).read_bytes()).hexdigest() for name in fingerprints},'Runtime changed during acceptance'
assert len(results)==10 and all(result['exitCode']==0 for result in results) and all(result['exitCode']==0 for result in static),'Inspect retained failed results'
print('PASS all 10 focused browser suites and syntax/Core gates',flush=True)
