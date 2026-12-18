"""
Svesvrstani — pomoćne funkcije za kod preveden iz JavaScripta (lejauti, grbovi).
JS ponašanje: String(), +, %, slučajni brojevi, nizovi, objekti.
"""
import math
import copy
import random as _pyrandom
from xml.etree import ElementTree as ET

import svgwrite.base

# =====================================================================
# SLUČAJNOST I JS POMOĆNE FUNKCIJE
# =====================================================================
_RNG = {'shape': _pyrandom.random, 'color': _pyrandom.random}


def random():
    return _RNG['shape']()


def crandom():
    return _RNG['color']()


def uniform(a, b):
    return a + (b - a) * random()


def randint(a, b):
    return a + math.floor(random() * (b - a + 1))


def randrange(a, b, step=1):
    return a + step * math.floor(random() * math.ceil((b - a) / step))


def choice(arr):
    return arr[math.floor(random() * len(arr))]


def weighted(items, rng=None):
    rng = rng or random
    total = sum(_get(x, 'weight') for x in items)
    r = rng() * total
    for x in items:
        r -= _get(x, 'weight')
        if r <= 0:
            return x
    return items[-1]


def _jsround(v):
    return math.floor(v + 0.5)


def _s(v):
    """JS String(v)"""
    if v is None:
        return 'null'
    if v is True:
        return 'true'
    if v is False:
        return 'false'
    if isinstance(v, float):
        if v != v:
            return 'NaN'
        if v in (math.inf, -math.inf):
            return 'Infinity' if v > 0 else '-Infinity'
        if float(v).is_integer() and abs(v) < 1e21:
            return str(int(v))
        r = repr(v)
        if 'e' in r:
            m, e = r.split('e')
            e = int(e)
            r = f"{m}e{'+' if e > 0 else '-'}{abs(e)}"
        return r
    if isinstance(v, list):
        return ','.join(_s(x) for x in v)
    return str(v)


def f2(v):
    return _s(_jsround(v * 100) / 100)


def _add(a, b):
    if isinstance(a, str) or isinstance(b, str) or isinstance(a, list) or isinstance(b, list):
        return _s(a) + _s(b)
    return a + b


def _mod(a, b):
    r = math.fmod(a, b)
    if isinstance(a, int) and isinstance(b, int):
        r = int(r)
    return r


def _truthy(v):
    if isinstance(v, (list, dict)):
        return True
    if isinstance(v, float) and v != v:
        return False
    return bool(v)


def _num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return math.nan


def _tostring(v, radix=10):
    if radix == 10:
        return _s(v)
    v = int(v)
    digits = '0123456789abcdefghijklmnopqrstuvwxyz'
    if v == 0:
        return '0'
    out, neg = '', v < 0
    v = abs(v)
    while v:
        out = digits[v % radix] + out
        v //= radix
    return ('-' if neg else '') + out


class JSObj(dict):
    """JS objekat: polja se čitaju i kao atributi i kao ključevi."""
    def __getattr__(self, k):
        try:
            return self[k]
        except KeyError:
            return None

    def __setattr__(self, k, v):
        self[k] = v


def _get(o, k):
    if isinstance(o, dict):
        return o.get(k)
    return getattr(o, k)


def _ix(o, k):
    if isinstance(o, (list, str)):
        if isinstance(k, float):
            if not float(k).is_integer():
                return None
            k = int(k)
        if isinstance(k, int):
            return o[k] if 0 <= k < len(o) else None
        if k == 'length':
            return len(o)
        return None
    if isinstance(o, dict):
        if isinstance(k, float) and float(k).is_integer():
            k = int(k)
        if k in o:
            return o[k]
        return o.get(str(k)) if not isinstance(k, str) else None
    return getattr(o, k)


def _setix(o, k, v):
    if not isinstance(o, (list, dict)):
        setattr(o, k, v)
        return v
    if isinstance(o, list):
        k = int(k)
        while len(o) <= k:
            o.append(None)
        o[k] = v
    elif isinstance(o, dict):
        o[k] = v
    else:
        setattr(o, k, v)
    return v


def _len(o):
    return len(o)


def _push(arr, *xs):
    arr.extend(xs)
    return len(arr)


def _callf(fn, args):
    """Poziv povratne funkcije sa onoliko argumenata koliko prima (kao u JS-u)."""
    try:
        n = fn.__code__.co_argcount
    except AttributeError:
        return fn(*args)
    return fn(*args[:n])


def _map(arr, fn):
    return [_callf(fn, (x, i, arr)) for i, x in enumerate(list(arr))]


