import json,pathlib,subprocess,tempfile,sys,zlib,struct
R=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'knowledge'));from build import build, LIMIT
cards=json.loads((R/'knowledge/cards.json').read_text(encoding='utf-8')); db=R/'data/knowledge.skb'
sys.path.insert(0,str(R/'tests'));from utf8_arg import utf8_arg
with tempfile.TemporaryDirectory() as td:
 p=pathlib.Path(td);exe=p/'kb';subprocess.run(['g++','-std=c++17','-static','-static-libgcc','-static-libstdc++','-O2','-Wall','-Wextra',str(R/'tests/kb_cli.cpp'),'-o',str(exe)],check=True)
 def run(file,*args,ok=True):
  x=subprocess.run([str(exe),str(file),*map(str,args)],capture_output=True,encoding='utf-8');assert (x.returncode==0)==ok,(args,x.returncode,x.stderr);return x.stdout
 def call(file,*args):return json.loads(run(file,*args))
 assert db.read_bytes()==build(cards);assert int(run(db,'verify'))==len(cards)
 for c in cards:
  a=call(db,'card',c['id']);assert all(a[k]==c[k] for k in ('id','title','category','source','answer'));assert a['related'].split(',')==c['related'] if c['related'] else a['related']=='';assert a['tags']==' '.join(c['tags'])
 print(f'PASS: exact round-trip for {len(cards)} real cards')
 assert len(call(db,'categories'))==len({c['category'] for c in cards})
 assert call(db,'search',utf8_arg(td,'ГРОЗА'),'',0)['items'];assert call(db,'search',utf8_arg(td,'ПОВРЕЖДЕННЫЕ'),'',0)['items'];assert call(db,'search',utf8_arg(td,'повреждённые'),'',0)['items'];assert not call(db,'search','xyznotfound','',0)['items'];assert all(x['category']=='Вода' for x in call(db,'search','',utf8_arg(td,'Вода'),0)['items']);run(db,'card','nonexistent',ok=False)
 print('PASS: Russian case folding, ё/е, category, empty result, unknown ID')
 def all_ids(file):
  cur=0;out=[]
  while cur is not None:
   a=call(file,'search','','',cur);out.extend(x['id'] for x in a['items']);cur=a['next']
  return out
 assert all_ids(db)==[x['id'] for x in cards];print('PASS: pagination')
 # Synthetic records solely for storage/load tests; not shipped as knowledge.
 stress=[dict(id=f'test-{i}',title=f'Тестовая запись {i}',category='Тест',tags=['синтетическая запись'],related=[],source='https://example.invalid/test',answer=('Тестовые данные. '*15)+str(i)) for i in range(1500)]
 f=p/'stress.skb';f.write_bytes(build(stress));assert int(run(f,'verify'))==1500;assert all_ids(f)==[x['id'] for x in stress];assert call(f,'card','test-1499')['answer']==stress[-1]['answer'];print(f'PASS: 1500 synthetic cards, {f.stat().st_size} bytes, all round trips and pages')
 for name,blob in [('truncated',db.read_bytes()[:-1]),('crc',db.read_bytes()[:-1]+bytes([db.read_bytes()[-1]^1])),('magic',b'FAIL'+db.read_bytes()[4:])]:
  f=p/name;f.write_bytes(blob);run(f,'verify',ok=False)
 # Recompute file CRC after introducing invalid LZ distance: body parser must still reject it.
 b=bytearray(db.read_bytes());off,meta,packed,raw,_,_=struct.unpack_from('<IHHHHI',b,20);b[off+meta:off+meta+3]=b'\x80\x00\x00';struct.pack_into('<I',b,12,zlib.crc32(b[20:]));f=p/'bad-lz';f.write_bytes(b);run(f,'verify',ok=False)
 print('PASS: truncated file, bad CRC, wrong magic, invalid compressed block rejected')
 for bad in [cards+[cards[0]], [dict(cards[0],related=['missing'])], [dict(cards[0],answer='x'*4097)],stress+[dict(stress[0],id='extra')]]:
  try:build(bad)
  except ValueError:pass
  else:raise AssertionError('invalid input accepted')
 print('PASS: compiler rejects duplicate IDs, dangling links, oversized text and >1500 cards')
 raw=sum(len(c['answer'].encode()) for c in cards);packed=sum(struct.unpack_from('<H',db.read_bytes(),20+16*i+6)[0] for i in range(len(cards)));print(f'Bodies: {raw} -> {packed} bytes, reduction {(1-packed/raw)*100:.1f}%; whole DB {db.stat().st_size} bytes; cap {LIMIT}')
