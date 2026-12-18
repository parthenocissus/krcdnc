"""
Svesvrstani — predlog proširenja generatora (novi lejauti i proceduralni simboli).

Postojeći kod se NE menja: ovaj modul dodaje nove metode klasama FlagLayout
i FlagSymbol pri importu, a nova pravila se prosleđuju kroz rules_path / symbols_path.

Kada se odlučiš da ih uključiš trajno, svaka funkcija ovde se može prekopirati
kao metoda u flag_layout.py, odnosno flag_symbol.py, a JSON unosi u konfiguraciju.
"""
import math
from random import random, randint, randrange, uniform, choice

from bin.allaligned.flag_layout import FlagLayout
from bin.allaligned.flag_symbol import FlagSymbol


# ________________________________________________________
# NOVI LEJAUTI  (metode klase FlagLayout)

# Nazubljena traka uz koplje (npr. Katar, Bahrein)
def serrated_hoist(self):
    if self.layer2['name'] == 'none':
        self.unicolor()
    c = self.choose_different_color()
    x0 = self.w * uniform(0.2, 0.38)
    n = randint(5, 9)
    depth = self.h / n * uniform(0.7, 1.3)
    d = f"M0,0 L{x0},0 "
    for i in range(n):
        d += f"L{x0 + depth},{(i + 0.5) * self.h / n} L{x0},{(i + 1) * self.h / n} "
    d += f"L0,{self.h} z"
    self.g.add(self.fc.path(d=d, stroke='none', fill=c))
    wf = (x0 + depth + self.w) / 2 / self.w
    self.fsc.center_right(scale_factor=uniform(0.4, 0.55), width_fraction=wf)
    self.flag.symbol_chance *= 1.3


# Talasaste horizontalne pruge (more, reke, npr. Sejšeli / Kiribati)
def wavy_stripes(self):
    self.flag.set_alternating_colors_chance(factor=3)
    n = randint(3, 7)
    amp = self.h * uniform(0.015, 0.05)
    k = randint(1, 4)
    phase = uniform(0, 2 * math.pi)
    steps = 48
    for i in range(n):
        c = self.choose_different_color()
        if i == 0:
            self.g.add(self.fc.rect((0, 0), (self.w, self.h), stroke='none', fill=c))
            continue
        y0 = i * self.h / n
        pts = []
        for s in range(steps + 1):
            x = s * self.w / steps
            y = y0 + amp * math.sin(2 * math.pi * k * x / self.w + phase)
            pts.append(f"{x:.2f},{y:.2f}")
        d = f"M0,{self.h + 1} L" + " L".join(pts) + f" L{self.w},{self.h + 1} z"
        self.g.add(self.fc.path(d=d, stroke='none', fill=c))
    self.put_emblem(qoef=1.2, fn=self.fsc.default_multiemblem)


# Dijagonalne pruge preko celog polja (npr. Tanzanija, ali višestruke)
def diagonal_stripes(self):
    self.flag.set_alternating_colors_chance(factor=3)
    n = randint(3, 9)
    angle = choice([-1, 1]) * math.degrees(math.atan2(self.h, self.w)) * uniform(0.8, 1.2)
    diag = math.hypot(self.w, self.h) * 1.2
    band = diag / n
    t = f"rotate({angle:.2f}, {self.w / 2}, {self.h / 2})"
    for i in range(n):
        c = self.choose_different_color()
        y = self.h / 2 - diag / 2 + i * band
        self.g.add(self.fc.rect((self.w / 2 - diag / 2, y), (diag, band + 0.5),
                                stroke='none', fill=c, transform=t))
    self.fsc.default_canton_small_variations()
    self.flag.symbol_chance *= 0.8


