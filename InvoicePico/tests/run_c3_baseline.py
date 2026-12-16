"""Capture pre-extraction reliability/backup baseline; isolated synthetic profiles only."""
import json, os, subprocess, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/evidence/c3';OUT.mkdir(parents=True,exist_ok=True)
env=os.environ.copy();env.setdefault('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
commands=[['npm.cmd','test'],['npm.cmd','run','check']]+[[sys.executable,'-X','utf8','tests/'+name] for name in ['browser_c3_measure.py','browser_c1_storage_reliability.py','browser_c2_backup_recovery.py','browser_c2_origin_migration.py','browser_c2_atomic_performance.py']]
results=[]
for command in commands:
    started=time.perf_counter();result=subprocess.run(command,cwd=ROOT,env=env,capture_output=True,text=True,encoding='utf-8',errors='replace')
    results.append({'command':command,'exitCode':result.returncode,'seconds':round(time.perf_counter()-started,1),'summary':(result.stdout+result.stderr).splitlines()[-9:]})
    (OUT/'baseline-results.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8')
    print(command, result.returncode,flush=True)
    if result.returncode:print(result.stdout+result.stderr);raise SystemExit(result.returncode)
