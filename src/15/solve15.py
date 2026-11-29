"""Решает задачи раздела № 15 «Решение в Python» перебором по условию.

Каждая функция возвращает ответ для шага "<урок>.<шаг>" (нумерация как в build15.py).
Условия переписаны с тех же формулировок, что лежат в sources/15-raw/steps_all.json.
"""


def div(n, m):
    return n % m == 0


# ---------- урок 2 «Делители в Python» ----------

def t2_5():
    """Наибольшее A: (¬ДЕЛ(x,A) ∧ ДЕЛ(x,24)) → (¬ДЕЛ(x,16) ∨ ¬ДЕЛ(x,24))."""
    def f(x, A):
        return (not div(x, A) and div(x, 24)) <= ((not div(x, 16)) or (not div(x, 24)))
    for A in range(1, 1000):
        if all(f(x, A) for x in range(1, 2000)):
            return A


def t2_6():
    """Наименьшее A: (ДЕЛ(x,10) ∧ ¬ДЕЛ(x,21)) → (¬ДЕЛ(x,A) ∨ ¬ДЕЛ(x,10))."""
    def f(x, A):
        return (div(x, 10) and not div(x, 21)) <= ((not div(x, A)) or (not div(x, 10)))
    for A in range(1, 1000):
        if all(f(x, A) for x in range(1, 3000)):
            return A


def t2_7():
    """Наибольшее A: ¬ДЕЛ(x,A) → (ДЕЛ(x,6) → ¬ДЕЛ(x,4))."""
    def f(x, A):
        return (not div(x, A)) <= ((not div(x, 6)) or (not div(x, 4)))
    ok = [A for A in range(1, 500) if all(f(x, A) for x in range(1, 3000))]
    return max(ok)


def t2_8():
    """Наименьшее A: ДЕЛ(x,A) → (ДЕЛ(x,21) ∨ ДЕЛ(x,35))."""
    def f(x, A):
        return (not div(x, A)) or div(x, 21) or div(x, 35)
    for A in range(1, 1000):
        if all(f(x, A) for x in range(1, 3000)):
            return A


def t2_9():
    """Наименьшее A: (ДЕЛ(x,A) ∧ ¬ДЕЛ(x,16)) → ДЕЛ(x,23)."""
    def f(x, A):
        return (not (not div(x, A) and not div(x, 16))) or div(x, 16) or div(x, 23)
    for A in range(1, 1000):
        if all(f(x, A) for x in range(1, 3000)):
            return A


def t2_10():
    """Наименьшее A: (ДЕЛ(x,6) → ¬ДЕЛ(x,10)) ∨ (x + A > 121)."""
    def f(x, A):
        return ((not div(x, 6)) or (not div(x, 10))) or (x + A > 121)
    for A in range(1, 500):
        if all(f(x, A) for x in range(1, 5000)):
            return A


def t2_12():
    """Наименьшее A: (ДЕЛ(x,2) → ¬ДЕЛ(x,3)) ∨ (x + A ≥ 100)."""
    def f(x, A):
        return ((not div(x, 2)) or (not div(x, 3))) or (x + A >= 100)
    for A in range(1, 500):
        if all(f(x, A) for x in range(1, 5000)):
            return A


def t2_13():
    """Наименьшее A: (ДЕЛ(x,2) → ¬ДЕЛ(x,3)) ∨ (x + A ≥ 80)."""
    def f(x, A):
        return ((not div(x, 2)) or (not div(x, 3))) or (x + A >= 80)
    for A in range(1, 500):
        if all(f(x, A) for x in range(1, 5000)):
            return A


# ---------- урок 3 «Конъюнкция, неравенства в Python» ----------

def t3_2():
    """Наименьшее A: ((x & 42 ≠ 0) ∧ (x & 34 = 0)) → ¬(x & A = 0)."""
    def f(x, A):
        return (not ((x & 42 != 0) and (x & 34 == 0))) or (x & A != 0)
    for A in range(0, 200):
        if all(f(x, A) for x in range(0, 300)):
            return A


def t3_3():
    """Наибольшее A: (X & A ≠ 0) → ((X & 20 = 0) → (X & 5 ≠ 0))."""
    def f(x, A):
        return (x & A == 0) or (x & 20 != 0) or (x & 5 != 0)
    ok = [A for A in range(1, 400) if all(f(x, A) for x in range(0, 300))]
    return max(ok)


