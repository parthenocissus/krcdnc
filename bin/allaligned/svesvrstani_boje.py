"""
Svesvrstani — novi sistem boja, boje simbola i grbovi na zastavama (prevod prototipa colors2.js i model.js).

Uključuje se iz flag_generator.py, posle klase Flag:

    from bin.allaligned.svesvrstani_boje import install as _sv_install
    _sv_install(Flag)

Šta radi:
- Flag.choose_different_color_default bira boje novim sistemom: paleta od 17 grupa sa
  pravilom tinktura (metal / boja / mrlja), budžet boja po zastavi, sekvence boja
  (zastave ponosa, panafričke...), raspoloženja (pastelno, neonsko...), ton, zasićenost,
  svetlina, boje van palete. Sve vrednosti dolaze iz rules['direct_rules'] i ostalih
  odeljaka flag-rules.json, posle klizača (InputDataUtil).
- Boja simbola se bira tako da ima kontrast sa poljem ispod simbola.
- Simbol zastave je u delu slučajeva grb (generator svesvrstani_grbovi), u bojama zastave.
- Drugi sloj lejauta: verovatnoća "bez drugog sloja" ne raste sa brojem lejauta.
"""
import math
from random import random, choices

from bin.allaligned import svesvrstani_js as J
from bin.allaligned.flag_layout import FlagLayout
from bin.allaligned.flag_symbol import FlagSymbol

DEFAULTS = {
    'sequence_chance': 0.04, 'mood_chance': 0.12, 'heraldry_chance': 0.2, 'heraldry_complexity': 0.5,
    'tincture_rule': 0.7, 'heraldic_tincture_rule': 0.95, 'off_palette': 0.15, 'wild_color': 0.02,
    'saturation_level': 0.5, 'lightness_level': 0.5, 'color_budget': 0.5, 'hue': 0, 'hue_strength': 0,
    'palette_size': 1 / 3, 'palette_size_strength': 0,
}
CLASS_OF_GROUP = {
    'white': 'metal', 'yellow': 'metal', 'gold': 'metal', 'cream': 'metal',
    'red': 'color', 'blue': 'color', 'green': 'color', 'purple': 'color', 'black': 'color', 'maroon': 'color', 'light_blue': 'color', 'turquoise': 'color', 'olive': 'color',
    'orange': 'stain', 'pink': 'stain', 'brown': 'stain', 'gray': 'stain',
}
MANY_COLOR_LAYOUTS = {'spectrum_stripes', 'wiphala', 'kente_weave', 'color_blocks', 'confetti', 'pixel_mosaic', 'random_bands', 'gradient_stripes',
                      'buddhist_style', 'quarterly_mixed', 'progress_chevrons', 'bendy_corners', 'offset_cross_quartered', 'rainbow_arc', 'glitch', 'triangle_mosaic', 'tartan',
                      'honeycomb', 'tumbling_blocks', 'mondrian', 'oblique_fan', 'pinwheel', 'symmetric_stripes', 'arc_over_division', 'interlocking_rings', 'concentric_circles'}
BUDGET = [(2, 0.28), (3, 0.42), (4, 0.2), (5, 0.1)]
SYMBOL_MIN_CONTRAST = 1.7      # simbol mora imati bar ovoliki kontrast sa svakim poljem ispod sebe
SYMBOL_FALLBACK = ['#ffffff', '#141414', '#d4af37', '#f2c200', '#cc0000', '#003897', '#229e45']


# =====================================================================
# MATEMATIKA BOJA
# =====================================================================
def to_hex(c):
    """Boja u obliku #rrggbb (Python generator ponekad daje ime ili kratak hex)."""
    if isinstance(c, dict):
        c = c.get('value')
    r, g, b = J._hexish(c) if c else (128, 128, 128)
    return '#%02x%02x%02x' % (r, g, b)


def hex_to_hsl(h):
    r, g, b = [x / 255 for x in J._hexish(h)]
    mx, mn = max(r, g, b), min(r, g, b)
    l = (mx + mn) / 2
    if mx == mn:
        return 0.0, 0.0, l
    d = mx - mn
    s = d / (2 - mx - mn) if l > 0.5 else d / (mx + mn)
    if mx == r:
        hh = (g - b) / d + (6 if g < b else 0)
    elif mx == g:
        hh = (b - r) / d + 2
    else:
        hh = (r - g) / d + 4
    return hh * 60, s, l


def hsl_to_hex(h, s, l):
    h = ((h % 360) + 360) % 360
    s, l = max(0, min(1, s)), max(0, min(1, l))
    c = (1 - abs(2 * l - 1)) * s
    x = c * (1 - abs((h / 60) % 2 - 1))
    m = l - c / 2
    if h < 60:
        r, g, b = c, x, 0
    elif h < 120:
        r, g, b = x, c, 0
    elif h < 180:
        r, g, b = 0, c, x
    elif h < 240:
        r, g, b = 0, x, c
    elif h < 300:
        r, g, b = x, 0, c
    else:
        r, g, b = c, 0, x
    return J.rgbToHex((r + m) * 255, (g + m) * 255, (b + m) * 255)


def lum(h):
    def ch(x):
        x /= 255
        return x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
    r, g, b = [ch(v) for v in J._hexish(h)]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def chroma_of(s, l):
    return s * (1 - abs(2 * l - 1))


def clamp01(x):
    return max(0.0, min(1.0, x))


def cuni(a, b):
    return a + (b - a) * random()


def cchoice(arr):
    return arr[math.floor(random() * len(arr))]


def cgauss():
    u = v = 0
    while not u:
        u = random()
    while not v:
        v = random()
    return math.sqrt(-2 * math.log(u)) * math.cos(2 * math.pi * v)


def weighted(items, key=lambda x: x['weight']):
    ws = [max(0.0, key(x)) for x in items]
    if not items or sum(ws) <= 0:
        return items[0] if items else None
    return choices(items, ws)[0]