def _foreach(arr, fn):
    for i, x in enumerate(list(arr)):
        _callf(fn, (x, i, arr))


def _filter(arr, fn):
    return [x for i, x in enumerate(list(arr)) if _truthy(_callf(fn, (x, i, arr)))]


def _find(arr, fn):
    for i, x in enumerate(arr):
        if _truthy(_callf(fn, (x, i, arr))):
            return x
    return None


def _some(arr, fn):
    return any(_truthy(_callf(fn, (x, i, arr))) for i, x in enumerate(arr))


def _every(arr, fn):
    return all(_truthy(_callf(fn, (x, i, arr))) for i, x in enumerate(arr))


def _reduce(arr, fn, *init):
    items = list(arr)
    if init:
        acc, start = init[0], 0
    else:
        acc, start = items[0], 1
    for i in range(start, len(items)):
        acc = _callf(fn, (acc, items[i], i, arr))
    return acc


def _join(arr, sep=','):
    return sep.join('' if x is None else _s(x) for x in arr)


def _slice(arr, a=None, b=None):
    n = len(arr)
    a = 0 if a is None else int(a)
    b = n if b is None else int(b)
    if a < 0:
        a += n
    if b < 0:
        b += n
    return arr[max(0, a):max(0, b)]


def _reverse(arr):
    arr.reverse()
    return arr


def _includes(arr, x):
    return x in arr


def _indexOf(arr, x):
    try:
        return arr.index(x)
    except ValueError:
        return -1


def _splice(arr, start, count=None, *items):
    start = int(start)
    if start < 0:
        start += len(arr)
    count = len(arr) - start if count is None else int(count)
    removed = arr[start:start + count]
    arr[start:start + count] = list(items)
    return removed


def _unshift(arr, *xs):
    arr[0:0] = list(xs)
    return len(arr)


def _shift(arr):
    return arr.pop(0) if arr else None


def _pop(arr):
    return arr.pop() if arr else None


def _concat(arr, *others):
    out = list(arr)
    for o in others:
        if isinstance(o, list):
            out.extend(o)
        else:
            out.append(o)
    return out


def _fill(arr, v, a=0, b=None):
    b = len(arr) if b is None else b
    for i in range(int(a), int(b)):
        arr[i] = v
    return arr


def _entries(o):
    return [[k, v] for k, v in o.items()]


def _values(o):
    return list(o.values())


def _charAt(s, i=0):
    i = int(i)
    return s[i] if 0 <= i < len(s) else ''


def _upper(s):
    return s.upper()


def _lower(s):
    return s.lower()


def _sort(arr, fn=None):
    import functools
    if fn is None:
        arr.sort(key=_s)
    else:
        arr.sort(key=functools.cmp_to_key(lambda a, b: (lambda r: -1 if r < 0 else (1 if r > 0 else 0))(_callf(fn, (a, b)))))
    return arr


def _valueOf(x):
    return x


def _startsWith(s, p):
    return s.startswith(p)


def _endsWith(s, p):
    return s.endswith(p)


def _trim(s):
    return s.strip()


def _toFixed(v, n=0):
    return f'{v:.{int(n)}f}'


def _setadd(s, x):
    if x not in s:
        s.append(x)
    return s


def _keys(o):
    if isinstance(o, list):
        return list(range(len(o)))
    return list(o.keys())


def _rereplace(s, pattern, flags, repl):
    import re as _re
    fl = _re.I if 'i' in flags else 0
    pat = pattern.replace('\\d', '[0-9]')
    count = 0 if 'g' in flags else 1
    if callable(repl):
        return _re.sub(pat, lambda m: _s(_callf(repl, (m.group(0),) + m.groups())), s, count=count, flags=fl)
    repl = _re.sub(r'\$(\d)', r'\\g<\1>', repl.replace('\\', '\\\\'))   # JS $1 → Python \g<1>
    return _re.sub(pat, repl, s, count=count, flags=fl)


def _array(n=0):
    return [None] * int(n)


def _array_from(src, fn=None):
    n = src['length'] if isinstance(src, dict) else len(src)
    items = [None] * int(n) if isinstance(src, dict) else list(src)
    if fn is None:
        return items
    return [_callf(fn, (x, i)) for i, x in enumerate(items)]


def _unique(arr):
    out = []
    for x in arr:
        if x not in out:
            out.append(x)
    return out


def _unpack(v, n):
    v = list(v) + [None] * n
    return v[:n]


def _deepcopy(v):
    return copy.deepcopy(v)


def _assign(target, *srcs):
    for s in srcs:
        if s:
            target.update(s)
    return target


