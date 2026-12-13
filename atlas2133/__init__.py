# 21:33 — interaktivni atlas priča (krcadinac.com/21.33)
#
# Flask Blueprint. U webmain.py se dodaju samo dva reda:
#     from atlas2133 import bp as atlas2133_bp
#     app.register_blueprint(atlas2133_bp)
#
# Javni sajt:   /21.33/  /21.33/mreza/  /21.33/misija/  /21.33/zapisi/  /21.33/prica/<id>/
# Uredništvo:   /21.33/admin/  (prijava lozinkom; vidi UPUTSTVO.md)
#
# Šabloni (templates/) i statični fajlovi (static/) prave se iz HTML prototipa
# skriptom alat/prevedi.py; ručno se menjaju samo .py fajlovi.

import os
import re
import json
import hmac
import secrets

from flask import Blueprint, render_template, request, redirect, url_for, jsonify, abort, make_response

from . import podesavanja as P
from . import skladiste as S
from . import pravila as PR
from . import zastita as Z

bp = Blueprint("atlas2133", __name__, url_prefix="/21.33",
               template_folder="templates", static_folder="static", static_url_path="/static")


def _verzija():
    """Broj koji se menja kad se promeni bilo koji statični fajl (da brauzer ne čita stari JS/CSS)."""
    najnovije = 0
    for koren, _, fajlovi in os.walk(os.path.join(P.PAKET, "static")):
        for f in fajlovi:
            najnovije = max(najnovije, int(os.path.getmtime(os.path.join(koren, f))))
    return str(najnovije)


VERZIJA = _verzija()

with open(os.path.join(P.POCETNO, "gradovi.json"), encoding="utf-8") as _f:
    GRADOVI = json.load(_f)


@bp.record_once
def _podesi_aplikaciju(stanje):
    """Pri registraciji: tajni ključ za sesije (iz podesavanja.json; pravi se sam ako ga nema)
    i kratke adrese /2133/ i /21:33/."""
    app = stanje.app
    with S.zakljucano():
        pod = P.procitaj_podesavanja()
        if not pod.get("tajni_kljuc"):
            pod["tajni_kljuc"] = secrets.token_hex(32)
            S.pisi("podesavanja.json", pod)
    if not app.secret_key:
        app.secret_key = pod["tajni_kljuc"]
    if not app.config.get("SESSION_COOKIE_SAMESITE"):
        app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    for kratka, ime in (("/2133/", "atlas2133_kratko"), ("/21:33/", "atlas2133_dvotacka")):
        app.add_url_rule(kratka, ime, lambda: redirect(url_for("atlas2133.mapa"), code=301))


# ================================================================ pomoćno

def _sablon_adresa(endpoint, **kw):
    return url_for(endpoint, id_="__ID__", **kw).replace("__ID__", "{id}")


def javne_adrese(**dodatno):
    a = {
        "server": True,
        "mapa": url_for(".mapa"), "mreza": url_for(".mreza"), "misija": url_for(".misija"),
        "zapisi": url_for(".zapisi"), "prica": _sablon_adresa(".prica"),
        "api_rezervisi": url_for(".api_rezervisi"), "api_posalji": url_for(".api_posalji"),
    }
    a.update(dodatno)
    return a


def admin_adrese(**dodatno):
    a = javne_adrese(
        lista=url_for(".admin_lista"), admin_prica=_sablon_adresa(".admin_prica"),
        zvuci=url_for(".admin_zvuci"), prijava=url_for(".admin_prijava"),
        odjava=url_for(".admin_odjava"), rezerva=url_for(".admin_rezerva"),
        sajt_prica=_sablon_adresa(".prica"), csrf=Z.csrf_kljuc())
    a.update(dodatno)
    return a


def javni_podaci(price=None):
    """Šta vidi javni sajt: objavljene priče, gradovi i zvuci koje forma sme da ponudi."""
    price = S.sve_price() if price is None else price
    objavljene = sorted(S.po_statusu("objavljeno", price), key=lambda p: p.get("broj") or 0)
    zauzeto = set(p.get("zvuk") for p in price if p["status"] == "cekanje")
    zauzeto |= set(r["zvuk"] for r in S.rezerve())
    return {
        "atlas": {"zapisi": [PR.javno(p) for p in objavljene], "gradovi": GRADOVI},
        "zvuci": [z for z in S.leksikon() if z not in zauzeto],
    }


def prikazi(sablon, **kw):
    kw.setdefault("verzija", VERZIJA)
    return render_template("atlas2133/" + sablon, **kw)


def json_odgovor(ok, poruka="", **kw):
    kw.update(ok=ok, poruka=poruka)
    return jsonify(kw)