# =====================================================================
# PALETA I KONTROLE (iz pravila)
# =====================================================================
class Ctl:
    def __init__(self, rules):
        D = dict(DEFAULTS)
        D.update(rules.get('direct_rules', {}))
        self.D = D
        self.tincture = D['tincture_rule']
        self.off_palette = D['off_palette']
        self.wild = D['wild_color']
        self.sat = 2 * D['saturation_level'] - 1
        self.light = 2 * D['lightness_level'] - 1
        self.hue = D.get('hue') or 0
        self.hue_strength = D.get('hue_strength') or 0
        self.palette = []
        self.index = {}
        for g in rules['colors']:
            cls = g.get('class') or CLASS_OF_GROUP.get(g['name'], 'color')
            sw = sum(v['weight'] for v in g['variations']) or 1
            vs = []
            for v in g['variations']:
                h, s, l = hex_to_hsl(v['value'])
                e = {'name': v['name'], 'value': to_hex(v['value']), 'group': g['name'], 'cls': cls, 'h': h, 's': s, 'l': l,
                     'chroma': chroma_of(s, l), 'lum': lum(v['value']), 'share': v['weight'] / sw}
                vs.append(e)
                self.index[e['value']] = e
            self.palette.append({'name': g['name'], 'weight': g['weight'], 'cls': cls, 'variations': vs})
        self.sequences = rules.get('sequences', [])
        moods = rules.get('moods', [])
        others = [m for m in moods if m['name'] != 'normal']
        so = sum(m['weight'] for m in others) or 1
        self.moods = [{'name': 'normal', 'weight': 1 - D['mood_chance']}] + [{'name': m['name'], 'weight': D['mood_chance'] * m['weight'] / so} for m in others]
        b = D['color_budget']
        # željeni broj boja (nacionalni klizači: trobojka = 3 boje)
        self.pin = D.get('palette_size_strength', 0) or 0
        pn = 2 + 3 * D.get('palette_size', 1 / 3)
        self.budget = [(n, w * math.exp(3 * (b - 0.5) * (n - 3)) * ((1 - self.pin) + self.pin * math.exp(-2 * (n - pn) ** 2)))
                       for n, w in BUDGET]

    def class_of(self, hx):
        k = self.index.get(hx)
        if k:
            return k['cls']
        h, s, l = hex_to_hsl(hx)
        if lum(hx) > 0.5:
            return 'metal'
        if chroma_of(s, l) < 0.18 and l > 0.2:
            return 'stain'
        return 'color'

    def pref(self, v):
        f = 1.0
        if self.hue_strength > 0 and v['chroma'] > 0.12:
            f *= math.exp(3.5 * self.hue_strength * (math.cos((v['h'] - self.hue) * math.pi / 180) - 1))
        if self.sat:
            f *= math.exp(5 * self.sat * (v['chroma'] - 0.45))
        if self.light:
            f *= math.exp(6 * self.light * (v['lum'] - 0.3))
        return f

    def tincture_factor(self, hx, against, strength=None):
        """meko pravilo tinktura: koliko je boja dobra uz susednu"""
        if not against:
            return 1.0
        strength = self.tincture if strength is None else strength
        cr = contrast(hx, against)
        if hx.lower() == against.lower() or cr < 1.15:
            return 0.01
        if strength <= 0:
            return 1.0
        a, c = self.class_of(against), self.class_of(hx)
        f = 1.0

        def k(p):
            return (1 - strength) ** p
        if a != 'stain' and c != 'stain' and a == c:
            f *= k(1.8)
        elif (a == 'stain' or c == 'stain') and cr < 2.2:
            f *= k(1.2)
        if cr < 1.6:
            f *= k(1.5)
        return max(f, 0.01)

    def gen_color(self):
        h = self.hue + cgauss() * (1 - self.hue_strength) * 110 if self.hue_strength > 0 else random() * 360
        s = clamp01(cuni(0.5, 0.95) + self.sat * 0.4)
        l = clamp01(cuni(0.28, 0.58) + self.light * 0.25)
        return hsl_to_hex(h, s, l)

    def base_hue(self):
        return self.hue + cgauss() * (1 - self.hue_strength) * 60 if self.hue_strength > 0 else random() * 360

    def mood_colors(self, mood, n):
        ds, dl = self.sat * 0.25, self.light * 0.15
        H = self.base_hue()
        out = []
        for i in range(n):
            if mood == 'pastel':
                c = hsl_to_hex(H + i * cuni(70, 140), clamp01(cuni(0.45, 0.75) + ds), clamp01(cuni(0.76, 0.87) + dl))
            elif mood == 'neon':
                c = hsl_to_hex(cchoice([320, 185, 95, 58, 25, 275, 0]) + cuni(-8, 8), 1, clamp01(0.52 + dl * 0.3))
            elif mood == 'earth':
                c = hsl_to_hex(cchoice([18, 28, 36, 45, 75, 95, 30]) + cuni(-6, 6), clamp01(cuni(0.25, 0.55) + ds), clamp01(cuni(0.2, 0.55) + dl))
            elif mood == 'mono':
                c = hsl_to_hex(H + cuni(-6, 6), clamp01(cuni(0.45, 0.8) + ds), clamp01(0.16 + 0.7 * ((i + cuni(0, 0.6)) / n) + dl * 0.5))
            elif mood == 'vintage':
                c = hsl_to_hex(cchoice([8, 20, 35, 45, 95, 170, 200, 350]) + cuni(-8, 8), clamp01(cuni(0.2, 0.42) + ds), clamp01(cuni(0.35, 0.7) + dl))
            elif mood == 'dark':
                c = hsl_to_hex(H + i * cuni(40, 120), clamp01(cuni(0.45, 0.85) + ds), clamp01(cuni(0.08, 0.28) + dl * 0.5))
            elif mood == 'jewel':
                c = hsl_to_hex(cchoice([345, 160, 220, 280, 45, 195, 0]) + cuni(-6, 6), clamp01(cuni(0.7, 0.95) + ds), clamp01(cuni(0.22, 0.38) + dl * 0.5))
            elif mood == 'complementary':
                c = hsl_to_hex(H + (i % 2) * 180 + cuni(-10, 10), clamp01(cuni(0.55, 0.9) + ds), clamp01(cuni(0.3, 0.6) + dl))
            else:  # analogous
                c = hsl_to_hex(H + (i - (n - 1) / 2) * cuni(22, 35), clamp01(cuni(0.55, 0.9) + ds), clamp01(cuni(0.3, 0.62) + dl))
            out.append(c)
        if mood == 'neon' and random() < 0.6:
            out[0] = '#0a0a0a'
        if mood == 'earth' and random() < 0.5:
            out[-1] = cchoice(['#f5e6c4', '#efe1b8'])
        if mood in ('vintage', 'dark') and random() < 0.5:
            out[-1] = cchoice(['#efe1b8', '#e8dcc0', '#d9cfb8']) if mood == 'vintage' else cchoice(['#d4af37', '#e8e2d0', '#c0c0c0'])
        if mood == 'jewel' and random() < 0.6:
            out[-1] = cchoice(['#d4af37', '#cfb53b', '#f2e6c8'])
        if mood in ('complementary', 'pastel') and random() < 0.45:
            out[-1] = cchoice(['#ffffff', '#2b2d42', '#3d405b']) if mood == 'pastel' else '#ffffff'
        return out


