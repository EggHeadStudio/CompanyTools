"""Capture the verifier's actual exit code independently of PowerShell stderr wrapping."""
import json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
r=subprocess.run([sys.executable,'-X','utf8',str(ROOT/'tests/verify_d1_3_2_acceptance.py')],cwd=ROOT,capture_output=True,text=True,encoding='utf-8',errors='replace')
(HERE/'final-attestation-exact.log').write_text(r.stdout+'\n'+r.stderr,encoding='utf-8')
(HERE/'final/attestation-process.json').write_text(json.dumps({'exitCode':r.returncode,'log':'../final-attestation-exact.log','sourceAndTestFingerprintsReverifiedAfterDocumentation':r.returncode==0},indent=2),encoding='utf-8')
assert r.returncode==0,(r.stdout[-3000:],r.stderr[-3000:])
print('PASS independent final verifier, actual Python exit code 0; final docs and fingerprints checked')
