from pathlib import Path
import subprocess,sys,urllib.request,urllib.parse,urllib.error,json,os
R=Path(__file__).resolve().parents[1]
p=subprocess.Popen([sys.executable,str(R/'web/preview.py'),'--port','0'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
try:
 base=p.stdout.readline().strip().split('Demo: ')[1]
 def req(path,data=None,admin=False,expect=200):
  headers={'X-Survival-Client':'1'}
  if admin:headers['X-Survival-Admin']='preview-only'
  if data is not None:headers['Content-Type']='application/x-www-form-urlencoded'
  r=urllib.request.Request(base+path,data=None if data is None else urllib.parse.urlencode(data).encode(),headers=headers)
  try:
   with urllib.request.urlopen(r,timeout=30) as f:assert f.status==expect;return json.load(f)
  except urllib.error.HTTPError as e:assert e.code==expect,(e.code,expect);return json.load(e)
 assert req('/api/rag',{'q':'кипячение воды'})['items'][0]['id']=='water-boil'
 assert not req('/api/rag',{'q':'квантовая хромодинамика'})['accepted']
 assert req('/api/calc?type=runtime&a=100&b=20&c=80')['result']==4
 for k in ('notes','chat'):
  assert req('/api/log',{'kind':k,'text':'Проверка','name':'Тест','time':'2026-12-16'})['ok'];assert req('/api/log?kind='+k)['items'][0]['text']=='Проверка'
  req('/api/log/clear',{'kind':k},expect=403);req('/api/log/clear',{'kind':k},True);assert not req('/api/log?kind='+k)['items']
 def upload(kind,b,expected=200):
  req('/api/update/begin',{'kind':kind,'size':len(b)},True)
  for off in range(0,len(b),1024):req('/api/update/chunk',{'offset':off,'hex':b[off:off+1024].hex()},True)
  return req('/api/update/finish',{},True,expected)
 b=(R/'data/knowledge.skb').read_bytes();assert upload('kb',b)['ok'];assert req('/api/kb/status')['count']==len(json.loads((R/'knowledge/cards.json').read_text(encoding='utf-8')))
 bad=bytearray(b);bad[-1]^=1;upload('kb',bad,422);assert req('/api/kb/status')['count']==len(json.loads((R/'knowledge/cards.json').read_text(encoding='utf-8')))
 assert upload('model',(R/'models/default.smd').read_bytes())['ok'];assert req('/api/admin/status')['model_slot']==0
 req('/api/model/reset',{},True);assert req('/api/admin/status')['model_slot']==-1
 assert req('/api/sleep',{'minutes':2},True)['simulated'];req('/api/sleep',{'minutes':0},True,400)
 print('PASS: RAG, rejection, calc, both logs, admin denial, valid/corrupt KB, model package, reset, simulated sleep. Desktop HTTP simulation only.')
finally:p.terminate();p.wait(timeout=10)
