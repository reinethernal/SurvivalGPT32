"""Local demo using exact firmware inference engine, not ESP32 emulation."""
import time, json, pathlib, subprocess, tempfile, urllib.parse, http.server, argparse
R=pathlib.Path(__file__).resolve().parents[1]; T=json.loads((R/'training/topics.json').read_text(encoding='utf-8'))
D=tempfile.TemporaryDirectory(); EXE=pathlib.Path(D.name)/'classifier'; subprocess.run(['g++','-std=c++17','-O2',str(R/'tests/classify.cpp'),'-o',str(EXE)],check=True)
LM=pathlib.Path(D.name)/"lm"; subprocess.run(["g++","-std=c++17","-O2",str(R/"tests/lm_cli.cpp"),"-o",str(LM)],check=True)
KB=pathlib.Path(D.name)/"kb"; subprocess.run(["g++","-std=c++17","-O2",str(R/"tests/kb_cli.cpp"),"-o",str(KB)],check=True)
EXTRA=pathlib.Path(D.name)/"extra"; subprocess.run(["g++","-std=c++17","-O2",str(R/"tests/extra_cli.cpp"),"-o",str(EXTRA)],check=True)
DB=pathlib.Path(D.name)/"knowledge.skb"; DB.write_bytes((R/"data/knowledge.skb").read_bytes())
LOGS={"notes":[],"chat":[]}; UP={}; MODEL_SLOT=-1

