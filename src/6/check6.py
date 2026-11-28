"""Подсчёт задач раздела № 6 «Черепаха» по текстам условий.

Каждая задача решается тем же способом, что и на разборе: путь Черепахи
строится по программе, фигуры выделяются в отдельные линии, затем считаются
точки/площади/периметры. Запуск: python3 src/6/check6.py
"""
import math

# ---------------------------------------------------------------- черепаха


def path(prog, x=0.0, y=0.0, a=0.0, down=True):
    """Программа -> (отрезки, конечные (x, y, a, down)).

    prog: список пар ('f'|'b'|'r'|'l'|'up'|'down', величина).
    Голова смотрит в +y, поворот 'r' — по часовой стрелке.
    """
    segs = []
    cur = None
    for cmd, v in prog:
        if cmd == 'up':
            down, cur = False, None
        elif cmd == 'down':
            down, cur = True, None
        elif cmd in ('f', 'b'):
            k = 1 if cmd == 'f' else -1
            if down and cur is None:
                cur = (x, y)
            nx = x + k * math.sin(math.radians(a)) * v
            ny = y + k * math.cos(math.radians(a)) * v
            if down:
                segs.append((cur, (nx, ny)))
                cur = (nx, ny)
            x, y = nx, ny
        elif cmd == 'r':
            a += v
        elif cmd == 'l':
            a -= v
    return segs, (x, y, a, down)


def rep(n, prog):
    return prog * n


def snap(p, eps=1e-6):
    return (round(p[0], 6) + 0.0, round(p[1], 6) + 0.0)


def bbox(segs):
    xs = [p[0] for s in segs for p in s]
    ys = [p[1] for s in segs for p in s]
    return (min(xs), max(xs), min(ys), max(ys))


def line_points(segs):
    """Целочисленные точки, лежащие на отрезках."""
    out = set()
    for (x1, y1), (x2, y2) in segs:
        dx, dy = x2 - x1, y2 - y1
        n = int(round(max(abs(dx), abs(dy)) * 2))
        if n == 0:
            n = 2
        for i in range(n + 1):
            t = i / n
            px, py = x1 + t * dx, y1 + t * dy
            if abs(px - round(px)) < 1e-6 and abs(py - round(py)) < 1e-6:
                out.add((int(round(px)), int(round(py))))
    return out


def _jitter(segs):
    """Сдвигаем всё на пол-шага, чтобы узловые точки не попадали на луч."""
    d = 0.0071
    return [((x1 + d, y1 + d), (x2 + d, y2 + d)) for (x1, y1), (x2, y2) in segs]


def area_inside(segs, box=None, boundary=False):
    """Целочисленные точки внутри области (по умолчанию без точек на линии)."""
    if box is None:
        x0, x1, y0, y1 = bbox(segs)
        box = (x0 - 1, x1 + 1, y0 - 1, y1 + 1)
    x0, x1, y0, y1 = box
    sh = _jitter(segs)
    onl = line_points(segs)
    out = set()
    for px in range(int(math.floor(x0)), int(math.ceil(x1)) + 1):
        for py in range(int(math.floor(y0)), int(math.ceil(y1)) + 1):
            if not boundary and (px, py) in onl:
                continue
            c = 0
            for (ax, ay), (bx, by) in sh:
                if (ay > py) != (by > py):
                    t = (py - ay) / (by - ay)
                    if ax + t * (bx - ax) > px:
                        c += 1
            if c % 2:
                out.add((px, py))
    return out


def poly_inside(poly, box=None):
    if box is not None:
        x0, x1, y0, y1 = box[0][0], box[0][1], box[1][0], box[1][1]
    else:
        x0, x1, y0, y1 = bbox_poly(poly)
    sh = [((x + 0.0071, y + 0.0071)) for x, y in poly]
    out = set()
    for px in range(int(math.floor(x0)), int(math.ceil(x1)) + 1):
        for py in range(int(math.floor(y0)), int(math.ceil(y1)) + 1):
            c = 0
            for i in range(len(sh)):
                ax, ay = sh[i]
                bx, by = sh[(i + 1) % len(sh)]
                if (ay > py) != (by > py):
                    t = (py - ay) / (by - ay)
                    if ax + t * (bx - ax) > px:
                        c += 1
            if c % 2:
                out.add((px, py))
    return out


