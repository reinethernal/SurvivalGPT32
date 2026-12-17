#pragma once
#include <Arduino.h>
static const char PAGE[] PROGMEM = R"SURVIVAL(<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#18251f"><title>SurvivalGPT-32</title><style>
:root{color-scheme:dark;--bg:#101713;--panel:#1a2820;--line:#35483b;--green:#b7df88;--ink:#edf2e9;--muted:#aab9ae}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,sans-serif}main{max-width:760px;margin:auto;padding:20px 16px 40px}header{display:flex;align-items:center;justify-content:space-between;gap:12px}h1{font-size:23px;margin:0}h2{font-size:17px;margin:0 0 12px}.muted,small{color:var(--muted)}.status{font-size:12px;border:1px solid var(--line);border-radius:20px;padding:6px 10px}.panel{background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:16px;margin-top:16px}.notice{font-size:13px;border-left:3px solid #e8ba72;padding-left:12px;color:#e8d9bf}button,input,textarea{font:inherit}button{background:var(--green);color:#152414;border:0;border-radius:10px;padding:12px 15px;cursor:pointer;font-weight:650}button:disabled{opacity:.55}button.secondary{color:var(--ink);background:#26382c;border:1px solid var(--line);font-size:14px;text-align:left}textarea{width:100%;resize:vertical;min-height:84px;background:#111b14;color:var(--ink);border:1px solid var(--line);padding:12px;border-radius:10px}form button{width:100%;margin-top:8px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:8px}.msg{padding:10px 12px;border-radius:10px;margin:10px 0;white-space:pre-wrap;overflow-wrap:anywhere;background:#243329}.msg.user{background:#324638;margin-left:24px}.msg pre.diagram{font:12px/1.35 ui-monospace,Consolas,monospace;margin:8px 0;padding:8px;background:#152018;border:1px solid var(--line);border-radius:8px;overflow:auto;white-space:pre}.msg .svgwrap{margin:8px 0;max-width:100%;overflow:auto}.msg .svgwrap svg{display:block;max-width:100%;height:auto;background:#152018;border:1px solid var(--line);border-radius:8px}.source{font-size:12px;color:var(--muted);overflow-wrap:anywhere;margin-top:8px}#log:empty{display:none}.row{display:flex;justify-content:space-between;align-items:center;gap:8px}#clear{padding:6px 10px}#diag{font-size:13px;white-space:pre-wrap}input,select{width:100%;padding:10px;margin:6px 0 10px;border:1px solid var(--line);border-radius:8px;background:#111b14;color:var(--ink)}#kbitems{margin:12px 0}#kbdetail button{margin:4px}#kbchips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 12px}#kbchips button{padding:8px 10px;font-size:12px}#scenario{margin-top:12px}#suggest{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}#suggest button{padding:8px 10px;font-size:12px}.msg.bot{border-left:3px solid var(--green)}.phase{font-size:12px;color:var(--muted);margin:0 0 8px}footer{margin-top:16px;font-size:12px;color:var(--muted)}
</style></head><body><main><header><div><h1>SurvivalGPT-32</h1><small>Диалог · история на устройстве · v1.5</small></div><span class="status" id="status">Проверка…</span></header><p class="notice">Диалог с уточнениями и follow-up. История хранится в браузере/приложении (localStorage). Ответы — только из локальной базы. При угрозе жизни — 112.</p><section class="panel"><div class="row"><h2>Диалог с помощником</h2><button class="secondary" id="clear" type="button">Очистить историю</button></div><p class="phase" id="phase">Новый диалог</p><div id="log" aria-live="polite"></div><div id="suggest"></div><form id="ask"><label for="q" class="muted">Сообщение</label><textarea id="q" required maxlength="350" placeholder="Опишите ситуацию или задайте уточнение…"></textarea><button id="send">Отправить</button></form></section><section class="panel"><h2>Справочник · пошаговые инструкции</h2><p class="muted" id="kbinfo">Загрузка…</p><form id="kbform"><label for="kbq">Поиск по названию и тегам</label><input id="kbq" maxlength="85" placeholder="Например: гроза"><label for="kbcat">Категория</label><select id="kbcat"><option value="">Все категории</option></select><button>Найти</button></form><div id="kbchips" aria-label="Быстрые категории"></div><div class="grid" id="kbitems"></div><button id="kbmore" class="secondary" type="button" hidden>Ещё карточки</button><div id="kbdetail" aria-live="polite"></div><div id="scenario" class="muted"></div><h2 style="margin-top:20px">Быстрые темы</h2><div class="grid" id="topics"></div></section><section class="panel"><h2>Состояние устройства</h2><div id="diag">Нет данных</div><button class="secondary" id="refresh" type="button">Обновить</button></section><section class="panel"><h2>Инженерные калькуляторы</h2><form id="calcform"><label>Расчёт</label><select id="calctype"></select><div id="calcfields"></div><button>Рассчитать на ESP32</button></form><div class="msg" id="calcresult" aria-live="polite"></div><p class="muted">Расчётные значения, не гарантии безопасности и не проект электрической установки.</p></section>
<section class="panel"><h2>Заметки, журнал и локальный чат</h2><p class="muted">Записи хранятся на ESP32; доступны всем подключённым клиентам. Время сообщает телефон, а не часы ESP32. Не отправляйте секреты.</p><form id="logform"><label>Раздел</label><select id="logkind"><option value="notes">Заметки и журнал</option><option value="chat">Общий чат</option></select><label>Имя / позывной</label><input id="logname" maxlength="24"><label>Сообщение</label><textarea id="logtext" maxlength="230" required></textarea><button>Сохранить / отправить</button></form><button type="button" class="secondary" id="logrefresh">Обновить</button><div id="logitems" aria-live="polite"></div></section>
<section class="panel"><button type="button" class="secondary" id="adminshow" style="width:100%">Сервис / обновление устройства</button><div id="adminwrap" hidden><h2>Управление устройством</h2><p class="muted">Ключ администратора — в Serial Monitor. Перед обновлением файлы проверяются; после записи ESP32 перезапускается.</p><label>Ключ администратора</label><input id="admin" type="password" autocomplete="off"><div id="adminstatus" class="msg">Нет данных</div><button id="adminrefresh" type="button" class="secondary">Проверить хранилище</button><form id="uploadform"><label>Формат обновления</label><select id="upkind"><option value="kb">База знаний (.skb)</option><option value="model">Модели (.smd)</option></select><label>Локальный файл</label><input id="upfile" type="file" accept=".skb,.smd,application/octet-stream" required><progress id="upprogress" value="0" max="100" style="width:100%;height:18px"></progress><div id="upstatus" aria-live="polite">0% · Ожидание файла</div><button id="upbtn">Загрузить и проверить</button><button type="button" class="secondary" id="upcancel" disabled>Отменить</button></form><button type="button" class="secondary" id="resetmodel">Вернуть встроенные модели</button><button type="button" class="secondary" id="clearlog">Очистить выбранный журнал</button><form id="sleepform"><label>Глубокий сон (минуты, 1–60)</label><input type="number" id="sleepminutes" min="1" max="60" value="10" required><button>Усыпить ESP32</button></form><div id="adminmsg" aria-live="polite" class="muted"></div></div></section>
<footer>Без облака, внешних шрифтов и аналитики. Источники указаны для последующей сверки; интернет для карточек не требуется. Записи журнала хранятся локально на устройстве.</footer></main><script>
const $=id=>document.getElementById(id);let busy=false;async function api(path,opts={}){const ctrl=new AbortController();const timer=setTimeout(()=>ctrl.abort(),120000);try{const r=await fetch(path,{...opts,signal:ctrl.signal,cache:'no-store'});if(!r.ok)throw Error('HTTP '+r.status);return await r.json()}finally{clearTimeout(timer)}}
const STORE='sgpt32-dialog-v3',MAXM=48;
function shortTitle(t,n){t=String(t||'');return t.length>n?t.slice(0,n-1)+'…':t}
function prepItems(ans){
 const lines=String(ans||'').split(/\n/);const out=[];let on=false;
 for(const ln of lines){
  const s=ln.trim();
  if(/^(Что подготовить|Нужно:)/i.test(s)){on=true;continue}
  if(on&&(/^(Пошагово|Шаги:|Не делать|Не:|Когда звонить|112:|Цель:|Ограничение)/i.test(s)||s==='')){if(out.length)break;continue}
  if(on&&/^[—\-]\s*/.test(s)){const x=s.replace(/^[—\-]\s*/,'').trim();if(x.length>2&&x.length<72)out.push(x)}
 }
 return out.slice(0,4)
}
function firstStep(ans){
 const m=String(ans||'').match(/(?:Пошагово|Шаги):\s*\n\s*1\)\s*([^\n]+)/);
 return m?m[1].trim().slice(0,90):''
}
function relatedOpts(card){
 const rel=String(card.related||'').split(',').map(s=>s.trim()).filter(Boolean).slice(0,3);
 return rel.map(id=>'Открыть: '+id)
}
function clarifyFor(card,userQ){
 const T=shortTitle(card.title||card.id,52);
 const ql=String(userQ||'').toLowerCase();
 const steps=[];
 // 1) Confirm THIS card; offer related ids as alternatives (not generic lifestyle Qs)
 const conf={k:'confirm',q:'Карточка: «'+T+'». Подходит?',o:['Да — эта','Сразу текст инструкции']};
 relatedOpts(card).forEach(x=>conf.o.push(x));
 conf.o.push('Не то — перефразирую');
 steps.push(conf);
 // 2) Only from THIS card body: prep list or first step
 const prep=prepItems(card.answer);
 if(prep.length){
  const hit=prep.some(p=>ql.includes(p.toLowerCase().slice(0,10)));
  if(!hit)steps.push({k:'detail',q:'Из инструкции «'+T+'» — что у вас уже есть?',o:prep.concat(['Ничего из этого','Есть почти всё'])});
 }else{
  const st=firstStep(card.answer);
  if(st&&!ql.includes(st.toLowerCase().slice(0,12)))steps.push({k:'detail',q:'По «'+T+'»: уже сделали первый шаг?',o:['Ещё нет — с начала','Частично','Уже сделал(а): дальше']});
 }
 return steps.slice(0,2);
}
let S={msgs:[],topic:null,card:null,phase:'idle',queue:[],qi:0,answers:{},seed:''};
function save(){try{const c={...S,msgs:S.msgs.slice(-MAXM)};localStorage.setItem(STORE,JSON.stringify(c))}catch(e){}}
function loadS(){try{const x=JSON.parse(localStorage.getItem(STORE)||'null');if(x&&Array.isArray(x.msgs)){S={msgs:[],topic:null,card:null,phase:'idle',queue:[],qi:0,answers:{},seed:'',...x};}}catch(e){}}
function setPhase(t){const el=$('phase');if(el)el.textContent=t}
const SVG_OK=new Set(['svg','g','path','line','polyline','polygon','rect','circle','ellipse','text','tspan']);
function sanitizeSvg(src){
 try{
  const doc=new DOMParser().parseFromString(String(src||'').trim(),'image/svg+xml');
  if(doc.querySelector('parsererror'))return null;
  const root=doc.documentElement;if(!root||root.localName.toLowerCase()!=='svg')return null;
  const walk=n=>{
   if(n.nodeType===1){
    const name=n.localName.toLowerCase();
    if(!SVG_OK.has(name)){n.replaceWith(...n.childNodes);return}
    [...n.attributes].forEach(a=>{
     const an=a.name.toLowerCase(),av=a.value||'';
     if(an.startsWith('on')||an==='href'||an==='xlink:href'||/javascript:/i.test(av))n.removeAttribute(a.name);
    });
    [...n.childNodes].forEach(walk);
   }else if(n.nodeType!==3&&n.nodeType!==8)n.remove();
  };
  walk(root);
  const out=document.createElementNS('http://www.w3.org/2000/svg','svg');
  for(const a of root.attributes)out.setAttribute(a.name,a.value);
  if(!out.getAttribute('xmlns'))out.setAttribute('xmlns','http://www.w3.org/2000/svg');
  if(!out.getAttribute('width'))out.setAttribute('width','100%');
  while(root.firstChild)out.appendChild(document.importNode(root.firstChild,true));
  return out;
 }catch(e){return null}
}
function fillRich(el,text){
 el.replaceChildren();
 const s=String(text??'');
 const re=/:::svg\r?\n([\s\S]*?)\r?\n:::|:::ascii\r?\n([\s\S]*?)\r?\n:::/g;
 let last=0,m;
 while((m=re.exec(s))){
  if(m.index>last){const t=document.createElement('span');t.textContent=s.slice(last,m.index);el.append(t)}
  if(m[1]!=null){const w=document.createElement('div');w.className='svgwrap';const svg=sanitizeSvg(m[1]);if(svg)w.append(svg);else{const f=document.createElement('span');f.textContent='[схема недоступна]';w.append(f)}el.append(w)}
  else{const p=document.createElement('pre');p.className='diagram';p.textContent=m[2];el.append(p)}
  last=m.index+m[0].length;
 }
 if(last<s.length){const t=document.createElement('span');t.textContent=s.slice(last);el.append(t)}
 if(!el.childNodes.length)el.textContent=s;
}
function msg(text,user=false,persist=true){const e=document.createElement('div');e.className='msg'+(user?' user':' bot');if(user)e.textContent=text;else fillRich(e,text);$('log').append(e);$('log').scrollTop=$('log').scrollHeight;if(persist){S.msgs.push({t:text,u:!!user});if(S.msgs.length>MAXM)S.msgs=S.msgs.slice(-MAXM);save()}return e}
function renderCard(t,intro){const body=(intro?intro+'\n\n':'')+t.title+'\n\n'+t.answer;const e=msg(body,false);if(t.source){const d=document.createElement('div');d.className='source';d.textContent='Источник: '+t.source+(t.score!=null?' · релевантность ~'+Math.round(t.score*100)+'%':'');e.append(d)}return e}
function clearSuggest(){const s=$('suggest');if(s)s.replaceChildren()}
function addChip(label,fn){const s=$('suggest');if(!s)return;const b=document.createElement('button');b.type='button';b.className='secondary';b.textContent=label;b.onclick=fn;s.append(b)}
function showClarify(){clearSuggest();const step=S.queue[S.qi];if(!step){deliver();return}setPhase('Уточнение '+(S.qi+1)+'/'+S.queue.length);msg(step.q,false);(step.o||[]).forEach(opt=>addChip(opt,()=>answerClarify(opt,false)));addChip('Пропустить уточнения',()=>{S.qi=S.queue.length;clearSuggest();deliver()})}
function answerClarify(opt,alreadyUser){if(!alreadyUser)msg(opt,true);const step=S.queue[S.qi];if(!step){deliver();return}S.answers[step.q]=opt;clearSuggest();save();
 if(step.k==='confirm'){
  if(/^Открыть:\s*/.test(opt)){const id=opt.replace(/^Открыть:\s*/,'').trim();followRelated(id).then(()=>{S.phase='answer'});return}
  if(/не то|перефраз/i.test(opt)){resetTopic();msg('Опишите ситуацию другими словами (что случилось и что есть под рукой).',false);setPhase('Уточните запрос');return}
  if(/сразу/i.test(opt)){S.qi=S.queue.length;deliver();return}
  S.qi++;if(S.qi>=S.queue.length)deliver();else showClarify();return}
 S.qi++;
 if(/112/.test(opt))msg('Если есть угроза жизни — немедленно звоните 112. Инструкция ниже не заменяет службы.',false);
 if(S.qi>=S.queue.length)deliver();else showClarify()}