# Četvorno polje: četiri kvadranta (npr. Panama), opciono sa krstom između
def quarterly(self):
    four = random() < self.complexity
    c1 = self.choose_different_color()
    c2 = self.choose_different_color()
    if four:
        cs = [c1, c2, self.choose_different_color(), self.choose_different_color()]
    else:
        cs = [c1, c2, c2, c1]
    quads = [(0, 0), (0.5, 0), (0, 0.5), (0.5, 0.5)]
    for (qx, qy), c in zip(quads, cs):
        self.g.add(self.fc.rect((qx * self.w, qy * self.h), (self.w / 2, self.h / 2),
                                stroke='none', fill=c))
    if random() < self.complex_factor:
        c3 = self.choose_different_color()
        wid = self.h * uniform(0.04, 0.1)
        self.g.add(self.fc.line((self.w / 2, 0), (self.w / 2, self.h), stroke=c3, stroke_width=wid))
        self.g.add(self.fc.line((0, self.h / 2), (self.w, self.h / 2), stroke=c3, stroke_width=wid))
    self.put_emblem(qoef=1.2, multichance=0.4,
                    fn=lambda: self.fsc.quadriemblem(void=0.1, diag1=0.4, diag2=0.6),
                    single_symbol_fn=self.fsc.center)


# Ugnežđeni pravougaonici (koncentrični okviri)
def nested_rectangles(self):
    self.flag.set_alternating_colors_chance(factor=2)
    n = randint(2, 4)
    step = self.h * uniform(0.08, 0.14)
    for i in range(n + 1):
        c = self.choose_different_color()
        m = i * step
        self.g.add(self.fc.rect((m, m), (self.w - 2 * m, self.h - 2 * m), stroke='none', fill=c))
    inner = (self.h - 2 * n * step) / self.h
    self.fsc.center(scale_factor=max(0.2, inner * uniform(0.6, 0.85)))
    self.flag.symbol_chance *= 1.5


# Klin (heraldički "pile"): trougao sa gornje, donje ili leteće ivice
def pile(self):
    if self.layer2['name'] == 'none':
        self.unicolor()
    c = self.choose_different_color()
    side = choice(['top', 'top', 'bottom', 'fly'])
    tip = uniform(0.6, 1.0)
    half = uniform(0.25, 0.42)
    if side == 'top':
        d = f"M{self.w * (0.5 - half)},0 L{self.w * (0.5 + half)},0 L{self.w / 2},{self.h * tip} z"
        self.fsc.center_up(scale_factor=uniform(0.25, 0.35), height_fraction=0.3)
    elif side == 'bottom':
        d = f"M{self.w * (0.5 - half)},{self.h} L{self.w * (0.5 + half)},{self.h} " \
            f"L{self.w / 2},{self.h * (1 - tip)} z"
        self.fsc.center_down(scale_factor=uniform(0.25, 0.35), height_fraction=0.7)
    else:
        d = f"M{self.w},0 L{self.w},{self.h} L{self.w * (1 - tip * 0.7)},{self.h / 2} z"
        self.fsc.center_left(scale_factor=uniform(0.3, 0.45), width_fraction=0.3)
    self.g.add(self.fc.path(d=d, stroke='none', fill=c))
    self.flag.symbol_chance *= 1.2


# Leptir-mašna: dva trougla od koplja i od letećeg kraja ka centru
def bowtie(self):
    if self.layer2['name'] == 'none':
        self.unicolor()
    c = self.choose_different_color()
    c2 = c if random() < 0.6 else self.choose_different_color()
    reach = uniform(0.42, 0.5)
    self.g.add(self.fc.path(d=f"M0,0 L{self.w * reach},{self.h / 2} L0,{self.h} z", stroke='none', fill=c))
    self.g.add(self.fc.path(d=f"M{self.w},0 L{self.w * (1 - reach)},{self.h / 2} L{self.w},{self.h} z",
                            stroke='none', fill=c2))
    self.fsc.center(scale_factor=uniform(0.35, 0.55))
    self.flag.symbol_chance *= 1.3


# --- druga tura lejauta ---

