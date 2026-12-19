"""D.1.3.1 final-runtime full regression acceptance; preserve all historical evidence."""
import ast,concurrent.futures,hashlib,json,os,subprocess,sys,tempfile,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];REPO=ROOT.parent;BATCH=os.environ.get('INVOICEPICO_ACCEPTANCE_BATCH','d1_3_1');assert BATCH in ['d1_3_1','d1_3_2','d1_4_1'];OUT=ROOT/f'docs/evidence/{BATCH}/final';OUT.mkdir(parents=True,exist_ok=True);(OUT/'focused').mkdir(exist_ok=True)
tree=ast.parse((ROOT/'tests/run_c4_acceptance.py').read_text(encoding='utf-8'))
scripts=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='SCRIPTS' for t in n.targets))+['browser_d1_demo_safety.py']
scripts+=['browser_d1_1_product_audit.py','browser_d1_1_user_journeys.py','browser_d1_1_i18n_rendering.py','browser_d1_1_control_actions.py','browser_d1_1_visual_review.py','browser_d1_1_conditional_actions.py','browser_d1_1_ocr_image.py','browser_invoice_payment_status_ux.py']
scripts+=['browser_unified_invoice_status.py','browser_d1_2_ux.py']
scripts+=['browser_d1_2_workflows.py','browser_d1_2_pdf_separator.py','browser_d1_2_performance.py']
scripts+=['browser_d1_3_1_linguistic_ui.py','browser_d1_3_1_language_switch.py','browser_d1_3_1_document_language.py']
assert len(scripts)==53
if BATCH in ['d1_3_2','d1_4_1']:scripts+=['browser_d1_3_2_linguistic_ui.py','browser_d1_3_2_language_switch.py','browser_d1_3_2_document_language.py']
if BATCH=='d1_4_1':scripts+=['browser_d1_4_1_product_ux.py']
TOTAL=len(scripts)
files=list((REPO/'CompanyToolsCore/src').rglob('*.js'))+list((ROOT/'src').rglob('*.js'))+[ROOT/'styles.css',ROOT/'sw.js',ROOT/'index.html',ROOT/'manifest.webmanifest',ROOT/'package.json',REPO/'scripts/build-static.mjs',REPO/'scripts/commercial-readiness.mjs',REPO/'scripts/check-commercial-readiness.mjs',REPO/'.github/workflows/deploy.yml']
files.append(REPO/'scripts/audit-localization-quality.mjs')
if BATCH=='d1_4_1':files.append(REPO/'scripts/display-metadata.mjs')
fingerprints={str(p.relative_to(REPO)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
resume='--resume-failed' in sys.argv
if resume:assert json.loads((OUT/'final-source.json').read_text())['files']==fingerprints,'Production source changed: restart full acceptance'
else:(OUT/'final-source.json').write_text(json.dumps({'baselineCommit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip(),'files':fingerprints},indent=2),encoding='utf-8')
def unchanged():return all(hashlib.sha256((REPO/n).read_bytes()).hexdigest()==v for n,v in fingerprints.items())
static=[]
for gate,cmd,cwd in [('application unit',['npm.cmd','test'],ROOT),('application syntax',['npm.cmd','run','check'],ROOT),('Core unit',['npm.cmd','test'],REPO/'CompanyToolsCore'),('Core syntax',['npm.cmd','run','check'],REPO/'CompanyToolsCore')]:
 start=time.perf_counter();r=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True,encoding='utf-8',errors='replace');(OUT/(gate.replace(' ','-')+'.log')).write_text(r.stdout+'\n'+r.stderr,encoding='utf-8');static.append({'gate':gate,'exitCode':r.returncode,'seconds':round(time.perf_counter()-start,1),'summary':r.stdout.splitlines()[-12:]});print(gate,r.returncode,flush=True)
(OUT/'unit-static-results.json').write_text(json.dumps(static,ensure_ascii=False,indent=2),encoding='utf-8');assert all(r['exitCode']==0 for r in static)
env=os.environ.copy();env.update({'INVOICEPICO_TEST_URL':'http://127.0.0.1:8766/InvoicePico/','C3_MEASURE_LABEL':'current','C3_MEASURE_OUTPUT':str(OUT),'INVOICEPICO_UPDATE_OUTPUT':str(OUT/'update'),'INVOICEPICO_ACCEPTANCE_OUTPUT':str(OUT/'focused'),'INVOICEPICO_PAYMENT_UX_OUTPUT':str(OUT/'payment'),'INVOICEPICO_UNIFIED_STATUS_OUTPUT':str(OUT/'unified'),'INVOICEPICO_UX_OUTPUT':str(OUT/'ux'),'INVOICEPICO_WORKFLOW_OUTPUT':str(OUT/'workflows'),'INVOICEPICO_D131_OUTPUT':str(OUT/'focused'),'INVOICEPICO_D132_OUTPUT':str(OUT/'et-sv'),'INVOICEPICO_D141_OUTPUT':str(OUT/'product-ux')});env.pop('D11_CONTROL_TRACE',None)
tracked=subprocess.check_output(['git','ls-files','InvoicePico/docs/evidence','InvoicePico/docs/i18n-visual-checks'],cwd=REPO,text=True).splitlines();original={n:(REPO/n).read_bytes() for n in tracked if (REPO/n).is_file()};results=json.loads((OUT/'regression-results.json').read_text()) if resume else []
pending=[s for s in scripts if not any(r['script']==s and r['exitCode']==0 for r in results)]
helpers=['ux_controls.py','reviewed_i18n_lookup.mjs','reviewed_translation_expectations.mjs','d1_3_1_browser_support.py']
if BATCH in ['d1_3_2','d1_4_1']:helpers+=['d1_3_2_browser_support.py','d1_3_2_banking_contexts.py']
helper_sha=hashlib.sha256(b''.join((ROOT/'tests'/name).read_bytes() for name in helpers)).hexdigest()
rerun=set(next((arg.split('=',1)[1].split(',') for arg in sys.argv if arg.startswith('--rerun=')),[]));assert rerun<=set(scripts)
pending=[s for s in scripts if s in rerun or not any(r['script']==s and r['exitCode']==0 and r.get('testSha256')==hashlib.sha256((ROOT/'tests'/s).read_bytes()).hexdigest() and r.get('helperSha256')==helper_sha for r in results)]
def run(script):
 index=scripts.index(script)+1;start=time.perf_counter();print(f'[{index}/{TOTAL}] START {script}',flush=True);log=OUT/'logs'/f'{index:02d}-{script}.log';log.parent.mkdir(exist_ok=True)
 if (OUT/'stop-requested').exists():return {'index':index,'script':script,'exitCode':130,'seconds':0,'interrupted':True}
 test_sha=hashlib.sha256((ROOT/'tests'/script).read_bytes()).hexdigest()
 if log.exists():
  previous=OUT/'preliminary-attempts';previous.mkdir(exist_ok=True);(previous/(str(time.time_ns())+'-'+log.name)).write_bytes(log.read_bytes())
 r=subprocess.run([sys.executable,'-X','utf8','-u',str(ROOT/'tests'/script)],cwd=ROOT,env=env,capture_output=True,text=True,encoding='utf-8',errors='replace');log.write_text(r.stdout+'\n'+r.stderr,encoding='utf-8');entry={'index':index,'script':script,'exitCode':r.returncode,'seconds':round(time.perf_counter()-start,1),'sourceFingerprint':'final-source.json'};print(f'[{index}/{TOTAL}] '+('PASS ' if r.returncode==0 else 'FAIL ')+script,flush=True)
 if r.returncode:print((r.stdout+'\n'+r.stderr)[-5500:],flush=True)
 entry['testSha256']=test_sha;entry['helperSha256']=helper_sha
 return entry
def persist(entry):
 results[:]=[r for r in results if r['script']!=entry['script']]+[entry];(OUT/'regression-results.json').write_text(json.dumps(sorted(results,key=lambda r:r['index']),indent=2),encoding='utf-8')
try:
 parallel=[s for s in pending if 'performance' not in s and 'measure' not in s]
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
  for future in concurrent.futures.as_completed([pool.submit(run,s) for s in parallel]):persist(future.result());assert unchanged()
 for script in pending:
  if script not in parallel:persist(run(script));assert unchanged()
 browser_pass=len(results)==TOTAL and all(r['exitCode']==0 for r in results)
finally:
 copies=[]
 for name,before in original.items():
  file=REPO/name
  if file.exists() and file.read_bytes()!=before:
   target=OUT/'rerun-historical'/Path(name).relative_to('InvoicePico/docs');target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(file.read_bytes());file.write_bytes(before);copies.append(str(target.relative_to(OUT)))
 (OUT/'historical-evidence-preservation.json').write_text(json.dumps({'restoredHistoricalEvidence':True,'freshCopies':copies},indent=2),encoding='utf-8')
protected=[]
for entry in json.loads((ROOT/'docs/evidence/d1_1/protected-source.json').read_text()):
 name=entry['file'];old=subprocess.check_output(['git','show','HEAD:'+name],cwd=REPO);current=(REPO/name).read_bytes()
 if '/assets/' not in name:old=old.replace(b'\r\n',b'\n');current=current.replace(b'\r\n',b'\n')
 expected=old.replace(b"join(' ? ')","join(' · ')".encode())
 for before,after in json.loads((ROOT/'docs/evidence/d1_3_1/pdf-presentation-replacements.json').read_text(encoding='utf-8')).items():expected=expected.replace(before.encode(),after.encode())
 allowed=name=='InvoicePico/src/pdf.js' and current==expected
 protected.append({'file':name,'unchanged':old==current,'presentationOnlyPdfFix':allowed,'sha256':hashlib.sha256(current).hexdigest()})
assert len(protected)==28 and all(e['unchanged'] or e['presentationOnlyPdfFix'] for e in protected);(OUT/'protected-source.json').write_text(json.dumps(protected,indent=2),encoding='utf-8')
gates={}
def gate(name,args,expected):
 r=subprocess.run(['node',str(REPO/'scripts/check-commercial-readiness.mjs'),*args,'--json'],cwd=REPO,capture_output=True,text=True,encoding='utf-8');gates[name]={'exitCode':r.returncode,'result':json.loads(r.stdout)};assert r.returncode==expected,(name,r.stdout,r.stderr)
gate('commercial',['--commercial'],2);gate('demo',['--demo'],0)
with tempfile.TemporaryDirectory(prefix='invoice-payment-ux-artifact-') as tmp:
 directory=Path(tmp).resolve();assert directory.parent==Path(tempfile.gettempdir()).resolve() and directory.name.startswith('invoice-payment-ux-artifact-')
 r=subprocess.run(['node',str(REPO/'scripts/build-static.mjs'),str(directory)],cwd=REPO,capture_output=True,text=True);assert r.returncode==0,(r.stdout,r.stderr)
 gate('artifact',['--demo','--artifact',str(directory)],0);artifact_files=[p for p in directory.rglob('*') if p.is_file()];gates['artifact']['fileCount']=len(artifact_files);assert not any(set(p.relative_to(directory).parts)&{'docs','tests','evidence'} for p in artifact_files)
(OUT/'release-gates.json').write_text(json.dumps(gates,indent=2),encoding='utf-8');assert unchanged();assert browser_pass,'Required browser suite failed: retain logs and fix the cause';print(f'PASS all {TOTAL} browser suites, units/syntax, protected files and safe publication gates',flush=True)
