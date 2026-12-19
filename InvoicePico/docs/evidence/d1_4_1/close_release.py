"""Capture real process return codes; write reports only after the independent PASS."""
import json,subprocess,sys
from pathlib import Path
E=Path(__file__).resolve().parent;ROOT=E.parents[2];REPO=ROOT.parent;OUT=E/'final';rows=[]
for name,script in [('report-writing',E/'write_release_report.py'),('attestation-after-docs',ROOT/'tests/verify_d1_4_1_acceptance.py')]:
 r=subprocess.run([sys.executable,'-X','utf8',str(script)],cwd=REPO,capture_output=True,text=True,encoding='utf-8',errors='replace');(OUT/f'{name}.log').write_text(r.stdout+'\n'+r.stderr,encoding='utf-8');rows.append({'operation':name,'actualReturnCode':r.returncode,'log':f'{name}.log'});print(name,r.returncode,flush=True)
 if r.returncode:print((r.stdout+'\n'+r.stderr)[-5000:]);break
(OUT/'attestation-process.json').write_text(json.dumps(rows,indent=2),encoding='utf-8');assert len(rows)==2 and all(r['actualReturnCode']==0 for r in rows)
print('PASS closure reports and independent final attestation after documentation',flush=True)
