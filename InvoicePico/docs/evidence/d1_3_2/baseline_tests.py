import json,subprocess,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;REPO=HERE.parents[3];OUT=HERE/'baseline';OUT.mkdir(exist_ok=True)
results=[]
for name,cwd,args in [('application-unit','InvoicePico',['npm.cmd','test']),('application-syntax','InvoicePico',['npm.cmd','run','check']),('Core-unit','CompanyToolsCore',['npm.cmd','test']),('Core-syntax','CompanyToolsCore',['npm.cmd','run','check'])]:
 start=time.perf_counter();r=subprocess.run(args,cwd=REPO/cwd,capture_output=True,text=True,encoding='utf-8',errors='replace');(OUT/(name+'.log')).write_text(r.stdout+'\n'+r.stderr,encoding='utf-8');results.append({'gate':name,'exitCode':r.returncode,'seconds':round(time.perf_counter()-start,1)});print(name,r.returncode,flush=True)
(OUT/'unit-static.json').write_text(json.dumps(results,indent=2),encoding='utf-8');assert all(r['exitCode']==0 for r in results)