# =====================================================================
# BOJE JEDNE ZASTAVE
# =====================================================================
class ColorSystem:
    def __init__(self, flag):
        self.flag = flag
        C = self.C = Ctl(flag.rules)
        self.used_groups = set()
        self.palette, self.counts = [], {}
        self.complexity = flag.genflag_origin.complexity
        try:
            layout_name = flag.flag_layout.layout['name']
        except AttributeError:
            layout_name = ''
        # sekvenca boja
        self.seq = None
        if C.sequences and random() < C.D['sequence_chance']:
            self.seq = weighted(C.sequences)
        self.seq_i, self.seq_rev = 0, False
        if self.seq:
            self.seq_rev = not self.seq.get('palindrome') and random() < 0.2
            self.seq_i = 0 if random() < 0.85 else math.floor(random() * len(self.seq['colors']))
        # raspoloženje
        self.mood = 'normal' if self.seq else weighted(C.moods)['name']
        many = layout_name in MANY_COLOR_LAYOUTS
        n = weighted(C.budget, key=lambda x: x[1])[0]
        if random() >= C.pin:
            if self.complexity > 0.7 and random() < 0.5:
                n += 1
            if self.complexity < 0.3 and n > 2 and random() < 0.5:
                n -= 1
        self.budget_n = 12 if many else n
        self.mood_pool = C.mood_colors(self.mood, 8 if many else max(n, 3)) if self.mood != 'normal' else None

    def last(self):
        u = self.flag.used_colors
        return to_hex(u[-1]) if u else None

    def _push(self, hx, name='svesvrstani'):
        self.flag.used_colors.append({'name': name, 'value': hx})

    def color(self, against=None):
        against = self.last() if against is None else against
        if self.seq:
            cs = self.seq['colors']
            i = self.seq_i % len(cs)
            self.seq_i += 1
            c = cs[len(cs) - 1 - i if self.seq_rev else i]
        elif len(self.palette) < self.budget_n:
            c = self.fresh(against)
            self.palette.append(c)
        else:
            c = self.reuse(against)
        self.counts[c] = self.counts.get(c, 0) + 1
        self._push(c)
        return c

    def fresh(self, against, need=None):
        C = self.C
        need = need or (lambda hx: True)

        def hd(a, b):
            d = abs(hex_to_hsl(a)[0] - hex_to_hsl(b)[0]) % 360
            return min(d, 360 - d)

        def distinct(hx):
            return 1 if all(contrast(p, hx) > 1.12 or hd(p, hx) > 25 for p in self.palette) else 0.05
        if self.mood_pool is not None:
            if not self.mood_pool:
                self.mood_pool = C.mood_colors(self.mood, 4)
            ts = C.tincture * (0.3 if self.mood in ('pastel', 'mono') else 0.6)
            pool = [hx for hx in self.mood_pool if need(hx)]
            if not pool:
                return None
            pick = weighted(pool, key=lambda hx: C.tincture_factor(hx, against, ts))
            self.mood_pool.remove(pick)
            return pick
        if random() < C.wild:
            hx = J.rgbToHex(random() * 255, random() * 255, random() * 255)
            if need(hx):
                return hx
        if random() < C.off_palette:
            cands = []
            for k in range(8):
                hx = C.gen_color()
                if k >= 5:
                    h, s0, _l = hex_to_hsl(hx)
                    hx = hsl_to_hex(h, s0 * 0.8, cuni(0.1, 0.2)) if k == 7 else hsl_to_hex(h, clamp01(s0 * 0.7 + C.sat * 0.2), cuni(0.8, 0.93))
                cands.append((hx, C.tincture_factor(hx, against) * distinct(hx) * (1 if need(hx) else 0)))
            if max(w for _, w in cands) > 0.3:
                return weighted(cands, key=lambda x: x[1])[0]
        groups = [g for g in C.palette if g['name'] not in self.used_groups]
        if not groups:
            self.used_groups.clear()
            groups = C.palette
        cands = []
        for g in groups:
            for v in g['variations']:
                w = g['weight'] * v['share'] * C.pref(v) * C.tincture_factor(v['value'], against) * distinct(v['value'])
                if w > 0 and need(v['value']):
                    cands.append((v, w))
        if not cands:
            if need is not None:
                for _ in range(12):
                    hx = C.gen_color()
                    if need(hx):
                        return hx
                return None
            return C.gen_color()
        v = weighted(cands, key=lambda x: x[1])[0]
        self.used_groups.add(v['group'])
        return v['value']

    def reuse(self, against):
        C = self.C
        cands = [(hx, C.tincture_factor(hx, against) / (1 + 0.5 * self.counts.get(hx, 0)))
                 for hx in self.palette if not against or hx.lower() != against.lower()]
        return weighted(cands, key=lambda x: x[1])[0] if cands else self.palette[0]

    def color_from(self, group_name):
        if self.seq or self.mood_pool is not None:
            return self.color()
        g = next((x for x in self.C.palette if x['name'] == group_name), None)
        if g is None:
            return self.color()
        v = weighted(g['variations'], key=lambda v: v['share'] * self.C.pref(v))
        self.used_groups.add(g['name'])
        if len(self.palette) < self.budget_n:
            self.palette.append(v['value'])
        self._push(v['value'], v['name'])
        return v['value']

    def _bg_from_points(self, pts):
        cnt = {}
        for x, y in pts:
            b = color_at(self.flag, x, y)
            if b:
                cnt[b.lower()] = cnt.get(b.lower(), 0) + 1
        tot = sum(cnt.values())
        return [b for b, n in cnt.items() if n >= max(1, 0.06 * tot)]

    def background_under(self, pos, size, group=None):
        """boje polja ispod celog simbola (mreža 9x9 tačaka preko njegovog kvadrata), ne samo ispod sredine;
        group: sva mesta na kojima se isti simbol ponavlja (iste boje), pa boja mora da se vidi na svima"""
        center = color_at(self.flag, pos[0], pos[1]) or self.last()
        pts = []
        for (px, py), sz in (group or [(pos, size)]):
            r = (sz or 0) * 0.48
            pts += [(px + r * i / 4, py + r * j / 4) for i in range(-4, 5) for j in range(-4, 5)] if r > 0 else [(px, py)]
        bgs = self._bg_from_points(pts)
        if not bgs and center:
            bgs = [center.lower()]
        return center, bgs

    def background_rects(self, rects):
        pts = []
        for x0, y0, x1, y1 in rects:
            pts += [(x0 + (x1 - x0) * (0.08 + 0.84 * i / 6), y0 + (y1 - y0) * (0.08 + 0.84 * j / 6)) for i in range(7) for j in range(7)]
        return self._bg_from_points(pts)

    def symbol_color(self, pos, size=0, group=None):
        """boja simbola: iz palete zastave kad god se vidi na SVIM poljima ispod simbola;
        inače nova boja koja se razlikuje od svih tih polja (kao u prvoj verziji: novi par boja)"""
        C = self.C
        bg, bgs = self.background_under(pos, size, group)

        def score(hx):
            return min((contrast(hx, b) for b in bgs), default=99)

        def ok(hx):
            return score(hx) >= SYMBOL_MIN_CONTRAST
        c = None
        if self.seq:
            cs = [hx for hx in self.seq['colors'] if ok(hx)]
            if cs:
                c = weighted(cs, key=lambda hx: C.tincture_factor(hx, bg, 1))
        else:
            good = [(hx, w) for hx, w in ((hx, C.tincture_factor(hx, bg)) for hx in self.palette) if w > 0.6 and ok(hx)]
            if good and random() < 0.75:
                c = weighted(good, key=lambda x: x[1])[0]
            else:
                c = self.fresh(bg, need=ok)
                if c is not None and len(self.palette) < self.budget_n + 1:
                    self.palette.append(c)
        # zaštita: simbol se nikad ne utapa u pozadinu
        if c is None or not ok(c):
            pool = list(dict.fromkeys((self.seq['colors'] if self.seq else self.palette) + SYMBOL_FALLBACK))
            c = max(pool, key=score)
        self._push(c)
        return c