# ================================================================ javni sajt

@bp.route("/")
def mapa():
    return prikazi("mapa.html", adrese=javne_adrese(), **javni_podaci())


@bp.route("/mreza/")
def mreza():
    return prikazi("mreza.html", adrese=javne_adrese(), **javni_podaci())


@bp.route("/misija/")
def misija():
    return prikazi("misija.html", adrese=javne_adrese(), **javni_podaci())


@bp.route("/zapisi/")
def zapisi():
    r = make_response(prikazi("zapisi.html", adrese=javne_adrese(), **javni_podaci()))
    r.headers["Cache-Control"] = "no-store"      # spisak slobodnih zvukova mora biti svež
    return r


@bp.route("/prica/<id_>/")
def prica(id_):
    price = S.sve_price()
    p = S.nadji(id_, price)
    if not p or p["status"] != "objavljeno":
        abort(404)
    return prikazi("prica.html", naslov=p["zvuk"][:1].upper() + p["zvuk"][1:],
                   adrese=javne_adrese(id=id_), **javni_podaci(price))


# ---------------------------------------------------------------- forma: rezervacija i slanje

@bp.route("/api/rezervisi", methods=["POST"])
def api_rezervisi():
    ulaz = request.get_json(silent=True) or {}
    zvuk = PR.jedan_red(ulaz.get("zvuk"), 40)
    token = str(ulaz.get("token") or "")[:64]
    with S.zakljucano():
        if Z.koliko("rezervacija", 3600) >= P.REZERVACIJA_PO_SATU:
            return json_odgovor(False, "Previše izbora naslova za kratko vreme. Pokušaj ponovo kasnije.")
        price, rez = S.sve_price(), S.rezerve()
        if zvuk not in S.leksikon():
            return json_odgovor(False, "Tog zvuka nema u leksikonu.", zauzet=True)
        if S.drzi_zvuk(zvuk, price):
            return json_odgovor(False, "Zvuk „%s“ je u međuvremenu dobio svoju priču. Izaberi drugi." % zvuk, zauzet=True)
        postojeca = S.rezervacija(zvuk, rez)
        if postojeca:
            if token and hmac.compare_digest(postojeca["token"], token):
                return json_odgovor(True, zvuk=zvuk, do=postojeca["do"], token=token)
            return json_odgovor(False, "Neko upravo piše priču sa naslovom „%s“. Izaberi drugi." % zvuk, zauzet=True)
        # ko bira novi naslov, oslobađa stari
        rez = [r for r in rez if not (token and hmac.compare_digest(r["token"], token))]
        nova = {"zvuk": zvuk, "do": S.sada_ms() + P.REZERVACIJA_MINUTA * 60000, "token": secrets.token_urlsafe(16)}
        rez.append(nova)
        S.sacuvaj_rezerve(rez)
        Z.zabelezi("rezervacija")
    return json_odgovor(True, zvuk=zvuk, do=nova["do"], token=nova["token"])


@bp.route("/api/posalji", methods=["POST"])
def api_posalji():
    if (request.content_length or 0) > 200000:
        return json_odgovor(False, "Priča je prevelika.")
    ulaz = request.get_json(silent=True)
    if not isinstance(ulaz, dict):
        return json_odgovor(False, "Priča nije stigla kako treba. Pokušaj ponovo.")
    if ulaz.get("zamka"):
        return json_odgovor(True)           # bot: pravimo se da je sve u redu, a ništa ne čuvamo
    token = str(ulaz.get("token") or "")[:64]
    with S.zakljucano():
        if Z.koliko("slanje", 3600) >= P.SLANJA_PO_SATU:
            return json_odgovor(False, "Sa ove adrese je poslato previše priča u poslednjih sat vremena. Pokušaj ponovo kasnije.")
        price, rez = S.sve_price(), S.rezerve()
        if len(S.po_statusu("cekanje", price)) >= P.NAJVISE_NA_CEKANJU:
            return json_odgovor(False, "Atlas trenutno ne prima nove priče: urednici imaju mnogo nepročitanih. Pokušaj za nekoliko dana.")
        objavljeni = set(p["zvuk"] for p in S.po_statusu("objavljeno", price))
        try:
            p = PR.proveri_pricu(ulaz, objavljeni, S.leksikon())
        except PR.Greska as g:
            return json_odgovor(False, str(g))
        if S.drzi_zvuk(p["zvuk"], price):
            return json_odgovor(False, "Naslov „%s“ je u međuvremenu zauzet. Izaberi drugi naslov i pošalji ponovo." % p["zvuk"])
        r = S.rezervacija(p["zvuk"], rez)
        if r and not (token and hmac.compare_digest(r["token"], token)):
            return json_odgovor(False, "Naslov „%s“ je rezervisao neko drugi. Izaberi drugi naslov." % p["zvuk"])
        p.update(id=S.novi_id(price), status="cekanje", primljeno=S.sada_iso())
        S.sacuvaj_pricu(p)
        S.sacuvaj_rezerve([x for x in rez if x["zvuk"] != p["zvuk"]])
        Z.zabelezi("slanje")
    return json_odgovor(True)


