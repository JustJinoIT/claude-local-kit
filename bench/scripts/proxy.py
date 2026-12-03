import http.server,json,urllib.request,sys,os,time
OUT_FILE=sys.argv[1]; UP=os.environ.get("PROXY_UP","http://127.0.0.1:11434")
class H(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        b=self.rfile.read(int(self.headers['Content-Length']))
        OUT=open(OUT_FILE).read().strip(); os.makedirs(OUT,exist_ok=True); fn=os.path.join(OUT,f"req_{time.time():.3f}.json"); open(fn,'wb').write(b)
        req=urllib.request.Request(UP+self.path,b,{k:v for k,v in self.headers.items() if k.lower() not in('host','content-length','accept-encoding')})
        try: r=urllib.request.urlopen(req,timeout=900); code=r.status; data=r.read(); ct=r.headers.get('Content-Type','application/json')
        except urllib.error.HTTPError as e: code=e.code; data=e.read(); ct='application/json'
        open(fn+".resp",'wb').write(data)
        self.send_response(code); self.send_header('Content-Type',ct); self.send_header('Content-Length',str(len(data))); self.end_headers(); self.wfile.write(data)
    def do_GET(self):
        r=urllib.request.urlopen(UP+self.path); d=r.read(); self.send_response(200); self.end_headers(); self.wfile.write(d)
    def log_message(self,*a): pass
http.server.ThreadingHTTPServer(("127.0.0.1",11500),H).serve_forever()
