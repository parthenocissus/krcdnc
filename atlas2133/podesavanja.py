# 21:33 — gde su podaci i kako se čitaju podešavanja
#
# Podaci (priče, leksikon, rezervacije, lozinka) NISU u repou.
# Stoje u folderu pored repoa:
#   server:  /home/uros/krc/krcdnc      → /home/uros/krc/2133-podaci
#   lokalno: D:\data\code-git\krcdnc    → D:\data\code-git\2133-podaci
# Drugi folder može da se zada promenljivom okruženja ATLAS2133_PODACI.

import os
import json

PAKET = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(PAKET)
PODACI = os.environ.get("ATLAS2133_PODACI") or os.path.join(os.path.dirname(REPO), "2133-podaci")
POCETNO = os.path.join(PAKET, "pocetno")

# folderi za priče, po statusu
FOLDERI = {
    "cekanje": "na-cekanju",
    "objavljeno": "odobreno",
    "odbijeno": "odbijeno",
}

REZERVACIJA_MINUTA = 120          # koliko dugo je naslov rezervisan
NAJVISE_RECI = 2000
NAJMANJE_RECI = 5
NAJVISE_NA_CEKANJU = 300          # zaštita od poplave: posle ovoga forma ne prima nove priče
PRIJAVA_TRAJE_SATI = 12           # koliko dugo važi prijava u admin
PRIJAVA_POKUSAJA = 5              # pogrešnih lozinki ...
PRIJAVA_ZAKLJUCANO_MINUTA = 10    # ... pa je prijava zaključana ovoliko minuta
# Ograničenja po adresi su široka, jer cela učionica izlazi na internet sa iste adrese.
SLANJA_PO_SATU = 30               # priča sa iste adrese
REZERVACIJA_PO_SATU = 300         # izbora naslova sa iste adrese


def putanja(*delovi):
    return os.path.join(PODACI, *delovi)


def procitaj_podesavanja():
    """podesavanja.json: lozinka_hash i tajni_kljuc. Pravi ga python -m atlas2133.lozinka."""
    try:
        with open(putanja("podesavanja.json"), encoding="utf-8") as f:
            return json.load(f)
    except (IOError, OSError, ValueError):
        return {}