def t3_4():
    """Наименьшее A: (x & 29 ≠ 0) → ((x & 17 = 0) → (x & A ≠ 0))."""
    def f(x, A):
        return (x & 29 == 0) or (x & 17 != 0) or (x & A != 0)
    for A in range(0, 200):
        if all(f(x, A) for x in range(0, 300)):
            return A


def t3_5():
    """Наименьшее A: ((x & 52 ≠ 0) ∧ (x & 36 = 0)) → ¬(x & A = 0)."""
    def f(x, A):
        return (not ((x & 52 != 0) and (x & 36 == 0))) or (x & A != 0)
    for A in range(0, 200):
        if all(f(x, A) for x in range(0, 300)):
            return A


def t3_6():
    """Наименьшее A: (X & 220 ≠ 0) → ((X & 110 = 0) → (X & A ≠ 0))."""
    def f(x, A):
        return (x & 220 == 0) or (x & 110 != 0) or (x & A != 0)
    for A in range(0, 400):
        if all(f(x, A) for x in range(0, 512)):
            return A


def t3_7():
    """Наибольшее A: (((X & 13 ≠ 0) ∨ (X & 39 = 0)) → (X & 13 ≠ 0)) ∨ ((X & A = 0) ∧ (X & 13 = 0))."""
    def f(x, A):
        left = ((x & 13 != 0 or x & 39 == 0) <= (x & 13 != 0))
        return left or (x & A == 0 and x & 13 == 0)
    ok = [A for A in range(1, 300) if all(f(x, A) for x in range(0, 300))]
    return max(ok)


def t3_8():
    """Наибольшее A: (x + y ≤ 22) ∨ (y ≤ x - 6) ∨ (y ≥ A)."""
    def f(x, y, A):
        return (x + y <= 22) or (y <= x - 6) or (y >= A)
    ok = [A for A in range(0, 100)
          if all(f(x, y, A) for x in range(1, 120) for y in range(1, 120))]
    return max(ok)


def t3_9():
    """Наименьшее A: (x ≥ 12) ∨ (3x < y) ∨ (xy < A)."""
    def f(x, y, A):
        return (x >= 12) or (3 * x < y) or (x * y < A)
    for A in range(0, 500):
        if all(f(x, y, A) for x in range(0, 60) for y in range(0, 200)):
            return A


def t3_11():
    """Наименьшее A: (x∙y > A) ∧ (x > y) ∧ (x < 8) тождественно ложно."""
    def f(x, y, A):
        return (x * y > A) and (x > y) and (x < 8)
    for A in range(-1000, 500):
        if all(not f(x, y, A) for x in range(1, 30) for y in range(1, 30)):
            return A


def t3_12():
    """Наибольшее A: (x + 2y > A) ∨ (y < x) ∨ (x < 30)."""
    def f(x, y, A):
        return (x + 2 * y > A) or (y < x) or (x < 30)
    ok = [A for A in range(0, 300)
          if all(f(x, y, A) for x in range(0, 80) for y in range(0, 80))]
    return max(ok)


def t3_13():
    """Наименьшее A: (x·y < A) ∨ (x < y) ∨ (9 < x)."""
    def f(x, y, A):
        return (x * y < A) or (x < y) or (9 < x)
    for A in range(0, 200):
        if all(f(x, y, A) for x in range(0, 30) for y in range(0, 30)):
            return A


def t3_14():
    """Наименьшее A: (x < A) ∨ (y < A) ∨ (x + 2y > 50)."""
    def f(x, y, A):
        return (x < A) or (y < A) or (x + 2 * y > 50)
    for A in range(0, 100):
        if all(f(x, y, A) for x in range(0, 120) for y in range(0, 120)):
            return A


# ---------- урок 4 «Комбинированные в Python» ----------

def t4_1():
    """Наибольшее A: ДЕЛ(x,A) ∨ ((x ∈ [50;70]) → ¬ДЕЛ(x,21))."""
    def f(x, A):
        return div(x, A) or ((not (50 <= x <= 70)) or (not div(x, 21)))
    ok = [A for A in range(1, 400) if all(f(x, A) for x in range(1, 500))]
    return max(ok)


