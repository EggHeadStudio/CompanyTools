"""Pre-correction C.3 baseline on isolated profiles. No personal data or network upload."""
import json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidence/c4';OUT.mkdir(parents=True,exist_ok=True)
commands=[(['npm.cmd','test'],ROOT),(['npm.cmd','test'],ROOT.parent/'CompanyToolsCore'),(['npm.cmd','run','check'],ROOT),(['npm.cmd','run','check'],ROOT.parent/'CompanyToolsCore')]+[([sys.executable,'-X','utf8','tests/'+name],ROOT) for name in ['browser_c1_storage_reliability.py','browser_c2_backup_recovery.py','browser_c3_core_integration.py']]
results=[];env=os.environ.copy();env['INVOICEPICO_TEST_URL']='http://127.0.0.1:8766/InvoicePico/'
for command,cwd in commands:
    if command[0]=='npm.cmd' and os.name!='nt':command[0]='npm'
    started=time.perf_counter();result=subprocess.run(command,cwd=cwd,env=env,capture_output=True,text=True,encoding='utf-8',errors='replace')
    results.append({'command':command,'exitCode':result.returncode,'seconds':round(time.perf_counter()-started,1),'summary':(result.stdout+result.stderr).splitlines()[-9:]});(OUT/'baseline-results.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8');print(command,result.returncode,flush=True)
    if result.returncode:print(result.stdout+result.stderr);raise SystemExit(result.returncode)