# =====================================================================
# BOJA ISPOD TAČKE
# =====================================================================
import re as _re
_NUM = _re.compile(r'-?\d*\.?\d+(?:e-?\d+)?')
_PAIR = _re.compile(r'-?\d*\.?\d+,-?\d*\.?\d+')


def _attr(t, a):
    m = _re.search(r'\s' + a + r'="([^"]*)"', t)
    return m.group(1) if m else None


def _f(v, d=0.0):
    if v is None:
        return d
    m = _NUM.search(v)
    return float(m.group(0)) if m else d


def _poly_contains(pts, x, y):
    inside = False
    j = len(pts) - 1
    for i in range(len(pts)):
        xi, yi = pts[i]
        xj, yj = pts[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-12) + xi:
            inside = not inside
        j = i
    return inside


def _markup_of(el):
    if isinstance(el, J._Raw):
        return el.markup
    try:
        return el.tostring()
    except Exception:  # noqa: BLE001
        return ''


_TOK = _re.compile(r'<(/?)(g|rect|circle|ellipse|path|line|polygon|polyline|clipPath|defs|mask|pattern|linearGradient|radialGradient)\b([^>]*?)(/?)>')
_TF = _re.compile(r'(matrix|translate|scale|rotate|skewX|skewY)\s*\(([^)]*)\)')


def _mul(m, n):
    a, b, c, d, e, f = m
    A, B, C, D, E, F = n
    return (a * A + c * B, b * A + d * B, a * C + c * D, b * C + d * D, a * E + c * F + e, b * E + d * F + f)


def _parse_tf(t):
    m = (1, 0, 0, 1, 0, 0)
    for name, args in _TF.findall(t or ''):
        v = [float(x) for x in _NUM.findall(args)]
        if name == 'matrix' and len(v) == 6:
            n = tuple(v)
        elif name == 'translate':
            n = (1, 0, 0, 1, v[0] if v else 0, v[1] if len(v) > 1 else 0)
        elif name == 'scale':
            sx = v[0] if v else 1
            n = (sx, 0, 0, v[1] if len(v) > 1 else sx, 0, 0)
        elif name == 'rotate':
            r = math.radians(v[0] if v else 0)
            co, si = math.cos(r), math.sin(r)
            cx, cy = (v[1], v[2]) if len(v) >= 3 else (0, 0)
            n = _mul(_mul((1, 0, 0, 1, cx, cy), (co, si, -si, co, 0, 0)), (1, 0, 0, 1, -cx, -cy))
        elif name == 'skewX':
            n = (1, 0, math.tan(math.radians(v[0])), 1, 0, 0)
        else:
            n = (1, math.tan(math.radians(v[0])), 0, 1, 0, 0)
        m = _mul(m, n)
    return m


