"""Сборка курса «Python» из выгрузки Степика sources/python/steps_all_125485.json.

Пять разделов: введение, функции, строки, коллекции, переборные алгоритмы.
Тексты и картинки переносятся как есть; видео — заглушки; задачи с кодом
берут тесты из src/python/tests.json (ключ — id шага Степика).

Прогресс: id курса «py», номера разделов 1–5, уроки 90.x … 94.x —
присвоены один раз, менять нельзя (ключи в localStorage и базе).
"""
import html
import json
import os
import re
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DUMP = os.path.join(ROOT, "sources/python/steps_all_125485.json")
TESTS = os.path.join(HERE, "tests.json")
OPTS = os.path.join(HERE, "code_options.json")
ANSWERS = os.path.join(HERE, "answers.json")
OUT = os.path.join(HERE, "course.js")
IMG = os.path.join(ROOT, "sources/python")

# (id раздела Степика, название, префикс номеров уроков)
SECTIONS = [
    ("439733", "Введение в Python", "90"),
    ("439739", "Функции в Python", "91"),
    ("439740", "Работа со строками", "92"),
    ("439741", "Коллекции в Python", "93"),
    ("439750", "Переборные алгоритмы", "94"),
]

FIX_IMG = {}


def fetch_img(url):
    """Картинка Степика -> sources/python/<имя>.png, возвращает относительный путь."""
    if url in FIX_IMG:
        return FIX_IMG[url]
    name = "img-" + re.sub(r"\W+", "", url.rsplit("/", 2)[-2])[:16] + ".png"
    path = os.path.join(IMG, name)
    if not os.path.exists(path):
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=40) as r, open(path, "wb") as f:
            f.write(r.read())
    FIX_IMG[url] = "img/" + name
    return FIX_IMG[url]


def clean(h):
    h = h or ""
    # водяной знак и служебные абзацы курса-источника
    h = re.sub(r'<span[^>]*color:\s*#ffffff[^>]*>.*?</span>', "", h, flags=re.S | re.I)
    h = re.sub(r"<h3[^>]*>(?:(?!</h3>).)*Python 3(?:(?!</h3>).)*</h3>", "", h, flags=re.S | re.I)
    h = re.sub(r'<p[^>]*>[^<]*Важно выбрать язык программирования[^<]*</p>', "", h, flags=re.I)
    h = re.sub(r'<a[^>]*stepik[^>]*>.*?</a>', "", h, flags=re.S | re.I)
    h = re.sub(r"https?://(?:www\.)?stepik\.org\S*", "", h)
    # картинки скачиваем к себе
    h = re.sub(r'(<img[^>]*src=")([^"]+)(")', lambda m: m.group(1) + fetch_img(m.group(2)) + m.group(3), h)
    return h.strip()


def blocks_of(text):
    return [{"t": "html", "v": clean(text)}]


def main():
    d = json.load(open(DUMP, encoding="utf-8"))
    tests = json.load(open(TESTS, encoding="utf-8")) if os.path.exists(TESTS) else {}
    opts = json.load(open(OPTS, encoding="utf-8")) if os.path.exists(OPTS) else {}
    answers = json.load(open(ANSWERS, encoding="utf-8")) if os.path.exists(ANSWERS) else {}
    sections = []

    for num, (sec_id, title, prefix) in enumerate(SECTIONS, 1):
        sec = d["sections"][sec_id]
        lessons = []
        for i, uid in enumerate(sec["units"], 1):
            lesson_id = d["units"][str(uid)]["lesson"]
            lesson = d["lessons"][str(lesson_id)]
            steps = []
            for step_id in lesson["steps"]:
                st = d["steps"].get(str(step_id))
                if not st:
                    continue
                name = st.get("name")
                link = "https://stepik.org/lesson/%d/step/%d" % (lesson_id, st.get("position") or 1)
                if name == "video":
                    steps.append({"type": "video", "title": "Видеоразбор", "stepik": link})
                    continue
                if name == "code" and str(step_id) in tests:
                    t = tests[str(step_id)]
                    o = opts.get(str(step_id)) or {}
                    starter = re.sub(r"^#\s*put your python code here\s*$", "", o.get("template", ""), flags=re.M).strip()
                    bl = blocks_of(st.get("text"))
                    for smp in (o.get("samples") or [])[:2]:
                        if isinstance(smp, list) and len(smp) == 2:
                            bl.append({"t": "html", "v": '<p class="sample">Пример: вход <code>%s</code> → вывод <code>%s</code></p>'
                                       % (html.escape(str(smp[0])), html.escape(str(smp[1])))})
                    steps.append({"type": "code", "blocks": bl, "starter": starter,
                                  "tests": t["tests"], "solution": t.get("solution", ""), "stepik": link})
                    continue
                if name in ("number", "string") and str(step_id) in answers:
                    field = {"label": "Ответ", "n": 1}
                    if name == "string":
                        field["txt"] = 1
                    steps.append({"type": "fill", "blocks": blocks_of(st.get("text")), "fields": [field],
                                  "answer": [[answers[str(step_id)]]], "stepik": link})
                    continue
                # остальное пока переносится как текст условия
                steps.append({"type": "text", "blocks": blocks_of(st.get("text")), "stepik": link})

            lessons.append({"num": "%s.%d" % (prefix, i), "label": str(i), "title": re.sub(r"\s+", " ", lesson["title"]).strip(),
                            "steps": steps})
        sections.append({"num": num, "title": title, "lessons": lessons})

    course = {"id": "py", "sections": sections}
    body = json.dumps(course, ensure_ascii=False)
    open(OUT, "w", encoding="utf-8").write(
        "/* Курс «Python». Собирается скриптом src/python/build_py.py из выгрузки Степика.\n"
        "   Руками не править: правьте build_py.py и tests.json. */\n"
        "window.COURSE = " + body + ";\n")
    ntask = sum(1 for s in sections for l in s["lessons"] for st in l["steps"] if st["type"] in ("fill", "choice", "match", "code"))
    ncode = sum(1 for s in sections for l in s["lessons"] for st in l["steps"] if st["type"] == "code")
    print("разделов %d, уроков %d, шагов %d, задач %d (из них с кодом %d)" % (
        len(sections), sum(len(s["lessons"]) for s in sections),
        sum(len(l["steps"]) for s in sections for l in s["lessons"]), ntask, ncode))


if __name__ == "__main__":
    main()
