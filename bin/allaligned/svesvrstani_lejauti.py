"""
Svesvrstani — novi lejauti (prevedeni iz JS prototipa).

Modul pri importu dodaje nove metode klasi FlagLayout, kao i decembarski modul.
Postojeće metode se ne menjaju. Uključuje se jednim redom u flag_generator.py:

    import bin.allaligned.svesvrstani_lejauti  # noqa: F401

Kod lejauta je preveden automatski iz layouts*.js (alat: alati/port/transpile.py),
pa ga ne treba menjati ručno: izmena se pravi u JS prototipu i ponovo prevede.
Ispod je mali sloj koji JS pozive (f.add, f.color, fsc.center...) vezuje za
klase FlagLayout, Flag i SymbolEngine.
"""
import math
import random as _pyrandom

from bin.allaligned.flag_layout import FlagLayout
from bin.allaligned import svesvrstani_js as _js

globals().update({k: v for k, v in vars(_js).items() if not k.startswith('__')})   # JS pomoćne funkcije (_s, _add, random...)

# =====================================================================
# ZASTAVA "f" IZ JS-a, NAD FlagLayout-om
# =====================================================================
class JSFlag:
    def __init__(self, layout):
        object.__setattr__(self, '_lay', layout)
        object.__setattr__(self, 'symbols', [])
        object.__setattr__(self, 'els', _ElsProxy(self))
        object.__setattr__(self, 'defs', _DefsProxy(self))
        object.__setattr__(self, 'uid', 'f' + _tostring(math.floor(_pyrandom.random() * 1e9), 36))
        object.__setattr__(self, '_clipD', None)
        object.__setattr__(self, '_touched', False)

    # mere
    @property
    def w(self):
        return self._lay.w

    @property
    def h(self):
        return self._lay.h

    @property
    def originH(self):
        lay = self._lay
        return lay.genflag_origin.h * lay.fsc.scale_baseline

    @property
    def complexity(self):
        return self._lay.complexity

    @property
    def complexFactor(self):
        return self._lay.complex_factor

    @property
    def layer2(self):
        return self._lay.layer2['name'] if isinstance(self._lay.layer2, dict) else 'none'

    @property
    def symbolChance(self):
        return self._lay.flag.symbol_chance

    @symbolChance.setter
    def symbolChance(self, v):
        self._lay.flag.symbol_chance = v

    @property
    def usedColors(self):
        return [c['value'] if isinstance(c, dict) else c for c in self._lay.flag.used_colors]

    @property
    def alternating(self):
        return self._lay.flag.alternating

    # oblik zastave
    @property
    def clipD(self):
        return self._clipD

    @clipD.setter
    def clipD(self, d):
        object.__setattr__(self, '_clipD', d)
        cp = getattr(self._lay, '_sv_clip', None)
        if cp is not None:
            cp.elements = []
            cp.add(self._lay.fc.path(d=d))

    def __setattr__(self, k, v):
        object.__setattr__(self, k, v)   # poštuje i property-je (symbolChance, clipD)
        if k == 'symbols':
            object.__setattr__(self, '_touched', True)

    # crtanje
    def add(self, markup):
        self._lay.g.add(_Raw(markup))

    def color(self):
        return self._lay.choose_different_color()

    def colorFrom(self, group_name):
        fl = self._lay.flag
        g = next((x for x in self._lay.rules['colors'] if x['name'] == group_name), None)
        if g is None:
            return self.color()
        from random import choices
        v = choices(g['variations'], [x['weight'] for x in g['variations']])[0]
        fl.used_colors.append(v)
        return v['value']

    def setAlternating(self, factor=1):
        self._lay.flag.set_alternating_colors_chance(factor=factor)

    def stopAlternating(self):
        fl = self._lay.flag
        fl.choose_different_color = fl.choose_different_color_default
        fl.alternating = False


class _ElsProxy(list):
    def __init__(self, f):
        super().__init__()
        self._f = f


class _DefsProxy(list):
    def __init__(self, f):
        super().__init__()
        self._f = f

    def push(self, *xs):
        for x in xs:
            self._f._lay.fc.defs.add(_Raw(x))
        return len(self)

    def append(self, x):
        self.push(x)

    def extend(self, xs):
        self.push(*xs)


# =====================================================================
# POZICIJE SIMBOLA (makeFsc iz engine.js)
# =====================================================================
def makeFsc(f):
    def _set(x, y, sf):
        f.symbols = [JSObj(x=x, y=y, size=sf * f.originH)]

    fsc = JSObj()

    def center(sf=None):
        sf = uniform(0.4, 0.7) if sf is None else sf
        _set(f.w / 2, f.h / 2, sf)

    def center_left(sf=0.5, wf=0.382):
        _set(f.w * wf, f.h / 2, sf)

    def center_right(sf=0.5, wf=0.618):
        _set(f.w * wf, f.h / 2, sf)

    def center_up(sf=0.5, hf=0.33):
        _set(f.w / 2, f.h * hf, sf)

    def center_down(sf=0.5, hf=0.67):
        _set(f.w / 2, f.h * hf, sf)

    def canton_small(sf=0.2, dim=(0.2, 0.2)):
        _set(f.h * dim[0], f.h * dim[1], sf)

    def at(x, y, sf):
        _set(x, y, sf)

    def default_center_canton_small(sf=None, cc=0.33):
        sf = uniform(0.3, 0.8) if sf is None else sf
        if random() <= cc:
            center(sf)
        else:
            canton_small(uniform(0.2, 0.3))

    def default_center_center_left(sf=None):
        sf = uniform(0.3, 0.8) if sf is None else sf
        if random() <= 0.8:
            center(sf)
        else:
            center_left(sf, uniform(0.25, 0.45))

    def default_canton_small_variations(sf=None, cd=0.3):
        sf = uniform(0.3, 0.4) if sf is None else sf
        t, d = random(), cd * f.h
        if t < 0.25:
            _set(d, d, sf)
        elif t < 0.5:
            _set(f.w - d, f.h - d, sf)
        elif t < 0.75:
            _set(d, f.h - d, sf)
        else:
            _set(f.w - d, d, sf)

    def default_multiemblem():
        t = random()
        if t < 0.4:
            sf, xs, diff = uniform(0.4, 0.5), [0.3, 0.7], True
        elif t < 0.6:
            sf, xs, diff = uniform(0.25, 0.3), [0.25, 0.5, 0.75], True
        elif t < 0.8:
            sf, xs, diff = uniform(0.25, 0.3), [0.25, 0.5, 0.75], False
        else:
            sf, xs, diff = 0.2, [0.2, 0.4, 0.6, 0.8], False
        f.symbols = [JSObj(x=x * f.w, y=f.h / 2, size=sf * f.originH, g=(i if diff else 0)) for i, x in enumerate(xs)]
        f.symbolChance = 1

    def quadriemblem(diag1=0.5, diag2=0.5):
        syms = []
        sf = uniform(0.2, 0.3)
        if random() > diag1:
            syms += [JSObj(x=x * f.w, y=y * f.h, size=sf * f.originH, g=0) for x, y in ((0.25, 0.25), (0.75, 0.75))]
        if random() > diag2:
            syms += [JSObj(x=x * f.w, y=y * f.h, size=sf * f.originH, g=1) for x, y in ((0.25, 0.75), (0.75, 0.25))]
        f.symbols = syms
        f.symbolChance = 1 if syms else 0

    for fn in (center, center_left, center_right, center_up, center_down, canton_small, at, default_center_canton_small,
               default_center_center_left, default_canton_small_variations, default_multiemblem, quadriemblem):
        fsc[fn.__name__] = fn
    return fsc


def groupSymbols(f, mode):
    n = len(f.symbols)
    if isinstance(mode, list):
        gs = mode
    elif mode == 'diff':
        gs = list(range(n))
    elif mode == 'pairs':
        gs = [[0, 1, 1, 0][i % 4] for i in range(n)]
    else:
        gs = [0] * n
    for i, s in enumerate(f.symbols):
        s['g'] = gs[i % len(gs)]


def putEmblem(f, fsc, opts=None):
    o = opts or {}
    qoef = o.get('qoef', 1.4)
    multichance = o.get('multichance', 0.1)
    multi = o.get('multi') or fsc.default_multiemblem
    single = o.get('single') or fsc.default_center_center_left
    if random() > multichance:
        single()
        f.symbolChance *= qoef
    else:
        multi()
        f.symbolChance = 1


# =====================================================================
# PRENOS SIMBOLA IZ JS-a U SymbolEngine
# =====================================================================
def _apply_symbols(layout, f):
    if not f._touched and not f.symbols:
        return
    syms = [s for s in f.symbols if s is not None]
    eng = layout.flag.sym_engine
    fsc = layout.fsc
    oh = layout.genflag_origin.h
    if not syms:
        layout.flag.symbol_chance = 0
        eng.symbol_vector = []
        return
    groups = {}
    for s in syms:
        groups.setdefault(s.get('g') or 0, []).append(s)
    if len(syms) == 1:
        s = syms[0]
        sd = eng.symbol_data
        sd['pos'] = (s['x'], s['y'])
        sd['size'] = s['size']
        sd['scale'] = s['size'] / oh
        return
    chance = layout.flag.symbol_chance
    eng.multisymbol_vector()
    for g, items in groups.items():
        main = None
        for s in items:
            d = fsc.symbol_data_copy()
            d['pos'] = (s['x'], s['y'])
            d['size'] = s['size']
            d['scale'] = s['size'] / oh
            if main is None:
                main = eng.create_main_symbol_for_data(d)
                main._sv_group = [((t['x'], t['y']), t['size']) for t in items]   # boja mora da se vidi na svim mestima
                main.define_colors()
                eng.add_symbol_directly(main)
            else:
                eng.add_symbol_directly(main.copy(d))
    layout.flag.symbol_chance = max(chance, 1)


# =====================================================================
# UKLJUČIVANJE U FlagLayout
# =====================================================================
L = {}
JS_BASE = {}   # JS verzije osnovnih lejauta koje novi lejauti koriste kao podlogu


def _flag_for(layout):
    f = getattr(layout, '_sv_f', None)
    if f is None:
        f = JSFlag(layout)
        layout._sv_f = f
    return f


def _make_method(name):
    def method(self):
        f = _flag_for(self)
        _js.EDGE.update({'x0': 0, 'y0': 0, 'x1': self.w, 'y1': self.h})
        L[name](f, makeFsc(f))
    method.__name__ = name
    return method





def _draw(self):
    # kao FlagLayout.draw, uz pamćenje clipPath-a (za zastave koje nisu pravougaone) i prenos simbola
    # jedinstven id: sajt prikazuje više zastava na istoj stranici, a zastave više nisu sve pravougaone
    self.mask_name = f"{self.mask_name}_{_tostring(math.floor(_pyrandom.random() * 1e9), 36)}"
    self.g['clip-path'] = f"url(#{self.mask_name})"
    clip_path = self.fc.defs.add(self.fc.clipPath(id=self.mask_name))
    clip_path.add(self.fc.rect((0, 0), (self.w, self.h)))
    self._sv_clip = clip_path
    self.fc.add(self.g)
    getattr(self, self.layout['name'])()
    getattr(self, self.layer2['name'])()
    f = getattr(self, '_sv_f', None)
    if f is not None:
        _apply_symbols(self, f)


# =====================================================================
# LEJAUTI (prevedeno iz layouts*.js)
# =====================================================================

def _L_unicolor(f=None, fsc=None, *_r):
    f.add(S.rect(0, 0, f.w, f.h, f.color()))
    fsc.default_center_center_left()
    f.symbolChance = (f.symbolChance * 1.95)
L['unicolor'] = _L_unicolor


def _L_bicolor_horizontal(f=None, fsc=None, *_r):
    i = 0
    while _truthy((i < 2)):
        f.add(S.rect(0, ((i * f.h) / 2), f.w, (f.h / 2), f.color()))
        i = (i + 1)
    fsc.default_center_center_left()
    f.symbolChance = (f.symbolChance * 1.4)
L['bicolor_horizontal'] = _L_bicolor_horizontal


def _L_bicolor_vertical(f=None, fsc=None, *_r):
    i = 0
    while _truthy((i < 2)):
        f.add(S.rect(((i * f.w) / 2), 0, (f.w / 2), f.h, f.color()))
        i = (i + 1)
    fsc.center(uniform(0.4, 0.7))
    f.symbolChance = (f.symbolChance * 1.4)
L['bicolor_vertical'] = _L_bicolor_vertical


def _L_tricolor_horizontal(f=None, fsc=None, *_r):
    i = 0
    while _truthy((i < 3)):
        f.add(S.rect(0, ((i * f.h) / 3), f.w, (f.h / 3), f.color()))
        i = (i + 1)
    putEmblem(f, fsc, JSObj({'qoef': 1.4}))
L['tricolor_horizontal'] = _L_tricolor_horizontal


def _L_tricolor_vertical(f=None, fsc=None, *_r):
    i = 0
    while _truthy((i < 3)):
        f.add(S.rect(((i * f.w) / 3), 0, (f.w / 3), f.h, f.color()))
        i = (i + 1)
    fsc.center(uniform(0.4, 0.7))
    f.symbolChance = (f.symbolChance * 1.4)
L['tricolor_vertical'] = _L_tricolor_vertical


def _L_stripes_horizontal(f=None, fsc=None, *_r):
    f.setAlternating(4.5)
    n = randint(4, 16)
    i = 0
    while _truthy((i < n)):
        f.add(S.rect(0, ((i * f.h) / n), f.w, (f.h / n), f.color()))
        i = (i + 1)
    putEmblem(f, fsc, JSObj({'qoef': 1.2}))
L['stripes_horizontal'] = _L_stripes_horizontal


def base(f=None, fsc=None, *_r):
    if _truthy((f.layer2 == 'none')):
        L['unicolor'](f, fsc)


