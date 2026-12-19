"""Local acceptance server: accommodate concurrent browser module/cache loads.

Python 3.12's default TCP listen queue of five refused real module requests
under three concurrent browser suites. Only test infrastructure changes here.
"""
import json
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
HERE=Path(__file__).resolve().parent;REPO=HERE.parents[3]
class AcceptanceServer(ThreadingHTTPServer):
 request_queue_size=256
 daemon_threads=True
server=AcceptanceServer(('127.0.0.1',8766),partial(SimpleHTTPRequestHandler,directory=str(REPO)))
(HERE/'server-configuration.json').write_text(json.dumps({'root':str(REPO),'host':'127.0.0.1','port':8766,'requestQueueSize':server.request_queue_size,'previousPythonDefaultQueueSize':ThreadingHTTPServer.request_queue_size,'change':'Local test server only; application source and all test assertions unchanged','evidence':'cold-start-diagnostic.json: ERR_CONNECTION_REFUSED for three real JS modules'},indent=2),encoding='utf-8')
try:server.serve_forever()
finally:server.server_close()
