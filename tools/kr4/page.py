"""Контрольная работа № 4 «Циклы» (Python, уроки 90.5–90.10), 2 варианта.
Шаблон — готовая site/kr3.html (тема, Skulpt, защита от чужой работы). Запуск из корня репозитория:
  python3 tools/kr4/page.py && python3 tools/theme_inject.py
Пишет site/kr4.html и src/kr4/index.html."""
import json, sys, re, os
sys.path.insert(0, 'tools/kr3')
from solve import h, SALT

# ---------------- данные вариантов ----------------
def run(code):
    import io, contextlib
    b = io.StringIO()
    with contextlib.redirect_stdout(b):
        exec(code, {})
    return b.getvalue().split()

def ndiv(n):
    c = 0; d = 1
    while d * d <= n:
        if n % d == 0:
            c += 1 if d * d == n else 2
        d += 1
    return c

CODE1 = {
 1: "a = 1\nn = 0\nwhile a < 200:\n    a = a * 3 + 1\n    n += 1\n    if n % 2 == 1:\n        print(a)\nprint(n, a)",
 2: "k = 0\nfor i in range(10, 0, -3):\n    if i % 2 == 0:\n        k += i\n    else:\n        k -= 1\n    print(i, k)\nprint(k)",
}
A1 = {v: " ".join(run(c)) for v, c in CODE1.items()}

T2 = {
 1: dict(a=37, b=412, text="Напишите программу, которая перебирает все целые числа от <b>37</b> до <b>412</b> (включая границы) и выводит на экран те из них, которые являются чётными, а в конце — сумму этих чётных чисел.",
         ask="В ответ запишите эту сумму.", ans=sum(i for i in range(37, 413) if i % 2 == 0)),
 2: dict(text="Напишите программу, которая перебирает все целые числа от <b>120</b> до <b>560</b> (включая границы) и выводит на экран те из них, которые кратны 5 и при этом нечётны, а в конце — их количество.",
         ask="В ответ запишите это количество.", ans=sum(1 for i in range(120, 561) if i % 5 == 0 and i % 2 == 1)),
}
T3 = {
 1: dict(text="Рассматривается множество целых чисел, принадлежащих числовому отрезку [1500; 9300], которые делятся на 7 и не делятся ни на 2, ни на 5. Найдите <b>количество</b> таких чисел.",
         ans=sum(1 for i in range(1500, 9301) if i % 7 == 0 and i % 2 and i % 5)),
 2: dict(text="Рассматривается множество целых чисел, принадлежащих числовому отрезку [800; 6300], которые делятся на 4 и на 6 одновременно, но не делятся на 9. Найдите <b>сумму</b> таких чисел.",
         ans=sum(i for i in range(800, 6301) if i % 4 == 0 and i % 6 == 0 and i % 9)),
}
N4 = {1: 80313433200 + 0, 2: 2**3 * 3**2 * 5 * 7**2 * 11 * 13 * 17 * 29 + 0}
# подбираем числа порядка 10^10…10^11, не являющиеся полными квадратами
N4 = {1: 2**4 * 3**3 * 5**2 * 7 * 11 * 13 * 17 * 19 * 23, 2: 2**4 * 3**2 * 5 * 7**2 * 11 * 13 * 17 * 29 * 31}
A4 = {v: ndiv(n) for v, n in N4.items()}
ANS = {v: {"1": A1[v], "2": str(T2[v]["ans"]), "3": str(T3[v]["ans"]), "4": str(A4[v])} for v in (1, 2)}

# ---------------- сборка страницы ----------------
src = open('site/kr3.html', encoding='utf-8').read()
def rep(a, b, cnt=1):
    global src
    assert src.count(a) == cnt, (a[:80], src.count(a))
    src = src.replace(a, b)

rep("<title>Контрольная работа № 3 по информатике</title>", "<title>Контрольная работа № 4 по информатике: циклы</title>")
rep("<h1>Контрольная работа № 3: задания 1, 4, 11, 12</h1>", "<h1>Контрольная работа № 4: циклы в Python</h1>")
rep('<p class="sub">Решите задания и впишите ответ в поле под каждым. В ответ записывается только целое число.</p>',
    '<p class="sub">Решите задания и впишите ответ в поле под каждым. В заданиях 2–4 напишите программу и запустите её кнопкой «Запустить» — по ней же вы получите ответ.</p>')
i = src.index('    <button class="tab" role="tab" id="tab-1"'); j = src.index('  </div>', i)
src = src[:i] + '    <button class="tab" role="tab" id="tab-1" data-v="1">Вариант 1</button>\n    <button class="tab" role="tab" id="tab-2" data-v="2">Вариант 2</button>\n' + src[j:]
rep("<footer>Контрольная работа № 3 · задания 1, 4, 11, 12 в формате ЕГЭ</footer>", "<footer>Контрольная работа № 4 · циклы for и while · Python</footer>")
rep("pre.runout.err{border-left-color:var(--bad);color:var(--bad)}",
    "pre.runout.err{border-left-color:var(--bad);color:var(--bad)}\npre.codeblock{margin:0;padding:12px 14px;background:var(--paper);border:1px solid var(--line);border-radius:8px;font:15px/1.5 var(--f-mono);white-space:pre;overflow-x:auto;font-variant-ligatures:none}")

