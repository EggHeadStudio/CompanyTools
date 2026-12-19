import subprocess,json,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];results=[]
for name,cwd,args in [('app-test',ROOT,['npm.cmd','test']),('app-check',ROOT,['npm.cmd','run','check']),('core-test',ROOT.parent/'CompanyToolsCore',['npm.cmd','test']),('core-check',ROOT.parent/'CompanyToolsCore',['npm.cmd','run','check'])]:
 r=subprocess.run(args,cwd=cwd,capture_output=True,text=True,encoding='utf-8',errors='replace');(HERE/'baseline'/f'{name}.log').write_text(r.stdout+'\n'+r.stderr,encoding='utf-8');results.append({'gate':name,'exitCode':r.returncode,'summary':r.stdout.splitlines()[-12:]});print(name,r.returncode,flush=True)
(HERE/'baseline/unit-static.json').write_text(json.dumps(results,indent=2),encoding='utf-8');assert all(r['exitCode']==0 for r in results)