def _inv(m):
    a, b, c, d, e, f = m
    det = a * d - b * c
    if abs(det) < 1e-12:
        return None
    return (d / det, -b / det, -c / det, a / det, (c * f - d * e) / det, (b * e - a * f) / det)


_POLY_CACHE = {}


def _path_polys(dstr):
    """putanja kao poligon(i); krive se usitne"""
    if dstr in _POLY_CACHE:
        return _POLY_CACHE[dstr]
    polys = []
    if not _re.search(r'[AQCSTaqcst]', dstr):
        for sub in _re.findall(r'[Mm][^Mm]*', dstr) or [dstr]:     # (re.split sa praznim poklapanjem ne radi na Pythonu 3.6)
            pts = [tuple(float(v) for v in p.split(',')) for p in _PAIR.findall(sub)]
            if not pts:
                nums = [float(v) for v in _NUM.findall(sub)]
                pts = list(zip(nums[0::2], nums[1::2]))
            if len(pts) > 2:
                polys.append(pts)
    else:
        try:
            from svgpathtools import parse_path
            P = parse_path(dstr)
            for sub in P.continuous_subpaths():
                pts = []
                for seg in sub:
                    k = 1 if type(seg).__name__ == 'Line' else 8
                    pts += [(seg.point(i / k).real, seg.point(i / k).imag) for i in range(k)]
                if len(pts) > 2:
                    polys.append(pts)
        except Exception:  # noqa: BLE001
            polys = []
    if len(_POLY_CACHE) > 20000:
        _POLY_CACHE.clear()
    _POLY_CACHE[dstr] = polys
    return polys


def _clips_of(flag):
    """clipPath oblici iz defs zastave: id -> [(inv, ime, tag, props)]"""
    try:
        defs = flag.fc.defs.elements
    except AttributeError:
        return {}
    key = len(defs)
    c = getattr(flag, '_sv_clips', None)
    if c and c[0] == key:
        return c[1]
    out = {}
    for el in defs:
        m = _markup_of(el)
        for cm in _re.finditer(r'<clipPath\b([^>]*)>(.*?)</clipPath>', m, _re.S):
            cid = _attr(' ' + cm.group(1), 'id')
            if cid:
                out[cid] = _parse_shapes(cm.group(2), clip=True)
    flag._sv_clips = (key, out)
    return out


def _parse_shapes(m, clip=False, clips=None):
    out = []
    stack = [((1, 0, 0, 1, 0, 0), {}, None, 1.0)]     # (matrica, nasleđene boje, clip, providnost)
    skip = 0
    for close, name, attrs, selfclose in _TOK.findall(m):
        if name in ('clipPath', 'defs', 'mask', 'pattern', 'linearGradient', 'radialGradient'):
            if not selfclose:
                skip += -1 if close else 1
            continue
        if skip:
            continue
        a = ' ' + attrs
        if name == 'g':
            if close:
                if len(stack) > 1:
                    stack.pop()
            elif not selfclose:
                M0, inh0, cl0, op0 = stack[-1]
                inh = dict(inh0)
                for k in ('fill', 'stroke', 'stroke-width'):
                    v = _attr(a, k)
                    if v is not None:
                        inh[k] = v
                M = _mul(M0, _parse_tf(_attr(a, 'transform')))
                cl = cl0
                cp = _attr(a, 'clip-path')
                if cp and clips is not None:
                    mm = _re.match(r'url\(#([^)]+)\)', cp)
                    if mm and mm.group(1) in clips:
                        cl = (cl0 or []) + [(M, clips[mm.group(1)])]
                op = op0 * _f(_attr(a, 'opacity'), 1.0)
                stack.append((M, inh, cl, op))
            continue
        if close:
            continue
        M0, inh0, cl0, op0 = stack[-1]
        props = dict(inh0)
        for k in ('fill', 'stroke', 'stroke-width'):
            v = _attr(a, k)
            if v is not None:
                props[k] = v
        props['_op'] = op0 * _f(_attr(a, 'opacity'), 1.0) * _f(_attr(a, 'fill-opacity'), 1.0)
        if clip:
            props.setdefault('fill', '#000000')
        M = _mul(M0, _parse_tf(_attr(a, 'transform')))
        out.append((_inv(M), name, '<' + name + a + '>', props, cl0))
    return out


def _shapes_of(flag):
    """oblici lejauta sa njihovim transformacijama, redom crtanja (keš po zastavi)"""
    try:
        els = flag.flag_layout.g.elements
    except AttributeError:
        return []
    key = (len(els), id(els[-1]) if els else 0)
    c = getattr(flag, '_sv_shapes', None)
    if c and c[0] == key:
        return c[1]
    clips = _clips_of(flag)
    outer = None
    try:
        cp = flag.flag_layout.g.attribs.get('clip-path')
        mm = _re.match(r'url\(#([^)]+)\)', cp or '')
        if mm and mm.group(1) in clips:
            outer = [((1, 0, 0, 1, 0, 0), clips[mm.group(1)])]     # oblik zastave (zastavice, zastave-štitovi...)
    except AttributeError:
        pass
    out = []
    for el in els:
        out += [(i, n, t, p, (outer or []) + (cl or [])) for i, n, t, p, cl in _parse_shapes(_markup_of(el), clips=clips)]
    flag._sv_shapes = (key, out)
    return out


