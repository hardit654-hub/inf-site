"""Сборка раздела № 6 «Черепаха» из выгрузки sources/6-raw/steps_all.json.

Устроен как src/1/build1.py: тексты шагов переносятся как есть, картинки — исходные
(sources/6/img6.<урок>.<шаг>-<n>.png), ролики — заглушки, ответы — src/6/answers6.py.

Прогресс: номер раздела 47 и номера уроков 6.1 … 6.8 присвоены один раз и не меняются.
Шаги нумеруются по порядку, явные key пока не нужны.
"""
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))

import answers6                     # noqa: E402
from stepik_conv import split_code  # noqa: E402

FULL = os.path.join(ROOT, "sources/6-raw/steps_all.json")
ASSETS = os.path.join(ROOT, "sources/6")
OUT = os.path.join(HERE, "course.js")

NUM = 47          # ключ прогресса раздела: course-ege-inf-s47
PREFIX = "47."    # уроки 47.1 … 47.8: в адресе #<урок>-<шаг> они не пересекаются с «№ 4» (6.1 … 6.7)

TITLES = {
    "1": "Черепашка, количество точек внутри области",
    "2": "Решение в Pascal. ВАЖНО!",
    "3": "Черепашка, количество точек внутри области",
    "4": "Задачи с большими фигурами",
    "5": "Решение в Python",
    "6": "Теория по фигурам и площадям",
    "7": "№ 6 на формулы площади",
    "8": "Чертёжник",
}

# шаги, которые на деле ролик, хотя в выгрузке пришли текстом
VIDEO_STEPS = set()

VIDEO_STUB = ('<div class="video"><span class="pl">▶</span><b>Видеоразбор</b>'
              '<span>Видео к этому шагу появится позже</span></div>')


def blank(h):
    """Пустые абзацы, лишние пустые строки и висячие пробелы убираем."""
    h = re.sub(r"<p[^>]*>(?:\s|&nbsp;|<br\s*/?>)*</p>", "", h)
    h = re.sub(r"\n{3,}", "\n\n", h)
    return h.strip()


def math(h):
    """Формула в разметке источника -> KaTeX-делимитер, движок её отрисует."""
    h = re.sub(r'<span class="math-tex">\\\((.+?)\\\)</span>',
               lambda m: r"\(" + html.unescape(m.group(1)).strip() + r"\)", h, flags=re.S)
    h = re.sub(r'<math><semantics>.*?<annotation>(.*?)</annotation></semantics></math>',
               lambda m: r"\(" + html.unescape(m.group(1)).strip() + r"\)", h, flags=re.S)
    return h


def clean_watermark(h):
    """Водяной знак площадки убираем сразу: build.py чистит не все варианты разметки."""
    h = re.sub(r"<p\b[^>]*>[^<]*(?:<(?!p\b)[^>]*>[^<]*)*PRO100 ЕГЭ информатика ЕГЭ[^<]*(?:<(?!</p>)[^>]*>[^<]*)*</p>",
               "", h, flags=re.I)
    h = re.sub(r"<span\b[^>]*>[^<]*(?:<(?!span\b)[^>]*>[^<]*)*PRO100 ЕГЭ информатика ЕГЭ[^<]*(?:<(?!</span>)[^>]*>[^<]*)*</span>",
               "", h, flags=re.I)
    return h.replace("PRO100 ЕГЭ информатика ЕГЭ", "")


def strip_media(h):
    """Ролики с чужих площадок убираем: на их месте будет своё видео."""
    h = re.sub(r"<details>\s*<summary>[^<]*Видеоразбор[^<]*</summary>.*?</details>", "", h, flags=re.S)
    h = re.sub(r"<p>\s*<iframe\b.*?</iframe>\s*</p>\s*(?:<p>[^<]*видео не грузится[^<]*</p>\s*<ul>.*?</ul>)?",
               VIDEO_STUB, h, flags=re.S)
    h = re.sub(r"<iframe\b.*?</iframe>", "", h, flags=re.S)
    h = re.sub(r"<p\b[^>]*>(?:(?!</p>).)*?(?:rutube|youtu|vk\.com)(?:(?!</p>).)*?</p>", "", h, flags=re.S)
    return h


