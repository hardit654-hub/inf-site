"""Решает задачи раздела № 23 «Решение с помощью рекурсии» (счёт программ).

Ключ — "<урок>.<шаг>" как в src/23/build23.py. Каждая функция — дословный пересказ
условия шага: команды, начало, конец, обязательные и запрещённые числа.
"""
from functools import lru_cache


# ---------- урок 1 «Стандартные и с запрещёнными числами» ----------
# команды: +a, *b; запрещённые числа задаются списком ban

def prog_up(start, end, ops, ban=()):
    """Число программ из start в end.

    ops задаются парами (тип, значение): '+' прибавить, '*' умножить,
    'sq' возвести в квадрат, 'prev' прибавить предыдущее (x + x − 1),
    'half' умножить на 1.5 (только для чётного числа).
    """
    ban = set(ban)

    def step(x, t, v):
        if t == '+':
            return x + v
        if t == '*':
            return x * v
        if t == 'sq':
            return x * x
        if t == 'prev':
            return x + x - 1
        if t == 'half':
            return x * 3 // 2 if x % 2 == 0 else None
        raise ValueError(t)

    @lru_cache(None)
    def f(x):
        if x in ban or x > end:
            return 0
        if x == end:
            return 1
        s = 0
        for t, v in ops:
            y = step(x, t, v)
            if y is not None:
                s += f(y)
        return s
    return f(start)


def prog_down(start, end, ops, ban=()):
    """То же для команд, уменьшающих число."""
    ban = set(ban)

    @lru_cache(None)
    def f(x):
        if x in ban or x < end:
            return 0
        if x == end:
            return 1
        return sum(f(fn(x)) for fn in ops)
    return f(start)


def t1_4():
    """+2, *2: из 1 в 24."""
    return prog_up(1, 24, [('+', 2), ('*', 2)])


def t1_5():
    """+1, *4: из 1 в 55."""
    return prog_up(1, 55, [('+', 1), ('*', 4)])


def t1_6():
    """+1, *2: из 1 в 21, без 10."""
    return prog_up(1, 21, [('+', 1), ('*', 2)], ban=[10])


def t1_7():
    """+1, *2, *3: из 2 в 25, без 20."""
    return prog_up(2, 25, [('+', 1), ('*', 2), ('*', 3)], ban=[20])


def t1_8():
    """Минус: −2, −5: из 23 в 2."""
    return prog_down(23, 2, [lambda x: x - 2, lambda x: x - 5])


def t1_10():
    """Минус: −1, −2, −3: из 68 в 60."""
    return prog_down(68, 60, [lambda x: x - 1, lambda x: x - 2, lambda x: x - 3])


def t1_11():
    """Минус: −1, −2, −3: из 68 в 30."""
    return prog_down(68, 30, [lambda x: x - 1, lambda x: x - 2, lambda x: x - 3])