def _hit(sh, x, y):
    """boja oblika u tački (ili None)"""
    inv, name, t, props, _cl = sh
    if inv is None:
        return None
    a, b, c, d, e, f = inv
    px, py = a * x + c * y + e, b * x + d * y + f
    fill, stroke, sw = props.get('fill'), props.get('stroke'), _f(props.get('stroke-width'))
    ok_fill = fill is not None and fill != 'none' and not fill.startswith('url(')
    if fill is None and name not in ('line', 'polyline'):
        ok_fill, fill = True, '#000000'        # SVG: bez fill atributa oblik je crn
    has_stroke = stroke and stroke != 'none' and not stroke.startswith('url(') and sw > 0
    if name == 'rect':
        rx, ry, rw, rh = _f(_attr(t, 'x')), _f(_attr(t, 'y')), _f(_attr(t, 'width')), _f(_attr(t, 'height'))
        if has_stroke:
            inner = rx + sw / 2 <= px <= rx + rw - sw / 2 and ry + sw / 2 <= py <= ry + rh - sw / 2
            outer = rx - sw / 2 <= px <= rx + rw + sw / 2 and ry - sw / 2 <= py <= ry + rh + sw / 2
            if outer and not inner:
                return stroke
        if ok_fill and rx <= px <= rx + rw and ry <= py <= ry + rh:
            return fill
    elif name in ('circle', 'ellipse'):
        cx, cy = _f(_attr(t, 'cx')), _f(_attr(t, 'cy'))
        if name == 'circle':
            rx = ry = _f(_attr(t, 'r'))
        else:
            rx, ry = _f(_attr(t, 'rx')), _f(_attr(t, 'ry'))
        if rx <= 0 or ry <= 0:
            return None
        q = math.hypot((px - cx) / rx, (py - cy) / ry)
        if has_stroke and abs(q - 1) * min(rx, ry) <= sw / 2:
            return stroke
        if ok_fill and q <= 1:
            return fill
    elif name == 'line':
        x1, y1, x2, y2 = (_f(_attr(t, k)) for k in ('x1', 'y1', 'x2', 'y2'))
        L2 = (x2 - x1) ** 2 + (y2 - y1) ** 2
        u = max(0, min(1, ((px - x1) * (x2 - x1) + (py - y1) * (y2 - y1)) / (L2 or 1)))
        if has_stroke and math.hypot(px - x1 - u * (x2 - x1), py - y1 - u * (y2 - y1)) <= sw / 2:
            return stroke
    else:
        dstr = _attr(t, 'd') if name == 'path' else ('M' + (_attr(t, 'points') or '').strip())
        if not dstr or dstr == 'M':
            return None
        polys = _path_polys(dstr)
        if has_stroke:
            for pts in polys:
                seq = pts + ([pts[0]] if name != 'polyline' and 'z' in dstr.lower() else [])
                for (x1, y1), (x2, y2) in zip(seq, seq[1:]):
                    L2 = (x2 - x1) ** 2 + (y2 - y1) ** 2
                    u = max(0, min(1, ((px - x1) * (x2 - x1) + (py - y1) * (y2 - y1)) / (L2 or 1)))
                    if math.hypot(px - x1 - u * (x2 - x1), py - y1 - u * (y2 - y1)) <= sw / 2:
                        return stroke
        if ok_fill and name != 'polyline':
            inside = False
            for pts in polys:
                if _poly_contains(pts, px, py):
                    inside = not inside
            if inside:
                return fill
    return None


def _in_clips(cl, x, y):
    for M, shapes in cl or []:
        inv = _inv(M)
        if inv is None:
            return False
        a, b, c, d, e, f = inv
        px, py = a * x + c * y + e, b * x + d * y + f
        if not any(_hit(sh, px, py) for sh in shapes):
            return False
    return True


def _mix(c1, c2, t):
    a, b = J._hexish(to_hex(c1)), J._hexish(to_hex(c2))
    return J.rgbToHex(*(a[i] * t + b[i] * (1 - t) for i in range(3)))


def _color_below(shapes, i, x, y):
    while i >= 0:
        sh = shapes[i]
        c = _hit(sh, x, y)
        if c is not None and _in_clips(sh[4], x, y):
            op = sh[3].get('_op', 1.0)
            if op >= 0.98:
                return to_hex(c)
            under = _color_below(shapes, i - 1, x, y) or '#ffffff'
            return _mix(c, under, op)
        i -= 1
    return None


def color_at(flag, x, y):
    """boja zastave u tački (bez simbola): poštuje transformacije, clip-path, providnost i poteze"""
    shapes = _shapes_of(flag)
    return _color_below(shapes, len(shapes) - 1, x, y)


# =====================================================================
# GRB KAO SIMBOL
# =====================================================================
_G = None


def _grb():
    global _G
    if _G is None:
        from bin.allaligned import svesvrstani_grbovi as G
        _G = G
    return _G


def _map_to_palette(G, pal):
    mp, boost = {}, []
    for k, T in G.TINCTURES.items():
        if T.get('fur'):
            continue
        best, bd = None, 1e9
        for hx in pal:
            a, b = J._hexish(hx), J._hexish(T['hex'])
            d = math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2)
            if d < bd:
                best, bd = hx, d
        if best and bd < 130:
            mp[k] = best
            boost.append(k)
    return mp, boost


STYLE_SR = {'shield': 'samo štit', 'crowned': 'sa krunom', 'full': 'puni grb', 'civic': 'gradski', 'emblem': 'amblem', 'seal': 'pečat', 'flat': 'ravni'}


_TR = _re.compile(r'translate\(([-\d.]+),([-\d.]+)\)\s*scale\(([-\d.]+)\)')


def _coat_field_colors(grb):
    """boje polja štita (pre prve figure)"""
    m = _re.search(r'clip-path="url\(#[^"]+\)">(.*?)(?:<g|</g>)', grb['inner'], _re.S)
    seg = m.group(1) if m else ''
    cols = [to_hex(c).lower() for c in _re.findall(r'fill="([^"]+)"', seg) if c != 'none' and not c.startswith('url(')]
    return list(dict.fromkeys(cols))


