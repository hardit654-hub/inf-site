import json, re
from solve import h, SALT
from gen import VARS, text11
CUSTOM_JS=open("tools/kr3/_custom.js",encoding="utf-8").read()
src=open('src/kr1/index.html',encoding='utf-8').read()
def rep(old,new,cnt=1):
    global src
    assert src.count(old)==cnt,(old[:60],src.count(old))
    src=src.replace(old,new)
rep("<title>Контрольная по информатике</title>","<title>Контрольная работа № 3 по информатике</title>")
rep("<h1>Контрольная работа: задания 1, 4, 11, 12</h1>","<h1>Контрольная работа № 3: задания 1, 4, 11, 12</h1>")
rep('''    <button class="tab" role="tab" id="tab-1" data-v="1">Вариант 1</button>
    <button class="tab" role="tab" id="tab-2" data-v="2">Вариант 2</button>''',"\n".join(f'    <button class="tab" role="tab" id="tab-{i}" data-v="{i}">Вариант {i}{" · на исправление" if i==5 else ""}</button>' for i in range(1,6)))
rep("ans:{1:{},2:{}}","ans:{1:{},2:{},3:{},4:{},5:{}}",2)
rep('["1","2"].some','["1","2","3","4","5"].some')
rep('const ST_KEY="inf-kr-state",BAK_KEY="inf-kr-backup";','const ST_KEY="inf-kr3-state",BAK_KEY="inf-kr3-backup";')
rep("/^#v([12])$/","/^#v([1-5])$/")
rep("Задания составлены по варианту КЕГЭ «Апробация 14.05.26» (kompege.ru)","Контрольная работа № 3 · задания 1, 4, 11, 12 в формате ЕГЭ")
rep("<h2>Объём информации</h2>","<h2>Пароли и объём информации</h2>")
# задание 11: текст из данных варианта
old=re.search(r'    <p>На предприятии каждой изготовленной детали.*?</p>\n',src).group(0)
rep(old,"    <p>${d.t11}</p>\n")

