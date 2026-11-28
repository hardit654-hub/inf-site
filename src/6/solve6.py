"""Движок Черепахи раздела № 6.

Путь строится по программе из условия. Поворот по часовой стрелке — 'r'.
Начало: (0, 0), голова вдоль +y, хвост опущен.

Запуск: python3 src/6/solve6.py
"""
import math

# --------------------------------------------------------------- построение


def path(prog, x=0.0, y=0.0, a=0.0, down=True):
    """Программа -> (отрезки, состояние).

    prog — список кортежей: ('f'|'b', n), ('r'|'l', градусы), ('up', 0),
    ('down', 0), ('goto', (dx, dy)) — сдвиг без рисования,
    ('dot', 0) — точка.
    Возвращает (список ((x1,y1),(x2,y2)), (x, y, a, down, dots)).
    """
    segs = []
    dots = []
    cur = None
    for cmd, v in prog:
        if cmd == 'up':
            down, cur = False, None
        elif cmd == 'down':
            down, cur = True, None
        elif cmd == 'dot':
            dots.append((x, y))
        elif cmd == 'goto':
            dx, dy = v
            if down:
                segs.append(((x, y), (x + dx, y + dy)))
            x, y = x + dx, y + dy
        elif cmd in ('f', 'b'):
            k = 1 if cmd == 'f' else -1
            nx = x + k * math.sin(math.radians(a)) * v
            ny = y + k * math.cos(math.radians(a)) * v
            if down:
                segs.append(((x, y), (nx, ny)))
            x, y = nx, ny
        elif cmd == 'r':
            a = (a + v) % 360
        elif cmd == 'l':
            a = (a - v) % 360
    return segs, (x, y, a, down, dots)


def rep(n, body):
    """Повтори n [body] — тело повторяется n раз подряд."""
    out = []
    for _ in range(n):
        out.extend(body)
    return out


def snap(p, nd=6):
    return (round(p[0], nd) + 0.0, round(p[1], nd) + 0.0)


def close(p, q, eps=1e-6):
    return abs(p[0] - q[0]) < eps and abs(p[1] - q[1]) < eps


def compact(segs):
    """Склеить подряд идущие отрезки, если они не меняют направление."""
    return list(segs)


# --------------------------------------------------------------- геометрия


def bbox(segs):
    xs = [p[0] for s in segs for p in s]
    ys = [p[1] for s in segs for p in s]
    return (min(xs), max(xs), min(ys), max(ys))


def _bounds(segs, pad=1):
    x0, x1, y0, y1 = bbox(segs)
    return (int(math.floor(x0)) - pad, int(math.ceil(x1)) + pad,
            int(math.floor(y0)) - pad, int(math.ceil(y1)) + pad)


def dist_point_seg(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    if L == 0:
        return math.hypot(px - ax, py - ay)
    t = ((px - ax) * dx + (py - ay) * dy) / L
    t = max(0.0, min(1.0, t))
    return math.hypot(ax + t * dx - px, ay + t * dy - py)


def on_line(px, py, segs, eps=1e-6):
    """Лежит ли целая точка на линии (отрезки или отдельные точки)."""
    for (ax, ay), (bx, by) in segs:
        if dist_point_seg(px, py, ax, ay, bx, by) < eps:
            return True
    return False


def crossings_inside(px, py, segs, dy=0.31427):
    """Нечётное число пересечений луча вправо — точка внутри.

    Луч пускается со сдвигом dy, чтобы не попадать в вершины. Отрезки
    дедуплицируются: черепаха проходит по одной и той же линии несколько
    раз, и без этого пересечения гасятся парами.
    """
    yy = py + dy
    seen = set()
    c = 0
    for (ax, ay), (bx, by) in segs:
        a = (round(ax, 9), round(ay, 9))
        b = (round(bx, 9), round(by, 9))
        k = (a, b) if a <= b else (b, a)
        if k in seen:
            continue
        seen.add(k)
        if (ay > yy) != (by > yy):
            t = (yy - ay) / (by - ay)
            if ax + t * (bx - ax) > px:
                c += 1
    return c % 2 == 1


def inside_points(segs, boundary=False, box=None):
    """Множество целых точек внутри области, ограниченной линией."""
    x0, x1, y0, y1 = box or _bounds(segs)
    out = set()
    for px in range(x0, x1 + 1):
        for py in range(y0, y1 + 1):
            if not crossings_inside(px, py, segs):
                continue
            if boundary or not on_line(px, py, segs):
                out.add((px, py))
    return out


def line_points(segs, box=None):
    """Целые точки, лежащие на линии."""
    x0, x1, y0, y1 = box or _bounds(segs)
    return {(px, py) for px in range(x0, x1 + 1) for py in range(y0, y1 + 1)
            if on_line(px, py, segs)}


def dot_points(segs, dots, box=None):
    d = {(int(round(x)), int(round(y))) for x, y in dots
         if abs(x - round(x)) < 1e-6 and abs(y - round(y)) < 1e-6}
    return d


def rect_perimeter(b):
    return 2 * ((b[1] - b[0]) + (b[3] - b[2]))


def polygon_area(pts):
    s = 0.0
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2


def polygon_perimeter(pts):
    return sum(math.hypot(pts[(i + 1) % n][0] - pts[i][0],
                          pts[(i + 1) % n][1] - pts[i][1])
               for i, n in [(i, len(pts)) for i in range(len(pts))])


def cell_perimeter(cells):
    """Длина границы объединения единичных клеток."""
    p = 0
    for (x, y) in cells:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + dx, y + dy) not in cells:
                p += 1
    return p


# --------------------------------------------------------------- Чертёжник


def moves_points(reps, moves, start=(0, 0)):
    """Все целые точки, через которые проходит Чертёжник."""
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