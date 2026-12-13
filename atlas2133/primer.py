# 21:33 — primer-priče, SAMO ZA PROBU NA SVOM RAČUNARU
#
#   python -m atlas2133.primer
#
# U 2133-podaci upisuje izmišljene priče iz prototipa (12 objavljenih,
# 4 na čekanju, 2 odbijene), da se sajt i admin vide popunjeni.
# Na serveru ovo NE pokretati: tamo atlas kreće prazan.
# Brisanje primera: obriši foldere na-cekanju, odobreno i odbijeno u 2133-podaci.

import os
import json

from . import podesavanja as P
from . import skladiste as S


def main():
    with open(os.path.join(P.POCETNO, "primer.json"), encoding="utf-8") as f:
        primer = json.load(f)
    statusi = {"odobreno": "objavljeno", "na_cekanju": "cekanje", "odbijeno": "odbijeno"}
    with S.zakljucano():
        if S.sve_price():
            print("U " + P.PODACI + " već ima priča. Ništa nije dodato.")
            return
        n = 0
        for grupa, status in statusi.items():
            for i, p in enumerate(primer.get(grupa, [])):
                p = dict(p, status=status)
                p.setdefault("primljeno", "2026-11-%02dT1%d:00:00Z" % (1 + i, i % 10))
                if status == "objavljeno":
                    p.setdefault("objavljeno", "2026-11-%02dT18:00:00Z" % (2 + i))
                S.sacuvaj_pricu(p)
                n += 1
        S.pisi("brojac.json", {"poslednji": 16})
    print("Upisano %d primer-priča u %s" % (n, P.PODACI))


if __name__ == "__main__":
    main()
