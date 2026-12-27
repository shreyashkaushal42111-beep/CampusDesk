"""Start the local model and CampusDesk web interface; Ctrl+C stops both."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import os
import subprocess
import threading
import time
import urllib.request
import webbrowser
import socket
from campusdesk import ROOT, DOCUMENT, Retriever, ask

def start_model():
    candidates=list((ROOT/'runtime').rglob('llama-server.exe'))+list((ROOT/'runtime').rglob('llama-server'))
    if not candidates: raise SystemExit('Runtime missing. Run python setup.py first.')
    manifest=json.loads((ROOT/'asset_manifest.json').read_text())
    model=ROOT/'models'/manifest['model_file']
    if not model.exists(): raise SystemExit('Model missing. Run python setup.py first.')
    log=(ROOT/'runtime'/'server.log').open('w',encoding='utf-8')
    process=subprocess.Popen([str(candidates[0]),'-m',str(model),'--host','127.0.0.1','--port','8091',
                              '-c','4096','-t',str(min(8,os.cpu_count() or 4)),
                              '-ngl','0','--parallel','1','--no-warmup'],stdout=log,stderr=log,
                             creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    (ROOT/'runtime'/'server.pid').write_text(str(process.pid))
    for _ in range(120):
        if process.poll() is not None: raise RuntimeError('Model failed to start. See runtime/server.log.')
        try:
            with urllib.request.urlopen('http://127.0.0.1:8091/health',timeout=2) as r:
                if r.status==200: return process,log
        except Exception: time.sleep(0.5)
    process.terminate();raise RuntimeError('Model startup timed out. See runtime/server.log.')

def main():
    if os.name=='nt':
        windows_dir=Path(os.environ.get('SystemRoot',r'C:\Windows'))/'System32'
        missing=[name for name in ('msvcp140.dll','msvcp140_codecvt_ids.dll','vcruntime140.dll','vcruntime140_1.dll')
                 if not (windows_dir/name).exists() and not (ROOT/'runtime'/name).exists()]
        if missing:
            raise SystemExit('Microsoft Visual C++ x64 Runtime is required. Install the official runtime, then start again: https://aka.ms/vs/17/release/vc_redist.x64.exe')
    for port in (8088,8091):
        try:
            with socket.socket() as probe: probe.bind(('127.0.0.1',port))
        except OSError:
            raise SystemExit(f'Port {port} is already in use. Close the previous local app and try again.')
    model,log=start_model()
    try:
        retriever=Retriever.load()
        lock=threading.Lock()
        class Handler(BaseHTTPRequestHandler):
            def log_message(self,*args): pass  # Questions are not logged to disk.
            def reply(self,status,body,kind='application/json; charset=utf-8'):
                self.send_response(status);self.send_header('Content-Type',kind)
                self.send_header('X-Content-Type-Options','nosniff')
                self.send_header('Cache-Control','no-store')
                self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; frame-src 'self'; connect-src 'self'")
                self.end_headers();self.wfile.write(body)
            def do_GET(self):
                path=self.path.split('?')[0]
                if path=='/': self.reply(200,(ROOT/'web'/'index.html').read_bytes(),'text/html; charset=utf-8')
                elif path=='/document.pdf': self.reply(200,DOCUMENT.read_bytes(),'application/pdf')
                elif path=='/api/health':
                    label=json.loads((ROOT/'asset_manifest.json').read_text())['model_repo'].split('/')[-1]
                    self.reply(200,json.dumps({'status':'ready','pages':retriever.index['pages'],'chunks':len(retriever.chunks),'model':label,'offline':True}).encode())
                else: self.reply(404,b'{"error":"Not found"}')
            def do_POST(self):
                if self.path!='/api/ask': return self.reply(404,b'{"error":"Not found"}')
                # Local requests only. Reject browser-origin cross-site submissions.
                origin=self.headers.get('Origin')
                if origin and origin not in ('http://127.0.0.1:8088','http://localhost:8088'):
                    return self.reply(403,b'{"error":"Origin not allowed"}')
                try:
                    length=int(self.headers.get('Content-Length','0'))
                    if not 0<length<=8000: return self.reply(413,b'{"error":"Request too large"}')
                    data=json.loads(self.rfile.read(length))
                    if not isinstance(data,dict):return self.reply(400,b'{"error":"Request must be a JSON object"}')
                    if not lock.acquire(blocking=False): return self.reply(429,b'{"error":"A question is already running. Try again shortly."}')
                    try: result=ask(data.get('question',''),retriever,data.get('method','focused'))
                    finally: lock.release()
                    self.reply(200,json.dumps(result).encode())
                except ValueError as e: self.reply(400,json.dumps({'error':str(e)}).encode())
                except Exception as e: self.reply(503,json.dumps({'error':str(e)}).encode())
        server=ThreadingHTTPServer(('127.0.0.1',8088),Handler)
        print('CampusDesk ready: http://127.0.0.1:8088',flush=True)
        if '--no-browser' not in __import__('sys').argv: webbrowser.open('http://127.0.0.1:8088')
        server.serve_forever()
    except KeyboardInterrupt: print('\nStopping CampusDesk.')
    finally:
        model.terminate()
        try: model.wait(timeout=10)
        except subprocess.TimeoutExpired: model.kill()
        log.close()

if __name__=='__main__': main()
