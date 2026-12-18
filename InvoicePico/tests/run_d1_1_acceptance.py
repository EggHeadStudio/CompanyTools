"""Final-source D.1.1 browser gates; preserve pre-D.1 historical evidence bytes."""
import ast,hashlib,json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];REPO=ROOT.parent;OUT=ROOT/'docs/evidence/d1_1';OUT.mkdir(parents=True,exist_ok=True)
tree=ast.parse((ROOT/'tests/run_c4_acceptance.py').read_text(encoding='utf-8'))
SCRIPTS=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='SCRIPTS' for t in n.targets))+['browser_d1_demo_safety.py']
files=list((REPO/'CompanyToolsCore/src').rglob('*.js'))+list((ROOT/'src').rglob('*.js'))+[ROOT/'styles.css',ROOT/'sw.js',ROOT/'index.html',ROOT/'manifest.webmanifest',REPO/'scripts/build-static.mjs',REPO/'scripts/commercial-readiness.mjs',REPO/'scripts/check-commercial-readiness.mjs',REPO/'.github/workflows/deploy.yml']
fingerprints={str(p.relative_to(REPO)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
source=OUT/'final-source.json';start=SCRIPTS.index(sys.argv[1]) if len(sys.argv)>1 else 0
if start:assert json.loads(source.read_text())['files']==fingerprints,'Final runtime changed; restart acceptance'
else:source.write_text(json.dumps({'baselineCommit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip(),'files':fingerprints},indent=2))
env=os.environ.copy();env['C3_MEASURE_LABEL']='current';env['C3_MEASURE_OUTPUT']='docs/evidence/d1_1';env['INVOICEPICO_UPDATE_OUTPUT']=str(OUT/'update');env['PYTHONPATH']=str(ROOT/'tests/d11_instrumentation');env['D11_CONTROL_TRACE']=str(OUT/'control-traces');env.setdefault('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
prior=json.loads((OUT/'regression-results.json').read_text()) if start else []
results=[r for r in prior if r['exitCode']==0 and r['script'] in SCRIPTS[:start]];assert len(results)==start
tracked=subprocess.check_output(['git','ls-files','InvoicePico/docs/evidence','InvoicePico/docs/i18n-visual-checks'],cwd=REPO,text=True).splitlines();original={name:(REPO/name).read_bytes() for name in tracked if (REPO/name).is_file()}
try:
    for index,script in enumerate(SCRIPTS[start:],start+1):
        print(f'[{index}/{len(SCRIPTS)}] START {script}',flush=True);began=time.perf_counter()
        suite_env=env.copy()
        if 'performance' in script or 'measure' in script:suite_env.pop('D11_CONTROL_TRACE',None)
        run=subprocess.run([sys.executable,'-X','utf8','-u',str(ROOT/'tests'/script)],cwd=ROOT,env=suite_env,capture_output=True,text=True,encoding='utf-8',errors='replace')
        log=OUT/'logs'/f'{index:02d}-{script}.log';log.parent.mkdir(exist_ok=True);log.write_text(run.stdout+'\n'+run.stderr,encoding='utf-8')
        result={'script':script,'exitCode':run.returncode,'seconds':round(time.perf_counter()-began,1)};results.append(result);(OUT/'regression-results.json').write_text(json.dumps(results,indent=2))
        print(f'[{index}/{len(SCRIPTS)}] {"PASS" if run.returncode==0 else "FAIL"} {script} ({result["seconds"]} s)',flush=True)
        for line in (run.stdout+'\n'+run.stderr).splitlines()[-8:]:print(line,flush=True)
        if run.returncode:raise SystemExit(run.returncode)
    assert all(hashlib.sha256((REPO/name).read_bytes()).hexdigest()==digest for name,digest in fingerprints.items()),'Runtime source changed during acceptance'
    print(f'PASS all {len(SCRIPTS)} final-source browser suites',flush=True)
finally:
    copies=[]
    for name,before in original.items():
        file=REPO/name
        if not name.startswith('InvoicePico/docs/evidence/d1_1/') and file.read_bytes()!=before:
            copy=OUT/'rerun-historical'/Path(name).relative_to('InvoicePico/docs');copy.parent.mkdir(parents=True,exist_ok=True);copy.write_bytes(file.read_bytes());copies.append(str(copy.relative_to(OUT)));file.write_bytes(before)
    (OUT/'historical-evidence-preservation.json').write_text(json.dumps({'originalTrackedFilesRestored':True,'freshCopies':copies},indent=2))
