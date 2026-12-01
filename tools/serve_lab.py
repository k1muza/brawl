from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]/'lab'
class Handler(SimpleHTTPRequestHandler):
 def __init__(self,*a,**k): super().__init__(*a,directory=str(root),**k)
 def end_headers(self):
  self.send_header('Cache-Control','no-cache')
  super().end_headers()
ThreadingHTTPServer((sys.argv[1] if len(sys.argv)>1 else '127.0.0.1',5191),Handler).serve_forever()
