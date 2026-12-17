"""Export same-architecture classifier + GRU as a hot-installable package (activate after reboot)."""
import re,struct,zlib,pathlib,json
R=pathlib.Path(__file__).resolve().parents[1];fw=R/'firmware/SurvivalGPT32'
a=(fw/'model.h').read_text(encoding='utf-8'); b=(fw/'lm_weights.h').read_text(encoding='utf-8')
def scalar(s,n):return float(re.search(r'\b'+n+r'\s*=\s*([^;,]+)',s)[1].rstrip('f'))
def array(s,n):return re.search(r'\b'+n+r'\[\d+\]\s*=\s*\{([^}]+)\}',s)[1].strip().rstrip(',').split(',')
ns=['emb_weight','gru_weight_ih_l0','gru_weight_hh_l0','gru_bias_ih_l0','gru_bias_hh_l0','out_weight','out_bias']
vocab=json.loads('['+re.search(r'vocab\[V\]\s*=\s*\{([^}]+)\}',b)[1]+']')
original=['<pad>','<bos>','<eos>','<unk>',' ','!',',','.',':','«','»',*'абвгдежзийклмнопрстуфхцчшщыьэюяё','—']
assert vocab==original, 'Vocabulary changed: rebuild firmware instead'
f=[scalar(a,'S1'),scalar(a,'S2')]+[float(v.strip().rstrip('f')) for n in ('B1','B2') for v in array(a,n)]+[scalar(b,n+'_scale') for n in ns]
w=[int(v) for n in ('W1','W2') for v in array(a,n)]+[int(v) for n in ns for v in array(b,n)]
assert len(f)==51 and len(w)==294508
p=struct.pack('<51f',*f)+struct.pack(f'<{len(w)}b',*w);p+=bytes((-len(p))%4)
vc=zlib.crc32(b''.join(v.encode()+b'\0' for v in vocab)+struct.pack('<6I',1024,32,10,44,64,256))
out=R/'models/default.smd';out.parent.mkdir(exist_ok=True);out.write_bytes(struct.pack('<4sIII',b'SMD1',16+len(p),vc,zlib.crc32(p))+p);print(out,len(p)+16)