def _replace(s, a, b):
    return s.replace(a, b, 1)


def _split(s, sep):
    return list(s) if sep == '' else s.split(sep)


def _substr(s, a, n=None):
    return s[int(a):] if n is None else s[int(a):int(a) + int(n)]


def _padStart(s, n, ch=' '):
    return s.rjust(int(n), ch)


def _parseInt(s, radix=10):
    return int(s, radix)


def _jsmax(*a):
    return max(a) if a else -math.inf


def _jsmin(*a):
    return min(a) if a else math.inf


def hexToRgb(h):
    if not str(h).startswith('#') or len(str(h)) not in (4, 7):
        return _hexish(h)
    h = h.replace('#', '')
    if len(h) == 3:
        h = ''.join(c + c for c in h)
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def rgbToHex(r, g, b):
    return '#' + ''.join(_padStart(_tostring(max(0, min(255, _jsround(v))), 16), 2, '0') for v in (r, g, b))


def mix(c1, c2, t):
    a, b = _hexish(c1), _hexish(c2)
    return rgbToHex(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


_NAMED = {'red': '#ff0000', 'white': '#ffffff', 'black': '#000000', 'blue': '#0000ff', 'green': '#008000', 'yellow': '#ffff00', 'orange': '#ffa500',
          'purple': '#800080', 'gray': '#808080', 'grey': '#808080', 'pink': '#ffc0cb', 'brown': '#a52a2a', 'cyan': '#00ffff', 'magenta': '#ff00ff'}


def _hexish(c):
    """Boja iz Python generatora može biti i ime (npr. "red") ili kratki hex."""
    c = str(c).strip().lower()
    if not c.startswith('#') or len(c) not in (4, 7):
        try:
            from colour import Color
            c = Color(c).get_hex_l()
        except Exception:  # noqa: BLE001
            c = _NAMED.get(c, '#808080')
    c = c.replace('#', '')
    if len(c) == 3:
        c = ''.join(x + x for x in c)
    return [int(c[i:i + 2], 16) for i in (0, 2, 4)]


# =====================================================================
# SVG PRIMITIVI (isti tekst kao u JS-u)
# =====================================================================
# ---------- krajevi debelih linija (isto kao u engine.js) ----------
# Linija koja treba da dođe do ivice produžava se van zastave (ili van isečenog panela) dok joj kraj ne bude sakriven.
EDGE = {'x0': 0, 'y0': 0, 'x1': 150, 'y1': 100}


def extendEnd(px, py, qx, qy, sw):
    dx, dy = qx - px, qy - py
    L = math.sqrt(dx * dx + dy * dy)
    if not (sw is not None and sw == sw and sw > 0) or L < 1e-9:
        return [qx, qy]
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    if abs(ux) < 1e-6 or abs(uy) < 1e-6:
        return [qx, qy]
    E = EDGE
    if min(qx - E['x0'], E['x1'] - qx, qy - E['y0'], E['y1'] - qy) >= sw * 1.5:
        return [qx, qy]

    def visible(x, y):
        for t in range(-4, 5):
            cx, cy = x + nx * sw / 2 * t / 4, y + ny * sw / 2 * t / 4
            if E['x0'] + 0.01 < cx < E['x1'] - 0.01 and E['y0'] + 0.01 < cy < E['y1'] - 0.01:
                return True
        return False
    if not visible(qx, qy):
        return [qx, qy]
    k = 0
    while visible(qx, qy) and k < 80:
        qx += ux * sw * 0.25
        qy += uy * sw * 0.25
        k += 1
    return [qx + ux * sw * 0.25, qy + uy * sw * 0.25]


_POLY = None


def extendPolyline(d, sw):
    import re as _re
    if not _re.match(r'^M\s*-?[\d.]+,-?[\d.]+(\s*L\s*-?[\d.]+,-?[\d.]+)+\s*$', d):
        return d
    pts = [[float(v) for v in p.split(',')] for p in _re.findall(r'-?[\d.]+,-?[\d.]+', d)]
    n = len(pts)
    a = extendEnd(pts[1][0], pts[1][1], pts[0][0], pts[0][1], sw)
    b = extendEnd(pts[n - 2][0], pts[n - 2][1], pts[n - 1][0], pts[n - 1][1], sw)
    if a[0] == pts[0][0] and a[1] == pts[0][1] and b[0] == pts[n - 1][0] and b[1] == pts[n - 1][1]:
        return d
    pts[0], pts[n - 1] = a, b
    return 'M' + ' L'.join(f2(p[0]) + ',' + f2(p[1]) for p in pts)


def _attrOf(t, a):
    import re as _re
    m = _re.search(r'\s' + a + r'="([^"]*)"', t)
    return m.group(1) if m else None


def _jsfloat(v):
    import re as _re
    m = _re.match(r'\s*[-+]?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?', v or '')
    return float(m.group(0)) if m else math.nan


def reextendClip(inner, d):
    import re as _re
    nums = [[float(v) for v in p.split(',')] for p in _re.findall(r'-?[\d.]+,-?[\d.]+', d)]
    if len(nums) < 3:
        return inner
    xs, ys = [p[0] for p in nums], [p[1] for p in nums]
    saved = dict(EDGE)
    EDGE.update({'x0': min(xs), 'y0': min(ys), 'x1': max(xs), 'y1': max(ys)})

    def fix_line(m):
        t = m.group(0)
        sw = _jsfloat(_attrOf(t, 'stroke-width'))
        x1, y1, x2, y2 = (float(_attrOf(t, k)) for k in ('x1', 'y1', 'x2', 'y2'))
        ax, ay = extendEnd(x2, y2, x1, y1, sw)
        bx, by = extendEnd(x1, y1, x2, y2, sw)
        if ax == x1 and ay == y1 and bx == x2 and by == y2:
            return t
        t = _re.sub(r'\sx1="[^"]*"', f' x1="{f2(ax)}"', t, count=1)
        t = _re.sub(r'\sy1="[^"]*"', f' y1="{f2(ay)}"', t, count=1)
        t = _re.sub(r'\sx2="[^"]*"', f' x2="{f2(bx)}"', t, count=1)
        return _re.sub(r'\sy2="[^"]*"', f' y2="{f2(by)}"', t, count=1)

    def fix_path(m):
        t = m.group(0)
        if _re.search(r'linecap="(round|square)"', t):
            return t
        dd, sw = _attrOf(t, 'd'), _jsfloat(_attrOf(t, 'stroke-width'))
        if not dd or not (sw == sw and sw > 0):
            return t
        nd = extendPolyline(dd, sw)
        return t if nd == dd else _re.sub(r'\sd="[^"]*"', lambda _m: f' d="{nd}"', t, count=1)
    out = [_re.sub(r'<path\b[^>]*fill="none"[^>]*>', fix_path, _re.sub(r'<line\b[^>]*>', fix_line, el)) for el in inner]
    EDGE.clear()
    EDGE.update(saved)
    return out


class _S:
    @staticmethod
    def rect(x, y, w, h, fill, extra=''):
        return f'<rect x="{f2(x)}" y="{f2(y)}" width="{f2(w)}" height="{f2(h)}" fill="{fill}" stroke="none"{extra}/>'

    @staticmethod
    def path(d, fill, extra=''):
        return f'<path d="{d}" fill="{fill}" stroke="none"{extra}/>'

    @staticmethod
    def circle(cx, cy, r, fill, extra=''):
        return f'<circle cx="{f2(cx)}" cy="{f2(cy)}" r="{f2(r)}" fill="{fill}" stroke="none"{extra}/>'

    @staticmethod
    def line(x1, y1, x2, y2, stroke, sw, extra=''):
        ax, ay = extendEnd(x2, y2, x1, y1, sw)
        bx, by = extendEnd(x1, y1, x2, y2, sw)
        return f'<line x1="{f2(ax)}" y1="{f2(ay)}" x2="{f2(bx)}" y2="{f2(by)}" stroke="{stroke}" stroke-width="{f2(sw)}" fill="none"{extra}/>'

    @staticmethod
    def stroke(d, stroke, sw, extra=''):
        import re as _re
        dd = d if _re.search(r'linecap="(round|square)"', extra or '') else extendPolyline(d, sw)
        return f'<path d="{dd}" stroke="{stroke}" stroke-width="{f2(sw)}" fill="none"{extra}/>'

    @staticmethod
    def poly(pts, fill, extra=''):
        return '<path d="M' + ' L'.join(f2(p[0]) + ',' + f2(p[1]) for p in pts) + f' z" fill="{fill}" stroke="none"{extra}/>'


S = _S()


class _Raw(svgwrite.base.BaseElement):
    """SVG tekst iz JS prevoda, ubačen u svgwrite crtež."""
    elementname = 'g'

    def __init__(self, markup, **extra):
        super().__init__(**extra)
        self.markup = markup

    def get_xml(self):
        root = ET.fromstring('<g>' + self.markup + '</g>')
        kids = list(root)
        if len(kids) == 1 and not (root.text or '').strip():
            return kids[0]
        return root


