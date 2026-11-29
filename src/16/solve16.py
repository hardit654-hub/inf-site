"""Решалка № 16: условие задачи -> функция на Python -> ответ.

Умеет то, что встречается в разделе: базы вида «F(1) = 6» и «F(n) = 1, при n = 1»,
правила вида «F(n) = 5 + F(n-2), при n>2», несколько условий одного правила
(«если n < 10», «если n ≥ 10 и при этом n кратно 3»), функции F и G,
вопросы «F(k)», «F(a) - F(b)», «F(a) / F(b)», «сумма цифр», «счёт», «наибольшее»,
вложенные вызовы вида «F(15 548)». Где шаблон не подходит — ответ получают
перебором значения n по вопросу (см. answers16.py), а не по правилам.
"""
import html as H
import re
from functools import lru_cache

import sys
import threading
sys.setrecursionlimit(10 ** 6)
threading.stack_size(512 * 1024 * 1024)   # глубокие рекурсии из урока 3*/

_NS = {}       # общее пространство имён для F, G, H одной задачи
DEPTH = 300    # насколько далеко «вверх» разгоняем кэш перед вычислением


def plain(t):
    """HTML условия -> текст с обычными пробелами и без разметки."""
    t = re.sub(r"<sup>(.*?)</sup>", r"**(\1)**", t, flags=re.S)
    t = re.sub(r"<br\s*/?>", "\n", t)
    t = re.sub(r"</p>", "\n\n", t)
    t = re.sub(r"</t[dh]>", " ", t)
    t = re.sub(r"</tr>", "\n", t)
    t = re.sub(r"<[^>]+>", " ", t)
    t = H.unescape(t)
    t = (t.replace("\u00a0", " ").replace("\u2212", "-").replace("\u2013", "-")
          .replace("\u2014", "-").replace("\u00d7", "*").replace("\u0445", "*")
          .replace("\u2264", "<=").replace("\u2265", ">=").replace("\u2260", "!=")
          .replace("\u00b7", "*").replace("\u2026", "..."))
    t = re.sub(r"[ \t]+", " ", t)
    return t.strip()


THOUSANDS = re.compile(r"(?<=\d)[ \u00a0](?=\d{3}(?!\d))")


def ungroup(s):
    """«15 548» и «1 000 000 000 000» -> число без пробелов."""
    while True:
        n = THOUSANDS.sub("", s)
        if n == s:
            return s
        s = n


def fix_expr(s, params):
    """Выражение условия -> выражение Python."""
    s = s.strip().rstrip(".;,").strip()
    s = ungroup(s)
    s = re.sub(r"\b([FGHg])\s*\(", lambda m: m.group(1).lower() + "(", s)
    s = re.sub(r"\(([FGHg])\)", lambda m: m.group(1).lower(), s)
    s = re.sub(r"\*\*\(([^()]*)\)\*\*", r"**(\1)", s)
    s = s.replace("^", "**")
    s = re.sub(r"[×·]", "*", s)
    s = re.sub(r"\b([a-zA-Z])\s+div\s+", r"(\1//", s)
    s = re.sub(r"\b([a-zA-Z])\s+mod\s+", r"(\1%", s)
    s = re.sub(r"\b(\d+)\s*([a-zA-Z])\b", r"\1*\2", s)          # 3n -> 3*n
    s = re.sub(r"\b([a-zA-Z])\s+([a-zA-Z])\b", r"\1*\2", s)     # a b -> a*b (редко)
    # div / mod скобки закрываем после операнда
    s = re.sub(r"(\([a-zA-Z]//[^()]*?)(?=[,)\s]|$)", r"\1)", s)
    s = re.sub(r"(\([a-zA-Z]%[^()]*?)(?=[,)\s]|$)", r"\1)", s)
    return s.strip()


