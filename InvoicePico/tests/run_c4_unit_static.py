"""Capture the app/Core test and syntax gates without shell-specific command chaining."""
import json,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidence/c4';OUT.mkdir(parents=True,exist_ok=True)
commands=[('application unit',['npm.cmd','test'],ROOT),('Core unit',['npm.cmd','test'],ROOT.parent/'CompanyToolsCore'),('application static',['npm.cmd','run','check'],ROOT),('Core static',['npm.cmd','run','check'],ROOT.parent/'CompanyToolsCore'),('diff whitespace',['git','diff','--check'],ROOT.parent)]
results=[]
for label,command,directory in commands:
    # npm.cmd is the native Windows launcher; POSIX runners use npm.
    if command[0]=='npm.cmd' and __import__('os').name!='nt':command[0]='npm'
    started=time.perf_counter();result=subprocess.run(command,cwd=directory,capture_output=True,text=True,encoding='utf-8',errors='replace')
    results.append({'gate':label,'command':command,'exitCode':result.returncode,'seconds':round(time.perf_counter()-started,1),'summary':(result.stdout+result.stderr).splitlines()[-10:]})
    (OUT/'unit-static-results.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8');print(label,result.returncode,results[-1]['summary'][-8:],flush=True)
    if result.returncode:print(result.stdout+result.stderr);raise SystemExit(result.returncode)
