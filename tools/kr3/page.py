import json, re
from solve import h, SALT
from gen import VARS, text11
src=open('src/kr1/index.html',encoding='utf-8').read()
def rep(old,new,cnt=1):
    global src
    assert src.count(old)==cnt,(old[:60],src.count(old))
    src=src.replace(old,new)
rep("<title>Контрольная по информатике</title>","<title>Контрольная работа № 3 по информатике</title>")
rep("<h1>Контрольная работа: задания 1, 4, 11, 12</h1>","<h1>Контрольная работа № 3: задания 1, 4, 11, 12</h1>")
rep('''    <button class="tab" role="tab" id="tab-1" data-v="1">Вариант 1</button>
    <button class="tab" role="tab" id="tab-2" data-v="2">Вариант 2</button>''',"\n".join(f'    <button class="tab" role="tab" id="tab-{i}" data-v="{i}">Вариант {i}</button>' for i in range(1,5)))
rep("ans:{1:{},2:{}}","ans:{1:{},2:{},3:{},4:{}}",2)
rep('["1","2"].some','["1","2","3","4"].some')
rep('const ST_KEY="inf-kr-state",BAK_KEY="inf-kr-backup";','const ST_KEY="inf-kr3-state",BAK_KEY="inf-kr3-backup";')
rep("/^#v([12])$/","/^#v([1-4])$/")
rep("Задания составлены по варианту КЕГЭ «Апробация 14.05.26» (kompege.ru)","Контрольная работа № 3 · задания 1, 4, 11, 12 в формате ЕГЭ")
rep("<h2>Объём информации</h2>","<h2>Пароли и объём информации</h2>")
# задание 11: текст из данных варианта
old=re.search(r'    <p>На предприятии каждой изготовленной детали.*?</p>\n',src).group(0)
rep(old,"    <p>${d.t11}</p>\n")

rep("    <p>${d.t11}</p>\n","    <p>${d.t11}</p>\n    <p><b>Решите это задание двумя способами:</b> вручную и с помощью программы на Python. В поле «Ответ» впишите число, в поле «Решение вручную» — ход рассуждений (формулы и вычисления), в поле «Программа» — текст вашей программы целиком. Ручное решение и программу проверяет учитель.</p>\n")
rep("    ${answerRow(v,11)}","    ${answerRow(v,11)}\n    ${solveBlock(v)}")
rep("function answerRow(v,n){","function solveBlock(v){\n  return `<div class=\"solve\"><label class=\"f\" for=\"h${v}\">Решение вручную<textarea id=\"h${v}\" rows=\"6\" placeholder=\"Мощность алфавита, число бит на символ, размер записи…\"></textarea></label>\n  <label class=\"f\" for=\"c${v}\">Программа на Python<textarea id=\"c${v}\" class=\"codeta\" rows=\"10\" spellcheck=\"false\" placeholder=\"from math import ceil\\n...\"></textarea></label></div>`;\n}\nfunction answerRow(v,n){")
rep("table.codes td{","textarea{font:15px/1.45 var(--f-body);color:var(--ink);background:var(--paper);border:1px solid var(--line);border-radius:7px;padding:9px 11px;width:100%;resize:vertical}\ntextarea.codeta{font-family:var(--f-mono);font-size:14px;tab-size:4;white-space:pre}\ntextarea:disabled{opacity:.85}\n.solve{display:flex;flex-direction:column;gap:12px}\ntable.codes td{")
rep("  const locked=!!state.done;\n  document.querySelectorAll(\"input[type=text]:not(#pin)\").forEach(i=>i.disabled=locked);",
"  [\"h\",\"c\"].forEach(k=>{const ta=$(k+v),key=\"11\"+k;ta.value=state.ans[v][key]||\"\";ta.addEventListener(\"input\",()=>{state.ans[v][key]=ta.value;save()});\n    if(k===\"c\")ta.addEventListener(\"keydown\",e=>{if(e.key===\"Tab\"){e.preventDefault();const s=ta.selectionStart;ta.value=ta.value.slice(0,s)+\"    \"+ta.value.slice(ta.selectionEnd);ta.selectionStart=ta.selectionEnd=s+4;ta.dispatchEvent(new Event(\"input\"))}})});\n  const locked=!!state.done;\n  document.querySelectorAll(\"input[type=text]:not(#pin),textarea\").forEach(i=>i.disabled=locked);")
rep('<div class="meta">Сдано ${r.at}. Покажите этот экран учителю.</div>','<div class="meta">Сдано ${r.at}. Покажите этот экран учителю. Ответ на № 11 проверяется автоматически, ручное решение и программу — учитель.</div>')
rep('const empty=NUMS.filter(n=>!(state.ans[state.v][n]||"").trim());','const empty=NUMS.filter(n=>!(state.ans[state.v][n]||"").trim());\n  const a11=state.ans[state.v];if(!(a11["11h"]||"").trim())empty.push("11 (ручное решение)");if(!(a11["11c"]||"").trim())empty.push("11 (программа)");')
# данные вариантов
def tab(w): 
    return "{"+",".join(f'"{a}-{b}":{x}' for (a,b),x in sorted(w.items()))+"}"
LET=["Г","Д","Е","Ж","З"]
Vjs="const V={\n"
for v,d in VARS.items():
    q=" и ".join(f"из пункта {a} в пункт {b}" for a,b in d['q'])
    t4="["+",".join(f'["{l}","{c}"]' for l,c in zip(LET,d['k']))+"]"
    Vjs+=f' {v}:{{\n  t1:{tab(d["w"])},\n  t1q:"{q}",\n  t4:{t4},\n  t11:{json.dumps(text11(d["t11"]),ensure_ascii=False)},\n  t12:{d["n12"]}\n }}'+(",\n" if v<4 else "\n")
Vjs+="};\n"
keys={str(v):{"1":d['a1'],"4":d['a4'],"11":d['a11'],"12":d['a12']} for v,d in VARS.items()}
KEY={v:{n:h(f"{SALT}|{v}|{n}|{a}") for n,a in dd.items()} for v,dd in keys.items()}
Kjs="const KEY="+json.dumps(KEY,separators=(',',':'))+";\n"
s=src.index("const V={"); e=src.index('const PIN=')
src=src[:s]+Vjs+Kjs+src[e:]
open('kr3.html','w',encoding='utf-8').write(src)
print(len(src),KEY)
