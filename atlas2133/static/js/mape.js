/* ============================================================
   21:33 — mape (Leaflet, bez podloge)
   Ceo svet kao obrisi (obale, jezera, reke, veliki gradovi),
   bivša Jugoslavija detaljnije; nazivi gradova i priče kao reči na koordinatama.
   Sve je iz Natural Earth-a; nema državnih granica.

   <div data-mapa-traka>  traka na vrhu stranice priče
   <div data-mapa-cela>   cela mapa (početna strana)
   Mape.osnova(el)        prazna mapa, koristi je i forma
   ============================================================ */
(function () {
  "use strict";

  function boja(el, ime, rezerva) {
    var v = getComputedStyle(el).getPropertyValue(ime);
    return (v && v.trim()) || rezerva;
  }

  function osnova(el, opcije) {
    opcije = opcije || {};
    var mapa = L.map(el, {
      zoomControl: true,
      scrollWheelZoom: !!opcije.tockic,   // na traci točkić skroluje stranicu, ne mapu
      attributionControl: false,          // bez natpisa „Leaflet“ u uglu
      zoomSnap: 0.25,
      minZoom: 2,
      maxZoom: 15,
      worldCopyJump: true,
      maxBounds: [[-80, -240], [86, 240]],
      maxBoundsViscosity: 0.8
    });

    // crtanje na platnu (canvas): brže kad je na mapi ceo svet
    var platno = L.canvas({ padding: 0.5 });
    var reka = boja(el, "--mapa-reka", "#555");
    var stilGrada = { renderer: platno, interactive: false, color: boja(el, "--mapa-obris-grada", "#444"), weight: 1, dashArray: "1 4",
                      fillColor: boja(el, "--mapa-ispuna-grada", "#f3ae00"), fillOpacity: 1 };
    var stilReke = { renderer: platno, interactive: false, color: reka, weight: 1.1, lineCap: "round", lineJoin: "round", fill: false };
    var stilJezera = { renderer: platno, interactive: false, color: reka, weight: 0.8,
                       fillColor: boja(el, "--mapa-voda", "#f2f2f2"), fillOpacity: 1 };
    // pozadina mape je voda; kopno se preko nje crta ispunom, bez linije (obala je posebna linija)
    var stilKopna = { renderer: platno, interactive: false, stroke: false,
                      fillColor: boja(el, "--mapa-kopno", "#fff"), fillOpacity: 1 };

    // ceo svet, krupno
    var svet = window.GEO_SVET;
    if (svet) {
      L.geoJSON(svet.kopno, { style: stilKopna }).addTo(mapa);
      if (window.GEO) L.geoJSON(window.GEO.kopno, { style: stilKopna }).addTo(mapa);
      L.geoJSON(svet.gradovi, { style: stilGrada }).addTo(mapa);
      L.geoJSON(svet.obale, { style: stilReke }).addTo(mapa);
      L.geoJSON(svet.jezera, { style: stilJezera }).addTo(mapa);
      L.geoJSON(svet.reke, { style: stilReke }).addTo(mapa);
    }
    // bivša Jugoslavija i okolina, detaljno
    var geo = window.GEO;
    L.geoJSON(geo.gradovi, { style: stilGrada }).addTo(mapa);
    L.geoJSON(geo.obale, { style: stilReke }).addTo(mapa);
    L.geoJSON(geo.jezera, { style: stilJezera }).addTo(mapa);
    L.geoJSON(geo.reke, { style: stilReke }).addTo(mapa);

    mapa._gradovi = [];
    window.Atlas.gradovi.forEach(function (g) {
      mapa._gradovi.push(L.marker([g.lat, g.lng], {
        interactive: false, keyboard: false,
        icon: L.divIcon({ className: "", html: '<span class="mapa-grad">' + g.ime + "</span>", iconSize: null, iconAnchor: [-6, -10] })
      }).addTo(mapa));
    });
    // posle svakog zuma: skloni natpise koji se preklapaju
    mapa.on("zoomend moveend", function () { razresiSudare(mapa, mapa._markeri || []); });
    setTimeout(function () { razresiSudare(mapa, mapa._markeri || []); }, 60);
    return mapa;
  }

  // oznaka priče: tačka je tačno na koordinatama, kartica se širi oko nje
  function oznaka(tag, klasa, zvuk, atributi) {
    return '<span class="sidro"><' + tag + ' class="mapa-zvuk' + (klasa ? " " + klasa : "") + '"' + (atributi || "") + ">" +
           '<span class="tacka"></span><span class="ime">' + zvuk + "</span></" + tag + "></span>";
  }
  function ikona(html) { return L.divIcon({ className: "", html: html, iconSize: [0, 0], iconAnchor: [0, 0] }); }

  function dodajPrice(mapa, trenutniId) {
    return mapa._markeri = window.Atlas.zapisi.map(function (z) {
      var m = L.marker([z.lat, z.lng], {
        zIndexOffset: z.id === trenutniId ? 1000 : 0,
        icon: ikona(oznaka("a", z.id === trenutniId ? "trenutni" : "", z.zvuk,
          ' href="' + window.Atlas.linkPrice(z) + '" title="' + z.zvuk + " · " + window.Atlas.mesto(z) + '"'))
      }).addTo(mapa);
      return { marker: m, zapis: z, ulaz: window.Atlas.kojeCuju(z.zvuk).length, trenutni: z.id === trenutniId };
    });
  }

  /* ---------- početna mapa: grupe ----------
     Priče koje su na ekranu preblizu jedna drugoj postaju krug sa brojem.
     Na prelaz mišem (na telefonu: na dodir) iz kruga iskoče sve reči, a svaka je link ka svojoj priči.
     Klik mišem na krug približi mapu. Vraća zauzeta mesta, da se imena gradova sklone. */
  function grupisi(mapa, markeri) {
    var BLIZU = 20;       // razmak u pikselima ispod koga se priče spajaju u grupu
    var okvir = mapa.getContainer().getBoundingClientRect();
    var zauzeto = [];
    if (!markeri.length || markeri.some(function (o) { return !o.marker.getElement(); })) return zauzeto;   // mapa se još otvara
    (mapa._grupe || []).forEach(function (g) { g.marker.remove(); });

    // spajanje: prvo najpovezanije priče, ostale im se pridružuju
    var grupe = [];
    markeri.slice().sort(function (a, b) { return b.ulaz - a.ulaz; }).forEach(function (o) {
      var t = mapa.latLngToContainerPoint(o.marker.getLatLng());
      var g = grupe.find(function (x) { return x.t.distanceTo(t) < BLIZU; });
      if (g) g.clanovi.push(o); else grupe.push({ t: t, clanovi: [o] });
    });
    var same = grupe.filter(function (g) { return g.clanovi.length === 1; });
    grupe = mapa._grupe = grupe.filter(function (g) { return g.clanovi.length > 1; });
    markeri.forEach(function (o) { o.marker.getElement().classList.remove("u-grupi"); });

    grupe.forEach(function (g) {
      g.clanovi.forEach(function (o) { o.marker.getElement().classList.add("u-grupi"); });
      g.granice = L.latLngBounds(g.clanovi.map(function (o) { return o.marker.getLatLng(); }));
      g.t = mapa.latLngToContainerPoint(g.granice.getCenter());
    });
    // dva kruga koja se dodiruju malo se razmaknu
    grupe.forEach(function (a, i) {
      grupe.slice(i + 1).forEach(function (b) {
        var d = a.t.distanceTo(b.t) || 1, fali = 31 - d;
        if (fali <= 0) return;
        var p = b.t.subtract(a.t).multiplyBy(fali / d / 2);
        a.t = a.t.subtract(p); b.t = b.t.add(p);
      });
    });

    grupe.forEach(function (g) {
      var imena = g.clanovi.map(function (o) { return o.zapis.zvuk; });
      g.marker = L.marker(mapa.containerPointToLatLng(g.t), {
        keyboard: false, riseOnHover: true, riseOffset: 5000, zIndexOffset: 1000,
        icon: ikona('<span class="sidro"><span class="mapa-grupa">' +
          '<button type="button" class="krug" aria-expanded="false" aria-label="Priče na ovom mestu: ' + imena.join(", ") + '">' + imena.length + "</button>" +
          '<span class="reci">' + g.clanovi.map(function (o) {
            return '<a href="' + window.Atlas.linkPrice(o.zapis) + '">' + window.Atlas.esc(o.zapis.zvuk) + "</a>";
          }).join("") + "</span></span></span>")
      }).addTo(mapa);
      g.el = g.marker.getElement().querySelector(".mapa-grupa");
      var krug = g.el.querySelector(".krug");
      L.DomEvent.on(krug, "click", function (e) {
        L.DomEvent.stop(e);
        var misem = e.detail > 0 && window.matchMedia("(hover: hover)").matches;
        if (misem && mapa.getZoom() < mapa.getMaxZoom()) { mapa.fitBounds(g.granice.pad(0.6), { maxZoom: 14 }); return; }
        var otvori = !g.el.classList.contains("otvorena");
        zatvoriGrupe(mapa);
        g.el.classList.toggle("otvorena", otvori);
        krug.setAttribute("aria-expanded", otvori);
        g.marker.setZIndexOffset(otvori ? 6000 : 1000);
      });
      var k = krug.getBoundingClientRect();
      zauzeto.push({ l: k.left - 2, t: k.top - 1, d: k.right + 2, b: k.bottom + 1 });
    });
    if (grupe.length && window.Pismo) window.Pismo.osvezi();

    // spisak reči ostaje unutar mape i iznad kartice na dnu
    var kartica = mapa.getContainer().querySelector(".mapa-info");
    var k = kartica && kartica.getBoundingClientRect();
    grupe.forEach(function (g) {
      var reci = g.el.querySelector(".reci"), w = reci.offsetWidth, h = reci.offsetHeight;
      var x = okvir.left + g.t.x, y = okvir.top + g.t.y;
      // desno od kruga; levo ako desno nema mesta ili bi spisak pokrio drugi krug
      var pokriva = function (a, b) {
        return grupe.some(function (n) { return n !== g && okvir.left + n.t.x + 14 > a && okvir.left + n.t.x - 14 < b && Math.abs(n.t.y - g.t.y) < h / 2 + 14; });
      };
      var desnoNe = x + w > okvir.right - 8, levoNe = x - w < okvir.left + 8;
      var levo = desnoNe || (pokriva(x + 18, x + w) && !levoNe && !pokriva(x - w, x - 18));
      var x1 = levo ? x - w : x, dno = okvir.bottom - 8;
      if (k && x1 < k.right && x1 + w > k.left) dno = Math.min(dno, k.top - 8);
      var gore = Math.max(okvir.top + 8, Math.min(y - h / 2, dno - h));
      g.el.classList.toggle("levo", levo);
      reci.style.top = (gore - y) + "px";
    });

    // pojedinačne priče: ime desno od tačke; ako tu nema mesta, levo; ako ni tu nema, samo tačka
    function kutija(a) {
      var t = a.querySelector(".tacka").getBoundingClientRect(), i = a.querySelector(".ime").getBoundingClientRect();
      return { l: Math.min(t.left, i.left) - 5, t: Math.min(t.top, i.top), d: Math.max(t.right, i.right) + 5, b: Math.max(t.bottom, i.bottom) };
    }
    function sudar(x) { return function (q) { return !(x.d < q.l || x.l > q.d || x.b < q.t || x.t > q.b); }; }
    same.forEach(function (g) {
      g.a = g.clanovi[0].marker.getElement().querySelector(".mapa-zvuk");
      g.a.classList.remove("samo-tacka", "levo");
      var r = g.a.querySelector(".tacka").getBoundingClientRect();
      g.tacka = { l: r.left - 3, t: r.top - 3, d: r.right + 3, b: r.bottom + 3 };
    });
    same.forEach(function (g) {
      var prepreke = zauzeto.concat(same.filter(function (x) { return x !== g; }).map(function (x) { return x.tacka; }));
      var x = kutija(g.a);
      if (prepreke.some(sudar(x))) {
        g.a.classList.add("levo"); x = kutija(g.a);
        if (x.l < okvir.left || prepreke.some(sudar(x))) { g.a.classList.remove("levo"); g.a.classList.add("samo-tacka"); x = g.tacka; }
      }
      zauzeto.push(x);
    });
    return zauzeto;
  }

  function zatvoriGrupe(mapa) {
    (mapa._grupe || []).forEach(function (g) {
      g.el.classList.remove("otvorena");
      g.el.querySelector(".krug").setAttribute("aria-expanded", "false");
      g.marker.setZIndexOffset(1000);
    });
  }

  /* Kad se natpisi preklapaju, manje povezane priče ostaju samo kao tačka;
     ime se vidi kad se zumira ili pređe mišem. */
  function razresiSudare(mapa, markeri) {
    var zauzeto = [];
    if (mapa._grupisi) zauzeto = grupisi(mapa, markeri);
    else markeri.slice().sort(function (a, b) {
      return (b.trenutni - a.trenutni) || (b.ulaz - a.ulaz);
    }).forEach(function (o) {
      var a = o.marker.getElement() && o.marker.getElement().querySelector(".mapa-zvuk");
      if (!a) return;
      a.classList.remove("samo-tacka");
      // za sudare se računa samo tačka i reč, ne providni okvir oko njih
      var t = a.querySelector(".tacka").getBoundingClientRect(), i = a.querySelector(".ime").getBoundingClientRect();
      var kutija = o.trenutni ? a.getBoundingClientRect() : null;
      kutija = kutija ? { l: kutija.left, t: kutija.top, d: kutija.right, b: kutija.bottom }
                      : { l: t.left - 6, t: Math.min(t.top, i.top) - 6, d: i.right + 6, b: Math.max(t.bottom, i.bottom) + 6 };
      var sudar = zauzeto.some(function (k) { return !(kutija.d < k.l || kutija.l > k.d || kutija.b < k.t || kutija.t > k.b); });
      if (sudar && !o.trenutni) {
        a.classList.add("samo-tacka");
        var r2 = a.querySelector(".tacka").getBoundingClientRect();
        zauzeto.push({ l: r2.left - 4, t: r2.top - 4, d: r2.right + 4, b: r2.bottom + 4 });
      } else {
        zauzeto.push(kutija);
      }
    });
    // nazivi gradova se sklanjaju ako bi prekrili priču ili drugi grad
    (mapa._gradovi || []).forEach(function (m) {
      var s = m.getElement() && m.getElement().querySelector(".mapa-grad");
      if (!s) return;
      s.classList.remove("sakriven");
      var r = s.getBoundingClientRect();
      var k = { l: r.left - 2, t: r.top - 2, d: r.right + 2, b: r.bottom + 2 };
      if (zauzeto.some(function (z) { return !(k.d < z.l || k.l > z.d || k.b < z.t || k.t > z.b); })) s.classList.add("sakriven");
      else zauzeto.push(k);
    });
  }

  function traka(el) {
    var id = el.getAttribute("data-zapis") || window.Atlas.trenutniId();
    var ova = window.Atlas.poId(id);
    if (!ova) return;
    var mapa = osnova(el);
    if (window.matchMedia("(pointer: coarse)").matches) mapa.dragging.disable();   // telefon: prst preko mape skroluje stranu (dva prsta zumiraju)
    var markeri = dodajPrice(mapa, id);
    var blizu = window.Atlas.zapisi.filter(function (z) { return window.Atlas.udaljenostKm(z, ova) < 15; });
    var okvir = L.latLngBounds(blizu.map(function (z) { return [z.lat, z.lng]; }));
    if (blizu.length > 1) mapa.fitBounds(okvir.pad(1.6), { maxZoom: 11.75 });
    else mapa.setView([ova.lat, ova.lng], 11);
  }

  function cela(el) {
    var mapa = osnova(el, { tockic: true });
    mapa._grupisi = true;                                        // bliske priče postaju krug sa brojem
    mapa.on("click", function () { zatvoriGrupe(mapa); });       // dodir van kruga zatvara spisak
    var markeri = dodajPrice(mapa, null);
    // početni pogled: Beograd u sredini, a levo se vidi i Istra (odzumiranjem se vidi ceo svet)
    var BEOGRAD = [44.8176, 20.4569];
    mapa.fitBounds([[BEOGRAD[0] - 2.2, 13.45], [BEOGRAD[0] + 2.2, 2 * BEOGRAD[1] - 13.45]]);
  }

  window.Mape = { osnova: osnova, oznaka: oznaka, ikona: ikona };

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll("[data-mapa-traka]").forEach(traka);
    document.querySelectorAll("[data-mapa-cela]").forEach(cela);
  });
})();
