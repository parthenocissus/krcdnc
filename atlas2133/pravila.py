# 21:33 — pravila igre na serveru
# Ista pravila proverava i forma u brauzeru (js/zapisi.js), ali server
# ne veruje brauzeru: sve se proverava još jednom ovde.

import re

from . import podesavanja as P

VREME = re.compile(r"\b21[:.]33\b")
OZNAKA = re.compile(r"\[\[([^\]|]+?)(?:\|([^\]]+?))?\]\]")
# reči se broje kao u formi (js/zapisi.js): nizovi slova
REC = re.compile(u"[A-Za-zČĆŠŽĐčćšžđ]+")
KONTROLNI = re.compile(u"[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f​-‏  ﻿]")
ZVUK_OBLIK = re.compile(u"^[a-zčćšžđ]+( [a-zčćšžđ]+){0,2}$")


CIR = dict(zip(
    u"АБВГДЂЕЖЗИЈКЛМНОПРСТЋУФХЦЧШабвгдђежзијклмнопрстћуфхцчш",
    u"ABVGDĐEŽZIJKLMNOPRSTĆUFHCČŠabvgdđežzijklmnoprstćufhcčš"))
CIR.update({u"Љ": u"Lj", u"Њ": u"Nj", u"Џ": u"Dž", u"љ": u"lj", u"њ": u"nj", u"џ": u"dž"})
VELIKA_CIR = re.compile(u"[\u0400-\u042F]")


def u_latinicu(s):
    """Ćirilica → latinica. Priče se čuvaju latinicom (kao i naslovi); čitalac bira pismo na sajtu."""
    if not s or not re.search(u"[\u0400-\u04FF]", s):
        return s
    out = []
    for i, c in enumerate(s):
        l = CIR.get(c, c)
        # Љ, Њ, Џ u reči pisanoj velikim slovima: LJ, NJ, DŽ
        if len(l) == 2 and i + 1 < len(s) and VELIKA_CIR.match(s[i + 1]):
            l = l.upper()
        out.append(l)
    return "".join(out)


class Greska(Exception):
    """Poruka koju vidi onaj ko šalje priču."""


def ocisti(s, najvise):
    if s is None:
        return ""
    if not isinstance(s, str):
        s = str(s)
    s = KONTROLNI.sub("", s).replace("\r\n", "\n").replace("\r", "\n")
    return s.strip()[:najvise]


def jedan_red(s, najvise):
    return re.sub(r"\s+", " ", ocisti(s, najvise * 2)).strip()[:najvise]


def bez_oznaka(tekst):
    return OZNAKA.sub(lambda m: m.group(1), tekst or "")


def broj_reci(tekst):
    return len(REC.findall(bez_oznaka(tekst)))


def zaokruzi(x):
    """Na oko 200 m (1/500 stepena), da se ne vidi tačna adresa."""
    return round(round(float(x) * 500) / 500.0, 4)


def normalizuj_link(v):
    v = jedan_red(v, 200)
    if not v:
        return ""
    if re.match(r"^@[A-Za-z0-9._]{1,40}$", v):
        return "https://instagram.com/" + v[1:]
    if not re.match(r"^https?://", v, re.I):
        v = "https://" + v
    if not re.match(r"^https?://[^\s<>\"']+\.[^\s<>\"']+$", v, re.I):
        raise Greska("Link nije ispravan. Upiši adresu sajta (npr. mojsajt.rs) ili @instagram.")
    return v


def koordinata(v, granica, ime):
    try:
        x = float(v)
    except (TypeError, ValueError):
        raise Greska("Izaberi mesto na mapi (%s nedostaje)." % ime)
    if x != x or abs(x) > granica:
        raise Greska("Mesto na mapi nije ispravno.")
    return x


def ocisti_oznake(tekst, cuje):
    """Ostavlja samo linkove [[reč|zvuk]] ka zvucima koji se čuju; ostale pretvara u običnu reč.
    Link ide samo na prvo pominjanje svakog zvuka."""
    vec = set()

    def zameni(m):
        rec, zvuk = m.group(1).strip(), (m.group(2) or m.group(1)).strip()
        if zvuk in cuje and zvuk not in vec:
            vec.add(zvuk)
            return "[[%s]]" % rec if rec == zvuk else "[[%s|%s]]" % (rec, zvuk)
        return rec
    return OZNAKA.sub(zameni, tekst)


def proveri_pricu(ulaz, objavljeni_naslovi, leksikon):
    """Proverava priču poslatu iz forme i vraća očišćen rečnik za čuvanje.
    Ulaz je JSON iz js/zapisi.js."""
    if not isinstance(ulaz, dict):
        raise Greska("Priča nije stigla kako treba. Pokušaj ponovo.")

    zvuk = jedan_red(ulaz.get("zvuk"), 40)
    if not zvuk:
        raise Greska("Izaberi naslov: jedan slobodan zvuk.")
    if zvuk not in leksikon:
        raise Greska("Taj naslov nije u leksikonu zvukova.")

    tekst = u_latinicu(ocisti(ulaz.get("tekst"), 30000))
    tekst = re.sub(r"\n{3,}", "\n\n", tekst)
    n = broj_reci(tekst)
    if n < P.NAJMANJE_RECI:
        raise Greska("Priča je prekratka: najmanje %d reči." % P.NAJMANJE_RECI)
    if n > P.NAJVISE_RECI:
        raise Greska("Priča je predugačka: najviše %d reči (sada ih ima %d)." % (P.NAJVISE_RECI, n))
    if not VREME.search(bez_oznaka(tekst)):
        raise Greska("U priči mora da stoji 21:33 (ili 21.33), bar u jednom pasusu.")

    cuje = ulaz.get("cuje")
    if not isinstance(cuje, list):
        cuje = []
    cuje = [jedan_red(c, 40) for c in cuje][:12]
    cuje = [c for c in cuje if c in objavljeni_naslovi and c != zvuk]
    cuje = list(dict.fromkeys(cuje))      # bez ponavljanja, isti redosled
    tekst = ocisti_oznake(tekst, cuje)
    linkovani = set((m.group(2) or m.group(1)).strip() for m in OZNAKA.finditer(tekst))
    cuje = [c for c in cuje if c in linkovani]
    if not cuje and objavljeni_naslovi:        # prva priča u praznom atlasu nema koga da čuje
        raise Greska("U priči mora da se pomene bar jedan od izabranih zvukova.")

    pise = u_latinicu(jedan_red(ulaz.get("pise"), 60))
    if not pise:
        raise Greska("Upiši ime, nadimak ili izmišljeno ime.")

    lat = zaokruzi(koordinata(ulaz.get("lat"), 90, "širina"))
    lng = zaokruzi(koordinata(ulaz.get("lng"), 180, "dužina"))

    p = {
        "zvuk": zvuk, "pise": pise, "cuje": cuje, "tekst": tekst,
        "grad": u_latinicu(jedan_red(ulaz.get("grad"), 60)), "kraj": u_latinicu(jedan_red(ulaz.get("kraj"), 60)),
        "lat": lat, "lng": lng,
    }
    link = normalizuj_link(ulaz.get("link"))
    if link:
        p["link"] = link
    return p


# polja koja se vide na javnom sajtu (beleška urednika i datumi prijema ne)
JAVNA_POLJA = ("id", "broj", "zvuk", "pise", "link", "grad", "kraj", "lat", "lng", "cuje", "tekst")


def javno(p):
    return dict((k, p[k]) for k in JAVNA_POLJA if k in p and p[k] not in (None, ""))
