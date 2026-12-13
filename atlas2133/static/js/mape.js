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

  /* Kad se natpisi preklapaju, manje povezane priče ostaju samo kao tačka;
     ime se vidi kad se zumira ili pređe mišem. */
  function razresiSudare(mapa, markeri) {
    var zauzeto = [];
    markeri.slice().sort(function (a, b) {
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
    var markeri = dodajPrice(mapa, id);
    var blizu = window.Atlas.zapisi.filter(function (z) { return window.Atlas.udaljenostKm(z, ova) < 15; });
    var okvir = L.latLngBounds(blizu.map(function (z) { return [z.lat, z.lng]; }));
    if (blizu.length > 1) mapa.fitBounds(okvir.pad(1.6), { maxZoom: 11.75 });
    else mapa.setView([ova.lat, ova.lng], 11);
  }

  function cela(el) {
    var mapa = osnova(el, { tockic: true });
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