def fix_cond(c, params):
    """Условие «если / при …» -> выражение Python или None."""
    if not c:
        return None
    c = c.strip().rstrip(".;,").strip()
    c = re.sub(r"^(?:если|при)\s+", "", c)
    c = re.sub(r"\s*и при этом\s*", " and ", c)
    c = re.sub(r"\bи\b", lambda m: "and", c)
    c = re.sub(r"\bили\b", "or", c)
    c = re.sub(r"\bне\s+кратно\s+(\d+)", r"_p% \1", c)
    c = re.sub(r"\bкратно\s+(\d+)", r"% \1 == 0", c)
    c = c.replace("_p%", "%")
    c = ungroup(c)
    # «n = 1» -> «n == 1»; «n чётно» -> «n % 2 == 0»
    c = re.sub(r"(?<![<>=!])=(?!=)", "==", c)
    for v in params:
        ev = re.escape(v)
        c = re.sub(r"\b" + ev + r"\s+(?:чётно|чётное)\b", v + " % 2 == 0", c)
        c = re.sub(r"\b" + ev + r"\s+(?:нечётно|нечётное)\b", v + " % 2 != 0", c)
        # «при чётном n>1» -> «(n % 2 == 0) and (n > 1)»
        def parity(m, v=v):
            even = "% 2 != 0" if m.group(1) else "% 2 == 0"
            op = "==" if m.group(2) == "=" else m.group(2)
            num = m.group(3)
            return "(%s %s) and (%s %s %s)" % (v, even, v, op, num)
        c = re.sub(r"\b(не)?чётн\w*\s+" + ev + r"\s*(==|<=|>=|<|>|=)\s*(-?\d+)", parity, c)
    c = re.sub(r"\b\d+\s*[;,]?\s*$", lambda m: "", c) if c.endswith(",") else c
    c = c.strip().rstrip(".;,").strip()
    return c


RULE = re.compile(
    r"^\s*([FGHg])\s*\(([^()]+)\)\s*=\s*(.*?)"
    r"(?:\s*,\s*|\s+)?"                       # разделитель перед условием
    r"(?:если|при)\s+(.*?)\s*[;.]?\s*$", re.S)

# Правило без условия — отдельный шаблон (так пишутся базы: «F(1) = 6;»).
BARE = re.compile(r"^\s*([FGHg])\s*\(([^()]+)\)\s*=\s*(.*?)\s*[;.€]?\s*$", re.S)

IFWORD = re.compile(r"[,;]?\s*(?:если|при)\s")


def rules_of(text):
    """Правила вида «F(n) = ..., если ...» из текста условия."""
    out = []
    for raw in re.split(r"[;\n]", text):
        raw = raw.strip()
        if not raw:
            continue
        m = RULE.match(raw)
        if m:
            f, args, rhs, cond = m.groups()
        else:
            m = BARE.match(raw)
            if not m:
                continue
            f, args, rhs = m.groups()
            cond = None
        # «F(0) = 1, F(1) = 3» — два правила в одной строке
        parts = re.split(r"\s*[,;]\s*(?=[FGHg]\s*\([^()]*\)\s*=)", rhs)
        for k, part in enumerate(parts):
            if re.match(r"\s*[FGHg]\s*\(", part):
                m2 = BARE.match(part)
                if m2:
                    out.append(dict(f=m2.group(1).upper(),
                                    args=[a.strip() for a in m2.group(2).split(",")],
                                    rhs=m2.group(3), cond=None))
                    continue
            out.append(dict(f=f.upper(), args=[a.strip() for a in args.split(",")],
                            rhs=part, cond=cond if k == len(parts) - 1 else None))
    return out


def params_of(rules):
    """Имена аргументов, которые встречаются в правилах (по порядку)."""
    names = []
    for r in rules:
        for a in r["args"]:
            if not re.fullmatch(r"-?\d+", a) and a not in names:
                names.append(a)
    return tuple(names) or ("n",)


