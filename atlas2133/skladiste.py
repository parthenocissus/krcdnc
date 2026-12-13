# 21:33 — čuvanje priča u JSON fajlovima
#
#   2133-podaci/
#     na-cekanju/n17.json      priče koje čekaju urednika
#     odobreno/truba.json      objavljene priče (ime fajla = adresa priče)
#     odbijeno/n12.json        odbijene priče (mogu da se vrate)
#     leksikon.json            svi zvuci
#     rezerve.json             rezervisani naslovi
#     zastita.json             brojači za zaštitu od spama (bez IP adresa, samo heš)
#     podesavanja.json         heš lozinke i tajni ključ (pravi ga atlas2133.lozinka)
#
# Gunicorn ima više procesa, pa se svaka izmena radi pod bravom (zakljucano()),
# a fajl se piše preko privremenog fajla, da se nikad ne pročita napola upisan.

import os
import re
import io
import json
import time
import shutil
import zipfile
import threading
import contextlib
from datetime import datetime

from . import podesavanja as P

try:
    import fcntl          # Linux (server)
except ImportError:       # Windows (lokalno): dovoljna je brava unutar procesa
    fcntl = None

_brava_procesa = threading.RLock()


@contextlib.contextmanager
def zakljucano():
    with _brava_procesa:
        pripremi_folder()
        if fcntl is None:
            yield
            return
        with open(P.putanja(".brava"), "a") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(f, fcntl.LOCK_UN)


def pripremi_folder():
    for ime in list(P.FOLDERI.values()):
        d = P.putanja(ime)
        if not os.path.isdir(d):
            os.makedirs(d)
    if not os.path.exists(P.putanja("leksikon.json")):
        shutil.copy(os.path.join(P.POCETNO, "leksikon.json"), P.putanja("leksikon.json"))


# ---------------------------------------------------------------- JSON

def citaj(ime, podrazumevano=None):
    try:
        with open(P.putanja(ime), encoding="utf-8") as f:
            return json.load(f)
    except (IOError, OSError, ValueError):
        return podrazumevano


def pisi(ime, podaci):
    cilj = P.putanja(ime)
    privremeni = cilj + ".tmp"
    with open(privremeni, "w", encoding="utf-8") as f:
        json.dump(podaci, f, ensure_ascii=False, indent=1)
        f.flush()
        os.fsync(f.fileno())
    os.replace(privremeni, cilj)


def sada_iso():
    return datetime.utcnow().replace(microsecond=0).isoformat() + "Z"


def sada_ms():
    return int(time.time() * 1000)


# ---------------------------------------------------------------- priče

def sve_price():
    """Sve priče, svaka sa poljem status (iz foldera u kome stoji)."""
    pripremi_folder()
    out = []
    for status, folder in P.FOLDERI.items():
        d = P.putanja(folder)
        for ime in sorted(os.listdir(d)):
            if not ime.endswith(".json"):
                continue
            p = citaj(os.path.join(folder, ime))
            if isinstance(p, dict):
                p["status"] = status
                p["id"] = ime[:-5]
                out.append(p)
    return out


def po_statusu(status, price=None):
    return [p for p in (price if price is not None else sve_price()) if p["status"] == status]


def nadji(id_, price=None):
    for p in (price if price is not None else sve_price()):
        if p["id"] == id_:
            return p
    return None


def sacuvaj_pricu(p):
    """Upisuje priču u folder njenog statusa i briše je iz ostalih foldera."""
    pripremi_folder()
    id_ = p["id"]
    if not re.match(r"^[a-z0-9-]+$", id_):
        raise ValueError("loš id priče: %r" % id_)
    podaci = dict(p)
    podaci.pop("status", None)
    for status, folder in P.FOLDERI.items():
        f = os.path.join(folder, id_ + ".json")
        if status == p["status"]:
            pisi(f, podaci)
        elif os.path.exists(P.putanja(f)):
            os.remove(P.putanja(f))


def obrisi_pricu(p):
    for folder in P.FOLDERI.values():
        f = P.putanja(folder, p["id"] + ".json")
        if os.path.exists(f):
            os.remove(f)


def premesti(p, novi_id):
    """Menja id priče (pri objavljivanju: n17 → truba); stari fajl nestaje."""
    obrisi_pricu(p)
    p["id"] = novi_id
    sacuvaj_pricu(p)


def novi_id(price):
    najveci = 0
    for p in price:
        m = re.match(r"^n(\d+)$", p["id"])
        if m:
            najveci = max(najveci, int(m.group(1)))
    brojac = citaj("brojac.json", {}) or {}
    n = max(najveci, brojac.get("poslednji", 0)) + 1
    pisi("brojac.json", {"poslednji": n})
    return "n%d" % n


def sledeci_broj(price):
    return max([p.get("broj") or 0 for p in po_statusu("objavljeno", price)] + [0]) + 1


def drzi_zvuk(zvuk, price, osim_id=None):
    """Priča koja drži zvuk: objavljena ili na čekanju (odbijena ga oslobađa)."""
    for p in price:
        if p.get("zvuk") == zvuk and p["status"] != "odbijeno" and p["id"] != osim_id:
            return p
    return None


# ---------------------------------------------------------------- leksikon i rezervacije

def leksikon():
    pripremi_folder()
    return citaj("leksikon.json", []) or []


def rezerve():
    """Važeće rezervacije (istekle se ne vraćaju)."""
    sada = sada_ms()
    return [r for r in (citaj("rezerve.json", []) or []) if r.get("do", 0) > sada]


def sacuvaj_rezerve(lista):
    pisi("rezerve.json", lista)


def rezervacija(zvuk, lista=None):
    for r in (lista if lista is not None else rezerve()):
        if r["zvuk"] == zvuk:
            return r
    return None


# ---------------------------------------------------------------- rezervna kopija

IZOSTAVI_IZ_KOPIJE = {"podesavanja.json", "zastita.json", ".brava", "brojac.json"}


def zip_kopija():
    """Sve priče i leksikon u jednom ZIP-u (bez lozinke i brojača zaštite)."""
    bafer = io.BytesIO()
    with zakljucano(), zipfile.ZipFile(bafer, "w", zipfile.ZIP_DEFLATED) as z:
        for koren, folderi, fajlovi in os.walk(P.PODACI):
            for ime in sorted(fajlovi):
                if ime in IZOSTAVI_IZ_KOPIJE or ime.endswith(".tmp"):
                    continue
                pun = os.path.join(koren, ime)
                z.write(pun, os.path.join("2133-podaci", os.path.relpath(pun, P.PODACI)))
    bafer.seek(0)
    return bafer