# Trobojka sa tankim razdvajajućim prugama (npr. Gambija)
def fimbriated_tricolor(self):
    c1, c2, c3 = (self.choose_different_color() for _ in range(3))
    cf = self.choose_different_color()
    fw = self.h * uniform(0.03, 0.06)
    band = (self.h - 2 * fw) / 3
    y = 0
    for i, c in enumerate([c1, c2, c3]):
        self.g.add(self.fc.rect((0, y), (self.w, band + 0.5), stroke='none', fill=c))
        y += band
        if i < 2:
            self.g.add(self.fc.rect((0, y), (self.w, fw + 0.5), stroke='none', fill=cf))
            y += fw
    self.put_emblem(qoef=1.2, fn=self.fsc.default_multiemblem)


# Nejednaka trobojka 1:2:1 (npr. Španija), simbol bliže koplju
def spanish_fess(self):
    c1 = self.choose_different_color()
    c2 = self.choose_different_color()
    self.g.add(self.fc.rect((0, 0), (self.w, self.h), stroke='none', fill=c1))
    self.g.add(self.fc.rect((0, self.h / 4), (self.w, self.h / 2), stroke='none', fill=c2))
    if random() < 0.6:
        self.fsc.center_left(scale_factor=uniform(0.35, 0.45), width_fraction=uniform(0.3, 0.36))
    else:
        self.fsc.center(scale_factor=uniform(0.35, 0.45))
    self.flag.symbol_chance *= 1.4


# Veliki disk na polju (npr. Japan, Bangladeš, Laos)
def disc(self):
    if self.layer2['name'] == 'none':
        self.unicolor()
    c = self.choose_different_color()
    cx = self.w * (0.45 if random() < 0.4 else 0.5)
    r = self.h * uniform(0.25, 0.36)
    self.g.add(self.fc.circle(center=(cx, self.h / 2), r=r, fill=c, stroke='none'))
    self.fsc.center_left(scale_factor=r / self.h * uniform(1.0, 1.4), width_fraction=cx / self.w)
    self.flag.symbol_chance *= 0.7


# Polje podeljeno dijagonalama na četiri trougla (npr. osnova Jamajke)
def per_saltire(self):
    c1 = self.choose_different_color()
    c2 = self.choose_different_color()
    w, h = self.w, self.h
    cx, cy = w / 2, h / 2
    self.g.add(self.fc.path(d=f"M0,0 L{w},0 L{cx},{cy} z M0,{h} L{w},{h} L{cx},{cy} z", stroke='none', fill=c1))
    self.g.add(self.fc.path(d=f"M0,0 L0,{h} L{cx},{cy} z M{w},0 L{w},{h} L{cx},{cy} z", stroke='none', fill=c2))
    self.put_emblem(qoef=1.3, multichance=0.15, fn=self.fsc.vertical_multiemblem, single_symbol_fn=self.fsc.center)


# Polje podeljeno cik-cak linijom (heraldički "dancetty")
def zigzag_division(self):
    c1 = self.choose_different_color()
    c2 = self.choose_different_color()
    self.g.add(self.fc.rect((0, 0), (self.w, self.h), stroke='none', fill=c1))
    n = randint(3, 9)
    amp = self.h * uniform(0.06, 0.14)
    y0 = self.h * uniform(0.45, 0.6)
    d = f"M0,{self.h} L0,{y0} "
    for i in range(n):
        x1 = (i + 0.5) * self.w / n
        x2 = (i + 1) * self.w / n
        d += f"L{x1},{y0 - amp} L{x2},{y0} "
    d += f"L{self.w},{self.h} z"
    self.g.add(self.fc.path(d=d, stroke='none', fill=c2))
    self.fsc.center_up(scale_factor=uniform(0.3, 0.4), height_fraction=(y0 - amp) / self.h / 2)
    self.flag.symbol_chance *= 1.2


