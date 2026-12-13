# 21:33 — uputstvo za postavljanje

Atlas je jedan folder, `atlas2133`, koji stoji u repou `krcdnc` pored `webmain.py`.
Priče, leksikon i lozinka NISU u repou: čuvaju se u folderu `2133-podaci` **pored** repoa.

```
krc/                      (na serveru /home/uros/krc, lokalno D:\data\code-git)
├── krcdnc/               ← repo (GitHub)
│   ├── webmain.py        ← dodaju se 2 reda
│   └── atlas2133/        ← ceo atlas
└── 2133-podaci/          ← priče i lozinka (pravi se sam; nije na GitHubu)
```

## Šta je u folderu atlas2133

| fajl / folder | šta je |
|---|---|
| `__init__.py` | sve rute: javni sajt, forma, admin |
| `skladiste.py` | čitanje i pisanje JSON fajlova (sa bravom, zbog više gunicorn procesa) |
| `pravila.py` | pravila igre na serveru (21:33, dužina, zvuci…) |
| `zastita.py` | prijava urednika, CSRF, ograničenje slanja |
| `podesavanja.py` | gde su podaci i brojke (rezervacija 120 min, najviše 2000 reči…) |
| `lozinka.py` | podešavanje lozinke: `python -m atlas2133.lozinka` |
| `primer.py` | primer-priče za probu na svom računaru: `python -m atlas2133.primer` |
| `pocetno/` | početni leksikon (433 zvuka), spisak gradova, primer-priče |
| `prototip/` | HTML/CSS/JS prototip: **izvor** za šablone (otvara se i bez servera) |
| `templates/`, `static/` | šabloni i statični fajlovi, napravljeni iz prototipa |
| `alat/prevedi.py` | od prototipa pravi `templates/` i `static/` |

## 1. Na svom računaru (PyCharm)

1. Raspakuj ZIP i ubaci folder `atlas2133` u `D:\data\code-git\krcdnc\` (pored `webmain.py`).
2. U `webmain.py`, odmah iznad `# MAIN`, dodaj:

   ```python
   # _________________________
   # 21:33 — INTERAKTIVNI ATLAS PRIČA (krcadinac.com/21.33)

   from atlas2133 import bp as atlas2133_bp
   app.register_blueprint(atlas2133_bp)
   ```

3. U PyCharm terminalu (u folderu `krcdnc`, sa okruženjem `krcdnc`):

   ```
   python -m atlas2133.primer
   python -m atlas2133.lozinka
   ```

   Prva komanda upisuje primer-priče, a druga traži lozinku (upiši je dvaput). Obe prave folder `D:\data\code-git\2133-podaci`.
4. Pokreni `webmain.py` kao i inače i otvori:
   - http://127.0.0.1:5000/21.33/ (sajt)
   - http://127.0.0.1:5000/21.33/admin/ (uredništvo)
5. Ako sve radi: commit (folder `atlas2133` i `webmain.py`) i push.

## 2. Na serveru (PuTTY)

```
cd /home/uros/krc/krcdnc
git pull
/home/uros/krc/krcenv/bin/python -m atlas2133.lozinka
sudo systemctl restart krcdnc
sudo systemctl status krcdnc
```

- Lozinku upiši kad je komanda zatraži (dvaput; dok kucaš, ne vidi se ništa). Komandu `atlas2133.lozinka` pokreni **bez** `sudo`, da fajlovi pripadaju korisniku `uros`.
- Na serveru **ne** pokreći `atlas2133.primer`: pravi atlas kreće prazan.
- Proveri https://krcadinac.com/21.33/ i https://krcadinac.com/21.33/admin/.
- Kratke adrese `/2133/` i `/21:33/` vode na `/21.33/`.

nginx ne treba menjati.

## Svakodnevno

- **Nova priča** stigne u `2133-podaci/na-cekanju/`. U adminu je pod „Na čekanju“.
- **Objavi:** priča prelazi u `odobreno/` i dobija adresu po zvuku (`/21.33/prica/truba/`) i broj zapisa.
- **Odbij:** priča prelazi u `odbijeno/`, a njen zvuk je ponovo slobodan. Može da se vrati ili obriše zauvek.
- **Preuzmi sve (ZIP):** rezervna kopija svih priča i leksikona (bez lozinke).
- **Prva priča:** dok nema nijedne objavljene priče, forma ne traži da se čuje neki drugi zvuk.

## Promena izgleda (kad Željko vrati novu verziju)

Izvor je `atlas2133/prototip/`. Izmene CSS-a i HTML-a se unesu tamo, pa se pokrene:

```
python atlas2133/alat/prevedi.py
```

Skript ponovo pravi `templates/` i `static/`. **JS iz Željkove verzije ne kopirati preko našeg**: naš JS zna i za server (slanje, rezervacije, admin), a prototip 10.0 ne zna.

## Zaštita, ukratko

- Lozinka se nigde ne čuva, samo njen heš u `2133-podaci/podesavanja.json`, koji može da čita samo `uros`.
- Posle 5 pogrešnih lozinki prijava je zaključana 10 minuta. Prijava traje 12 sati.
- Sve akcije u adminu traže CSRF ključ.
- Forma ima skriveno polje-zamku za botove. Sa jedne adrese može da stigne najviše 30 priča na sat, a na čekanju može biti najviše 300 priča.
- IP adrese se ne čuvaju, samo njihov heš, najduže 24 sata.
- Server ponovo proverava sva pravila (21:33, dužina, zvuci, mesto), ne veruje brauzeru.
