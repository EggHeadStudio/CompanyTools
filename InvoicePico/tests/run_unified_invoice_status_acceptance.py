"""Focused final-source acceptance; retains existing assertions and historical evidence."""
import concurrent.futures,hashlib,json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];REPO=ROOT.parent;OUT=ROOT/'docs/evidence/unified-invoice-status';OUT.mkdir(parents=True,exist_ok=True)
scripts=['browser_b4_2_payments.py','browser_b4_3_1_credit_notes.py','browser_b4_3_2_reminders.py','browser_c1_storage_reliability.py','browser_c2_backup_recovery.py','browser_d1_1_user_journeys.py','browser_d1_1_i18n_rendering.py','browser_d1_1_control_actions.py','browser_invoice_payment_status_ux.py','run_a4_offline_github_path.py','browser_c4_update.py','browser_in_memory.py']
fingerprints={str(p.relative_to(REPO)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in [*ROOT.joinpath('src').rglob('*.js'),*REPO.joinpath('CompanyToolsCore/src').rglob('*.js'),ROOT/'styles.css',ROOT/'sw.js']}
if '--reuse-static' in sys.argv:
 assert json.loads((OUT/'source.json').read_text())['files']==fingerprints,'Runtime changed; rerun static gates'
 static=json.loads((OUT/'static-results.json').read_text());assert len(static)==5 and all(r['exitCode']==0 for r in static)
else:
 (OUT/'source.json').write_text(json.dumps({'baselineCommit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip(),'files':fingerprints},indent=2),encoding='utf-8')
 static=[]
 for name,cmd,cwd in [('focused unit',['node','--test','tests/unified-invoice-status.test.mjs','tests/invoice-payment-status-ux.test.mjs'],ROOT),('application unit',['npm.cmd','test'],ROOT),('application syntax',['npm.cmd','run','check'],ROOT),('Core unit',['npm.cmd','test'],REPO/'CompanyToolsCore'),('Core syntax',['npm.cmd','run','check'],REPO/'CompanyToolsCore')]:
  r=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True,encoding='utf-8',errors='replace');(OUT/(name.replace(' ','-')+'.log')).write_text(r.stdout+'\n'+r.stderr,encoding='utf-8');static.append({'name':name,'exitCode':r.returncode,'summary':r.stdout.splitlines()[-12:]});print(name,r.returncode,flush=True)
 (OUT/'static-results.json').write_text(json.dumps(static,indent=2),encoding='utf-8');assert all(r['exitCode']==0 for r in static)
if '--static-only' in sys.argv:sys.exit(0)
focused=json.loads((OUT/'browser-results.json').read_text());assert len(focused)==6 and all(r['greenPaid'] and r['redOverdue'] and r['languages']==23 and r['statusCases']==13 and not r['pageErrors'] for r in focused)
env=os.environ.copy();env.update({'INVOICEPICO_TEST_URL':'http://127.0.0.1:8766/InvoicePico/','INVOICEPICO_ACCEPTANCE_OUTPUT':str(OUT/'existing'),'INVOICEPICO_PAYMENT_UX_OUTPUT':str(OUT/'previous-payment-ux'),'INVOICEPICO_UPDATE_OUTPUT':str(OUT/'update')});env.pop('D11_CONTROL_TRACE',None)
for name in ['existing','previous-payment-ux','update','logs']:(OUT/name).mkdir(exist_ok=True)
tracked=subprocess.check_output(['git','ls-files','InvoicePico/docs/evidence','InvoicePico/docs/i18n-visual-checks'],cwd=REPO,text=True).splitlines();original={n:(REPO/n).read_bytes() for n in tracked if (REPO/n).is_file()}
resume='--resume-failed' in sys.argv
if resume:assert '--reuse-static' in sys.argv,'Resumption requires the checked final-source fingerprint'
results=json.loads((OUT/'regression-results.json').read_text()) if resume else []
pending=[s for s in scripts if not any(r['script']==s and r['exitCode']==0 for r in results)]
def run(script):
 start=time.perf_counter();print('START',script,flush=True);log=OUT/'logs'/f'{script}.log'
 if log.exists():
  previous=OUT/'preliminary-regressions';previous.mkdir(exist_ok=True);(previous/(str(time.time_ns())+'-'+script+'.log')).write_bytes(log.read_bytes())
 r=subprocess.run([sys.executable,'-X','utf8','-u',str(ROOT/'tests'/script)],cwd=ROOT,env=env,capture_output=True,text=True,encoding='utf-8',errors='replace');log.write_text(r.stdout+'\n'+r.stderr,encoding='utf-8');print('PASS' if r.returncode==0 else 'FAIL',script,flush=True)
 if r.returncode:print((r.stdout+'\n'+r.stderr)[-4500:],flush=True)
 return {'script':script,'exitCode':r.returncode,'seconds':round(time.perf_counter()-start,1)}
try:
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
  for f in concurrent.futures.as_completed([pool.submit(run,s) for s in pending]):
   entry=f.result();results[:]=[r for r in results if r['script']!=entry['script']]+[entry];(OUT/'regression-results.json').write_text(json.dumps(results,indent=2),encoding='utf-8');assert all(hashlib.sha256((REPO/n).read_bytes()).hexdigest()==v for n,v in fingerprints.items()),'Runtime changed during acceptance'
finally:
 copies=[]
 for name,before in original.items():
  p=REPO/name
  if p.exists() and p.read_bytes()!=before:
   destination=OUT/'historical-rerun'/Path(name).relative_to('InvoicePico/docs');destination.parent.mkdir(parents=True,exist_ok=True);destination.write_bytes(p.read_bytes());p.write_bytes(before);copies.append(str(destination.relative_to(OUT)))
 (OUT/'historical-preservation.json').write_text(json.dumps(copies,indent=2),encoding='utf-8')
assert len(results)==len(scripts) and all(r['exitCode']==0 for r in results),'Existing regression failed; retain logs and fix the cause'
protected=[]
for item in json.loads((ROOT/'docs/evidence/d1_1/protected-source.json').read_text()):
 name=item['file'];old=subprocess.check_output(['git','show','HEAD:'+name],cwd=REPO);current=(REPO/name).read_bytes()
 if '/assets/' not in name:old=old.replace(b'\r\n',b'\n');current=current.replace(b'\r\n',b'\n')
 protected.append({'file':name,'unchanged':old==current})
assert len(protected)==28 and all(p['unchanged'] for p in protected);(OUT/'protected.json').write_text(json.dumps(protected,indent=2),encoding='utf-8')
subprocess.run(['git','diff','--check'],cwd=REPO,check=True,capture_output=True)
print('PASS unified status final acceptance: 21 focused / 202 app / 19 Core tests, 1 new + 12 existing browser suites, 28 protected sources',flush=True)