def _coat_shield_rect(grb, pos, size):
    S = size * 1.3
    k = S / 200
    m = _TR.search(grb['inner'])
    a, b, c = (float(m.group(1)), float(m.group(2)), float(m.group(3))) if m else (0.0, 0.0, 2.0)
    return (pos[0] - S / 2 + k * (a + c * 10), pos[1] - S / 2 + k * (b + c * 6),
            pos[0] - S / 2 + k * (a + c * 90), pos[1] - S / 2 + k * (b + c * 96))


def make_coat(flag, size, places=None):
    """Grb u bojama zastave; vraća JSObj(inner, text, style).
    places: [(pos, size)] svih mesta gde stoji grb; polje štita mora da se vidi na svakom polju ispod njega."""
    G = _grb()
    rules = flag.rules
    D = dict(DEFAULTS)
    D.update(rules.get('direct_rules', {}))
    H = rules.get('heraldry', {})
    for t in H.get('tinctures', []):
        if t['name'] in G.TINCTURES:
            G.TINCTURES[t['name']]['w'] = t['weight']
    for t in H.get('styles', []):
        for s in G.STYLES:
            if s['k'] == t['name']:
                s['w'] = t['weight']
    for t in H.get('divisions', []):
        if t['name'] in G.DIVISIONS:
            G.DIVISIONS[t['name']]['w'] = t['weight']
    for t in H.get('ordinaries', []):
        if t['name'] in G.ORDINARIES:
            G.ORDINARIES[t['name']]['w'] = t['weight']
    cw = {c['name']: c['weight'] for c in H.get('charges', [])}
    for c in G.CHARGES:
        if c['id'] in cw:
            c['w'] = cw[c['id']]
    cs = _cs(flag)
    pal = list(dict.fromkeys(cs.palette or [to_hex(c) for c in flag.used_colors]))
    mp, boost = _map_to_palette(G, pal)
    styles = [(s['k'], s['w'] * (0.3 if s['k'] == 'full' and size < 40 else 1)) for s in G.STYLES]
    best, best_score = None, -1
    for attempt in range(12):
        own = attempt < 7          # prvo u bojama zastave, posle i u ostalim heraldičkim bojama
        G.CTL['palette'], G.CTL['map'], G.CTL['boost'] = ('flag', J.JSObj(mp), boost) if own else ('heraldic', J.JSObj({}), None)
        G.CTL['tincture'] = D['heraldic_tincture_rule']
        st = weighted(styles, key=lambda x: x[1])[0]
        try:
            grb = G.makeGrb(J.JSObj({'style': st, 'complexity': D['heraldry_complexity']}))
        finally:
            G.CTL['palette'], G.CTL['boost'] = 'heraldic', None
        if not places:
            return grb
        bgs = cs.background_rects([_coat_shield_rect(grb, p, sz) for p, sz in places])
        fields = _coat_field_colors(grb)
        score = min((contrast(fc, b) for fc in fields for b in bgs), default=99)
        if score > best_score:
            best, best_score = grb, score
        if score >= SYMBOL_MIN_CONTRAST:
            break
    return best


def heraldry_chance(base, size, h):
    """grb je češći kao veliki pojedinačni simbol, a ređi kao sitan simbol u nizu"""
    rel = size / h if h else 0.3
    m = 1.6 if rel >= 0.35 else 0.35 if rel < 0.2 else 1.0
    return min(0.95, base * m)


def _coat_build(self, d):
    if getattr(self, '_sv_coat', None) is None:
        group = getattr(self, '_sv_group', None) or [(d['pos'], d['size'])]
        self._sv_coat = make_coat(self.flag, d['size'], group)
    size = d['size'] * 1.3
    x, y = d['pos']
    k = size / 200
    return J._Raw(f'<g transform="translate({J.f2(x - size / 2)},{J.f2(y - size / 2)}) scale({J.f2(k)})">{self._sv_coat["inner"]}</g>')



# ---------------------------------------------------------------------
# Glavni oblik simbola (najveća putanja) mora da se vidi na pozadini.
# Simbol iz SVG fajla često boji svoje putanje bojama iz fajla ili
# sledećim bojama zastave; ako glavni oblik ispadne iste boje kao neko
# polje ispod njega, prebojimo ga (i sve delove iste boje) vidljivom bojom.
# ---------------------------------------------------------------------
_SIL = {}


def _silhouette_index(symbol):
    key = symbol.get('file_name')
    if key in _SIL:
        return _SIL[key]
    best, ba = 0, -1
    try:
        from svgpathtools import parse_path
        for i, p in enumerate(symbol.get('paths') or []):
            try:
                x0, x1, y0, y1 = parse_path(p['d']).bbox()
            except Exception:  # noqa: BLE001
                continue
            a = (x1 - x0) * (y1 - y0)
            if a > ba:
                best, ba = i, a
    except ImportError:
        pass
    if key:
        _SIL[key] = best
    return best


def _fix_silhouette(sym):
    d = sym.symbol_data
    if not sym.color_vector or not d or 'pos' not in d:
        return
    cs = _cs(sym.flag)
    i = _silhouette_index(sym.symbol) if 'paths' in (sym.symbol or {}) else 0
    i = min(i, len(sym.color_vector) - 1)
    main = sym.color_vector[i]['fill']
    if not main or main == 'none' or str(main).startswith('url('):
        return
    _bg, bgs = cs.background_under(d['pos'], d.get('size', 0), getattr(sym, '_sv_group', None))
    main_hx = to_hex(main).lower()

    def score(hx):
        return min((contrast(hx, b) for b in bgs), default=99)
    if score(main_hx) >= SYMBOL_MIN_CONTRAST:
        return
    inner = {to_hex(cv['fill']).lower() for j, cv in enumerate(sym.color_vector)
             if cv['fill'] and cv['fill'] != 'none' and not str(cv['fill']).startswith('url(') and to_hex(cv['fill']).lower() != main_hx}
    pool = list(dict.fromkeys((cs.seq['colors'] if cs.seq else cs.palette) + SYMBOL_FALLBACK))
    good = [hx for hx in pool if score(hx) >= SYMBOL_MIN_CONTRAST and hx.lower() not in inner]
    new = None
    if good:
        new = weighted(good, key=lambda hx: cs.C.tincture_factor(hx, _bg) + 0.05)
    else:
        new = cs.fresh(_bg, need=lambda hx: score(hx) >= SYMBOL_MIN_CONTRAST and hx.lower() not in inner)
    if new is None:
        new = max(pool, key=score)
    for cv in sym.color_vector:
        if cv['fill'] and cv['fill'] != 'none' and not str(cv['fill']).startswith('url(') and to_hex(cv['fill']).lower() == main_hx:
            cv['fill'] = new