# Više ugnežđenih trouglova od koplja
def nested_chevrons(self):
    if self.layer2['name'] == 'none':
        self.unicolor()
    n = randint(2, 4)
    base_w = self.h * uniform(0.7, 1.0)
    for i in range(n):
        c = self.choose_different_color()
        k = 1 - i / (n + 0.5)
        cw = base_w * k
        m = self.h * (1 - k) / 2
        self.g.add(self.fc.path(d=f"M0,{m} L{cw},{self.h / 2} L0,{self.h - m} z", stroke='none', fill=c))
    self.fsc.center_left(scale_factor=uniform(0.2, 0.3), width_fraction=base_w * 0.3 / self.w)
    self.flag.symbol_chance *= 1.1


# Tačke u mreži (pop, digitalno)
def polka_dots(self):
    c1 = self.choose_different_color()
    c2 = self.choose_different_color()
    self.g.add(self.fc.rect((0, 0), (self.w, self.h), stroke='none', fill=c1))
    nx = randint(5, 11)
    step = self.w / nx
    r = step * uniform(0.18, 0.35)
    ny = int(self.h / step) + 2
    for j in range(ny):
        off = step / 2 if j % 2 else 0
        for i in range(nx + 1):
            self.g.add(self.fc.circle(center=(i * step + off, j * step), r=r, fill=c2, stroke='none'))
    self.fsc.center(scale_factor=uniform(0.4, 0.6))
    self.flag.symbol_chance *= 0.9


# Duga: koncentrični lukovi iz donjeg središta
def rainbow_arc(self):
    self.flag.set_alternating_colors_chance(factor=0.5)
    c0 = self.choose_different_color()
    self.g.add(self.fc.rect((0, 0), (self.w, self.h), stroke='none', fill=c0))
    n = randint(3, 7)
    r_max = self.h * uniform(0.8, 1.0)
    bw = r_max * uniform(0.5, 0.7) / n
    for i in range(n):
        c = self.choose_different_color()
        r = r_max - i * bw
        self.g.add(self.fc.circle(center=(self.w / 2, self.h), r=r, fill=c, stroke='none'))
    self.g.add(self.fc.circle(center=(self.w / 2, self.h), r=r_max - n * bw, fill=c0, stroke='none'))
    self.fsc.default_canton_small_variations()
    self.flag.symbol_chance *= 0.6


# Vertikalna traka uz koplje + horizontalna trobojka (npr. UAE)
def hoist_band_tricolor(self):
    for i in range(3):
        c = self.choose_different_color()
        self.g.add(self.fc.rect((0, i * self.h / 3), (self.w, self.h / 3 + 0.5), stroke='none', fill=c))
    c = self.choose_different_color()
    bw = self.w * uniform(0.2, 0.3)
    self.g.add(self.fc.rect((0, 0), (bw, self.h), stroke='none', fill=c))
    if random() < 0.5:
        self.fsc.center_left(scale_factor=uniform(0.2, 0.28), width_fraction=bw / 2 / self.w)
    else:
        self.fsc.center_right(scale_factor=uniform(0.25, 0.3), width_fraction=(bw + (self.w - bw) / 2) / self.w)
    self.flag.symbol_chance *= 1.1


# Trougao u gornjem uglu do dijagonale, opciono sa prugom (npr. Kongo / Tanzanija varijanta)
def corner_triangle(self):
    if self.layer2['name'] == 'none':
        self.unicolor()
    c = self.choose_different_color()
    reach = uniform(0.55, 1.0)
    self.g.add(self.fc.path(d=f"M0,0 L{self.w * reach},0 L0,{self.h * reach} z", stroke='none', fill=c))
    if random() < self.complex_factor:
        c2 = self.choose_different_color()
        sw = self.h * uniform(0.06, 0.12)
        self.g.add(self.fc.line((self.w * reach, 0), (0, self.h * reach), stroke=c2, stroke_width=sw))
    self.fsc.canton_small(scale_factor=uniform(0.25, 0.35), dim=(0.28 * reach, 0.28 * reach))
    self.flag.symbol_chance *= 1.3