# ================================================================ uredništvo (admin)

@bp.after_request
def _admin_zaglavlja(odgovor):
    if request.path.startswith(url_for(".admin_lista")):
        Z.bez_kesiranja(odgovor)
    return odgovor


def admin_stanje():
    price = S.sve_price()
    return {
        "price": price,
        "leksikon": S.leksikon(),
        "rezerve": [{"zvuk": r["zvuk"], "do": r["do"]} for r in S.rezerve()],
    }, price


def prikazi_admin(sablon, **kw):
    stanje, price = admin_stanje()
    return prikazi("admin/" + sablon, stanje=stanje, adrese=admin_adrese(**kw.pop("adrese", {})),
                   **dict(javni_podaci(price), **kw))


@bp.route("/admin/prijava/", methods=["GET", "POST"])
def admin_prijava():
    if request.method == "POST":
        dalje = request.form.get("dalje") or ""

        def nazad(greska):
            return redirect(url_for(".admin_prijava", greska=greska, dalje=dalje or None))
        if not Z.proveri_csrf():
            return nazad("istekla-sesija")
        if not Z.lozinka_podesena():
            return nazad("nije-podeseno")
        with S.zakljucano():
            if Z.koliko("prijava", P.PRIJAVA_ZAKLJUCANO_MINUTA * 60) >= P.PRIJAVA_POKUSAJA:
                return nazad("zakljucano")
            if not Z.lozinka_tacna(request.form.get("lozinka", "")):
                Z.zabelezi("prijava")
                zakljucano = Z.koliko("prijava", P.PRIJAVA_ZAKLJUCANO_MINUTA * 60) >= P.PRIJAVA_POKUSAJA
                return nazad("zakljucano" if zakljucano else "pogresna")
            Z.zaboravi("prijava")
        Z.prijavi()
        if not dalje.startswith(url_for(".admin_lista")):
            dalje = url_for(".admin_lista", poruka="dobrodoslica")
        return redirect(dalje)
    if Z.prijavljen():
        return redirect(url_for(".admin_lista"))
    return prikazi("admin/prijava.html", adrese=admin_adrese())


@bp.route("/admin/odjava/", methods=["POST"])
@Z.samo_urednik
def admin_odjava():
    Z.odjavi()
    return redirect(url_for(".admin_prijava", odjava=1))


@bp.route("/admin/")
@Z.samo_urednik
def admin_lista():
    return prikazi_admin("lista.html")


def _slug(zvuk, price, osim):
    s = zvuk.lower()
    for a, b in ((u"č", "c"), (u"ć", "c"), (u"š", "s"), (u"ž", "z"), (u"đ", "dj")):
        s = s.replace(a, b)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-") or "prica"
    ids = set(p["id"] for p in price if p is not osim)
    k, n = s, 2
    while k in ids or re.match(r"^n\d+$", k):
        k, n = "%s-%d" % (s, n), n + 1
    return k


def _iz_forme(forma, p):
    """Polja priče iz admin forme (urednik sme sve, ali se i dalje čisti)."""
    novo = {}
    novo["zvuk"] = PR.jedan_red(forma.get("zvuk"), 40) or p.get("zvuk", "")
    novo["tekst"] = PR.u_latinicu(PR.ocisti(forma.get("tekst"), 30000))   # čuva se latinicom
    try:
        cuje = json.loads(forma.get("cuje") or "[]")
    except ValueError:
        cuje = p.get("cuje", [])
    novo["cuje"] = list(dict.fromkeys(PR.jedan_red(c, 40) for c in cuje if isinstance(c, str) and c.strip()))
    for k in ("lat", "lng"):
        try:
            x = float((forma.get(k) or "").replace(",", "."))
            novo[k] = round(x, 5) if abs(x) <= (90 if k == "lat" else 180) else None
        except ValueError:
            novo[k] = None
    for k, n in (("grad", 60), ("kraj", 60), ("pise", 60)):
        novo[k] = PR.u_latinicu(PR.jedan_red(forma.get(k), n))
    try:
        novo["link"] = PR.normalizuj_link(forma.get("link"))
    except PR.Greska:
        novo["link"] = PR.jedan_red(forma.get("link"), 200)
    novo["beleska"] = PR.ocisti(forma.get("beleska"), 2000)
    return novo


