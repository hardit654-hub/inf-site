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