def as_py(rules, params, name="f", header=None):
    """Собрать источник функции из набора правил (порядок как в условии)."""
    src = [header or "def %s(%s):" % (name, ", ".join(params))]
    for r in rules:
        # сопоставление имён: F(n) / F(a, b) -> параметры функции
        mapping = {}
        numeric = [a for a in r["args"] if re.fullmatch(r"-?\d+", a)]
        named = [a for a in r["args"] if not re.fullmatch(r"-?\d+", a)]
        for i, a in enumerate(named):
            if i < len(params):
                mapping[a] = params[i]

        def sub(s):
            for a in sorted(mapping, key=len, reverse=True):
                s = re.sub(r"(?<![\w.])%s(?![\w])" % re.escape(a), mapping[a], s)
            return s

        cond = fix_cond(r["cond"], [mapping.get(a, a) for a in named])
        rhs = fix_expr(r["rhs"], [mapping.get(a, a) for a in named])
        # базы с числами: F(1) = 6, F(0, b) = b
        conds = []
        for a, p in zip(r["args"], params):
            if a not in mapping:
                conds.append("%s == %s" % (p, a))
        if cond:
            conds.append(sub(cond))
        src.append("    if %s:" % (" and ".join(conds) if conds else "True"))
        src.append("        return %s" % sub(rhs))
    src.append("    raise RecursionError('нет правила для аргумента')")
    return "\n".join(src)


def make_func(rules, params=None, modulo=None, as_int=False, name="f", low=None):
    """low — нижняя граница аргумента для разгона кэша (как в решениях урока)."""
    params = tuple(params or params_of(rules))
    raw_name = "_raw_" + name
    body = as_py(rules, params, raw_name)
    src = ("%s\n\n@lru_cache(None)\ndef %s(*a):\n    return %s(*a)"
           % (body, name, raw_name))
    # одна общая таблица имён: F вызывает G, G вызывает F
    ns = _NS if name != "f" else _NS
    ns["lru_cache"] = lru_cache
    exec(compile(src, "<task>", "exec"), ns)   # noqa: S102 — источник собран из условия
    raw = ns[name]

    @lru_cache(maxsize=None)
    def f(*a):
        v = raw(*a)
        if modulo:
            v = v % modulo
        if as_int:
            v = int(v)
        return v
    f.src = src

    f.low = low
    if low is not None and len(params) == 1:
        # правила вида «F(n) = F(n + 9) ...» упираются в глубину стека, пока кэш пуст:
        # считаем от нижней границы вверх, как в решении на сайте
        for i in range(int(low), int(low) + DEPTH):
            try:
                f(i)
            except RecursionError:
                pass
        # причина ещё и в глубине стека: считаем в потоке с большим стеком
        box = {}

        def warm():
            for i in range(int(low), int(low) + DEPTH):
                try:
                    f(i)
                except RecursionError:
                    pass
        th = threading.Thread(target=warm)
        th.start()
        th.join()
    return f


def expression(expr, fns):
    """Выражение вопроса: F(4), F(2023) - F(2019), (F(a)/683 + F(b)/67) / F(c)."""
    e = ungroup(expr)
    e = re.sub(r"\*\*\(([^()]*)\)\*\*", r"**(\1)", e)
    for k in fns:
        e = re.sub(r"\*\*\(([^()]*)\)\*\*", r"**(\1)", e)
    # функция с дробным аргументом: F(15548.0) -> F(15548)
    for k in fns:
        e = re.sub(r"\b%s\s*\(([-\d\s.]+)\)" % k,
                   lambda m, k=k: "%s(%s)" % (k, m.group(1).replace(" ", "")), e)
        e = re.sub(r"\b%s\s*\(" % k, "_%s(" % k, e)
    e = re.sub(r"[×·]", "*", e)
    # дробь F(a)/683 в условии — обычное деление, поэтому считаем точно (Fraction)
    from fractions import Fraction
    ns = {"Fraction": Fraction, "__builtins__": {}}
    ns.update({"_%s" % k: v for k, v in fns.items()})
    ns["_num"] = lambda v: Fraction(v) if isinstance(v, int) else v
    for k in fns:
        e = re.sub(r"(?<![\w.])_%s\(([^()]*)\)" % k,
                   lambda m, k=k: "_num(_%s(%s))" % (k, m.group(1)), e)
    return eval(e, ns)   # noqa: S307 — выражение собрано из текста задачи