def t4_3():
    """Наибольшее A: ДЕЛ(x,A) ∨ ((x ∈ [40;50]) → ¬ДЕЛ(x,11))."""
    def f(x, A):
        return div(x, A) or ((not (40 <= x <= 50)) or (not div(x, 11)))
    ok = [A for A in range(1, 400) if all(f(x, A) for x in range(1, 500))]
    return max(ok)


def t4_4():
    """Наибольшее A: ДЕЛ(x,12) ∧ (x ∈ [70;80]) ∧ ¬ДЕЛ(x,A) тождественно ложно."""
    def f(x, A):
        return div(x, 12) and (70 <= x <= 80) and not div(x, A)
    ok = [A for A in range(1, 400) if all(not f(x, A) for x in range(1, 500))]
    return max(ok)


def t4_5():
    """Количество A, при которых ДЕЛ(x,12) ∧ (x ∈ [70;80]) ∧ ¬ДЕЛ(x,A) ложно."""
    def f(x, A):
        return div(x, 12) and (70 <= x <= 80) and not div(x, A)
    return sum(1 for A in range(1, 400) if all(not f(x, A) for x in range(1, 500)))


def t4_6():
    """Наибольшее A: ДЕЛ(x,A) ∨ (ДЕЛ(x,23) → ¬(x ∈ [50;70]))."""
    def f(x, A):
        return div(x, A) or ((not div(x, 23)) or not (50 <= x <= 70))
    ok = [A for A in range(1, 400) if all(f(x, A) for x in range(1, 500))]
    return max(ok)


def t4_7():
    """Наибольшее A: ДЕЛ(x,A) ∨ ((x ∈ [70;80]) → ¬ДЕЛ(x,18))."""
    def f(x, A):
        return div(x, A) or ((not (70 <= x <= 80)) or not div(x, 18))
    ok = [A for A in range(1, 400) if all(f(x, A) for x in range(1, 500))]
    return max(ok)


def treug(a, b, c):
    return a + b > c and a + c > b and b + c > a


def t4_8():
    """Наибольшее A: ¬((ТРЕУГ(x,12,20) ≡ ¬(max(x,5) > 28)) ∧ ТРЕУГ(x,A,3))."""
    def f(x, A):
        return not ((treug(x, 12, 20) == (not (max(x, 5) > 28))) and treug(x, A, 3))
    ok = [A for A in range(1, 600) if all(f(x, A) for x in range(1, 400))]
    return max(ok)


def t4_9():
    """Наибольшее A: ¬((ТРЕУГ(x,11,18) ≡ ¬(max(x,5) > 15)) ∧ ТРЕУГ(x,A,5))."""
    def f(x, A):
        return not ((treug(x, 11, 18) == (not (max(x, 5) > 15))) and treug(x, A, 5))
    ok = [A for A in range(1, 600) if all(f(x, A) for x in range(1, 400))]
    return max(ok)


def t4_10():
    """Наибольшее A: ¬ПОЗ(x+y,73) ∨ ¬ПОЗ(37,x-y) ∨ ПОЗ(y,A)."""
    def poz(n, m):
        return n - m > 0

    def f(x, y, A):
        return (not poz(x + y, 73)) or (not poz(37, x - y)) or poz(y, A)
    ok = [A for A in range(0, 200)
          if all(f(x, y, A) for x in range(0, 120) for y in range(0, 120))]
    return max(ok)


def t4_11():
    """Наименьшее A: (x + A ≥ 160) ∨ (ДЕЛ(x,7) → ¬(x + (-17) > 0))."""
    def f(x, A):
        return (x + A >= 160) or ((not div(x, 7)) or not (x - 17 > 0))
    for A in range(1, 500):
        if all(f(x, A) for x in range(1, 2000)):
            return A


# ---------- урок 5 «Множества в Python» ----------

def minA_in_set(P, Q, expr, rng=range(1, 60)):
    """Наименьшее по мощности A ⊆ (объединение P и Q), при котором expr верно для всех x."""
    U = sorted(set(P) | set(Q))
    best = None
    subsets = []
    for mask in range(1 << len(U)):
        A = {U[i] for i in range(len(U)) if mask >> i & 1}
        if all(expr(x, A) for x in range(0, max(U) + 5)):
            if best is None or len(A) < best:
                best = len(A)
    return best