# Koncentrični krugovi preko celog polja (meta, talas)
def concentric_circles(self):
    self.flag.set_alternating_colors_chance(factor=4)
    n = randint(4, 9)
    r_max = math.hypot(self.w, self.h) / 2
    step = r_max / n
    for i in range(n):
        c = self.choose_different_color()
        self.g.add(self.fc.circle(center=(self.w / 2, self.h / 2), r=r_max - i * step, fill=c, stroke='none'))
    self.fsc.center(scale_factor=uniform(0.3, 0.5))
    self.flag.symbol_chance *= 0.6


# Sunce koje izlazi iz donje ivice, sa zracima (npr. Kiribati, Malavi)
def rising_disc(self):
    if self.layer2['name'] == 'none':
        self.unicolor()
    c = self.choose_different_color()
    cy = self.h * uniform(0.55, 0.8)
    r = self.h * uniform(0.18, 0.28)
    n = randrange(9, 22, 2)
    rays = ""
    for i in range(n):
        a = math.pi + math.pi * (i + 0.5) / n
        a1, a2 = a - math.pi / n * 0.35, a + math.pi / n * 0.35
        R1, R2 = r * 1.15, r * uniform(1.7, 2.1)
        rays += (f"M{self.w / 2 + R1 * math.cos(a1)},{cy + R1 * math.sin(a1)} L{self.w / 2 + R2 * math.cos(a)},{cy + R2 * math.sin(a)} "
                 f"L{self.w / 2 + R1 * math.cos(a2)},{cy + R1 * math.sin(a2)} z ")
    self.g.add(self.fc.path(d=rays, stroke='none', fill=c))
    self.g.add(self.fc.path(d=f"M{self.w / 2 - r},{cy} A{r},{r} 0 0 1 {self.w / 2 + r},{cy} z", stroke='none', fill=c))
    if random() < 0.6:
        c2 = self.choose_different_color()
        sh = self.h - cy
        for k in range(3):
            self.g.add(self.fc.rect((0, cy + k * sh / 3), (self.w, sh / 6), stroke='none', fill=c2))
    self.fsc.canton_small(scale_factor=uniform(0.2, 0.3))
    self.flag.symbol_chance *= 0.4


# ________________________________________________________
# NOVI PROCEDURALNI SIMBOLI  (metode klase FlagSymbol)

# Polumesec, nagnut pod slučajnim uglom
def crescent(self, d):
    c = self.choose_different_color()
    cx, cy = d['pos']
    r = d['size'] * 0.45
    r2 = r * uniform(0.75, 0.9)
    dx = r * uniform(0.3, 0.5)
    # Presek spoljnog kruga (centar 0,0) i unutrašnjeg (centar dx,0)
    x = (r * r - r2 * r2 + dx * dx) / (2 * dx)
    y = math.sqrt(max(r * r - x * x, 0))
    path_d = (f"M{cx + x},{cy - y} "
              f"A{r},{r} 0 1 0 {cx + x},{cy + y} "
              f"A{r2},{r2} 0 1 1 {cx + x},{cy - y} z")
    angle = uniform(-50, 50) + choice([0, 0, 180])
    return self.fc.path(d=path_d, fill=c, stroke='none',
                        transform=f"rotate({angle:.1f}, {cx}, {cy})")


# Pravilan mnogougao (trougao do osmougla)
def polygon(self, d):
    c = self.choose_different_color()
    n = randint(3, 8)
    cx, cy = d['pos']
    r = d['size'] * 0.48
    rot = -math.pi / 2 if random() < 0.7 else uniform(0, 2 * math.pi)
    pts = [(cx + r * math.cos(rot + 2 * math.pi * i / n), cy + r * math.sin(rot + 2 * math.pi * i / n))
           for i in range(n)]
    return self.fc.polygon(pts, fill=c, stroke='none')


# Rozeta: latice oko središta (cvet, sunce, ornament)
def rosette(self, d):
    c = self.choose_different_color()
    c2 = self.choose_different_color()
    n = randint(5, 12)
    cx, cy = d['pos']
    r = d['size'] * 0.5
    petal_rx, petal_ry = r * 0.5, r * uniform(0.12, 0.25)
    g = self.fc.g()
    for i in range(n):
        a = 360 * i / n
        g.add(self.fc.ellipse(center=(cx + petal_rx, cy), r=(petal_rx, petal_ry), fill=c,
                              transform=f"rotate({a:.1f}, {cx}, {cy})"))
    g.add(self.fc.circle(center=(cx, cy), r=r * uniform(0.18, 0.3), fill=c2))
    return g