def bbox_poly(poly):
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    return (min(xs), max(xs), min(ys), max(ys))


def polygon_area(poly):
    s = 0.0
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2


def perimeter_rects(rects):
    """Периметр объединения прямоугольников [(x0,x1,y0,y1)]."""
    segs = set()
    for (x0, x1, y0, y1) in rects:
        for x in range(int(x0), int(x1)):
            segs.add((x, y0, x, y0))  # placeholder, ниже считаем реально
    # разбиваем на единичные квадраты и считаем внешние рёбра
    cells = set()
    for (x0, x1, y0, y1) in rects:
        for x in range(int(x0), int(x1)):
            for y in range(int(y0), int(y1)):
                cells.add((x, y))
    p = 0
    for (x, y) in cells:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + dx, y + dy) not in cells:
                p += 1
    return p


def count_rect_points(rects):
    """Число целых точек в объединении прямоугольников (включая границу)."""
    pts = set()
    for (x0, x1, y0, y1) in rects:
        for x in range(int(x0), int(x1) + 1):
            for y in range(int(y0), int(y1) + 1):
                pts.add((x, y))
    return pts


def inter(a, b, boundary=True):
    """Точки внутри пересечения двух фигур."""
    pa = area_inside(a, boundary=boundary) if boundary else area_inside(a)
    pb = area_inside(b, boundary=boundary) if boundary else area_inside(b)
    out = pa & pb
    if boundary:
        out |= line_points(a) & pb
        out |= line_points(b) & pa
        out |= line_points(a) & line_points(b)
    return out


def union(a, b):
    """Точки внутри объединения двух фигур (включая линии)."""
    pa = area_inside(a, boundary=True)
    pb = area_inside(b, boundary=True)
    return pa | pb | line_points(a) | line_points(b)


def count_rect_overlap(rects):
    """Число целых точек в пересечении прямоугольников (включая границу)."""
    x0 = max(r[0] for r in rects)
    x1 = min(r[1] for r in rects)
    y0 = max(r[2] for r in rects)
    y1 = min(r[3] for r in rects)
    if x0 > x1 or y0 > y1:
        return 0
    return (x1 - x0 + 1) * (y1 - y0 + 1)


def rect_bounds(pts):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return (min(xs), max(xs), min(ys), max(ys))


def rect_perimeter(b):
    return 2 * ((b[1] - b[0]) + (b[3] - b[2]))


def rect_area(r):
    return (r[1] - r[0]) * (r[3] - r[2])


def overlap_rect(a, b):
    x0, x1 = max(a[0], b[0]), min(a[1], b[1])
    y0, y1 = max(a[2], b[2]), min(a[3], b[3])
    return (x0, x1, y0, y1)


# ---------------------------------------------------------------- задачи

RES = {}


def checker(name):
    def deco(fn):
        RES[name] = fn
        return fn
    return deco


@checker('1.2')
def _():
    return len(area_inside(path(rep(7, [('f', 10), ('r', 120)]))[0]))


@checker('1.5')
def _():
    return len(area_inside(path(rep(12, [('f', 6), ('r', 120)]))[0]))


@checker('1.6')
def _():
    return len(area_inside(path(rep(15, [('f', 15), ('r', 120)]))[0]))


@checker('1.7')
def _():
    segs = path(rep(16, [('l', 36), ('f', 4), ('l', 36)]))[0]
    return len(area_inside(segs) | line_points(segs))


@checker('1.8')
def _():
    segs = path([('r', 45)] + rep(7, [('f', 5), ('r', 45), ('f', 10), ('r', 135)]))[0]
    return len(area_inside(segs))