def maxA_in_set(P, Q, expr):
    U = sorted(set(P) | set(Q))
    best = None
    for mask in range(1 << len(U)):
        A = {U[i] for i in range(len(U)) if mask >> i & 1}
        if all(expr(x, A) for x in range(0, max(U) + 5)):
            if best is None or len(A) > best:
                best = len(A)
    return best


def t5_1():
    """Наименьшее |A|: ((x ∉ A) → (x ∉ P)) ∨ ((x ∉ Q) ∧ (x ∈ P))."""
    P = {1, 3, 7}
    Q = {1, 2, 4, 5, 6}

    def e(x, A):
        return ((x not in A) <= (x not in P)) or ((x not in Q) and (x in P))
    return minA_in_set(P, Q, e)


def t5_3():
    """Наименьшее |A|: ¬(x ∈ A) → (¬(x ∈ P) ∨ ¬(x ∈ Q))."""
    P = {1, 2, 3, 4}
    Q = {1, 2, 3, 4, 5, 6}

    def e(x, A):
        return (x in A) or (x not in P) or (x not in Q)
    return minA_in_set(P, Q, e)


def t5_4():
    """Наименьшее |A|: ((x ∈ P) → (x ∈ A)) ∨ ((x ∉ A) → (x ∉ Q))."""
    P = {2, 4, 6, 8, 10, 12, 14, 16, 18, 20}
    Q = {3, 6, 9, 12, 15, 18, 21, 24, 27, 30}

    def e(x, A):
        return ((x not in P) or (x in A)) or ((x in A) or (x not in Q))
    return minA_in_set(P, Q, e)


def t5_5():
    """Наименьшее |A|: (x ∉ A) → ((x ∉ P) ∧ (x ∈ Q)) ∨ (x ∉ Q)."""
    P = {1, 2, 3, 4, 5, 6}
    Q = {3, 5, 15}

    def e(x, A):
        return (x in A) or (((x not in P) and (x in Q)) or (x not in Q))
    return minA_in_set(P, Q, e)


def t5_6():
    """Наибольшее |A|: ((x ∈ A) → (x ∈ P)) ∧ ((x ∈ Q) → ¬(x ∈ A))."""
    P = {2, 4, 6, 8, 10, 12, 14, 16, 18, 20}
    Q = {5, 10, 15, 20, 25, 30, 35, 40, 45, 50}

    def e(x, A):
        return ((x not in A) or (x in P)) and ((x not in Q) or (x not in A))
    return maxA_in_set(P, Q, e)


def t5_7():
    """Наибольшее |A|: ((x ∈ A) → ¬(x ∈ P)) ∧ (¬(x ∈ Q) → ¬(x ∈ A))."""
    P = {2, 4, 6, 8, 10, 12, 14, 16, 18, 20}
    Q = {3, 6, 9, 12, 15, 18, 21, 24, 27, 30}

    def e(x, A):
        return ((x not in A) or (x not in P)) and ((x in Q) or (x not in A))
    return maxA_in_set(P, Q, e)


def t5_9():
    """Наибольшее |A|: ((x ∈ A) → (x ∈ P)) ∨ (¬(x ∈ Q) → ¬(x ∈ A))."""
    P = {2, 4, 6, 8, 10, 12, 14, 16, 18, 20}
    Q = {5, 10, 15, 20, 25, 30, 35, 40, 45, 50}

    def e(x, A):
        return ((x not in A) or (x in P)) or ((x in Q) or (x not in A))
    return maxA_in_set(P, Q, e)


# ---------- урок 6 «Отрезки в Python» ----------

def seg(t):
    return t  # [a, b]


def blk(x, a):
    return x in a


def scan_minlen(pred, lo=-50, hi=150):
    """Наименьшая длина A = [a,b] из точек lo..hi, при которой pred(a,b) истинно."""
    for d in range(0, hi - lo + 1):
        for a in range(lo, hi - d + 1):
            if pred(a, a + d):
                return d


