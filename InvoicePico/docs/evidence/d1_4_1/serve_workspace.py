from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
class Server(ThreadingHTTPServer):
 request_queue_size=256
 daemon_threads=True
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
with Server(('127.0.0.1',8766),partial(Handler,directory=str(Path(__file__).resolve().parents[4]))) as server:server.serve_forever()