async function deliver(){clearSuggest();if(!S.card){setPhase('Нет карточки');return}const bits=Object.entries(S.answers).map(([k,v])=>v);const intro=bits.length?'Учитывая ваши ответы ('+bits.join('; ')+'), вот инструкция из локальной базы:':'Вот инструкция из локальной базы:';setPhase('Тема: '+(S.card.title||S.topic||''));renderCard(S.card,intro);S.phase='answer';save();showFollowups()}
function showFollowups(){clearSuggest();const rel=(S.card&&S.card.related?String(S.card.related):'').split(',').filter(Boolean).slice(0,4);rel.forEach(id=>addChip('Дальше: '+id,()=>followRelated(id)));['А если нет нужного снаряжения?','Что делать дальше?','Когда звонить 112?','Другая тема'].forEach(t=>addChip(t,()=>{if(t==='Другая тема'){resetTopic();msg('Опишите новую ситуацию.',false);setPhase('Новый диалог');clearSuggest();return}$('q').value=t;$('ask').requestSubmit()}))}
async function followRelated(id){clearSuggest();try{const a=await api('/api/kb/card?id='+encodeURIComponent(id));S.card=a;S.topic=a.title;S.phase='answer';save();renderCard(a,'Связанный шаг:');showFollowups()}catch(e){msg('Карточка недоступна.',false)}}
function resetTopic(){S.topic=null;S.card=null;S.phase='idle';S.queue=[];S.qi=0;S.answers={};S.seed='';save()}
function rebuildLog(){$('log').replaceChildren();for(const m of S.msgs){const e=document.createElement('div');e.className='msg'+(m.u?' user':' bot');if(m.u)e.textContent=m.t;else fillRich(e,m.t);$('log').append(e)}if(S.phase==='clarify'&&S.queue[S.qi])showClarify();else if(S.phase==='answer'&&S.card)showFollowups();else setPhase(S.msgs.length?'Продолжение диалога':'Новый диалог')}
function isFollowup(q){if(!S.card||S.phase!=='answer')return false;const s=q.toLowerCase();return q.length<80||/^(а если|что дальше|а как|нет |да |когда |можно ли|а без|уточн)/i.test(s)}
function buildQuery(q){if(!isFollowup(q))return q;const ctx=[S.topic||'',S.card&&S.card.category||'',...Object.values(S.answers)].filter(Boolean).join(' ');return(ctx+' '+q).slice(0,350)}
async function dialogAsk(q){busy=true;$('send').disabled=true;$('q').value='';clearSuggest();try{if(S.phase==='clarify'){answerClarify(q,false);return}msg(q,true);const query=buildQuery(q);const p=await post('/api/rag',{q:query});if(!p.accepted||!p.items||!p.items.length){msg('В локальной базе нет достаточно релевантных сведений. Уточните вопрос или откройте справочник.',false);S.phase='idle';save();setPhase('Ничего не найдено');return}let top=p.items[0];try{const full=await api('/api/kb/card?id='+encodeURIComponent(top.id));top={...top,...full}}catch(_){ }S.seed=q;S.card=top;S.topic=top.title;if(isFollowup(q)){S.phase='answer';save();renderCard(top,'Продолжение по вашей теме:');showFollowups();return}S.answers={};S.queue=clarifyFor(top,q);S.qi=0;S.phase='clarify';save();if(/112|угроз|крови|не дыш|пожар|газ/i.test(q))msg('Если ситуация угрожает жизни — сначала 112, затем читайте шаги.',false);showClarify()}catch(e){msg('Ошибка диалога: '+e.message,false)}finally{busy=false;$('send').disabled=false}}
function render(t,p){renderCard(t,null)}