# Koncentrični prstenovi (meta)
def concentric_rings(self, d):
    c1 = self.choose_different_color()
    c2 = self.choose_different_color()
    n = randint(2, 4)
    cx, cy = d['pos']
    r = d['size'] * 0.48
    g = self.fc.g()
    for i in range(2 * n):
        g.add(self.fc.circle(center=(cx, cy), r=r * (1 - i / (2 * n)), fill=c1 if i % 2 == 0 else c2))
    return g


NEW_LAYOUTS = [serrated_hoist, wavy_stripes, diagonal_stripes, quarterly,
               nested_rectangles, pile, bowtie,
               fimbriated_tricolor, spanish_fess, disc, per_saltire, zigzag_division, nested_chevrons,
               polka_dots, rainbow_arc, hoist_band_tricolor, corner_triangle, concentric_circles, rising_disc]
NEW_SYMBOLS = [crescent, polygon, rosette, concentric_rings]

for fn in NEW_LAYOUTS:
    setattr(FlagLayout, fn.__name__, fn)
for fn in NEW_SYMBOLS:
    setattr(FlagSymbol, fn.__name__, fn)


# JSON unosi koji bi išli u flag-rules.json i flag-symbols.json
NEW_LAYOUT_RULES = [
    {"weight": 2, "name": "serrated_hoist"},
    {"weight": 2, "name": "wavy_stripes", "layer2": ["chevron", "canton", "hoist_stripe"]},
    {"weight": 2, "name": "diagonal_stripes", "layer2": ["canton", "border"]},
    {"weight": 2, "name": "quarterly", "layer2": ["border", "diamond"]},
    {"weight": 1.5, "name": "nested_rectangles"},
    {"weight": 2, "name": "pile"},
    {"weight": 1.5, "name": "bowtie"},
    {"weight": 2, "name": "fimbriated_tricolor", "layer2": ["chevron", "hoist_stripe", "nested_chevrons"]},
    {"weight": 2, "name": "spanish_fess"},
    {"weight": 2, "name": "disc"},
    {"weight": 1.5, "name": "per_saltire"},
    {"weight": 1.5, "name": "zigzag_division"},
    {"weight": 1.5, "name": "nested_chevrons"},
    {"weight": 1, "name": "polka_dots"},
    {"weight": 1, "name": "rainbow_arc"},
    {"weight": 1.5, "name": "hoist_band_tricolor"},
    {"weight": 1.5, "name": "corner_triangle"},
    {"weight": 1, "name": "concentric_circles"},
    {"weight": 1, "name": "rising_disc"},
]
NEW_UNICOLOR_LAYER2 = ["serrated_hoist", "pile", "bowtie", "disc", "nested_chevrons", "corner_triangle", "rising_disc"]
# Novi drugi slojevi za postojeće lejaute
NEW_LAYER2_FOR_EXISTING = {
    "bicolor_horizontal": ["disc", "nested_chevrons"],
    "tricolor_horizontal": ["nested_chevrons", "disc"],
    "stripes_horizontal": ["nested_chevrons"],
    "bicolor_vertical": ["disc"],
}

NEW_SYMBOL_RULES = [
    {"name": "crescent", "weight": 1.5, "tags": ["islam", "oriental", "middle_east", "moon", "space"]},
    {"name": "polygon", "weight": 1.5, "tags": ["geometric", "pattern", "abstract"]},
    {"name": "rosette", "weight": 1.5, "tags": ["sun", "plant", "eco", "ornament", "pattern"]},
    {"name": "concentric_rings", "weight": 1, "tags": ["geometric", "pattern", "world", "target"]},
]