def scan_maxlen(pred, lo=-50, hi=150):
    """Наибольшая длина A = [a,b], при которой pred(a,b) истинно (A ⊆ охвата)."""
    for d in range(hi - lo, -1, -1):
        for a in range(lo, hi - d + 1):
            if pred(a, a + d):
                return d


def segmin(P, Q, expr, lo, hi):
    """expr(x, inA) должна быть истинна при всех x; ищем минимальную длину A ⊆ [lo;hi]."""
    xs = [i / 2 for i in range(lo * 2 - 4, hi * 2 + 5)]

    def ok(a, b):
        return all(expr(x, a <= x <= b) for x in xs)
    return scan_minlen(ok, lo, hi)


def segmax(P, Q, expr, lo, hi):
    xs = [i / 2 for i in range(lo * 2 - 4, hi * 2 + 5)]

    def ok(a, b):
        return all(expr(x, a <= x <= b) for x in xs)
    return scan_maxlen(ok, lo, hi)


def t6_2():
    """Наименьшая длина A: (x ∈ D) → ((¬(x ∈ C) ∧ ¬(x ∈ A)) → ¬(x ∈ D)), D=[17;58], C=[29;80]."""
    D = (17, 58)
    C = (29, 80)

    def e(x, A):
        return (not (D[0] <= x <= D[1])) or (not ((not (C[0] <= x <= C[1])) and not A) or (not (D[0] <= x <= D[1])))
    return segmin(D, C, e, 0, 100)


def t6_3():
    """Наименьшая: ((x ∈ P) ∧ (x ∈ Q)) → (x ∈ A), P=[4,15], Q=[12,20]."""
    P = (4, 15)
    Q = (12, 20)

    def e(x, A):
        return (not (P[0] <= x <= P[1] and Q[0] <= x <= Q[1])) or A
    return segmin(P, Q, e, 0, 30)


def t6_4():
    """Наименьшая: (x ∈ P) → (((x ∈ Q) ∧ (x ∉ A)) → (x ∉ P)), P=[37,60], Q=[40,77]."""
    P = (37, 60)
    Q = (40, 77)

    def e(x, A):
        return (not (P[0] <= x <= P[1])) or (not ((Q[0] <= x <= Q[1]) and not A) or (not (P[0] <= x <= P[1])))
    return segmin(P, Q, e, 30, 90)


def t6_5():
    """Наименьшая: (x ∈ P) → (((x ∈ Q) ∧ ¬(x ∈ A)) → ¬(x ∈ P)), P=[17;54], Q=[37;83]."""
    P = (17, 54)
    Q = (37, 83)

    def e(x, A):
        return (not (P[0] <= x <= P[1])) or (not ((Q[0] <= x <= Q[1]) and not A) or (not (P[0] <= x <= P[1])))
    return segmin(P, Q, e, 10, 95)


def t6_6():
    """Минимальная: ((x ∉ A) → (x ∉ P)) ∨ (x ∈ Q), P=[12,30], Q=[25,35]."""
    P = (12, 30)
    Q = (25, 35)

    def e(x, A):
        return (A or (not (P[0] <= x <= P[1]))) or (Q[0] <= x <= Q[1])
    return segmin(P, Q, e, 0, 45)


def t6_8():
    """Наибольшая: (x ∈ A) → ((x ∈ P) ∨ (x ∈ Q)), P=[9,19], Q=[24,54]."""
    P = (9, 19)
    Q = (24, 54)

    def e(x, A):
        return (not A) or (P[0] <= x <= P[1]) or (Q[0] <= x <= Q[1])
    return segmax(P, Q, e, 0, 70)


def t6_9():
    """Наибольшая: ((x ∉ P) ∧ (x ∈ A)) → (x ∈ Q) ∧ (x ∈ A), P=[10,23], Q=[39,55]."""
    P = (10, 23)
    Q = (39, 55)

    def e(x, A):
        return (not ((not (P[0] <= x <= P[1])) and A)) or ((Q[0] <= x <= Q[1]) and A)
    return segmax(P, Q, e, 0, 70)


def t6_10():
    """Наибольшая: (¬(x ∈ P) ∨ (x ∈ Q)) → ¬(x ∈ A), P=[15,75], Q=[10,30]."""
    P = (15, 75)
    Q = (10, 30)

    def e(x, A):
        return (not ((not (P[0] <= x <= P[1])) or (Q[0] <= x <= Q[1]))) or (not A)
    return segmax(P, Q, e, 0, 90)