rep("    <p>${d.t11}</p>\n","    <p>${d.t11}</p>\n    <p><b>Решите это задание двумя способами:</b> вручную (на черновике) и с помощью программы на Python. В поле «Ответ» впишите число, в поле «Программа» — текст вашей программы. Запустить её можно кнопкой «Запустить». Подключать библиотеки не нужно: функции модуля math (ceil, floor, log2 и другие) уже доступны. Программу проверяет учитель.</p>\n")
rep("    ${answerRow(v,11)}","    ${answerRow(v,11)}\n    ${solveBlock(v)}")
rep("function answerRow(v,n){","function solveBlock(v){\n  return `<div class=\"solve\"><label class=\"f\" for=\"c${v}\">Программа на Python<textarea id=\"c${v}\" class=\"codeta\" rows=\"10\" spellcheck=\"false\" autocapitalize=\"off\" autocomplete=\"off\" placeholder=\"Напишите программу, которая находит ответ\"></textarea></label>\n  <div class=\"runbar\"><button class=\"btn ghost\" type=\"button\" id=\"run${v}\">▶ Запустить</button><span class=\"runnote\">Результат выполнения появится ниже</span></div>\n  <pre class=\"runout\" id=\"out${v}\" hidden></pre></div>`;\n}\nfunction answerRow(v,n){")
rep("table.codes td{","textarea{font:15px/1.45 var(--f-body);color:var(--ink);background:var(--paper);border:1px solid var(--line);border-radius:7px;padding:9px 11px;width:100%;resize:vertical}\ntextarea.codeta{font-family:var(--f-mono);font-size:14px;tab-size:4;white-space:pre;font-variant-ligatures:none;font-feature-settings:\"liga\" 0,\"calt\" 0}\ntextarea:disabled{opacity:.85}\n.solve{display:flex;flex-direction:column;gap:10px}\n.runbar{display:flex;gap:12px;align-items:center;flex-wrap:wrap}\n.runbar .btn{padding:8px 16px;font-size:15px}\n.runnote{font-size:13px;color:var(--muted)}\npre.runout{margin:0;padding:10px 12px;background:var(--paper);border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:7px;font:14px/1.45 var(--f-mono);white-space:pre-wrap;word-break:break-word}\npre.runout.err{border-left-color:var(--bad);color:var(--bad)}\ntable.codes td{")
rep("  const locked=!!state.done;\n  document.querySelectorAll(\"input[type=text]:not(#pin)\").forEach(i=>i.disabled=locked);",
"""  {const ta=$("c"+v);ta.value=state.ans[v]["11c"]||"";
    ta.addEventListener("input",()=>{state.ans[v]["11c"]=ta.value;save()});
    ta.addEventListener("keydown",e=>{
      const ins=t=>{if(!document.execCommand("insertText",false,t)){const s=ta.selectionStart;ta.setRangeText(t,s,ta.selectionEnd,"end");ta.dispatchEvent(new Event("input"))}};
      if(e.key==="Tab"&&!e.shiftKey){e.preventDefault();ins("    ")}
      else if(e.key==="Enter"&&!e.ctrlKey&&!e.metaKey&&!e.shiftKey&&ta.selectionStart===ta.selectionEnd){
        const s=ta.selectionStart,line=ta.value.slice(ta.value.lastIndexOf("\\n",s-1)+1,s);
        let ind=(line.match(/^[ \\t]*/)||[""])[0];
        if(/:\\s*(#.*)?$/.test(line.replace(/#.*$/,m=>m)) && line.replace(/#.*$/,"").trimEnd().endsWith(":"))ind+="    ";
        e.preventDefault();ins("\\n"+ind)}
    });
    $("run"+v).addEventListener("click",async()=>{
      const out=$("out"+v),btn=$("run"+v);out.hidden=false;out.className="runout";out.textContent="Выполняется…";btn.disabled=true;
      const r=await runPython(ta.value);btn.disabled=false;
      let t=r.out||"";
      if(!r.ok){out.className="runout err";let m=String(r.err||"Ошибка").replace(/(?:on )?line (\\d+)/g,(x,n)=>"(строка "+Math.max(1,n-1)+")");t+=(t&&!t.endsWith("\\n")?"\\n":"")+m}
      else if(!t.trim())t="(программа ничего не вывела — используйте print)";
      out.textContent=t});
    $("run"+v).disabled=false;}
  const locked=!!state.done;
  document.querySelectorAll("input[type=text]:not(#pin),textarea").forEach(i=>i.disabled=locked);""")
rep("function tasksHTML(v){\n  const d=V[v];", CUSTOM_JS)
rep("const NUMS=[1,4,11,12];","""let SKP=null;
function loadSkulpt(){
  if(SKP)return SKP;
  SKP=new Promise((res,rej)=>{
    const a=document.createElement("script");a.src="https://cdn.jsdelivr.net/npm/skulpt@1.2.0/dist/skulpt.min.js";
    a.onload=()=>{const b=document.createElement("script");b.src="https://cdn.jsdelivr.net/npm/skulpt@1.2.0/dist/skulpt-stdlib.js";b.onload=()=>res();b.onerror=()=>{SKP=null;rej(new Error("stdlib"))};document.head.appendChild(b)};
    a.onerror=()=>{SKP=null;rej(new Error("skulpt"))};document.head.appendChild(a)});
  return SKP;
}
async function runPython(code){
  try{await loadSkulpt()}catch(e){return{ok:false,out:"",err:"Не удалось загрузить Python. Проверьте интернет и попробуйте ещё раз."}}
  return new Promise(resolve=>{
    let out="";
    try{Sk.execLimit=10000;Sk.configure({output:t=>{out+=t},inputfun:()=>"",inputfunTakesPrompt:true,
      read:p=>{const f=Sk.builtinFiles&&Sk.builtinFiles["files"][p];if(f===undefined)throw "Файл не найден: "+p;return f},__future__:Sk.python3})}
    catch(e){return resolve({ok:false,out,err:"Python не загрузился"})}
    Sk.misceval.asyncToPromise(()=>Sk.importMainWithBody("<stdin>",false,"from math import *\\n"+code,true))
      .then(()=>resolve({ok:true,out})).catch(e=>resolve({ok:false,out,err:(e&&e.toString?e.toString():String(e))}));
  });
}
const NUMS=[1,4,11,12];""")
rep('<div class="meta">Сдано ${r.at}. Покажите этот экран учителю.</div>','<div class="meta">Сдано ${r.at}. Покажите этот экран учителю. Ответ на № 11 проверяется автоматически, программу — учитель.</div>')
rep('const empty=NUMS.filter(n=>!(state.ans[state.v][n]||"").trim());','const empty=NUMS.filter(n=>!(state.ans[state.v][n]||"").trim());\n  if(!(state.ans[state.v]["11c"]||"").trim())empty.push("программа к № 11");')
# данные вариантов
def tab(w): 
    return "{"+",".join(f'"{a}-{b}":{x}' for (a,b),x in sorted(w.items()))+"}"
