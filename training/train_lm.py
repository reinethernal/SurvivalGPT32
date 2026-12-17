import pathlib,random,json,torch,numpy as np
from torch import nn
R=pathlib.Path(__file__).resolve().parents[1]; torch.manual_seed(32);random.seed(32);torch.set_num_threads(4)
subjects='связь погода дорога стоянка оборудование маршрут карта заряд снаряжение наблюдение журнал радио компас фонарь приёмник вода огонь холод эвакуация аптечка рация'.split()
places='лагерь база берег лес долина тропа площадка река горы посёлок станция город укрытие пункт'.split()
conditions=['без изменений','в норме','требует проверки','пока неизвестно','отмечено в журнале','проверено','записано','уточняется','критично','стабильно']
lines=['привет! это автономный помощник.','добрый день! я локальная модель.','это экспериментальный текст.','я могу продолжить короткую запись.','откройте справочник для проверенных сведений.','у меня нет доступа к интернету.','показания необходимо проверить.','справочник расширен для полевой работы.','используйте калькуляторы для оценок.']
for s in subjects:
 for c in conditions: lines.extend([f'запись: {s} — {c}.',f'статус: {s}, {c}.',f'наблюдение: {s} — {c}.'])
for p in places:
 for s in subjects: lines.extend([f'место: {p}. тема: {s}.',f'журнал: {p}, наблюдение за темой «{s}».'])
chars=['<pad>','<bos>','<eos>','<unk>']+sorted(set(''.join(lines)));ids={c:i for i,c in enumerate(chars)};V=len(chars);E=64;H=256;L=64
class LM(nn.Module):
 def __init__(self):
  super().__init__();self.emb=nn.Embedding(V,E);self.gru=nn.GRU(E,H,batch_first=True);self.out=nn.Linear(H,V)
 def forward(self,x):return self.out(self.gru(self.emb(x))[0])
m=LM();opt=torch.optim.AdamW(m.parameters(),lr=.004);seq=[]
for l in lines:
 a=[1]+[ids[c] for c in l]+[2];seq.append(a+[0]*(L-len(a)))
a=torch.tensor(seq)
for step in range(160):
 b=a[torch.randint(len(a),(12,))];opt.zero_grad();y=m(b[:,:-1]);loss=nn.functional.cross_entropy(y.reshape(-1,V),b[:,1:].reshape(-1),ignore_index=0);loss.backward();torch.nn.utils.clip_grad_norm_(m.parameters(),1);opt.step()
 if step%40==0 or step==159:print(step,loss.item(),flush=True)
m.eval();params=sum(p.numel() for p in m.parameters())
with (R/'firmware/SurvivalGPT32/lm_weights.h').open('w',encoding='utf-8') as f:
 f.write('#pragma once\n#include <stdint.h>\nnamespace lmweights {\n');f.write(f'constexpr int V={V}, E={E}, H={H}, PARAMS={params};\n');f.write('static const char* const vocab[V]={'+','.join(json.dumps(c,ensure_ascii=False) for c in chars)+'};\n')
 for name,t in m.state_dict().items():
  n=name.replace('.','_');x=t.numpy();s=max(float(np.abs(x).max())/127,1e-10);q=np.clip(np.round(x/s),-127,127).astype(np.int8).flatten();f.write(f'constexpr float {n}_scale={s:.10e}f;\nstatic const int8_t {n}[{q.size}]={{\n')
  for i in range(0,len(q),64):f.write(','.join(map(str,q[i:i+64]))+',\n')
  f.write('};\n')
 f.write('}\n')
with torch.no_grad():
 for n,p in m.named_parameters():
  s=max(float(p.abs().max())/127,1e-10);p.copy_((p/s).round().clamp(-127,127)*s)
 prompt='запись: ';logits=m(torch.tensor([[1]+[ids[c] for c in prompt]]))[0,-1].tolist()
(R/'tests/lm_reference.json').write_text(json.dumps(dict(prompt=prompt,logits=logits,parameters=params,vocab=V,training_examples=len(lines),last_batch_loss=float(loss)),ensure_ascii=False,indent=2),encoding='utf-8');print(params,V,len(lines),flush=True)