# данные и ключи
a = src.index("const P={"); e = src.index('const PIN=')
V = {}
for v in (1, 2):
    V[v] = dict(code1=CODE1[v], t2=T2[v]["text"] + " " + T2[v]["ask"], t3=T3[v]["text"] + " В ответ запишите одно число.",
                t4="Напишите программу, которая находит количество делителей числа <b>"+f"{N4[v]:,}".replace(",", "\u00a0")+"</b>. В ответ запишите одно число — количество делителей.")
KEY = {str(v): {n: h(f"{SALT}|{v}|{n}|{re.sub(chr(92)+'s+', '', a_)}") for n, a_ in ANS[v].items()} for v in (1, 2)}
data = "const V=" + json.dumps(V, ensure_ascii=False, indent=1) + ";\nconst KEY=" + json.dumps(KEY, separators=(',', ':')) + ";\n"
src = src[:a] + data + src[e:]

# разметка заданий
a = src.index("function tasksHTML(v){"); e = src.index("let SKP=null;")
TASKS = r'''function tasksHTML(v){
  const d=V[v];
  return `
  <article class="card task">
    <div class="task-head"><span class="num">Задание 1</span><h2>Что выведет программа</h2></div>
    <p>Выполните программу «вручную» (трассировкой). Что будет выведено на экран?</p>
    <pre class="codeblock">${esc(d.code1)}</pre>
    <p>В ответе запишите все выведенные числа через пробел в том порядке, в котором они выводятся (всё, что выводит программа, — одной строкой).</p>
    ${answerRow(v,1,"wide")}
  </article>

  <article class="card task">
    <div class="task-head"><span class="num">Задание 2</span><h2>Перебор чисел и вывод по условию</h2></div>
    <p>${d.t2}</p>
    ${answerRow(v,2)}
    ${solveBlock(v,2)}
  </article>

  <article class="card task">
    <div class="task-head"><span class="num">Задание 3</span><h2>Количество или сумма чисел</h2></div>
    <p>${d.t3}</p>
    ${answerRow(v,3)}
    ${solveBlock(v,3)}
  </article>

  <article class="card task">
    <div class="task-head"><span class="num">Задание 4</span><h2>Количество делителей большого числа</h2></div>
    <p>${d.t4}</p>
    <p style="font-size:14px;color:var(--muted)"><i>Подсказка.</i> Число большое: перебор всех чисел до него будет работать слишком долго. Делители удобно искать парами — достаточно перебирать <i>d</i> только до корня из числа.</p>
    ${answerRow(v,4)}
    ${solveBlock(v,4)}
  </article>`;
}
function solveBlock(v,n){
  return `<div class="solve"><label class="f" for="c${v}-${n}">Программа на Python<textarea id="c${v}-${n}" class="codeta" rows="9" spellcheck="false" autocapitalize="off" autocomplete="off" placeholder="Напишите программу, которая находит ответ"></textarea></label>
  <div class="runbar"><button class="btn ghost" type="button" id="run${v}-${n}">▶ Запустить</button><span class="runnote">Результат выполнения появится ниже</span></div>
  <pre class="runout" id="out${v}-${n}" hidden></pre></div>`;
}
function answerRow(v,n,w){
  return `<div class="answer"><label for="a${v}-${n}">Ответ:</label><input type="text" id="a${v}-${n}" data-n="${n}" ${w?'style="width:min(100%,340px)" ':''}autocomplete="off"><span class="mark" id="m${v}-${n}" hidden></span></div>`;
}

'''
src = src[:a] + TASKS + src[e:]

rep("const NUMS=[1,4,11,12];", "const NUMS=[1,2,3,4];")
rep('const ST_KEY="inf-kr3-state",BAK_KEY="inf-kr3-backup";', 'const ST_KEY="inf-kr4-state",BAK_KEY="inf-kr4-backup";')
rep("ans:{1:{},2:{},3:{},4:{},5:{}}", "ans:{1:{},2:{}}", 2)
rep('["1","2","3","4","5"].some', '["1","2"].some')
rep("/^#v([1-5])$/", "/^#v([1-2])$/")
rep("Ответ на № 11 проверяется автоматически, программу — учитель.", "Ответы проверяются автоматически, программы — учитель.")
rep('if(!(state.ans[state.v]["11c"]||"").trim())empty.push("программа к № 11");',
    '[2,3,4].forEach(n=>{if(!(state.ans[state.v][n+"c"]||"").trim())empty.push("программа к № "+n)});')
# редактор кода: цикл по заданиям 2–4
a = src.index('  {const ta=$("c"+v);'); e = src.index('$("run"+v).disabled=false;}', a) + len('$("run"+v).disabled=false;}')
blk = src[a:e]
blk = blk.replace('  {const ta=$("c"+v);', '  [2,3,4].forEach(n=>{const ta=$("c"+v+"-"+n);', 1)
blk = blk.replace('state.ans[v]["11c"]', 'state.ans[v][n+"c"]').replace('$("run"+v)', '$("run"+v+"-"+n)').replace('$("out"+v)', '$("out"+v+"-"+n)')
assert blk.endswith('disabled=false;}')
blk = blk[:-1] + '});'
src = src[:a] + blk + src[e:]

os.makedirs('src/kr4', exist_ok=True)
open('site/kr4.html', 'w', encoding='utf-8').write(src)
open('src/kr4/index.html', 'w', encoding='utf-8').write(src)
print(len(src), ANS, {v: N4[v] for v in N4})
