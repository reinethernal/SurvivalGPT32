"""SKB1 compiler: bounded independent LZ blocks, little endian, CRC32."""
import argparse,json,pathlib,re,struct,zlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
LIMIT=820*1024
FIELDS=('id','title','category','tags','related','source')
def compress(s):
 out=bytearray(); lit=bytearray(); i=0
 def flush():
  while lit:
   n=min(128,len(lit));out.append(n-1);out.extend(lit[:n]);del lit[:n]
 while i<len(s):
  best=0;dist=0
  for n in range(min(130,len(s)-i),3,-1):
   p=s.rfind(s[i:i+n],max(0,i-65535),i)
   if p>=0:best=n;dist=i-p;break
  if best:
   flush();out.append(128+best-3);out.extend(struct.pack('<H',dist));i+=best
  else:
   lit.append(s[i]);i+=1
   if len(lit)==128:flush()
 flush();return bytes(out)
def build(cards):
 if not 1<=len(cards)<=1500:raise ValueError('1..1500 cards')
 ids={c['id'] for c in cards}
 if len(ids)!=len(cards):raise ValueError('duplicate ids')
 if len({c['category'] for c in cards})>32:raise ValueError('max 32 categories')
 data=bytearray();index=bytearray();base=20+16*len(cards)
 for c in cards:
  if not re.fullmatch('[a-z0-9_-]{1,48}',c['id']):raise ValueError('invalid id')
  if not isinstance(c['tags'],list) or not isinstance(c['related'],list) or any(x not in ids or x==c['id'] for x in c['related']):raise ValueError('invalid tags/links')
  vals=[c['id'],c['title'],c['category'],' '.join(c['tags']),','.join(c['related']),c['source']]
  if not all(isinstance(v,str) and '\0' not in v and '\n' not in v and '\r' not in v for v in vals):raise ValueError('invalid metadata')
  if not c['source'].startswith('https://') or not c['title'] or not c['category']:raise ValueError('source/title/category required')
  meta=b'\0'.join(v.encode() for v in vals)+b'\0';raw=c['answer'].encode()
  if not 1<=len(raw)<=4096 or b'\0' in raw or len(meta)>1024 or len(c['category'].encode())>96:raise ValueError('field too long/empty')
  packed=compress(raw)
  index.extend(struct.pack('<IHHHHI',base+len(data),len(meta),len(packed),len(raw),0,zlib.crc32(raw)));data.extend(meta+packed)
 payload=index+data; blob=struct.pack('<4sHHIII',b'SKB1',1,len(cards),20+len(payload),zlib.crc32(payload),0)+payload
 if len(blob)>LIMIT:raise ValueError(f'file too large: {len(blob)} > {LIMIT}')
 return blob
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('input',nargs='?',type=pathlib.Path,default=ROOT/'knowledge/cards.json');p.add_argument('--output',type=pathlib.Path,default=ROOT/'data/knowledge.skb');p.add_argument('--embed',action='store_true');a=p.parse_args();cards=json.loads(a.input.read_text(encoding='utf-8'));blob=build(cards);a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_bytes(blob)
 if a.embed:
  h=ROOT/'firmware/SurvivalGPT32/knowledge_builtin.h';h.write_text('#pragma once\n#include <stdint.h>\nstatic const uint8_t KB_BUILTIN[] = {\n'+',\n'.join(','.join(str(x) for x in blob[i:i+24]) for i in range(0,len(blob),24))+'\n};\n')
 print(f'{len(cards)} cards; {len(blob)} bytes; limit {LIMIT}')
