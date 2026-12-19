# 21:33 — prototip sajta, verzija 10.2 (Željkov dizajn) + uredništvo (admin 1.1)

Statični prototip atlasa priča: HTML, CSS i JavaScript, bez servera i bez instalacije.
Otvori `index.html` duplim klikom; sve radi i bez interneta.

## Strane

| Fajl | Strana |
|---|---|
| `index.html` | **Mapa**: sve priče na mapi |
| `mreza.html` | **Mreža**: koja priča čuje koju |
| `misija.html` | **Misija** (naslov strane: O atlasu) |
| `prica.html?id=frizider` | **Priča**: jedna priča (probaj i `?id=aplauz`, `?id=kisa`…) |
| `zapisi.html` | **Zapiši svoju priču**: forma |

Dodaj `?pismo=cir` na kraj adrese da vidiš stranu na ćirilici (ili klikni prekidač gore desno).
Na stranici priče: `prica.html?id=aplauz&pismo=cir`.

## Folderi

```
css/2133.css      ← SAV izgled je ovde
css/leaflet.css   ← stilovi biblioteke za mape (ne dirati)
fonts/            ← Etar RNIDS (4 reza) i JetBrains Mono
js/               ← ponašanje strana
podaci/           ← primer-priče, rečnik zvukova, reke i gradovi za mapu
```

## Kako da menjaš izgled, a da ništa ne pukne

1. **Izgled se menja u `css/2133.css`.** Na vrhu su promenljive (boje, fontovi, margine);
   ispod su delovi po stranama (zaglavlje, mape, priča, mreža, misija, forma, podnožje),
   a na kraju pravila za telefon.
2. **Klase slobodno menjaj i preimenuj.** JavaScript ih ne koristi.
3. **Ne briši i ne menjaj atribute `data-…`** (npr. `data-mapa-cela`, `data-polje="tekst"`,
   `data-pismo`). Za njih se kači JavaScript. Element možeš da pomeriš bilo gde u HTML-u,
   samo neka zadrži svoj `data-` atribut.
4. **Zaglavlje i podnožje su isti na svih pet strana**, između komentara
   `<!-- POČETAK: zaglavlje -->` … `<!-- KRAJ: zaglavlje -->` (isto za podnožje).
   Ako ih menjaš, ponovi izmenu na svih pet fajlova.
5. **Ne diraj** `js/leaflet.js`, `js/d3.min.js` i `podaci/geo.js` (biblioteke i podaci mape).
6. `data-bez-preslovljavanja` znači da taj tekst ostaje latinicom i kad je sajt na ćirilici
   (adresa, koordinate, logo).

## Boje mape

Linije na mapama (reke, obrisi gradova) čitaju boje iz CSS promenljivih
`--mapa-reka`, `--mapa-obris-grada` i `--mapa-ispuna-grada` (deo „MAPE“ u CSS-u).

## Fontovi

- **Etar RNIDS** (Petar Stošić, RNIDS i Tipometar), besplatan; ima latinicu i ćirilicu
  sa srpskim oblicima slova (kurzivna г, д, п, т).
- **JetBrains Mono** (OFL), za podatke, vreme i oznake.

Ako menjaš font: promeni `@font-face` na vrhu CSS-a i promenljive `--pismo` / `--podaci`.
Novi font mora da ima srpsku ćirilicu; proveri kurziv na ćirilici.

## Šta je privremeno

- Priče u `podaci/atlas.js` su izmišljene, samo za izgled.
- Forma ne šalje ništa na server: na kraju samo pokaže potvrdu.
- Rezervacija naslova u formi pamti se samo u tvom brauzeru.
- Tekst na strani Misija je nacrt.

Kad završiš, vrati ceo folder kao ZIP, sa istim imenima fajlova i foldera.

## Uredništvo (admin), od verzije admin 1.0

Strane uredništva su u folderu `admin/` (adresa na sajtu: `krcadinac.com/21.33/admin/`):

- `admin/prijava.html`: prijava lozinkom. U prototipu prolazi svaka lozinka; „pogrešno“ pokazuje grešku, a tri puta zaredom zaključavanje.
- `admin/index.html`: priče u tri kartice: na čekanju, objavljene, odbijene (`?status=cekanje|objavljeno|odbijeno`), sa pretragom.
- `admin/prica.html?id=n13`: izmena jedne priče (naslov, zvuci, tekst sa pregledom, mesto na mapi, ime, link, beleška urednika) i promena statusa.
- `admin/zvuci.html`: leksikon zvukova: stanje svakog zvuka, dodavanje i uklanjanje, ukidanje rezervacija.

Pravila za izgled su ista kao za sajt:

- Izgled admina je u `css/admin.css`, koji se učitava posle `css/2133.css` i koristi iste promenljive. Kad menjaš `2133.css`, admin se menja zajedno sa sajtom; ono što je samo adminovo menjaj u `admin.css`.
- `data-*` atribute ne diraj. Zaglavlje uredništva je isto na sve tri unutrašnje strane, između komentara POČETAK i KRAJ.
- `js/admin-stanje.js` i `podaci/admin-primer.js` postoje samo u prototipu: glume server i čuvaju izmene u brauzeru. U podnožju admina je dugme „vrati primer-podatke“.

## Prototip i server (od verzije 10.1)

Isti HTML, CSS i JS rade i ovde (otvaranjem fajlova) i na serveru (Flask). Kad je stranica na serveru, šablon upisuje `window.ADRESE` sa pravim adresama, a JS tada šalje priče, rezervacije i akcije urednika na server. Bez toga JS radi kao prototip.

- `podaci/atlas.js`, `podaci/zvuci.js` i `podaci/admin-primer.js` postoje samo u prototipu; na serveru ih zamenjuju pravi podaci.
- U `zapisi.html` su dva nova elementa koja ne treba brisati: skriveno polje-zamka za botove (`name="adresa_sajta"`) i poruka o grešci pri slanju (`data-greska-slanja`).
- Forme u adminu imaju skrivena polja `csrf`, `cuje`, `dalje` i `akcija`: ne brisati ih.