@checker('1.9')
def _():
    return len(area_inside(path(rep(8, [('f', 12), ('r', 90)]))[0]))


@checker('1.11')
def _():
    n = 6868
    return (n - 1) ** 2


@checker('1.12')
def _():
    segs = path(rep(11, [('f', 4), ('r', 60)]))[0]
    return sum(1 for p in area_inside(segs) if p[0] > 0 and p[1] > 0)


@checker('3.1')
def _():
    prog = ([('f', 9), ('r', 90)] + rep(2, [('f', 3), ('r', 90), ('f', 3), ('r', 270)])
            + rep(2, [('f', 3), ('r', 90)]) + [('f', 9)])
    return len(area_inside(path(prog)[0]))


@checker('3.3')
def _():
    prog = rep(14, [('f', 3), ('r', 90), ('f', 3), ('r', 90), ('f', 3), ('r', 90), ('f', 3), ('r', 90), ('l', 180)])
    return len(area_inside(path(prog)[0]))


@checker('3.5')
def _():
    prog = rep(7, [('r', 90), ('f', 4), ('l', 90), ('f', 4), ('l', 90), ('f', 4)])
    return len(area_inside(path(prog)[0]))


@checker('3.6')
def _():
    a = path(rep(2, [('f', 10), ('r', 90), ('f', 20), ('r', 90)]))[0]
    b = path([('up', 0), ('f', 3), ('r', 90), ('f', 5), ('l', 90), ('down', 0)]
             + rep(2, [('f', 70), ('r', 90), ('f', 80), ('r', 90)]))[0]
    return len(inter(a, b))


@checker('3.7')
def _():
    a = path(rep(2, [('f', 9), ('r', 90), ('f', 15), ('r', 90)]))[0]
    b = path([('up', 0), ('f', 12), ('r', 90), ('down', 0)]
             + rep(2, [('f', 6), ('r', 90), ('f', 12), ('r', 90)]))[0]
    return len(inter(a, b))


@checker('3.8')
def _():
    a = path(rep(3, [('f', 10), ('r', 120)]))[0]
    b = path([('up', 0), ('f', 10), ('r', 90), ('f', 3), ('down', 0)]
             + rep(4, [('f', 10), ('r', 90)]))[0]
    return len(inter(a, b, boundary=False))


@checker('3.9')
def _():
    a = path(rep(2, [('f', 8), ('r', 90), ('f', 18), ('r', 90)]))[0]
    b = path([('up', 0), ('f', 4), ('r', 90), ('f', 10), ('l', 90), ('down', 0)]
             + rep(2, [('f', 17), ('r', 90), ('f', 7), ('r', 90)]))[0]
    return len(union(a, b))


@checker('3.10')
def _():
    a = path(rep(2, [('f', 10), ('r', 90), ('f', 18), ('r', 90)]))[0]
    b = path([('up', 0), ('f', 5), ('r', 90), ('f', 7), ('l', 90), ('down', 0)]
             + rep(2, [('f', 10), ('r', 90), ('f', 7), ('r', 90)]))[0]
    return len(union(a, b))


@checker('3.11')
def _():
    a = path(rep(2, [('f', 7), ('r', 90), ('f', 18), ('r', 90)]))[0]
    b = path([('up', 0), ('b', -2), ('r', 90), ('f', 9), ('l', 90), ('down', 0)]
             + rep(2, [('f', 8), ('r', 90), ('f', 5), ('r', 90)]))[0]
    return len(inter(a, b))


@checker('3.12')
def _():
    a = path(rep(2, [('f', 8), ('r', 90), ('f', 18), ('r', 90)]))[0]
    b = path([('up', 0), ('f', -4), ('r', 90), ('f', 9), ('l', 90), ('down', 0)]
             + rep(2, [('f', 17), ('r', 90), ('f', 7), ('r', 90)]))[0]
    return len(inter(a, b))


