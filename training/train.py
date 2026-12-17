import json, pathlib, numpy as np
from sklearn.neural_network import MLPClassifier
ROOT=pathlib.Path(__file__).resolve().parents[1]
D=1024; H=32
T=json.loads((ROOT/'training/topics.json').read_text(encoding='utf-8'))
def feat(s):
    b=(' '+s.lower().replace('ё','е').strip()+' ').encode('utf-8'); x=np.zeros(D,np.float32)
    for n in (2,3,4):
        for i in range(len(b)-n+1):
            h=2166136261
            for c in b[i:i+n]: h=((h^c)*16777619)&0xffffffff
            x[h%D]=1
    return x
X=[]; Y=[]
for j,t in enumerate(T):
    for s in t['examples']:
        for q in (s,'подскажи '+s,s+' пожалуйста'):
            X.append(feat(q));Y.append(j)
m=MLPClassifier(hidden_layer_sizes=(H,),activation='relu',solver='adam',alpha=0.005,max_iter=400,random_state=32,learning_rate_init=.003)
m.fit(np.array(X),Y)
def quant(a):
    sc=float(np.max(np.abs(a))/127);return np.clip(np.round(a/sc),-127,127).astype(np.int8),sc
w1,s1=quant(m.coefs_[0].T);w2,s2=quant(m.coefs_[1].T)
def arr(name,a,typ):
    vals=[str(int(v)) if typ=='int8_t' else f'{float(v):.9e}f' for v in a.flatten()]
    return f'static constexpr {typ} {name}[{len(vals)}] = {{\n'+',\n'.join(','.join(vals[i:i+32]) for i in range(0,len(vals),32))+'\n};\n'
out='#pragma once\n#include <stdint.h>\n// Arduino binary.h defines B0/B1 as bit masks; clash with model biases.\n#ifdef B1\n#undef B1\n#endif\n#ifdef B2\n#undef B2\n#endif\nnamespace model {\nconstexpr int D=1024,H=32,C='+str(len(T))+';\n'
out+=f'constexpr float S1={s1:.9e}f,S2={s2:.9e}f;\n'+arr('W1',w1,'int8_t')+arr('W2',w2,'int8_t')+arr('B1',m.intercepts_[0],'float')+arr('B2',m.intercepts_[1],'float')+'}\n'
fw=ROOT/'firmware/SurvivalGPT32';(fw/'model.h').write_text(out)
def cpp(s):return json.dumps(s,ensure_ascii=False)
kb='#pragma once\nstruct Topic { const char* id; const char* title; const char* answer; const char* source; };\nstatic constexpr Topic topics[] = {\n'+',\n'.join('{'+','.join(cpp(t[k]) for k in ('id','title','answer','source'))+'}' for t in T)+'\n};\n'
(fw/'topics.h').write_text(kb,encoding='utf-8')
print('training rows',len(Y),'parameters',sum(a.size for a in m.coefs_+m.intercepts_),'weight bytes',w1.nbytes+w2.nbytes,'training accuracy',m.score(np.array(X),Y))
