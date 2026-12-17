"""Run the offline regression beneath the deployed /CompanyTools/InvoicePico/ path."""
import fnmatch
import os
import shutil
import subprocess
import sys
import tempfile
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path

PROJECT=Path(__file__).resolve().parents[1]
class ArtifactHandler(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
class ArtifactServer(ThreadingHTTPServer):
    request_queue_size=128
with tempfile.TemporaryDirectory(prefix='invoicepico-pages-offline-') as temporary:
    root=Path(temporary)
    published=root/'CompanyTools'/'InvoicePico'
    ignored=shutil.ignore_patterns('.git','node_modules','tests','docs','__pycache__','.pytest_cache')
    subprocess.run(['node',str(PROJECT.parent/'scripts/build-static.mjs'),str(root/'CompanyTools')],check=True)
    server=ArtifactServer(('127.0.0.1',0),partial(ArtifactHandler,directory=str(root)))
    thread=threading.Thread(target=server.serve_forever,daemon=True)
    thread.start()
    env=os.environ.copy()
    env['INVOICEPICO_TEST_URL']=f'http://127.0.0.1:{server.server_address[1]}/CompanyTools/InvoicePico/'
    try:
        result=subprocess.run([sys.executable,str(PROJECT/'tests'/'browser_i18n_a4_offline.py')],cwd=PROJECT,env=env)
    finally:
        server.shutdown()
        thread.join(timeout=3)
        server.server_close()
    raise SystemExit(result.returncode)
