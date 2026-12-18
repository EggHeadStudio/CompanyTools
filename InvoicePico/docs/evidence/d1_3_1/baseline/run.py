import json,os,subprocess,sys
from pathlib import Path
repo=Path.cwd();out=repo/'InvoicePico/docs/evidence/d1_3_1/baseline';rows=[]
for name,cwd,args in [('app-unit','InvoicePico',['npm.cmd','test']),('core-unit','CompanyToolsCore',['npm.cmd','test']),('app-syntax','InvoicePico',['npm.cmd','run','check']),('core-syntax','CompanyToolsCore',['npm.cmd','run','check'])]:
 r=subprocess.run(args,cwd=repo/cwd,capture_output=True,text=True,encoding='utf-8',errors='replace');(out/(name+'.log')).write_text(r.stdout+'\n'+r.stderr,encoding='utf-8');rows.append({'gate':name,'exitCode':r.returncode});print(name,r.returncode,flush=True)
(out/'unit-static.json').write_text(json.dumps(rows,indent=2),encoding='utf-8');assert all(r['exitCode']==0 for r in rows)
env=os.environ.copy();env.update({'INVOICEPICO_TEST_URL':'http://127.0.0.1:8766/InvoicePico/','INVOICEPICO_UNIFIED_STATUS_OUTPUT':str(out/'unified')})
r=subprocess.run([sys.executable,'-X','utf8','-u','tests/browser_unified_invoice_status.py'],cwd=repo/'InvoicePico',env=env,capture_output=True,text=True,encoding='utf-8',errors='replace');(out/'unified.log').write_text(r.stdout+'\n'+r.stderr,encoding='utf-8');print('unified status',r.returncode,flush=True);assert r.returncode==0
