"""21:33 — od HTML prototipa pravi Flask šablone i statične fajlove.

    python atlas2133/alat/prevedi.py                     (prevodi atlas2133/prototip/)
    python atlas2133/alat/prevedi.py  <drugi-folder>     (npr. raspakovan Željkov ZIP)

Izvor istine je atlas2133/prototip/: HTML, CSS i JS se menjaju tamo
(i mogu da se otvore u brauzeru bez servera), pa se ovim skriptom prevedu.

Šta radi:
  - kopira css/, fonts/, js/ i podatke za mapu (podaci/geo.js, podaci/svet.js) u atlas2133/static/
  - od 5 javnih strana i 4 strane admina pravi šablone u atlas2133/templates/atlas2133/
    (linkovi postaju url_for, primer-podaci postaju pravi podaci sa servera)
Ništa drugo ne dira: .py fajlovi i podaci ostaju isti.
"""
import os
import re
import sys
import shutil

PAKET = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(PAKET, "static")
SABLONI = os.path.join(PAKET, "templates", "atlas2133")

JAVNE = [("index.html", "mapa.html"), ("mreza.html", "mreza.html"), ("misija.html", "misija.html"),
         ("prica.html", "prica.html"), ("zapisi.html", "zapisi.html")]
ADMIN = [("prijava.html", "prijava.html"), ("index.html", "lista.html"),
         ("prica.html", "prica.html"), ("zvuci.html", "zvuci.html")]

LINKOVI_JAVNI = {"index.html": "mapa", "mreza.html": "mreza", "misija.html": "misija", "zapisi.html": "zapisi"}
LINKOVI_ADMIN = {"index.html": "admin_lista", "zvuci.html": "admin_zvuci", "prijava.html": "admin_prijava"}

# primer-podaci iz prototipa → pravi podaci iz Flaska
PODACI = {
    "podaci/atlas.js": "window.ATLAS = {{ atlas|tojson }};",
    "podaci/zvuci.js": "window.ZVUCI = {{ zvuci|tojson }};",
    "podaci/admin-primer.js": "window.ADMIN_STANJE = {{ stanje|tojson }};",
}
SAMO_U_PROTOTIPU = ("podaci/atlas.js", "podaci/zvuci.js", "podaci/admin-primer.js")


def url(endpoint, upit=""):
    u = "{{ url_for('atlas2133.%s') }}" % endpoint
    return u + upit


def prevedi(html, admin, ime):
    if "{{" in html or "{%" in html:
        raise SystemExit("U %s postoji {{ ili {%% — to bi zbunilo Jinja šablone. Skloni ih pa pokreni ponovo." % ime)
    pre = "../" if admin else ""

    # 1. primer-podaci → podaci sa servera; ispred prvog skripta dolaze adrese
    def podaci(m):
        return "<script>%s</script>" % PODACI[m.group(1)]
    html = re.sub(r'<script src="(?:\.\./)?(podaci/(?:atlas|zvuci|admin-primer)\.js)"></script>', podaci, html)
    i = html.find("<script")
    if i == -1:
        raise SystemExit("%s nema nijedan <script>." % ime)
    html = html[:i] + "<script>window.ADRESE = {{ adrese|tojson }};</script>\n" + html[i:]

    # 2. css, js, fontovi, podaci za mapu → atlas2133/static (sa ?v= da brauzer ne čita stare fajlove)
    def staticni(m):
        return '%s="{{ url_for(\'atlas2133.static\', filename=\'%s\', v=verzija) }}"' % (m.group(1), m.group(2))
    html = re.sub(r'(href|src)="(?:\.\./)?((?:css|js|fonts|podaci)/[^"?#]+)"', staticni, html)

    # 3. linkovi između strana → url_for
    def link(m):
        gore, fajl, upit, hes = m.group(1), m.group(2), m.group(3) or "", m.group(4) or ""
        mapa = LINKOVI_JAVNI if (gore or not admin) else LINKOVI_ADMIN
        if fajl not in mapa:
            print("  PAŽNJA (%s): link ka %s nije preveden" % (ime, fajl))
            return m.group(0)
        return 'href="%s%s%s"' % (url(mapa[fajl]), upit, hes)
    html = re.sub(r'href="(\.\./)?([a-z0-9-]+\.html)(\?[^"#]*)?(#[^"]*)?"', link, html)

    # 4. naslov priče u kartici brauzera dolazi sa servera
    if ime == "prica.html" and not admin:
        html = re.sub(r"<title>[^<]*</title>", "<title>{{ naslov }} · 21:33</title>", html, count=1)

    ostalo = re.findall(r'(?:href|src)="[^"]*\.(?:html|js|css)[^"]*"', html)
    ostalo = [o for o in ostalo if "url_for" not in o and "://" not in o]
    for o in ostalo:
        print("  PAŽNJA (%s): nije prevedeno: %s" % (ime, o))
    return "{# Napravio atlas2133/alat/prevedi.py od prototipa. Ne menjaj ručno: menja se prototip, pa ponovo prevedi. #}\n" + html


def main():
    if len(sys.argv) > 2:
        raise SystemExit(__doc__)
    proto = os.path.abspath(sys.argv[1]) if len(sys.argv) == 2 else os.path.join(PAKET, "prototip")
    for f in ["index.html", "css/2133.css", "js/zajednicko.js", "admin/index.html"]:
        if not os.path.exists(os.path.join(proto, f)):
            raise SystemExit("U %s nema %s — da li je to folder prototipa?" % (proto, f))

    # statični fajlovi
    if os.path.isdir(STATIC):
        shutil.rmtree(STATIC)
    for d in ("css", "fonts", "js"):
        shutil.copytree(os.path.join(proto, d), os.path.join(STATIC, d))
    os.makedirs(os.path.join(STATIC, "podaci"))
    for ime in sorted(os.listdir(os.path.join(proto, "podaci"))):
        putanja = "podaci/" + ime
        if ime.endswith(".js") and putanja not in SAMO_U_PROTOTIPU:
            shutil.copy(os.path.join(proto, putanja), os.path.join(STATIC, putanja))
    print("static/: css, fonts, js, " + ", ".join(sorted(os.listdir(os.path.join(STATIC, "podaci")))))

    # šabloni
    for podfolder, strane, admin in (("", JAVNE, False), ("admin", ADMIN, True)):
        cilj = os.path.join(SABLONI, podfolder)
        if not os.path.isdir(cilj):
            os.makedirs(cilj)
        for izvor, ime in strane:
            with open(os.path.join(proto, podfolder, izvor), encoding="utf-8") as f:
                html = f.read()
            with open(os.path.join(cilj, ime), "w", encoding="utf-8", newline="\n") as f:
                f.write(prevedi(html, admin, izvor))
            print("templates/atlas2133/" + (podfolder + "/" if podfolder else "") + ime)
    print("Gotovo.")


if __name__ == "__main__":
    main()