@checker('3.13')
def _():
    prog = ([('r', 90)] + rep(3, [('r', 45), ('f', 10), ('r', 45)]) + [('r', 315), ('f', 10)]
            + rep(2, [('r', 90), ('f', 10)]))
    return len(area_inside(path(prog)[0]))


@checker('3.15')
def _():
    rects = []
    x = y = 0.0
    a = 0.0
    for k in range(3):
        # квадрат 7x7 от текущей точки
        _, (x, y, a, _) = path(rep(2, [('f', 7), ('r', 90), ('f', 7), ('r', 90)]), x, y, a)
        rects.append((x, x + 7, y - 7, y))
        _, (x, y, a, _) = path([('up', 0), ('f', 6), ('r', 90), ('f', 6), ('l', 90)], x, y, a)
    return perimeter_rects(rects)


@checker('4.1')
def _():
    a = path(rep(3, [('f', 7), ('r', 90), ('f', 12), ('r', 90)]))[0]
    b = path([('up', 0), ('f', 4), ('r', 90), ('f', 6), ('l', 90), ('down', 0)]
             + rep(4, [('f', 83), ('r', 90), ('f', 77), ('r', 90)]))[0]
    return len(union(a, b))


@checker('4.4')
def _():
    a = path(rep(9, [('f', 22), ('r', 90), ('f', 6), ('r', 90)]))[0]
    b = path([('up', 0), ('f', 1), ('r', 90), ('f', 5), ('l', 90), ('down', 0)]
             + rep(9, [('f', 53), ('r', 90), ('f', 75), ('r', 90)]))[0]
    return rect_perimeter(rect_bounds(inter(a, b)))


def rect_overlap(a, b):
    return (max(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), min(a[3], b[3]))


@checker('4.6')
def _():
    a = path(rep(2, [('f', 23), ('l', 90), ('b', 27), ('l', 90)]))[0]
    b = path([('up', 0), ('b', 5), ('r', 90), ('f', 11), ('l', 90), ('down', 0)]
             + rep(2, [('f', 26), ('r', 90), ('f', 32), ('r', 90)]))[0]
    return len(union(a, b))


@checker('4.8')
def _():
    a = path(rep(10, [('f', 22), ('r', 90), ('f', 16), ('r', 90)]))[0]
    b = path([('up', 0), ('f', 1), ('r', 90), ('f', 1), ('l', 90), ('down', 0)]
             + rep(10, [('f', 72), ('r', 90), ('f', 79), ('r', 90)]))[0]
    return rect_perimeter(rect_bounds(inter(a, b)))


@checker('4.9')
def _():
    a = path(rep(4, [('f', 19), ('r', 90), ('f', 30), ('r', 90)]))[0]
    b = path([('up', 0), ('f', 2), ('r', 90), ('f', 8), ('l', 90), ('down', 0)]
             + rep(4, [('f', 93), ('r', 90), ('f', 97), ('r', 90)]))[0]
    return len(inter(a, b))


@checker('4.11')
def _():
    a = path(rep(3, [('f', 39), ('r', 90), ('f', 48), ('r', 90)]))[0]
    b = path([('up', 0), ('f', 27), ('r', 90), ('f', 24), ('l', 90), ('down', 0)]
             + rep(3, [('f', 29), ('r', 90), ('b', 18), ('r', 90)]))[0]
    return len(union(a, b))


@checker('4.12')
def _():
    prog = rep(10, [('f', 10), ('r', 90), ('f', 10), ('r', 270), ('f', 10), ('r', 90),
                    ('f', 10), ('r', 270), ('f', 10), ('r', 90), ('f', 10), ('r', 270),
                    ('r', 90)])
    segs = path(prog)[0]
    return polygon_area([snap(p) for p in [segs[0][0]] + [s[1] for s in segs]])


@checker('4.14')
def _():
    a = path(rep(6, [('f', 33), ('r', 90), ('f', 20), ('r', 90)]))[0]
    b = path([('up', 0), ('f', 3), ('r', 90), ('f', 9), ('l', 90), ('down', 0)]
             + rep(6, [('f', 24), ('r', 90), ('f', 25), ('r', 90)]))[0]
    return len(inter(a, b, boundary=False))