def _L_serrated_hoist(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    x0 = (f.w * uniform(0.2, 0.38))
    n = randint(5, 9)
    depth = ((f.h / n) * uniform(0.7, 1.3))
    d = ('M0,0 L' + _s(f2(x0)) + ',0 ')
    i = 0
    while _truthy((i < n)):
        d = _add(d, ('L' + _s(f2(_add(x0, depth))) + ',' + _s(f2(((_add(i, 0.5) * f.h) / n))) + ' L' + _s(f2(x0)) + ',' + _s(f2(((_add(i, 1) * f.h) / n))) + ' '))
        i = (i + 1)
    d = _add(d, ('L0,' + _s(f.h) + ' z'))
    f.add(S.path(d, c))
    fsc.center_right(uniform(0.4, 0.55), ((_add(_add(x0, depth), f.w) / 2) / f.w))
    f.symbolChance = (f.symbolChance * 1.3)
L['serrated_hoist'] = _L_serrated_hoist


def waveLine(f=None, y0=None, amp=None, k=None, phase=None, steps=48, *_r):
    pts = []
    s = 0
    while _truthy((s <= steps)):
        x = ((s * f.w) / steps)
        _push(pts, [x, _add(y0, (amp * math.sin(_add(((((2 * math.pi) * k) * x) / f.w), phase))))])
        s = (s + 1)
    return pts


def _L_wavy_stripes(f=None, fsc=None, *_r):
    f.setAlternating(3)
    n = randint(3, 7)
    amp = (f.h * uniform(0.015, 0.05))
    k = randint(1, 4)
    ph = uniform(0, (2 * math.pi))
    i = 0
    while _truthy((i < n)):
        c = f.color()
        if _truthy((i == 0)):
            f.add(S.rect(0, 0, f.w, f.h, c))
            i = (i + 1)
            continue
        pts = waveLine(f, ((i * f.h) / n), amp, k, ph)
        f.add(S.poly([[0, (f.h + 1)], *pts, [f.w, (f.h + 1)]], c))
        i = (i + 1)
    putEmblem(f, fsc, JSObj({'qoef': 1.2}))
L['wavy_stripes'] = _L_wavy_stripes


def _L_diagonal_stripes(f=None, fsc=None, *_r):
    f.setAlternating(3)
    n = randint(3, 9)
    ang = ((((choice([(-1), 1]) * math.atan2(f.h, f.w)) * 180) / math.pi) * uniform(0.8, 1.2))
    diag = (math.hypot(f.w, f.h) * 1.2)
    band = (diag / n)
    t = (' transform="rotate(' + _s(f2(ang)) + ', ' + _s((f.w / 2)) + ', ' + _s((f.h / 2)) + ')"')
    i = 0
    while _truthy((i < n)):
        f.add(S.rect(((f.w / 2) - (diag / 2)), (((f.h / 2) - (diag / 2)) + (i * band)), diag, _add(band, 0.5), f.color(), t))
        i = (i + 1)
    fsc.default_canton_small_variations()
    f.symbolChance = (f.symbolChance * 0.8)
L['diagonal_stripes'] = _L_diagonal_stripes


def _L_quarterly(f=None, fsc=None, *_r):
    four = (random() < f.complexity)
    c1 = f.color()
    c2 = f.color()
    cs = ([c1, c2, f.color(), f.color()] if _truthy(four) else [c1, c2, c2, c1])
    for i, _it1 in enumerate(list([[0, 0], [0.5, 0], [0, 0.5], [0.5, 0.5]])):
        qx, qy = _unpack(_it1, 2)
        f.add(S.rect((qx * f.w), (qy * f.h), (f.w / 2), (f.h / 2), _ix(cs, i)))
    if _truthy((random() < f.complexFactor)):
        c3 = f.color()
        wd = (f.h * uniform(0.04, 0.1))
        f.add(S.line((f.w / 2), 0, (f.w / 2), f.h, c3, wd))
        f.add(S.line(0, (f.h / 2), f.w, (f.h / 2), c3, wd))
    putEmblem(f, fsc, JSObj({'qoef': 1.2, 'multichance': 0.4, 'multi': (lambda *_r: fsc.quadriemblem(0.4, 0.6)), 'single': (lambda *_r: fsc.center())}))
L['quarterly'] = _L_quarterly


def _L_nested_rectangles(f=None, fsc=None, *_r):
    f.setAlternating(2)
    n = randint(2, 4)
    step = _jsmin((f.h * uniform(0.08, 0.14)), ((f.h * 0.4) / n))
    i = 0
    while _truthy((i <= n)):
        m = (i * step)
        f.add(S.rect(m, m, (f.w - (2 * m)), (f.h - (2 * m)), f.color()))
        i = (i + 1)
    inner = ((f.h - ((2 * n) * step)) / f.h)
    fsc.center(_jsmax(0.2, (inner * uniform(0.6, 0.85))))
    f.symbolChance = (f.symbolChance * 1.5)
L['nested_rectangles'] = _L_nested_rectangles


def _L_pile(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    side = choice(['top', 'top', 'bottom', 'fly'])
    tip = uniform(0.6, 1.0)
    half = uniform(0.25, 0.42)
    pts = None
    if _truthy((side == 'top')):
        pts = [[(f.w * (0.5 - half)), 0], [(f.w * _add(0.5, half)), 0], [(f.w / 2), (f.h * tip)]]
        fsc.center_up(uniform(0.25, 0.35), 0.3)
    elif _truthy((side == 'bottom')):
        pts = [[(f.w * (0.5 - half)), f.h], [(f.w * _add(0.5, half)), f.h], [(f.w / 2), (f.h * (1 - tip))]]
        fsc.center_down(uniform(0.25, 0.35), 0.7)
    else:
        pts = [[f.w, 0], [f.w, f.h], [(f.w * (1 - (tip * 0.7))), (f.h / 2)]]
        fsc.center_left(uniform(0.3, 0.45), 0.3)
    f.add(S.poly(pts, c))
    f.symbolChance = (f.symbolChance * 1.2)
L['pile'] = _L_pile


def _L_bowtie(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    c2 = (c if _truthy((random() < 0.6)) else f.color())
    r = uniform(0.42, 0.5)
    f.add(S.poly([[0, 0], [(f.w * r), (f.h / 2)], [0, f.h]], c))
    f.add(S.poly([[f.w, 0], [(f.w * (1 - r)), (f.h / 2)], [f.w, f.h]], c2))
    fsc.center(uniform(0.35, 0.55))
    f.symbolChance = (f.symbolChance * 1.3)
L['bowtie'] = _L_bowtie


def _L_fimbriated_tricolor(f=None, fsc=None, *_r):
    cs = [f.color(), f.color(), f.color()]
    cf = f.color()
    fw = (f.h * uniform(0.03, 0.06))
    band = ((f.h - (2 * fw)) / 3)
    y = 0
    for i, c in enumerate(list(cs)):
        f.add(S.rect(0, y, f.w, _add(band, 0.5), c))
        y = _add(y, band)
        if _truthy((i < 2)):
            f.add(S.rect(0, y, f.w, _add(fw, 0.5), cf))
            y = _add(y, fw)
    putEmblem(f, fsc, JSObj({'qoef': 1.2}))
L['fimbriated_tricolor'] = _L_fimbriated_tricolor


def _L_spanish_fess(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    f.add(S.rect(0, 0, f.w, f.h, c1))
    f.add(S.rect(0, (f.h / 4), f.w, (f.h / 2), c2))
    if _truthy((random() < 0.6)):
        fsc.center_left(uniform(0.35, 0.45), uniform(0.3, 0.36))
    else:
        fsc.center(uniform(0.35, 0.45))
    f.symbolChance = (f.symbolChance * 1.4)
L['spanish_fess'] = _L_spanish_fess


def _L_disc(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    cx = (f.w * (0.45 if _truthy((random() < 0.4)) else 0.5))
    r = (f.h * uniform(0.25, 0.36))
    f.add(S.circle(cx, (f.h / 2), r, c))
    fsc.center_left(((r / f.h) * uniform(1.0, 1.4)), (cx / f.w))
    f.symbolChance = (f.symbolChance * 0.7)
L['disc'] = _L_disc


def _L_per_saltire(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    cx = (f.w / 2)
    cy = (f.h / 2)
    f.add(S.path(('M0,0 L' + _s(f.w) + ',0 L' + _s(cx) + ',' + _s(cy) + ' z M0,' + _s(f.h) + ' L' + _s(f.w) + ',' + _s(f.h) + ' L' + _s(cx) + ',' + _s(cy) + ' z'), c1))
    f.add(S.path(('M0,0 L0,' + _s(f.h) + ' L' + _s(cx) + ',' + _s(cy) + ' z M' + _s(f.w) + ',0 L' + _s(f.w) + ',' + _s(f.h) + ' L' + _s(cx) + ',' + _s(cy) + ' z'), c2))
    putEmblem(f, fsc, JSObj({'qoef': 1.3, 'multichance': 0.15, 'single': (lambda *_r: fsc.center())}))
L['per_saltire'] = _L_per_saltire


def _L_zigzag_division(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    f.add(S.rect(0, 0, f.w, f.h, c1))
    n = randint(3, 9)
    amp = (f.h * uniform(0.06, 0.14))
    y0 = (f.h * uniform(0.45, 0.6))
    pts = [[0, f.h], [0, y0]]
    i = 0
    while _truthy((i < n)):
        _push(pts, [((_add(i, 0.5) * f.w) / n), (y0 - amp)], [((_add(i, 1) * f.w) / n), y0])
        i = (i + 1)
    _push(pts, [f.w, f.h])
    f.add(S.poly(pts, c2))
    fsc.center_up(uniform(0.3, 0.4), (((y0 - amp) / f.h) / 2))
    f.symbolChance = (f.symbolChance * 1.2)
L['zigzag_division'] = _L_zigzag_division


def _L_nested_chevrons(f=None, fsc=None, *_r):
    base(f, fsc)
    n = randint(2, 4)
    bw = (f.h * uniform(0.7, 1.0))
    i = 0
    while _truthy((i < n)):
        k = (1 - (i / _add(n, 0.5)))
        cw = (bw * k)
        m = ((f.h * (1 - k)) / 2)
        f.add(S.poly([[0, m], [cw, (f.h / 2)], [0, (f.h - m)]], f.color()))
        i = (i + 1)
    fsc.center_left(uniform(0.2, 0.3), ((bw * 0.3) / f.w))
    f.symbolChance = (f.symbolChance * 1.1)
L['nested_chevrons'] = _L_nested_chevrons


def _L_polka_dots(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    f.add(S.rect(0, 0, f.w, f.h, c1))
    nx = randint(5, 11)
    step = (f.w / nx)
    r = (step * uniform(0.18, 0.35))
    ny = (math.floor((f.h / step)) + 2)
    j = 0
    while _truthy((j < ny)):
        off = ((step / 2) if _truthy(_mod(j, 2)) else 0)
        i = 0
        while _truthy((i <= nx)):
            f.add(S.circle(_add((i * step), off), (j * step), r, c2))
            i = (i + 1)
        j = (j + 1)
    fsc.center(uniform(0.4, 0.6))
    f.symbolChance = (f.symbolChance * 0.9)
L['polka_dots'] = _L_polka_dots


def _L_rainbow_arc(f=None, fsc=None, *_r):
    f.setAlternating(0.5)
    c0 = f.color()
    f.add(S.rect(0, 0, f.w, f.h, c0))
    n = randint(3, 7)
    rMax = (f.h * uniform(0.8, 1.0))
    bw = ((rMax * uniform(0.5, 0.7)) / n)
    i = 0
    while _truthy((i < n)):
        f.add(S.circle((f.w / 2), f.h, (rMax - (i * bw)), f.color()))
        i = (i + 1)
    f.add(S.circle((f.w / 2), f.h, (rMax - (n * bw)), c0))
    fsc.default_canton_small_variations()
    f.symbolChance = (f.symbolChance * 0.6)
L['rainbow_arc'] = _L_rainbow_arc


def _L_hoist_band_tricolor(f=None, fsc=None, *_r):
    i = 0
    while _truthy((i < 3)):
        f.add(S.rect(0, ((i * f.h) / 3), f.w, ((f.h / 3) + 0.5), f.color()))
        i = (i + 1)
    c = f.color()
    bw = (f.w * uniform(0.2, 0.3))
    f.add(S.rect(0, 0, bw, f.h, c))
    if _truthy((random() < 0.5)):
        fsc.center_left(uniform(0.2, 0.28), ((bw / 2) / f.w))
    else:
        fsc.center_right(uniform(0.25, 0.3), (_add(bw, ((f.w - bw) / 2)) / f.w))
    f.symbolChance = (f.symbolChance * 1.1)
L['hoist_band_tricolor'] = _L_hoist_band_tricolor


def _L_corner_triangle(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    reach = uniform(0.55, 1.0)
    f.add(S.poly([[0, 0], [(f.w * reach), 0], [0, (f.h * reach)]], c))
    if _truthy((random() < f.complexFactor)):
        x1 = (f.w * reach)
        y2 = (f.h * reach)
        L0 = math.hypot(x1, y2)
        ex = ((40 * x1) / L0)
        ey = ((40 * y2) / L0)
        f.add(S.line(_add(x1, ex), (-ey), (-ex), _add(y2, ey), f.color(), (f.h * uniform(0.06, 0.12))))
    fsc.canton_small(uniform(0.25, 0.35), [(0.28 * reach), (0.28 * reach)])
    f.symbolChance = (f.symbolChance * 1.3)
L['corner_triangle'] = _L_corner_triangle


def _L_concentric_circles(f=None, fsc=None, *_r):
    f.setAlternating(4)
    n = randint(4, 9)
    rMax = (math.hypot(f.w, f.h) / 2)
    step = (rMax / n)
    i = 0
    while _truthy((i < n)):
        f.add(S.circle((f.w / 2), (f.h / 2), (rMax - (i * step)), f.color()))
        i = (i + 1)
    fsc.center(uniform(0.3, 0.5))
    f.symbolChance = (f.symbolChance * 0.6)
L['concentric_circles'] = _L_concentric_circles


def _L_rising_disc(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    cy = (f.h * uniform(0.55, 0.8))
    r = (f.h * uniform(0.18, 0.28))
    n = randrange(9, 22, 2)
    rays = ''
    i = 0
    while _truthy((i < n)):
        a = _add(math.pi, ((math.pi * _add(i, 0.5)) / n))
        a1 = (a - ((math.pi / n) * 0.35))
        a2 = _add(a, ((math.pi / n) * 0.35))
        R1 = (r * 1.15)
        R2 = (r * uniform(1.7, 2.1))
        rays = _add(rays, ('M' + _s(f2(((f.w / 2) + (R1 * math.cos(a1))))) + ',' + _s(f2(_add(cy, (R1 * math.sin(a1))))) + ' L' + _s(f2(((f.w / 2) + (R2 * math.cos(a))))) + ',' + _s(f2(_add(cy, (R2 * math.sin(a))))) + ' L' + _s(f2(((f.w / 2) + (R1 * math.cos(a2))))) + ',' + _s(f2(_add(cy, (R1 * math.sin(a2))))) + ' z '))
        i = (i + 1)
    f.add(S.path(rays, c))
    f.add(S.path(('M' + _s(f2(((f.w / 2) - r))) + ',' + _s(f2(cy)) + ' A' + _s(f2(r)) + ',' + _s(f2(r)) + ' 0 0 1 ' + _s(f2(_add((f.w / 2), r))) + ',' + _s(f2(cy)) + ' z'), c))
    if _truthy((random() < 0.6)):
        c2 = f.color()
        sh = (f.h - cy)
        k = 0
        while _truthy((k < 3)):
            f.add(S.rect(0, _add(cy, ((k * sh) / 3)), f.w, (sh / 6), c2))
            k = (k + 1)
    fsc.canton_small(uniform(0.2, 0.3))
    f.symbolChance = (f.symbolChance * 0.4)
L['rising_disc'] = _L_rising_disc


def _L_diagonal_tricolor(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    ang = (((-math.atan2(f.h, f.w)) * 180) / math.pi)
    D = (math.hypot(f.w, f.h) * 1.3)
    b = (f.h * uniform(0.22, 0.42))
    cx = (f.w / 2)
    cy = (f.h / 2)
    t = (' transform="rotate(' + _s(f2(ang)) + ', ' + _s(cx) + ', ' + _s(cy) + ')"')
    f.add(S.rect((cx - (D / 2)), (cy - (D / 2)), D, (((D / 2) - (b / 2)) + 0.5), c1, t))
    f.add(S.rect((cx - (D / 2)), (_add(cy, (b / 2)) - 0.5), D, (D / 2), c3, t))
    if _truthy((random() < (f.complexFactor * 2))):
        fim = f.color()
        fw = (f.h * uniform(0.03, 0.06))
        f.add(S.rect((cx - (D / 2)), ((cy - (b / 2)) - fw), D, _add(b, (2 * fw)), fim, t))
    f.add(S.rect((cx - (D / 2)), (cy - (b / 2)), D, b, c2, t))
    fsc.canton_small(uniform(0.25, 0.32), [0.24, 0.24])
    f.symbolChance = (f.symbolChance * 1.1)
L['diagonal_tricolor'] = _L_diagonal_tricolor


def _L_tierced_per_pall(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    cx = (f.w * uniform(0.3, 0.5))
    cy = (f.h / 2)
    f.add(S.poly([[0, 0], [f.w, 0], [f.w, cy], [cx, cy]], c2))
    f.add(S.poly([[0, f.h], [f.w, f.h], [f.w, cy], [cx, cy]], c3))
    f.add(S.poly([[0, 0], [cx, cy], [0, f.h]], c1))
    fsc.center_left(uniform(0.2, 0.28), ((cx / 3) / f.w))
    f.symbolChance = (f.symbolChance * 1.1)
L['tierced_per_pall'] = _L_tierced_per_pall


def _L_pall_reversed(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    wd = (f.h * uniform(0.1, 0.22))
    cw = (((f.h * math.sqrt(3)) / 2) * uniform(0.85, 1.05))
    ex = 30
    ey = ((30 * (f.h / 2)) / cw)
    d = ('M' + _s(f2(_add(f.w, ex))) + ',' + _s(f2((-ey))) + ' L' + _s(f2((f.w - cw))) + ',' + _s((f.h / 2)) + ' L' + _s(f2(_add(f.w, ex))) + ',' + _s(f2(_add(f.h, ey))) + ' M' + _s(f2((f.w - cw))) + ',' + _s((f.h / 2)) + ' L-2,' + _s((f.h / 2)))
    if _truthy((random() < (f.complexFactor * 1.5))):
        f.add(S.stroke(d, f.color(), (wd * uniform(1.8, 2.1))))
    f.add(S.stroke(d, c, wd))
    fsc.at((f.w - (cw * 0.32)), (f.h / 2), uniform(0.18, 0.26))
    f.symbolChance = (f.symbolChance * 0.8)
L['pall_reversed'] = _L_pall_reversed


def _L_chevron_fly(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    cw = (f.h * uniform(0.6, 0.95))
    if _truthy((random() < f.complexFactor)):
        c2 = f.color()
        e = (f.h * uniform(0.08, 0.14))
        f.add(S.poly([[f.w, (-e)], [((f.w - cw) - e), (f.h / 2)], [f.w, _add(f.h, e)]], c2))
    f.add(S.poly([[f.w, 0], [(f.w - cw), (f.h / 2)], [f.w, f.h]], c))
    if _truthy((random() < 0.5)):
        fsc.at((f.w - (cw * 0.33)), (f.h / 2), uniform(0.2, 0.28))
    else:
        fsc.center_left(uniform(0.35, 0.5), (((f.w - cw) / 2) / f.w))
    f.symbolChance = (f.symbolChance * 1.3)
L['chevron_fly'] = _L_chevron_fly


def _L_bordure_compony(f=None, fsc=None, *_r):
    base(f, fsc)
    c1 = f.color()
    c2 = f.color()
    bw = (f.h * uniform(0.08, 0.14))
    nx = _jsmax(4, _jsround((f.w / bw)))
    ny = _jsmax(3, _jsround((f.h / bw)))
    sx = (f.w / nx)
    sy = (f.h / ny)
    i = 0
    while _truthy((i < nx)):
        f.add(S.rect((i * sx), 0, _add(sx, 0.3), bw, (c2 if _truthy(_mod(i, 2)) else c1)))
        f.add(S.rect((i * sx), (f.h - bw), _add(sx, 0.3), bw, (c2 if _truthy(_mod(_add(i, ny), 2)) else c1)))
        i = (i + 1)
    j = 1
    while _truthy((j < (ny - 1))):
        f.add(S.rect(0, (j * sy), bw, _add(sy, 0.3), (c2 if _truthy(_mod(j, 2)) else c1)))
        f.add(S.rect((f.w - bw), (j * sy), bw, _add(sy, 0.3), (c2 if _truthy(_mod(_add(j, nx), 2)) else c1)))
        j = (j + 1)
    fsc.center(uniform(0.4, 0.55))
    f.symbolChance = (f.symbolChance * 1.5)
L['bordure_compony'] = _L_bordure_compony


def _L_wavy_band(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    t = (f.h * uniform(0.18, 0.32))
    amp = (f.h * uniform(0.04, 0.09))
    k = randint(1, 3)
    ph = uniform(0, (2 * math.pi))
    def band(thick=None, col=None, *_r):
        top = waveLine(f, ((f.h / 2) - (thick / 2)), amp, k, ph)
        bot = _reverse(waveLine(f, ((f.h / 2) + (thick / 2)), amp, k, ph))
        f.add(S.poly([[(-1), _ix(_ix(top, 0), 1)], *top, [(f.w + 1), _ix(_ix(top, (len(top) - 1)), 1)], [(f.w + 1), _ix(_ix(bot, 0), 1)], *bot, [(-1), _ix(_ix(bot, (len(bot) - 1)), 1)]], col))
    if _truthy((random() < (f.complexFactor * 1.5))):
        band(_add(t, (f.h * uniform(0.06, 0.1))), f.color())
    band(t, c)
    fsc.canton_small(uniform(0.22, 0.3), [0.2, 0.2])
    f.symbolChance = (f.symbolChance * 1.1)
L['wavy_band'] = _L_wavy_band


def _L_wavy_bend(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    t = (f.h * uniform(0.18, 0.3))
    amp = (f.h * uniform(0.04, 0.08))
    k = randint(2, 4)
    ax = 0
    ay = f.h
    bx = f.w
    by = 0
    L0 = math.hypot((bx - ax), (by - ay))
    ux = ((bx - ax) / L0)
    uy = ((by - ay) / L0)
    nxv = (-uy)
    nyv = ux
    def edge(off=None, *_r):
        pts = []
        s = (-4)
        while _truthy((s <= 52)):
            tt = (s / 48)
            wave = (amp * math.sin((((2 * math.pi) * k) * tt)))
            _push(pts, [_add(_add(ax, ((ux * L0) * tt)), (nxv * _add(off, wave))), _add(_add(ay, ((uy * L0) * tt)), (nyv * _add(off, wave)))])
            s = (s + 1)
        return pts
    def draw(thick=None, col=None, *_r):
        return f.add(S.poly([*edge(((-thick) / 2)), *_reverse(edge((thick / 2)))], col))
    if _truthy((random() < (f.complexFactor * 1.5))):
        draw(_add(t, (f.h * uniform(0.06, 0.1))), f.color())
    draw(t, c)
    fsc.canton_small(uniform(0.22, 0.3), [0.22, 0.22])
    f.symbolChance = (f.symbolChance * 1.1)
L['wavy_bend'] = _L_wavy_bend


def _L_gradient_stripes(f=None, fsc=None, *_r):
    c = f.color()
    n = randint(4, 9)
    vertical = (random() < 0.35)
    light = mix(c, '#ffffff', uniform(0.55, 0.85))
    dark = mix(c, '#000000', uniform(0.2, 0.55))
    flip = (random() < 0.5)
    i = 0
    while _truthy((i < n)):
        t = (i / (n - 1))
        if _truthy(flip):
            t = (1 - t)
        col = (mix(light, c, (t * 2)) if _truthy((t < 0.5)) else mix(c, dark, ((t - 0.5) * 2)))
        if _truthy(vertical):
            f.add(S.rect(((i * f.w) / n), 0, ((f.w / n) + 0.4), f.h, col))
        else:
            f.add(S.rect(0, ((i * f.h) / n), f.w, ((f.h / n) + 0.4), col))
        i = (i + 1)
    if _truthy(vertical):
        fsc.center(uniform(0.4, 0.6))
        f.symbolChance = (f.symbolChance * 1.2)
    else:
        putEmblem(f, fsc, JSObj({'qoef': 1.2}))
L['gradient_stripes'] = _L_gradient_stripes


def _L_gradient_field(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    id_ = (_s('g') + _s(f.uid))
    dir = choice([[0, 0, 1, 0], [0, 0, 0, 1], [0, 0, 1, 1], [0, 1, 1, 0]])
    f.defs.push(('<linearGradient id="' + _s(id_) + '" x1="' + _s(_ix(dir, 0)) + '" y1="' + _s(_ix(dir, 1)) + '" x2="' + _s(_ix(dir, 2)) + '" y2="' + _s(_ix(dir, 3)) + '"><stop offset="0" stop-color="' + _s(c1) + '"/><stop offset="1" stop-color="' + _s(c2) + '"/></linearGradient>'))
    f.add(S.rect(0, 0, f.w, f.h, ('url(#' + _s(id_) + ')')))
    fsc.default_center_center_left(uniform(0.35, 0.6))
    f.symbolChance = (f.symbolChance * 1.5)
L['gradient_field'] = _L_gradient_field


def _L_greek_cross_field(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    t = (f.h * uniform(0.12, 0.2))
    len_ = (f.h * uniform(0.5, 0.72))
    cx = ((f.w / 2) if _truthy((random() < 0.65)) else (f.w * uniform(0.3, 0.38)))
    cy = (f.h / 2)
    f.add(S.rect((cx - (t / 2)), (cy - (len_ / 2)), t, len_, c))
    f.add(S.rect((cx - (len_ / 2)), (cy - (t / 2)), len_, t, c))
    fsc.at(cx, cy, ((t / f.h) * 0.9))
    f.symbolChance = (f.symbolChance * 0.3)
L['greek_cross_field'] = _L_greek_cross_field


def _L_cross_quartered(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    t = (f.h * uniform(0.16, 0.28))
    cs = [c1, c2, c2, c1]
    for i, _it2 in enumerate(list([[0, 0], [0.5, 0], [0, 0.5], [0.5, 0.5]])):
        qx, qy = _unpack(_it2, 2)
        f.add(S.rect((qx * f.w), (qy * f.h), (f.w / 2), (f.h / 2), _ix(cs, i)))
    f.add(S.rect(((f.w / 2) - (t / 2)), 0, t, f.h, c3))
    f.add(S.rect(0, ((f.h / 2) - (t / 2)), f.w, t, c3))
    fsc.center(((t / f.h) * uniform(1.2, 1.8)))
    f.symbolChance = (f.symbolChance * 1.2)
L['cross_quartered'] = _L_cross_quartered


def _L_nordic_cross_quartered(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    t = (f.h * uniform(0.12, 0.22))
    x0 = (f.h / 2)
    four = (random() < f.complexity)
    cs = ([c1, c2, f.color(), f.color()] if _truthy(four) else [c1, c2, c2, c1])
    f.add(S.rect(0, 0, x0, (f.h / 2), _ix(cs, 0)))
    f.add(S.rect(x0, 0, (f.w - x0), (f.h / 2), _ix(cs, 1)))
    f.add(S.rect(0, (f.h / 2), x0, (f.h / 2), _ix(cs, 2)))
    f.add(S.rect(x0, (f.h / 2), (f.w - x0), (f.h / 2), _ix(cs, 3)))
    if _truthy((random() < f.complexFactor)):
        cf = f.color()
        tf = (t * uniform(1.4, 1.8))
        f.add(S.rect((x0 - (tf / 2)), 0, tf, f.h, cf))
        f.add(S.rect(0, ((f.h / 2) - (tf / 2)), f.w, tf, cf))
    f.add(S.rect((x0 - (t / 2)), 0, t, f.h, c3))
    f.add(S.rect(0, ((f.h / 2) - (t / 2)), f.w, t, c3))
    fsc.at(x0, (f.h / 2), ((t / f.h) * 1.4))
    f.symbolChance = (f.symbolChance * 0.7)
L['nordic_cross_quartered'] = _L_nordic_cross_quartered


def _L_embattled_division(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    f.add(S.rect(0, 0, f.w, f.h, c1))
    n = randint(4, 9)
    th = (f.h * uniform(0.08, 0.15))
    y0 = (f.h * uniform(0.5, 0.62))
    sw = (f.w / ((2 * n) + 1))
    pts = [[0, f.h], [0, y0]]
    i = 0
    while _truthy((i < ((2 * n) + 1))):
        x1 = (i * sw)
        x2 = (_add(i, 1) * sw)
        y = ((y0 - th) if _truthy(_mod(i, 2)) else y0)
        _push(pts, [x1, y], [x2, y])
        i = (i + 1)
    _push(pts, [f.w, y0], [f.w, f.h])
    f.add(S.poly(pts, c2))
    fsc.center_up(uniform(0.28, 0.38), (((y0 - th) / f.h) / 2))
    f.symbolChance = (f.symbolChance * 1.2)
L['embattled_division'] = _L_embattled_division


def _L_pixel_mosaic(f=None, fsc=None, *_r):
    k = randint(2, 4)
    cols = []
    i = 0
    while _truthy((i < k)):
        _push(cols, f.color())
        i = (i + 1)
    wts = _map(cols, (lambda _=None, i=None, *_r: (3 if _truthy((i == 0)) else 1)))
    nx = randint(6, 15)
    ny = _jsmax(3, _jsround(((nx * f.h) / f.w)))
    sx = (f.w / nx)
    sy = (f.h / ny)
    i_2 = 0
    while _truthy((i_2 < nx)):
        j = 0
        while _truthy((j < ny)):
            c = weighted(_map(cols, (lambda c=None, ii=None, *_r: JSObj({'c': c, 'weight': _ix(wts, ii)})))).c
            f.add(S.rect((i_2 * sx), (j * sy), _add(sx, 0.3), _add(sy, 0.3), c))
            j = (j + 1)
        i_2 = (i_2 + 1)
    fsc.center(uniform(0.35, 0.5))
    f.symbolChance = (f.symbolChance * 0.5)
L['pixel_mosaic'] = _L_pixel_mosaic


def _L_triangle_mosaic(f=None, fsc=None, *_r):
    k = randint(2, 3)
    cols = []
    i = 0
    while _truthy((i < k)):
        _push(cols, f.color())
        i = (i + 1)
    nx = randint(4, 9)
    ny = _jsmax(2, _jsround(((nx * f.h) / f.w)))
    sx = (f.w / nx)
    sy = (f.h / ny)
    regular = (random() < 0.5)
    i_2 = 0
    while _truthy((i_2 < nx)):
        j = 0
        while _truthy((j < ny)):
            x = (i_2 * sx)
            y = (j * sy)
            X = _add(_add(x, sx), 0.3)
            Y = _add(_add(y, sy), 0.3)
            a = (_ix(cols, 0) if _truthy(regular) else choice(cols))
            b = (_ix(cols, 1) if _truthy(regular) else choice(cols))
            if _truthy(((not _truthy(regular)) or (_mod(_add(i_2, j), 2) == 0))):
                f.add(S.poly([[x, y], [X, y], [x, Y]], a))
                f.add(S.poly([[X, y], [X, Y], [x, Y]], b))
            else:
                f.add(S.poly([[x, y], [X, y], [X, Y]], a))
                f.add(S.poly([[x, y], [X, Y], [x, Y]], b))
            j = (j + 1)
        i_2 = (i_2 + 1)
    fsc.center(uniform(0.35, 0.5))
    f.symbolChance = (f.symbolChance * 0.4)
L['triangle_mosaic'] = _L_triangle_mosaic


def _L_fish_scales(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = (f.color() if _truthy((random() < f.complexity)) else c1)
    f.add(S.rect(0, 0, f.w, f.h, c1))
    r = (f.h * uniform(0.09, 0.16))
    rows = (math.ceil((f.h / (r * 0.75))) + 2)
    j = 0
    while _truthy((j < rows)):
        y = ((-r) + ((j * r) * 0.75))
        off = (r if _truthy(_mod(j, 2)) else 0)
        x = _add((-r), off)
        while _truthy((x < (f.w + (2 * r)))):
            f.add(S.circle(x, y, r, (c2 if _truthy(_mod(j, 2)) else c3)))
            f.add(S.circle(x, y, (r * 0.55), c1))
            x = _add(x, (2 * r))
        j = (j + 1)
    fsc.center(uniform(0.35, 0.5))
    f.symbolChance = (f.symbolChance * 0.5)
L['fish_scales'] = _L_fish_scales


def _L_chevron_stripes(f=None, fsc=None, *_r):
    f.setAlternating(4)
    n = randint(4, 9)
    sh = (f.h / n)
    d = (f.h * uniform(0.15, 0.4))
    up = (1 if _truthy((random() < 0.5)) else (-1))
    i = (-4)
    while _truthy((i < _add(n, 5))):
        y = (i * sh)
        f.add(S.stroke(('M-2,' + _s(f2(y)) + ' L' + _s((f.w / 2)) + ',' + _s(f2(_add(y, (up * d)))) + ' L' + _s((f.w + 2)) + ',' + _s(f2(y))), f.color(), (sh * 1.05), ' stroke-linejoin="miter"'))
        i = (i + 1)
    fsc.center(uniform(0.35, 0.5))
    f.symbolChance = (f.symbolChance * 0.6)
L['chevron_stripes'] = _L_chevron_stripes


def _L_bend_triple(f=None, fsc=None, *_r):
    base(f, fsc)
    c1 = f.color()
    c2 = f.color()
    w1 = (f.h * uniform(0.08, 0.14))
    gap = (w1 * uniform(1.1, 1.6))
    L0 = math.hypot(f.w, f.h)
    nx = (f.h / L0)
    ny = (f.w / L0)
    for k in list([(-1), 0, 1]):
        ox = ((nx * gap) * k)
        oy = ((ny * gap) * k)
        f.add(S.line((_add(0, ox) - 20), _add(_add(f.h, oy), ((20 * f.h) / f.w)), _add(_add(f.w, ox), 20), (_add(0, oy) - ((20 * f.h) / f.w)), (c2 if _truthy((k == 0)) else c1), w1))
    fsc.canton_small(uniform(0.22, 0.3), [0.2, 0.2])
    f.symbolChance = (f.symbolChance * 1.1)
L['bend_triple'] = _L_bend_triple


def _L_hoist_fan(f=None, fsc=None, *_r):
    f.setAlternating(4)
    n = randint(6, 14)
    cx = 0
    cy = (f.h / 2)
    R = (f.w * 1.6)
    i = 0
    while _truthy((i < n)):
        a1 = (((-math.pi) / 2) + ((math.pi * i) / n))
        a2 = (((-math.pi) / 2) + ((math.pi * _add(i, 1)) / n))
        f.add(S.poly([[cx, cy], [_add(cx, (R * math.cos(a1))), _add(cy, (R * math.sin(a1)))], [_add(cx, (R * math.cos(a2))), _add(cy, (R * math.sin(a2)))]], f.color()))
        i = (i + 1)
    if _truthy((random() < 0.6)):
        r = (f.h * uniform(0.15, 0.25))
        f.add(S.circle(0, cy, r, f.color()))
        fsc.at((r * 0.45), cy, ((r / f.h) * 0.9))
    else:
        fsc.default_canton_small_variations()
    f.symbolChance = (f.symbolChance * 0.6)
L['hoist_fan'] = _L_hoist_fan


def _L_pinstripes(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    n = randint(8, 22)
    vertical = (random() < 0.4)
    f.add(S.rect(0, 0, f.w, f.h, c1))
    sw = (((f.w if _truthy(vertical) else f.h) / n) * uniform(0.12, 0.3))
    i = 0
    while _truthy((i < n)):
        p = ((_add(i, 0.5) * (f.w if _truthy(vertical) else f.h)) / n)
        f.add((S.line(p, 0, p, f.h, c2, sw) if _truthy(vertical) else S.line(0, p, f.w, p, c2, sw)))
        i = (i + 1)
    fsc.default_center_center_left(uniform(0.35, 0.6))
    f.symbolChance = (f.symbolChance * 1.2)
L['pinstripes'] = _L_pinstripes


def _L_tartan(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    f.add(S.rect(0, 0, f.w, f.h, c1))
    k = randint(2, 4)
    for vertical in list([False, True]):
        i = 0
        while _truthy((i < k)):
            size = (f.w if _truthy(vertical) else f.h)
            wd = (size * uniform(0.06, 0.18))
            p = uniform(0, size)
            col = (c2 if _truthy((random() < 0.65)) else c3)
            op = (' opacity="' + _s(f2(uniform(0.45, 0.7))) + '"')
            f.add((S.rect((p - (wd / 2)), 0, wd, f.h, col, op) if _truthy(vertical) else S.rect(0, (p - (wd / 2)), f.w, wd, col, op)))
            if _truthy((random() < 0.6)):
                tw = (wd * 0.12)
                q = _add(p, (wd * uniform(0.6, 1.2)))
                f.add((S.rect(q, 0, tw, f.h, c3) if _truthy(vertical) else S.rect(0, q, f.w, tw, c3)))
            i = (i + 1)
    fsc.center(uniform(0.35, 0.5))
    f.symbolChance = (f.symbolChance * 0.4)
L['tartan'] = _L_tartan


def _L_gyronny(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    n = choice([8, 8, 12, 16])
    cx = (f.w / 2)
    cy = (f.h / 2)
    R = f.w
    off = (0 if _truthy((random() < 0.5)) else (math.pi / n))
    i = 0
    while _truthy((i < n)):
        a1 = _add(off, (((2 * math.pi) * i) / n))
        a2 = _add(off, (((2 * math.pi) * _add(i, 1)) / n))
        f.add(S.poly([[cx, cy], [_add(cx, (R * math.cos(a1))), _add(cy, (R * math.sin(a1)))], [_add(cx, (R * math.cos(a2))), _add(cy, (R * math.sin(a2)))]], (c2 if _truthy(_mod(i, 2)) else c1)))
        i = (i + 1)
    if _truthy((random() < 0.5)):
        r = (f.h * uniform(0.18, 0.28))
        f.add(S.circle(cx, cy, r, f.color()))
        fsc.center(((r / f.h) * 1.3))
    else:
        fsc.center(uniform(0.3, 0.45))
    f.symbolChance = (f.symbolChance * 1.2)
L['gyronny'] = _L_gyronny


def _L_ring_field(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    r = (f.h * uniform(0.3, 0.42))
    sw = (f.h * uniform(0.05, 0.12))
    f.add(('<circle cx="' + _s((f.w / 2)) + '" cy="' + _s((f.h / 2)) + '" r="' + _s(f2(r)) + '" fill="none" stroke="' + _s(c) + '" stroke-width="' + _s(f2(sw)) + '"/>'))
    fsc.center((((r - sw) / f.h) * uniform(1.1, 1.5)))
    f.symbolChance = (f.symbolChance * 1.6)
L['ring_field'] = _L_ring_field


def _L_stepped_division(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    f.add(S.rect(0, 0, f.w, f.h, c1))
    k = randint(3, 7)
    sx = (f.w / k)
    sy = (f.h / k)
    pts = [[0, f.h]]
    i = 0
    while _truthy((i < k)):
        _push(pts, [(i * sx), (f.h - (i * sy))], [(_add(i, 1) * sx), (f.h - (i * sy))])
        i = (i + 1)
    _push(pts, [f.w, (f.h - (k * sy))], [f.w, f.h])
    flip = (random() < 0.4)
    def _fn3(_p0=None, *_r):
        x, y = _unpack(_p0, 2)
        return [(f.w - x), y]
    f.add(S.poly((_map(pts, _fn3) if _truthy(flip) else pts), c2))
    if _truthy(flip):
        fsc.at((f.w - (f.h * 0.22)), (f.h * 0.22), uniform(0.22, 0.3))
    else:
        fsc.canton_small(uniform(0.22, 0.3), [0.22, 0.22])
    f.symbolChance = (f.symbolChance * 1.1)
L['stepped_division'] = _L_stepped_division


def _L_pallets(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    c2 = (f.color() if _truthy((random() < f.complexity)) else c)
    n = choice([2, 3, 3, 4])
    bw = (f.w * uniform(0.05, 0.09))
    gap = (bw * uniform(0.6, 1.4))
    total = ((n * bw) + ((n - 1) * gap))
    x0 = ((f.w - total) / 2)
    i = 0
    while _truthy((i < n)):
        f.add(S.rect(_add(x0, (i * _add(bw, gap))), 0, bw, f.h, (c2 if _truthy(_mod(i, 2)) else c)))
        i = (i + 1)
    fsc.default_canton_small_variations(uniform(0.25, 0.35), 0.25)
    f.symbolChance = (f.symbolChance * 0.7)
L['pallets'] = _L_pallets


def _L_half_disc_hoist(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    r = (f.h * uniform(0.3, 0.48))
    if _truthy((random() < (f.complexFactor * 1.5))):
        f.add(S.circle(0, (f.h / 2), _add(r, (f.h * uniform(0.05, 0.09))), f.color()))
    f.add(S.circle(0, (f.h / 2), r, c))
    fsc.at((r * 0.42), (f.h / 2), ((r / f.h) * 0.75))
    f.symbolChance = (f.symbolChance * 1.2)
L['half_disc_hoist'] = _L_half_disc_hoist


def _L_lozenge_band(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    c2 = (f.color() if _truthy((random() < f.complexity)) else c)
    n = randint(3, 7)
    dw = (f.w / n)
    dh = (f.h * uniform(0.3, 0.55))
    i = 0
    while _truthy((i < n)):
        x = (i * dw)
        f.add(S.poly([[x, (f.h / 2)], [_add(x, (dw / 2)), ((f.h / 2) - (dh / 2))], [_add(x, dw), (f.h / 2)], [_add(x, (dw / 2)), ((f.h / 2) + (dh / 2))]], (c2 if _truthy(_mod(i, 2)) else c)))
        i = (i + 1)
    if _truthy((_mod(n, 2) == 1)):
        fsc.center(((dh / f.h) * 0.55))
        f.symbolChance = (f.symbolChance * 0.8)
    else:
        f.symbolChance = 0
L['lozenge_band'] = _L_lozenge_band


def _L_corners(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    c2 = (f.color() if _truthy((random() < f.complexity)) else c)
    s = (f.h * uniform(0.25, 0.5))
    f.add(S.poly([[0, 0], [s, 0], [0, s]], c))
    f.add(S.poly([[f.w, f.h], [(f.w - s), f.h], [f.w, (f.h - s)]], c))
    f.add(S.poly([[f.w, 0], [(f.w - s), 0], [f.w, s]], c2))
    f.add(S.poly([[0, f.h], [s, f.h], [0, (f.h - s)]], c2))
    fsc.center(uniform(0.4, 0.6))
    f.symbolChance = (f.symbolChance * 1.5)
L['corners'] = _L_corners

SHAPE_BASES = ['unicolor', 'bicolor_horizontal', 'tricolor_horizontal', 'tricolor_vertical', 'stripes_horizontal', 'quarterly', 'diagonal_tricolor', 'nordic_cross_quartered']

def shapeBase(f=None, fsc=None, bases=SHAPE_BASES, *_r):
    b = choice(bases)
    _ix(L, b)(f, fsc)
    return b


def P(pts=None, *_r):
    return (_s((_s('M') + _s(_join(_map(pts, (lambda p=None, *_r: _add((_s(f2(_ix(p, 0))) + _s(',')), f2(_ix(p, 1))))), ' L')))) + _s(' z'))


def _L_swallowtail(f=None, fsc=None, *_r):
    shapeBase(f, fsc)
    d = (f.w * uniform(0.15, 0.3))
    f.clipD = P([[0, 0], [f.w, 0], [(f.w - d), (f.h / 2)], [f.w, f.h], [0, f.h]])
    fsc.center_left(uniform(0.35, 0.5), 0.4)
L['swallowtail'] = _L_swallowtail


def _L_tongued_swallowtail(f=None, fsc=None, *_r):
    shapeBase(f, fsc)
    d = (f.w * uniform(0.18, 0.3))
    a = uniform(0.3, 0.38)
    f.clipD = P([[0, 0], [f.w, 0], [(f.w - d), (f.h * a)], [f.w, (f.h * a)], [f.w, (f.h * (1 - a))], [(f.w - d), (f.h * (1 - a))], [f.w, f.h], [0, f.h]])
    fsc.center_left(uniform(0.35, 0.5), 0.38)
L['tongued_swallowtail'] = _L_tongued_swallowtail


def _L_pennant(f=None, fsc=None, *_r):
    shapeBase(f, fsc, ['unicolor', 'bicolor_horizontal', 'tricolor_horizontal', 'tricolor_vertical', 'stripes_horizontal'])
    f.clipD = P([[0, 0], [f.w, (f.h / 2)], [0, f.h]])
    fsc.center_left(uniform(0.28, 0.38), 0.22)
L['pennant'] = _L_pennant


def _L_burgee(f=None, fsc=None, *_r):
    shapeBase(f, fsc)
    d = (f.w * uniform(0.18, 0.3))
    t = uniform(0.12, 0.2)
    f.clipD = P([[0, 0], [f.w, (f.h * t)], [(f.w - d), (f.h / 2)], [f.w, (f.h * (1 - t))], [0, f.h]])
    fsc.center_left(uniform(0.3, 0.42), 0.27)
L['burgee'] = _L_burgee


def _L_double_pennon(f=None, fsc=None, *_r):
    shapeBase(f, fsc, ['unicolor', 'unicolor', 'bicolor_horizontal'])
    w1 = (f.w * uniform(0.62, 0.72))
    w2 = (f.w * uniform(0.62, 0.72))
    f.clipD = P([[0, 0], [w1, (f.h * 0.47)], [(w1 * 0.45), (f.h * 0.47)], [w2, f.h], [0, f.h]])
    if _truthy((random() < 0.6)):
        s = uniform(0.18, 0.24)
        f.symbols = [JSObj({'x': (f.w * 0.15), 'y': (f.h * 0.27), 'size': (s * f.h)}), JSObj({'x': (f.w * 0.17), 'y': (f.h * 0.75), 'size': (s * f.h)})]
        groupSymbols(f, ('diff' if _truthy((random() < 0.65)) else 'same'))
        f.symbolChance = 0.9
    else:
        fsc.center_left(uniform(0.25, 0.32), 0.18)
L['double_pennon'] = _L_double_pennon


def _L_tailed_fly(f=None, fsc=None, *_r):
    shapeBase(f, fsc)
    d = (f.w * uniform(0.12, 0.22))
    n = choice([2, 3, 3, 4])
    pts = [[0, 0], [(f.w - d), 0]]
    i = 0
    while _truthy((i < n)):
        _push(pts, [f.w, ((f.h * _add(i, 0.5)) / n)], [(f.w - d), ((f.h * _add(i, 1)) / n)])
        i = (i + 1)
    _push(pts, [0, f.h])
    f.clipD = P(pts)
    fsc.center_left(uniform(0.35, 0.5), 0.42)
L['tailed_fly'] = _L_tailed_fly


def _L_rounded_flag(f=None, fsc=None, *_r):
    shapeBase(f, fsc)
    r = (f.h * uniform(0.08, 0.22))
    f.clipD = _rereplace(('M' + _s(r) + ',0 H' + _s((f.w - r)) + ' A' + _s(r) + ',' + _s(r) + ' 0 0 1 ' + _s(f.w) + ',' + _s(r) + ' V' + _s((f.h - r)) + ' A' + _s(r) + ',' + _s(r) + ' 0 0 1 ' + _s((f.w - r)) + ',' + _s(f.h) + ' H' + _s(r) + ' A' + _s(r) + ',' + _s(r) + ' 0 0 1 0,' + _s((f.h - r)) + ' V' + _s(r) + ' A' + _s(r) + ',' + _s(r) + ' 0 0 1 ' + _s(r) + ',0 Z'), '(\\d+\\.\\d{3,})', 'g', (lambda m=None, *_r: f2(_num(m))))
L['rounded_flag'] = _L_rounded_flag


def _L_square_flag(f=None, fsc=None, *_r):
    x0 = ((f.w - f.h) / 2)
    shapeBase(f, fsc, ['unicolor', 'unicolor', 'bicolor_horizontal', 'tricolor_horizontal', 'stripes_horizontal'])
    if _truthy((random() < 0.35)):
        c = f.color()
        t = (f.h * uniform(0.16, 0.22))
        len_ = (f.h * uniform(0.55, 0.65))
        f.add(S.rect(((f.w / 2) - (t / 2)), ((f.h / 2) - (len_ / 2)), t, len_, c))
        f.add(S.rect(((f.w / 2) - (len_ / 2)), ((f.h / 2) - (t / 2)), len_, t, c))
        f.symbolChance = 0
    else:
        fsc.center(uniform(0.4, 0.6))
    f.clipD = P([[x0, 0], [_add(x0, f.h), 0], [_add(x0, f.h), f.h], [x0, f.h]])
L['square_flag'] = _L_square_flag


def _L_hoist_band_bicolor(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    bw = (f.w * uniform(0.25, 0.4))
    f.add(S.rect(0, 0, f.w, (f.h / 2), c1))
    f.add(S.rect(0, (f.h / 2), f.w, (f.h / 2), c2))
    f.add(S.rect(0, 0, bw, f.h, c3))
    fsc.center_left(uniform(0.25, 0.35), ((bw / 2) / f.w))
    f.symbolChance = (f.symbolChance * 0.9)
L['hoist_band_bicolor'] = _L_hoist_band_bicolor


def _L_canton_block(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    cw = (f.w * uniform(0.4, 0.5))
    ch = (f.h * uniform(0.45, 0.55))
    f.add(S.rect(0, 0, cw, ch, c))
    fsc.at((cw / 2), (ch / 2), ((ch / f.h) * uniform(0.55, 0.75)))
    f.symbolChance = (f.symbolChance * 1.6)
L['canton_block'] = _L_canton_block


def _L_canton_fly(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    cw = (f.w * uniform(0.3, 0.45))
    ch = (f.h * uniform(0.4, 0.5))
    f.add(S.rect((f.w - cw), 0, cw, ch, c))
    fsc.at((f.w - (cw / 2)), (ch / 2), ((ch / f.h) * uniform(0.55, 0.75)))
    f.symbolChance = (f.symbolChance * 1.5)
L['canton_fly'] = _L_canton_fly


def _L_greek_style(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    n = choice([5, 7, 9, 9, 11])
    sh = (f.h / n)
    i = 0
    while _truthy((i < n)):
        f.add(S.rect(0, (i * sh), f.w, _add(sh, 0.3), (c2 if _truthy(_mod(i, 2)) else c1)))
        i = (i + 1)
    k = math.ceil((n / 2))
    side = (k * sh)
    t = sh
    f.add(S.rect(0, 0, side, side, c1))
    f.add(S.rect(((side / 2) - (t / 2)), 0, t, side, c2))
    f.add(S.rect(0, ((side / 2) - (t / 2)), side, t, c2))
    f.symbolChance = 0
L['greek_style'] = _L_greek_style


def _L_nordic_cross_fly(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    t = (f.h * uniform(0.12, 0.22))
    x0 = (f.w - (f.h / 2))
    if _truthy((random() < f.complexFactor)):
        cf = f.color()
        tf = (t * uniform(1.4, 1.8))
        f.add(S.rect((x0 - (tf / 2)), 0, tf, f.h, cf))
        f.add(S.rect(0, ((f.h / 2) - (tf / 2)), f.w, tf, cf))
    f.add(S.rect((x0 - (t / 2)), 0, t, f.h, c))
    f.add(S.rect(0, ((f.h / 2) - (t / 2)), f.w, t, c))
    fsc.center_left(uniform(0.3, 0.45), (((x0 - t) / 2) / f.w))
    f.symbolChance = (f.symbolChance * 0.7)
L['nordic_cross_fly'] = _L_nordic_cross_fly


def _L_counterchanged(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    r = (f.h * uniform(0.25, 0.38))
    cx = (f.w / 2)
    cy = (f.h / 2)
    vertical = (random() < 0.6)
    if _truthy(vertical):
        f.add(S.rect(0, 0, (f.w / 2), f.h, c1))
        f.add(S.rect((f.w / 2), 0, (f.w / 2), f.h, c2))
        f.add(S.path(('M' + _s(cx) + ',' + _s(f2((cy - r))) + ' A' + _s(f2(r)) + ',' + _s(f2(r)) + ' 0 0 0 ' + _s(cx) + ',' + _s(f2(_add(cy, r))) + ' Z'), c2))
        f.add(S.path(('M' + _s(cx) + ',' + _s(f2((cy - r))) + ' A' + _s(f2(r)) + ',' + _s(f2(r)) + ' 0 0 1 ' + _s(cx) + ',' + _s(f2(_add(cy, r))) + ' Z'), c1))
    else:
        f.add(S.rect(0, 0, f.w, (f.h / 2), c1))
        f.add(S.rect(0, (f.h / 2), f.w, (f.h / 2), c2))
        f.add(S.path(('M' + _s(f2((cx - r))) + ',' + _s(cy) + ' A' + _s(f2(r)) + ',' + _s(f2(r)) + ' 0 0 1 ' + _s(f2(_add(cx, r))) + ',' + _s(cy) + ' Z'), c2))
        f.add(S.path(('M' + _s(f2((cx - r))) + ',' + _s(cy) + ' A' + _s(f2(r)) + ',' + _s(f2(r)) + ' 0 0 0 ' + _s(f2(_add(cx, r))) + ',' + _s(cy) + ' Z'), c1))
    f.symbolChance = 0
L['counterchanged'] = _L_counterchanged


def _L_split_disc(f=None, fsc=None, *_r):
    base(f, fsc)
    c1 = f.color()
    c2 = f.color()
    r = (f.h * uniform(0.25, 0.38))
    cx = (f.w / 2)
    cy = (f.h / 2)
    a = uniform((-30), 30)
    t = (' transform="rotate(' + _s(f2(a)) + ', ' + _s(cx) + ', ' + _s(cy) + ')"')
    f.add(S.path(('M' + _s(f2((cx - r))) + ',' + _s(cy) + ' A' + _s(f2(r)) + ',' + _s(f2(r)) + ' 0 0 1 ' + _s(f2(_add(cx, r))) + ',' + _s(cy) + ' Z'), c1, t))
    f.add(S.path(('M' + _s(f2((cx - r))) + ',' + _s(cy) + ' A' + _s(f2(r)) + ',' + _s(f2(r)) + ' 0 0 0 ' + _s(f2(_add(cx, r))) + ',' + _s(cy) + ' Z'), c2, t))
    f.symbolChance = 0
L['split_disc'] = _L_split_disc


def _L_quadrant_corner(f=None, fsc=None, *_r):
    base(f, fsc)
    r = (f.h * uniform(0.5, 0.85))
    if _truthy((random() < (f.complexFactor * 2))):
        f.add(S.circle(0, 0, (r * uniform(1.15, 1.3)), f.color()))
    f.add(S.circle(0, 0, r, f.color()))
    fsc.at((r * 0.36), (r * 0.36), ((r / f.h) * 0.42))
    f.symbolChance = (f.symbolChance * 1.3)
L['quadrant_corner'] = _L_quadrant_corner


def _L_harlequin(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    f.add(S.rect(0, 0, f.w, f.h, c1))
    nx = randint(3, 8)
    ny = choice([2, 3, 4])
    sx = (f.w / nx)
    sy = (f.h / ny)
    i = 0
    while _truthy((i < nx)):
        j = 0
        while _truthy((j < ny)):
            x = (i * sx)
            y = (j * sy)
            f.add(S.poly([[_add(x, (sx / 2)), y], [_add(x, sx), _add(y, (sy / 2))], [_add(x, (sx / 2)), _add(y, sy)], [x, _add(y, (sy / 2))]], c2))
            j = (j + 1)
        i = (i + 1)
    fsc.center(uniform(0.3, 0.45))
    f.symbolChance = (f.symbolChance * 0.5)
L['harlequin'] = _L_harlequin


def _L_nested_diamonds(f=None, fsc=None, *_r):
    f.setAlternating(3)
    c0 = f.color()
    n = randint(2, 5)
    f.add(S.rect(0, 0, f.w, f.h, c0))
    i = 0
    while _truthy((i < n)):
        k = (1 - (i / _add(n, 0.6)))
        f.add(S.poly([[(f.w / 2), ((f.h / 2) - ((k * f.h) / 2))], [((f.w / 2) + ((k * f.w) / 2)), (f.h / 2)], [(f.w / 2), ((f.h / 2) + ((k * f.h) / 2))], [((f.w / 2) - ((k * f.w) / 2)), (f.h / 2)]], f.color()))
        i = (i + 1)
    fsc.center(uniform(0.25, 0.35))
    f.symbolChance = (f.symbolChance * 1.3)
L['nested_diamonds'] = _L_nested_diamonds


def _L_bordure_indented(f=None, fsc=None, *_r):
    cb = f.color()
    cf = f.color()
    m = (f.h * uniform(0.1, 0.16))
    tooth = (m * uniform(0.6, 0.9))
    f.add(S.rect(0, 0, f.w, f.h, cb))
    x0 = m
    y0 = m
    x1 = (f.w - m)
    y1 = (f.h - m)
    pts = []
    nx = _jsmax(4, _jsround(((x1 - x0) / (tooth * 1.6))))
    ny = _jsmax(3, _jsround(((y1 - y0) / (tooth * 1.6))))
    i = 0
    while _truthy((i < nx)):
        _push(pts, [_add(x0, (((x1 - x0) * i) / nx)), y0], [_add(x0, (((x1 - x0) * _add(i, 0.5)) / nx)), (y0 - (tooth * 0.7))])
        i = (i + 1)
    j = 0
    while _truthy((j < ny)):
        _push(pts, [x1, _add(y0, (((y1 - y0) * j) / ny))], [_add(x1, (tooth * 0.7)), _add(y0, (((y1 - y0) * _add(j, 0.5)) / ny))])
        j = (j + 1)
    i_2 = nx
    while _truthy((i_2 > 0)):
        _push(pts, [_add(x0, (((x1 - x0) * i_2) / nx)), y1], [_add(x0, (((x1 - x0) * (i_2 - 0.5)) / nx)), _add(y1, (tooth * 0.7))])
        i_2 = (i_2 - 1)
    j_2 = ny
    while _truthy((j_2 > 0)):
        _push(pts, [x0, _add(y0, (((y1 - y0) * j_2) / ny))], [(x0 - (tooth * 0.7)), _add(y0, (((y1 - y0) * (j_2 - 0.5)) / ny))])
        j_2 = (j_2 - 1)
    f.add(S.poly(pts, cf))
    fsc.center(uniform(0.4, 0.55))
    f.symbolChance = (f.symbolChance * 1.5)
L['bordure_indented'] = _L_bordure_indented


def _L_fringed(f=None, fsc=None, *_r):
    shapeBase(f, fsc)
    gold = f.colorFrom('yellow')
    fw = (f.w * uniform(0.05, 0.08))
    x0 = (f.w - fw)
    f.add(S.rect(x0, 0, fw, f.h, gold))
    dark = mix(gold, '#000000', 0.35)
    n = _jsround((f.h / 2.2))
    i = 0
    while _truthy((i < n)):
        f.add(S.line(_add(x0, (fw * 0.15)), ((_add(i, 0.5) * f.h) / n), f.w, ((_add(i, 0.5) * f.h) / n), dark, 0.45))
        i = (i + 1)
    f.add(S.rect((x0 - 1.2), 0, 1.6, f.h, dark))
L['fringed'] = _L_fringed


def _L_pinwheel(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    cx = (f.w / 2)
    cy = (f.h / 2)
    ring = [[0, 0], [cx, 0], [f.w, 0], [f.w, cy], [f.w, f.h], [cx, f.h], [0, f.h], [0, cy]]
    i = 0
    while _truthy((i < 8)):
        f.add(S.poly([[cx, cy], _ix(ring, i), _ix(ring, _mod(_add(i, 1), 8))], (c2 if _truthy(_mod(i, 2)) else c1)))
        i = (i + 1)
    fsc.center(uniform(0.3, 0.45))
    f.symbolChance = (f.symbolChance * 1.1)
L['pinwheel'] = _L_pinwheel


def _L_big_arrow(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    sh = (f.h * uniform(0.25, 0.4))
    hx = (f.w * uniform(0.55, 0.7))
    hh = (f.h * uniform(0.75, 1.0))
    f.add(S.poly([[0, ((f.h / 2) - (sh / 2))], [hx, ((f.h / 2) - (sh / 2))], [hx, ((f.h / 2) - (hh / 2))], [f.w, (f.h / 2)], [hx, ((f.h / 2) + (hh / 2))], [hx, ((f.h / 2) + (sh / 2))], [0, ((f.h / 2) + (sh / 2))]], c))
    fsc.center_left(((sh / f.h) * 0.75), 0.18)
    f.symbolChance = (f.symbolChance * 0.9)
L['big_arrow'] = _L_big_arrow


def _L_thai_bands(f=None, fsc=None, *_r):
    a = f.color()
    b = f.color()
    c = f.color()
    u = (f.h / 6)
    for _it4 in list([[0, 1, a], [1, 1, b], [2, 2, c], [4, 1, b], [5, 1, a]]):
        y, k, col = _unpack(_it4, 3)
        f.add(S.rect(0, (y * u), f.w, ((k * u) + 0.3), col))
    fsc.center(uniform(0.25, 0.32))
    f.symbolChance = (f.symbolChance * 0.9)
L['thai_bands'] = _L_thai_bands


def _L_saltire_quartered(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    cx = (f.w / 2)
    cy = (f.h / 2)
    f.add(S.path(('M0,0 L' + _s(f.w) + ',0 L' + _s(cx) + ',' + _s(cy) + ' z M0,' + _s(f.h) + ' L' + _s(f.w) + ',' + _s(f.h) + ' L' + _s(cx) + ',' + _s(cy) + ' z'), c1))
    f.add(S.path(('M0,0 L0,' + _s(f.h) + ' L' + _s(cx) + ',' + _s(cy) + ' z M' + _s(f.w) + ',0 L' + _s(f.w) + ',' + _s(f.h) + ' L' + _s(cx) + ',' + _s(cy) + ' z'), c2))
    wd = (f.h * uniform(0.12, 0.2))
    f.add(S.line((-10), (((-10) * f.h) / f.w), (f.w + 10), (f.h + ((10 * f.h) / f.w)), c3, wd))
    f.add(S.line((-10), (f.h + ((10 * f.h) / f.w)), (f.w + 10), (((-10) * f.h) / f.w), c3, wd))
    f.symbolChance = 0
L['saltire_quartered'] = _L_saltire_quartered


def _L_wavy_hoist(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    x0 = (f.w * uniform(0.22, 0.35))
    amp = (f.w * uniform(0.02, 0.05))
    k = randint(2, 5)
    pts = [[0, 0]]
    s = 0
    while _truthy((s <= 40)):
        y = ((s * f.h) / 40)
        _push(pts, [_add(x0, (amp * math.sin(((((2 * math.pi) * k) * y) / f.h)))), y])
        s = (s + 1)
    _push(pts, [0, f.h])
    f.add(S.poly(pts, c))
    fsc.center_right(uniform(0.4, 0.55), ((_add(x0, f.w) / 2) / f.w))
    f.symbolChance = (f.symbolChance * 1.3)
L['wavy_hoist'] = _L_wavy_hoist


def _L_sunburst_disc(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    r = (f.h * uniform(0.16, 0.24))
    n = randrange(12, 33, 2)
    R = (r * uniform(1.6, 2.1))
    cx = (f.w / 2)
    cy = (f.h / 2)
    rays = ''
    i = 0
    while _truthy((i < n)):
        a = (((2 * math.pi) * i) / n)
        da = ((math.pi / n) * 0.45)
        rays = _add(rays, (_s(P([[_add(cx, ((r * 1.05) * math.cos((a - da)))), _add(cy, ((r * 1.05) * math.sin((a - da))))], [_add(cx, (R * math.cos(a))), _add(cy, (R * math.sin(a)))], [_add(cx, ((r * 1.05) * math.cos(_add(a, da)))), _add(cy, ((r * 1.05) * math.sin(_add(a, da))))]])) + _s(' ')))
        i = (i + 1)
    f.add(S.path(rays, c))
    f.add(S.circle(cx, cy, r, c))
    fsc.center(((r / f.h) * 1.3))
    f.symbolChance = (f.symbolChance * 0.6)
L['sunburst_disc'] = _L_sunburst_disc


def _L_corner_brackets(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    m = (f.h * uniform(0.08, 0.14))
    len_ = (f.h * uniform(0.18, 0.3))
    t = (f.h * uniform(0.03, 0.06))
    for _it5 in list([[m, m, 1, 1], [(f.w - m), m, (-1), 1], [m, (f.h - m), 1, (-1)], [(f.w - m), (f.h - m), (-1), (-1)]]):
        x, y, sx, sy = _unpack(_it5, 4)
        f.add(S.rect(_jsmin(x, _add(x, (sx * len_))), _jsmin(y, _add(y, (sy * t))), len_, t, c))
        f.add(S.rect(_jsmin(x, _add(x, (sx * t))), _jsmin(y, _add(y, (sy * len_))), t, len_, c))
    fsc.center(uniform(0.4, 0.6))
    f.symbolChance = (f.symbolChance * 1.5)
L['corner_brackets'] = _L_corner_brackets


def _L_mountain_range(f=None, fsc=None, *_r):
    sky = f.color()
    mt = f.color()
    f.add(S.rect(0, 0, f.w, f.h, sky))
    sun = (random() < 0.5)
    if _truthy(sun):
        f.add(S.circle((f.w * uniform(0.25, 0.75)), (f.h * uniform(0.25, 0.4)), (f.h * uniform(0.1, 0.16)), f.color()))
    def range_(yb=None, amp=None, col=None, *_r):
        n = randint(3, 6)
        pts = [[0, f.h], [0, yb]]
        i = 0
        while _truthy((i < n)):
            _push(pts, [(((_add(i, 0.5) * f.w) / n) + ((uniform((-0.15), 0.15) * f.w) / n)), (yb - (amp * uniform(0.5, 1)))])
            _push(pts, [((_add(i, 1) * f.w) / n), (yb - (amp * uniform(0, 0.25)))])
            i = (i + 1)
        _push(pts, [f.w, f.h])
        f.add(S.poly(pts, col))
    if _truthy((random() < 0.6)):
        range_((f.h * 0.62), (f.h * uniform(0.3, 0.45)), mix(mt, sky, 0.5))
    range_((f.h * 0.75), (f.h * uniform(0.3, 0.45)), mt)
    if _truthy(sun):
        f.symbolChance = 0
    else:
        fsc.canton_small(uniform(0.22, 0.3))
        f.symbolChance = (f.symbolChance * 0.9)
L['mountain_range'] = _L_mountain_range


def _L_skyline(f=None, fsc=None, *_r):
    sky = f.color()
    city = f.color()
    f.add(S.rect(0, 0, f.w, f.h, sky))
    moon = (random() < 0.5)
    if _truthy(moon):
        f.add(S.circle((f.w * uniform(0.6, 0.85)), (f.h * uniform(0.2, 0.32)), (f.h * uniform(0.07, 0.12)), f.color()))
    x = 0
    while _truthy((x < f.w)):
        bw = (f.w * uniform(0.04, 0.11))
        bh = (f.h * uniform(0.2, 0.6))
        f.add(S.rect(x, (f.h - bh), _add(bw, 0.3), bh, city))
        if _truthy((random() < 0.25)):
            f.add(S.rect(_add(x, (bw * 0.4)), ((f.h - bh) - (f.h * 0.08)), (bw * 0.15), (f.h * 0.08), city))
        x = _add(x, bw)
    f.add(S.rect(0, (f.h * 0.92), f.w, (f.h * 0.08), city))
    if _truthy(moon):
        f.symbolChance = 0
    else:
        fsc.canton_small(uniform(0.22, 0.3))
        f.symbolChance = (f.symbolChance * 0.9)
L['skyline'] = _L_skyline


def _L_barcode(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    f.add(S.rect(0, 0, f.w, f.h, c1))
    x0 = (f.w * 0.1)
    x1 = (f.w * 0.9)
    y0 = (f.h * uniform(0.1, 0.18))
    y1 = (f.h * (1 - uniform(0.1, 0.18)))
    u = ((x1 - x0) / 95)
    x = x0
    while _truthy((x < (x1 - u))):
        bw = (u * randint(1, 4))
        if _truthy((random() < 0.55)):
            f.add(S.rect(x, y0, _jsmin(bw, (x1 - x)), (y1 - y0), c2))
        x = _add(x, bw)
    f.symbolChance = 0
L['barcode'] = _L_barcode


def _L_glitch(f=None, fsc=None, *_r):
    b = choice(['tricolor_horizontal', 'tricolor_vertical', 'bicolor_horizontal', 'stripes_horizontal', 'diagonal_tricolor'])
    _ix(L, b)(f, fsc)
    cols = _slice(f.usedColors)
    k = randint(4, 10)
    i = 0
    while _truthy((i < k)):
        y = uniform(0, f.h)
        hh = (f.h * uniform(0.01, 0.07))
        x = (uniform((-0.2), 0.6) * f.w)
        f.add(S.rect(x, y, (f.w * uniform(0.3, 0.9)), hh, (f.color() if _truthy((random() < 0.25)) else choice(cols))))
        i = (i + 1)
    if _truthy((random() < 0.5)):
        y_2 = (uniform(0.2, 0.8) * f.h)
        f.add(S.rect(0, y_2, f.w, (f.h * 0.012), '#ff00ff', ' opacity="0.8"'))
        f.add(S.rect(0, _add(y_2, (f.h * 0.02)), f.w, (f.h * 0.012), '#00ffff', ' opacity="0.8"'))
    f.symbolChance = (f.symbolChance * 0.8)
L['glitch'] = _L_glitch


def _L_confetti(f=None, fsc=None, *_r):
    bg = f.color()
    cols = [f.color(), f.color(), f.color()]
    f.add(S.rect(0, 0, f.w, f.h, bg))
    n = randint(30, 80)
    i = 0
    while _truthy((i < n)):
        x = uniform(0, f.w)
        y = uniform(0, f.h)
        s = (f.h * uniform(0.02, 0.05))
        c = choice(cols)
        t = random()
        if _truthy((t < 0.4)):
            f.add(S.rect((x - s), (y - (s / 3)), (2 * s), (s * 0.66), c, (' transform="rotate(' + _s(f2(uniform(0, 180))) + ', ' + _s(f2(x)) + ', ' + _s(f2(y)) + ')"')))
        elif _truthy((t < 0.7)):
            f.add(S.circle(x, y, (s * 0.6), c))
        else:
            f.add(S.poly([[x, (y - s)], [_add(x, s), _add(y, (s * 0.7))], [(x - s), _add(y, (s * 0.7))]], c))
        i = (i + 1)
    fsc.center(uniform(0.4, 0.55))
    f.symbolChance = (f.symbolChance * 0.5)
L['confetti'] = _L_confetti


def _L_halftone(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    f.add(S.rect(0, 0, f.w, f.h, c1))
    nx = randint(12, 24)
    step = (f.w / nx)
    ny = (math.ceil((f.h / step)) + 1)
    mode = choice(['x', 'x', 'radial', 'diag'])
    cx = choice([0, f.w])
    cy = choice([0, f.h])
    maxD = math.hypot(f.w, f.h)
    i = 0
    while _truthy((i <= nx)):
        j = 0
        while _truthy((j <= ny)):
            x = _add((i * step), ((step / 2) if _truthy(_mod(j, 2)) else 0))
            y = ((j * step) * 0.866)
            t = ((x / f.w) if _truthy((mode == 'x')) else ((((x / f.w) + (y / f.h)) / 2) if _truthy((mode == 'diag')) else (1 - (math.hypot((x - cx), (y - cy)) / maxD))))
            t = _jsmax(0, _jsmin(1, t))
            r = ((step * 0.62) * t)
            if _truthy((r > 0.25)):
                f.add(S.circle(x, y, r, c2))
            j = (j + 1)
        i = (i + 1)
    f.symbolChance = (f.symbolChance * 0.4)
    fsc.center(uniform(0.35, 0.5))
L['halftone'] = _L_halftone


def _L_moire(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    f.add(S.rect(0, 0, f.w, f.h, c1))
    step = (f.h * uniform(0.035, 0.055))
    sw = (step * 0.45)
    centers = [[(f.w * uniform(0.3, 0.45)), (f.h * uniform(0.35, 0.65))], [(f.w * uniform(0.55, 0.7)), (f.h * uniform(0.35, 0.65))]]
    for _it6 in list(centers):
        x, y = _unpack(_it6, 2)
        r = step
        while _truthy((r < f.w)):
            f.add(('<circle cx="' + _s(f2(x)) + '" cy="' + _s(f2(y)) + '" r="' + _s(f2(r)) + '" fill="none" stroke="' + _s(c2) + '" stroke-width="' + _s(f2(sw)) + '"/>'))
            r = _add(r, step)
    f.symbolChance = 0
L['moire'] = _L_moire


def _L_swirl(f=None, fsc=None, *_r):
    n = choice([3, 4, 5, 6, 8])
    c1 = f.color()
    c2 = f.color()
    c3 = (f.color() if _truthy((random() < f.complexity)) else c1)
    cols = ([c1, c2, c3] if _truthy(_mod(n, 2)) else [c1, c2])
    cx = (f.w / 2)
    cy = (f.h / 2)
    R = f.w
    twist = (uniform(0.012, 0.03) * choice([(-1), 1]))
    def edge(a0=None, *_r):
        pts = []
        r = 0
        while _truthy((r <= R)):
            _push(pts, [_add(cx, (r * math.cos(_add(a0, (twist * r))))), _add(cy, (r * math.sin(_add(a0, (twist * r)))))])
            r = _add(r, 3)
        return pts
    i = 0
    while _truthy((i < n)):
        a1 = (((2 * math.pi) * i) / n)
        a2 = (((2 * math.pi) * _add(i, 1)) / n)
        f.add(S.poly([*edge(a1), *_reverse(edge(a2))], _ix(cols, _mod(i, len(cols)))))
        i = (i + 1)
    fsc.center(uniform(0.25, 0.4))
    f.symbolChance = (f.symbolChance * 0.9)
L['swirl'] = _L_swirl


def _L_brushstroke(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    y0 = (f.h * uniform(0.35, 0.65))
    th = (f.h * uniform(0.15, 0.3))
    amp = (f.h * uniform(0.03, 0.1))
    top = []
    bot = []
    steps = 60
    ph = uniform(0, 6)
    s = 0
    while _truthy((s <= steps)):
        x = (f.w * ((-0.02) + ((1.04 * s) / steps)))
        mid = _add(y0, (amp * math.sin(_add(ph, (((s / steps) * math.pi) * 2)))))
        taper = _jsmin(1, (s / 6), ((steps - s) / 4))
        _push(top, [x, ((mid - ((th / 2) * taper)) + uniform((-0.8), 0.8))])
        _push(bot, [x, _add(_add(mid, ((th / 2) * taper)), uniform((-0.8), 0.8))])
        s = (s + 1)
    f.add(S.poly([*top, *_reverse(bot)], c))
    k = 0
    while _truthy((k < 3)):
        yy = _add(y0, uniform(((-th) / 2), (th / 2)))
        x1 = (uniform(0.55, 0.9) * f.w)
        f.add(S.line(x1, yy, _add(x1, (f.w * uniform(0.05, 0.12))), _add(yy, uniform((-2), 2)), c, (f.h * 0.012), ' stroke-linecap="round"'))
        k = (k + 1)
    fsc.canton_small(uniform(0.22, 0.3))
    f.symbolChance = (f.symbolChance * 0.9)
L['brushstroke'] = _L_brushstroke


def _L_torn_division(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    vertical = (random() < 0.5)
    f.add(S.rect(0, 0, f.w, f.h, c1))
    pts = []
    if _truthy(vertical):
        x = (f.w * uniform(0.4, 0.6))
        _push(pts, [f.w, 0], [x, 0])
        y = 0
        while _truthy((y <= f.h)):
            x = _add(x, uniform((-2.2), 2.2))
            _push(pts, [x, y])
            y = _add(y, 2.5)
        _push(pts, [x, f.h], [f.w, f.h])
        fsc.center_left(uniform(0.3, 0.42), 0.25)
    else:
        y_2 = (f.h * uniform(0.4, 0.6))
        _push(pts, [0, f.h], [0, y_2])
        x_2 = 0
        while _truthy((x_2 <= f.w)):
            y_2 = _add(y_2, uniform((-1.8), 1.8))
            _push(pts, [x_2, y_2])
            x_2 = _add(x_2, 2.5)
        _push(pts, [f.w, y_2], [f.w, f.h])
        fsc.center_up(uniform(0.25, 0.35), 0.24)
    f.add(S.poly(pts, c2))
    f.symbolChance = (f.symbolChance * 1.1)
L['torn_division'] = _L_torn_division


def _L_perspective_stripes(f=None, fsc=None, *_r):
    sky = f.color()
    f.add(S.rect(0, 0, f.w, f.h, sky))
    f.setAlternating(5)
    vx = (f.w * uniform(0.3, 0.7))
    vy = (f.h * uniform(0.3, 0.5))
    n = randrange(8, 20, 2)
    span = (f.w * 3)
    i = 0
    while _truthy((i < n)):
        x1 = ((vx - (span / 2)) + ((span * i) / n))
        x2 = ((vx - (span / 2)) + ((span * _add(i, 1)) / n))
        f.add(S.poly([[vx, vy], [x1, f.h], [x2, f.h]], f.color()))
        i = (i + 1)
    f.stopAlternating()
    fsc.center_up(uniform(0.2, 0.28), ((vy / f.h) / 2))
    f.symbolChance = (f.symbolChance * 0.7)
L['perspective_stripes'] = _L_perspective_stripes


def _L_tumbling_blocks(f=None, fsc=None, *_r):
    base3 = f.color()
    mode = (random() < 0.5)
    c1 = (mix(base3, '#ffffff', 0.45) if _truthy(mode) else f.color())
    c2 = base3
    c3 = (mix(base3, '#000000', 0.45) if _truthy(mode) else f.color())
    s = (f.h * uniform(0.1, 0.18))
    dx = (s * math.sqrt(3))
    dy = (s * 1.5)
    def V(cx=None, cy=None, a=None, *_r):
        return [_add(cx, (s * math.cos(((a * math.pi) / 180)))), _add(cy, (s * math.sin(((a * math.pi) / 180))))]
    j = (-1)
    while _truthy(((j * dy) < _add(f.h, s))):
        i = (-1)
        while _truthy(((i * dx) < _add(f.w, s))):
            cx = _add((i * dx), ((dx / 2) if _truthy(_mod(j, 2)) else 0))
            cy = (j * dy)
            f.add(S.poly([[cx, cy], V(cx, cy, 210), V(cx, cy, 270), V(cx, cy, 330)], c1))
            f.add(S.poly([[cx, cy], V(cx, cy, 330), V(cx, cy, 30), V(cx, cy, 90)], c3))
            f.add(S.poly([[cx, cy], V(cx, cy, 90), V(cx, cy, 150), V(cx, cy, 210)], c2))
            i = (i + 1)
        j = (j + 1)
    f.symbolChance = (f.symbolChance * 0.3)
    fsc.center(uniform(0.35, 0.5))
L['tumbling_blocks'] = _L_tumbling_blocks


def _L_honeycomb(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = (f.color() if _truthy((random() < f.complexity)) else c2)
    f.add(S.rect(0, 0, f.w, f.h, c1))
    s = (f.h * uniform(0.08, 0.14))
    dx = (s * math.sqrt(3))
    dy = (s * 1.5)
    k = uniform(0.82, 0.9)
    j = (-1)
    while _truthy(((j * dy) < _add(f.h, s))):
        i = (-1)
        while _truthy(((i * dx) < _add(f.w, s))):
            cx = _add((i * dx), ((dx / 2) if _truthy(_mod(j, 2)) else 0))
            cy = (j * dy)
            pts = []
            a = 30
            while _truthy((a < 390)):
                _push(pts, [_add(cx, ((s * k) * math.cos(((a * math.pi) / 180)))), _add(cy, ((s * k) * math.sin(((a * math.pi) / 180))))])
                a = _add(a, 60)
            f.add(S.poly(pts, (c3 if _truthy((_mod(_add(i, j), 3) == 0)) else c2)))
            i = (i + 1)
        j = (j + 1)
    fsc.center(uniform(0.35, 0.5))
    f.symbolChance = (f.symbolChance * 0.4)
L['honeycomb'] = _L_honeycomb


def _L_venn(f=None, fsc=None, *_r):
    bg = f.color()
    f.add(S.rect(0, 0, f.w, f.h, bg))
    n = (2 if _truthy((random() < 0.6)) else 3)
    r = (f.h * uniform(0.25, 0.33))
    op = (' opacity="' + _s(f2(uniform(0.65, 0.8))) + '"')
    if _truthy((n == 2)):
        d = (r * uniform(0.9, 1.3))
        f.add(S.circle(((f.w / 2) - (d / 2)), (f.h / 2), r, f.color(), op))
        f.add(S.circle(((f.w / 2) + (d / 2)), (f.h / 2), r, f.color(), op))
    else:
        d_2 = (r * 0.65)
        for a in list([(-90), 30, 150]):
            f.add(S.circle(((f.w / 2) + (d_2 * math.cos(((a * math.pi) / 180)))), (((f.h / 2) + 4) + (d_2 * math.sin(((a * math.pi) / 180)))), r, f.color(), op))
    fsc.center(uniform(0.15, 0.22))
    f.symbolChance = (f.symbolChance * 0.8)
L['venn'] = _L_venn


def _L_rays_from_point(f=None, fsc=None, *_r):
    f.setAlternating(5)
    px = (f.w * uniform(0.15, 0.85))
    py = (f.h * uniform(0.15, 0.85))
    n = randrange(12, 30, 2)
    R = (f.w * 2)
    off = uniform(0, math.pi)
    i = 0
    while _truthy((i < n)):
        a1 = _add(off, (((2 * math.pi) * i) / n))
        a2 = _add(off, (((2 * math.pi) * _add(i, 1)) / n))
        f.add(S.poly([[px, py], [_add(px, (R * math.cos(a1))), _add(py, (R * math.sin(a1)))], [_add(px, (R * math.cos(a2))), _add(py, (R * math.sin(a2)))]], f.color()))
        i = (i + 1)
    f.stopAlternating()
    if _truthy((random() < 0.6)):
        r = (f.h * uniform(0.08, 0.15))
        f.add(S.circle(px, py, r, f.color()))
        fsc.at(px, py, ((r / f.h) * 1.2))
    else:
        fsc.at(px, py, uniform(0.2, 0.3))
    f.symbolChance = (f.symbolChance * 0.7)
L['rays_from_point'] = _L_rays_from_point


def _L_ripples_hoist(f=None, fsc=None, *_r):
    f.setAlternating(5)
    cx, cy = _unpack(choice([[0, (f.h / 2)], [0, 0], [0, f.h], [f.w, f.h], [(f.w / 2), f.h]]), 2)
    n = randint(5, 12)
    R = math.hypot(f.w, f.h)
    step = (R / n)
    i = 0
    while _truthy((i < n)):
        f.add(S.circle(cx, cy, (R - (i * step)), f.color()))
        i = (i + 1)
    f.stopAlternating()
    fsc.default_canton_small_variations()
    f.symbolChance = (f.symbolChance * 0.4)
L['ripples_hoist'] = _L_ripples_hoist


def _L_maze_lines(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    f.add(S.rect(0, 0, f.w, f.h, c1))
    nx = randint(10, 22)
    s = (f.w / nx)
    ny = math.ceil((f.h / s))
    sw = (s * uniform(0.14, 0.26))
    d = ''
    i = 0
    while _truthy((i < nx)):
        j = 0
        while _truthy((j < ny)):
            x = (i * s)
            y = (j * s)
            d = _add(d, (('M' + _s(f2(x)) + ',' + _s(f2(y)) + ' L' + _s(f2(_add(x, s))) + ',' + _s(f2(_add(y, s))) + ' ') if _truthy((random() < 0.5)) else ('M' + _s(f2(_add(x, s))) + ',' + _s(f2(y)) + ' L' + _s(f2(x)) + ',' + _s(f2(_add(y, s))) + ' ')))
            j = (j + 1)
        i = (i + 1)
    f.add(S.stroke(d, c2, sw, ' stroke-linecap="square"'))
    f.symbolChance = 0
L['maze_lines'] = _L_maze_lines


def _L_random_bands(f=None, fsc=None, *_r):
    vertical = (random() < 0.4)
    size = (f.w if _truthy(vertical) else f.h)
    k = randint(3, 4)
    cols = []
    i = 0
    while _truthy((i < k)):
        _push(cols, f.color())
        i = (i + 1)
    p = 0
    last = None
    while _truthy((p < size)):
        bw = (size * uniform(0.03, 0.22))
        c = choice(cols)
        if _truthy((c == last)):
            c = _ix(cols, _mod(_add(_indexOf(cols, c), 1), k))
        last = c
        f.add((S.rect(p, 0, _add(bw, 0.3), f.h, c) if _truthy(vertical) else S.rect(0, p, f.w, _add(bw, 0.3), c)))
        p = _add(p, bw)
    fsc.center(uniform(0.35, 0.5))
    f.symbolChance = (f.symbolChance * 0.8)
L['random_bands'] = _L_random_bands


def _L_spiral(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    turns = uniform(2.5, 5)
    maxR = (f.h * uniform(0.38, 0.48))
    sw = ((maxR / turns) * uniform(0.35, 0.55))
    dir = choice([(-1), 1])
    pts = []
    t = 0
    while _truthy((t <= ((turns * 2) * math.pi))):
        r = ((maxR * t) / ((turns * 2) * math.pi))
        _push(pts, [((f.w / 2) + (r * math.cos((dir * t)))), ((f.h / 2) + (r * math.sin((dir * t))))])
        t = _add(t, 0.12)
    f.add(S.stroke((_s('M') + _s(_join(_map(pts, (lambda p=None, *_r: _add((_s(f2(_ix(p, 0))) + _s(',')), f2(_ix(p, 1))))), ' L'))), c, sw, ' stroke-linecap="round" stroke-linejoin="round"'))
    f.symbolChance = 0
L['spiral'] = _L_spiral


def _L_graph_paper(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    s = (f.h / randint(8, 16))
    major = choice([4, 5])
    f.add(S.rect(0, 0, f.w, f.h, c1))
    d1 = ''
    d2 = ''
    i = 0
    x = 0
    while _truthy((x <= f.w)):
        if _truthy(_mod(i, major)):
            d1 = _add(d1, ('M' + _s(f2(x)) + ',0 V' + _s(f.h) + ' '))
        else:
            d2 = _add(d2, ('M' + _s(f2(x)) + ',0 V' + _s(f.h) + ' '))
        i = (i + 1)
        x = _add(x, s)
    j = 0
    y = 0
    while _truthy((y <= f.h)):
        if _truthy(_mod(j, major)):
            d1 = _add(d1, ('M0,' + _s(f2(y)) + ' H' + _s(f.w) + ' '))
        else:
            d2 = _add(d2, ('M0,' + _s(f2(y)) + ' H' + _s(f.w) + ' '))
        j = (j + 1)
        y = _add(y, s)
    f.add(S.stroke(d1, c2, 0.35, ' opacity="0.7"'))
    f.add(S.stroke(d2, c2, 1.1))
    fsc.center(uniform(0.4, 0.6))
    f.symbolChance = (f.symbolChance * 1.4)
L['graph_paper'] = _L_graph_paper

D2R = (math.pi / 180)

def sym(x=None, y=None, sf=None, f=None, *_r):
    return JSObj({'x': x, 'y': y, 'size': (sf * f.originH)})


def clipped(f=None, d=None, inner=None, *_r):
    id_ = _add((_s('k') + _s(f.uid)), _tostring(math.floor((random() * 1e6)), 36))
    f.defs.push(('<clipPath id="' + _s(id_) + '"><path d="' + _s(d) + '"/></clipPath>'))
    f.add(('<g clip-path="url(#' + _s(id_) + ')">' + _s(_join(reextendClip(inner, d), '')) + '</g>'))


def shieldD(cx=None, top=None, sw=None, sh=None, *_r):
    l = (cx - (sw / 2))
    r = _add(cx, (sw / 2))
    mid = _add(top, (sh * 0.45))
    b = _add(top, sh)
    return ('M' + _s(f2(l)) + ',' + _s(f2(top)) + ' L' + _s(f2(r)) + ',' + _s(f2(top)) + ' L' + _s(f2(r)) + ',' + _s(f2(mid)) + ' C' + _s(f2(r)) + ',' + _s(f2(_add(top, (sh * 0.78)))) + ' ' + _s(f2(_add(cx, (sw * 0.2)))) + ',' + _s(f2(_add(top, (sh * 0.92)))) + ' ' + _s(f2(cx)) + ',' + _s(f2(b)) + ' C' + _s(f2((cx - (sw * 0.2)))) + ',' + _s(f2(_add(top, (sh * 0.92)))) + ' ' + _s(f2(l)) + ',' + _s(f2(_add(top, (sh * 0.78)))) + ' ' + _s(f2(l)) + ',' + _s(f2(mid)) + ' Z')


def zigzagPts(x0=None, x1=None, y=None, amp=None, n=None, up=(-1), *_r):
    pts = []
    i = 0
    while _truthy((i <= (2 * n))):
        _push(pts, [_add(x0, (((x1 - x0) * i) / (2 * n))), _add(y, ((up * amp) if _truthy(_mod(i, 2)) else 0))])
        i = (i + 1)
    return pts


def _L_paly_bendy(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    n = randint(4, 8)
    pw = (f.w / n)
    def pales(a=None, b=None, *_r):
        out = []
        i = 0
        while _truthy((i < n)):
            _push(out, S.rect((i * pw), 0, _add(pw, 0.3), f.h, (b if _truthy(_mod(i, 2)) else a)))
            i = (i + 1)
        return out
    for e in list(pales(c1, c2)):
        f.add(e)
    y1 = (f.h * uniform((-0.1), 0.3))
    y2 = (f.h * uniform(0.7, 1.1))
    flip = (random() < 0.4)
    d = (('M0,' + _s(f2(y2)) + ' L' + _s(f.w) + ',' + _s(f2(y1)) + ' L' + _s(f.w) + ',' + _s((f.h + 1)) + ' L0,' + _s((f.h + 1)) + ' z') if _truthy(flip) else ('M0,' + _s(f2(y1)) + ' L' + _s(f.w) + ',' + _s(f2(y2)) + ' L' + _s(f.w) + ',' + _s((f.h + 1)) + ' L0,' + _s((f.h + 1)) + ' z'))
    clipped(f, d, pales(c2, c1))
    if _truthy((random() < 0.5)):
        cb = f.color()
        sw = (f.h * 0.5)
        sh = (f.h * 0.62)
        top = (f.h * 0.18)
        f.add(S.path(shieldD((f.w / 2), (top - (f.h * 0.03)), _add(sw, (f.h * 0.06)), _add(sh, (f.h * 0.07))), cb))
        f.add(S.path(shieldD((f.w / 2), top, sw, sh), f.color()))
        fsc.at((f.w / 2), _add(top, (sh * 0.42)), 0.32)
        f.symbolChance = (f.symbolChance * 1.6)
    else:
        f.symbolChance = 0
L['paly_bendy'] = _L_paly_bendy


def _L_quarterly_patterned(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    c4 = f.color()
    qw = (f.w / 2)
    qh = (f.h / 2)
    n = randint(3, 6)
    for _it7 in list([[0, 0], [qw, qh]]):
        x, y = _unpack(_it7, 2)
        i = 0
        while _truthy((i < n)):
            f.add(S.rect(_add(x, ((i * qw) / n)), y, ((qw / n) + 0.3), qh, (c2 if _truthy(_mod(i, 2)) else c1)))
            i = (i + 1)
    for _it8 in list([[qw, 0], [0, qh]]):
        x_2, y_2 = _unpack(_it8, 2)
        f.add(S.rect(x_2, y_2, qw, qh, c3))
        t = (qh * 0.16)
        len_ = (qh * 0.8)
        cx = _add(x_2, (qw / 2))
        cy = _add(y_2, (qh / 2))
        f.add(S.rect((cx - (t / 2)), (cy - (len_ / 2)), t, len_, c4))
        f.add(S.rect((cx - (len_ / 2)), (cy - (t / 2)), len_, t, c4))
    f.symbolChance = 0
L['quarterly_patterned'] = _L_quarterly_patterned


def _L_escutcheon(f=None, fsc=None, *_r):
    if _truthy((f.layer2 == 'none')):
        _ix(L, choice(['unicolor', 'tricolor_vertical', 'stripes_horizontal', 'bicolor_horizontal', 'paly_bendy']))(f, fsc)
    cb = f.color()
    cf = f.color()
    sw = (f.h * uniform(0.45, 0.58))
    sh = (sw * 1.2)
    top = ((f.h - sh) / 2)
    f.add(S.path(shieldD((f.w / 2), (top - (f.h * 0.035)), _add(sw, (f.h * 0.07)), _add(sh, (f.h * 0.08))), cb))
    f.add(S.path(shieldD((f.w / 2), top, sw, sh), cf))
    f.symbols = [sym((f.w / 2), _add(top, (sh * 0.42)), ((sw / f.h) * 0.75), f)]
    f.symbolChance = 0.9
L['escutcheon'] = _L_escutcheon


def _L_quarterly_embattled(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    y0 = (f.h * 0.58)
    th = (f.h * uniform(0.1, 0.16))
    nm = randint(2, 4)
    f.add(S.rect(0, 0, (f.w / 2), f.h, c1))
    f.add(S.rect((f.w / 2), 0, (f.w / 2), f.h, c2))
    def half(x0=None, x1=None, col=None, *_r):
        sw = ((x1 - x0) / (2 * nm))
        pts = [[x0, f.h], [x0, y0]]
        i = 0
        while _truthy((i < (2 * nm))):
            yy = ((y0 - th) if _truthy(_mod(i, 2)) else y0)
            _push(pts, [_add(x0, (i * sw)), yy], [_add(x0, (_add(i, 1) * sw)), yy])
            i = (i + 1)
        _push(pts, [x1, y0], [x1, f.h])
        f.add(S.poly(pts, col))
    half(0, (f.w / 2), c2)
    half((f.w / 2), f.w, c1)
    sf = uniform(0.2, 0.26)
    f.symbols = [sym((f.w * 0.25), (f.h * 0.27), sf, f), sym((f.w * 0.75), (f.h * 0.27), sf, f), sym((f.w * 0.25), (f.h * 0.8), sf, f), sym((f.w * 0.75), (f.h * 0.8), sf, f)]
    groupSymbols(f, choice(['pairs', 'pairs', 'same', 'diff']))
    f.symbolChance = 0.8
L['quarterly_embattled'] = _L_quarterly_embattled


def _L_nebuly_bands(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    n = randint(3, 6)
    bh = (f.h / n)
    r = (bh * 0.5)
    f.add(S.rect(0, 0, f.w, f.h, c1))
    def edge(y=None, shift=None, *_r):
        pts = []
        x = _add(((-4) * r), shift)
        while _truthy((x <= (f.w + (4 * r)))):
            p = _mod((_mod((x - shift), (4 * r)) + (4 * r)), (4 * r))
            yy = ((y - (math.sqrt(_jsmax(0, ((r * r) - ((p - r) ** 2)))) * 0.9)) if _truthy((p < (2 * r))) else _add(y, (math.sqrt(_jsmax(0, ((r * r) - ((p - (3 * r)) ** 2)))) * 0.9)))
            _push(pts, [x, yy])
            x = _add(x, 1)
        return pts
    k = 0
    while _truthy((k < n)):
        top = edge(((k * bh) + (bh * 0.5)), (_mod(k, 4) * r))
        bot = edge(((_add(k, 1) * bh) + (bh * 0.5)), (_mod(_add(k, 1), 4) * r))
        f.add(S.poly([*top, *_reverse(bot)], c2))
        k = _add(k, 2)
    f.symbolChance = 0
L['nebuly_bands'] = _L_nebuly_bands


def _L_barry_wavy(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    n = randint(8, 14)
    amp = ((f.h / n) * uniform(0.25, 0.45))
    k = randint(3, 7)
    f.add(S.rect(0, 0, f.w, f.h, c1))
    i = 1
    while _truthy((i < n)):
        top = waveLine(f, ((i * f.h) / n), amp, k, 0)
        bot = _reverse(waveLine(f, ((_add(i, 1) * f.h) / n), amp, k, 0))
        f.add(S.poly([[(-1), _ix(_ix(top, 0), 1)], *top, [(f.w + 1), _ix(_ix(top, (len(top) - 1)), 1)], [(f.w + 1), _ix(_ix(bot, 0), 1)], *bot, [(-1), _ix(_ix(bot, (len(bot) - 1)), 1)]], c2))
        i = _add(i, 2)
    fsc.center(uniform(0.35, 0.5))
    f.symbolChance = (f.symbolChance * 0.6)
L['barry_wavy'] = _L_barry_wavy


def _L_bendy_with_charges(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    n = choice([5, 7])
    ang = ((math.atan2(f.h, f.w) * uniform(0.85, 1.1)) * choice([1, (-1)]))
    D = (math.hypot(f.w, f.h) * 1.3)
    band = (D / n)
    t = (' transform="rotate(' + _s(f2((ang / D2R))) + ', ' + _s((f.w / 2)) + ', ' + _s((f.h / 2)) + ')"')
    i = 0
    while _truthy((i < n)):
        f.add(S.rect(((f.w / 2) - (D / 2)), (((f.h / 2) - (D / 2)) + (i * band)), D, _add(band, 0.4), (c2 if _truthy(_mod(i, 2)) else c1), t))
        i = (i + 1)
    f.symbols = []
    sf = ((band / f.h) * 0.45)
    ca = math.cos(ang)
    sa = math.sin(ang)
    i_2 = 0
    while _truthy((i_2 < n)):
        v = (((-D) / 2) + (_add(i_2, 0.5) * band))
        u = (((-D) / 2) + ((band * 0.6) * (1 if _truthy(_mod(i_2, 4)) else 0)))
        while _truthy((u <= (D / 2))):
            x = (((f.w / 2) + (u * ca)) - (v * sa))
            y = (((f.h / 2) + (u * sa)) + (v * ca))
            if _truthy(((((x > (f.h * 0.06)) and (x < (f.w - (f.h * 0.06)))) and (y > (f.h * 0.06))) and (y < (f.h * 0.94)))):
                _push(f.symbols, sym(x, y, sf, f))
            u = _add(u, (band * 0.95))
        i_2 = _add(i_2, 2)
    f.symbolChance = (0.9 if _truthy(len(f.symbols)) else 0)
L['bendy_with_charges'] = _L_bendy_with_charges


def _L_bendy_corners(f=None, fsc=None, *_r):
    ct = f.color()
    cb = f.color()
    n = randint(3, 6)
    f.add(S.poly([[0, 0], [f.w, 0], [f.w, f.h]], ct))
    f.add(S.poly([[0, 0], [0, f.h], [f.w, f.h]], cb))
    ang = ((-math.atan2(f.h, f.w)) / D2R)
    D = (math.hypot(f.w, f.h) * 1.3)
    T = (f.h * uniform(0.55, 0.8))
    b = (T / n)
    t = (' transform="rotate(' + _s(f2((-ang))) + ', ' + _s((f.w / 2)) + ', ' + _s((f.h / 2)) + ')"')
    i = 0
    while _truthy((i < n)):
        f.add(S.rect(((f.w / 2) - (D / 2)), (((f.h / 2) - (T / 2)) + (i * b)), D, _add(b, 0.4), f.color(), t))
        i = (i + 1)
    fsc.center(((b / f.h) * 0.75))
    f.symbolChance = (f.symbolChance * 0.8)
L['bendy_corners'] = _L_bendy_corners


def _L_cross_counterchanged(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    t = (f.h * uniform(0.14, 0.26))
    cx = (f.w / 2)
    cy = (f.h / 2)
    q = [[0, 0, c1], [cx, 0, c2], [0, cy, c2], [cx, cy, c1]]
    for _it9 in list(q):
        x, y, c = _unpack(_it9, 3)
        f.add(S.rect(x, y, (f.w / 2), (f.h / 2), c))
    for _it10 in list(q):
        x_2, y_2, c_2 = _unpack(_it10, 3)
        o = (c2 if _truthy((c_2 == c1)) else c1)
        vx = ((cx - (t / 2)) if _truthy((x_2 == 0)) else cx)
        hy = ((cy - (t / 2)) if _truthy((y_2 == 0)) else cy)
        f.add(S.rect(vx, y_2, (t / 2), (f.h / 2), o))
        f.add(S.rect(x_2, hy, (f.w / 2), (t / 2), o))
    f.symbolChance = 0
L['cross_counterchanged'] = _L_cross_counterchanged


def _L_chief_indented(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    hb = (f.h * uniform(0.22, 0.34))
    amp = (f.h * uniform(0.05, 0.09))
    n = randint(4, 9)
    f.add(S.poly([[0, 0], [f.w, 0], *zigzagPts(f.w, 0, hb, amp, n, (-1))], c))
    fsc.center_down(uniform(0.3, 0.42), 0.62)
    f.symbolChance = (f.symbolChance * 1.1)
L['chief_indented'] = _L_chief_indented


def _L_base_wavy(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    y0 = (f.h * uniform(0.6, 0.75))
    amp = (f.h * uniform(0.03, 0.06))
    k = randint(2, 5)
    if _truthy((random() < f.complexity)):
        c2 = f.color()
        pts2 = waveLine(f, (y0 - (f.h * 0.07)), amp, k, 0.6)
        f.add(S.poly([[0, f.h], *pts2, [f.w, f.h]], c2))
    f.add(S.poly([[0, f.h], *waveLine(f, y0, amp, k, 0), [f.w, f.h]], c))
    fsc.center_up(uniform(0.3, 0.4), ((y0 / f.h) / 2))
    f.symbolChance = (f.symbolChance * 1.3)
L['base_wavy'] = _L_base_wavy


def _L_pale_wavy(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    bw = (f.w * uniform(0.12, 0.25))
    amp = (f.w * uniform(0.015, 0.035))
    k = randint(2, 5)
    left = []
    right = []
    s = 0
    while _truthy((s <= 40)):
        y = ((s * f.h) / 40)
        dx = (amp * math.sin(((((2 * math.pi) * k) * y) / f.h)))
        _push(left, [_add(((f.w / 2) - (bw / 2)), dx), y])
        _push(right, [_add(((f.w / 2) + (bw / 2)), dx), y])
        s = (s + 1)
    f.add(S.poly([*left, *_reverse(right)], c))
    fsc.default_canton_small_variations(uniform(0.25, 0.32), 0.25)
    f.symbolChance = (f.symbolChance * 0.9)
L['pale_wavy'] = _L_pale_wavy


def _L_saltire_over_pattern(f=None, fsc=None, *_r):
    _ix(L, choice(['barry_wavy', 'nebuly_bands', 'chevron_stripes', 'pinstripes', 'zigzag_division']))(f, fsc)
    c = f.color()
    wd = (f.h * uniform(0.14, 0.24))
    f.add(S.line((-10), (((-10) * f.h) / f.w), (f.w + 10), (f.h + ((10 * f.h) / f.w)), c, wd))
    f.add(S.line((-10), (f.h + ((10 * f.h) / f.w)), (f.w + 10), (((-10) * f.h) / f.w), c, wd))
    f.symbols = []
    f.symbolChance = 0
L['saltire_over_pattern'] = _L_saltire_over_pattern


def _L_fess_dancetty(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    th = (f.h * uniform(0.2, 0.32))
    amp = (f.h * uniform(0.06, 0.1))
    n = randint(3, 7)
    top = zigzagPts(0, f.w, ((f.h / 2) - (th / 2)), amp, n, (-1))
    bot = zigzagPts(f.w, 0, ((f.h / 2) + (th / 2)), amp, n, (-1))
    f.add(S.poly([*top, *bot], c))
    fsc.canton_small(uniform(0.2, 0.26), [0.18, 0.18])
    f.symbolChance = (f.symbolChance * 0.9)
L['fess_dancetty'] = _L_fess_dancetty


def _L_bordure_engrailed(f=None, fsc=None, *_r):
    cb = f.color()
    cf = f.color()
    m = (f.h * uniform(0.1, 0.15))
    f.add(S.rect(0, 0, f.w, f.h, cb))
    x0 = m
    y0 = m
    x1 = (f.w - m)
    y1 = (f.h - m)
    bump = (m * 0.55)
    pts = []
    def side(ax=None, ay=None, bx=None, by=None, nx=None, ny=None, k=None, *_r):
        i = 0
        while _truthy((i < k)):
            s = 0
            while _truthy((s < 8)):
                tt = (_add(i, (s / 8)) / k)
                ph = (s / 8)
                b = (bump * math.sin((math.pi * ph)))
                _push(pts, [(_add(ax, ((bx - ax) * tt)) - (nx * b)), (_add(ay, ((by - ay) * tt)) - (ny * b))])
                s = (s + 1)
            i = (i + 1)
    kx = _jsmax(4, _jsround(((x1 - x0) / (m * 1.4))))
    ky = _jsmax(3, _jsround(((y1 - y0) / (m * 1.4))))
    side(x0, y0, x1, y0, 0, (-1), kx)
    side(x1, y0, x1, y1, 1, 0, ky)
    side(x1, y1, x0, y1, 0, 1, kx)
    side(x0, y1, x0, y0, (-1), 0, ky)
    def _fn11(_p0=None, *_r):
        x, y = _unpack(_p0, 2)
        return [x, y]
    f.add(S.poly(_map(pts, _fn11), cf))
    fsc.center(uniform(0.4, 0.55))
    f.symbolChance = (f.symbolChance * 1.5)
L['bordure_engrailed'] = _L_bordure_engrailed


def _L_orle(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    m = (f.h * uniform(0.1, 0.18))
    sw = (f.h * uniform(0.025, 0.05))
    f.add(('<rect x="' + _s(f2(m)) + '" y="' + _s(f2(m)) + '" width="' + _s(f2((f.w - (2 * m)))) + '" height="' + _s(f2((f.h - (2 * m)))) + '" fill="none" stroke="' + _s(c) + '" stroke-width="' + _s(f2(sw)) + '"/>'))
    if _truthy((random() < 0.45)):
        m2 = _add(m, (sw * 2.4))
        f.add(('<rect x="' + _s(f2(m2)) + '" y="' + _s(f2(m2)) + '" width="' + _s(f2((f.w - (2 * m2)))) + '" height="' + _s(f2((f.h - (2 * m2)))) + '" fill="none" stroke="' + _s(c) + '" stroke-width="' + _s(f2((sw * 0.6))) + '"/>'))
    fsc.center(uniform(0.4, 0.55))
    f.symbolChance = (f.symbolChance * 1.5)
L['orle'] = _L_orle


def _L_flaunches(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    r = (f.h * uniform(0.6, 0.85))
    off = (r * uniform(0.55, 0.75))
    f.add(S.circle((-off), (f.h / 2), r, c))
    f.add(S.circle(_add(f.w, off), (f.h / 2), r, c))
    fsc.center(uniform(0.35, 0.5))
    f.symbolChance = (f.symbolChance * 1.5)
L['flaunches'] = _L_flaunches


def _L_per_chevron(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    y0 = (f.h * uniform(0.25, 0.45))
    y1 = (f.h * uniform(0.75, 1.05))
    f.add(S.rect(0, 0, f.w, f.h, c1))
    f.add(S.poly([[0, f.h], [0, y1], [(f.w / 2), y0], [f.w, y1], [f.w, f.h]], c2))
    if _truthy((random() < 0.5)):
        fsc.center_down(uniform(0.25, 0.35), 0.74)
    else:
        fsc.canton_small(uniform(0.2, 0.28), [0.2, 0.2])
    f.symbolChance = (f.symbolChance * 1.2)
L['per_chevron'] = _L_per_chevron


def _L_per_pale_indented(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    x0 = (f.w * uniform(0.35, 0.55))
    amp = (f.w * uniform(0.04, 0.07))
    n = randint(3, 7)
    pts = [[f.w, 0]]
    i = 0
    while _truthy((i <= (2 * n))):
        _push(pts, [_add(x0, ((-amp) if _truthy(_mod(i, 2)) else 0)), ((f.h * i) / (2 * n))])
        i = (i + 1)
    _push(pts, [f.w, f.h])
    f.add(S.rect(0, 0, f.w, f.h, c1))
    f.add(S.poly(pts, c2))
    fsc.center_left(uniform(0.3, 0.4), (((x0 - amp) / 2) / f.w))
    f.symbolChance = (f.symbolChance * 1.2)
L['per_pale_indented'] = _L_per_pale_indented


def _L_per_bend_wavy(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    amp = (f.h * uniform(0.04, 0.08))
    k = randint(2, 5)
    pts = []
    s = 0
    while _truthy((s <= 60)):
        t = (s / 60)
        x = (f.w * t)
        y = (f.h * (1 - t))
        off = (amp * math.sin((((2 * math.pi) * k) * t)))
        _push(pts, [_add(x, (off * 0.55)), _add(y, (off * 0.83))])
        s = (s + 1)
    f.add(S.rect(0, 0, f.w, f.h, c1))
    f.add(S.poly([[0, (f.h + 5)], *pts, [(f.w + 5), (-5)], [(f.w + 5), (f.h + 5)]], c2))
    fsc.canton_small(uniform(0.24, 0.32), [0.22, 0.22])
    f.symbolChance = (f.symbolChance * 1.1)
L['per_bend_wavy'] = _L_per_bend_wavy


def nepalD(f=None, *_r):
    return P([[0, 0], [(f.w * 0.68), (f.h * 0.47)], [(f.w * 0.3), (f.h * 0.47)], [(f.w * 0.68), f.h], [0, f.h]])


def _L_double_pennon_bordered(f=None, fsc=None, *_r):
    cf = f.color()
    cb = f.color()
    f.add(S.rect(0, 0, f.w, f.h, cf))
    d = nepalD(f)
    f.clipD = d
    f.add(S.stroke(d, cb, (f.h * uniform(0.06, 0.1)), ' stroke-linejoin="miter"'))
    s = uniform(0.18, 0.24)
    f.symbols = [sym((f.w * 0.15), (f.h * 0.28), s, f), sym((f.w * 0.16), (f.h * 0.76), s, f)]
    groupSymbols(f, ('diff' if _truthy((random() < 0.65)) else 'same'))
    f.symbolChance = 0.9
L['double_pennon_bordered'] = _L_double_pennon_bordered


def _L_rounded_tongues(f=None, fsc=None, *_r):
    n = choice([3, 5, 5, 7])
    sh = (f.h / n)
    mid = ((n - 1) / 2)
    cols = []
    i = 0
    while _truthy((i <= mid)):
        _push(cols, f.color())
        i = (i + 1)
    clip = ''
    i_2 = 0
    while _truthy((i_2 < n)):
        c = _ix(cols, abs((i_2 - mid)))
        y = (i_2 * sh)
        L0 = (f.w * (1 - ((abs((i_2 - mid)) / _add(mid, 1)) * uniform(0.12, 0.2))))
        re = _jsmin((sh * 0.9), (f.w * 0.12))
        f.add(S.rect(0, y, f.w, _add(sh, 0.3), c))
        clip = _add(clip, ('M0,' + _s(f2(y)) + ' L' + _s(f2((L0 - re))) + ',' + _s(f2(y)) + ' A' + _s(f2(re)) + ',' + _s(f2(((sh / 2) + 0.15))) + ' 0 0 1 ' + _s(f2((L0 - re))) + ',' + _s(f2(_add(_add(y, sh), 0.3))) + ' L0,' + _s(f2(_add(_add(y, sh), 0.3))) + ' Z '))
        i_2 = (i_2 + 1)
    f.clipD = clip
    fsc.center_left(uniform(0.25, 0.35), 0.3)
    f.symbolChance = (f.symbolChance * 0.7)
L['rounded_tongues'] = _L_rounded_tongues


def _L_concave_fly(f=None, fsc=None, *_r):
    shapeBase(f, fsc, ['unicolor', 'unicolor', 'bicolor_horizontal', 'tricolor_horizontal'])
    d = (f.w * uniform(0.18, 0.3))
    f.clipD = ('M0,0 L' + _s(f2((f.w - (d * 0.35)))) + ',0 Q' + _s(f2((f.w - (d * 1.3)))) + ',' + _s(f2((f.h * 0.3))) + ' ' + _s(f.w) + ',' + _s((f.h / 2)) + ' Q' + _s(f2((f.w - (d * 1.3)))) + ',' + _s(f2((f.h * 0.7))) + ' ' + _s(f2((f.w - (d * 0.35)))) + ',' + _s(f.h) + ' L0,' + _s(f.h) + ' Z')
    fsc.center_left(uniform(0.35, 0.5), 0.4)
L['concave_fly'] = _L_concave_fly


def _L_scalloped_fly(f=None, fsc=None, *_r):
    shapeBase(f, fsc)
    n = randint(3, 6)
    r = ((f.h / n) / 2)
    x0 = (f.w - (r * 1.1))
    d = ('M0,0 L' + _s(f2(x0)) + ',0 ')
    i = 0
    while _truthy((i < n)):
        d = _add(d, ('A' + _s(f2(r)) + ',' + _s(f2(r)) + ' 0 0 1 ' + _s(f2(x0)) + ',' + _s(f2(((_add(i, 1) * 2) * r))) + ' '))
        i = (i + 1)
    d = _add(d, ('L0,' + _s(f.h) + ' Z'))
    f.clipD = d
    fsc.center_left(uniform(0.35, 0.5), 0.42)
L['scalloped_fly'] = _L_scalloped_fly


def _L_ogee_pennant(f=None, fsc=None, *_r):
    shapeBase(f, fsc, ['unicolor', 'unicolor', 'bicolor_horizontal', 'tricolor_horizontal', 'stripes_horizontal'])
    f.clipD = ('M0,0 C' + _s(f2((f.w * 0.55))) + ',0 ' + _s(f2((f.w * 0.85))) + ',' + _s(f2((f.h * 0.25))) + ' ' + _s(f.w) + ',' + _s((f.h / 2)) + ' C' + _s(f2((f.w * 0.85))) + ',' + _s(f2((f.h * 0.75))) + ' ' + _s(f2((f.w * 0.55))) + ',' + _s(f.h) + ' 0,' + _s(f.h) + ' Z')
    fsc.center_left(uniform(0.35, 0.45), 0.3)
L['ogee_pennant'] = _L_ogee_pennant


def _L_hanging_banner(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    bw = (f.h * uniform(0.55, 0.7))
    x0 = ((f.w - bw) / 2)
    bh = (f.h * uniform(0.68, 0.78))
    nt = choice([5, 6, 7])
    tw = (bw / ((2 * nt) - 1))
    clip = (_s(P([[x0, 0], [_add(x0, bw), 0], [_add(x0, bw), bh], [x0, bh]])) + _s(' '))
    i = 0
    while _truthy((i < nt)):
        clip = _add(clip, (_s(P([[_add(x0, ((i * 2) * tw)), (bh - 1)], [_add(_add(x0, ((i * 2) * tw)), tw), (bh - 1)], [_add(_add(x0, ((i * 2) * tw)), tw), f.h], [_add(x0, ((i * 2) * tw)), f.h]])) + _s(' ')))
        i = (i + 1)
    f.clipD = clip
    f.add(S.rect(0, 0, f.w, f.h, c1))
    m = (bw * 0.1)
    f.add(S.rect(_add(x0, m), m, (bw - (2 * m)), (bh - (2 * m)), c2))
    if _truthy((random() < 0.6)):
        f.add(S.rect(_add(x0, (m * 1.7)), (m * 1.7), (bw - (3.4 * m)), (bh - (3.4 * m)), c3))
    f.symbols = [sym((f.w / 2), (bh * 0.48), ((bw / f.h) * 0.5), f)]
    f.symbolChance = 0.9
L['hanging_banner'] = _L_hanging_banner


def _L_d_shape(f=None, fsc=None, *_r):
    shapeBase(f, fsc, ['unicolor', 'unicolor', 'bicolor_vertical', 'tricolor_horizontal'])
    rx = (f.w * uniform(0.3, 0.45))
    cx = (f.w - rx)
    spikes = (random() < 0.6)
    pts = [[0, 0], [cx, 0]]
    s = 0
    while _truthy((s <= 72)):
        a = (((-math.pi) / 2) + ((math.pi * s) / 72))
        rr = (1.06 if _truthy((spikes and (_mod(s, 6) == 3))) else 1)
        _push(pts, [_add(cx, (((rx * rr) * math.cos(a)) * 0.98)), ((f.h / 2) + ((((f.h / 2) * rr) * math.sin(a)) * 0.98))])
        s = (s + 1)
    _push(pts, [cx, f.h], [0, f.h])
    f.clipD = P(pts)
    if _truthy((random() < 0.6)):
        f.add(('<path d="M' + _s(f2(cx)) + ',' + _s(f2((f.h * 0.06))) + ' A' + _s(f2((rx * 0.88))) + ',' + _s(f2((f.h * 0.44))) + ' 0 0 1 ' + _s(f2(cx)) + ',' + _s(f2((f.h * 0.94))) + '" fill="none" stroke="' + _s(f.color()) + '" stroke-width="' + _s(f2((f.h * 0.035))) + '"/>'))
    fsc.center_left(uniform(0.35, 0.5), ((_add(cx, (rx * 0.2)) / f.w) * 0.6))
L['d_shape'] = _L_d_shape


def _L_pennant_wave_border(f=None, fsc=None, *_r):
    cf = f.color()
    cb = f.color()
    f.add(S.rect(0, 0, f.w, f.h, cf))
    n = randint(7, 13)
    pts = [[0, 0], [f.w, 0]]
    L0 = math.hypot(f.w, f.h)
    nx = (f.h / L0)
    ny = (f.w / L0)
    bump = (f.h * 0.05)
    s = 1
    while _truthy((s <= (n * 6))):
        t = (s / (n * 6))
        b = (bump * abs(math.sin(((math.pi * t) * n))))
        _push(pts, [((f.w * (1 - t)) + (nx * b)), ((f.h * t) + (ny * b))])
        s = (s + 1)
    _push(pts, [0, f.h])
    f.clipD = P(pts)
    f.add(S.line((f.w + 5), (((-5) * f.h) / f.w), (-5), (f.h + ((5 * f.h) / f.w)), cb, (f.h * uniform(0.1, 0.16))))
    if _truthy((random() < 0.5)):
        f.add(S.line(0, 0, f.w, 0, cb, (f.h * 0.06)))
    fsc.at((f.w * 0.22), (f.h * 0.3), uniform(0.22, 0.3))
    f.symbolChance = (f.symbolChance * 1.6)
L['pennant_wave_border'] = _L_pennant_wave_border


def _L_swallowtail_flame_border(f=None, fsc=None, *_r):
    shapeBase(f, fsc, ['unicolor', 'unicolor', 'bicolor_horizontal'])
    c = f.color()
    d = (f.w * uniform(0.18, 0.28))
    amp = (f.h * 0.04)
    f.clipD = P([[0, 0], [f.w, 0], [(f.w - d), (f.h / 2)], [f.w, f.h], [0, f.h]])
    def edge(ax=None, ay=None, bx=None, by=None, n=None, *_r):
        pts = []
        i = 0
        while _truthy((i <= (2 * n))):
            t = (i / (2 * n))
            _push(pts, [(_add(ax, ((bx - ax) * t)) - (amp if _truthy(_mod(i, 2)) else 0)), _add(ay, ((by - ay) * t))])
            i = (i + 1)
        return pts
    z1 = edge(f.w, 0, (f.w - d), (f.h / 2), 6)
    z2 = edge((f.w - d), (f.h / 2), f.w, f.h, 6)
    f.add(S.stroke((_s('M') + _s(_join(_map([*z1, *z2], (lambda p=None, *_r: _add((_s(f2(_ix(p, 0))) + _s(',')), f2(_ix(p, 1))))), ' L'))), c, (f.h * 0.035)))
    f.add(S.rect(0, 0, f.w, (f.h * 0.04), c))
    f.add(S.rect(0, (f.h * 0.96), f.w, (f.h * 0.04), c))
    fsc.center_left(uniform(0.4, 0.55), 0.4)
L['swallowtail_flame_border'] = _L_swallowtail_flame_border


def _L_streamer_top(f=None, fsc=None, *_r):
    cb = f.color()
    cp = f.color()
    cs = f.color()
    cl = f.color()
    pw = (f.w * uniform(0.24, 0.32))
    sh = (f.h * uniform(0.14, 0.2))
    d = (f.w * 0.06)
    lh = (f.h * uniform(0.45, 0.6))
    lw = (f.w * uniform(0.25, 0.4))
    f.clipD = _add((_s(_add((_s(P([[0, 0], [pw, 0], [pw, f.h], [0, f.h]])) + _s(' ')), P([[(pw - 1), 0], [f.w, 0], [(f.w - d), (sh / 2)], [f.w, sh], [(pw - 1), sh]]))) + _s(' ')), P([[(pw - 1), _add(sh, (f.h * 0.06))], [_add(pw, lw), _add(sh, (f.h * 0.06))], [_add(pw, lw), _add(_add(sh, (f.h * 0.06)), lh)], [(pw - 1), _add(_add(sh, (f.h * 0.06)), lh)]]))
    f.add(S.rect(0, 0, pw, f.h, cb))
    m = (pw * 0.12)
    f.add(S.rect(m, m, (pw - (2 * m)), (f.h - (2 * m)), cp))
    f.add(S.rect((pw - 1), 0, f.w, sh, cs))
    n = randint(5, 9)
    i = 0
    while _truthy((i < n)):
        f.add(S.rect(pw, _add(_add(sh, (f.h * 0.06)), ((_add(i, 0.3) * lh) / n)), lw, ((lh / n) * 0.45), cl))
        i = (i + 1)
    f.symbols = [sym((pw / 2), (f.h / 2), (((pw - (2 * m)) / f.h) * 0.8), f)]
    f.symbolChance = 0.8
L['streamer_top'] = _L_streamer_top


def _L_oval_flag(f=None, fsc=None, *_r):
    shapeBase(f, fsc)
    f.clipD = ('M0,' + _s((f.h / 2)) + ' A' + _s((f.w / 2)) + ',' + _s((f.h / 2)) + ' 0 1 1 ' + _s(f.w) + ',' + _s((f.h / 2)) + ' A' + _s((f.w / 2)) + ',' + _s((f.h / 2)) + ' 0 1 1 0,' + _s((f.h / 2)) + ' Z')
    fsc.center(uniform(0.35, 0.5))
L['oval_flag'] = _L_oval_flag


def _L_shield_flag(f=None, fsc=None, *_r):
    shapeBase(f, fsc, ['unicolor', 'bicolor_vertical', 'tricolor_vertical', 'quarterly', 'stripes_horizontal', 'paly_bendy'])
    f.symbols = []
    f.symbolChance = (0.5 * 1.6)
    sw = (f.h * 0.84)
    f.clipD = shieldD((f.w / 2), 0, sw, f.h)
    fsc.center(uniform(0.35, 0.5))
L['shield_flag'] = _L_shield_flag


def _L_pointed_fly(f=None, fsc=None, *_r):
    shapeBase(f, fsc)
    d = (f.w * uniform(0.12, 0.25))
    f.clipD = P([[0, 0], [(f.w - d), 0], [f.w, (f.h / 2)], [(f.w - d), f.h], [0, f.h]])
    fsc.center_left(uniform(0.35, 0.5), 0.42)
L['pointed_fly'] = _L_pointed_fly


def _L_wavy_fly(f=None, fsc=None, *_r):
    shapeBase(f, fsc)
    amp = (f.w * uniform(0.03, 0.06))
    k = uniform(1.2, 2.5)
    pts = [[0, 0]]
    s = 0
    while _truthy((s <= 40)):
        y = ((s * f.h) / 40)
        _push(pts, [((f.w - amp) - (amp * math.sin(((((2 * math.pi) * k) * y) / f.h)))), y])
        s = (s + 1)
    _push(pts, [0, f.h])
    f.clipD = P(pts)
L['wavy_fly'] = _L_wavy_fly


def _L_stripes_symbol_rows(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    n = choice([3, 5, 7, 9])
    sh = (f.h / n)
    band = (random() < 0.4)
    i = 0
    while _truthy((i < n)):
        f.add(S.rect(0, (i * sh), f.w, _add(sh, 0.3), (c2 if _truthy(_mod(i, 2)) else c1)))
        i = (i + 1)
    x0 = (f.w * 0.1)
    if _truthy(band):
        bw = (f.w * 0.05)
        f.add(S.rect(0, 0, bw, f.h, f.color()))
        x0 = _add(bw, (f.w * 0.08))
    m = randint(4, 8)
    f.symbols = []
    mode = choice(['same', 'rows', 'checker', 'checker'])
    i_2 = 0
    while _truthy((i_2 < n)):
        j = 0
        while _truthy((j < m)):
            s = sym(_add(x0, ((((f.w * 0.93) - x0) * j) / (m - 1))), (_add(i_2, 0.5) * sh), ((sh / f.h) * 0.7), f)
            s.g = (0 if _truthy((mode == 'same')) else (_mod(i_2, 2) if _truthy((mode == 'rows')) else _mod(_add(i_2, j), 2)))
            _push(f.symbols, s)
            j = (j + 1)
        i_2 = (i_2 + 1)
    f.symbolChance = 0.9
L['stripes_symbol_rows'] = _L_stripes_symbol_rows


def _L_central_band_rows(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    k = choice([2, 3, 4])
    bandH = (f.h * uniform(0.2, 0.28))
    sh = ((f.h - bandH) / (2 * k))
    f.symbols = []
    m = randint(4, 6)
    checker = (random() < 0.6)
    i = 0
    while _truthy((i < (2 * k))):
        y = ((i * sh) if _truthy((i < k)) else _add(bandH, (i * sh)))
        f.add(S.rect(0, y, f.w, _add(sh, 0.3), (c2 if _truthy(_mod(i, 2)) else c1)))
        j = 0
        while _truthy((j < m)):
            s = sym((f.w * (0.15 + ((0.7 * j) / (m - 1)))), _add(y, (sh / 2)), ((sh / f.h) * 0.7), f)
            s.g = (_mod(_add(i, j), 2) if _truthy(checker) else 0)
            _push(f.symbols, s)
            j = (j + 1)
        i = (i + 1)
    f.add(S.rect(0, (k * sh), f.w, bandH, c3))
    big = sym((f.w * 0.5), ((k * sh) + (bandH / 2)), ((bandH / f.h) * 0.85), f)
    big.g = 2
    _push(f.symbols, big)
    f.symbolChance = 0.95
L['central_band_rows'] = _L_central_band_rows


def _L_bordure_charged(f=None, fsc=None, *_r):
    cb = f.color()
    c1 = f.color()
    c2 = f.color()
    bt = (f.h * uniform(0.13, 0.17))
    bs = (f.h * uniform(0.07, 0.1))
    f.add(S.rect(0, 0, f.w, f.h, cb))
    x0 = bs
    y0 = bt
    x1 = (f.w - bs)
    y1 = (f.h - bt)
    cx = (f.w / 2)
    cy = (f.h / 2)
    f.add(S.poly([[x0, y0], [x1, y0], [cx, cy]], c1))
    f.add(S.poly([[x0, y1], [x1, y1], [cx, cy]], c1))
    f.add(S.poly([[x0, y0], [x0, y1], [cx, cy]], c2))
    f.add(S.poly([[x1, y0], [x1, y1], [cx, cy]], c2))
    sf = ((bt / f.h) * 0.75)
    n = choice([3, 3, 5])
    f.symbols = []
    i = 0
    while _truthy((i < n)):
        x = (f.w * (0.3 + ((0.4 * i) / (n - 1))))
        _push(f.symbols, sym(x, (bt / 2), sf, f), sym(x, (f.h - (bt / 2)), sf, f))
        i = (i + 1)
    if _truthy((random() < 0.6)):
        r = (f.h * 0.13)
        f.add(S.circle(cx, cy, r, cb))
        s = sym(cx, cy, ((r / f.h) * 1.3), f)
        s.g = (1 if _truthy((random() < 0.7)) else 0)
        _push(f.symbols, s)
    f.symbolChance = 0.95
L['bordure_charged'] = _L_bordure_charged


def _L_seme(f=None, fsc=None, *_r):
    base(f, fsc)
    nx = randint(4, 7)
    ny = _jsmax(2, _jsround(((nx * f.h) / f.w)))
    sx = (f.w / nx)
    sy = (f.h / ny)
    alt = (random() < 0.35)
    f.symbols = []
    j = 0
    while _truthy((j < ny)):
        i = 0
        while _truthy((i <= nx)):
            x = _add((i * sx), ((sx / 2) if _truthy(_mod(j, 2)) else (sx * 0.25)))
            y = (_add(j, 0.5) * sy)
            if _truthy(((((x > 2) and (x < (f.w - 2))) and (y > 2)) and (y < (f.h - 2)))):
                s = sym(x, y, ((_jsmin(sx, sy) / f.h) * 0.55), f)
                s.g = (_mod(_add(i, j), 2) if _truthy(alt) else 0)
                _push(f.symbols, s)
            i = (i + 1)
        j = (j + 1)
    f.symbolChance = 1
L['seme'] = _L_seme


def _L_progress_chevrons(f=None, fsc=None, *_r):
    n = choice([5, 6, 6, 7])
    sh = (f.h / n)
    i = 0
    while _truthy((i < n)):
        f.add(S.rect(0, (i * sh), f.w, _add(sh, 0.3), f.color()))
        i = (i + 1)
    k = randint(3, 5)
    ax0 = (f.w * uniform(0.42, 0.55))
    tb = (f.w * uniform(0.045, 0.065))
    slope = (_add((f.h / 2), ax0) / ax0)
    i_2 = 0
    while _truthy((i_2 <= k)):
        ax = (ax0 - (i_2 * tb))
        f.add(S.poly([[(-1), ((f.h / 2) - (ax * slope))], [ax, (f.h / 2)], [(-1), ((f.h / 2) + (ax * slope))]], f.color()))
        i_2 = (i_2 + 1)
    inner = (ax0 - (k * tb))
    f.symbols = [sym((inner * 0.42), (f.h / 2), ((inner / f.h) * 0.6), f)]
    f.symbolChance = 0.6
L['progress_chevrons'] = _L_progress_chevrons


def _L_spectrum_stripes(f=None, fsc=None, *_r):
    order = ['red', 'orange', 'yellow', 'green', 'blue', 'purple']
    if _truthy((random() < 0.4)):
        _push(order, choice(['pink', 'brown', 'white']))
    if _truthy((random() < 0.5)):
        _reverse(order)
    vertical = (random() < 0.3)
    n = len(order)
    for i, g in enumerate(list(order)):
        c = f.colorFrom(g)
        f.add((S.rect(((i * f.w) / n), 0, ((f.w / n) + 0.3), f.h, c) if _truthy(vertical) else S.rect(0, ((i * f.h) / n), f.w, ((f.h / n) + 0.3), c)))
    if _truthy(vertical):
        fsc.center(uniform(0.35, 0.5))
        f.symbolChance = (f.symbolChance * 0.8)
    else:
        putEmblem(f, fsc, JSObj({'qoef': 0.8}))
L['spectrum_stripes'] = _L_spectrum_stripes


def _L_wiphala(f=None, fsc=None, *_r):
    groups = ['white', 'yellow', 'orange', 'red', 'purple', 'blue', 'green']
    cols = _map(groups, (lambda g=None, *_r: f.colorFrom(g)))
    n = 7
    square = (random() < 0.35)
    nx = (7 if _truthy(square) else 10)
    ny = 7
    x0 = (((f.w - f.h) / 2) if _truthy(square) else 0)
    cw = ((f.h if _truthy(square) else f.w) / nx)
    ch = (f.h / ny)
    dir = choice([1, (-1)])
    i = 0
    while _truthy((i < nx)):
        j = 0
        while _truthy((j < ny)):
            f.add(S.rect(_add(x0, (i * cw)), (j * ch), _add(cw, 0.3), _add(ch, 0.3), _ix(cols, _mod(_add(_mod((i - (dir * j)), n), n), n))))
            j = (j + 1)
        i = (i + 1)
    if _truthy(square):
        f.clipD = P([[x0, 0], [_add(x0, f.h), 0], [_add(x0, f.h), f.h], [x0, f.h]])
    f.symbolChance = 0
L['wiphala'] = _L_wiphala


def _L_mozambique_style(f=None, fsc=None, *_r):
    L['fimbriated_tricolor'](f, fsc)
    c = f.color()
    cw = (f.h * uniform(0.55, 0.75))
    f.add(S.poly([[0, 0], [cw, (f.h / 2)], [0, f.h]], c))
    f.symbols = [sym((cw * 0.36), (f.h / 2), uniform(0.25, 0.33), f)]
    f.symbolChance = 0.85
L['mozambique_style'] = _L_mozambique_style


def _L_eswatini_bands(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    hb = (f.h * uniform(0.12, 0.18))
    fw = (f.h * uniform(0.03, 0.05))
    f.add(S.rect(0, 0, f.w, f.h, c1))
    f.add(S.rect(0, hb, f.w, (f.h - (2 * hb)), c2))
    f.add(S.rect(0, _add(hb, fw), f.w, ((f.h - (2 * hb)) - (2 * fw)), c3))
    fsc.center(uniform(0.4, 0.55))
    f.symbolChance = (f.symbolChance * 1.4)
L['eswatini_bands'] = _L_eswatini_bands


def _L_seascape(f=None, fsc=None, *_r):
    sky = f.color()
    sun = f.color()
    sea = f.color()
    wave = f.color()
    hy = (f.h * uniform(0.45, 0.6))
    sx = (f.w * uniform(0.3, 0.7))
    r = (f.h * uniform(0.14, 0.22))
    f.add(S.rect(0, 0, f.w, f.h, sky))
    f.add(S.circle(sx, hy, r, sun))
    f.add(S.rect(0, hy, f.w, (f.h - hy), sea))
    n = randint(2, 4)
    i = 0
    while _truthy((i < n)):
        y = _add(hy, (((f.h - hy) * _add(i, 0.6)) / _add(n, 0.4)))
        f.add(S.stroke((_s('M') + _s(_join(_map(waveLine(f, y, (f.h * 0.02), randint(4, 8), i), (lambda p=None, *_r: _add((_s(f2(_ix(p, 0))) + _s(',')), f2(_ix(p, 1))))), ' L'))), wave, (f.h * 0.022)))
        i = (i + 1)
    f.symbolChance = 0
L['seascape'] = _L_seascape


def _L_rolling_hills(f=None, fsc=None, *_r):
    sky = f.color()
    h1 = f.color()
    h2 = (mix(h1, sky, 0.45) if _truthy((random() < 0.5)) else f.color())
    f.add(S.rect(0, 0, f.w, f.h, sky))
    sun = (random() < 0.5)
    if _truthy(sun):
        f.add(S.circle((f.w * uniform(0.2, 0.8)), (f.h * uniform(0.2, 0.35)), (f.h * uniform(0.08, 0.14)), f.color()))
    for i, _it12 in enumerate(list([[0.55, h2], [0.7, h1]])):
        yb, col = _unpack(_it12, 2)
        pts = [[0, f.h]]
        ph = uniform(0, 6)
        k = uniform(0.6, 1.4)
        s = 0
        while _truthy((s <= 50)):
            x = ((f.w * s) / 50)
            _push(pts, [x, _add(((f.h * yb) + ((f.h * 0.1) * math.sin(_add(ph, ((((2 * math.pi) * k) * x) / f.w))))), (0 if _truthy(i) else ((-f.h) * 0.05)))])
            s = (s + 1)
        _push(pts, [f.w, f.h])
        f.add(S.poly(pts, col))
    if _truthy(sun):
        f.symbolChance = 0
    else:
        fsc.canton_small(uniform(0.22, 0.3))
        f.symbolChance = (f.symbolChance * 0.9)
L['rolling_hills'] = _L_rolling_hills


def _L_starfield(f=None, fsc=None, *_r):
    bg = (f.colorFrom(choice(['black', 'blue', 'blue', 'purple'])) if _truthy((random() < 0.6)) else f.color())
    sc = f.color()
    f.add(S.rect(0, 0, f.w, f.h, bg))
    n = randint(25, 60)
    i = 0
    while _truthy((i < n)):
        x = uniform(0, f.w)
        y = uniform(0, f.h)
        s = (f.h * uniform(0.008, 0.03))
        if _truthy((random() < 0.7)):
            f.add(S.circle(x, y, (s * 0.5), sc))
        else:
            pts = []
            k = 0
            while _truthy((k < 8)):
                rr = ((s * 0.3) if _truthy(_mod(k, 2)) else s)
                a = (((-math.pi) / 2) + ((math.pi * k) / 4))
                _push(pts, [_add(x, (rr * math.cos(a))), _add(y, (rr * math.sin(a)))])
                k = (k + 1)
            f.add(S.poly(pts, sc))
        i = (i + 1)
    if _truthy((random() < 0.4)):
        mx = (f.w * uniform(0.6, 0.85))
        my = (f.h * uniform(0.2, 0.35))
        mr = (f.h * 0.1)
        f.add(S.circle(mx, my, mr, sc))
        f.add(S.circle(_add(mx, (mr * 0.4)), (my - (mr * 0.15)), (mr * 0.85), bg))
    fsc.center(uniform(0.3, 0.45))
    f.symbolChance = (f.symbolChance * 0.6)
L['starfield'] = _L_starfield


def _L_night_and_day(f=None, fsc=None, *_r):
    day = f.color()
    night = f.color()
    sun = f.color()
    moon = f.color()
    f.add(S.rect(0, 0, f.w, f.h, day))
    f.add(S.poly([[f.w, 0], [f.w, f.h], [0, f.h]], night))
    f.add(S.circle((f.w * 0.24), (f.h * 0.3), (f.h * 0.13), sun))
    mx = (f.w * 0.76)
    my = (f.h * 0.7)
    mr = (f.h * 0.13)
    f.add(S.circle(mx, my, mr, moon))
    f.add(S.circle(_add(mx, (mr * 0.45)), (my - (mr * 0.2)), (mr * 0.85), night))
    f.symbolChance = 0
L['night_and_day'] = _L_night_and_day


def _L_ziggurat(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    k = randint(3, 6)
    bw = (f.w * uniform(0.55, 0.8))
    th = (f.h * uniform(0.1, 0.14))
    i = 0
    while _truthy((i < k)):
        w = (bw * (1 - ((i / k) * 0.85)))
        f.add(S.rect(((f.w / 2) - (w / 2)), (f.h - (_add(i, 1) * th)), w, _add(th, 0.3), c))
        i = (i + 1)
    fsc.center_up(uniform(0.2, 0.28), (((f.h - (k * th)) / f.h) / 2))
    f.symbolChance = (f.symbolChance * 0.8)
L['ziggurat'] = _L_ziggurat


def _L_fan_bottom(f=None, fsc=None, *_r):
    f.setAlternating(5)
    c0 = f.color()
    f.add(S.rect(0, 0, f.w, f.h, c0))
    n = randrange(8, 20, 2)
    cx = (f.w / 2)
    cy = f.h
    R = (f.w * 1.2)
    i = 0
    while _truthy((i < n)):
        a1 = _add(math.pi, ((math.pi * i) / n))
        a2 = _add(math.pi, ((math.pi * _add(i, 1)) / n))
        f.add(S.poly([[cx, cy], [_add(cx, (R * math.cos(a1))), _add(cy, (R * math.sin(a1)))], [_add(cx, (R * math.cos(a2))), _add(cy, (R * math.sin(a2)))]], f.color()))
        i = (i + 1)
    f.stopAlternating()
    if _truthy((random() < 0.6)):
        f.add(S.circle(cx, cy, (f.h * uniform(0.2, 0.3)), f.color()))
    f.symbolChance = 0
L['fan_bottom'] = _L_fan_bottom


def _L_lightning_band(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    wd = (f.h * uniform(0.1, 0.18))
    d = ('M' + _s(f2((f.w * 1.05))) + ',' + _s(f2(((-f.h) * 0.05))) + ' L' + _s(f2((f.w * 0.5))) + ',' + _s(f2((f.h * 0.48))) + ' L' + _s(f2((f.w * 0.6))) + ',' + _s(f2((f.h * 0.52))) + ' L' + _s(f2(((-f.w) * 0.05))) + ',' + _s(f2((f.h * 1.05))))
    if _truthy((random() < (f.complexFactor * 1.5))):
        f.add(S.stroke(d, f.color(), (wd * 1.8), ' stroke-linejoin="miter"'))
    f.add(S.stroke(d, c, wd, ' stroke-linejoin="miter"'))
    fsc.canton_small(uniform(0.22, 0.3), [0.22, 0.22])
    f.symbolChance = (f.symbolChance * 1.1)
L['lightning_band'] = _L_lightning_band


def _L_bunting(f=None, fsc=None, *_r):
    base(f, fsc)
    cols = [f.color(), f.color(), f.color()]
    rows = (1 if _truthy((random() < 0.5)) else 2)
    r = 0
    while _truthy((r < rows)):
        y0 = (f.h * (0.18 if _truthy((rows == 1)) else (0.15 + (r * 0.42))))
        sag = (f.h * uniform(0.08, 0.15))
        n = randint(7, 12)
        tw = (f.w / n)
        def yAt(x=None, *_r):
            return _add(y0, (sag * (1 - (((x - (f.w / 2)) / (f.w / 2)) ** 2))))
        f.add(S.stroke(('M0,' + _s(f2(yAt(0))) + ' Q' + _s((f.w / 2)) + ',' + _s(f2(_add(y0, (2 * sag)))) + ' ' + _s(f.w) + ',' + _s(f2(yAt(f.w)))), _ix(cols, 0), 0.6))
        i = 0
        while _truthy((i < n)):
            xa = ((i * tw) + (tw * 0.08))
            xb = ((_add(i, 1) * tw) - (tw * 0.08))
            f.add(S.poly([[xa, yAt(xa)], [xb, yAt(xb)], [(_add(xa, xb) / 2), _add(yAt((_add(xa, xb) / 2)), (tw * 1.1))]], _ix(cols, _mod(i, 3))))
            i = (i + 1)
        r = (r + 1)
    if _truthy((rows == 1)):
        fsc.center_down(uniform(0.3, 0.4), 0.66)
    else:
        f.symbolChance = 0
L['bunting'] = _L_bunting


def _L_hourglass(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    g = (f.h * uniform(0, 0.12))
    f.add(S.poly([[0, 0], [f.w, 0], [(f.w / 2), ((f.h / 2) - g)]], c))
    f.add(S.poly([[0, f.h], [f.w, f.h], [(f.w / 2), _add((f.h / 2), g)]], c))
    if _truthy((random() < 0.5)):
        r = (f.h * uniform(0.12, 0.18))
        f.add(S.circle((f.w / 2), (f.h / 2), r, f.color()))
        fsc.center(((r / f.h) * 1.3))
    else:
        fsc.center(uniform(0.25, 0.35))
    f.symbolChance = (f.symbolChance * 1.1)
L['hourglass'] = _L_hourglass


def _L_offset_per_saltire(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    four = (random() < f.complexity)
    px = (f.w * uniform(0.25, 0.75))
    py = (f.h * uniform(0.25, 0.75))
    cs = ([c1, c2, f.color(), f.color()] if _truthy(four) else [c1, c2, c1, c2])
    for i, _it13 in enumerate(list([[[0, 0], [f.w, 0]], [[f.w, 0], [f.w, f.h]], [[f.w, f.h], [0, f.h]], [[0, f.h], [0, 0]]])):
        a, b = _unpack(_it13, 2)
        f.add(S.poly([[px, py], a, b], _ix(cs, i)))
    fsc.at(px, py, uniform(0.2, 0.3))
    f.symbolChance = (f.symbolChance * 1.1)
L['offset_per_saltire'] = _L_offset_per_saltire


def _L_tilted_tricolor(f=None, fsc=None, *_r):
    ang = (uniform(6, 22) * choice([1, (-1)]))
    D = (math.hypot(f.w, f.h) * 1.2)
    t = (' transform="rotate(' + _s(f2(ang)) + ', ' + _s((f.w / 2)) + ', ' + _s((f.h / 2)) + ')"')
    n = choice([2, 3, 3, 4])
    i = 0
    while _truthy((i < n)):
        f.add(S.rect(((f.w / 2) - (D / 2)), (((f.h / 2) - (D / 2)) + ((i * D) / n)), D, ((D / n) + 0.5), f.color(), t))
        i = (i + 1)
    fsc.center(uniform(0.35, 0.5))
    f.symbolChance = (f.symbolChance * 1.1)
L['tilted_tricolor'] = _L_tilted_tricolor


def _L_broken_stripes(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    n = choice([5, 7, 9])
    sh = (f.h / n)
    f.add(S.rect(0, 0, f.w, f.h, c1))
    i = 1
    while _truthy((i < n)):
        x = 0
        while _truthy((x < f.w)):
            len_ = (f.w * uniform(0.15, 0.5))
            dy = (sh * uniform((-0.3), 0.3))
            f.add(S.rect(x, _add((i * sh), dy), _jsmin(len_, (f.w - x)), sh, c2))
            x = _add(x, _add(len_, (f.w * uniform(0.02, 0.06))))
        i = _add(i, 2)
    f.symbolChance = (f.symbolChance * 0.6)
    fsc.center(uniform(0.3, 0.45))
L['broken_stripes'] = _L_broken_stripes


def _L_mondrian(f=None, fsc=None, *_r):
    line = f.colorFrom('black')
    white = f.colorFrom('white')
    cols = [f.colorFrom('red'), f.colorFrom('blue'), f.colorFrom('yellow')]
    lw = (f.h * uniform(0.022, 0.035))
    rects = []
    def split(x=None, y=None, w=None, h=None, depth=None, *_r):
        if _truthy((((depth == 0) or ((w < (f.w * 0.2)) and (h < (f.h * 0.25)))) or (random() < (0.15 * (4 - depth))))):
            _push(rects, [x, y, w, h])
            return
        if _truthy(((w / f.w) > (h / f.h))):
            s = (w * uniform(0.3, 0.7))
            split(x, y, s, h, (depth - 1))
            split(_add(x, s), y, (w - s), h, (depth - 1))
        else:
            s_2 = (h * uniform(0.3, 0.7))
            split(x, y, w, s_2, (depth - 1))
            split(x, _add(y, s_2), w, (h - s_2), (depth - 1))
    split(0, 0, f.w, f.h, 4)
    f.add(S.rect(0, 0, f.w, f.h, line))
    for _it14 in list(rects):
        x, y, w, h = _unpack(_it14, 4)
        f.add(S.rect(_add(x, (lw / 2)), _add(y, (lw / 2)), (w - lw), (h - lw), (choice(cols) if _truthy((random() < 0.3)) else white)))
    f.symbolChance = 0
L['mondrian'] = _L_mondrian


def _L_bauhaus_composition(f=None, fsc=None, *_r):
    f.add(S.rect(0, 0, f.w, f.h, f.color()))
    shapes = shuffleArr(['circle', 'square', 'triangle'])
    for i, s in enumerate(list(shapes)):
        c = f.color()
        x = (f.w * ((0.2 + (0.3 * i)) + uniform((-0.05), 0.05)))
        y = (f.h * uniform(0.35, 0.65))
        r = (f.h * uniform(0.2, 0.32))
        if _truthy((s == 'circle')):
            f.add(S.circle(x, y, r, c))
        elif _truthy((s == 'square')):
            f.add(S.rect((x - r), (y - r), (2 * r), (2 * r), c, (' transform="rotate(' + _s(f2(uniform((-20), 20))) + ', ' + _s(f2(x)) + ', ' + _s(f2(y)) + ')"')))
        else:
            f.add(S.poly([[x, (y - (r * 1.1))], [_add(x, (r * 1.05)), _add(y, (r * 0.75))], [(x - (r * 1.05)), _add(y, (r * 0.75))]], c))
    f.symbolChance = 0
L['bauhaus_composition'] = _L_bauhaus_composition


def shuffleArr(a=None, *_r):
    b = _slice(a)
    i = (len(b) - 1)
    while _truthy((i > 0)):
        j = math.floor((random() * _add(i, 1)))
        _t15 = _unpack([_ix(b, j), _ix(b, i)], 2)
        _setix(b, i, _t15[0])
        _setix(b, j, _t15[1])
        i = (i - 1)
    return b


def _L_red_wedge(f=None, fsc=None, *_r):
    light = f.color()
    dark = f.color()
    circ = f.color()
    wedge = f.color()
    split = (f.w * uniform(0.45, 0.6))
    f.add(S.rect(0, 0, split, f.h, light))
    f.add(S.rect(split, 0, (f.w - split), f.h, dark))
    cx = (split * 0.55)
    cy = (f.h / 2)
    r = (f.h * uniform(0.25, 0.33))
    f.add(S.circle(cx, cy, r, circ))
    f.add(S.poly([[(f.w * 0.92), (f.h * uniform(0.2, 0.4))], [(f.w * 0.92), (f.h * uniform(0.6, 0.8))], [_add(cx, (r * 0.2)), _add(cy, (uniform((-0.1), 0.1) * f.h))]], wedge))
    f.symbolChance = 0
L['red_wedge'] = _L_red_wedge


def _L_suprematist(f=None, fsc=None, *_r):
    f.add(S.rect(0, 0, f.w, f.h, f.colorFrom(choice(['white', 'white', 'yellow']))))
    tilt = uniform((-35), 35)
    n = randint(4, 8)
    i = 0
    while _truthy((i < n)):
        x = (uniform(0.1, 0.9) * f.w)
        y = (uniform(0.15, 0.85) * f.h)
        w = (f.w * uniform(0.08, 0.45))
        h = (f.h * uniform(0.03, 0.2))
        f.add(S.rect((x - (w / 2)), (y - (h / 2)), w, h, f.color(), (' transform="rotate(' + _s(f2(_add(tilt, uniform((-10), 10)))) + ', ' + _s(f2(x)) + ', ' + _s(f2(y)) + ')"')))
        i = (i + 1)
    if _truthy((random() < 0.5)):
        f.add(S.circle((uniform(0.2, 0.8) * f.w), (uniform(0.2, 0.8) * f.h), (f.h * uniform(0.06, 0.14)), f.color()))
    f.symbolChance = 0
L['suprematist'] = _L_suprematist


def _L_kente_weave(f=None, fsc=None, *_r):
    cols = [f.color(), f.color(), f.color(), f.color()]
    n = randint(5, 9)
    sw = (f.w / n)
    m = randint(4, 7)
    bh = (f.h / m)
    i = 0
    while _truthy((i < n)):
        j = 0
        while _truthy((j < m)):
            x = (i * sw)
            y = (j * bh)
            if _truthy((_mod(_add(i, j), 2) == 0)):
                f.add(S.rect(x, y, _add(sw, 0.3), _add(bh, 0.3), _ix(cols, 0)))
                k = 0
                while _truthy((k < 4)):
                    f.add(S.rect(x, _add(y, ((_add(k, 0.3) * bh) / 4)), _add(sw, 0.3), (bh / 10), _ix(cols, (1 + _mod(k, 2)))))
                    k = (k + 1)
            else:
                f.add(S.rect(x, y, _add(sw, 0.3), _add(bh, 0.3), _ix(cols, (_mod(i, 2) + 2))))
                f.add(S.rect(_add(x, (sw * 0.35)), y, (sw * 0.3), _add(bh, 0.3), _ix(cols, 0)))
            j = (j + 1)
        i = (i + 1)
    f.symbolChance = 0
L['kente_weave'] = _L_kente_weave


def _L_sawtooth_edges(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    th = (f.h * uniform(0.08, 0.14))
    n = randint(6, 14)
    tw = (f.w / n)
    i = 0
    while _truthy((i < n)):
        f.add(S.poly([[(i * tw), 0], [(_add(i, 1) * tw), 0], [(_add(i, 0.5) * tw), th]], c))
        f.add(S.poly([[(i * tw), f.h], [(_add(i, 1) * tw), f.h], [(_add(i, 0.5) * tw), (f.h - th)]], c))
        i = (i + 1)
    fsc.center(uniform(0.4, 0.55))
    f.symbolChance = (f.symbolChance * 1.4)
L['sawtooth_edges'] = _L_sawtooth_edges


def _L_hoist_panel_pinstripes(f=None, fsc=None, *_r):
    c1 = f.color()
    cb = f.color()
    cp = f.color()
    cl = f.color()
    pw = (f.w * uniform(0.35, 0.45))
    m = (f.h * 0.07)
    f.add(S.rect(0, 0, f.w, f.h, c1))
    n = randint(6, 10)
    i = 0
    while _truthy((i < n)):
        f.add(S.rect(_add(pw, m), (((_add(i, 0.5) * f.h) / n) - ((f.h / n) * 0.12)), ((f.w - pw) - m), ((f.h / n) * 0.24), cl))
        i = (i + 1)
    f.add(S.rect(m, m, (pw - m), (f.h - (2 * m)), cb))
    f.add(S.rect((m * 1.6), (m * 1.6), (pw - (2.2 * m)), (f.h - (3.2 * m)), cp))
    f.symbols = [sym(_add(m, ((pw - m) / 2)), (f.h / 2), (((pw - (2.2 * m)) / f.h) * 0.85), f)]
    f.symbolChance = 0.9
L['hoist_panel_pinstripes'] = _L_hoist_panel_pinstripes


def _L_vertical_zigzags(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    n = randint(3, 7)
    amp = ((f.w / n) * uniform(0.15, 0.3))
    k = randint(5, 10)
    f.add(S.rect(0, 0, f.w, f.h, c1))
    i = 0
    while _truthy((i < n)):
        x = ((_add(i, 0.5) * f.w) / n)
        pts = []
        j = 0
        while _truthy((j <= (2 * k))):
            _push(pts, [_add(x, (amp if _truthy(_mod(j, 2)) else (-amp))), ((j * f.h) / (2 * k))])
            j = (j + 1)
        f.add(S.stroke((_s('M') + _s(_join(_map(pts, (lambda p=None, *_r: _add((_s(f2(_ix(p, 0))) + _s(',')), f2(_ix(p, 1))))), ' L'))), c2, (f.w * uniform(0.008, 0.018))))
        i = (i + 1)
    f.symbolChance = 0
L['vertical_zigzags'] = _L_vertical_zigzags


def _L_patriarchal_cross_field(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    t = (f.h * uniform(0.09, 0.14))
    cx = ((f.w / 2) if _truthy((random() < 0.6)) else (f.w * 0.35))
    f.add(S.rect((cx - (t / 2)), (f.h * 0.08), t, (f.h * 0.84), c))
    f.add(S.rect((cx - (f.h * 0.22)), ((f.h * 0.28) - (t / 2)), (f.h * 0.44), t, c))
    f.add(S.rect((cx - (f.h * 0.34)), ((f.h * 0.5) - (t / 2)), (f.h * 0.68), t, c))
    f.symbolChance = 0
L['patriarchal_cross_field'] = _L_patriarchal_cross_field


def _L_corner_sun(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    r = (f.h * uniform(0.25, 0.35))
    n = randint(5, 9)
    R = (f.h * uniform(0.85, 1.2))
    i = 0
    while _truthy((i < n)):
        a = (((_add(i, 0.5) / n) * math.pi) / 2)
        da = (((math.pi / 2) / n) * 0.3)
        f.add(S.poly([[(r * math.cos((a - da))), (r * math.sin((a - da)))], [(R * math.cos(a)), (R * math.sin(a))], [(r * math.cos(_add(a, da))), (r * math.sin(_add(a, da)))]], c))
        i = (i + 1)
    f.add(S.circle(0, 0, (r * 0.88), c))
    f.symbolChance = 0
L['corner_sun'] = _L_corner_sun


def _L_color_blocks(f=None, fsc=None, *_r):
    nx, ny = _unpack(choice([[2, 2], [3, 2], [2, 3], [3, 3], [4, 2]]), 2)
    i = 0
    while _truthy((i < nx)):
        j = 0
        while _truthy((j < ny)):
            f.add(S.rect(((i * f.w) / nx), ((j * f.h) / ny), ((f.w / nx) + 0.3), ((f.h / ny) + 0.3), f.color()))
            j = (j + 1)
        i = (i + 1)
    fsc.center(uniform(0.3, 0.45))
    f.symbolChance = (f.symbolChance * 0.5)
L['color_blocks'] = _L_color_blocks


def _L_trapezoid_hoist(f=None, fsc=None, *_r):
    i = 0
    while _truthy((i < 3)):
        f.add(S.rect(0, ((i * f.h) / 3), f.w, ((f.h / 3) + 0.3), f.color()))
        i = (i + 1)
    a = (f.w * uniform(0.18, 0.28))
    c = f.color()
    f.add(S.poly([[0, 0], [a, (f.h / 3)], [a, ((2 * f.h) / 3)], [0, f.h]], c))
    fsc.center_left(uniform(0.18, 0.24), ((a * 0.45) / f.w))
    f.symbolChance = (f.symbolChance * 0.8)
L['trapezoid_hoist'] = _L_trapezoid_hoist


def _L_eritrea_split(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    f.add(S.poly([[0, 0], [f.w, 0], [f.w, (f.h / 2)]], c1))
    f.add(S.poly([[0, f.h], [f.w, f.h], [f.w, (f.h / 2)]], c2))
    f.add(S.poly([[0, 0], [f.w, (f.h / 2)], [0, f.h]], c3))
    fsc.center_left(uniform(0.3, 0.42), 0.22)
    f.symbolChance = (f.symbolChance * 1.4)
L['eritrea_split'] = _L_eritrea_split


def _L_golden_arrowhead(f=None, fsc=None, *_r):
    f.add(S.rect(0, 0, f.w, f.h, f.color()))
    cf1 = f.color()
    c2 = f.color()
    cf2 = f.color()
    c3 = f.color()
    e = (f.h * 0.06)
    f.add(S.poly([[0, ((-e) * 0.5)], [f.w, (f.h / 2)], [0, (f.h + (e * 0.5))]], cf1))
    f.add(S.poly([[0, (e * 0.7)], [(f.w - (e * 2.5)), (f.h / 2)], [0, (f.h - (e * 0.7))]], c2))
    ax = (f.w * uniform(0.42, 0.55))
    f.add(S.poly([[0, 0], [_add(ax, e), (f.h / 2)], [0, f.h]], cf2))
    f.add(S.poly([[0, (e * 0.9)], [(ax - e), (f.h / 2)], [0, (f.h - (e * 0.9))]], c3))
    f.symbolChance = 0
L['golden_arrowhead'] = _L_golden_arrowhead


def _L_stacked_triangles(f=None, fsc=None, *_r):
    base(f, fsc)
    cb = f.color()
    c1 = f.color()
    c2 = f.color()
    by = (f.h * 0.88)
    hw = (f.h * uniform(0.25, 0.32))
    e = (f.h * 0.04)
    f.add(S.poly([[(f.w / 2), ((f.h * 0.1) - (e * 1.5))], [_add(_add((f.w / 2), hw), e), by], [(((f.w / 2) - hw) - e), by]], cb))
    f.add(S.poly([[(f.w / 2), (f.h * 0.12)], [_add((f.w / 2), hw), by], [((f.w / 2) - hw), by]], c1))
    f.add(S.poly([[(f.w / 2), (f.h * 0.48)], [_add((f.w / 2), hw), by], [((f.w / 2) - hw), by]], c2))
    f.symbolChance = 0
L['stacked_triangles'] = _L_stacked_triangles


def _L_antigua_v(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    cs = f.color()
    f.add(S.rect(0, 0, f.w, (f.h * 0.45), c1))
    f.add(S.rect(0, (f.h * 0.45), f.w, (f.h * 0.25), c2))
    f.add(S.rect(0, (f.h * 0.7), f.w, (f.h * 0.3), c3))
    f.add(S.poly([[0, 0], [(f.w / 2), f.h], [0, f.h]], cs))
    f.add(S.poly([[f.w, 0], [(f.w / 2), f.h], [f.w, f.h]], cs))
    fsc.center_up(uniform(0.25, 0.32), 0.26)
    f.symbolChance = (f.symbolChance * 1.4)
L['antigua_v'] = _L_antigua_v


def _L_widening_rays(f=None, fsc=None, *_r):
    base(f, fsc)
    c1 = f.color()
    c2 = f.color()
    a = (f.h * uniform(0.02, 0.1))
    b = (f.h * uniform(0.18, 0.26))
    c = (f.h * uniform(0.34, 0.45))
    f.add(S.poly([[0, f.h], [f.w, a], [f.w, b]], c1))
    f.add(S.poly([[0, f.h], [f.w, b], [f.w, c]], c2))
    fsc.canton_small(uniform(0.25, 0.32), [0.24, 0.24])
    f.symbolChance = (f.symbolChance * 1.4)
L['widening_rays'] = _L_widening_rays


def _L_horizon_line(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    y = (f.h * uniform(0.42, 0.52))
    f.add(S.rect(0, y, f.w, (f.h * uniform(0.03, 0.06)), c))
    fsc.at((f.w * uniform(0.2, 0.3)), (f.h * 0.72), uniform(0.2, 0.28))
    f.symbolChance = (f.symbolChance * 1.3)
L['horizon_line'] = _L_horizon_line


def _L_lower_stripes(f=None, fsc=None, *_r):
    base(f, fsc)
    c1 = f.color()
    c2 = f.color()
    n = choice([3, 5])
    y0 = (f.h * uniform(0.5, 0.6))
    sh = (f.h * uniform(0.04, 0.07))
    i = 0
    while _truthy((i < n)):
        f.add(S.rect(0, _add(y0, (i * sh)), f.w, _add(sh, 0.3), (c2 if _truthy(_mod(i, 2)) else c1)))
        i = (i + 1)
    fsc.at((f.w * uniform(0.3, 0.42)), _add(y0, ((n * sh) / 2)), uniform(0.4, 0.55))
    f.symbolChance = (f.symbolChance * 1.2)
L['lower_stripes'] = _L_lower_stripes


def _L_hoist_bars_panel(f=None, fsc=None, *_r):
    cb = f.color()
    c1 = f.color()
    c2 = f.color()
    cp = f.color()
    m = (f.h * 0.07)
    bw = (f.w * uniform(0.08, 0.12))
    f.add(S.rect(0, 0, f.w, f.h, cb))
    f.add(S.rect(m, m, bw, (f.h - (2 * m)), c1))
    f.add(S.rect(_add(m, bw), m, bw, (f.h - (2 * m)), c2))
    px = ((m * 2) + (2 * bw))
    f.add(S.rect(px, m, ((f.w - px) - m), (f.h - (2 * m)), cp))
    f.symbols = [sym(_add(px, (((f.w - px) - m) / 2)), (f.h / 2), uniform(0.45, 0.6), f)]
    f.symbolChance = 0.9
L['hoist_bars_panel'] = _L_hoist_bars_panel


def _L_canton_seme(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    n = 9
    sh = (f.h / n)
    i = 0
    while _truthy((i < n)):
        f.add(S.rect(0, (i * sh), f.w, _add(sh, 0.3), (c2 if _truthy(_mod(i, 2)) else c1)))
        i = (i + 1)
    cw = (f.w * uniform(0.38, 0.45))
    ch = (sh * 5)
    f.add(S.rect(0, 0, cw, ch, c1))
    f.symbols = []
    j = 0
    while _truthy((j < 3)):
        i_2 = 0
        while _truthy((i_2 < 3)):
            _push(f.symbols, sym(_add((cw * (0.2 + (0.3 * i_2))), ((cw * 0.15) if _truthy(_mod(j, 2)) else 0)), (ch * (0.2 + (0.3 * j))), 0.1, f))
            i_2 = (i_2 + 1)
        j = (j + 1)
    f.symbols = _filter(f.symbols, (lambda s=None, *_r: (s.x < (cw * 0.92))))
    f.symbolChance = 1
L['canton_seme'] = _L_canton_seme


def _L_sami_style(f=None, fsc=None, *_r):
    cl = f.color()
    cr = f.color()
    b1 = f.color()
    b2 = f.color()
    x0 = (f.w * uniform(0.33, 0.42))
    bw = (f.w * 0.06)
    f.add(S.rect(0, 0, x0, f.h, cl))
    f.add(S.rect(x0, 0, bw, f.h, b1))
    f.add(S.rect(_add(x0, bw), 0, bw, f.h, b2))
    f.add(S.rect(_add(x0, (2 * bw)), 0, f.w, f.h, cr))
    cx = _add(x0, bw)
    r = (f.h * uniform(0.24, 0.32))
    sw = (f.h * uniform(0.06, 0.09))
    f.add(('<path d="M' + _s(f2(cx)) + ',' + _s(f2(((f.h / 2) - r))) + ' A' + _s(f2(r)) + ',' + _s(f2(r)) + ' 0 0 0 ' + _s(f2(cx)) + ',' + _s(f2(_add((f.h / 2), r))) + '" fill="none" stroke="' + _s(cr) + '" stroke-width="' + _s(f2(sw)) + '"/>'))
    f.add(('<path d="M' + _s(f2(cx)) + ',' + _s(f2(((f.h / 2) - r))) + ' A' + _s(f2(r)) + ',' + _s(f2(r)) + ' 0 0 1 ' + _s(f2(cx)) + ',' + _s(f2(_add((f.h / 2), r))) + '" fill="none" stroke="' + _s(cl) + '" stroke-width="' + _s(f2(sw)) + '"/>'))
    f.symbolChance = 0
L['sami_style'] = _L_sami_style


def _L_signal_square_center(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    s = (f.h * uniform(0.4, 0.6))
    f.add(S.rect(((f.w / 2) - (s * 0.75)), ((f.h / 2) - (s / 2)), (s * 1.5), s, c))
    if _truthy((random() < 0.4)):
        s2 = (s * 0.5)
        f.add(S.rect(((f.w / 2) - (s2 * 0.75)), ((f.h / 2) - (s2 / 2)), (s2 * 1.5), s2, f.color()))
    f.symbolChance = 0
L['signal_square_center'] = _L_signal_square_center


def _L_unequal_bands(f=None, fsc=None, *_r):
    ratios = choice([[2, 1, 2], [1, 3, 1], [1, 1, 3], [3, 1, 1], [2, 1, 1, 2], [1, 2, 2, 1], [3, 1, 3], [1, 1, 2]])
    vertical = (random() < 0.3)
    total = _reduce(ratios, (lambda a=None, b=None, *_r: _add(a, b)), 0)
    size = (f.w if _truthy(vertical) else f.h)
    cols = JSObj({})
    p = 0
    for i, r in enumerate(list(ratios)):
        key = _jsmin(i, ((len(ratios) - 1) - i))
        sym2 = (random() < 0.5)
        c = (_ix(cols, key) if _truthy((sym2 and _ix(cols, key))) else _setix(cols, key, f.color()))
        len_ = ((size * r) / total)
        f.add((S.rect(p, 0, _add(len_, 0.3), f.h, c) if _truthy(vertical) else S.rect(0, p, f.w, _add(len_, 0.3), c)))
        p = _add(p, len_)
    fsc.default_center_center_left(uniform(0.3, 0.5))
    f.symbolChance = (f.symbolChance * 1.1)
L['unequal_bands'] = _L_unequal_bands


def _L_four_corner_bars(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    r = (f.h * uniform(0.18, 0.24))
    a = (math.atan2(f.h, f.w) / D2R)
    ca = f.color()
    cb = f.color()
    f.add(S.path(('M' + _s(f2(((f.w / 2) - r))) + ',' + _s((f.h / 2)) + ' A' + _s(f2(r)) + ',' + _s(f2(r)) + ' 0 0 1 ' + _s(f2(_add((f.w / 2), r))) + ',' + _s((f.h / 2)) + ' Z'), ca, (' transform="rotate(' + _s(f2(a)) + ', ' + _s((f.w / 2)) + ', ' + _s((f.h / 2)) + ')"')))
    f.add(S.path(('M' + _s(f2(((f.w / 2) - r))) + ',' + _s((f.h / 2)) + ' A' + _s(f2(r)) + ',' + _s(f2(r)) + ' 0 0 0 ' + _s(f2(_add((f.w / 2), r))) + ',' + _s((f.h / 2)) + ' Z'), cb, (' transform="rotate(' + _s(f2(a)) + ', ' + _s((f.w / 2)) + ', ' + _s((f.h / 2)) + ')"')))
    bw = (f.h * 0.2)
    bh = (f.h * 0.035)
    gap = (f.h * 0.025)
    for _it16 in list([[0.17, 0.2, ((-a) + 90)], [0.83, 0.2, _add(a, 90)], [0.17, 0.8, _add(a, 90)], [0.83, 0.8, ((-a) + 90)]]):
        gx, gy, rot = _unpack(_it16, 3)
        x = (gx * f.w)
        y = (gy * f.h)
        g = ''
        k = 0
        while _truthy((k < 3)):
            yy = (((y - (1.5 * bh)) - gap) + (k * _add(bh, gap)))
            if _truthy((random() < 0.5)):
                g = _add(g, S.rect((x - (bw / 2)), yy, bw, bh, c))
            else:
                g = _add(g, _add(S.rect((x - (bw / 2)), yy, (bw * 0.44), bh, c), S.rect(_add(x, (bw * 0.06)), yy, (bw * 0.44), bh, c)))
            k = (k + 1)
        f.add(('<g transform="rotate(' + _s(f2(rot)) + ', ' + _s(f2(x)) + ', ' + _s(f2(y)) + ')">' + _s(g) + '</g>'))
    f.symbolChance = 0
L['four_corner_bars'] = _L_four_corner_bars


def wave(x0=None, x1=None, y=None, amp=None, per=None, ph=0, n=48, *_r):
    pts = []
    i = 0
    while _truthy((i <= n)):
        _push(pts, [_add(x0, (((x1 - x0) * i) / n)), _add(y, (amp * math.sin(_add(ph, ((((2 * math.pi) * per) * i) / n)))))])
        i = (i + 1)
    return pts


def vwave(y0=None, y1=None, x=None, amp=None, per=None, ph=0, n=48, *_r):
    pts = []
    i = 0
    while _truthy((i <= n)):
        _push(pts, [_add(x, (amp * math.sin(_add(ph, ((((2 * math.pi) * per) * i) / n))))), _add(y0, (((y1 - y0) * i) / n))])
        i = (i + 1)
    return pts


def openD(pts=None, *_r):
    return (_s('M') + _s(_join(_map(pts, (lambda p=None, *_r: _add((_s(f2(_ix(p, 0))) + _s(',')), f2(_ix(p, 1))))), ' L')))


def rectD(x=None, y=None, w=None, h=None, *_r):
    return ('M' + _s(f2(x)) + ',' + _s(f2(y)) + ' L' + _s(f2(_add(x, w))) + ',' + _s(f2(y)) + ' L' + _s(f2(_add(x, w))) + ',' + _s(f2(_add(y, h))) + ' L' + _s(f2(x)) + ',' + _s(f2(_add(y, h))) + ' z')


def starPts(x=None, y=None, r=None, n=5, ri=0.4, rot=None, *_r):
    if rot is None: rot = ((-math.pi) / 2)
    pts = []
    i = 0
    while _truthy((i < (2 * n))):
        rr = ((r * ri) if _truthy(_mod(i, 2)) else r)
        a = _add(rot, ((math.pi * i) / n))
        _push(pts, [_add(x, (rr * math.cos(a))), _add(y, (rr * math.sin(a)))])
        i = (i + 1)
    return pts


def miniPattern(f=None, x=None, y=None, w=None, h=None, kind=None, *_r):
    out = []
    c1 = f.color()
    s = _jsmin(w, h)
    _push(out, S.rect(x, y, w, h, c1))
    cx = _add(x, (w / 2))
    cy = _add(y, (h / 2))
    if _truthy((kind == 'union')):
        c2 = f.color()
        c3 = f.color()
        for _it17 in list([[x, y, _add(x, w), _add(y, h)], [_add(x, w), y, x, _add(y, h)]]):
            a, b, c, d = _unpack(_it17, 4)
            _push(out, S.line(a, b, c, d, c2, (s * 0.2)))
            _push(out, S.line(a, b, c, d, c3, (s * 0.07)))
        _push(out, S.rect((cx - (s * 0.17)), y, (s * 0.34), h, c2))
        _push(out, S.rect(x, (cy - (s * 0.17)), w, (s * 0.34), c2))
        _push(out, S.rect((cx - (s * 0.1)), y, (s * 0.2), h, c3))
        _push(out, S.rect(x, (cy - (s * 0.1)), w, (s * 0.2), c3))
    elif _truthy((kind == 'cross')):
        c2_2 = f.color()
        _push(out, S.rect((cx - (s * 0.11)), y, (s * 0.22), h, c2_2))
        _push(out, S.rect(x, (cy - (s * 0.11)), w, (s * 0.22), c2_2))
    elif _truthy((kind == 'saltire')):
        c2_3 = f.color()
        _push(out, S.line(x, y, _add(x, w), _add(y, h), c2_3, (s * 0.2)))
        _push(out, S.line(_add(x, w), y, x, _add(y, h), c2_3, (s * 0.2)))
    elif _truthy((kind == 'stripes_h')):
        n = randint(3, 5)
        cs = [c1, f.color(), f.color()]
        i = 0
        while _truthy((i < n)):
            _push(out, S.rect(x, _add(y, ((i * h) / n)), w, ((h / n) + 0.3), _ix(cs, _mod(i, len(cs)))))
            i = (i + 1)
    elif _truthy((kind == 'stripes_v')):
        cs_2 = [c1, f.color(), f.color()]
        i_2 = 0
        while _truthy((i_2 < 3)):
            _push(out, S.rect(_add(x, ((i_2 * w) / 3)), y, ((w / 3) + 0.3), h, _ix(cs_2, i_2)))
            i_2 = (i_2 + 1)
    elif _truthy((kind == 'checks')):
        c2_4 = f.color()
        rows = 2
        n_2 = _jsmax(3, _jsround((w / (h * 0.18))))
        sq = (w / n_2)
        by = (cy - sq)
        i_3 = 0
        while _truthy((i_3 < n_2)):
            j = 0
            while _truthy((j < rows)):
                if _truthy(_mod(_add(i_3, j), 2)):
                    _push(out, S.rect(_add(x, (i_3 * sq)), _add(by, (j * sq)), _add(sq, 0.2), _add(sq, 0.2), c2_4))
                j = (j + 1)
            i_3 = (i_3 + 1)
    elif _truthy((kind == 'bend')):
        c2_5 = f.color()
        _push(out, S.line(x, y, _add(x, w), _add(y, h), c2_5, (s * 0.28)))
    clipped(f, rectD(x, y, w, h), out)


def ermineSpot(x=None, y=None, s=None, col=None, *_r):
    return _add(_add(_add(S.circle((x - (s * 0.2)), (y - (s * 0.42)), (s * 0.11), col), S.circle(x, (y - (s * 0.55)), (s * 0.11), col)), S.circle(_add(x, (s * 0.2)), (y - (s * 0.42)), (s * 0.11), col)), S.poly([[x, (y - (s * 0.38))], [_add(x, (s * 0.14)), _add(y, (s * 0.3))], [_add(x, (s * 0.3)), _add(y, (s * 0.52))], [x, _add(y, (s * 0.4))], [(x - (s * 0.3)), _add(y, (s * 0.52))], [(x - (s * 0.14)), _add(y, (s * 0.3))]], col))


def ermineField(x0=None, y0=None, w=None, h=None, col=None, nx=None, *_r):
    out = []
    sx = (w / nx)
    ny = _jsmax(2, _jsround((h / sx)))
    sy = (h / ny)
    j = 0
    while _truthy((j < ny)):
        i = 0
        while _truthy((i < _add(nx, 1))):
            x = _add(x0, (_add(i, (0 if _truthy(_mod(j, 2)) else 0.5)) * sx))
            y = _add(y0, (_add(j, 0.5) * sy))
            if _truthy(((x > x0) and (x < _add(x0, w)))):
                _push(out, ermineSpot(x, y, (_jsmin(sx, sy) * 0.55), col))
            i = (i + 1)
        j = (j + 1)
    return out


def _L_oblique_fan(f=None, fsc=None, *_r):
    n = randint(3, 6)
    total = (f.w + f.h)
    cuts = [0]
    i = 1
    while _truthy((i < n)):
        _push(cuts, ((total * _add(i, uniform((-0.25), 0.25))) / n))
        i = (i + 1)
    _push(cuts, total)
    def pt(t=None, *_r):
        return ([t, 0] if _truthy((t <= f.w)) else [f.w, (t - f.w)])
    i_2 = 0
    while _truthy((i_2 < n)):
        a = _ix(cuts, i_2)
        b = _ix(cuts, _add(i_2, 1))
        pts = [[0, f.h], ([0, 0] if _truthy((i_2 == 0)) else pt(a))]
        if _truthy(((a < f.w) and (b > f.w))):
            _push(pts, [f.w, 0])
        _push(pts, ([f.w, f.h] if _truthy((i_2 == (n - 1))) else pt(b)))
        f.add(S.poly(pts, f.color()))
        i_2 = (i_2 + 1)
    f.symbolChance = 0
L['oblique_fan'] = _L_oblique_fan


def _L_reunion_rays(f=None, fsc=None, *_r):
    sky = f.color()
    cr = f.color()
    ct = f.color()
    ax = (f.w / 2)
    ay = (f.h * uniform(0.45, 0.58))
    R = (f.w * 2)
    f.add(S.rect(0, 0, f.w, f.h, sky))
    k = choice([3, 5, 5, 7])
    span = (uniform(55, 75) * D2R)
    dw = uniform(0.035, 0.06)
    i = 0
    while _truthy((i < k)):
        a = ((-span) + (((2 * span) * i) / (k - 1)))
        f.add(S.poly([[ax, ay], [_add(ax, (R * math.sin((a - dw)))), (ay - (R * math.cos((a - dw))))], [_add(ax, (R * math.sin(_add(a, dw)))), (ay - (R * math.cos(_add(a, dw))))]], cr))
        i = (i + 1)
    f.add(S.poly([[ax, ay], [(f.w * uniform(1, 1.2)), f.h], [((-f.w) * uniform(0, 0.2)), f.h]], ct))
    f.symbolChance = 0
L['reunion_rays'] = _L_reunion_rays


def _L_arrow_and_triangles(f=None, fsc=None, *_r):
    bg = f.color()
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    g = (f.h * 0.05)
    xm = (f.w * 0.44)
    f.add(S.rect(0, 0, f.w, f.h, bg))
    f.add(S.poly([[0, 0], [(xm * 0.8), 0], [0, ((f.h / 2) - (g * 4))]], c1))
    f.add(S.poly([[0, f.h], [(xm * 0.8), f.h], [0, ((f.h / 2) + (g * 4))]], c1))
    f.add(S.poly([[(g * 1.5), ((f.h / 2) - (g * 2))], [(xm - g), g], [(xm - g), ((f.h / 2) - g)]], c1))
    f.add(S.poly([[(g * 1.5), ((f.h / 2) + (g * 2))], [(xm - g), (f.h - g)], [(xm - g), _add((f.h / 2), g)]], c1))
    sw = (f.h * 0.035)
    f.add(S.stroke(P([[_add(xm, g), g], [(f.w - g), g], [_add(xm, g), ((f.h / 2) - (g * 2))]]), c2, sw))
    f.add(S.stroke(P([[_add(xm, g), (f.h - g)], [(f.w - g), (f.h - g)], [_add(xm, g), ((f.h / 2) + (g * 2))]]), c2, sw))
    ah = (f.h * 0.07)
    x0 = _add(xm, (g * 2.5))
    x1 = (f.w - (g * 1.2))
    arrow = [[x0, ((f.h / 2) - (ah / 2))], [(x1 - ah), ((f.h / 2) - (ah / 2))], [x1, (f.h / 2)], [(x1 - ah), ((f.h / 2) + (ah / 2))], [x0, ((f.h / 2) + (ah / 2))]]
    f.add(S.poly(arrow, c3))
    f.add(S.stroke(P(arrow), c2, (sw * 0.6)))
    f.symbolChance = 0
L['arrow_and_triangles'] = _L_arrow_and_triangles


def _L_wavy_tribands(f=None, fsc=None, *_r):
    n = choice([2, 3, 3, 4])
    cs = []
    i = 0
    while _truthy((i < n)):
        _push(cs, f.color())
        i = (i + 1)
    amp = (f.h * uniform(0.025, 0.06))
    per = uniform(1.5, 3.5)
    ph = uniform(0, 6)
    fim = (random() < 0.5)
    cf = (f.color() if _truthy(fim) else None)
    f.add(S.rect(0, 0, f.w, f.h, _ix(cs, (n - 1))))
    k = (n - 1)
    while _truthy((k >= 1)):
        y = (((f.h * k) / n) + (f.h * uniform((-0.05), 0.05)))
        f.add(S.poly([[0, (-1)], [f.w, (-1)], *_reverse(wave(0, f.w, y, amp, per, ph))], _ix(cs, (k - 1))))
        if _truthy(fim):
            f.add(S.stroke(openD(wave((-2), (f.w + 2), y, amp, per, ph)), cf, (f.h * uniform(0.035, 0.06))))
        k = (k - 1)
    fsc.default_center_canton_small(uniform(0.3, 0.45), 0.4)
    f.symbolChance = (f.symbolChance * 0.9)
L['wavy_tribands'] = _L_wavy_tribands


def _L_base_waves(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    lc = (c1 if _truthy((random() < 0.6)) else f.color())
    f.add(S.rect(0, 0, f.w, f.h, c1))
    yb = (f.h * uniform(0.58, 0.74))
    amp = (f.h * uniform(0.02, 0.045))
    per = uniform(2.5, 5)
    ph = uniform(0, 6)
    f.add(S.poly([*wave(0, f.w, yb, amp, per, ph), [f.w, (f.h + 1)], [0, (f.h + 1)]], c2))
    k = randint(1, 3)
    gap = ((f.h - yb) / _add(k, 1))
    i = 1
    while _truthy((i <= k)):
        f.add(S.stroke(openD(wave((-2), (f.w + 2), _add(yb, (i * gap)), amp, per, ph)), lc, (gap * uniform(0.28, 0.42))))
        i = (i + 1)
    f.symbols = [sym((f.w / 2), (yb * 0.5), _jsmin(0.55, ((yb / f.h) * 0.75)), f)]
    f.symbolChance = (f.symbolChance * 1.6)
L['base_waves'] = _L_base_waves


def _L_pale_wavy_fimbriated(f=None, fsc=None, *_r):
    c1 = f.color()
    cp = f.color()
    cr = f.color()
    pw = (f.w * uniform(0.18, 0.3))
    f.add(S.rect(0, 0, f.w, f.h, c1))
    f.add(S.rect(((f.w / 2) - (pw / 2)), 0, pw, f.h, cp))
    f.add(S.stroke(openD(vwave((-2), (f.h + 2), (f.w / 2), (pw * uniform(0.12, 0.22)), uniform(1.5, 3), uniform(0, 6))), cr, (pw * uniform(0.3, 0.42))))
    if _truthy((random() < 0.35)):
        t = (f.h * 0.06)
        f.add(S.stroke(rectD((t / 2), (t / 2), (f.w - t), (f.h - t)), f.color(), t))
    f.symbols = [sym((f.w * 0.2), (f.h / 2), 0.35, f), sym((f.w * 0.8), (f.h / 2), 0.35, f)]
    groupSymbols(f, ('diff' if _truthy((random() < 0.6)) else 'same'))
    f.symbolChance = 0.35
L['pale_wavy_fimbriated'] = _L_pale_wavy_fimbriated


def _L_fess_thin_triple(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    T = (f.h * uniform(0.08, 0.14))
    parts = choice([3, 5, 5])
    pt = (T / parts)
    i = 0
    while _truthy((i < parts)):
        f.add(S.rect(0, (((f.h / 2) - (T / 2)) + (i * pt)), f.w, pt, c))
        i = _add(i, 2)
    fsc.center(uniform(0.4, 0.55))
    f.symbolChance = (f.symbolChance * 1.6)
L['fess_thin_triple'] = _L_fess_thin_triple


def _L_hoist_double_bars(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    x0 = (f.w * uniform(0.04, 0.1))
    bw = (f.w * uniform(0.035, 0.065))
    gap = (bw * uniform(0.4, 1))
    if _truthy((random() < 0.5)):
        f.add(S.rect(x0, 0, _add((2 * bw), gap), f.h, f.color()))
    f.add(S.rect(x0, 0, bw, f.h, c))
    f.add(S.rect(_add(_add(x0, bw), gap), 0, bw, f.h, c))
    xe = _add(_add(x0, (2 * bw)), gap)
    if _truthy((random() < 0.3)):
        f.add(S.rect((f.w - xe), 0, bw, f.h, c))
        f.add(S.rect(((f.w - x0) - bw), 0, bw, f.h, c))
        fsc.center(uniform(0.4, 0.55))
    else:
        fsc.center_right(uniform(0.4, 0.55), ((_add(xe, f.w) / 2) / f.w))
    f.symbolChance = (f.symbolChance * 1.5)
L['hoist_double_bars'] = _L_hoist_double_bars


def _L_stripes_checkered_hoist(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    n = randint(6, 10)
    sh = (f.h / n)
    i = 0
    while _truthy((i < n)):
        f.add(S.rect(0, (i * sh), f.w, _add(sh, 0.3), (c2 if _truthy(_mod(i, 2)) else c1)))
        i = (i + 1)
    def cols(x0=None, *_r):
        i = 0
        while _truthy((i < 2)):
            j = 0
            while _truthy((j < n)):
                f.add(S.rect(_add(x0, (i * sh)), (j * sh), _add(sh, 0.3), _add(sh, 0.3), (c1 if _truthy(_mod(_add(i, j), 2)) else c2)))
                j = (j + 1)
            i = (i + 1)
    cols(0)
    if _truthy((random() < 0.4)):
        cols((f.w - (2 * sh)))
    if _truthy((random() < 0.55)):
        fsc.center(uniform(0.45, 0.62))
        f.symbolChance = (f.symbolChance * 1.4)
    else:
        f.symbolChance = 0
L['stripes_checkered_hoist'] = _L_stripes_checkered_hoist


def _L_meander_stripes(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    k = randint(2, 4)
    t = (f.h * uniform(0.05, 0.08))
    gap = (t * uniform(0.7, 1.2))
    f.add(S.rect(0, 0, f.w, f.h, c1))
    y0 = (f.h * uniform(0.45, 0.6))
    i = 1
    while _truthy((i < k)):
        f.add(S.rect(0, (_add(y0, (i * _add(t, gap))) - (t / 2)), f.w, t, c2))
        i = (i + 1)
    u = (f.h * uniform(0.12, 0.2))
    m = randint(1, 2)
    pts = [[(-2), y0]]
    j = 0
    while _truthy((j < m)):
        xa = (f.w * (0.08 + (j * 0.28)))
        xb = _add(xa, (f.w * uniform(0.07, 0.11)))
        _push(pts, [xa, y0], [xa, (y0 - u)], [xb, (y0 - u)], [xb, y0])
        j = (j + 1)
    _push(pts, [(f.w + 2), y0])
    f.add(S.stroke(openD(pts), c2, t, ' stroke-linejoin="miter"'))
    fsc.canton_small(0.22, [0.2, 0.2])
    f.symbolChance = (f.symbolChance * 0.4)
L['meander_stripes'] = _L_meander_stripes


def _L_lattice_band(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    y1 = (f.h * uniform(0.28, 0.36))
    y2 = (f.h - y1)
    lt = (f.h * 0.025)
    n = randint(3, 6)
    f.add(S.rect(0, 0, f.w, f.h, c1))
    for y in list([(y1 - (lt * 2.5)), y1, y2, _add(y2, (lt * 2.5))]):
        f.add(S.rect(0, (y - (lt / 2)), f.w, lt, c2))
    amp = (((y2 - y1) / 2) - (lt * 2))
    cy = (f.h / 2)
    sw = (f.h * uniform(0.035, 0.055))
    f.add(S.stroke(openD(zigzagPts((-2), (f.w + 2), _add(cy, (amp / 2)), amp, n, (-1))), c2, sw))
    f.add(S.stroke(openD(zigzagPts((-2), (f.w + 2), (cy - (amp / 2)), amp, n, 1)), c2, sw))
    f.symbolChance = 0
L['lattice_band'] = _L_lattice_band


def _L_bent_stripes_roundel(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    n = choice([5, 7, 9])
    A = (f.h * uniform(0.08, 0.16))
    down = (1 if _truthy((random() < 0.5)) else (-1))
    f.add(S.rect(0, 0, f.w, f.h, (c1 if _truthy(_mod(n, 2)) else c2)))
    k = (n - 1)
    while _truthy((k >= 1)):
        pts = [[f.w, ((-A) * 2)], [0, ((-A) * 2)]]
        s = 0
        while _truthy((s <= 40)):
            x = ((f.w * s) / 40)
            _push(pts, [x, (((f.h * k) / n) + ((down * A) * (math.sin(((math.pi * x) / f.w)) - 0.5)))])
            s = (s + 1)
        f.add(S.poly(pts, (c1 if _truthy(_mod(k, 2)) else c2)))
        k = (k - 1)
    r = (f.h * uniform(0.25, 0.32))
    f.add(S.circle((f.w / 2), (f.h / 2), r, c2))
    f.add(('<circle cx="' + _s(f2((f.w / 2))) + '" cy="' + _s(f2((f.h / 2))) + '" r="' + _s(f2((r * 0.86))) + '" fill="' + _s(c1) + '" stroke="none"/>'))
    f.symbols = [sym((f.w / 2), (f.h / 2), ((r * 1.3) / f.h), f)]
    f.symbolChance = 0.9
L['bent_stripes_roundel'] = _L_bent_stripes_roundel


def _L_bend_charged(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    bw = (f.h * uniform(0.24, 0.34))
    sin = (random() < 0.3)
    p0 = ([0, f.h] if _truthy(sin) else [0, 0])
    p1 = ([f.w, 0] if _truthy(sin) else [f.w, f.h])
    dx = (_ix(p1, 0) - _ix(p0, 0))
    dy = (_ix(p1, 1) - _ix(p0, 1))
    len_ = math.hypot(dx, dy)
    ux = (dx / len_)
    uy = (dy / len_)
    nx = (-uy)
    ny = ux
    ext = 20
    def line(off=None, col=None, sw=None, *_r):
        return f.add(S.line(((_ix(p0, 0) - (ux * ext)) + (nx * off)), ((_ix(p0, 1) - (uy * ext)) + (ny * off)), _add(_add(_ix(p1, 0), (ux * ext)), (nx * off)), _add(_add(_ix(p1, 1), (uy * ext)), (ny * off)), col, sw))
    line(0, c, bw)
    if _truthy((random() < 0.5)):
        cc = (c if _truthy((random() < 0.5)) else f.color())
        ct = (f.h * 0.03)
        o = ((bw / 2) + (ct * 1.6))
        line(o, cc, ct)
        line((-o), cc, ct)
    three = (random() < 0.65)
    ts = ([0.25, 0.5, 0.75] if _truthy(three) else [0.5])
    f.symbols = _map(ts, (lambda t=None, *_r: sym(_add(_ix(p0, 0), (dx * t)), _add(_ix(p0, 1), (dy * t)), ((bw / f.h) * (0.7 if _truthy(three) else 0.85)), f)))
    f.symbolChance = 0.85
L['bend_charged'] = _L_bend_charged


def _L_trigram(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    six = (random() < 0.25)
    n = (6 if _truthy(six) else 3)
    bw = (f.w * uniform(0.42, 0.55))
    bh = (f.h * (0.06 if _truthy(six) else uniform(0.08, 0.11)))
    gap = (bh * (0.7 if _truthy(six) else 0.75))
    brk = (bw * 0.12)
    tot = ((n * bh) + ((n - 1) * gap))
    y0 = ((f.h - tot) / 2)
    x0 = ((f.w - bw) / 2)
    i = 0
    while _truthy((i < n)):
        y = _add(y0, (i * _add(bh, gap)))
        if _truthy((random() < 0.5)):
            f.add(S.rect(x0, y, bw, bh, c))
        else:
            f.add(S.rect(x0, y, ((bw - brk) / 2), bh, c))
            f.add(S.rect(_add(x0, (_add(bw, brk) / 2)), y, ((bw - brk) / 2), bh, c))
        i = (i + 1)
    f.symbolChance = 0
L['trigram'] = _L_trigram


def _L_canadian_pale(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = (c1 if _truthy((random() < 0.7)) else f.color())
    q = (f.w * uniform(0.22, 0.27))
    f.add(S.rect(0, 0, q, f.h, c1))
    f.add(S.rect(q, 0, (f.w - (2 * q)), f.h, c2))
    f.add(S.rect((f.w - q), 0, q, f.h, c3))
    fsc.center(uniform(0.5, 0.7))
    f.symbolChance = (f.symbolChance * 1.8)
L['canadian_pale'] = _L_canadian_pale


def _L_symmetric_stripes(f=None, fsc=None, *_r):
    k = randint(2, 4)
    cs = []
    ws = []
    i = 0
    while _truthy((i <= k)):
        _push(cs, f.color())
        _push(ws, uniform(0.3, 1.5))
        i = (i + 1)
    _setix(ws, k, (_ix(ws, k) * uniform(1.2, 2.5)))
    tot = _add((2 * _reduce(_slice(ws, 0, k), (lambda s=None, x=None, *_r: _add(s, x)), 0)), _ix(ws, k))
    y = 0
    seq = [*_keys(_array(k)), k, *_reverse([*_keys(_array(k))])]
    for i_2 in list(seq):
        hh = ((f.h * _ix(ws, i_2)) / tot)
        f.add(S.rect(0, y, f.w, _add(hh, 0.3), _ix(cs, i_2)))
        y = _add(y, hh)
    fsc.center(uniform(0.45, 0.6))
    f.symbolChance = (f.symbolChance * 1.4)
L['symmetric_stripes'] = _L_symmetric_stripes


def _L_per_pale_fimbriated(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    cp = f.color()
    cf = f.color()
    pw = (f.w * uniform(0.05, 0.09))
    fw = (pw * uniform(0.3, 0.5))
    x = (f.w * uniform(0.42, 0.58))
    f.add(S.rect(0, 0, x, f.h, c1))
    f.add(S.rect(x, 0, (f.w - x), f.h, c2))
    f.add(S.rect(((x - (pw / 2)) - fw), 0, _add(pw, (2 * fw)), f.h, cf))
    f.add(S.rect((x - (pw / 2)), 0, pw, f.h, cp))
    f.symbols = [sym(x, (f.h / 2), uniform(0.35, 0.5), f)]
    f.symbolChance = 0.6
L['per_pale_fimbriated'] = _L_per_pale_fimbriated


def _L_charge_hoist_stripes_fly(f=None, fsc=None, *_r):
    c1 = f.color()
    x0 = (f.w * uniform(0.33, 0.45))
    n = randint(2, 4)
    f.add(S.rect(0, 0, f.w, f.h, c1))
    cs = [f.color(), f.color(), c1]
    i = 0
    while _truthy((i < n)):
        f.add(S.rect(x0, ((i * f.h) / n), (f.w - x0), ((f.h / n) + 0.3), _ix(cs, _mod(i, len(cs)))))
        i = (i + 1)
    f.symbols = [sym((x0 / 2), (f.h / 2), _jsmin(0.62, ((x0 / f.h) * 0.85)), f)]
    f.symbolChance = (f.symbolChance * 1.7)
L['charge_hoist_stripes_fly'] = _L_charge_hoist_stripes_fly


def _L_quarterly_mixed(f=None, fsc=None, *_r):
    kinds = _slice(shuffleArr(['plain', 'plain', 'stripes_h', 'checks', 'saltire', 'bend', 'cross']), 0, 4)
    if _truthy((not _truthy(_includes(kinds, 'plain')))):
        _setix(kinds, randint(0, 3), 'plain')
    qw = (f.w / 2)
    qh = (f.h / 2)
    f.symbols = []
    for i, _it18 in enumerate(list([[0, 0], [qw, 0], [0, qh], [qw, qh]])):
        x, y = _unpack(_it18, 2)
        miniPattern(f, x, y, qw, qh, _ix(kinds, i))
        if _truthy((_ix(kinds, i) == 'plain')):
            s = sym(_add(x, (qw / 2)), _add(y, (qh / 2)), 0.32, f)
            s.g = i
            _push(f.symbols, s)
    f.symbolChance = 0.95
L['quarterly_mixed'] = _L_quarterly_mixed


def _L_staircase_charged(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    k = randint(3, 5)
    sw = (f.w / k)
    f.add(S.rect(0, 0, f.w, f.h, c1))
    ys = []
    i = 0
    while _truthy((i < k)):
        _push(ys, ((f.h * _add(i, 1)) / _add(k, 1)))
        i = (i + 1)
    pts = [[0, f.h], [0, _ix(ys, 0)]]
    i_2 = 0
    while _truthy((i_2 < k)):
        _push(pts, [(_add(i_2, 1) * sw), _ix(ys, i_2)])
        if _truthy((i_2 < (k - 1))):
            _push(pts, [(_add(i_2, 1) * sw), _ix(ys, _add(i_2, 1))])
        i_2 = (i_2 + 1)
    _push(pts, [f.w, f.h])
    f.add(S.poly(pts, c2))
    sh = (f.h / _add(k, 1))
    idx = [*_unique([0, math.floor(((k - 1) / 2)), (k - 1)])]
    f.symbols = _map(idx, (lambda i=None, *_r: sym((_add(i, 0.5) * sw), _add(_ix(ys, i), (sh * 0.55)), ((_jsmin(sw, sh) / f.h) * 0.75), f)))
    groupSymbols(f, ('diff' if _truthy((random() < 0.6)) else 'same'))
    f.symbolChance = 0.9
L['staircase_charged'] = _L_staircase_charged


def _L_half_waves(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    x = (f.w / 2)
    f.add(S.rect(0, 0, f.w, f.h, c1))
    out = [S.rect(x, 0, (f.w - x), f.h, c2)]
    n = randint(3, 6)
    amp = (f.h * 0.03)
    ph = uniform(0, 6)
    i = 1
    while _truthy((i <= n)):
        _push(out, S.stroke(openD(wave((x - 2), (f.w + 2), ((f.h * (i - 0.3)) / n), amp, 2.5, ph)), c3, ((f.h / n) * 0.3)))
        i = (i + 1)
    clipped(f, rectD(x, 0, (f.w - x), f.h), out)
    fsc.center_left(uniform(0.4, 0.55), 0.25)
    f.symbolChance = (f.symbolChance * 1.5)
L['half_waves'] = _L_half_waves


def _L_per_bend_two_charges(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    sin = (random() < 0.5)
    wavy = (random() < 0.4)
    f.add(S.rect(0, 0, f.w, f.h, c1))
    a = ([0, f.h] if _truthy(sin) else [0, 0])
    b = ([f.w, 0] if _truthy(sin) else [f.w, f.h])
    edge = None
    if _truthy(wavy):
        dx = (_ix(b, 0) - _ix(a, 0))
        dy = (_ix(b, 1) - _ix(a, 1))
        len_ = math.hypot(dx, dy)
        nx = ((-dy) / len_)
        ny = (dx / len_)
        amp = (f.h * uniform(0.05, 0.09))
        per = uniform(1, 2)
        ph = uniform(0, 6)
        edge = []
        i = 0
        while _truthy((i <= 48)):
            t = (i / 48)
            o = ((amp * math.sin((math.pi * t))) * math.sin(_add(ph, (((2 * math.pi) * per) * t))))
            _push(edge, [_add(_add(_ix(a, 0), (dx * t)), (nx * o)), _add(_add(_ix(a, 1), (dy * t)), (ny * o))])
            i = (i + 1)
    else:
        edge = [a, b]
    f.add(S.poly(([*edge, [f.w, f.h]] if _truthy(sin) else [*edge, [0, f.h]]), c2))
    f.symbols = ([sym((f.w * 0.3), (f.h * 0.33), 0.34, f), sym((f.w * 0.7), (f.h * 0.67), 0.34, f)] if _truthy(sin) else [sym((f.w * 0.7), (f.h * 0.33), 0.34, f), sym((f.w * 0.3), (f.h * 0.67), 0.34, f)])
    groupSymbols(f, ('diff' if _truthy((random() < 0.75)) else 'same'))
    f.symbolChance = 0.9
L['per_bend_two_charges'] = _L_per_bend_two_charges


def _L_per_pale_two_charges(f=None, fsc=None, *_r):
    horiz = (random() < 0.3)
    if _truthy(horiz):
        n = choice([3, 5])
        f.setAlternating(3)
        i = 0
        while _truthy((i < n)):
            f.add(S.rect(0, ((i * f.h) / n), f.w, ((f.h / n) + 0.3), f.color()))
            i = (i + 1)
        f.symbols = [sym((f.w * 0.3), (f.h / 2), 0.4, f), sym((f.w * 0.7), (f.h / 2), 0.4, f)]
    else:
        f.add(S.rect(0, 0, (f.w / 2), f.h, f.color()))
        f.add(S.rect((f.w / 2), 0, (f.w / 2), f.h, f.color()))
        f.symbols = [sym((f.w * 0.25), (f.h / 2), 0.45, f), sym((f.w * 0.75), (f.h / 2), 0.45, f)]
    groupSymbols(f, ('diff' if _truthy((random() < 0.8)) else 'same'))
    f.symbolChance = 0.95
L['per_pale_two_charges'] = _L_per_pale_two_charges


def _L_cross_with_stars(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    cx = (f.w * (0.5 if _truthy((random() < 0.5)) else 0.42))
    cy = (f.h / 2)
    t = (f.h * uniform(0.1, 0.14))
    fl = (t * 0.22)
    f.add(S.rect(0, 0, f.w, f.h, c1))
    f.add(S.rect(((cx - (t / 2)) - fl), 0, _add(t, (2 * fl)), f.h, c3))
    f.add(S.rect(0, ((cy - (t / 2)) - fl), f.w, _add(t, (2 * fl)), c3))
    f.add(S.rect((cx - (t / 2)), 0, t, f.h, c2))
    f.add(S.rect(0, (cy - (t / 2)), f.w, t, c2))
    sw = (f.h * 0.22)
    f.add(S.path(shieldD(cx, (cy - (sw * 0.6)), sw, (sw * 1.2)), f.color()))
    d = (f.h * uniform(0.2, 0.26))
    def _fn19(_p0=None, *_r):
        sx, sy = _unpack(_p0, 2)
        return sym(_add(cx, (sx * d)), _add(cy, (sy * d)), 0.1, f)
    f.symbols = [sym(cx, (cy - (sw * 0.1)), ((sw / f.h) * 0.75), f), *_map([[(-1), (-1)], [1, (-1)], [(-1), 1], [1, 1]], _fn19)]
    groupSymbols(f, [0, 1, 1, 1, 1])
    f.symbolChance = 0.95
L['cross_with_stars'] = _L_cross_with_stars


def _L_cross_charged_quarters(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    cx = (f.w * (0.5 if _truthy((random() < 0.7)) else 0.4))
    cy = (f.h / 2)
    t = (f.h * uniform(0.18, 0.26))
    f.add(S.rect(0, 0, f.w, f.h, c1))
    f.add(S.rect((cx - (t / 2)), 0, t, f.h, c2))
    f.add(S.rect(0, (cy - (t / 2)), f.w, t, c2))
    q = [[(cx / 2), ((cy - (t / 2)) / 2)], [(_add(_add(cx, (t / 2)), f.w) / 2), ((cy - (t / 2)) / 2)], [(cx / 2), (_add(_add(cy, (t / 2)), f.h) / 2)], [(_add(_add(cx, (t / 2)), f.w) / 2), (_add(_add(cy, (t / 2)), f.h) / 2)]]
    sf = _jsmin((((cy - (t / 2)) / f.h) * 0.75), 0.32)
    def _fn20(_p0=None, *_r):
        x, y = _unpack(_p0, 2)
        return sym(x, y, sf, f)
    f.symbols = _map(q, _fn20)
    groupSymbols(f, ('same' if _truthy((random() < 0.7)) else 'pairs'))
    f.symbolChance = 0.95
L['cross_charged_quarters'] = _L_cross_charged_quarters


def _L_cross_saltire_star(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    t = (f.h * uniform(0.14, 0.2))
    cx = (f.w / 2)
    cy = (f.h / 2)
    f.add(S.rect(0, 0, f.w, f.h, c1))
    f.add(S.rect((cx - (t / 2)), 0, t, f.h, c2))
    f.add(S.rect(0, (cy - (t / 2)), f.w, t, c2))
    f.add(S.line(0, 0, f.w, f.h, c2, t))
    f.add(S.line(f.w, 0, 0, f.h, c2, t))
    f.add(S.poly(starPts(cx, cy, (f.h * uniform(0.25, 0.32)), 8, 0.5, (((-math.pi) / 2) + (math.pi / 8))), c3))
    f.symbolChance = 0
L['cross_saltire_star'] = _L_cross_saltire_star


def _L_offset_cross_quartered(f=None, fsc=None, *_r):
    cx = (f.w * uniform(0.3, 0.45))
    cy = (f.h * uniform(0.38, 0.55))
    t = (f.h * uniform(0.1, 0.16))
    f.add(S.rect(0, 0, cx, cy, f.color()))
    f.add(S.rect(cx, 0, (f.w - cx), cy, f.color()))
    f.add(S.rect(0, cy, cx, (f.h - cy), f.color()))
    f.add(S.rect(cx, cy, (f.w - cx), (f.h - cy), f.color()))
    cc = f.color()
    f.add(S.rect((cx - (t / 2)), 0, t, f.h, cc))
    f.add(S.rect(0, (cy - (t / 2)), f.w, t, cc))
    f.symbols = [sym(((cx - (t / 2)) / 2), ((cy - (t / 2)) / 2), ((_jsmin((cx - (t / 2)), (cy - (t / 2))) / f.h) * 0.8), f)]
    f.symbolChance = 0.75
L['offset_cross_quartered'] = _L_offset_cross_quartered


def _L_cross_canton_charge(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    t = (f.h * uniform(0.15, 0.24))
    cx = (f.w / 2)
    cy = (f.h / 2)
    f.add(S.rect((cx - (t / 2)), 0, t, f.h, c))
    f.add(S.rect(0, (cy - (t / 2)), f.w, t, c))
    f.symbols = [sym(((cx - (t / 2)) / 2), ((cy - (t / 2)) / 2), (((cy - (t / 2)) / f.h) * 0.7), f)]
    f.symbolChance = 0.85
L['cross_canton_charge'] = _L_cross_canton_charge


def _L_saltire_roundel(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    cx = (f.w / 2)
    cy = (f.h / 2)
    t = (f.h * uniform(0.16, 0.24))
    if _truthy((random() < 0.3)):
        f.add(S.poly([[0, 0], [f.w, 0], [cx, cy]], c1))
        f.add(S.poly([[0, f.h], [f.w, f.h], [cx, cy]], c1))
        c3 = f.color()
        f.add(S.poly([[0, 0], [0, f.h], [cx, cy]], c3))
        f.add(S.poly([[f.w, 0], [f.w, f.h], [cx, cy]], c3))
    else:
        f.add(S.rect(0, 0, f.w, f.h, c1))
    f.add(S.line(0, 0, f.w, f.h, c2, t))
    f.add(S.line(f.w, 0, 0, f.h, c2, t))
    r = (f.h * uniform(0.2, 0.27))
    if _truthy((random() < 0.5)):
        f.add(S.circle(cx, cy, r, f.color()))
        if _truthy((random() < 0.4)):
            f.add(('<circle cx="' + _s(f2(cx)) + '" cy="' + _s(f2(cy)) + '" r="' + _s(f2((r * 0.85))) + '" fill="none" stroke="' + _s(f.color()) + '" stroke-width="' + _s(f2((r * 0.08))) + '"/>'))
        f.symbols = [sym(cx, cy, ((r * 1.25) / f.h), f)]
    else:
        sw = (r * 1.7)
        f.add(S.path(shieldD(cx, (cy - (sw * 0.6)), sw, (sw * 1.2)), f.color()))
        f.symbols = [sym(cx, (cy - (sw * 0.08)), ((sw * 0.7) / f.h), f)]
    f.symbolChance = 0.95
L['saltire_roundel'] = _L_saltire_roundel


def _L_rays_chief(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    cx = (f.w / 2)
    cy = (f.h / 2)
    n = choice([11, 13, 13, 15])
    R = (f.w * 1.5)
    f.add(S.rect(0, 0, f.w, f.h, c3))
    out = [S.rect(0, 0, f.w, cy, c1)]
    i = 0
    while _truthy((i < n)):
        a0 = _add(math.pi, ((math.pi * i) / n))
        a1 = _add(math.pi, ((math.pi * _add(i, 1)) / n))
        _push(out, S.poly([[cx, cy], [_add(cx, (R * math.cos(a0))), _add(cy, (R * math.sin(a0)))], [_add(cx, (R * math.cos(a1))), _add(cy, (R * math.sin(a1)))]], c2))
        i = _add(i, 2)
    clipped(f, rectD(0, 0, f.w, cy), out)
    fsc.center(uniform(0.45, 0.6))
    f.symbolChance = 0.9
L['rays_chief'] = _L_rays_chief


def _L_aurora_arc(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    yb = (f.h * uniform(0.72, 0.82))
    cx = (f.w / 2)
    cy = yb
    r1 = (f.h * uniform(0.12, 0.2))
    r2 = (f.h * uniform(0.38, 0.5))
    n = randint(13, 23)
    span = (uniform(65, 85) * D2R)
    dw = uniform(0.012, 0.025)
    f.add(S.rect(0, 0, f.w, f.h, c1))
    i = 0
    while _truthy((i < n)):
        a = ((-span) + (((2 * span) * i) / (n - 1)))
        rr = (r2 * (0.8 + (0.2 * math.cos((a * 2.2)))))
        def p(ang=None, rad=None, *_r):
            return [_add(cx, (rad * math.sin(ang))), (cy - (rad * math.cos(ang)))]
        f.add(S.poly([p((a - (dw * 0.5)), r1), p((a - dw), rr), p(_add(a, dw), rr), p(_add(a, (dw * 0.5)), r1)], c3))
        i = (i + 1)
    f.add(S.rect(0, yb, f.w, (f.h - yb), c2))
    f.symbolChance = 0
L['aurora_arc'] = _L_aurora_arc


def _L_open_ring(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    wide = (random() < 0.4)
    a = (0.25 if _truthy(wide) else (1 / 3))
    f.add(S.rect(0, 0, f.w, f.h, c1))
    f.add(S.rect(0, (f.h * a), f.w, (f.h * (1 - (2 * a))), c2))
    cx = (f.w * uniform(0.38, 0.46))
    cy = (f.h / 2)
    r = (f.h * uniform(0.27, 0.32))
    th = (f.h * uniform(0.12, 0.16))
    op = (uniform(35, 50) * D2R)
    def p(ang=None, *_r):
        return [_add(cx, (r * math.cos(ang))), _add(cy, (r * math.sin(ang)))]
    x0, y0 = _unpack(p(op), 2)
    x1, y1 = _unpack(p((-op)), 2)
    f.add(('<path d="M' + _s(f2(x0)) + ',' + _s(f2(y0)) + ' A' + _s(f2(r)) + ',' + _s(f2(r)) + ' 0 1 1 ' + _s(f2(x1)) + ',' + _s(f2(y1)) + '" fill="none" stroke="' + _s(f.color()) + '" stroke-width="' + _s(f2(th)) + '"/>'))
    f.add(S.circle(cx, cy, ((r - (th / 2)) - (f.h * 0.02)), f.color()))
    f.symbolChance = 0
L['open_ring'] = _L_open_ring


def _L_zia(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    cx = (f.w / 2)
    cy = (f.h / 2)
    r = (f.h * uniform(0.09, 0.12))
    lw = (f.h * 0.028)
    gap = (f.h * 0.06)
    k = 4
    f.add(S.circle(cx, cy, r, c))
    d = 0
    while _truthy((d < 4)):
        ang = ((d * math.pi) / 2)
        ux = math.cos(ang)
        uy = math.sin(ang)
        vx = (-uy)
        vy = ux
        i = 0
        while _truthy((i < k)):
            o = ((i - ((k - 1) / 2)) * gap)
            len_ = (f.h * (0.26 if _truthy(((i == 1) or (i == 2))) else 0.2))
            s0 = _add(r, (f.h * 0.04))
            f.add(S.line(_add(_add(cx, (ux * s0)), (vx * o)), _add(_add(cy, (uy * s0)), (vy * o)), _add(_add(cx, (ux * _add(s0, len_))), (vx * o)), _add(_add(cy, (uy * _add(s0, len_))), (vy * o)), c, lw))
            i = (i + 1)
        d = (d + 1)
    f.symbolChance = 0
L['zia'] = _L_zia


def _L_taegeuk(f=None, fsc=None, *_r):
    base(f, fsc)
    c2 = f.color()
    c3 = f.color()
    cx = (f.w / 2)
    cy = (f.h / 2)
    R = (f.h * uniform(0.27, 0.34))
    rot = uniform(0, 360)
    t = (' transform="rotate(' + _s(f2(rot)) + ', ' + _s(f2(cx)) + ', ' + _s(f2(cy)) + ')"')
    if _truthy((random() < 0.35)):
        f.add(('<circle cx="' + _s(f2(cx)) + '" cy="' + _s(f2(cy)) + '" r="' + _s(f2((R * 1.12))) + '" fill="none" stroke="' + _s(c3) + '" stroke-width="' + _s(f2((R * 0.06))) + '"/>'))
    f.add(S.circle(cx, cy, R, c2))
    f.add(S.path(('M' + _s(f2(cx)) + ',' + _s(f2((cy - R))) + ' A' + _s(f2(R)) + ',' + _s(f2(R)) + ' 0 0 1 ' + _s(f2(cx)) + ',' + _s(f2(_add(cy, R))) + ' A' + _s(f2((R / 2))) + ',' + _s(f2((R / 2))) + ' 0 0 1 ' + _s(f2(cx)) + ',' + _s(f2(cy)) + ' A' + _s(f2((R / 2))) + ',' + _s(f2((R / 2))) + ' 0 0 0 ' + _s(f2(cx)) + ',' + _s(f2((cy - R))) + ' z'), c3, t))
    if _truthy((random() < 0.5)):
        f.add(('<g' + _s(t) + '>' + _s(S.circle(cx, (cy - (R / 2)), (R * 0.13), c3)) + _s(S.circle(cx, _add(cy, (R / 2)), (R * 0.13), c2)) + '</g>'))
    f.symbolChance = 0
L['taegeuk'] = _L_taegeuk


def _L_sun_detached_rays(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    cx = ((f.w / 2) + (f.w * uniform((-0.06), 0.06)))
    cy = (f.h / 2)
    r = (f.h * uniform(0.25, 0.33))
    r1 = (r * uniform(1.15, 1.35))
    R = (f.w * 1.5)
    n = choice([8, 10, 12, 12, 16])
    dw = ((math.pi / n) * uniform(0.35, 0.55))
    f.add(S.rect(0, 0, f.w, f.h, c1))
    off = (0 if _truthy((random() < 0.5)) else (math.pi / n))
    i = 0
    while _truthy((i < n)):
        a = _add(off, (((2 * math.pi) * i) / n))
        k = (dw * 0.45)
        f.add(S.poly([[_add(cx, (r1 * math.cos((a - k)))), _add(cy, (r1 * math.sin((a - k))))], [_add(cx, (R * math.cos((a - dw)))), _add(cy, (R * math.sin((a - dw))))], [_add(cx, (R * math.cos(_add(a, dw)))), _add(cy, (R * math.sin(_add(a, dw))))], [_add(cx, (r1 * math.cos(_add(a, k)))), _add(cy, (r1 * math.sin(_add(a, k))))]], c3))
        i = (i + 1)
    f.add(S.circle(cx, cy, r, c2))
    f.symbols = []
    if _truthy((random() < 0.6)):
        rs = ((_add(r1, (f.h * 0.5)) / 2) + (f.h * 0.08))
        i_2 = 0
        while _truthy((i_2 < n)):
            if _truthy((random() < 0.5)):
                a_2 = _add(off, (((2 * math.pi) * _add(i_2, 0.5)) / n))
                x = _add(cx, (rs * math.cos(a_2)))
                y = _add(cy, (rs * math.sin(a_2)))
                if _truthy(((((x > 8) and (x < (f.w - 8))) and (y > 8)) and (y < (f.h - 8)))):
                    _push(f.symbols, sym(x, y, 0.09, f))
            i_2 = (i_2 + 1)
    f.symbolChance = (0.9 if _truthy(len(f.symbols)) else 0)
L['sun_detached_rays'] = _L_sun_detached_rays


def _L_sun_canton(f=None, fsc=None, *_r):
    n = choice([2, 3])
    i = 0
    while _truthy((i < n)):
        f.add(S.rect(0, ((i * f.h) / n), f.w, ((f.h / n) + 0.3), f.color()))
        i = (i + 1)
    cw = (f.w * uniform(0.38, 0.46))
    ch = (f.h * uniform(0.5, 0.6))
    c1 = f.color()
    c2 = f.color()
    cx = (cw / 2)
    cy = (ch / 2)
    k = choice([12, 16])
    R = (cw * 2)
    out = [S.rect(0, 0, cw, ch, c1)]
    i_2 = 0
    while _truthy((i_2 < k)):
        a0 = (((2 * math.pi) * i_2) / k)
        a1 = (((2 * math.pi) * _add(i_2, 1)) / k)
        _push(out, S.poly([[cx, cy], [_add(cx, (R * math.cos(a0))), _add(cy, (R * math.sin(a0)))], [_add(cx, (R * math.cos(a1))), _add(cy, (R * math.sin(a1)))]], c2))
        i_2 = _add(i_2, 2)
    _push(out, S.circle(cx, cy, (ch * 0.22), c2))
    clipped(f, rectD(0, 0, cw, ch), out)
    f.symbolChance = 0
L['sun_canton'] = _L_sun_canton


def _L_whirl_ring(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    cx = (f.w / 2)
    cy = (f.h / 2)
    R = (f.h * uniform(0.3, 0.38))
    n = randint(8, 14)
    span = (((2 * math.pi) / n) * uniform(0.5, 0.75))
    lw = (f.h * uniform(0.03, 0.05))
    i = 0
    while _truthy((i < n)):
        a = (((2 * math.pi) * i) / n)
        def p(ang=None, rr=None, *_r):
            return (_s(f2(_add(cx, (rr * math.cos(ang))))) + ',' + _s(f2(_add(cy, (rr * math.sin(ang))))))
        f.add(('<path d="M' + _s(p(a, (R * 0.88))) + ' Q' + _s(p(_add(a, (span / 2)), (R * 1.12))) + ' ' + _s(p(_add(a, span), R)) + '" fill="none" stroke="' + _s(c) + '" stroke-width="' + _s(f2(lw)) + '" stroke-linecap="round"/>'))
        i = (i + 1)
    if _truthy((random() < 0.4)):
        s = (R * 1.05)
        f.add(S.rect((cx - (s / 2)), (cy - (s / 2)), s, s, f.color()))
    f.symbols = [sym(cx, cy, ((R * 1.1) / f.h), f)]
    f.symbolChance = 0.9
L['whirl_ring'] = _L_whirl_ring


def _L_tomoe(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    cx = (f.w / 2)
    cy = (f.h / 2)
    R = (f.h * uniform(0.28, 0.35))
    n = choice([2, 3, 3, 3])
    rh = (R * 0.3)
    d = (R - rh)
    th = (uniform(100, 130) * D2R)
    dir = (1 if _truthy((random() < 0.5)) else (-1))
    rot = uniform(0, (2 * math.pi))
    if _truthy((random() < 0.35)):
        f.add(('<circle cx="' + _s(f2(cx)) + '" cy="' + _s(f2(cy)) + '" r="' + _s(f2((R * 1.1))) + '" fill="none" stroke="' + _s(c) + '" stroke-width="' + _s(f2((R * 0.08))) + '"/>'))
    k = 0
    while _truthy((k < n)):
        a0 = _add(rot, (((2 * math.pi) * k) / n))
        outer = []
        inner = []
        s = 0
        while _truthy((s <= 30)):
            t = (s / 30)
            a = _add(a0, ((dir * th) * t))
            ri = ((d - rh) + ((2 * rh) * t))
            _push(outer, [_add(cx, (R * math.cos(a))), _add(cy, (R * math.sin(a)))])
            _push(inner, [_add(cx, (ri * math.cos(a))), _add(cy, (ri * math.sin(a)))])
            s = (s + 1)
        f.add(S.poly([*outer, *_reverse(inner)], c))
        f.add(S.circle(_add(cx, (d * math.cos(a0))), _add(cy, (d * math.sin(a0))), rh, c))
        k = (k + 1)
    f.symbolChance = 0
L['tomoe'] = _L_tomoe


def _L_roundel_triad(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    cx = (f.w * 0.47)
    cy = (f.h / 2)
    r = (f.h * uniform(0.27, 0.32))
    f.add(S.rect(0, 0, f.w, f.h, c1))
    if _truthy((random() < 0.6)):
        bw = (f.w * 0.06)
        f.add(S.rect((f.w - bw), 0, bw, f.h, c3))
        f.add(S.rect(((f.w - bw) - (f.w * 0.012)), 0, (f.w * 0.012), f.h, c2))
    f.add(S.circle(cx, cy, (r * 1.1), c2))
    f.add(S.circle(cx, cy, r, c3))
    f.symbols = _map([(-90), 30, 150], (lambda a=None, *_r: sym(_add(cx, ((r * 0.48) * math.cos((a * D2R)))), _add(cy, ((r * 0.48) * math.sin((a * D2R)))), ((r * 0.55) / f.h), f)))
    f.symbolChance = 1
L['roundel_triad'] = _L_roundel_triad


def _L_fess_roundel(f=None, fsc=None, *_r):
    base(f, fsc)
    c2 = f.color()
    bh = (f.h * uniform(0.3, 0.42))
    r = (f.h * uniform(0.25, 0.32))
    cx = (f.w / 2)
    cy = (f.h / 2)
    f.add(S.rect(0, (cy - (bh / 2)), f.w, bh, c2))
    f.add(S.circle(cx, cy, r, f.color()))
    if _truthy((random() < 0.6)):
        f.add(('<circle cx="' + _s(f2(cx)) + '" cy="' + _s(f2(cy)) + '" r="' + _s(f2((r * 0.84))) + '" fill="none" stroke="' + _s(c2) + '" stroke-width="' + _s(f2((r * 0.08))) + '"/>'))
    f.symbols = [sym(cx, cy, ((r * 1.2) / f.h), f)]
    f.symbolChance = 0.95
L['fess_roundel'] = _L_fess_roundel


def _L_ensign_badge(f=None, fsc=None, *_r):
    if _truthy((random() < 0.25)):
        n = choice([6, 8])
        cs = [f.color(), f.color(), f.color()]
        i = 0
        while _truthy((i < n)):
            f.add(S.rect(0, ((i * f.h) / n), f.w, ((f.h / n) + 0.3), _ix(cs, _mod(i, 3))))
            i = (i + 1)
    else:
        f.add(S.rect(0, 0, f.w, f.h, f.color()))
    miniPattern(f, 0, 0, (f.w / 2), (f.h / 2), choice(['union', 'union', 'union', 'cross', 'saltire', 'stripes_v']))
    x = (f.w * 0.75)
    y = (f.h * 0.52)
    if _truthy((random() < 0.7)):
        sw = (f.h * uniform(0.28, 0.36))
        sh = (sw * 1.2)
        top = (y - (sh / 2))
        f.add(S.path(shieldD(x, (top - (f.h * 0.02)), _add(sw, (f.h * 0.04)), _add(sh, (f.h * 0.05))), f.color()))
        f.add(S.path(shieldD(x, top, sw, sh), f.color()))
        f.symbols = [sym(x, _add(top, (sh * 0.42)), ((sw / f.h) * 0.75), f)]
        f.symbolChance = 0.9
    else:
        f.symbols = [sym(x, y, 0.42, f)]
        f.symbolChance = (f.symbolChance * 1.3)
L['ensign_badge'] = _L_ensign_badge


def _L_striped_canton(f=None, fsc=None, *_r):
    f.add(S.rect(0, 0, f.w, f.h, f.color()))
    miniPattern(f, 0, 0, (f.w * uniform(0.4, 0.5)), (f.h * uniform(0.45, 0.55)), ('stripes_h' if _truthy((random() < 0.6)) else 'stripes_v'))
    fsc.center_right(uniform(0.35, 0.5), 0.73)
    f.symbolChance = (f.symbolChance * 0.6)
L['striped_canton'] = _L_striped_canton


def _L_star_grid_hoist(f=None, fsc=None, *_r):
    n = choice([2, 3, 3, 4])
    i = 0
    while _truthy((i < n)):
        f.add(S.rect(0, ((i * f.h) / n), f.w, ((f.h / n) + 0.3), f.color()))
        i = (i + 1)
    pw = (f.w * uniform(0.28, 0.38))
    ph = (f.h if _truthy((random() < 0.65)) else (f.h * uniform(0.5, 0.6)))
    f.add(S.rect(0, 0, pw, ph, f.color()))
    cols = randint(3, 6)
    rows = _jsmax(2, _jsround(((cols * ph) / pw)))
    sx = (pw / cols)
    sy = (ph / rows)
    f.symbols = []
    j = 0
    while _truthy((j < rows)):
        i_2 = 0
        while _truthy((i_2 < cols)):
            _push(f.symbols, sym((_add(i_2, 0.5) * sx), (_add(j, 0.5) * sy), ((_jsmin(sx, sy) / f.h) * 0.8), f))
            i_2 = (i_2 + 1)
        j = (j + 1)
    f.symbolChance = 1
L['star_grid_hoist'] = _L_star_grid_hoist


def _L_lozenge_bordure_charged(f=None, fsc=None, *_r):
    c1 = f.color()
    cb = f.color()
    ci = f.color()
    cx = (f.w / 2)
    cy = (f.h / 2)
    rx = (f.w * uniform(0.36, 0.44))
    ry = (f.h * uniform(0.38, 0.45))
    k = uniform(0.7, 0.78)
    f.add(S.rect(0, 0, f.w, f.h, c1))
    def dia(sx=None, sy=None, *_r):
        return [[cx, (cy - sy)], [_add(cx, sx), cy], [cx, _add(cy, sy)], [(cx - sx), cy]]
    f.add(S.poly(dia(rx, ry), cb))
    f.add(S.poly(dia((rx * k), (ry * k)), ci))
    mk = (_add(1, k) / 2)
    n = choice([8, 12, 16])
    ring = dia((rx * mk), (ry * mk))
    syms = []
    i = 0
    while _truthy((i < n)):
        t = ((i / n) * 4)
        e = math.floor(t)
        u = (t - e)
        a = _ix(ring, e)
        b = _ix(ring, _mod(_add(e, 1), 4))
        _push(syms, sym(_add(_ix(a, 0), ((_ix(b, 0) - _ix(a, 0)) * u)), _add(_ix(a, 1), ((_ix(b, 1) - _ix(a, 1)) * u)), (((ry * (1 - k)) / f.h) * 0.75), f))
        i = (i + 1)
    if _truthy((random() < 0.6)):
        s = sym(cx, cy, (((ry * k) / f.h) * 0.8), f)
        s.g = 1
        _push(syms, s)
    f.symbols = syms
    f.symbolChance = 0.95
L['lozenge_bordure_charged'] = _L_lozenge_bordure_charged


def _L_chevronny_bordered(f=None, fsc=None, *_r):
    cb = f.color()
    t = (f.h * uniform(0.12, 0.16))
    x0 = t
    y0 = t
    iw = (f.w - (2 * t))
    ih = (f.h - (2 * t))
    f.add(S.rect(0, 0, f.w, f.h, cb))
    def half(hx=None, ca=None, cc=None, *_r):
        out = [S.rect(hx, y0, (iw / 2), ih, ca)]
        k = 3
        step = (ih / k)
        sw = (step * 0.4)
        i = 0
        while _truthy((i < k)):
            y = _add(y0, (_add(i, 0.75) * step))
            _push(out, S.stroke(openD([[(hx - 2), y], [_add(hx, (iw / 4)), (y - (step * 0.5))], [_add(_add(hx, (iw / 2)), 2), y]]), cc, sw))
            i = (i + 1)
        clipped(f, rectD(hx, y0, (iw / 2), ih), out)
    half(x0, f.color(), f.color())
    half(_add(x0, (iw / 2)), f.color(), f.color())
    pos = [[(t / 2), (t / 2)], [(f.w / 2), (t / 2)], [(f.w - (t / 2)), (t / 2)], [(t / 2), (f.h - (t / 2))], [(f.w / 2), (f.h - (t / 2))], [(f.w - (t / 2)), (f.h - (t / 2))]]
    def _fn21(_p0=None, *_r):
        x, y = _unpack(_p0, 2)
        return sym(x, y, ((t / f.h) * 0.75), f)
    f.symbols = _map(pos, _fn21)
    f.symbolChance = 0.9
L['chevronny_bordered'] = _L_chevronny_bordered


def _L_wavy_pallets_bordure(f=None, fsc=None, *_r):
    cb = f.color()
    ci = f.color()
    cw = f.color()
    t = (f.h * uniform(0.12, 0.16))
    f.add(S.rect(0, 0, f.w, f.h, cb))
    out = [S.rect(t, t, (f.w - (2 * t)), (f.h - (2 * t)), ci)]
    k = randint(3, 5)
    sp = ((f.w - (2 * t)) / k)
    i = 0
    while _truthy((i < k)):
        _push(out, S.stroke(openD(vwave((t - 2), ((f.h - t) + 2), _add(t, (_add(i, 0.5) * sp)), (sp * 0.12), uniform(2, 3.5), 0)), cw, (sp * 0.3)))
        i = (i + 1)
    clipped(f, rectD(t, t, (f.w - (2 * t)), (f.h - (2 * t))), out)
    f.symbols = []
    nx = 5
    i_2 = 0
    while _truthy((i_2 < nx)):
        x = ((t / 2) + (((f.w - t) * i_2) / (nx - 1)))
        _push(f.symbols, sym(x, (t / 2), ((t / f.h) * 0.75), f), sym(x, (f.h - (t / 2)), ((t / f.h) * 0.75), f))
        i_2 = (i_2 + 1)
    for u in list([(1 / 3), (2 / 3)]):
        _push(f.symbols, sym((t / 2), (f.h * u), ((t / f.h) * 0.75), f), sym((f.w - (t / 2)), (f.h * u), ((t / f.h) * 0.75), f))
    f.symbolChance = 0.9
L['wavy_pallets_bordure'] = _L_wavy_pallets_bordure


def _L_label_chief(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    y = (f.h * 0.07)
    bh = (f.h * 0.06)
    k = choice([3, 3, 5])
    x0 = (f.w * 0.12)
    x1 = (f.w * 0.88)
    pw = ((x1 - x0) / ((k * 2) - 1))
    ph = (f.h * 0.16)
    f.add(S.rect((x0 - (pw * 0.4)), y, ((x1 - x0) + (pw * 0.8)), bh, c))
    i = 0
    while _truthy((i < k)):
        px = _add(x0, ((i * 2) * pw))
        f.add(S.poly([[px, _add(y, bh)], [_add(px, pw), _add(y, bh)], [_add(px, (pw * 1.15)), _add(_add(y, bh), ph)], [(px - (pw * 0.15)), _add(_add(y, bh), ph)]], c))
        i = (i + 1)
    if _truthy((random() < 0.35)):
        t = (f.h * 0.05)
        f.add(S.stroke(rectD((t / 2), (t / 2), (f.w - t), (f.h - t)), f.color(), t))
    if _truthy((random() < 0.6)):
        f.symbols = _map([0.28, 0.5, 0.72], (lambda x=None, *_r: sym((f.w * x), (f.h * 0.62), 0.26, f)))
        f.symbolChance = 0.9
    else:
        fsc.center_down(uniform(0.4, 0.5), 0.6)
        f.symbolChance = (f.symbolChance * 1.4)
L['label_chief'] = _L_label_chief


def _L_chief_charged(f=None, fsc=None, *_r):
    ch = (f.h * uniform(0.25, 0.34))
    k = choice([3, 3, 4, 5])
    t = random()
    if _truthy((t < 0.25)):
        f.add(S.rect(0, 0, (f.w / 2), f.h, f.color()))
        f.add(S.rect((f.w / 2), 0, (f.w / 2), f.h, f.color()))
    elif _truthy((t < 0.5)):
        f.add(S.rect(0, 0, f.w, f.h, f.color()))
        f.add(S.rect(0, _add(ch, ((f.h - ch) / 2)), f.w, ((f.h - ch) / 2), f.color()))
    else:
        f.add(S.rect(0, 0, f.w, f.h, f.color()))
    f.add(S.rect(0, 0, f.w, ch, f.color()))
    f.symbols = []
    i = 0
    while _truthy((i < k)):
        s = sym(((f.w * _add(i, 0.5)) / k), (ch / 2), _jsmin(((ch / f.h) * 0.7), (0.8 / k)), f)
        s.g = 0
        _push(f.symbols, s)
        i = (i + 1)
    big = sym((f.w / 2), _add(ch, ((f.h - ch) / 2)), (((f.h - ch) / f.h) * 0.7), f)
    big.g = 1
    _push(f.symbols, big)
    f.symbolChance = 0.95
L['chief_charged'] = _L_chief_charged


def _L_fess_three_charges(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = (c1 if _truthy((random() < 0.75)) else f.color())
    a = ((1 / 3) if _truthy((random() < 0.5)) else uniform(0.25, 0.3))
    f.add(S.rect(0, 0, f.w, f.h, c1))
    f.add(S.rect(0, (f.h * a), f.w, (f.h * (1 - (2 * a))), c2))
    f.add(S.rect(0, (f.h * (1 - a)), f.w, (f.h * a), c3))
    bh = (f.h * (1 - (2 * a)))
    if _truthy((random() < 0.3)):
        f.symbols = _map([0.12, 0.22, 0.32, 0.68, 0.78, 0.88], (lambda x=None, *_r: sym((f.w * x), (f.h / 2), ((bh / f.h) * 0.45), f)))
        groupSymbols(f, 'same')
        s = sym((f.w / 2), (f.h / 2), ((bh / f.h) * 0.9), f)
        s.g = 1
        _push(f.symbols, s)
    else:
        f.symbols = _map([0.25, 0.5, 0.75], (lambda x=None, *_r: sym((f.w * x), (f.h / 2), ((bh / f.h) * 0.75), f)))
    f.symbolChance = 0.95
L['fess_three_charges'] = _L_fess_three_charges


def _L_quincunx(f=None, fsc=None, *_r):
    base(f, fsc)
    sf = uniform(0.22, 0.28)
    def _fn22(_p0=None, *_r):
        x, y = _unpack(_p0, 2)
        return sym((f.w * x), (f.h * y), sf, f)
    f.symbols = _map([[0.25, 0.27], [0.75, 0.27], [0.5, 0.5], [0.25, 0.73], [0.75, 0.73]], _fn22)
    groupSymbols(f, ('same' if _truthy((random() < 0.7)) else [0, 0, 1, 0, 0]))
    f.symbolChance = 0.95
L['quincunx'] = _L_quincunx


def _L_two_and_one(f=None, fsc=None, *_r):
    base(f, fsc)
    inv = (random() < 0.25)
    sf = uniform(0.28, 0.34)
    pts = ([[0.5, 0.3], [0.3, 0.68], [0.7, 0.68]] if _truthy(inv) else [[0.3, 0.32], [0.7, 0.32], [0.5, 0.7]])
    def _fn23(_p0=None, *_r):
        x, y = _unpack(_p0, 2)
        return sym((f.w * x), (f.h * y), sf, f)
    f.symbols = _map(pts, _fn23)
    groupSymbols(f, ('same' if _truthy((random() < 0.85)) else 'diff'))
    f.symbolChance = 0.95
L['two_and_one'] = _L_two_and_one


def _L_charges_in_pale(f=None, fsc=None, *_r):
    base(f, fsc)
    n = choice([2, 2, 3])
    x = ((f.w / 2) if _truthy((random() < 0.7)) else (f.w * 0.35))
    sf = _jsmin(0.42, (0.85 / n))
    f.symbols = []
    i = 0
    while _truthy((i < n)):
        _push(f.symbols, sym(x, ((f.h * _add(i, 0.5)) / n), sf, f))
        i = (i + 1)
    groupSymbols(f, 'same')
    f.symbolChance = 0.95
L['charges_in_pale'] = _L_charges_in_pale


def _L_symbol_ring(f=None, fsc=None, *_r):
    base(f, fsc)
    n = choice([5, 6, 8, 10, 12, 12, 13])
    R = (f.h * uniform(0.28, 0.34))
    sf = _jsmin(0.14, (((((2 * math.pi) * R) / n) / f.h) * 0.6))
    f.symbols = []
    i = 0
    while _truthy((i < n)):
        a = (((-math.pi) / 2) + (((2 * math.pi) * i) / n))
        _push(f.symbols, sym(((f.w / 2) + (R * math.cos(a))), ((f.h / 2) + (R * math.sin(a))), sf, f))
        i = (i + 1)
    if _truthy((random() < 0.4)):
        s = sym((f.w / 2), (f.h / 2), ((R / f.h) * 1.1), f)
        s.g = 1
        _push(f.symbols, s)
    f.symbolChance = 1
L['symbol_ring'] = _L_symbol_ring


def _L_symbol_arc(f=None, fsc=None, *_r):
    base(f, fsc)
    n = randint(5, 9)
    cx = (f.w / 2)
    cy = (f.h * 0.58)
    R = (f.h * uniform(0.33, 0.4))
    a0 = (uniform(50, 75) * D2R)
    f.symbols = []
    i = 0
    while _truthy((i < n)):
        a = ((((-math.pi) / 2) - a0) + (((2 * a0) * i) / (n - 1)))
        _push(f.symbols, sym(_add(cx, (R * math.cos(a))), _add(cy, (R * math.sin(a))), 0.1, f))
        i = (i + 1)
    s = sym(cx, cy, ((R / f.h) * 0.9), f)
    s.g = 1
    _push(f.symbols, s)
    f.symbolChance = 0.95
L['symbol_arc'] = _L_symbol_arc


def _L_bicolor_two_charges(f=None, fsc=None, *_r):
    f.add(S.rect(0, 0, f.w, (f.h / 2), f.color()))
    f.add(S.rect(0, (f.h / 2), f.w, (f.h / 2), f.color()))
    if _truthy((random() < 0.5)):
        sw = (f.h * 0.3)
        f.add(S.path(shieldD((f.w * 0.2), (f.h * 0.07), sw, (sw * 1.2)), f.color()))
    f.symbols = [sym((f.w * 0.2), (f.h * 0.25), 0.3, f), sym((f.w * 0.78), (f.h * 0.5), uniform(0.45, 0.6), f)]
    groupSymbols(f, 'diff')
    f.symbolChance = 0.95
L['bicolor_two_charges'] = _L_bicolor_two_charges


def _L_canton_and_center(f=None, fsc=None, *_r):
    if _truthy((f.layer2 == 'none')):
        if _truthy((random() < 0.3)):
            f.add(S.rect(0, 0, (f.w / 2), f.h, f.color()))
            f.add(S.rect((f.w / 2), 0, (f.w / 2), f.h, f.color()))
        else:
            L['unicolor'](f, fsc)
    fly = (random() < 0.4)
    f.symbols = [sym((f.w / 2), (f.h / 2), uniform(0.5, 0.65), f), sym(((f.w * 0.85) if _truthy(fly) else (f.h * 0.2)), (f.h * 0.2), 0.17, f)]
    groupSymbols(f, 'diff')
    f.symbolChance = 0.95
L['canton_and_center'] = _L_canton_and_center


def _L_wavy_fess_two_charges(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    cf = (f.color() if _truthy((random() < 0.6)) else None)
    amp = (f.h * uniform(0.03, 0.05))
    per = uniform(2, 3.5)
    ph = uniform(0, 6)
    bw = (f.h * uniform(0.12, 0.17))
    f.add(S.rect(0, 0, f.w, f.h, c1))
    if _truthy(cf):
        f.add(S.stroke(openD(wave((-2), (f.w + 2), (f.h / 2), amp, per, ph)), cf, (bw * 1.6)))
    f.add(S.stroke(openD(wave((-2), (f.w + 2), (f.h / 2), amp, per, ph)), c2, bw))
    f.symbols = [sym((f.w / 2), (f.h * 0.22), 0.3, f), sym((f.w / 2), (f.h * 0.78), 0.3, f)]
    groupSymbols(f, ('diff' if _truthy((random() < 0.8)) else 'same'))
    f.symbolChance = 0.95
L['wavy_fess_two_charges'] = _L_wavy_fess_two_charges


def _L_quarterly_triple_charges(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    qw = (f.w / 2)
    qh = (f.h / 2)
    f.add(S.rect(0, 0, qw, qh, c1))
    f.add(S.rect(qw, qh, qw, qh, c1))
    f.add(S.rect(qw, 0, qw, qh, c2))
    f.add(S.rect(0, qh, qw, qh, c2))
    f.symbols = []
    for _it24 in list([[0, 0, 0], [qw, 0, 1], [0, qh, 1], [qw, qh, 0]]):
        x, y, g = _unpack(_it24, 3)
        for _it25 in list([[0.3, 0.32], [0.7, 0.32], [0.5, 0.7]]):
            u, v = _unpack(_it25, 2)
            s = sym(_add(x, (qw * u)), _add(y, (qh * v)), 0.15, f)
            s.g = g
            _push(f.symbols, s)
    f.symbolChance = 1
L['quarterly_triple_charges'] = _L_quarterly_triple_charges


def _L_lozengy_bendwise(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    s = (f.h / uniform(3.2, 5))
    ang = uniform(20, 35)
    sy = uniform(0.55, 0.75)
    f.add(S.rect(0, 0, f.w, f.h, c1))
    sq = ''
    N = math.ceil(((f.w * 1.6) / s))
    i = (-N)
    while _truthy((i < N)):
        j = (-N)
        while _truthy((j < N)):
            if _truthy((_mod(_add(i, j), 2) == 0)):
                sq = _add(sq, ('<rect x="' + _s(f2((i * s))) + '" y="' + _s(f2((j * s))) + '" width="' + _s(f2(_add(s, 0.2))) + '" height="' + _s(f2(_add(s, 0.2))) + '" fill="' + _s(c2) + '"/>'))
            j = (j + 1)
        i = (i + 1)
    f.add(('<g transform="translate(' + _s(f2((f.w / 2))) + ',' + _s(f2((f.h / 2))) + ') rotate(' + _s(f2((-ang))) + ') scale(1,' + _s(f2(sy)) + ') rotate(45)">' + _s(sq) + '</g>'))
    if _truthy((random() < 0.35)):
        sw = (f.h * 0.45)
        f.add(S.path(shieldD((f.w / 2), (f.h * 0.2), sw, (sw * 1.2)), f.color()))
        f.symbols = [sym((f.w / 2), ((f.h * 0.2) + (sw * 0.5)), ((sw / f.h) * 0.75), f)]
        f.symbolChance = 0.9
    else:
        f.symbolChance = 0
L['lozengy_bendwise'] = _L_lozengy_bendwise


def _L_ermine(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    bord = (random() < 0.35)
    f.add(S.rect(0, 0, f.w, f.h, c1))
    t = ((f.h * 0.1) if _truthy(bord) else 0)
    for e in list(ermineField(t, t, (f.w - (2 * t)), (f.h - (2 * t)), c2, randint(5, 8))):
        f.add(e)
    if _truthy(bord):
        f.add(S.stroke(rectD((t / 2), (t / 2), (f.w - t), (f.h - t)), f.color(), t))
    f.symbolChance = 0
L['ermine'] = _L_ermine


def _L_billety(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    nx = randint(6, 9)
    sx = (f.w / nx)
    ny = _jsmax(3, _jsround((f.h / sx)))
    sy = (f.h / ny)
    bw = (sx * 0.2)
    bh = (sy * 0.42)
    j = 0
    while _truthy((j < ny)):
        i = 0
        while _truthy((i <= nx)):
            x = (_add(i, (0 if _truthy(_mod(j, 2)) else 0.5)) * sx)
            y = (_add(j, 0.5) * sy)
            if _truthy(((x > 0) and (x < f.w))):
                f.add(S.rect((x - (bw / 2)), (y - (bh / 2)), bw, bh, c))
            i = (i + 1)
        j = (j + 1)
    fsc.center(uniform(0.55, 0.72))
    f.symbolChance = (f.symbolChance * 1.6)
L['billety'] = _L_billety


def _L_fess_chequy(f=None, fsc=None, *_r):
    base(f, fsc)
    c2 = f.color()
    c3 = f.color()
    rows = choice([2, 3])
    sq = (f.h * uniform(0.07, 0.1))
    y0 = ((f.h / 2) - ((rows * sq) / 2))
    n = math.ceil((f.w / sq))
    i = 0
    while _truthy((i < n)):
        j = 0
        while _truthy((j < rows)):
            f.add(S.rect((i * sq), _add(y0, (j * sq)), _add(sq, 0.2), _add(sq, 0.2), (c2 if _truthy(_mod(_add(i, j), 2)) else c3)))
            j = (j + 1)
        i = (i + 1)
    fsc.center_up(uniform(0.3, 0.38), 0.24)
    f.symbolChance = (f.symbolChance * 0.8)
L['fess_chequy'] = _L_fess_chequy


def _L_quarterly_bendy_seme(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    qw = (f.w / 2)
    qh = (f.h / 2)
    f.symbols = []
    for _it26 in list([[0, 0], [qw, qh]]):
        x, y = _unpack(_it26, 2)
        f.add(S.rect(x, y, qw, qh, c1))
        j = 0
        while _truthy((j < 2)):
            i = 0
            while _truthy((i < 3)):
                _push(f.symbols, sym(_add(_add(x, ((qw * _add(i, (0.75 if _truthy(j) else 0.25))) / 3)), (0 if _truthy(j) else 0)), _add(y, ((qh * _add(j, 0.5)) / 2)), 0.11, f))
                i = (i + 1)
            j = (j + 1)
    for _it27 in list([[qw, 0], [0, qh]]):
        x_2, y_2 = _unpack(_it27, 2)
        out = [S.rect(x_2, y_2, qw, qh, c2)]
        n = 6
        step = (_add(qw, qh) / n)
        i_2 = 0
        while _truthy((i_2 < n)):
            _push(out, S.poly([[_add(x_2, (i_2 * step)), y_2], [_add(x_2, (_add(i_2, 1) * step)), y_2], [(_add(x_2, (_add(i_2, 1) * step)) - qh), _add(y_2, qh)], [(_add(x_2, (i_2 * step)) - qh), _add(y_2, qh)]], c3))
            i_2 = _add(i_2, 2)
        i_3 = 0
        while _truthy((i_3 < n)):
            _push(out, S.poly([[_add(_add(x_2, qw), (i_3 * step)), y_2], [_add(_add(x_2, qw), (_add(i_3, 1) * step)), y_2], [(_add(_add(x_2, qw), (_add(i_3, 1) * step)) - qh), _add(y_2, qh)], [(_add(_add(x_2, qw), (i_3 * step)) - qh), _add(y_2, qh)]], c3))
            i_3 = _add(i_3, 2)
        clipped(f, rectD(x_2, y_2, qw, qh), out)
    if _truthy((random() < 0.4)):
        t = (f.h * 0.05)
        f.add(S.stroke(rectD((t / 2), (t / 2), (f.w - t), (f.h - t)), f.color(), t))
    f.symbolChance = 1
L['quarterly_bendy_seme'] = _L_quarterly_bendy_seme


def _L_per_pale_seme(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    ce = f.color()
    qw = (f.w / 2)
    f.add(S.rect(0, 0, qw, f.h, c1))
    f.add(S.rect(qw, 0, qw, f.h, c2))
    for e in list(ermineField(qw, 0, qw, f.h, ce, 4)):
        f.add(e)
    f.symbols = []
    nx = 3
    ny = 3
    j = 0
    while _truthy((j < ny)):
        i = 0
        while _truthy((i < nx)):
            x = (((qw * _add(i, (0.75 if _truthy(_mod(j, 2)) else 0.25))) / nx) + (qw * 0.08))
            y = ((f.h * _add(j, 0.5)) / ny)
            if _truthy((x < (qw - 4))):
                _push(f.symbols, sym(x, y, 0.13, f))
            i = (i + 1)
        j = (j + 1)
    if _truthy((random() < 0.6)):
        s = sym(qw, (f.h / 2), 0.5, f)
        s.g = 1
        _push(f.symbols, s)
    f.symbolChance = 1
L['per_pale_seme'] = _L_per_pale_seme


def _L_sunrise_over_waves(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    cs = f.color()
    yb = (f.h * uniform(0.38, 0.5))
    if _truthy((random() < 0.4)):
        miniPattern(f, 0, 0, f.w, yb, 'union')
    else:
        f.add(S.rect(0, 0, f.w, yb, c1))
    out = [S.rect(0, yb, f.w, (f.h - yb), c2)]
    n = randint(3, 5)
    gap = ((f.h - yb) / _add(n, 0.5))
    amp = (gap * 0.25)
    per = uniform(2, 4)
    i = 1
    while _truthy((i <= n)):
        _push(out, S.stroke(openD(wave((-2), (f.w + 2), _add(yb, (i * gap)), amp, per, 0)), c3, (gap * 0.45)))
        i = (i + 1)
    r = ((f.h - yb) * uniform(0.45, 0.6))
    k = choice([14, 18, 22])
    i_2 = 0
    while _truthy((i_2 < k)):
        a = _add(math.pi, ((math.pi * _add(i_2, 0.5)) / k))
        dw = ((math.pi / k) * 0.42)
        _push(out, S.poly([[((f.w / 2) + ((r * 0.9) * math.cos((a - dw)))), (f.h + ((r * 0.9) * math.sin((a - dw))))], [((f.w / 2) + ((r * 1.85) * math.cos(a))), (f.h + ((r * 1.85) * math.sin(a)))], [((f.w / 2) + ((r * 0.9) * math.cos(_add(a, dw)))), (f.h + ((r * 0.9) * math.sin(_add(a, dw))))]], cs))
        i_2 = (i_2 + 1)
    _push(out, S.circle((f.w / 2), f.h, r, cs))
    clipped(f, rectD(0, yb, f.w, (f.h - yb)), out)
    f.symbols = [sym((f.w / 2), (yb / 2), ((yb / f.h) * 0.65), f)]
    f.symbolChance = 0.7
L['sunrise_over_waves'] = _L_sunrise_over_waves


def _L_constellation(f=None, fsc=None, *_r):
    if _truthy((f.layer2 == 'none')):
        f.add(S.rect(0, 0, f.w, f.h, (f.colorFrom(choice(['blue', 'blue', 'black', 'purple'])) if _truthy((random() < 0.7)) else f.color())))
    c = f.color()
    T = choice([[[0.12, 0.62], [0.24, 0.58], [0.34, 0.62], [0.44, 0.68], [0.46, 0.84], [0.62, 0.86], [0.64, 0.7], [0.84, 0.22, 1]], [[0.15, 0.4], [0.32, 0.65], [0.5, 0.45], [0.68, 0.68], [0.85, 0.42]], [[0.5, 0.15], [0.5, 0.85], [0.3, 0.45], [0.68, 0.52], [0.58, 0.64]]])
    if _truthy((random() < 0.3)):
        def _fn28(_p0=None, *_r):
            x, y = _unpack(_p0, 2)
            return [(x * f.w), (y * f.h)]
        f.add(S.stroke(openD(_map(_filter(T, (lambda p=None, *_r: (not _truthy(_ix(p, 2))))), _fn28)), c, (f.h * 0.008)))
    for _it29 in list(T):
        x, y, big = _unpack(_it29, 3)
        f.add(S.poly(starPts((x * f.w), (y * f.h), (f.h * (0.075 if _truthy(big) else uniform(0.035, 0.055)))), c))
    f.symbolChance = 0
L['constellation'] = _L_constellation


def _L_single_hill(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    top = (f.h * uniform(0.66, 0.8))
    cx = (f.w * uniform(0.4, 0.6))
    f.add(S.path(('M-1,' + _s(f2((f.h + 1))) + ' L-1,' + _s(f2((f.h * 0.97))) + ' Q' + _s(f2(cx)) + ',' + _s(f2((top - ((f.h - top) * 1.2)))) + ' ' + _s(f2((f.w + 1))) + ',' + _s(f2((f.h * 0.97))) + ' L' + _s(f2((f.w + 1))) + ',' + _s(f2((f.h + 1))) + ' z'), c))
    f.symbols = [sym(cx, (top * 0.55), _jsmin(0.55, ((top / f.h) * 0.6)), f)]
    f.symbolChance = (f.symbolChance * 1.6)
L['single_hill'] = _L_single_hill


def _L_pennant_cap(f=None, fsc=None, *_r):
    yt = (f.h * uniform(0.22, 0.3))
    tip = (f.w * uniform(0.8, 1))
    shapeBase(f, fsc, ['unicolor', 'bicolor_horizontal', 'tricolor_horizontal', 'canton_block'])
    f.add(S.rect(0, 0, f.w, yt, f.color()))
    f.clipD = P([[0, 0], [tip, yt], [f.w, yt], [f.w, f.h], [0, f.h]])
    f.symbols = [sym((f.w / 2), (_add(yt, f.h) / 2), (((f.h - yt) / f.h) * 0.6), f)]
    f.symbolChance = _jsmin(f.symbolChance, 0.5)
L['pennant_cap'] = _L_pennant_cap


def _L_portrait_banner(f=None, fsc=None, *_r):
    bw = (f.h * uniform(0.45, 0.65))
    x0 = (0 if _truthy((random() < 0.35)) else ((f.w - bw) / 2))
    n = choice([1, 2, 2, 3])
    i = 0
    while _truthy((i < n)):
        f.add(S.rect(_add(x0, ((i * bw) / n)), 0, ((bw / n) + 0.3), f.h, f.color()))
        i = (i + 1)
    f.clipD = rectD(x0, 0, bw, f.h)
    f.symbols = [sym(_add(x0, (bw / 2)), (f.h * 0.22), ((bw / f.h) * 0.55), f)]
    f.symbolChance = 0.5
L['portrait_banner'] = _L_portrait_banner


def _L_speed_lines(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    n = randint(4, 7)
    sl = uniform((-0.08), 0.08)
    i = 0
    while _truthy((i < n)):
        y = (((f.h * _add(i, 0.5)) / n) + (f.h * uniform((-0.03), 0.03)))
        th = ((f.h / n) * uniform(0.3, 0.55))
        x0 = (f.w * uniform((-0.1), 0.35))
        x1 = (f.w * uniform(0.7, 1.1))
        d = ((x1 - x0) * sl)
        f.add(S.poly([[x0, _add(y, (th * 0.1))], [_add(x0, (th * 2)), (y - (th / 2))], [x1, _add((y - (th / 2)), d)], [(x1 - (th * 1.5)), _add(_add(y, (th / 2)), d)], [_add(x0, th), _add(y, (th / 2))]], c))
        i = (i + 1)
    f.symbolChance = 0
L['speed_lines'] = _L_speed_lines


def wavyLine(a=None, b=None, amp=None, per=None, ph=0, n=40, *_r):
    dx = (_ix(b, 0) - _ix(a, 0))
    dy = (_ix(b, 1) - _ix(a, 1))
    len_ = math.hypot(dx, dy)
    nx = ((-dy) / len_)
    ny = (dx / len_)
    pts = []
    i = 0
    while _truthy((i <= n)):
        t = (i / n)
        o = (amp * math.sin(_add(ph, (((2 * math.pi) * per) * t))))
        _push(pts, [_add(_add(_ix(a, 0), (dx * t)), (nx * o)), _add(_add(_ix(a, 1), (dy * t)), (ny * o))])
        i = (i + 1)
    return pts


def ring(cx=None, cy=None, r=None, col=None, sw=None, *_r):
    return ('<circle cx="' + _s(f2(cx)) + '" cy="' + _s(f2(cy)) + '" r="' + _s(f2(r)) + '" fill="none" stroke="' + _s(col) + '" stroke-width="' + _s(f2(sw)) + '"/>')


def _L_twin_bars_charged(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    bh = (f.h * uniform(0.1, 0.15))
    f.symbols = []
    if _truthy((random() < 0.35)):
        y1 = (f.h * 0.46)
        gap = (bh * uniform(0.7, 1))
        f.add(S.rect(0, y1, f.w, bh, c))
        f.add(S.rect(0, _add(_add(y1, bh), gap), f.w, bh, c))
        for x in list([0.3, 0.5, 0.7]):
            _push(f.symbols, sym((f.w * x), (f.h * 0.24), 0.24, f))
    else:
        y1_2 = (f.h * uniform(0.1, 0.18))
        k = randint(3, 6)
        f.add(S.rect(0, y1_2, f.w, bh, c))
        f.add(S.rect(0, ((f.h - y1_2) - bh), f.w, bh, c))
        sf = _jsmin((((f.h - (2 * _add(y1_2, bh))) / f.h) * 0.75), (0.8 / k))
        i = 0
        while _truthy((i < k)):
            _push(f.symbols, sym(((f.w * _add(i, 0.5)) / k), (f.h / 2), sf, f))
            i = (i + 1)
    groupSymbols(f, 'same')
    f.symbolChance = 0.95
L['twin_bars_charged'] = _L_twin_bars_charged


def _L_vertical_stripes_pinlines(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    n = choice([5, 7, 9])
    sw = (f.w / n)
    pin = (f.color() if _truthy((random() < 0.65)) else None)
    i = 0
    while _truthy((i < n)):
        f.add(S.rect((i * sw), 0, _add(sw, 0.3), f.h, (c2 if _truthy(_mod(i, 2)) else c1)))
        i = (i + 1)
    if _truthy(pin):
        i_2 = 1
        while _truthy((i_2 < n)):
            f.add(S.rect(((i_2 * sw) - (f.w * 0.006)), 0, (f.w * 0.012), f.h, pin))
            i_2 = (i_2 + 1)
    fsc.center(uniform(0.4, 0.55))
    f.symbolChance = (f.symbolChance * 0.7)
L['vertical_stripes_pinlines'] = _L_vertical_stripes_pinlines


def _L_pale_fimbriated_charge(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    pw = (f.w * uniform(0.28, 0.36))
    fl = (f.w * uniform(0.025, 0.04))
    f.add(S.rect(0, 0, f.w, f.h, c1))
    f.add(S.rect((((f.w - pw) / 2) - fl), 0, _add(pw, (2 * fl)), f.h, c3))
    f.add(S.rect(((f.w - pw) / 2), 0, pw, f.h, c2))
    fsc.center(_jsmin(0.6, ((pw / f.h) * 0.8)))
    f.symbolChance = (f.symbolChance * 1.7)
L['pale_fimbriated_charge'] = _L_pale_fimbriated_charge


def _L_vertical_then_horizontal(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    c4 = f.color()
    x0 = (f.w * uniform(0.5, 0.65))
    nv = choice([4, 5, 6])
    nh = choice([5, 7, 9])
    i = 0
    while _truthy((i < nv)):
        f.add(S.rect(((i * x0) / nv), 0, ((x0 / nv) + 0.3), f.h, (c2 if _truthy(_mod(i, 2)) else c1)))
        i = (i + 1)
    i_2 = 0
    while _truthy((i_2 < nh)):
        f.add(S.rect(x0, ((i_2 * f.h) / nh), (f.w - x0), ((f.h / nh) + 0.3), (c4 if _truthy(_mod(i_2, 2)) else c3)))
        i_2 = (i_2 + 1)
    f.symbolChance = 0
L['vertical_then_horizontal'] = _L_vertical_then_horizontal


def _L_buddhist_style(f=None, fsc=None, *_r):
    n = randint(4, 6)
    cs = []
    i = 0
    while _truthy((i < n)):
        _push(cs, f.color())
        i = (i + 1)
    sw = (f.w / _add(n, 1))
    for i_2, c in enumerate(list(cs)):
        f.add(S.rect((i_2 * sw), 0, _add(sw, 0.3), f.h, c))
        f.add(S.rect((n * sw), ((i_2 * f.h) / n), _add(sw, 0.3), ((f.h / n) + 0.3), c))
    f.symbolChance = 0
L['buddhist_style'] = _L_buddhist_style


def _L_side_pinstripes(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    k = randint(3, 7)
    gw = (f.w * uniform(0.16, 0.22))
    m = (f.w * uniform(0.03, 0.07))
    lw = ((gw / k) * 0.45)
    vm = ((f.h * 0.08) if _truthy((random() < 0.5)) else 0)
    i = 0
    while _truthy((i < k)):
        x = _add(m, ((i * gw) / k))
        f.add(S.rect(x, vm, lw, (f.h - (2 * vm)), c))
        f.add(S.rect(((f.w - x) - lw), vm, lw, (f.h - (2 * vm)), c))
        i = (i + 1)
    fsc.center(uniform(0.45, 0.6))
    f.symbolChance = (f.symbolChance * 1.6)
L['side_pinstripes'] = _L_side_pinstripes


def _L_stripes_ornamental_edges(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    b1 = (f.h / 3)
    b2 = ((2 * f.h) / 3)
    f.add(S.rect(0, 0, f.w, b1, c1))
    f.add(S.rect(0, b1, f.w, b1, c2))
    f.add(S.rect(0, b2, f.w, (f.h - b2), c3))
    n = randint(16, 26)
    u = (f.w / n)
    mh = (f.h * 0.035)
    i = 0
    while _truthy((i < n)):
        x = (i * u)
        hh = (mh if _truthy(_mod(i, 2)) else (mh * 0.5))
        f.add(S.rect(_add(x, (u * 0.15)), (b1 - hh), (u * 0.25), hh, c2))
        f.add(S.rect(_add(x, (u * 0.55)), (b1 - (mh * 0.3)), (u * 0.35), (mh * 0.3), c2))
        f.add(S.rect(_add(x, (u * 0.15)), b2, (u * 0.25), hh, c2))
        f.add(S.rect(_add(x, (u * 0.55)), b2, (u * 0.35), (mh * 0.3), c2))
        i = (i + 1)
    fsc.center(uniform(0.3, 0.38))
    f.symbolChance = (f.symbolChance * 1.4)
L['stripes_ornamental_edges'] = _L_stripes_ornamental_edges


def _L_meander_borders(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    cl = (f.color() if _truthy((random() < 0.5)) else None)
    H = (f.h * uniform(0.15, 0.2))
    n = _jsround((f.w / (H * 1.1)))
    u = (f.w / n)
    sw = (H * 0.11)
    def band(y0=None, *_r):
        if _truthy(cl):
            f.add(S.rect(0, y0, f.w, H, cl))
        a = (H * 0.18)
        i = 0
        while _truthy((i < n)):
            x = (i * u)
            f.add(S.stroke(openD([[_add(x, (u * 0.12)), (_add(y0, H) - a)], [_add(x, (u * 0.12)), _add(y0, a)], [_add(x, (u * 0.85)), _add(y0, a)], [_add(x, (u * 0.85)), _add(y0, (H * 0.62))], [_add(x, (u * 0.42)), _add(y0, (H * 0.62))], [_add(x, (u * 0.42)), _add(y0, (H * 0.42))]]), c, sw, ' stroke-linejoin="miter"'))
            i = (i + 1)
        f.add(S.rect(0, ((_add(y0, H) - a) - (sw / 2)), f.w, sw, c))
    band((f.h * 0.04))
    band(((f.h * 0.96) - H))
    fsc.center(uniform(0.35, 0.45))
    f.symbolChance = (f.symbolChance * 1.3)
L['meander_borders'] = _L_meander_borders


def _L_chequy_chief(f=None, fsc=None, *_r):
    base(f, fsc)
    c2 = f.color()
    c3 = f.color()
    rows = 2
    sq = (f.h * uniform(0.075, 0.1))
    n = math.ceil((f.w / sq))
    both = (random() < 0.4)
    def draw(y0=None, *_r):
        i = 0
        while _truthy((i < n)):
            j = 0
            while _truthy((j < rows)):
                f.add(S.rect((i * sq), _add(y0, (j * sq)), _add(sq, 0.2), _add(sq, 0.2), (c2 if _truthy(_mod(_add(i, j), 2)) else c3)))
                j = (j + 1)
            i = (i + 1)
    draw(0)
    if _truthy(both):
        draw((f.h - (rows * sq)))
    fsc.center(uniform(0.4, 0.55))
    f.symbolChance = (f.symbolChance * 1.4)
L['chequy_chief'] = _L_chequy_chief


def _L_arc_over_division(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    yd = (f.h * uniform(0.5, 0.6))
    cx = (f.w / 2)
    r = (f.w * uniform(0.36, 0.44))
    k = randint(2, 4)
    bw = (f.h * uniform(0.04, 0.06))
    f.add(S.rect(0, 0, f.w, yd, c1))
    f.add(S.rect(0, yd, f.w, (f.h - yd), c2))
    out = []
    i = 0
    while _truthy((i < k)):
        _push(out, ring(cx, yd, (r - (i * bw)), f.color(), _add(bw, 0.3)))
        i = (i + 1)
    clipped(f, rectD(0, 0, f.w, yd), out)
    top = ((yd - r) + ((k - 1) * bw))
    f.symbols = [sym(cx, _jsmax((f.h * 0.07), ((yd - r) / 2)), _jsmax(0.08, _jsmin(0.12, ((yd - r) / f.h))), f), sym(cx, (yd - (r * 0.45)), _jsmin(0.32, (((r - (k * bw)) / f.h) * 0.6)), f), sym(cx, _add(yd, ((f.h - yd) / 2)), (((f.h - yd) / f.h) * 0.7), f)]
    if _truthy((top < 0)):
        _shift(f.symbols)
    groupSymbols(f, 'diff')
    f.symbolChance = 0.95
L['arc_over_division'] = _L_arc_over_division


def _L_mountain_chevron(f=None, fsc=None, *_r):
    sky = f.color()
    gr = f.color()
    cl = f.color()
    k = choice([1, 2, 2, 3])
    yp = (f.h * uniform(0.42, 0.55))
    yv = (f.h * uniform(0.75, 0.88))
    ye = (f.h * uniform(0.55, 0.7))
    f.add(S.rect(0, 0, f.w, f.h, sky))
    pts = []
    i = 0
    while _truthy((i <= (2 * k))):
        _push(pts, [((f.w * i) / (2 * k)), (yp if _truthy(_mod(i, 2)) else (ye if _truthy(((i == 0) or (i == (2 * k)))) else yv))])
        i = (i + 1)
    f.add(S.poly([*pts, [f.w, (f.h + 1)], [0, (f.h + 1)]], gr))
    f.add(S.stroke(openD([[(-5), _ix(_ix(pts, 0), 1)], *pts, [(f.w + 5), _ix(_ix(pts, (2 * k)), 1)]]), cl, (f.h * uniform(0.06, 0.09)), ' stroke-linejoin="miter"'))
    if _truthy((random() < 0.6)):
        f.add(S.circle((f.w / 2), (yp * 0.5), (f.h * uniform(0.1, 0.14)), f.color()))
        f.symbolChance = 0
    else:
        f.symbols = [sym((f.w / 2), (yp * 0.5), ((yp / f.h) * 0.6), f)]
        f.symbolChance = (f.symbolChance * 1.4)
L['mountain_chevron'] = _L_mountain_chevron


def _L_swoop_division(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    A = (f.h * uniform(0.12, 0.2))
    flip = (1 if _truthy((random() < 0.5)) else (-1))
    a = uniform(0.28, 0.36)
    b = uniform(0.62, 0.72)
    f.add(S.rect(0, 0, f.w, f.h, c2))
    def curve(y0=None, *_r):
        p = []
        s = 0
        while _truthy((s <= 40)):
            x = ((f.w * s) / 40)
            _push(p, [x, _add(y0, ((flip * A) * math.sin(((math.pi * x) / f.w))))])
            s = (s + 1)
        return p
    f.add(S.poly([[f.w, (-1)], [0, (-1)], *curve((f.h * a))], c1))
    f.add(S.poly([*curve((f.h * b)), [f.w, (f.h + 1)], [0, (f.h + 1)]], c3))
    ym = (((f.h * _add(a, b)) / 2) + (flip * A))
    f.symbols = [sym((f.w / 2), ym, _jsmin(0.4, ((b - a) * 0.75)), f)]
    f.symbolChance = (f.symbolChance * 1.5)
L['swoop_division'] = _L_swoop_division


def _L_bend_crested_waves(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    f.add(S.rect(0, 0, f.w, f.h, c1))
    f.add(S.poly([[0, 0], [f.w, 0], [f.w, f.h]], c2))
    len_ = math.hypot(f.w, f.h)
    ux = (f.w / len_)
    uy = (f.h / len_)
    nx = (-uy)
    ny = ux
    k = randint(10, 15)
    r = ((len_ / k) * 0.55)
    i = 0
    while _truthy((i < k)):
        t = (_add(i, 0.5) / k)
        px = ((f.w * t) + ((nx * r) * 0.9))
        py = ((f.h * t) + ((ny * r) * 0.9))
        f.add(S.circle(px, py, r, c2))
        f.add(S.circle(((px - ((ux * r) * 0.55)) + ((nx * r) * 0.35)), ((py - ((uy * r) * 0.55)) + ((ny * r) * 0.35)), (r * 0.72), c1))
        i = (i + 1)
    f.add(S.line((-5), (((-5) * f.h) / f.w), (f.w + 5), (f.h + ((5 * f.h) / f.w)), c3, (f.h * 0.035)))
    f.symbols = []
    for j, _it30 in enumerate(list([[4, 0.12], [3, 0.3], [2, 0.48]])):
        n, v = _unpack(_it30, 2)
        i_2 = 0
        while _truthy((i_2 < n)):
            _push(f.symbols, sym((f.w * (0.88 - (i_2 * 0.12))), (f.h * v), 0.1, f))
            i_2 = (i_2 + 1)
    if _truthy((random() < 0.6)):
        s = sym((f.w * 0.22), (f.h * 0.68), 0.42, f)
        s.g = 1
        _push(f.symbols, s)
    f.symbolChance = 0.9
L['bend_crested_waves'] = _L_bend_crested_waves


def _L_per_bend_stripes_stars(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    n = choice([5, 7, 9])
    i = 0
    while _truthy((i < n)):
        f.add(S.rect(((i * f.w) / n), 0, ((f.w / n) + 0.3), f.h, (c3 if _truthy(_mod(i, 2)) else c2)))
        i = (i + 1)
    f.add(S.poly([[0, 0], [f.w, 0], [0, f.h]], c1))
    f.symbols = []
    for _it31 in list([[0.08, 0.15], [0.32, 0.15], [0.56, 0.15], [0.08, 0.42], [0.22, 0.3], [0.42, 0.3], [0.08, 0.7], [0.25, 0.52]]):
        u, v = _unpack(_it31, 2)
        if _truthy((_add((u / 1), v) < 0.85)):
            _push(f.symbols, sym(((f.w * u) + (f.h * 0.06)), (f.h * v), 0.11, f))
    f.symbolChance = 0.95
L['per_bend_stripes_stars'] = _L_per_bend_stripes_stars


def _L_dimidiated(f=None, fsc=None, *_r):
    f.add(S.rect(0, 0, (f.w / 2), f.h, f.color()))
    f.add(S.rect((f.w / 2), 0, (f.w / 2), f.h, f.color()))
    n = choice([2, 3, 3])
    f.symbols = []
    i = 0
    while _truthy((i < n)):
        _push(f.symbols, sym((f.w / 2), ((f.h * _add(i, 0.5)) / n), _jsmin(0.3, (0.8 / n)), f))
        i = (i + 1)
    groupSymbols(f, 'same')
    f.symbolChance = 0.95
L['dimidiated'] = _L_dimidiated


def _L_cross_roundel(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = (c1 if _truthy((random() < 0.5)) else f.color())
    t = (f.h * uniform(0.12, 0.18))
    cx = (f.w / 2)
    cy = (f.h / 2)
    r = (f.h * uniform(0.2, 0.25))
    f.add(S.rect(0, 0, f.w, f.h, c1))
    f.add(S.rect((cx - (t / 2)), 0, t, f.h, c2))
    f.add(S.rect(0, (cy - (t / 2)), f.w, t, c2))
    f.add(S.circle(cx, cy, r, c2))
    f.add(S.circle(cx, cy, (r * 0.75), c3))
    f.symbols = [sym(cx, cy, ((r * 1.05) / f.h), f)]
    f.symbolChance = 0.9
L['cross_roundel'] = _L_cross_roundel


def _L_triple_line_cross(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = (c2 if _truthy((random() < 0.45)) else f.color())
    cx = (f.w * (0.5 if _truthy((random() < 0.5)) else 0.4))
    cy = (f.h / 2)
    lt = (f.h * uniform(0.035, 0.055))
    gap = (lt * uniform(0.5, 0.9))
    n = choice([2, 3, 3])
    f.add(S.rect(0, 0, f.w, f.h, c1))
    i = 0
    while _truthy((i < n)):
        o = ((i - ((n - 1) / 2)) * _add(lt, gap))
        col = (c3 if _truthy(((n == 3) and (i == 1))) else c2)
        f.add(S.rect((_add(cx, o) - (lt / 2)), 0, lt, f.h, col))
        f.add(S.rect(0, (_add(cy, o) - (lt / 2)), f.w, lt, col))
        i = (i + 1)
    if _truthy((random() < 0.4)):
        f.symbols = [sym(((_add(cx, f.w) / 2) + (f.w * 0.05)), (cy / 2), 0.22, f)]
        f.symbolChance = 0.9
    else:
        f.symbolChance = 0
L['triple_line_cross'] = _L_triple_line_cross


def _L_navarre_chains(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    m = (f.h * 0.1)
    cx = (f.w / 2)
    cy = (f.h / 2)
    sw = (f.h * 0.032)
    da = (' stroke-dasharray="' + _s(f2((sw * 1.6))) + ' ' + _s(f2((sw * 0.8))) + '" stroke-linecap="round"')
    f.add(S.rect(0, 0, f.w, f.h, c1))
    L2 = [[m, m, (f.w - m), m], [(f.w - m), m, (f.w - m), (f.h - m)], [(f.w - m), (f.h - m), m, (f.h - m)], [m, (f.h - m), m, m], [cx, m, cx, (f.h - m)], [m, cy, (f.w - m), cy], [m, m, (f.w - m), (f.h - m)], [(f.w - m), m, m, (f.h - m)]]
    for _it32 in list(L2):
        a, b, c, d = _unpack(_it32, 4)
        f.add(S.line(a, b, c, d, c2, sw, da))
    for _it33 in list([[m, m], [(f.w - m), m], [m, (f.h - m)], [(f.w - m), (f.h - m)], [cx, m], [cx, (f.h - m)], [m, cy], [(f.w - m), cy]]):
        x, y = _unpack(_it33, 2)
        f.add(S.circle(x, y, (sw * 1.2), c2))
    f.add(S.circle(cx, cy, (f.h * 0.06), c2))
    f.add(S.circle(cx, cy, (f.h * 0.04), c3))
    f.symbolChance = 0
L['navarre_chains'] = _L_navarre_chains


def _L_ragged_saltire(f=None, fsc=None, *_r):
    base(f, fsc)
    c = f.color()
    t = (f.h * uniform(0.07, 0.1))
    for _it34 in list([[[0, 0], [f.w, f.h]], [[f.w, 0], [0, f.h]]]):
        a, b = _unpack(_it34, 2)
        f.add(S.line(_ix(a, 0), _ix(a, 1), _ix(b, 0), _ix(b, 1), c, t))
        dx = (_ix(b, 0) - _ix(a, 0))
        dy = (_ix(b, 1) - _ix(a, 1))
        len_ = math.hypot(dx, dy)
        nx = ((-dy) / len_)
        ny = (dx / len_)
        k = randint(4, 6)
        i = 0
        while _truthy((i < (2 * k))):
            u = (_add(i, 0.5) / (2 * k))
            side = (1 if _truthy(_mod(i, 2)) else (-1))
            x = _add(_ix(a, 0), (dx * u))
            y = _add(_ix(a, 1), (dy * u))
            if _truthy((abs((u - 0.5)) < 0.06)):
                i = (i + 1)
                continue
            f.add(S.line(_add(x, (((nx * side) * t) * 0.3)), _add(y, (((ny * side) * t) * 0.3)), (_add(x, (((nx * side) * t) * 1.05)) - (((dx / len_) * t) * 0.4)), (_add(y, (((ny * side) * t) * 1.05)) - (((dy / len_) * t) * 0.4)), c, (t * 0.7), ' stroke-linecap="round"'))
            i = (i + 1)
    fsc.center(uniform(0.3, 0.4))
    f.symbolChance = (f.symbolChance * 0.5)
L['ragged_saltire'] = _L_ragged_saltire


def _L_petal_saltire(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    cx = (f.w / 2)
    cy = (f.h / 2)
    R = (f.h * uniform(0.38, 0.44))
    rw = (R * uniform(0.16, 0.22))
    f.add(S.rect(0, 0, f.w, f.h, c1))
    if _truthy((random() < 0.5)):
        t = (f.h * 0.08)
        f.add(S.stroke(rectD((t / 2), (t / 2), (f.w - t), (f.h - t)), f.color(), t))
    for a in list([45, 135]):
        f.add(('<ellipse cx="' + _s(f2(cx)) + '" cy="' + _s(f2(cy)) + '" rx="' + _s(f2(R)) + '" ry="' + _s(f2(rw)) + '" fill="' + _s(c2) + '" transform="rotate(' + _s(a) + ', ' + _s(f2(cx)) + ', ' + _s(f2(cy)) + ')"/>'))
    for a_2 in list([0, 90, 180, 270]):
        f.add(S.circle(_add(cx, ((R * 0.62) * math.cos((a_2 * D2R)))), _add(cy, ((R * 0.62) * math.sin((a_2 * D2R)))), (rw * 0.8), c2))
    f.add(S.circle(cx, cy, (rw * 0.9), f.color()))
    f.symbolChance = 0
L['petal_saltire'] = _L_petal_saltire


def _L_wavy_pall_roundel(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    cx = (f.w * uniform(0.33, 0.4))
    cy = (f.h / 2)
    amp = (f.h * 0.025)
    sw = (f.h * 0.1)
    f.add(S.rect(0, 0, f.w, f.h, c1))
    for _it35 in list([[[(-5), (-5)], [cx, cy], 2.5], [[(-5), (f.h + 5)], [cx, cy], 2.5], [[cx, cy], [(f.w + 5), cy], 4]]):
        a, b, per = _unpack(_it35, 3)
        d = openD(wavyLine(a, b, amp, per))
        f.add(S.stroke(d, c2, sw))
        f.add(S.stroke(d, c3, (sw * 0.42)))
    r = (f.h * uniform(0.18, 0.22))
    f.add(S.circle(cx, cy, r, f.color()))
    f.symbols = [sym(cx, cy, ((r * 1.4) / f.h), f)]
    f.symbolChance = 0.95
L['wavy_pall_roundel'] = _L_wavy_pall_roundel


def _L_sun_road(f=None, fsc=None, *_r):
    cs = [f.color(), f.color(), f.color()]
    for i, c in enumerate(list(cs)):
        f.add(S.rect(0, ((i * f.h) / 3), f.w, ((f.h / 3) + 0.3), c))
    if _truthy((random() < 0.5)):
        fc = f.color()
        for i_2 in list([1, 2]):
            f.add(S.rect(0, (((i_2 * f.h) / 3) - (f.h * 0.012)), f.w, (f.h * 0.024), fc))
    cx = (f.w / 2)
    cy = (f.h / 2)
    r = (f.h * uniform(0.15, 0.19))
    sc = f.color()
    for _it36 in list([[0, 0], [f.w, 0], [0, f.h], [f.w, f.h]]):
        x, y = _unpack(_it36, 2)
        a = math.atan2((y - cy), (x - cx))
        d = (r * 0.7)
        w = (f.h * 0.06)
        f.add(S.poly([[_add(cx, (d * math.cos(_add(a, 0.35)))), _add(cy, (d * math.sin(_add(a, 0.35))))], [((x - (math.sin(a) * w)) - (math.cos(a) * 5)), (_add(y, (math.cos(a) * w)) - (math.sin(a) * 5))], [_add(_add(x, (math.sin(a) * w)), (math.cos(a) * 5)), ((y - (math.cos(a) * w)) + (math.sin(a) * 5))], [_add(cx, (d * math.cos((a - 0.35)))), _add(cy, (d * math.sin((a - 0.35))))]], sc))
    if _truthy((random() < 0.45)):
        rc = f.colorFrom(choice(['black', 'gray']))
        f.add(S.poly([[(cx - (f.w * 0.07)), (f.h + 1)], [_add(cx, (f.w * 0.07)), (f.h + 1)], [_add(cx, (f.w * 0.012)), cy], [(cx - (f.w * 0.012)), cy]], rc))
        f.add(S.line(cx, _add(cy, r), cx, f.h, '#ffffff', (f.w * 0.006), (' stroke-dasharray="' + _s(f2((f.h * 0.04))) + ' ' + _s(f2((f.h * 0.03))) + '"')))
    f.add(S.circle(cx, cy, r, sc))
    f.symbolChance = 0
L['sun_road'] = _L_sun_road


def _L_interlocking_rings(f=None, fsc=None, *_r):
    base(f, fsc)
    n = choice([3, 3, 4, 5, 5])
    r = (f.h * (0.14 if _truthy((n == 5)) else 0.17))
    sw = (r * 0.18)
    step = (r * 2.2)
    cy = (f.h / 2)
    pos = []
    i = 0
    while _truthy((i < n)):
        _push(pos, [((f.w / 2) + (((i - ((n - 1) / 2)) * r) * 1.12)), _add(cy, ((r * 0.95) if _truthy(_mod(i, 2)) else ((-r) * 0.15)))])
        i = (i + 1)
    for _it37 in list(pos):
        x, y = _unpack(_it37, 2)
        f.add(ring(x, y, r, f.color(), sw))
    f.symbolChance = 0
L['interlocking_rings'] = _L_interlocking_rings


def _L_wavy_rays_star(f=None, fsc=None, *_r):
    base(f, fsc)
    c2 = f.color()
    c3 = f.color()
    c4 = f.color()
    cx = (f.w / 2)
    cy = (f.h / 2)
    R = (f.h * 0.4)
    for _it38 in list([[0, 0], [f.w, 0], [0, f.h], [f.w, f.h]]):
        x, y = _unpack(_it38, 2)
        d = openD(wavyLine([cx, cy], [x, y], (f.h * 0.03), 3.5))
        f.add(S.stroke(d, c3, (f.h * 0.07)))
        f.add(S.stroke(d, c4, (f.h * 0.025)))
    for a in list([0, 90, 180, 270]):
        t = (a * D2R)
        w = 0.12
        f.add(S.poly([[_add(cx, ((R * 0.15) * math.cos((t - (w * 3))))), _add(cy, ((R * 0.15) * math.sin((t - (w * 3)))))], [_add(cx, (R * math.cos(t))), _add(cy, (R * math.sin(t)))], [_add(cx, ((R * 0.15) * math.cos(_add(t, (w * 3))))), _add(cy, ((R * 0.15) * math.sin(_add(t, (w * 3)))))]], c2))
    f.add(S.circle(cx, cy, (f.h * 0.09), c2))
    f.add(ring(cx, cy, (f.h * 0.13), c2, (f.h * 0.015)))
    f.symbolChance = 0
L['wavy_rays_star'] = _L_wavy_rays_star


def _L_hoist_panel_roundels(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    pw = (f.w * uniform(0.2, 0.28))
    f.add(S.rect(0, 0, f.w, f.h, c1))
    f.add(S.rect(0, 0, pw, f.h, c2))
    r = _jsmin((pw * 0.36), (f.h * 0.14))
    if _truthy((random() < 0.5)):
        for v in list([0.2, 0.5, 0.8]):
            f.add(S.circle((pw / 2), (f.h * v), r, c3))
    else:
        for _it39 in list([[0.5, 0.33], [0.3, 0.62], [0.7, 0.62]]):
            u, v_2 = _unpack(_it39, 2)
            f.add(S.circle((pw * u), (f.h * v_2), (r * 0.75), c3))
    f.symbols = [sym((_add(pw, f.w) / 2), (f.h / 2), 0.55, f)]
    f.symbolChance = (f.symbolChance * 1.6)
L['hoist_panel_roundels'] = _L_hoist_panel_roundels


def _L_curved_hoist_hatched(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    x0 = (f.w * uniform(0.12, 0.2))
    x1 = (f.w * uniform(0.25, 0.35))
    f.add(S.rect(0, 0, f.w, f.h, c1))
    panel = ('M-1,-1 L' + _s(f2(x0)) + ',-1 Q' + _s(f2((x1 * 1.25))) + ',' + _s(f2((f.h * 0.5))) + ' ' + _s(f2(x1)) + ',' + _s(f2((f.h + 1))) + ' L-1,' + _s(f2((f.h + 1))) + ' z')
    f.add(S.path(panel, c2))
    out = []
    n = 14
    i = 0
    while _truthy((i < n)):
        y = ((f.h * _add(i, 0.5)) / n)
        _push(out, S.line((-5), _add(y, (f.h * 0.06)), (x1 * 1.5), (y - (f.h * 0.06)), c3, (f.h * 0.022)))
        i = (i + 1)
    clipped(f, panel, out)
    f.add(('<path d="M' + _s(f2(_add(x0, (f.w * 0.035)))) + ',-1 Q' + _s(f2(((x1 * 1.25) + (f.w * 0.035)))) + ',' + _s(f2((f.h * 0.5))) + ' ' + _s(f2(_add(x1, (f.w * 0.035)))) + ',' + _s(f2((f.h + 1))) + '" fill="none" stroke="' + _s(c3) + '" stroke-width="' + _s(f2((f.w * 0.015))) + '" stroke-dasharray="' + _s(f2((f.h * 0.04))) + ' ' + _s(f2((f.h * 0.025))) + '"/>'))
    f.symbolChance = 0
L['curved_hoist_hatched'] = _L_curved_hoist_hatched


def _L_right_triangle_flag(f=None, fsc=None, *_r):
    shapeBase(f, fsc, ['unicolor', 'unicolor', 'stripes_horizontal', 'bicolor_horizontal', 'tricolor_horizontal'])
    f.clipD = P([[0, 0], [f.w, f.h], [0, f.h]])
    if _truthy((random() < 0.55)):
        f.add(S.line(0, 0, f.w, f.h, f.color(), (f.h * 0.1)))
    f.symbols = [sym((f.w * 0.22), (f.h * 0.72), 0.3, f)]
    f.symbolChance = _jsmin((f.symbolChance * 1.3), 0.8)
L['right_triangle_flag'] = _L_right_triangle_flag


def _L_venetian_tabs(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    x0 = (f.w * uniform(0.58, 0.68))
    k = randint(4, 6)
    gap = (f.h * 0.025)
    th = ((f.h - (gap * (k - 1))) / k)
    sw = (f.h * 0.025)
    f.add(S.rect(0, 0, f.w, f.h, c1))
    d = rectD(0, 0, x0, f.h)
    f.add(S.stroke(rectD((sw * 1.5), (sw * 1.5), (x0 - (sw * 3)), (f.h - (sw * 3))), c2, sw))
    i = 0
    while _truthy((i < k)):
        y = (i * _add(th, gap))
        d = _add(d, (_s(' ') + _s(rectD((x0 - 0.5), y, ((f.w - x0) + 0.5), th))))
        f.add(S.stroke(rectD(_add(x0, sw), _add(y, sw), ((f.w - x0) - (sw * 2.5)), (th - (sw * 2))), c2, (sw * 0.7)))
        i = (i + 1)
    f.clipD = d
    f.symbols = [sym((x0 / 2), (f.h / 2), 0.62, f)]
    f.symbolChance = 0.95
L['venetian_tabs'] = _L_venetian_tabs


def _L_pointed_chevron_composite(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    c3 = f.color()
    c4 = f.color()
    c5 = f.color()
    cy = (f.h / 2)
    f.add(S.rect(0, 0, f.w, f.h, c1))
    f.add(S.rect(0, 0, (f.w * 0.045), f.h, c2))
    f.add(S.rect((f.w * 0.09), 0, (f.w * 0.035), f.h, c3))
    px = (f.w * 0.36)
    for _it40 in list([[0, c4], [0.025, c2], [0.05, c4]]):
        o, col = _unpack(_it40, 2)
        f.add(S.rect(_add(px, (f.w * o)), 0, (f.w * 0.025), f.h, col))
    for j in list([0, 1]):
        o_2 = ((j * f.w) * 0.09)
        f.add(S.line(_add((f.w * 0.52), o_2), (-5), _add((f.w * 0.86), o_2), cy, c2, (f.h * 0.05)))
        f.add(S.line(_add((f.w * 0.52), o_2), (f.h + 5), _add((f.w * 0.86), o_2), cy, c2, (f.h * 0.05)))
    f.add(S.rect((f.w * 0.09), (cy - (f.h * 0.05)), (f.w * 0.75), (f.h * 0.1), c3))
    f.add(S.poly([[(f.w * 0.8), cy], [(f.w * 0.9), (cy - (f.h * 0.22))], [(f.w * 1.02), cy], [(f.w * 0.9), _add(cy, (f.h * 0.22))]], c5))
    r = (f.h * 0.2)
    f.add(S.circle(_add(px, (f.w * 0.037)), cy, r, c1))
    f.add(ring(_add(px, (f.w * 0.037)), cy, (r * 0.88), c3, (r * 0.1)))
    f.clipD = P([[0, 0], [(f.w * 0.86), (f.h * 0.06)], [f.w, cy], [(f.w * 0.86), (f.h * 0.94)], [0, f.h]])
    f.symbols = [sym(_add(px, (f.w * 0.037)), cy, ((r * 1.2) / f.h), f)]
    f.symbolChance = 0.85
L['pointed_chevron_composite'] = _L_pointed_chevron_composite


def _L_arcade_rows(f=None, fsc=None, *_r):
    c1 = f.color()
    c2 = f.color()
    rows = choice([3, 3, 4])
    k = randint(4, 7)
    rh = (f.h / _add(rows, 0.6))
    aw = (f.w / k)
    f.add(S.rect(0, 0, f.w, f.h, c1))
    j = 0
    while _truthy((j < rows)):
        y = ((((f.h * 0.3) / rows) + (j * rh)) + (rh * 0.3))
        f.add(S.rect(0, y, f.w, (rh * 0.7), c2))
        i = 0
        while _truthy((i < k)):
            f.add(S.path(('M' + _s(f2(((i * aw) + (aw * 0.12)))) + ',' + _s(f2(_add(y, (rh * 0.7)))) + ' A' + _s(f2((aw * 0.38))) + ',' + _s(f2((rh * 0.5))) + ' 0 0 1 ' + _s(f2(((_add(i, 1) * aw) - (aw * 0.12)))) + ',' + _s(f2(_add(y, (rh * 0.7)))) + ' z'), c1))
            i = (i + 1)
        j = (j + 1)
    if _truthy((random() < 0.5)):
        f.add(S.poly([[0, 0], [(f.w * 0.07), 0], [0, f.h]], f.color()))
    f.symbolChance = 0
L['arcade_rows'] = _L_arcade_rows


# =====================================================================
# REGISTRACIJA
# =====================================================================
NEW_LAYOUTS = ['unicolor', 'bicolor_horizontal', 'bicolor_vertical', 'tricolor_horizontal', 'tricolor_vertical', 'stripes_horizontal', 'serrated_hoist', 'wavy_stripes', 'diagonal_stripes', 'quarterly', 'nested_rectangles', 'pile', 'bowtie', 'fimbriated_tricolor', 'spanish_fess', 'disc', 'per_saltire', 'zigzag_division', 'nested_chevrons', 'polka_dots', 'rainbow_arc', 'hoist_band_tricolor', 'corner_triangle', 'concentric_circles', 'rising_disc', 'diagonal_tricolor', 'tierced_per_pall', 'pall_reversed', 'chevron_fly', 'bordure_compony', 'wavy_band', 'wavy_bend', 'gradient_stripes', 'gradient_field', 'greek_cross_field', 'cross_quartered', 'nordic_cross_quartered', 'embattled_division', 'pixel_mosaic', 'triangle_mosaic', 'fish_scales', 'chevron_stripes', 'bend_triple', 'hoist_fan', 'pinstripes', 'tartan', 'gyronny', 'ring_field', 'stepped_division', 'pallets', 'half_disc_hoist', 'lozenge_band', 'corners', 'swallowtail', 'tongued_swallowtail', 'pennant', 'burgee', 'double_pennon', 'tailed_fly', 'rounded_flag', 'square_flag', 'hoist_band_bicolor', 'canton_block', 'canton_fly', 'greek_style', 'nordic_cross_fly', 'counterchanged', 'split_disc', 'quadrant_corner', 'harlequin', 'nested_diamonds', 'bordure_indented', 'fringed', 'pinwheel', 'big_arrow', 'thai_bands', 'saltire_quartered', 'wavy_hoist', 'sunburst_disc', 'corner_brackets', 'mountain_range', 'skyline', 'barcode', 'glitch', 'confetti', 'halftone', 'moire', 'swirl', 'brushstroke', 'torn_division', 'perspective_stripes', 'tumbling_blocks', 'honeycomb', 'venn', 'rays_from_point', 'ripples_hoist', 'maze_lines', 'random_bands', 'spiral', 'graph_paper', 'paly_bendy', 'quarterly_patterned', 'escutcheon', 'quarterly_embattled', 'nebuly_bands', 'barry_wavy', 'bendy_with_charges', 'bendy_corners', 'cross_counterchanged', 'chief_indented', 'base_wavy', 'pale_wavy', 'saltire_over_pattern', 'fess_dancetty', 'bordure_engrailed', 'orle', 'flaunches', 'per_chevron', 'per_pale_indented', 'per_bend_wavy', 'double_pennon_bordered', 'rounded_tongues', 'concave_fly', 'scalloped_fly', 'ogee_pennant', 'hanging_banner', 'd_shape', 'pennant_wave_border', 'swallowtail_flame_border', 'streamer_top', 'oval_flag', 'shield_flag', 'pointed_fly', 'wavy_fly', 'stripes_symbol_rows', 'central_band_rows', 'bordure_charged', 'seme', 'progress_chevrons', 'spectrum_stripes', 'wiphala', 'mozambique_style', 'eswatini_bands', 'seascape', 'rolling_hills', 'starfield', 'night_and_day', 'ziggurat', 'fan_bottom', 'lightning_band', 'bunting', 'hourglass', 'offset_per_saltire', 'tilted_tricolor', 'broken_stripes', 'mondrian', 'bauhaus_composition', 'red_wedge', 'suprematist', 'kente_weave', 'sawtooth_edges', 'hoist_panel_pinstripes', 'vertical_zigzags', 'patriarchal_cross_field', 'corner_sun', 'color_blocks', 'trapezoid_hoist', 'eritrea_split', 'golden_arrowhead', 'stacked_triangles', 'antigua_v', 'widening_rays', 'horizon_line', 'lower_stripes', 'hoist_bars_panel', 'canton_seme', 'sami_style', 'signal_square_center', 'unequal_bands', 'four_corner_bars', 'oblique_fan', 'reunion_rays', 'arrow_and_triangles', 'wavy_tribands', 'base_waves', 'pale_wavy_fimbriated', 'fess_thin_triple', 'hoist_double_bars', 'stripes_checkered_hoist', 'meander_stripes', 'lattice_band', 'bent_stripes_roundel', 'bend_charged', 'trigram', 'canadian_pale', 'symmetric_stripes', 'per_pale_fimbriated', 'charge_hoist_stripes_fly', 'quarterly_mixed', 'staircase_charged', 'half_waves', 'per_bend_two_charges', 'per_pale_two_charges', 'cross_with_stars', 'cross_charged_quarters', 'cross_saltire_star', 'offset_cross_quartered', 'cross_canton_charge', 'saltire_roundel', 'rays_chief', 'aurora_arc', 'open_ring', 'zia', 'taegeuk', 'sun_detached_rays', 'sun_canton', 'whirl_ring', 'tomoe', 'roundel_triad', 'fess_roundel', 'ensign_badge', 'striped_canton', 'star_grid_hoist', 'lozenge_bordure_charged', 'chevronny_bordered', 'wavy_pallets_bordure', 'label_chief', 'chief_charged', 'fess_three_charges', 'quincunx', 'two_and_one', 'charges_in_pale', 'symbol_ring', 'symbol_arc', 'bicolor_two_charges', 'canton_and_center', 'wavy_fess_two_charges', 'quarterly_triple_charges', 'lozengy_bendwise', 'ermine', 'billety', 'fess_chequy', 'quarterly_bendy_seme', 'per_pale_seme', 'sunrise_over_waves', 'constellation', 'single_hill', 'pennant_cap', 'portrait_banner', 'speed_lines', 'twin_bars_charged', 'vertical_stripes_pinlines', 'pale_fimbriated_charge', 'vertical_then_horizontal', 'buddhist_style', 'side_pinstripes', 'stripes_ornamental_edges', 'meander_borders', 'chequy_chief', 'arc_over_division', 'mountain_chevron', 'swoop_division', 'bend_crested_waves', 'per_bend_stripes_stars', 'dimidiated', 'cross_roundel', 'triple_line_cross', 'navarre_chains', 'ragged_saltire', 'petal_saltire', 'wavy_pall_roundel', 'sun_road', 'interlocking_rings', 'wavy_rays_star', 'hoist_panel_roundels', 'curved_hoist_hatched', 'right_triangle_flag', 'venetian_tabs', 'pointed_chevron_composite', 'arcade_rows']


# tvojih 36 originalnih lejauta (i 6 osnovnih koje JS koristi kao podlogu) ostaju tvoji, Python verzije
ORIGINAL_36 = {'american', 'bosnian', 'quadrisection', 'unicolor_multiemblem', 'unicolor', 'tricolor_vertical', 'tricolor_horizontal', 'bicolor_vertical',
               'bicolor_horizontal', 'bicolor_diagonal_left', 'bicolor_diagonal_right', 'bend_left', 'bend_right', 'pale', 'diamond', 'chevron', 'canton',
               'hoist_stripe', 'fly_stripe', 'bottom_stripe', 'offset_stripes_vertical', 'offset_stripes_horizontal', 'top_stripe', 'border', 'cross', 'saltire',
               'cross_saltire', 'pall', 'nordic_cross', 'canton_cross', 'stripes_horizontal', 'stripes_vertical', 'checkered', 'lozenges', 'sunburst', 'rays'}


def install():
    # Svi novi lejauti, uključujući 19 decembarskih: JS verzije su novije (sa ispravkama, npr. linija u corner_triangle
    # se produžava preko ivice), pa zamenjuju decembarske Python verzije iz svesvrstani_prosirenje.py.
    added = []
    for name in NEW_LAYOUTS:
        if name in ORIGINAL_36:
            continue
        setattr(FlagLayout, name, _make_method(name))
        added.append(name)
    FlagLayout.draw = _draw
    return added


INSTALLED = install()
