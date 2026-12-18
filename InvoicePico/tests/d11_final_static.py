"""Final runtime unit/syntax, protected baseline and safe publication gates."""
import hashlib,json,subprocess,tempfile,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];REPO=ROOT.parent;OUT=ROOT/'docs/evidence/d1_1'
fingerprints=json.loads((OUT/'final-source.json').read_text(encoding='utf-8'))['files']
def unchanged():return all(hashlib.sha256((REPO/n).read_bytes()).hexdigest()==v for n,v in fingerprints.items())
assert unchanged();results=[]
for gate,cmd,cwd in [('application unit',['npm.cmd','test'],ROOT),('application syntax',['npm.cmd','run','check'],ROOT),('Core unit',['npm.cmd','test'],REPO/'CompanyToolsCore'),('Core syntax',['npm.cmd','run','check'],REPO/'CompanyToolsCore')]:
 start=time.perf_counter();r=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True,encoding='utf-8',errors='replace');(OUT/(gate.replace(' ','-')+'.log')).write_text(r.stdout+'\n'+r.stderr,encoding='utf-8');results.append({'gate':gate,'command':cmd,'exitCode':r.returncode,'seconds':round(time.perf_counter()-start,1),'summary':r.stdout.splitlines()[-12:]});print(gate,r.returncode,flush=True)
(OUT/'unit-static-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8');assert all(r['exitCode']==0 for r in results)
protected=[]
for entry in json.loads((OUT/'protected-source.json').read_text(encoding='utf-8')):
 name=entry['file'];baseline=subprocess.check_output(['git','show','HEAD:'+name],cwd=REPO);current=(REPO/name).read_bytes();binary='/assets/' in name
 if not binary:baseline=baseline.replace(b'\r\n',b'\n');current=current.replace(b'\r\n',b'\n')
 protected.append({'file':name,'unchanged':baseline==current,'sha256Normalized':hashlib.sha256(current).hexdigest(),'binary':binary})
assert len(protected)==28 and all(e['unchanged'] for e in protected);(OUT/'protected-source.json').write_text(json.dumps(protected,indent=2),encoding='utf-8')
gates={}
def gate(name,args,expected):
 r=subprocess.run(['node',str(REPO/'scripts/check-commercial-readiness.mjs'),*args,'--json'],cwd=REPO,capture_output=True,text=True,encoding='utf-8');gates[name]={'exitCode':r.returncode,'result':json.loads(r.stdout)};assert r.returncode==expected,(name,r.stdout,r.stderr)
gate('commercial',['--commercial'],2);gate('demo',['--demo'],0)
with tempfile.TemporaryDirectory(prefix='d11-final-artifact-') as temporary:
 directory=Path(temporary).resolve();assert directory.parent==Path(tempfile.gettempdir()).resolve() and directory.name.startswith('d11-final-artifact-')
 r=subprocess.run(['node',str(REPO/'scripts/build-static.mjs'),str(directory)],cwd=REPO,capture_output=True,text=True,encoding='utf-8');assert r.returncode==0,(r.stdout,r.stderr)
 gate('artifact',['--demo','--artifact',str(directory)],0);files=[p for p in directory.rglob('*') if p.is_file()];gates['artifact']['fileCount']=len(files);gates['artifact']['evidenceIncluded']=any(set(p.relative_to(directory).parts)&{'docs','tests','evidence'} for p in files);assert not gates['artifact']['evidenceIncluded']
(OUT/'release-gates.json').write_text(json.dumps(gates,indent=2),encoding='utf-8');assert unchanged();print('PASS final static: units/syntax, 28 protected files, commercial BLOCKED and safe demo artifact',flush=True)