def t1_12():
    """−1, −2, целая часть от деления на 3: из 19 в 3, без 9 и 16."""
    return prog_down(19, 3, [lambda x: x - 1, lambda x: x - 2, lambda x: x // 3], ban=[9, 16])


def t1_13():
    """−1, //2, //3: из 20 в 1, без 12 и 14."""
    return prog_down(20, 1, [lambda x: x - 1, lambda x: x // 2, lambda x: x // 3], ban=[12, 14])


def t1_14():
    """A +1, B *2, C возвести в квадрат: из 2 в 20, без 11."""
    return prog_up(2, 20, [('+', 1), ('*', 2), ('sq', 0)], ban=[11])


# ---------- урок 2 «С обязательными числами» ----------

def t2_1():
    """+3, *2: из 3 в 63, через 27."""
    return prog_up(3, 27, [('+', 3), ('*', 2)]) * prog_up(27, 63, [('+', 3), ('*', 2)])


def t2_4():
    """+1, *5: из 3 в 68, через 30."""
    return prog_up(3, 30, [('+', 1), ('*', 5)]) * prog_up(30, 68, [('+', 1), ('*', 5)])


def t2_5():
    """−1, //2: из 30 в 1, через 12."""
    ops = [lambda x: x - 1, lambda x: x // 2]
    return prog_down(30, 12, ops) * prog_down(12, 1, ops)


def t2_6():
    """+2, *2: из 1 в 52, через 18."""
    return prog_up(1, 18, [('+', 2), ('*', 2)]) * prog_up(18, 52, [('+', 2), ('*', 2)])


def t2_7():
    """+1, *2: из 1 в 21, через 10, без 18."""
    return prog_up(1, 10, [('+', 1), ('*', 2)], ban=[18]) * \
        prog_up(10, 21, [('+', 1), ('*', 2)], ban=[18])


def t2_10():
    """+1, *2: из 1 в 35, через 10, без 17."""
    return prog_up(1, 10, [('+', 1), ('*', 2)], ban=[17]) * \
        prog_up(10, 35, [('+', 1), ('*', 2)], ban=[17])


def t2_11():
    """−1, −3, //2: из 19 в 3, через 10, без 7."""
    ops = [lambda x: x - 1, lambda x: x - 3, lambda x: x // 2]
    return prog_down(19, 10, ops, ban=[7]) * prog_down(10, 3, ops, ban=[7])


def t2_12():
    """+2, +3, *2: из 3 в 25, через 10, без 17."""
    ops = [('+', 2), ('+', 3), ('*', 2)]
    return prog_up(3, 10, ops, ban=[17]) * prog_up(10, 25, ops, ban=[17])


def t2_13():
    """+2, +3, *2: из 3 в 80, через 10, без 17."""
    ops = [('+', 2), ('+', 3), ('*', 2)]
    return prog_up(3, 10, ops, ban=[17]) * prog_up(10, 80, ops, ban=[17])


def t2_14():
    """+1, *3, «прибавь предыдущее» (x + x − 1): из 2 в 27."""
    return prog_up(2, 27, [('+', 1), ('*', 3), ('prev', 0)])


def t2_15():
    """+1 и «припиши 1» (x·10 + 1): из 1 в 450.

    Хитрость: команда «припиши 1» увеличивает число минимум в 10 раз, значит
    результат всегда оканчивается на 1, а дальше выйти за 450 можно только шагами +1.
    Перебор идёт по всем числам до 450 включительно.
    """
    @lru_cache(None)
    def f(x):
        if x > 450:
            return 0
        if x == 450:
            return 1
        return f(x + 1) + f(x * 10 + 1)
    return f(1)


def t2_16():
    """+1, *2: из 1 в 35, через 10 и через 17."""
    ops = [('+', 1), ('*', 2)]
    return prog_up(1, 10, ops) * prog_up(10, 17, ops) * prog_up(17, 35, ops)


# ---------- урок 3 «Не всегда выполнимые команды» ----------

def swap_units(x):
    """Поменять местами две младшие цифры; None, если команда неприменима."""
    t = x % 10
    d = (x // 10) % 10
    if d >= t:
        return None
    return (x // 100) * 100 + t * 10 + d


def replace_digit(x, a, b):
    """Заменить каждую цифру a на b; None, если в записи числа нет a."""
    s = str(x)
    if str(a) not in s:
        return None
    return int(s.replace(str(a), str(b)))


def prog_mixed(start, end, inc, extra):
    """Обход снизу вверх: +inc и команда extra, которая может быть неприменима."""
    @lru_cache(None)
    def f(x):
        if x > end:
            return 0
        if x == end:
            return 1
        s = f(x + inc)
        y = extra(x)
        if y is not None:
            s += f(y)
        return s
    return f(start)


def t3_2():
    """+1, «поменяй местами»: из 101 в 154."""
    return prog_mixed(101, 154, 1, swap_units)


def t3_4():
    """+3, «поменяй местами»: из 100 в 169."""
    return prog_mixed(100, 169, 3, swap_units)


def t3_5():
    """A +1, B «каждую 1 заменить на 3»: из 10 в 84."""
    return prog_mixed(10, 84, 1, lambda x: replace_digit(x, 1, 3))


def t3_6():
    """A +1, B «каждую 1 заменить на 2»: из 11 в 92."""
    return prog_mixed(11, 92, 1, lambda x: replace_digit(x, 1, 2))


def t3_7():
    """+1, *1.5 (только для чётных): из 1 в 68."""
    return prog_up(1, 68, [('+', 1), ('half', 0)])


def t3_8():
    """+1, «увеличь число десятков на 1» (нельзя при десятках = 9): из 10 в 68."""
    def tens(x):
        if x < 10:
            return None
        d = (x // 10) % 10
        if d == 9:
            return None
        return x + 10
    return prog_mixed(10, 68, 1, tens)


# ---------- урок 4 «Тренировка» ----------

def t4_1():
    """+1, +3, *2: из 1 в 15."""
    return prog_up(1, 15, [('+', 1), ('+', 3), ('*', 2)])


def t4_2():
    """+1, +3, возвести в квадрат: из 2 в 19."""
    return prog_up(2, 19, [('+', 1), ('+', 3), ('sq', 0)])


def t4_3():
    """+1, +2, +3: из 4 в 15, через 8."""
    ops = [('+', 1), ('+', 2), ('+', 3)]
    return prog_up(4, 8, ops) * prog_up(8, 15, ops)


def t4_4():
    """+1, +2, *3: из 1 в 15, через 10, без 14."""
    ops = [('+', 1), ('+', 2), ('*', 3)]
    return prog_up(1, 10, ops, ban=[14]) * prog_up(10, 15, ops, ban=[14])


def t4_5():
    """A +1, B +3, C *3: из 3 в 18, без 9 и 15."""
    return prog_up(3, 18, [('+', 1), ('+', 3), ('*', 3)], ban=[9, 15])


def t4_6():
    """A −2, B //2: из 38 в 2, через 16."""
    ops = [lambda x: x - 2, lambda x: x // 2]
    return prog_down(38, 16, ops) * prog_down(16, 2, ops)


def is_prime(x):
    """Простое ли число (для x ≥ 2)."""
    if x < 2:
        return False
    d = 2
    while d * d <= x:
        if x % d == 0:
            return False
        d += 1
    return True


def t4_7():
    """+1, +2, *3: из 8 в 32, через 16, без простых чисел."""
    ops = [('+', 1), ('+', 2), ('*', 3)]
    ban = [x for x in range(2, 33) if is_prime(x)]
    return prog_up(8, 16, ops, ban=ban) * prog_up(16, 32, ops, ban=ban)


def t4_8():
    """Повтор 3.5: A +1, B «каждую 1 заменить на 3»: из 10 в 84."""
    return t3_5()


def t4_9():
    """A +1, B «поменяй местами»: из 100 в 150."""
    return prog_mixed(100, 150, 1, swap_units)


TASKS = {
    "1.4": t1_4, "1.5": t1_5, "1.6": t1_6, "1.7": t1_7, "1.8": t1_8,
    "1.10": t1_10, "1.11": t1_11, "1.12": t1_12, "1.13": t1_13, "1.14": t1_14,
    "2.1": t2_1, "2.4": t2_4, "2.5": t2_5, "2.6": t2_6, "2.7": t2_7, "2.10": t2_10,
    "2.11": t2_11, "2.12": t2_12, "2.13": t2_13, "2.14": t2_14, "2.15": t2_15, "2.16": t2_16,
    "3.2": t3_2, "3.4": t3_4, "3.5": t3_5, "3.6": t3_6, "3.7": t3_7, "3.8": t3_8,
    "4.1": t4_1, "4.2": t4_2, "4.3": t4_3, "4.4": t4_4, "4.5": t4_5, "4.6": t4_6,
    "4.7": t4_7, "4.8": t4_8, "4.9": t4_9,
}

if __name__ == "__main__":
    for k in sorted(TASKS, key=lambda s: (int(s.split(".")[0]), int(s.split(".")[1]))):
        print(k, TASKS[k]())