def tw(m):
    """Таблица из исходного шага: стили рамки убираем, даём прокрутку."""
    t = re.sub(r'<table\b[^>]*>', "<table>", m.group(0))
    t = re.sub(r"<(?:tbody|thead|tfoot)>|</(?:tbody|thead|tfoot)>", "", t)
    t = re.sub(r"<p\b[^>]*>\s*</p>", "", t)
    t = re.sub(r"</?p\b[^>]*>", "\x00", t)
    t = re.sub(r"\s+", " ", t)
    t = re.sub(r">\s+", ">", t)
    t = re.sub(r"\s+<", "<", t)
    t = re.sub(r"\x00+", " ", t).replace("\x00", " ")
    if t.count("<td") <= 1:      # таблица-«рамка» — это выноска, а не таблица
        return '<div class="cond">' + re.sub(r"</?t(?:able|body|r)>|<td[^>]*>", "", t) + "</div>"
    return '<div class="tw">' + t + "</div>"


def replace_images(tid, h):
    index = 0

    def local_image(m):
        nonlocal index
        index += 1
        name = "img6.%s-%d.png" % (tid, index)
        if not os.path.isfile(os.path.join(ASSETS, name)):
            raise FileNotFoundError("нет картинки: sources/6/" + name)
        return '<img src="img/%s" alt="">' % name
    return re.sub(r"<img\b[^>]*>", local_image, h)


def to_blocks(h):
    """HTML шага -> блоки движка: html, code, details («Решение»)."""
    h = math(h)
    h = re.sub(r"<table\b[^>]*>.*?</table>", tw, h, flags=re.S)
    h = re.sub(r"(?<=\S)[ \t]+(<img\b)", r"\n\1", h)
    out, pos = [], 0
    for m in re.finditer(r"<details>\s*<summary>(.*?)</summary>(.*?)</details>", h, flags=re.S):
        out += split_code(h[pos:m.start()])
        title = html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip()
        out.append({"t": "details", "title": title, "v": split_code(m.group(2))})
        pos = m.end()
    out += split_code(h[pos:])
    return [b for b in out if b["t"] in ("code", "details")
            or re.sub(r"<[^>]+>|\s|&nbsp;", "", b["v"]) or "<img" in b["v"] or 'class="video"' in b["v"]]


def blocks(tid, h):
    return to_blocks(blank(replace_images(tid, clean_watermark(strip_media(h)))))


def fields_for(ans):
    f = {"label": "Ответ", "n": 1}
    if not ans.isdigit():
        f["txt"] = 1
    return f


def build():
    d = json.load(open(FULL, encoding="utf-8"))
    lessons, used = [], {}
    for pos in sorted(d["units"], key=int):
        les = d["lessons"][str(d["units"][pos]["lesson"])]
        out = []
        for i, sid in enumerate(les["steps"], 1):
            tid = "%s.%d" % (pos, i)
            b = d["steps"].get(str(sid), {}).get("block")
            if not b or b["name"] == "video" or tid in VIDEO_STEPS:
                st = {"type": "video", "title": "Видеоразбор"}
            elif b["name"] in ("string", "number"):
                ans = str(answers6.ANS[tid])
                st = {"type": "fill", "blocks": blocks(tid, b["text"]),
                      "fields": [fields_for(ans)], "answer": [[ans]]}
                used["%s:%d" % (pos, i)] = (tid, ans)
            else:
                st = {"type": "text", "blocks": blocks(tid, b["text"])}
            out.append(st)
        lessons.append({"num": PREFIX + pos, "title": TITLES[pos], "steps": out})
    course = {"id": "ege-inf", "title": "ЕГЭ по информатике",
              "section": {"num": NUM, "title": "№ 6 Черепаха", "lessons": lessons}}
    open(OUT, "w", encoding="utf-8").write(
        "/* Данные раздела № 6. Собирается скриптом src/6/build6.py */\nwindow.COURSE = "
        + json.dumps(course, ensure_ascii=False, indent=1) + ";\n")
    open(os.path.join(HERE, "answers.json"), "w").write(
        json.dumps(used, ensure_ascii=False, indent=0))
    n = sum(1 for l in lessons for s in l["steps"] if s["type"] in ("fill", "match"))
    print("уроков", len(lessons), "шагов", sum(len(l["steps"]) for l in lessons), "задач", n)


if __name__ == "__main__":
    build()