def fields(t):return {k:t[k] for k in ('id','title','answer','source')}
class Server(http.server.BaseHTTPRequestHandler):
 def send_json(self,v,code=200):
  b=json.dumps(v,ensure_ascii=False).encode();self.send_response(code);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
 def do_GET(self):
  u=urllib.parse.urlsplit(self.path)
  if u.path=='/':
   b=(R/'web/index.html').read_bytes();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
  elif u.path=='/api/status':self.send_json(dict(version='1.3-preview',lm_parameters=261420,parameters=33130,heap=None,flash=None,clients=None,preview=True))
  elif u.path=='/api/calc':
   a=urllib.parse.parse_qs(u.query);get=lambda k:a.get(k,[''])[0]
   p=subprocess.run([str(EXTRA),'calc',*[get(k) for k in ('type','a','b','c')]],capture_output=True,text=True)
   try:return self.send_json({'result':float(p.stdout)}) if not p.returncode else self.send_json({'error':'invalid calculation'},400)
   except ValueError:return self.send_json({'error':'invalid calculation'},400)
  elif u.path=='/api/log':
   k=urllib.parse.parse_qs(u.query).get('kind',[''])[0];return self.send_json({'items':LOGS[k][-20:]}) if k in LOGS else self.send_json({'error':'bad kind'},400)
  elif u.path=='/api/admin/status':return self.send_json(dict(fs=True,free=1500000,model_slot=MODEL_SLOT,upload=UP.get('kind',''),preview=True))
  elif u.path.startswith('/api/kb/'):
   a=urllib.parse.parse_qs(u.query);get=lambda k,default='':a.get(k,[default])[0];mode=u.path.split('/')[-1];args=[]
   if mode=='search':
    q,cat,cur=get('q'),get('category'),get('cursor','0')
    if len(q.encode())>255 or len(cat.encode())>96 or not cur.isdigit():return self.send_json({'error':'invalid query'},400)
    args=[q,cat,cur]
   elif mode=='card':
    id=get('id');
    if not id or len(id.encode())>48:return self.send_json({'error':'invalid id'},400)
    args=[id]
   elif mode not in ('status','categories'):return self.send_json({'error':'not found'},404)
   p=subprocess.run([str(KB),str(DB),mode,*args],capture_output=True,encoding='utf-8',timeout=15)
   if p.returncode:return self.send_json({'error':'database error'},404 if p.returncode==5 else 400 if p.returncode==2 else 500)
   self.send_json(json.loads(p.stdout))
  elif u.path=='/api/topics':self.send_json([{k:t[k] for k in ('id','title')} for t in T[:-1]])
  elif u.path=='/api/topic':
   a=urllib.parse.parse_qs(u.query).get('id',[''])[0];t=next((x for x in T[:-1] if x['id']==a),None);self.send_json(fields(t) if t else {'error':'not found'},200 if t else 404)
  else:self.send_json({'error':'not found'},404)
 def do_POST(self):
  global MODEL_SLOT
  if self.path not in ('/api/ask','/api/generate'):
   return self.extra_post()
  if self.headers.get('X-Survival-Client')!='1':return self.send_json({'error':'forbidden'},403)
  try:
   n=int(self.headers.get('Content-Length','0'));assert 0<n<=8192
   q=urllib.parse.parse_qs(self.rfile.read(n).decode(),keep_blank_values=True).get('q',[''])[0];assert len(q.encode())<=768
   if self.path=='/api/ask':q=q.strip();assert q
   else:assert len(q)<=48 and len(q.encode())<=192 and '\n' not in q and '\r' not in q
  except Exception:return self.send_json({'error':'invalid query'},400)
  if self.path=='/api/generate':
   start=time.monotonic();p=subprocess.run([str(LM)],input=q+'\n',text=True,encoding='utf-8',capture_output=True,timeout=30)
   return self.send_json(dict(text=p.stdout.rstrip('\n'),experimental=True,elapsed_ms=round((time.monotonic()-start)*1000)) if p.returncode==0 else {'error':'unsupported characters or length'},200 if p.returncode==0 else 400)
  a,score,accepted=subprocess.run([str(EXE)],input=q.replace('\n',' ').replace('\r',' ')+'\n',text=True,encoding='utf-8',capture_output=True,check=True).stdout.strip().split('\t');t=next(x for x in T if x['id']==a);self.send_json(dict(fields(t),score=float(score),accepted=accepted=='1'))
 def extra_post(self):
  global MODEL_SLOT
  if self.headers.get('X-Survival-Client')!='1':return self.send_json({'error':'forbidden'},403)
  try:
   n=int(self.headers.get('Content-Length','0'));assert 0<=n<=8192
   a=urllib.parse.parse_qs(self.rfile.read(n).decode(),keep_blank_values=True);get=lambda k:a.get(k,[''])[0]
   path=self.path
   if path=='/api/rag':
    q=get('q').strip();assert 0<len(q.encode())<=768
    p=subprocess.run([str(EXTRA),'rag',str(DB),q],capture_output=True,text=True,encoding='utf-8',check=True,timeout=30);items=[]
    for line in p.stdout.splitlines():
     id,score=line.split('\t');d=json.loads(subprocess.check_output([str(KB),str(DB),'card',id],encoding='utf-8'));d['score']=float(score);items.append(d)
    return self.send_json(dict(accepted=bool(items),items=items))
   if path=='/api/log':
    k=get('kind');text=get('text').strip();name=get('name');ts=get('time');assert k in LOGS and 0<len(text.encode())<=700 and len(name.encode())<=64 and len(ts.encode())<=40
    item=dict(text=text,name=name,time=ts,uptime_ms=0);assert sum(len(json.dumps(x,ensure_ascii=False).encode())+1 for x in LOGS[k])+len(json.dumps(item,ensure_ascii=False).encode())+1<=49152;LOGS[k].append(item);return self.send_json({'ok':True})
   if self.headers.get('X-Survival-Admin')!='preview-only':return self.send_json({'error':'admin required; demo key is preview-only'},403)
   if path=='/api/log/clear':assert get('kind') in LOGS;LOGS[get('kind')].clear()
   elif path=='/api/update/begin':
    assert not UP;kind=get('kind');size=int(get('size'));assert kind in ('kb','model') and 0<size<=839680
    if kind=='model':assert size==(R/'models/default.smd').stat().st_size
    UP.update(kind=kind,size=size,data=bytearray())
   elif path=='/api/update/chunk':
    assert UP and int(get('offset'))==len(UP['data']);b=bytes.fromhex(get('hex'));assert 0<len(b)<=1024 and len(UP['data'])+len(b)<=UP['size'];UP['data'].extend(b)
   elif path=='/api/update/cancel':UP.clear()
   elif path=='/api/update/finish':
    assert UP and len(UP['data'])==UP['size'];tmp=pathlib.Path(D.name)/'candidate';tmp.write_bytes(UP['data']);kind=UP['kind']
    p=subprocess.run([str(KB),str(tmp),'verify'] if kind=='kb' else [str(EXTRA),'model',str(tmp)],capture_output=True);UP.clear()
    if p.returncode:return self.send_json({'error':'invalid format or CRC'},422)
    if kind=='kb':DB.write_bytes(tmp.read_bytes())
    else:MODEL_SLOT=1 if MODEL_SLOT==0 else 0 # preview validates only; active inference remains built-in
    return self.send_json({'ok':True,'reboot':False,'preview':True})
   elif path=='/api/model/reset':MODEL_SLOT=-1
   elif path=='/api/sleep':assert 1<=int(get('minutes'))<=60;return self.send_json({'ok':True,'preview':True,'simulated':True})
   else:return self.send_json({'error':'not found'},404)
   return self.send_json({'ok':True,'preview':True})
  except (AssertionError,ValueError,KeyError,subprocess.SubprocessError):return self.send_json({'error':'invalid request'},400)
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,default=8765);a=parser.parse_args();httpd=http.server.ThreadingHTTPServer(('127.0.0.1',a.port),Server);print(f'Demo: http://127.0.0.1:{httpd.server_port}',flush=True);httpd.serve_forever()