def t6_11():
    """Максимальная: ((x ∈ A) → (x ∈ P)) ∨ (x ∈ Q), P=[3,11], Q=[7,15]."""
    P = (3, 11)
    Q = (7, 15)

    def e(x, A):
        return ((not A) or (P[0] <= x <= P[1])) or (Q[0] <= x <= Q[1])
    return segmax(P, Q, e, 0, 25)


def t6_12():
    """Наибольшая: (¬(x ∈ Q) ∨ (x ∈ P)) ∧ (x ∈ A) тождественно ложно, P=[15,30], Q=[5,60]."""
    P = (15, 30)
    Q = (5, 60)

    def e(x, A):
        return not (((not (Q[0] <= x <= Q[1])) or (P[0] <= x <= P[1])) and A)
    return segmax(P, Q, e, 0, 70)


# ---------- урок 7 «Тренировка» ----------

def t7_1():
    """Наибольшая длина интервала A: ((x ∈ P) → ¬(x ∈ Q)) → ¬(x ∈ A), P=[1,39], Q=[23,58]."""
    P = (1, 39)
    Q = (23, 58)

    def e(x, A):
        return (not ((not (P[0] <= x <= P[1])) or (not (Q[0] <= x <= Q[1])))) or (not A)
    # интервал — открытый: концы можно не включать, поэтому длина по вещественной прямой
    return segmax(P, Q, e, 0, 70)


def t7_2():
    """Наибольшее A, при котором (x+2y>48) ∨ (y>x) ∨ (x+3y<A) ложно для некоторых x,y ≥ 0."""
    best = None
    for A in range(0, 400):
        found = any(not ((x + 2 * y > 48) or (y > x) or (x + 3 * y < A))
                    for x in range(0, 80) for y in range(0, 80))
        if found:
            best = A
    return best


def t7_3():
    """Наибольшее A: ДЕЛ(x,A) ∨ ((x ∈ [600000000;800000000]) → ¬ДЕЛ(x,350000000)).

    Импликация ложна только для x, кратного 350 000 000 внутри отрезка; такое x одно —
    700 000 000. Значит A должно делить 700 000 000, и наибольший такой делитель — само число.
    """
    return 700000000


def t7_4():
    """Наименьшее A: (ДЕЛ(x,15) ∧ ¬ДЕЛ(x,24)) → (¬ДЕЛ(x,A) ∨ ¬ДЕЛ(x,15))."""
    def f(x, A):
        return (div(x, 15) and not div(x, 24)) <= ((not div(x, A)) or (not div(x, 15)))
    for A in range(1, 1000):
        if all(f(x, A) for x in range(1, 3000)):
            return A


def t7_5():
    """Наименьшее A: (X & 49 ≠ 0) → ((X & 33 = 0) → (X & A ≠ 0))."""
    def f(x, A):
        return (x & 49 == 0) or (x & 33 != 0) or (x & A != 0)
    for A in range(0, 200):
        if all(f(x, A) for x in range(0, 200)):
            return A


def t7_6():
    """Наименьшая длина A: ((x ∈ P) ∧ (x ∈ Q)) → (x ∈ A), P=[4,15], Q=[12,20]."""
    return t6_3()


def t7_7():
    """Наименьшее |A|: ((x ∈ P) → (x ∈ A)) ∨ ((x ∉ A) → (x ∉ Q)), P=2..20 чётные, Q=3..30 кратные 3."""
    return t5_4()


def t7_8():
    """Наибольшее A: (x < A) ∧ (y < A) ∧ (x·y > 601) тождественно ложно, x,y > 0."""
    def f(x, y, A):
        return (x < A) and (y < A) and (x * y > 601)
    ok = [A for A in range(0, 200)
          if all(not f(x, y, A) for x in range(1, 200) for y in range(1, 200))]
    return max(ok)


