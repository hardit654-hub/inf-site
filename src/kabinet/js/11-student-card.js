/* ---------- карточка ученика: что он сделал во всех курсах сразу ---------- */
let SC_ID=0, SC=null, SC_CAT=[];  // кто открыт и его данные (только просмотр, ничего не меняет)
const scDay=ts=>{if(!ts)return"";const d=new Date(ts*1000),n=new Date();
  const dm=Math.floor((new Date(n.toDateString())-new Date(d.toDateString()))/864e5);
  if(dm<=0)return"сегодня";if(dm===1)return"вчера";if(dm<7)return dm+" дн. назад";
  return d.toLocaleDateString("ru-RU",{day:"numeric",month:"short"})+(d.getFullYear()!==n.getFullYear()?" "+d.getFullYear():"")};
/* номер задачи внутри урока = позиция ключа шага (как в движке курса) */
function scPos(l,k){const n=l.keys?l.keys.indexOf(String(k))+1:(/^\d+$/.test(String(k))?+k:0);return n>0?n:0}
function scStat(l,st){
  let done=0,total=0,att=0;
  l.steps.forEach((t,i)=>{if(t!=="task")return;total++;
    const x=st[l.num+"/"+K(l,i)]||{};if(x.ok)done++;if(x.att)att++});
  return{done,total,att};
}
const scTouched=(l,st)=>l.steps.some((t,i)=>t==="task"&&((st[l.num+"/"+K(l,i)]||{}).att));
/* одна задача: подпись, состояние, ответ, когда решена, ссылка на неё */
function scTask(c,l,i,k,st,key){
  const x=st[l.num+"/"+k]||{},cls=x.ok?"ok":(x.att?"bad":""),n=scPos(l,k)||i+1,a=ansText(x.v);
  const bits=[
    (x.ok?"решено":x.att?"не решено":"не начинал")+(x.att?", попыток "+x.att:""),
    x.ok?(SC.solved[key]?scDay(SC.solved[key]):"когда решена — неизвестно"):"",
    a?"ответ: "+a:"",
    x.rev?"смотрел ответ":""].filter(Boolean);
  const label=(l.labels||[])[i]||"";
  const href=c.url+(c.key.match(/-s(\d+)$/)?("?s="+c.key.match(/-s(\d+)$/)[1]):"")+"#"+l.num+"-"+n;
  return `<li class="sc-task ${cls}"><span class="sc-tn">${n}</span>
    <span class="sc-tb"><a href="${esc(href)}" target="_blank" rel="noopener">${label?esc(label):"Задача "+n}</a><small>${esc(bits.join(" · "))}</small></span></li>`;
}
function scLesson(c,l,st){
  const k=scStat(l,st);
  const all=l.steps.map((t,i)=>t==="task"?{i,k:K(l,i)}:null).filter(Boolean);
  // показываем только задачи, которые ученик открывал: остальные — числом внизу
  const seen=all.filter(t=>((st[l.num+"/"+t.k]||{}).att));
  const rest=all.length-seen.length;
  return `<details class="sc-l"${k.done<k.total?" open":""}><summary>
     <b>${esc(LN(l)+" "+l.title)}</b>
     <span class="chip2${k.total&&k.done===k.total?" ok":""}">${k.done}/${k.total} задач</span>
     ${k.att>k.done?`<span class="muted">начинал, но не решил: ${k.att-k.done}</span>`:""}</summary>
    ${seen.length?`<ul class="sc-tasks">${seen.map(t=>scTask(c,l,t.i,t.k,st,c.key+"|"+l.num+"/"+t.k)).join("")}</ul>`:`<p class="muted">Ни одной задачи ещё не открывал.</p>`}
    ${rest?`<p class="muted sc-rest">Не открывал: ${rest} ${rest===1?"задача":"задач"} этого урока.</p>`:""}</details>`;
}
/* карточка целиком: сводка по курсам + раскрытые курсы с уроками и задачами */
function scCard(){
  if(!SC_ID)return"";
  const s=STUDENTS.find(x=>x.id===SC_ID);
  const head=(body)=>`<div class="card edit sc-card" id="scard"><div class="sc-head">
     <h2>${esc(s?s.name:"Ученик")}: что сделано в курсах</h2>
     <button class="btn ghost small" type="button" id="scclose">Закрыть</button></div>
     <p class="sub">Только просмотр: здесь нельзя ничего изменить. Задачи, которые ученик ещё не открывал, не показаны.</p>${body}</div>`;
  if(!SC)return head(`<div class="loading">Загрузка…</div>`);
  const rows=SC_CAT.map(c=>{
    const p=SC.progress[c.key],st=(p&&p.st)||{};
    const all=c.lessons.filter(l=>l.steps.includes("task"));
    const L=all.filter(l=>scTouched(l,st));
    let d=0,t=0;all.forEach(l=>{const k=scStat(l,st);d+=k.done;t+=k.total});
    return{c,st,L,left:all.length-L.length,d,t,upd:p?p.updated:0};
  }).filter(r=>r.L.length);
  const sum=rows.reduce((a,r)=>{a.d+=r.d;a.t+=r.t;return a},{d:0,t:0});
  const body=rows.length?`<p class="sc-sum">Начато курсов: <b>${rows.length}</b> · решено задач: <b>${sum.d}</b> из <b>${sum.t}</b> <span class="muted">(в начатых курсах)</span></p>
     ${rows.map(r=>`<details class="sc-c"${r.d<r.t?" open":""}><summary>
        <b>${esc(r.c.title)}</b><span class="chip2${r.t&&r.d===r.t?" ok":""}">${r.d}/${r.t} задач</span>
        ${r.upd?`<span class="muted">последнее изменение ${esc(scDay(r.upd))}</span>`:""}</summary>
        ${r.L.map(l=>scLesson(r.c,l,r.st)).join("")}
        ${r.left?`<p class="muted" style="margin:10px 0 2px">Ещё уроков не начато: ${r.left}</p>`:""}
      </details>`).join("")}`
    :`<div class="empty">Ученик пока не решал задачи ни в одном курсе.</div>`;
  return head(body);
}
/* данные ученика: подставляются в уже показанную карточку */
async function loadCard(id){
  try{SC=await api("student_progress",null,{id})}
  catch(e){const c=document.getElementById("scard");
    if(c&&SC_ID===id)c.innerHTML=`<div class="msg">${esc(e.message)}</div>`;return}
  if(SC_ID!==id)return;  // пока грузили, открыли другого ученика или закрыли
  const c=document.getElementById("scard");if(c)c.outerHTML=scCard();bindScCard();
}
/* открыть карточку: показываем сразу, потом подставляем данные */
async function showCard(id){
  if(!STUDENTS.some(x=>x.id===id))return;
  SC_ID=id;SC=null;SC_CAT=await catalog();paneStudents();loadCard(id);
}
function bindScCard(){
  const c=document.getElementById("scard");if(!c)return;
  const b=document.getElementById("scclose");if(b)b.onclick=()=>{SC_ID=0;SC=null;paneStudents()};
  c.scrollIntoView({behavior:"smooth",block:"start"});
}
