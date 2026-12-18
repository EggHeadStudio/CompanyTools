"""Rerun explicitly failed final-source suites; retain each failed attempt."""
import hashlib,json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];REPO=ROOT.parent;OUT=ROOT/'docs/evidence/d1_1'
ledger=OUT/'regression-results.json';results=json.loads(ledger.read_text(encoding='utf-8'));assert len(results)==37
fingerprints=json.loads((OUT/'final-source.json').read_text(encoding='utf-8'))['files']
def unchanged():return all(hashlib.sha256((REPO/n).read_bytes()).hexdigest()==v for n,v in fingerprints.items())
assert unchanged()
env=os.environ.copy();env.update({'C3_MEASURE_LABEL':'current','C3_MEASURE_OUTPUT':'docs/evidence/d1_1','INVOICEPICO_UPDATE_OUTPUT':str(OUT/'update'),'PYTHONPATH':str(ROOT/'tests/d11_instrumentation'),'D11_CONTROL_TRACE':str(OUT/'control-traces-final')})
tracked=subprocess.check_output(['git','ls-files','InvoicePico/docs/evidence','InvoicePico/docs/i18n-visual-checks'],cwd=REPO,text=True).splitlines();original={n:(REPO/n).read_bytes() for n in tracked if (REPO/n).is_file()};attempts=[]
try:
 for entry in results:
  if entry['exitCode']==0:continue
  script=entry['script'];index=entry['index'];log=OUT/'logs'/f'{index:02d}-{script}.log';saved=OUT/'failed-attempts';saved.mkdir(exist_ok=True)
  if log.exists():(saved/log.name).write_bytes(log.read_bytes())
  print('RERUN',index,script,flush=True);start=time.perf_counter();run=subprocess.run([sys.executable,'-X','utf8','-u',str(ROOT/'tests'/script)],cwd=ROOT,env=env,capture_output=True,text=True,encoding='utf-8',errors='replace');log.write_text(run.stdout+'\n'+run.stderr,encoding='utf-8');attempts.append({'index':index,'script':script,'priorExitCode':entry['exitCode'],'exitCode':run.returncode,'seconds':round(time.perf_counter()-start,1),'sourceUnchanged':unchanged()})
  (OUT/'resumptions.json').write_text(json.dumps(attempts,indent=2),encoding='utf-8')
  if run.returncode:print((run.stdout+'\n'+run.stderr)[-6000:],flush=True);raise SystemExit(run.returncode)
  entry['priorFailedAttempt']='failed-attempts/'+log.name;entry['exitCode']=0;entry['seconds']=attempts[-1]['seconds'];entry['successfulResumption']=True;ledger.write_text(json.dumps(results,indent=2),encoding='utf-8');assert unchanged();print('PASS resumption',index,flush=True)
 assert all(e['exitCode']==0 for e in results);print('PASS all 37 suites including explicit resumptions',flush=True)
finally:
 for n,before in original.items():
  p=REPO/n
  if not n.startswith('InvoicePico/docs/evidence/d1_1/') and p.read_bytes()!=before:
   copy=OUT/'rerun-historical'/Path(n).relative_to('InvoicePico/docs');copy.parent.mkdir(parents=True,exist_ok=True);copy.write_bytes(p.read_bytes());p.write_bytes(before)