LET=["Г","Д","Е","Ж","З"]
Vjs="const V={\n"
for v,d in VARS.items():
    q=" и ".join(f"из пункта {a} в пункт {b}" for a,b in d['q'])
    t4="["+",".join(f'["{l}","{c}"]' for l,c in zip(LET,d['k']))+"]"
    Vjs+=f' {v}:{{\n  t1:{tab(d["w"])},\n  t1q:"{q}",\n  t4:{t4},\n  t11:{json.dumps(text11(d["t11"]),ensure_ascii=False)},\n  t12:{d["n12"]}\n }}'+",\n"
import base64
IMG1=base64.b64encode(open("sources/1/img1.2.5-1.png","rb").read()).decode()
V5=dict(
 t1="Определите, какова длина дороги из пункта Е в пункт Г.",
 t4="(Е. Джобс) По каналу связи передаются сообщения, содержащие только восемь букв: Х, О, Ч, У, Г, Л, Я, Т; для передачи используется двоичный код, удовлетворяющий условию Фано. Буквы Ч, У, Х, Л, Я имеют коды 10, 000, 001, 011, 110 соответственно. Укажите наименьшую суммарную длину кодовых слов для оставшихся букв.",
 t11="На предприятии каждой изготовленной детали присваивается серийный номер, состоящий из 68 символов. В базе данных для хранения каждого серийного номера отведено одинаковое и минимально возможное число байт. При этом используется посимвольное кодирование серийных номеров, все символы кодируются одинаковым и минимально возможным числом бит. Известно, что для хранения 680 серийных номеров требуется не менее 16 Кбайт памяти. Определите минимально возможную мощность алфавита, используемого для записи серийных номеров. В ответе запишите только целое число.",
)
A5={"1":"40","4":"11","11":"5","12":"999"}
Vjs+=(" 5:{\n  custom:true,\n  img1:\"data:image/png;base64,"+IMG1+"\",\n  t1:"+json.dumps(V5["t1"],ensure_ascii=False)
      +",\n  t4:"+json.dumps(V5["t4"],ensure_ascii=False)+",\n  t11:"+json.dumps(V5["t11"],ensure_ascii=False)+"\n }\n")
Vjs+="};\n"
keys={str(v):{"1":d['a1'],"4":d['a4'],"11":d['a11'],"12":d['a12']} for v,d in VARS.items()}
keys["5"]=A5
KEY={v:{n:h(f"{SALT}|{v}|{n}|{a}") for n,a in dd.items()} for v,dd in keys.items()}
Kjs="const KEY="+json.dumps(KEY,separators=(',',':'))+";\n"
s=src.index("const V={"); e=src.index('const PIN=')
src=src[:s]+Vjs+Kjs+src[e:]
open('kr3.html','w',encoding='utf-8').write(src)
print(len(src),KEY)