@checker('4.15')
def _():
    bigp = ([('r', 45)] + rep(10, [('r', 45), ('f', 203), ('r', 45)]))
    sq = ([('up', 0), ('b', 40), ('r', 45), ('down', 0)] + rep(5, [('f', 20), ('l', 90)]))
    s1 = path(bigp)[0]
    s2 = path(bigp + sq)[0]
    big = area_inside(s1)
    allp = area_inside(s2) | line_points(s2)
    # точки, которые на линиях — не считаем
    return len(big - line_points(s2))


@checker('8.1')
def _():
    poly = [(0, 0), (3, 6), (10, 4)]
    return len(poly_inside(poly))


@checker('8.3')
def _():
    poly = [(0, 0), (4, 4), (-5, 5)]
    return len(poly_inside(poly))


def traj_points(reps, moves, start=(0, 0)):
    pts = {start}
    x, y = start
    for _ in range(reps):
        for dx, dy in moves:
            g = math.gcd(abs(dx), abs(dy)) or 1
            for k in range(g + 1):
                pts.add((x + dx * k // g, y + dy * k // g))
            x += dx
            y += dy
    return pts


@checker('8.4')
def _():
    return len(traj_points(7, [(6, -9), (-6, 2), (12, 3)]))


@checker('8.6')
def _():
    return len(traj_points(15, [(10, 10), (3, -6), (-9, 3)]))


@checker('8.7')
def _():
    moves = [(10, 10), (3, -6), (-9, 3)]
    verts = [(0, 0)]
    x = y = 0
    for _ in range(15):
        for dx, dy in moves:
            x += dx
            y += dy
            verts.append((x, y))
    seen = set()
    order = []
    for i in range(len(verts) - 2):
        t = tuple(dict.fromkeys([verts[i], verts[i + 1], verts[i + 2]]))
        if len(t) < 3:
            continue
        k = frozenset(t)
        if k not in seen:
            seen.add(k)
            order.append(t)
    onl = set()
    for t in order:
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            g = math.gcd(abs(b[0] - a[0]), abs(b[1] - a[1])) or 1
            for k in range(g + 1):
                onl.add((a[0] + (b[0] - a[0]) * k // g, a[1] + (b[1] - a[1]) * k // g))
    pts = set()
    for px in range(-10, 50):
        for py in range(-10, 60):
            if (px, py) in onl:
                continue
            if any((px, py) in poly_inside(list(t), ((px - 1, px + 1), (py - 1, py + 1)))
                   for t in order):
                pts.add((px, py))
    return len(pts)


@checker('8.8')
def _():
    return len(traj_points(10, [(200, 100), (-50, -150), (-150, 50)]))


@checker('8.10')
def _():
    return len(traj_points(20, [(32, 10), (-6, -15), (-26, 5)]))


def repeats_bound(first_shift, body_shift, tail_shift, largest):
    """ПОВТОРИ n РАЗ, при котором Чертёжник возвращается в начало.

    first_shift + n * (var + body_shift) + tail_shift = 0, var — любое целое.
    """
    need = tuple(-(first_shift[i] + tail_shift[i]) for i in range(2))
    res = []
    for n in range(1, 500):
        if need[0] % n or need[1] % n:
            continue
        res.append(n)
    return max(res) if largest else min(res)


@checker('8.11')
def _():
    return repeats_bound((-2, 1), (5, -7), (-34, -28), True)


@checker('8.13')
def _():
    return repeats_bound((2, -2), (-2, 2), (-26, -16), True)


@checker('8.14')
def _():
    return repeats_bound((2, -2), (-2, 2), (-26, -16), False)


def main():
    for k in sorted(RES, key=lambda s: (int(s.split('.')[0]), int(s.split('.')[1]))):
        print('%-6s %s' % (k, RES[k]()))


if __name__ == '__main__':
    main()