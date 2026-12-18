import math
import json
from copy import deepcopy


class InputDataUtil:
    """Pretvara vrednosti klizača u izmenjena pravila (flag-rules.json).

    Druga verzija. Stari ključevi u input-ponders.json rade isto kao ranije
    (layout, colors, particular_colors, symbols, direct_rules), a dodati su:

      layout_tags           ponder za sve lejaute sa datim tagom
      sequences, moods      težine nizova boja i raspoloženja boja
      heraldry_styles, heraldry_tinctures, heraldry_divisions, heraldry_ordinaries
                            težine delova grba (rules['heraldry'][...])
      heraldry_charges      tagovi heraldičkih figura (kao "symbols")
      direct_targets        ciljna vrednost pravila kad je klizač na maksimumu;
                            klizač na pola daje pola puta od podrazumevane vrednosti
      hue                   {"deg": ton, "strength": jačina}: boje vuče ka tonu

    Ako u rules nema nekog odeljka (npr. stari flag-rules.json bez 'heraldry'),
    taj deo se preskače, pa klasa radi i sa starim i sa novim fajlovima.
    """

    LIST_KEYS = {
        # ključ u ponderima: putanja do liste u rules
        'layout': ('layout',),
        'colors': ('colors',),
        'symbols': ('symbols',),
        'sequences': ('sequences',),
        'moods': ('moods',),
        'heraldry_styles': ('heraldry', 'styles'),
        'heraldry_tinctures': ('heraldry', 'tinctures'),
        'heraldry_divisions': ('heraldry', 'divisions'),
        'heraldry_ordinaries': ('heraldry', 'ordinaries'),
        'heraldry_charges': ('heraldry', 'charges'),
    }

    def __init__(self, default_rules, input_ponders, raw_input,
                 domain=(-1, 1), range=(-3, 5)):

        self.raw_input = [d for d in deepcopy(raw_input) if d['value'] != 0]
        self.rules = default_rules
        self.input_ponders = input_ponders
        self.domain = domain
        self.range = range
        self.particular_colors = self.list_particular_colors()
        self.defaults = dict(self.rules.get('direct_rules', {}))

        self.data = {}
        self.focus_strength = {}   # spisak → najjača vrednost klizača koji ga pominje
        self.focus_override = {}   # spisak → jači fokus koji traži neki aktivan klizač
        self.targets = {}      # pravilo → [zbir pomeraja, zbir |v|]
        self.hue_vec = [0.0, 0.0]

        self.process_raw_input()

    # ---------- pomoćno (isto kao u prvoj verziji) ----------
    @staticmethod
    def map_range(n, domain, range):
        return ((n - domain[0]) / (domain[1] - domain[0])) * (range[1] - range[0]) + range[0]

    def exponential_map(self, value, ponder, domain=None, range=None):
        if domain is None:
            domain = self.domain
        if range is None:
            range = self.range
        half_range = (range[1] - range[0]) / 2
        zero = range[1] - half_range
        pondered_range = (zero - ponder * half_range, zero + ponder * half_range)
        value = InputDataUtil.map_range(value, domain, pondered_range)
        return math.exp(value) / math.e

    def list_particular_colors(self):
        out = []
        for primary in self.rules['colors']:
            for color in primary['variations']:
                out.append(color)
        return out

    def check_value(self, value, ponder):
        if ponder < 0:
            inverse = (self.domain[1], self.domain[0])
            return InputDataUtil.map_range(value, self.domain, inverse)
        return value

    def adjust_to_half_range(self, value, type):
        if type == 'bipolar':
            return InputDataUtil.map_range(value, self.domain, (0, self.domain[1]))
        return value

    def rule_list(self, key):
        node = self.rules
        for k in self.LIST_KEYS[key]:
            if not isinstance(node, dict) or k not in node:
                return None
            node = node[k]
        return node

    # tagovi → imena (kao tags2symbols; uzima se ponder najveće apsolutne vrednosti)
    @staticmethod
    def tags2names(tags, items):
        out = {}
        for t, v in tags.items():
            for it in items:
                if t in it.get('tags', []):
                    n = it['name']
                    if n not in out or abs(v) > abs(out[n]):
                        out[n] = v
        return out

    def tags2symbols(self, tags):
        return self.tags2names(tags, self.rules['symbols'])

    # ---------- skupljanje pondera ----------
    def add(self, pk, name, value, ponder, typ):
        v = self.check_value(value, ponder)
        p = abs(ponder)
        k = (pk, name)
        if k not in self.data:
            self.data[k] = {'value': v, 'ponder_total': p, 'ponder_count': 1, 'type': typ}
        else:
            d = self.data[k]
            self.data[k] = {'value': (d['value'] * d['ponder_total'] + v * p) / (d['ponder_total'] + p),
                            'ponder_total': d['ponder_total'] + p, 'ponder_count': d['ponder_count'] + 1, 'type': typ}

    def process_raw_input(self):
        for r in self.raw_input:
            if r['key'] not in self.input_ponders:
                continue
            ponders = deepcopy(self.input_ponders[r['key']])   # ne menjamo učitani JSON
            val, typ = r['value'], r['type']

            # tagovi → imena
            if 'symbols' in ponders:
                ponders['symbols'] = self.tags2symbols(ponders['symbols'])
            if 'layout_tags' in ponders:
                by_tag = self.tags2names(ponders.pop('layout_tags'), self.rules['layout'])
                by_tag.update(ponders.get('layout', {}))         # lejaut naveden po imenu ima prednost
                ponders['layout'] = by_tag
            if 'heraldry_charges' in ponders:
                ch = self.rule_list('heraldry_charges') or []
                ponders['heraldry_charges'] = self.tags2names(ponders['heraldry_charges'], ch)

            # ciljne vrednosti pravila
            for rule, target in ponders.pop('direct_targets', {}).items():
                base = self.defaults.get(rule, 0.5)
                s = self.targets.setdefault(rule, [0.0, 0.0])
                s[0] += val * (target - base)
                s[1] += abs(val)

            # klizač može da traži jači fokus (npr. nacija: zastava treba da liči na nacionalnu)
            for fk, fv in ponders.pop('focus', {}).items():
                if val:
                    self.focus_override[fk] = max(self.focus_override.get(fk, 0), fv)

            # ton
            hue = ponders.pop('hue', None)
            if hue:
                a = math.radians(hue['deg'])
                self.hue_vec[0] += val * hue['strength'] * math.cos(a)
                self.hue_vec[1] += val * hue['strength'] * math.sin(a)

            for pk in [k for k in ponders.keys() if k != 'meta_data']:
                if pk in self.LIST_KEYS and ponders[pk]:
                    self.focus_strength[pk] = max(self.focus_strength.get(pk, 0), abs(val))
                for name, ponder in ponders[pk].items():
                    self.add(pk, name, val, ponder, typ)

    # ---------- primena ----------
    def update_rules(self):
        for (key, name), d in self.data.items():
            v = d['value']
            p = d['ponder_total'] / d['ponder_count']
            if key == 'direct_rules':
                self.rules['direct_rules'][name] = self.adjust_to_half_range(v, d['type']) * p
            elif key == 'particular_colors':
                rule = next((r for r in self.particular_colors if r['name'] == name), None)
                if rule:
                    rule['weight'] *= self.exponential_map(v, p)
            elif key in self.LIST_KEYS:
                lst = self.rule_list(key)
                if lst is None:
                    continue
                rule = next((r for r in lst if r['name'] == name), None)
                if rule:
                    rule['weight'] *= self.exponential_map(v, p)

        # fokus: stavke koje nijedan aktivan klizač ne pominje gube na težini
        focus = self.rules.get('focus', {})
        touched = {}
        for (key, name) in self.data:
            touched.setdefault(key, set()).add(name)
        for key, m in self.focus_strength.items():
            f = max(focus.get(key, 0), self.focus_override.get(key, 0))
            lst = self.rule_list(key) if key in self.LIST_KEYS else None
            if not f or lst is None:
                continue
            k = 1 - f * m
            for r in lst:
                if r['name'] not in touched.get(key, ()):
                    r['weight'] *= k

        dr = self.rules.setdefault('direct_rules', {})
        for rule, (shift, total) in self.targets.items():
            base = dr.get(rule, self.defaults.get(rule, 0.5))
            dr[rule] = min(1.0, max(0.0, base + shift / max(1.0, total)))

        hx, hy = self.hue_vec
        if hx or hy:
            dr['hue'] = (math.degrees(math.atan2(hy, hx)) + 360) % 360
            dr['hue_strength'] = min(1.0, math.hypot(hx, hy))
        return self.rules


if __name__ == '__main__':
    rules = json.load(open('conf/flag-rules.json'))
    rules['symbols'] = json.load(open('conf/flag-symbols.json'))['symbols']
    ponders = json.load(open('conf/input-ponders.json', encoding='utf8'))
    dummy = [{'key': 'melancholic', 'value': 1, 'type': 'unipolar'}, {'key': 'serbian', 'value': 0.6, 'type': 'unipolar'}]
    out = InputDataUtil(default_rules=rules, input_ponders=ponders, raw_input=dummy).update_rules()
    print({k: round(v, 3) if isinstance(v, float) else v for k, v in out['direct_rules'].items()})
