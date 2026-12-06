"""Сборка раздела № 16 «Решение с помощью рекурсии» из выгрузки sources/16-raw/steps_all.json.

Устроен как src/6/build6.py: тексты шагов переносятся как есть, ролики — заглушки,
ответы считаются по условию (src/16/answers16.py) и складываются в src/16/answers.json.

Прогресс: номер раздела 48 и номера уроков 38.1 … 38.6 присвоены один раз и не меняются.
Шаги нумеруются по порядку.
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

import answers16                    # noqa: E402
from stepik_conv import split_code  # noqa: E402

FULL = os.path.join(ROOT, "sources/16-raw/steps_all.json")
OUT = os.path.join(HERE, "course.js")

NUM = 48          # ключ прогресса раздела: course-ege-inf-s48
PREFIX = "38."    # уроки 38.1 … 38.6: в адресе #<урок>-<шаг> не пересекаются с другими разделами

TITLES = {
    "1": "Что такое рекурсия???",
    "2": "Стандартные задачи",
    "3": "Задачи посложнее",
    "4": "Устное решение",
    "5": "№ 16 Новый простой шаблон",
    "6": "Тренировка",
}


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


ROOM = ('<div class="video"><span class="pl">▶</span><b>Видеоразбор</b>'
        '<span>Видео к этому шагу появится позже</span></div>')


def strip_media(h):
    """Ролики с чужих площадок убираем: на их месте будет своё видео."""
    def room(m):
        title = html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip()
        return ROOM if re.search(r"видео", title, re.I) else m.group(0)
    h = re.sub(r"<details>\s*<summary>(.*?)</summary>.*?</details>", room, h, flags=re.S)
    h = re.sub(r"<iframe\b.*?</iframe>", "", h, flags=re.S)
    h = re.sub(r"<p\b[^>]*>(?:(?!</p>).)*(?:rutube|youtu\.?be|vk\.com).*?</p>", "", h, flags=re.S)
    h = re.sub(r"\s*<a\b[^>]*>(?:https?://)?(?:www\.)?(?:rutube\.ru|youtu\.?be|vk\.com)\S*</a>", "", h, flags=re.S)
    h = re.sub(r"(?:https?://)?(?:www\.)?(?:rutube\.ru|youtu\.be|youtube\.com|vk\.com)/\S+", "", h)
    # плашка «Видеоразбор» с текстом-заглушкой, оставшаяся после удаления ролика
    h = re.sub(r"<div\b[^>]*>(?:(?!</div>).)*Видео к этому шагу появится позже(?:(?!</div>).)*</div>", "", h, flags=re.S)
    return h


def red(h):
    """Красный акцент исходных шагов -> класс движка (стили из шага не переносятся)."""
    h = re.sub(r'<span style="[^"]*color:\s*#ff4363[^"]*">(.*?)</span>', r'<span class="hot">\1</span>', h, flags=re.S | re.I)
    return h


def strip_attrs(h):
    """Лишние атрибуты (стили, ширина, выравнивание) убираем, оставляем разметку."""
    def attrs(m):
        name, body = m.group(1), m.group(2)
        keep = []
        for a, v in re.findall(r'([\w-]+)(?:="([^"]*)")?', body):
            if name == "code" and a == "class" and "language" in (v or ""):
                keep.append("%s=%r" % (a, "language-python"))
            elif name == "a" and a in ("href", "name"):
                keep.append('%s="%s"' % (a, v))
        return "<" + name + ("" if not keep else " " + " ".join(keep).replace("'", '"')) + ("/" if m.group(3) else "") + ">"
    h = re.sub(r"<([a-zA-Z][\w-]*)((?:\s+[^<>]*?)?)\s*(/?)>", attrs, h)
    # «n < 9» и «n > 1» в исходном HTML пришли тегами и потеряли текст; возвращаем знак
    return re.sub(r"(<code>\s*[A-Za-z]\s*)(\s+)(\d)", r"\1<\2\3", h)


def tw(m):
    """Таблица из исходного шага: стили рамки убираем, даём прокрутку."""
    t = re.sub(r"<table\b[^>]*>", "<table>", m.group(0))
    t = re.sub(r"<(?:tbody|thead|tfoot)>|</(?:tbody|thead|tfoot)>", "", t)
    t = re.sub(r"<p\b[^>]*>\s*</p>", "", t)
    t = re.sub(r"</?p\b[^>]*>", "\x00", t)
    t = re.sub(r"\s+", " ", t)
    t = re.sub(r">\s+", ">", t)
    t = re.sub(r"\s+<", "<", t)
    t = re.sub(r"\x00+", " ", t).replace("\x00", " ")
    if t.count("<td") <= 1:      # таблица-«рамка» — это выноска (условие задачи), а не таблица
        return ('<div class="cond">'
                + re.sub(r"</?t(?:able|body|r)>|<td[^>]*>|</td>|<p\b[^>]*>|</p>", "", t)
                + "</div>")
    return '<div class="tw">' + t + "</div>"


def fix_signs(b):
    """«n < 9» превратилось в теги и осталось «n  9»: восстанавливаем знак из исходной разметки.

    Правило узкое: одиночная латинская буква, больше одного пробела и число.
    В кусках кода «n < 10» сохраняется — там разметка не рвёт знак.
    """
    v = b["v"]
    if isinstance(v, list):             # разбор внутри раскрывающегося блока
        for inner in v:
            fix_signs(inner)
        return
    v = re.sub(r"([A-Za-z])(\s{2,})(\d)", r"\1 < \3", v)
    if b["t"] != "code":
        v = re.sub(r"([A-Za-z])<( +)(\d)", r"\1 <\2\3", v)
    b["v"] = v


def to_blocks(h):
    """HTML шага -> блоки движка: html, code, details."""
    h = math(h)
    h = re.sub(r"<table\b[^>]*>.*?</table>", tw, h, flags=re.S)
    out, pos = [], 0
    for m in re.finditer(r"<details>\s*<summary>(.*?)</summary>(.*?)</details>", h, flags=re.S):
        out += split_code(h[pos:m.start()])
        title = html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip()
        out.append({"t": "details", "title": title, "v": split_code(m.group(2))})
        pos = m.end()
    out += split_code(h[pos:])
    for b in out:                       # знак «<» теряется в исходной разметке
        fix_signs(b)
    return [b for b in out if b["t"] in ("code", "details")
            or re.sub(r"<[^>]+>|\s|&nbsp;", "", b["v"]) or 'class="video"' in b["v"]]


def blocks(h):
    # Куски кода не пропускаем через html.unescape: иначе &lt;= превращается в «<=»,
    # и strip в split_code вырезает всё от «<» до ближайшего «>» (пропадала строка
    # «F(n) = F(n-1) + F(n-2), при n>2» и знаки сравнения в коде).
    parts = re.split(r"(<pre>.*?</pre>)", h or "", flags=re.S)
    h = "".join(p if p.startswith("<pre>") else red(html.unescape(p)) for p in parts)
    h = strip_attrs(strip_media(clean_watermark(h)))
    h = re.sub(r"<p[^>]*>(?:\s|&nbsp;|<br\s*/?>)*</p>", "", h)
    return to_blocks(h.strip())


def build():
    d = json.load(open(FULL, encoding="utf-8"))
    lessons, used = [], {}
    for pos in sorted(d["units"], key=int):
        les = d["lessons"][str(d["units"][pos]["lesson"])]
        out = []
        for i, sid in enumerate(les["steps"], 1):
            tid = "%s.%d" % (pos, i)
            b = d["steps"].get(str(sid), {}).get("block") or {"name": "video", "text": ""}
            if b["name"] == "video":
                st = {"type": "video", "title": "Видеоразбор"}
            elif b["name"] in ("string", "number"):
                ans = str(answers16.ANS[tid])
                st = {"type": "fill", "blocks": blocks(b["text"]),
                      "fields": [{"label": "Ответ", "n": 1, "txt": 1}], "answer": [[ans]]}
                used["%s:%d" % (pos, i)] = (tid, ans)
            else:
                st = {"type": "text", "blocks": blocks(b["text"])}
            out.append(st)
        lessons.append({"num": PREFIX + pos, "title": TITLES[pos], "steps": out})
    course = {"id": "ege-inf", "title": "ЕГЭ по информатике",
              "section": {"num": NUM, "title": "№ 16 Решение с помощью рекурсии", "lessons": lessons}}
    open(OUT, "w", encoding="utf-8").write(
        "/* Данные раздела № 16. Собирается скриптом src/16/build16.py */\nwindow.COURSE = "
        + json.dumps(course, ensure_ascii=False, indent=1) + ";\n")
    open(os.path.join(HERE, "answers.json"), "w").write(
        json.dumps(used, ensure_ascii=False, indent=0))
    n = sum(1 for l in lessons for s in l["steps"] if s["type"] in ("fill", "match"))
    print("уроков", len(lessons), "шагов", sum(len(l["steps"]) for l in lessons), "задач", n)


if __name__ == "__main__":
    build()