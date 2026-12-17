"""Patch web/index.html: multi-turn dialog with localStorage history."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
html = (ROOT / "index.html").read_text(encoding="utf-8")

# CSS for chips / follow-ups
if "#suggest" not in html:
    html = html.replace(
        "#scenario{margin-top:12px}",
        "#scenario{margin-top:12px}#suggest{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}"
        "#suggest button{padding:8px 10px;font-size:12px}.msg.bot{border-left:3px solid var(--green)}"
        ".phase{font-size:12px;color:var(--muted);margin:0 0 8px}",
    )

html = html.replace(
    "Автономный помощник · v1.4",
    "Диалог · история на устройстве · v1.5",
)
html = html.replace(
    "Ответ — пошаговые карточки из локальной базы (не «свободная» генерация текста). Сверяйте с ситуацией. При угрозе жизни — 112.",
    "Диалог с уточнениями и follow-up. История хранится в браузере/приложении (localStorage). Ответы — только из локальной базы. При угрозе жизни — 112.",
)
html = html.replace(
    '<div class="row"><h2>Локальный чат</h2><button class="secondary" id="clear" type="button">Очистить</button></div><div id="log" aria-live="polite"></div><form id="ask"><label for="q" class="muted">Опишите ситуацию</label><textarea id="q" required maxlength="350" placeholder="Например: как сделать воду из ручья безопасной?"></textarea><button id="send">Спросить ESP32</button></form>',
    '<div class="row"><h2>Диалог с помощником</h2><button class="secondary" id="clear" type="button">Очистить историю</button></div>'
    '<p class="phase" id="phase">Новый диалог</p>'
    '<div id="log" aria-live="polite"></div><div id="suggest"></div>'
    '<form id="ask"><label for="q" class="muted">Сообщение</label>'
    '<textarea id="q" required maxlength="350" placeholder="Опишите ситуацию или задайте уточнение…"></textarea>'
    '<button id="send">Отправить</button></form>',
)

# Replace chat JS: from msg/render through ask onsubmit and clear
OLD_START = "function msg(text,user=false)"
OLD_END = "// RAG extracts source-grounded cards; the GRU never invents emergency guidance.\n$('ask').onsubmit=async e=>{e.preventDefault();if(busy)return;const q=$('q').value.trim();if(!q)return;busy=true;$('send').disabled=true;msg(q,true);$('q').value='';try{const p=await post('/api/rag',{q});if(!p.accepted||!p.items.length)msg('В локальной базе нет достаточно релевантных сведений. Уточните вопрос или откройте справочник.');else{msg('Найденные материалы (проверьте соответствие ситуации):');for(const t of p.items)render(t);}}catch(e){msg('Ошибка локального поиска: '+e.message)}finally{busy=false;$('send').disabled=false}};"

# Find and replace the block more carefully
import re

DIALOG_JS = r'''
const STORE='sgpt32-dialog-v1',MAXM=48;
const CLARIFY={
'Вода':[{q:'Где вы сейчас?',o:['Дома','В лесу / походе','В городе']},{q:'Можете кипятить воду?',o:['Да','Нет','Не уверен']}],
'Первая помощь':[{q:'Есть угроза жизни прямо сейчас?',o:['Да — звоню 112','Нужна инструкция','Не уверен']},{q:'Пострадавший в сознании?',o:['Да','Нет / неясно','Я один']}],
'Пожар':[{q:'Вы уже вне опасной зоны?',o:['Да, снаружи','Нет, внутри','Не уверен']},{q:'Есть сильный дым?',o:['Да','Нет','Не знаю']}],
'Холод':[{q:'Есть сухое укрытие?',o:['Да','Нет','Частично']},{q:'Одежда мокрая?',o:['Да','Нет']}],
'Лес':[{q:'Вы потеряли ориентировку?',o:['Да','Нет, нужна подготовка','Частично']},{q:'Есть связь (связь/112)?',o:['Да','Слабая','Нет']}],
'Стихия':[{q:'Есть официальное оповещение?',o:['Да','Нет','Не знаю']},{q:'Нужна эвакуация или укрытие?',o:['Эвакуация','Укрытие','Неясно']}],
'Энергия':[{q:'Используете генератор?',o:['Да / планирую','Нет','Только фонари/пауэрбанк']},{q:'Есть датчик CO?',o:['Да','Нет','Не знаю']}],
'Город':[{q:'Вы дома или на улице?',o:['Дома','На улице','В транспорте']},{q:'Срочность',o:['Срочно','Могу подождать']}],
_:[ {q:'Насколько срочно?',o:['Срочно','Могу подождать']},{q:'Что нужно в ответе?',o:['Пошагово','Кратко','Связанные шаги']} ]
};
function clarifyFor(cat){const a=CLARIFY[cat];return (Array.isArray(a)?a:CLARIFY._).slice(0,2)}
let S={msgs:[],topic:null,card:null,phase:'idle',queue:[],qi:0,answers:{},seed:''};
function save(){try{const c={...S,msgs:S.msgs.slice(-MAXM)};localStorage.setItem(STORE,JSON.stringify(c))}catch(e){}}
function loadS(){try{const x=JSON.parse(localStorage.getItem(STORE)||'null');if(x&&Array.isArray(x.msgs)){S={msgs:[],topic:null,card:null,phase:'idle',queue:[],qi:0,answers:{},seed:'',...x};}}catch(e){}}
function setPhase(t){const el=$('phase');if(el)el.textContent=t}
function msg(text,user=false,persist=true){const e=document.createElement('div');e.className='msg'+(user?' user':' bot');e.textContent=text;$('log').append(e);$('log').scrollTop=$('log').scrollHeight;if(persist){S.msgs.push({t:text,u:!!user});if(S.msgs.length>MAXM)S.msgs=S.msgs.slice(-MAXM);save()}return e}
function renderCard(t,intro){const body=(intro?intro+'\n\n':'')+t.title+'\n\n'+t.answer;const e=msg(body,false);if(t.source){const d=document.createElement('div');d.className='source';d.textContent='Источник: '+t.source+(t.score!=null?' · релевантность ~'+Math.round(t.score*100)+'%':'');e.append(d)}return e}
function clearSuggest(){const s=$('suggest');if(s)s.replaceChildren()}
function addChip(label,fn){const s=$('suggest');if(!s)return;const b=document.createElement('button');b.type='button';b.className='secondary';b.textContent=label;b.onclick=fn;s.append(b)}
function showClarify(){clearSuggest();const step=S.queue[S.qi];if(!step){deliver();return}setPhase('Уточнение '+(S.qi+1)+'/'+S.queue.length);msg(step.q,false);(step.o||[]).forEach(opt=>addChip(opt,()=>answerClarify(opt,false)));addChip('Пропустить уточнения',()=>{S.qi=S.queue.length;clearSuggest();deliver()})}
function answerClarify(opt,alreadyUser){if(!alreadyUser)msg(opt,true);const step=S.queue[S.qi];if(!step){deliver();return}S.answers[step.q]=opt;S.qi++;clearSuggest();save();if(/112/.test(opt)){msg('Если есть угроза жизни — немедленно звоните 112. Инструкция ниже не заменяет службы.',false)}if(S.qi>=S.queue.length)deliver();else showClarify()}
async function deliver(){clearSuggest();if(!S.card){setPhase('Нет карточки');return}const bits=Object.entries(S.answers).map(([k,v])=>v);const intro=bits.length?'Учитывая ваши ответы ('+bits.join('; ')+'), вот инструкция из локальной базы:':'Вот инструкция из локальной базы:';setPhase('Тема: '+(S.card.title||S.topic||''));renderCard(S.card,intro);S.phase='answer';save();showFollowups()}
function showFollowups(){clearSuggest();const rel=(S.card&&S.card.related?String(S.card.related):'').split(',').filter(Boolean).slice(0,4);rel.forEach(id=>addChip('Дальше: '+id,()=>followRelated(id)));['А если нет нужного снаряжения?','Что делать дальше?','Когда звонить 112?','Другая тема'].forEach(t=>addChip(t,()=>{if(t==='Другая тема'){resetTopic();msg('Опишите новую ситуацию.',false);setPhase('Новый диалог');clearSuggest();return}$('q').value=t;$('ask').requestSubmit()}))}
async function followRelated(id){clearSuggest();try{const a=await api('/api/kb/card?id='+encodeURIComponent(id));S.card=a;S.topic=a.title;S.phase='answer';save();renderCard(a,'Связанный шаг:');showFollowups()}catch(e){msg('Карточка недоступна.',false)}}
function resetTopic(){S.topic=null;S.card=null;S.phase='idle';S.queue=[];S.qi=0;S.answers={};S.seed='';save()}
function rebuildLog(){$('log').replaceChildren();for(const m of S.msgs){const e=document.createElement('div');e.className='msg'+(m.u?' user':' bot');e.textContent=m.t;$('log').append(e)}if(S.phase==='clarify'&&S.queue[S.qi])showClarify();else if(S.phase==='answer'&&S.card)showFollowups();else setPhase(S.msgs.length?'Продолжение диалога':'Новый диалог')}
function isFollowup(q){if(!S.card||S.phase!=='answer')return false;const s=q.toLowerCase();return q.length<80||/^(а если|что дальше|а как|нет |да |когда |можно ли|а без|уточн)/i.test(s)}
function buildQuery(q){if(!isFollowup(q))return q;const ctx=[S.topic||'',S.card&&S.card.category||'',...Object.values(S.answers)].filter(Boolean).join(' ');return(ctx+' '+q).slice(0,350)}
async function dialogAsk(q){busy=true;$('send').disabled=true;$('q').value='';clearSuggest();try{if(S.phase==='clarify'){answerClarify(q,false);return}msg(q,true);const query=buildQuery(q);const p=await post('/api/rag',{q:query});if(!p.accepted||!p.items||!p.items.length){msg('В локальной базе нет достаточно релевантных сведений. Уточните вопрос или откройте справочник.',false);S.phase='idle';save();setPhase('Ничего не найдено');return}let top=p.items[0];try{const full=await api('/api/kb/card?id='+encodeURIComponent(top.id));top={...top,...full}}catch(_){ }S.seed=q;S.card=top;S.topic=top.title;if(isFollowup(q)){S.phase='answer';save();renderCard(top,'Продолжение по вашей теме:');showFollowups();return}S.answers={};S.queue=clarifyFor(top.category||'');S.qi=0;S.phase='clarify';save();if(/112|угроз|крови|не дыш|пожар|газ/i.test(q))msg('Если ситуация угрожает жизни — сначала 112, затем читайте шаги.',false);showClarify()}catch(e){msg('Ошибка диалога: '+e.message,false)}finally{busy=false;$('send').disabled=false}}
function render(t,p){renderCard(t,null)}
'''

# Remove old msg/render and clear/ask handlers that conflict
# 1) Replace function msg...render... through catalog setup clear
html2 = html
# Remove duplicate ask that uses rag at the end - replace dialog block

# Cut from "function msg" first occurrence to just before "async function catalog" OR keep catalog
m = re.search(r"function msg\(text,user=false\).*?\$\('clear'\)\.onclick=.*?refresh\(\);catalog\(\);", html2, re.S)
if not m:
    raise SystemExit("anchor msg/clear block not found")

# Keep refresh and catalog - extract them from old or leave after
replacement = DIALOG_JS + "\nasync function refresh(){try{const s=await api('/api/status');$('status').textContent=s.preview?'ДЕМО':'● ЛОКАЛЬНО';if(s.preview)$('admin').placeholder='Ключ демо: preview-only';$('diag').textContent='Версия: '+s.version+'\\nМодель: '+s.parameters+' параметров\\nГенератор: '+(s.lm_parameters??'—')+' параметров\\nСвободная RAM: '+(s.heap===null?'—':s.heap+' байт')+'\\nFlash: '+(s.flash===null?'—':s.flash+' байт')+'\\nКлиенты: '+(s.clients??'—');}catch(e){$('status').textContent='НЕТ СВЯЗИ';$('diag').textContent='Подключитесь к Wi-Fi ESP32 и обновите страницу.'}}"

# The original had refresh+catalog in the matched block. Re-add catalog call later.
html2 = html2[: m.start()] + replacement + "\n" + html2[m.end() :]

# Fix catalog - still exists later? Original had catalog inside matched block. Need catalog function.
if "async function catalog()" not in html2:
    cat = (
        "async function catalog(){try{const t=await api('/api/topics');$('topics').replaceChildren();"
        "for(const a of t){if(a.id==='unknown')continue;const b=document.createElement('button');b.type='button';b.className='secondary';b.textContent=a.title;"
        "b.onclick=()=>{kbcard(a.id);$('kbdetail').scrollIntoView({behavior:'smooth',block:'start'})};$('topics').append(b)}}"
        "catch(e){$('topics').textContent='Справочник недоступен.'}}"
    )
    html2 = html2.replace("async function kbcard", cat + "\nasync function kbcard")

# Drop legacy single-shot RAG ask handler if still present
html2 = re.sub(
    r"// RAG extracts source-grounded cards; the GRU never invents emergency guidance\.\n"
    r"\$\('ask'\)\.onsubmit=async e=>\{e\.preventDefault\(\);if\(busy\)return;const q=\$\('q'\)\.value\.trim\(\);if\(!q\)return;busy=true;\$\('send'\)\.disabled=true;msg\(q,true\);\$\('q'\)\.value='';try\{const p=await post\('/api/rag',\{q\}\);if\(!p\.accepted\|\|!p\.items\.length\)msg\('В локальной базе нет достаточно релевантных сведений\. Уточните вопрос или откройте справочник\.'\);else\{msg\('Найденные материалы \(проверьте соответствие ситуации\):'\);for\(const t of p\.items\)render\(t\);\}\}catch\(e\)\{msg\('Ошибка локального поиска: '\+e\.message\)\}finally\{busy=false;\$\('send'\)\.disabled=false\}\};",
    "",
    html2,
)
html2 = re.sub(
    r"\$\('ask'\)\.onsubmit=async e=>\{e\.preventDefault\(\);if\(busy\)return;const q=\$\('q'\)\.value\.trim\(\);if\(!q\)return;busy=true;\$\('send'\)\.disabled=true;msg\(q,true\);\$\('q'\)\.value='';try\{const p=await post\('/api/rag',\{q\}\);.*?finally\{busy=false;\$\('send'\)\.disabled=false\}\};",
    "",
    html2,
    count=1,
    flags=re.S,
)

# Insert after post definition
post_anchor = "const post=(path,data,admin=false)=>api(path,{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded','X-Survival-Client':'1',...(admin?{'X-Survival-Admin':$('admin').value.trim()}: {})},body:new URLSearchParams(data)});"
if post_anchor not in html2:
    raise SystemExit("post() not found")
html2 = html2.replace(
    post_anchor,
    post_anchor
    + "\n$('ask').onsubmit=async e=>{e.preventDefault();if(busy)return;const q=$('q').value.trim();if(!q)return;await dialogAsk(q)};"
    + "\n$('clear').onclick=()=>{if(!confirm('Очистить историю диалога на этом устройстве?'))return;S={msgs:[],topic:null,card:null,phase:'idle',queue:[],qi:0,answers:{},seed:''};try{localStorage.removeItem(STORE)}catch(e){}$('log').replaceChildren();clearSuggest();setPhase('Новый диалог')};"
    + "\n$('refresh').onclick=()=>{refresh();catalog()};loadS();rebuildLog();refresh();catalog();",
)

(ROOT / "index.html").write_text(html2, encoding="utf-8")
print("patched", len(html2), "ask=", html2.count("dialogAsk"), "STORE=", "STORE" in html2)
