import json,pathlib,subprocess,tempfile
R=pathlib.Path(__file__).resolve().parents[1];ref=json.loads((R/'tests/lm_reference.json').read_text(encoding='utf-8'))
with tempfile.TemporaryDirectory() as d:
 exe=pathlib.Path(d)/'lm';subprocess.run(['g++','-std=c++17','-static','-static-libgcc','-static-libstdc++','-O2','-Wall','-Wextra',str(R/'tests/lm_cli.cpp'),'-o',str(exe)],check=True)
 def run(q,*a):return subprocess.run([str(exe),*a],input=q+'\n',text=True,encoding='utf-8',capture_output=True)
 p=run(ref['prompt'],'logits');assert p.returncode==0;out=list(map(float,p.stdout.split()));assert len(out)==len(ref['logits']);err=max(abs(a-b) for a,b in zip(out,ref['logits']));assert err<.001;print('C++ vs PyTorch INT8-dequantized logits max abs error:',err)
 for q in ['запись: ','статус: ','журнал: ','место: ','наблюдение: ']:
  p=run(q);assert p.returncode==0 and 0<len(p.stdout.strip())<=48;print(q+p.stdout.strip())
 for q in ['💥','a','а'*49]:assert run(q).returncode==2
 print('5 generation and 3 rejection tests passed')
