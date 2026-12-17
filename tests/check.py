import pathlib,subprocess,tempfile
R=pathlib.Path(__file__).resolve().parents[1]
# Independent hand-written smoke examples; not a representative benchmark.
cases=[('water','воду из ручья можно пить'),('water','МОЖНО ЛИ ПИТЬ ВОДУ ИЗ РЕКИ'),('kit','собираю тревожный рюкзак для семьи'),('power','что делать если нет света'),('firstaid','пострадавший не дышит'),('fire','в квартире пожар и дым'),('flood','река затопила улицу'),('food','как сохранить продукты без холодильника'),('comms','мобильная связь пропала'),('cold','как согреться в мороз без отопления'),('unknown','привет'),('unknown','у меня болит зуб'),('unknown','как приготовить макароны'),('unknown','сколько будет два плюс два'),('unknown','какие грибы можно собирать'),('unknown','курс доллара'),('unknown',''),('unknown','123')]
with tempfile.TemporaryDirectory() as d:
 exe=pathlib.Path(d)/'classify'
 subprocess.run(['g++','-std=c++17','-static','-static-libgcc','-static-libstdc++','-O2','-Wall','-Wextra',str(R/'tests/classify.cpp'),'-o',str(exe)],check=True)
 out=subprocess.run([str(exe)],input='\n'.join(q for _,q in cases)+'\n',text=True,encoding='utf-8',capture_output=True,check=True).stdout.splitlines()
 correct=0
 for (want,q),line in zip(cases,out):
  got,score,_=line.split('\t');correct+=got==want;print(f'{"OK" if got==want else "MISS"}\t{want}\t{got}\t{score}\t{q}')
 print(f'Correct {correct}/{len(cases)}; smoke test only, not a validated accuracy estimate.')