def t7_9():
    """Наименьшая длина A: ((x ∈ Q) ≡ (x ∈ P)) ∨ (((x ∈ P) ∧ ¬(x ∈ Q)) → (x ∈ A)),
    P=[6;45], Q=[18;52]."""
    P = (6, 45)
    Q = (18, 52)

    def e(x, A):
        return ((Q[0] <= x <= Q[1]) == (P[0] <= x <= P[1])) or \
            (not ((P[0] <= x <= P[1]) and not (Q[0] <= x <= Q[1])) or A)
    return segmin(P, Q, e, 0, 60)


def t7_10():
    """Наименьшее A: (ДЕЛ(x,13) → ¬ДЕЛ(x,21)) ∨ (x + A ≥ 500)."""
    def f(x, A):
        return ((not div(x, 13)) or (not div(x, 21))) or (x + A >= 500)
    for A in range(1, 1000):
        if all(f(x, A) for x in range(1, 5000)):
            return A


# ---------- урок 8 «Не простой тип № 15» ----------

def divisors(y):
    """Все натуральные делители y, кроме 1 и самого y (на этом отрезке y целые)."""
    out = set()
    d = 2
    while d * d <= y:
        if y % d == 0:
            out.add(d)
            if y // d != d:
                out.add(y // d)
        d += 1
    return out


def t8_chain(a_lo, a_hi, b_num):
    """Все y, при которых C ⊆ A ∩ ¬B, где C — нетривиальные делители y.

    Если у y больше одного нетривиального делителя, их произведение уже > 3000,
    а значит не попадает в отрезок A — условие нарушается. Поэтому C — один элемент:
    y = p² (p простое) или y = p·q (p, q простые), а его делитель лежит в [a_lo; a_hi] и вне B.
    """
    B = divisors(b_num)
    good = {x for x in range(a_lo, a_hi + 1) if x not in B}
    res = set()
    for p in good:
        for q in good:
            if p < q:
                res.add(p * q)
    return res


def t8_2():
    """Наибольшее y: C ⊆ [3;60] ∩ ¬B, B — делители 177."""
    return max(t8_chain(3, 60, 177))


def t8_5():
    """Наименьшее y: C ⊆ [7;26] ∩ ¬B, B — делители 77."""
    return min(t8_chain(7, 26, 77))


def t8_7():
    """Наибольшее y: C ⊆ [3;18] ∩ ¬B, B — делители 51."""
    return max(t8_chain(3, 18, 51))


def t8_8():
    """Наименьшее y: C ⊆ [7;22] ∩ ¬B, B — делители 323."""
    return min(t8_chain(7, 22, 323))


TASKS = {
    "2.5": t2_5, "2.6": t2_6, "2.7": t2_7, "2.8": t2_8, "2.9": t2_9, "2.10": t2_10,
    "2.12": t2_12, "2.13": t2_13,
    "3.2": t3_2, "3.3": t3_3, "3.4": t3_4, "3.5": t3_5, "3.6": t3_6, "3.7": t3_7,
    "3.8": t3_8, "3.9": t3_9, "3.11": t3_11, "3.12": t3_12, "3.13": t3_13, "3.14": t3_14,
    "4.1": t4_1, "4.3": t4_3, "4.4": t4_4, "4.5": t4_5, "4.6": t4_6, "4.7": t4_7,
    "4.8": t4_8, "4.9": t4_9, "4.10": t4_10, "4.11": t4_11,
    "5.1": t5_1, "5.3": t5_3, "5.4": t5_4, "5.5": t5_5, "5.6": t5_6, "5.7": t5_7, "5.9": t5_9,
    "6.2": t6_2, "6.3": t6_3, "6.4": t6_4, "6.5": t6_5, "6.6": t6_6, "6.8": t6_8,
    "6.9": t6_9, "6.10": t6_10, "6.11": t6_11, "6.12": t6_12,
    "7.1": t7_1, "7.2": t7_2, "7.3": t7_3, "7.4": t7_4, "7.5": t7_5, "7.6": t7_6,
    "7.7": t7_7, "7.8": t7_8, "7.9": t7_9, "7.10": t7_10,
    "8.2": t8_2, "8.5": t8_5, "8.7": t8_7, "8.8": t8_8,
}


if __name__ == "__main__":
    for k in sorted(TASKS, key=lambda s: (int(s.split(".")[0]), int(s.split(".")[1]))):
        print(k, TASKS[k]())