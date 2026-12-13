# 21:33 — izmišljene primer-priče iz prototipa
#
#   python -m atlas2133.primer            na svom računaru: sve primer-priče
#                                         (12 objavljenih, 4 na čekanju, 2 odbijene)
#   python -m atlas2133.primer --sajt     na serveru: samo 12 objavljenih, a ispod
#                                         svake piše da je primer („Jelena M. · primer“)
#   python -m atlas2133.primer --obrisi   briše sve primer-priče (i na računaru i na serveru);
#                                         prave priče ostaju

import os
import sys
import json

from . import podesavanja as P
from . import skladiste as S

OZNAKA = " · primer"
BELESKA = "Izmišljena primer-priča (nije pisao stvaran čovek). Ukloni je sa: python -m atlas2133.primer --obrisi"


def ucitaj():
    with open(os.path.join(P.POCETNO, "primer.json"), encoding="utf-8") as f:
        return json.load(f)


def dodaj(samo_sajt):
    primer = ucitaj()
    grupe = [("odobreno", "objavljeno")] if samo_sajt else \
        [("odobreno", "objavljeno"), ("na_cekanju", "cekanje"), ("odbijeno", "odbijeno")]
    with S.zakljucano():
        price = S.sve_price()
        if price and not samo_sajt:
            print("U " + P.PODACI + " već ima priča. Ništa nije dodato.")
            return
        ids = set(p["id"] for p in price)
        n, preskoceno = 0, []
        for grupa, status in grupe:
            for i, p in enumerate(primer.get(grupa, [])):
                if p["id"] in ids or S.drzi_zvuk(p["zvuk"], price):
                    preskoceno.append(p["zvuk"])          # taj zvuk već ima pravu priču
                    continue
                p = dict(p, status=status, primer=True, beleska=BELESKA)
                if samo_sajt:
                    p["pise"] = p["pise"] + OZNAKA
                p.setdefault("primljeno", "2026-11-%02dT1%d:00:00Z" % (1 + i, i % 10))
                if status == "objavljeno":
                    p.setdefault("objavljeno", "2026-11-%02dT18:00:00Z" % (2 + i))
                S.sacuvaj_pricu(p)
                n += 1
        if not samo_sajt:
            S.pisi("brojac.json", {"poslednji": 16})
    print("Upisano %d primer-priča u %s" % (n, P.PODACI))
    if preskoceno:
        print("Preskočeno (zvuk već ima priču): " + ", ".join(preskoceno))


def obrisi():
    with S.zakljucano():
        primeri = [p for p in S.sve_price() if p.get("primer")]
        for p in primeri:
            S.obrisi_pricu(p)
    print("Obrisano %d primer-priča. Prave priče su ostale." % len(primeri))


def main():
    if "--obrisi" in sys.argv:
        obrisi()
    else:
        dodaj("--sajt" in sys.argv)


if __name__ == "__main__":
    main()
