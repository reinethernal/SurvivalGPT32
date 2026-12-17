import json,subprocess,sys,urllib.request,urllib.parse,time,pathlib,socket
R=pathlib.Path(__file__).resolve().parents[1]
with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
p=subprocess.Popen([sys.executable,str(R/'web/preview.py'),'--port',str(port)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
try:
 base=f'http://127.0.0.1:{port}';deadline=time.monotonic()+35
 while True:
  try:
   urllib.request.urlopen(base+'/api/status',timeout=1).close();break
  except OSError:
   if p.poll() is not None or time.monotonic()>deadline:raise
   time.sleep(.2)
 def get(path,params=None):
  with urllib.request.urlopen(base+path+('?' + urllib.parse.urlencode(params) if params else ''),timeout=10) as r:return json.load(r)
 s=get('/api/kb/status');assert s['count']==len(json.loads((R/'knowledge/cards.json').read_text(encoding='utf-8')));assert 'Вода' in get('/api/kb/categories');a=get('/api/kb/search',{'q':'ГРОЗА'});assert a['items'];c=get('/api/kb/card',{'id':a['items'][0]['id']});assert c['answer'] and c['source'].startswith('https://');assert get('/api/kb/search',{'q':'xyz'})['items']==[];assert get('/api/topic',{'id':'water'})['answer'];assert get('/api/status')['version']=='1.2-preview'
 with urllib.request.urlopen(base+'/',timeout=10) as r:assert 'Расширяемая база знаний' in r.read().decode()
 print('PASS: 8 local HTTP/UI smoke checks (desktop preview, shared C++ engine)')
finally:p.terminate();p.wait(timeout=10)