# =====================================================================
# UKLJUČIVANJE
# =====================================================================
def _cs(flag):
    cs = getattr(flag, '_sv_cs', None)
    if cs is None:
        cs = ColorSystem(flag)
        flag._sv_cs = cs
    return cs


def install(Flag):
    def choose_different_color_default(self):
        return _cs(self).color()

    _orig_alt_chance = Flag.set_alternating_colors_chance

    def set_alternating_colors_chance(self, factor=1):
        if _cs(self).seq:          # niz boja ide redom, bez naizmeničnih boja
            return
        _orig_alt_chance(self, factor)

    def choose_different_color_alt(self):
        self.alternating = True
        if len(self.used_colors) < 2 or _cs(self).seq:
            return self.choose_different_color_default()
        c = self.used_colors[-2]
        self.used_colors.append(c)
        return c['value'] if isinstance(c, dict) else c

    Flag.choose_different_color_default = choose_different_color_default
    Flag.choose_different_color_alt = choose_different_color_alt
    Flag.set_alternating_colors_chance = set_alternating_colors_chance

    # --- simboli: prva boja ima kontrast sa SVIM poljima ispod simbola; grb kao simbol ---
    def sym_choose_different_color(self):
        n = getattr(self, '_sv_n', 0)
        self._sv_n = n + 1
        d = getattr(self, '_sv_ctx', None) or self.symbol_data
        if n == 0 and d and 'pos' in d:
            group = None if getattr(self, '_sv_ctx', None) else getattr(self, '_sv_group', None)
            return _cs(self.flag).symbol_color(d['pos'], d.get('size', 0), group)
        return self.flag.choose_different_color()

    # kopije simbola crtaju se metodom glavnog simbola i njegovim bojama:
    # glavni simbol zna sva mesta (grupa), a kopija ne troši svoje boje
    _orig_copy = FlagSymbol.copy

    def sym_copy(self, sym_data):
        c = _orig_copy(self, sym_data)
        if not hasattr(self, '_sv_group'):
            self._sv_group = []
        self._sv_group.append((sym_data['pos'], sym_data.get('size', 0)))
        c._sv_copy = True
        return c

    def sym_draw(self):
        owner = getattr(self.build_symbol, '__self__', self)
        if getattr(self, '_sv_copy', False):
            self.colors_defined = True
        if owner is self and hasattr(self, '_sv_group'):
            me = (self.symbol_data['pos'], self.symbol_data.get('size', 0))
            if me not in self._sv_group:
                self._sv_group.append(me)
        # boje se biraju tek pri crtanju: lejaut je tada nacrtan, a sva mesta simbola poznata
        if not owner.colors_defined:
            owner._sv_drawing = True
            try:
                owner.define_colors()
            finally:
                owner._sv_drawing = False
        owner._sv_n, owner._sv_ctx = 0, self.symbol_data      # proceduralni simboli (krug, zvezda...) biraju boju pri crtanju
        try:
            symbol = self.build_symbol(self.symbol_data)
        finally:
            owner._sv_ctx = None
        self.fc.add(symbol)

    FlagSymbol.copy = sym_copy
    FlagSymbol.draw = sym_draw

    _orig_choose_symbol = FlagSymbol.choose_symbol

    def choose_symbol(self):
        D = self.flag.rules.get('direct_rules', {})
        size = (self.symbol_data or {}).get('size', 0)
        if random() < heraldry_chance(D.get('heraldry_chance', DEFAULTS['heraldry_chance']), size, self.h):
            self.build_symbol = self.coat_of_arms
            return {'name': 'coat_of_arms', 'color': 'full'}
        return _orig_choose_symbol(self)

    _orig_define_colors = FlagSymbol.define_colors

    def define_colors(self):
        if not getattr(self, '_sv_drawing', False):
            return                     # odloženo do crtanja (vidi sym_draw)
        if self.symbol is not None and self.symbol.get('name') == 'coat_of_arms':
            self.change_alternating(1)
            self.colors_defined = True
            return
        _orig_define_colors(self)
        _fix_silhouette(self)

    FlagSymbol.choose_different_color = sym_choose_different_color
    FlagSymbol.choose_symbol = choose_symbol
    FlagSymbol.define_colors = define_colors
    FlagSymbol.coat_of_arms = _coat_build

    # --- drugi sloj lejauta: "bez drugog sloja" ne raste sa brojem lejauta ---
    def set_layer2(self):
        if 'layer2' not in self.layout:
            return {'name': 'none'}
        cands = [it for it in self.rules['layout'] if it['name'] in self.layout['layer2']]
        if not cands:
            return {'name': 'none'}
        base_total = self.rules.get('layout_weight_total')
        none_w = self.rules.get('layer2_none_weight')
        if none_w is None or not base_total:
            none_w = sum(it['weight'] for it in self.rules['layout'] if it['name'] not in self.layout['layer2'])
        else:
            none_w = none_w * sum(it['weight'] for it in self.rules['layout']) / base_total
        opts = cands + [{'weight': none_w, 'name': 'none'}]
        return choices(opts, [o['weight'] for o in opts])[0]

    FlagLayout.set_layer2 = set_layer2

    # JS lejauti zovu f.colorFrom(grupa): ide u novi sistem
    try:
        from bin.allaligned import svesvrstani_lejauti as SL
        SL.JSFlag.colorFrom = lambda f, group_name: _cs(f._lay.flag).color_from(group_name)
    except ImportError:
        pass