async function refresh(){try{const s=await api('/api/status');$('status').textContent=s.preview?'ДЕМО':'● ЛОКАЛЬНО';if(s.preview)$('admin').placeholder='Ключ демо: preview-only';$('diag').textContent='Версия: '+s.version+'\nМодель: '+s.parameters+' параметров\nГенератор: '+(s.lm_parameters??'—')+' параметров\nСвободная RAM: '+(s.heap===null?'—':s.heap+' байт')+'\nFlash: '+(s.flash===null?'—':s.flash+' байт')+'\nКлиенты: '+(s.clients??'—');}catch(e){$('status').textContent='НЕТ СВЯЗИ';$('diag').textContent='Подключитесь к Wi-Fi ESP32 и обновите страницу.'}}


let cursor=0,kbq='',kbcat='',kbbusy=false;async function catalog(){try{const t=await api('/api/topics');$('topics').replaceChildren();for(const a of t){if(a.id==='unknown')continue;const b=document.createElement('button');b.type='button';b.className='secondary';b.textContent=a.title;b.onclick=()=>{kbcard(a.id);$('kbdetail').scrollIntoView({behavior:'smooth',block:'start'})};$('topics').append(b)}}catch(e){$('topics').textContent='Справочник недоступен.'}}
async function kbcard(id){try{const a=await api('/api/kb/card?id='+encodeURIComponent(id));const d=$('kbdetail');d.replaceChildren();const h=document.createElement('h2');h.textContent=a.title;d.append(h);const b=document.createElement('div');b.className='msg';fillRich(b,a.answer);d.append(b);const s=document.createElement('div');s.className='source';s.textContent='Источник: '+a.source+' · '+a.category+' · '+a.tags;d.append(s);const rel=a.related.split(',').filter(Boolean);for(const ref of rel){const btn=document.createElement('button');btn.className='secondary';btn.textContent='Связано: '+ref;btn.onclick=()=>kbcard(ref);d.append(btn)}const sc=$('scenario');sc.replaceChildren();if(rel.length){const t=document.createElement('div');t.textContent='Сценарий (цепочка related): '+a.id+' → '+rel.join(' → ');sc.append(t)}}catch(e){$('kbdetail').textContent='Карточка недоступна.'}}
async function kbsearch(reset){if(kbbusy)return;kbbusy=true;try{if(reset){cursor=0;kbq=$('kbq').value;kbcat=$('kbcat').value;$('kbitems').replaceChildren();$('kbdetail').replaceChildren();$('scenario').replaceChildren()}const r=await api('/api/kb/search?'+new URLSearchParams({q:kbq,category:kbcat,cursor}));for(const a of r.items){const b=document.createElement('button');b.className='secondary';b.textContent=a.title;b.onclick=()=>kbcard(a.id);$('kbitems').append(b)}cursor=r.next;$('kbmore').hidden=cursor===null;if(reset&&!r.items.length)$('kbitems').textContent='Ничего не найдено.'}catch(e){$('kbitems').textContent='Ошибка чтения базы.';$('kbmore').hidden=true}finally{kbbusy=false}}
async function kbload(){try{const s=await api('/api/kb/status');$('kbinfo').textContent=s.count+' карточек · '+Math.round(s.bytes/1024)+' КиБ · '+s.origin;const cats=await api('/api/kb/categories');$('kbcat').replaceChildren(new Option('Все категории',''));const chips=$('kbchips');chips.replaceChildren();const all=document.createElement('button');all.type='button';all.className='secondary';all.textContent='Все';all.onclick=()=>{$('kbcat').value='';$('kbq').value='';kbsearch(true)};chips.append(all);for(const c of cats){$('kbcat').append(new Option(c,c));const b=document.createElement('button');b.type='button';b.className='secondary';b.textContent=c;b.onclick=()=>{$('kbcat').value=c;$('kbq').value='';kbsearch(true)};chips.append(b)}await kbsearch(true)}catch(e){$('kbinfo').textContent='База недоступна.'}}
$('kbform').onsubmit=e=>{e.preventDefault();kbsearch(true)};$('kbmore').onclick=()=>kbsearch(false);kbload();
const post=(path,data,admin=false)=>api(path,{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded','X-Survival-Client':'1',...(admin?{'X-Survival-Admin':$('admin').value.trim()}: {})},body:new URLSearchParams(data)});
$('ask').onsubmit=async e=>{e.preventDefault();if(busy)return;const q=$('q').value.trim();if(!q)return;await dialogAsk(q)};
$('clear').onclick=()=>{if(!confirm('Очистить историю диалога на этом устройстве?'))return;S={msgs:[],topic:null,card:null,phase:'idle',queue:[],qi:0,answers:{},seed:''};try{localStorage.removeItem(STORE)}catch(e){}$('log').replaceChildren();clearSuggest();setPhase('Новый диалог')};
$('refresh').onclick=()=>{refresh();catalog()};loadS();rebuildLog();refresh();catalog();
// RAG extracts source-grounded cards; the GRU never invents emergency guidance.
const calculations={power:['Мощность','Вольты (В)','Ток (А)',null,'Вт'],current:['Ток','Мощность (Вт)','Напряжение (В)',null,'А'],resistance:['Сопротивление','Напряжение (В)','Ток (А)',null,'Ом'],runtime:['Время работы аккумулятора','Энергия (Вт·ч)','Нагрузка (Вт)','Доступная доля энергии (%)','ч'],energy:['Потреблённая энергия','Мощность (Вт)','Время (ч)',null,'Вт·ч'],distance:['Расстояние','Скорость (км/ч)','Время (ч)',null,'км'],water:['Объём воды','Людей','Дней','Литров на человека в день','л'],fuel:['Расход топлива','Расстояние (км)','Расход (л/100 км)',null,'л'],solar:['Энергия солнечной панели','Мощность (Вт)','Эквивалентные солнечные часы','Эффективность (%)','Вт·ч'],pace:['Темп','Дистанция (км)','Время (мин)',null,'мин/км'],back_azimuth:['Обратный азимут','Азимут (°)',null,null,'°'],pack_weight:['Масса рюкзака','База (кг)','Вода/еда (кг)','Прочее (кг)','кг'],radio_horizon:['Горизонт радио','Высота антенны A (м)','Высота антенны B (м)',null,'км'],water_group:['Запас воды на группу','Людей','Часов','Литров на человека в час','л']};
for(const [k,v] of Object.entries(calculations))$('calctype').append(new Option(v[0],k));function calcFields(){const f=$('calcfields'),v=calculations[$('calctype').value];f.replaceChildren();for(let i=1;i<=3;i++){if(!v[i])continue;const l=document.createElement('label');l.textContent=v[i];const a=document.createElement('input');a.type='number';a.min='0';a.max='1000000000';a.step='any';a.required=true;a.id='calc'+i;f.append(l,a)}}$('calctype').onchange=calcFields;calcFields();$('calcform').onsubmit=async e=>{e.preventDefault();try{const v=await api('/api/calc?'+new URLSearchParams({type:$('calctype').value,a:$('calc1').value,b:$('calc2').value,c:$('calc3')?.value??0}));$('calcresult').textContent=v.result+' '+calculations[$('calctype').value][4]}catch(e){$('calcresult').textContent='Некорректные данные / '+e.message}};
let logBusy=false;async function logRefresh(){if(logBusy||document.hidden)return;logBusy=true;try{const k=$('logkind').value,r=await api('/api/log?kind='+k);if(k!==$('logkind').value)return;const el=$('logitems');el.replaceChildren();for(const m of r.items){const a=document.createElement('div');a.className='msg';a.textContent=(m.name||'Без имени')+' · '+(m.time||'без даты')+'\n'+m.text;el.append(a)}if(!r.items.length)el.textContent='Записей пока нет.'}catch(e){$('logitems').textContent='Журнал недоступен: '+e.message}finally{logBusy=false}}$('logrefresh').onclick=logRefresh;$('logkind').onchange=logRefresh;$('logform').onsubmit=async e=>{e.preventDefault();try{await post('/api/log',{kind:$('logkind').value,name:$('logname').value,text:$('logtext').value,time:new Date().toISOString()});$('logtext').value='';await logRefresh()}catch(e){$('logitems').textContent='Запись не сохранена: '+e.message}};setInterval(()=>{if($('logkind').value==='chat'&&!uploading&&!busy)logRefresh()},5000);
async function adminRefresh(){try{const s=await api('/api/admin/status');$('adminstatus').textContent='LittleFS: '+(s.fs?'доступна':'не смонтирована')+'\nСвободно: '+s.free+' байт\nМодели: '+(s.model_slot<0?'встроенные':s.model_slot===0?'слот A':'слот B')}catch(e){$('adminstatus').textContent=e.message}}$('adminrefresh').onclick=adminRefresh;
let uploading=false,abortUpload=false;function upProgress(p,t){$('upprogress').value=p;$('upstatus').textContent=p+'% · '+t}$('upcancel').onclick=()=>{abortUpload=true;$('upstatus').textContent+=' · отмена после текущего блока'};
$('uploadform').onsubmit=async e=>{e.preventDefault();if(uploading)return;const file=$('upfile').files[0],kind=$('upkind').value;if(!file||!file.size||file.size>839680||!$('admin').value.trim()){upProgress(0,'Выберите корректный файл и введите ключ');return}if(!confirm('Обновить '+kind+' и перезапустить ESP32?'))return;uploading=true;abortUpload=false;$('upbtn').disabled=true;$('upcancel').disabled=false;let started=false;try{upProgress(0,'Подготовка Flash');await post('/api/update/begin',{kind,size:file.size},true);started=true;for(let off=0;off<file.size;){if(abortUpload)throw Error('Отменено');const b=new Uint8Array(await file.slice(off,off+1024).arrayBuffer());let hex='';for(const x of b)hex+=x.toString(16).padStart(2,'0');await post('/api/update/chunk',{offset:off,hex},true);off+=b.length;upProgress(Math.floor(95*off/file.size),off+' / '+file.size+' байт подтверждено');}if(abortUpload)throw Error('Отменено');$('upcancel').disabled=true;upProgress(96,'Проверка CRC и формата');const result=await post('/api/update/finish',{},true);started=false;upProgress(100,result.preview?'ДЕМО: файл прошёл проверку, реальной записи Flash нет.':'Запись подтверждена; ESP32 перезапускается. Подключитесь снова.');}catch(e){if(started)try{await post('/api/update/cancel',{},true)}catch(_){}$('upstatus').textContent='Ошибка / '+e.message+'; Проверьте статус после повторного подключения.'}finally{uploading=false;$('upbtn').disabled=false;$('upcancel').disabled=true;}};
async function action(path,data,question){if(uploading||!confirm(question))return;try{const r=await post(path,data,true);$('adminmsg').textContent=r.preview?'ДЕМО: операция смоделирована.':'Команда подтверждена ESP32.'}catch(e){$('adminmsg').textContent='Ошибка: '+e.message}}$('resetmodel').onclick=()=>action('/api/model/reset',{},'Вернуть встроенные модели и перезапустить?');$('clearlog').onclick=()=>action('/api/log/clear',{kind:$('logkind').value},'Удалить весь выбранный журнал?');$('sleepform').onsubmit=e=>{e.preventDefault();action('/api/sleep',{minutes:$('sleepminutes').value},'Устройство отключит BLE и Wi-Fi до окончания таймера. Продолжить?')};if($('adminshow'))$('adminshow').onclick=()=>{const w=$('adminwrap');if(!w)return;w.hidden=!w.hidden;$('adminshow').textContent=w.hidden?'Сервис / обновление устройства':'Скрыть сервис'};logRefresh();adminRefresh();

</script></body></html>
)SURVIVAL";
