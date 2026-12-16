"""Measure HEAD C.2 and working C.3 under equivalent local static servers. No checkout/reset."""
import io,json,os,subprocess,sys,tempfile,threading,zipfile,hashlib
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
ROOT=Path(__file__).resolve().parents[1];REPO=ROOT.parent;OUT=ROOT/'docs/evidence/c3'
class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
with tempfile.TemporaryDirectory(prefix='c3-baseline-') as temp:
    before=Path(temp);archive=subprocess.run(['git','archive','--format=zip','HEAD','InvoicePico'],cwd=REPO,capture_output=True,check=True).stdout
    with zipfile.ZipFile(io.BytesIO(archive)) as files:
        for item in files.infolist():
            parts=Path(item.filename).parts
            if '..' in parts or not parts or parts[0]!='InvoicePico':raise ValueError('Unsafe baseline path')
            if len(parts)>1 and (parts[1] in ('src','assets') or item.filename in ('InvoicePico/index.html','InvoicePico/styles.css','InvoicePico/sw.js','InvoicePico/manifest.webmanifest')):files.extract(item,before)
    for label,source in [('baseline-comparison',before),('after-comparison',REPO)]:
        server=ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=str(source)));thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();env=os.environ.copy();env.update(INVOICEPICO_TEST_URL=f'http://127.0.0.1:{server.server_port}/InvoicePico/',C3_MEASURE_LABEL=label,C3_MEASURE_SOURCE=str(source/'InvoicePico'))
        try:subprocess.run([sys.executable,'-X','utf8',str(ROOT/'tests/browser_c3_measure.py')],cwd=ROOT,env=env,check=True)
        finally:server.shutdown();thread.join(timeout=3);server.server_close()
    protected=['model','pdf','payment-reference','payment-code-fi','payment-code-epc','recurring-invoices','payment-reminders','backup-crypto','backup-validation']
    evidence=[]
    for name in protected:
        relative=Path('InvoicePico/src')/(name+'.js');a=(before/relative).read_bytes().replace(b'\r\n',b'\n');b=(REPO/relative).read_bytes().replace(b'\r\n',b'\n');evidence.append({'path':relative.as_posix(),'baselineSha256':hashlib.sha256(a).hexdigest(),'currentSha256':hashlib.sha256(b).hexdigest(),'unchanged':a==b})
    (OUT/'protected-source-comparison.json').write_text(json.dumps(evidence,indent=2),encoding='utf-8');assert all(x['unchanged'] for x in evidence)
    print('PASS same-method C.2/C.3 measurements and nine protected source comparisons',flush=True)
