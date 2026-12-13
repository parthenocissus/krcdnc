# 21:33 — zaštita: prijava urednika, CSRF ključ, ograničenje slanja
#
# IP adrese se ne čuvaju: pamti se samo njihov heš (sa tajnim ključem),
# i to najduže 24 sata, samo da bi se brojala slanja i pogrešne lozinke.

import hmac
import time
import secrets
import hashlib
from functools import wraps

from flask import request, session, redirect, url_for
from werkzeug.security import check_password_hash

from . import podesavanja as P
from . import skladiste as S


# ---------------------------------------------------------------- adresa posetioca

def ip_adresa():
    # nginx prosleđuje pravu adresu; poslednja u nizu je ona koju je nginx video
    xff = request.headers.get("X-Forwarded-For", "")
    if xff:
        return xff.split(",")[-1].strip()
    return request.headers.get("X-Real-IP") or request.remote_addr or "?"


def otisak():
    kljuc = (P.procitaj_podesavanja().get("tajni_kljuc") or "21:33").encode("utf-8")
    return hmac.new(kljuc, ip_adresa().encode("utf-8"), hashlib.sha256).hexdigest()[:20]


# ---------------------------------------------------------------- brojači

def _ocisti(zapisi, sada):
    """Briše sve starije od 24 h."""
    for vrsta in list(zapisi):
        for k in list(zapisi[vrsta]):
            zapisi[vrsta][k] = [t for t in zapisi[vrsta][k] if sada - t < 86400]
            if not zapisi[vrsta][k]:
                del zapisi[vrsta][k]
    return zapisi


def koliko(vrsta, sekundi):
    """Koliko puta je ova adresa uradila 'vrsta' u poslednjih 'sekundi'. Poziva se pod bravom."""
    sada = time.time()
    z = S.citaj("zastita.json", {}) or {}
    return len([t for t in z.get(vrsta, {}).get(otisak(), []) if sada - t < sekundi])


def zabelezi(vrsta):
    """Beleži jedan događaj za ovu adresu. Poziva se pod bravom."""
    sada = time.time()
    z = _ocisti(S.citaj("zastita.json", {}) or {}, sada)
    z.setdefault(vrsta, {}).setdefault(otisak(), []).append(sada)
    S.pisi("zastita.json", z)


def zaboravi(vrsta):
    z = S.citaj("zastita.json", {}) or {}
    if otisak() in z.get(vrsta, {}):
        del z[vrsta][otisak()]
        S.pisi("zastita.json", z)


# ---------------------------------------------------------------- CSRF

def csrf_kljuc():
    if "csrf" not in session:
        session["csrf"] = secrets.token_urlsafe(24)
    return session["csrf"]


def proveri_csrf():
    poslat = request.form.get("csrf", "")
    return bool(poslat) and hmac.compare_digest(poslat, session.get("csrf", ""))


# ---------------------------------------------------------------- prijava

def prijavljen():
    return bool(session.get("urednik")) and session.get("do", 0) > time.time()


def prijavi():
    session.clear()
    session.permanent = True
    session["urednik"] = True
    session["do"] = time.time() + P.PRIJAVA_TRAJE_SATI * 3600
    session["csrf"] = secrets.token_urlsafe(24)


def odjavi():
    session.clear()


def lozinka_tacna(lozinka):
    h = P.procitaj_podesavanja().get("lozinka_hash")
    return bool(h) and check_password_hash(h, lozinka)


def lozinka_podesena():
    return bool(P.procitaj_podesavanja().get("lozinka_hash"))


def samo_urednik(f):
    """Strana uredništva: bez prijave vodi na prijavu; POST traži ispravan CSRF ključ."""
    @wraps(f)
    def omot(*a, **kw):
        if not prijavljen():
            return redirect(url_for("atlas2133.admin_prijava", dalje=request.full_path.rstrip("?")))
        if request.method == "POST" and not proveri_csrf():
            return redirect(request.path + "?poruka=istekla-sesija")
        return f(*a, **kw)
    return omot


def bez_kesiranja(odgovor):
    odgovor.headers["Cache-Control"] = "no-store"
    odgovor.headers["X-Frame-Options"] = "DENY"
    odgovor.headers["Referrer-Policy"] = "same-origin"
    return odgovor