@bp.route("/admin/prica/<id_>/", methods=["GET", "POST"])
@Z.samo_urednik
def admin_prica(id_):
    if request.method == "GET":
        if not S.nadji(id_):
            return redirect(url_for(".admin_lista", poruka="nema-price"))
        return prikazi_admin("prica.html", adrese={"id": id_})

    akcija = request.form.get("akcija", "sacuvaj")
    ovde = url_for(".admin_prica", id_=id_)
    with S.zakljucano():
        price = S.sve_price()
        p = S.nadji(id_, price)
        if not p:
            return redirect(url_for(".admin_lista", poruka="nema-price"))
        bio = p["status"]

        if akcija == "obrisi":
            if bio != "odbijeno" or request.form.get("potvrda") != "da":
                return redirect(ovde + "?poruka=nema-potvrde")
            S.obrisi_pricu(p)
            return redirect(url_for(".admin_lista", status="odbijeno", poruka="obrisano"))

        novo = _iz_forme(request.form, p)
        ide_na_sajt_ili_ceka = akcija in ("objavi", "na-cekanje") or (akcija == "sacuvaj" and bio != "odbijeno")
        if ide_na_sajt_ili_ceka and S.drzi_zvuk(novo["zvuk"], price, osim_id=p["id"]):
            return redirect(ovde + "?poruka=zauzet")

        for k, v in novo.items():
            if v in (None, "", []) and k != "cuje":
                p.pop(k, None)
            else:
                p[k] = v
        p["izmenjeno"] = S.sada_iso()
        kljuc = "sacuvano"
        stari_id = p["id"]
        if akcija == "objavi":
            p["status"] = "objavljeno"
            p["broj"] = p.get("broj") or S.sledeci_broj(price)
            p["objavljeno"] = S.sada_iso()
            if re.match(r"^n\d+$", p["id"]):
                p["id"] = _slug(p["zvuk"], price, p)          # javna adresa: /21.33/prica/truba/
            S.sacuvaj_rezerve([r for r in S.rezerve() if r["zvuk"] != p["zvuk"]])
            kljuc = "objavljeno"
        elif akcija == "na-cekanje":
            p["status"] = "cekanje"
            p.pop("objavljeno", None)
            kljuc = "na-cekanju"
        elif akcija == "odbij":
            p["status"] = "odbijeno"
            p.pop("objavljeno", None)
            kljuc = "odbijeno"

        if p["id"] != stari_id:
            novi = p["id"]
            p["id"] = stari_id
            S.premesti(p, novi)
        else:
            S.sacuvaj_pricu(p)

    if akcija in ("objavi", "odbij"):
        return redirect(url_for(".admin_lista", status=bio, poruka=kljuc))
    return redirect(url_for(".admin_prica", id_=p["id"], poruka=kljuc))


@bp.route("/admin/zvuci/", methods=["GET", "POST"])
@Z.samo_urednik
def admin_zvuci():
    if request.method == "GET":
        return prikazi_admin("zvuci.html")
    akcija = request.form.get("akcija")
    zvuk = PR.jedan_red(request.form.get("zvuk"), 40).lower()
    filt = request.args.get("filter")
    kljuc = None
    with S.zakljucano():
        lek, price, rez = S.leksikon(), S.sve_price(), S.rezerve()
        if akcija == "dodaj":
            if PR.ZVUK_OBLIK.match(zvuk) and len(zvuk) <= 24 and zvuk not in lek:
                lek.append(zvuk)
                S.pisi("leksikon.json", lek)
                kljuc = "zvuk-dodat"
            else:
                kljuc = "los-zvuk"
        elif akcija == "ukloni" and zvuk in lek and not S.drzi_zvuk(zvuk, price) and not S.rezervacija(zvuk, rez):
            lek.remove(zvuk)
            S.pisi("leksikon.json", lek)
            kljuc = "zvuk-uklonjen"
        elif akcija == "oslobodi":
            S.sacuvaj_rezerve([r for r in rez if r["zvuk"] != zvuk])
            kljuc = "rezervacija-oslobodjena"
    return redirect(url_for(".admin_zvuci", filter=filt or None, poruka=kljuc))


@bp.route("/admin/rezerva.zip")
@Z.samo_urednik
def admin_rezerva():
    ime = "21-33-rezerva-%s.zip" % S.sada_iso()[:10]
    odgovor = make_response(S.zip_kopija().getvalue())
    odgovor.headers["Content-Type"] = "application/zip"
    odgovor.headers["Content-Disposition"] = 'attachment; filename="%s"' % ime
    return odgovor
