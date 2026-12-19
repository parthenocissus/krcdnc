/* ============================================================
   21:33 — stranica jedne priče (prica.html?id=…)
   U prototipu se sve popunjava iz podaci/atlas.js.
   Kasnije će Flask ovo upisati direktno u HTML, a JS ostaje
   samo za liste koje se računaju.
   ============================================================ */
(function () {
  "use strict";

  document.addEventListener("DOMContentLoaded", function () {
    var A = window.Atlas;
    var z = A.poId(A.trenutniId());
    var koren = document.querySelector("[data-prica]");
    if (!koren) return;
    if (!z) { koren.innerHTML = '<article><h1 class="naslov-price">Nema te priče</h1></article>'; return; }

    var naslov = z.zvuk.charAt(0).toUpperCase() + z.zvuk.slice(1);
    document.title = naslov + " · 21:33";

    function popuni(ime, html) {
      var el = koren.querySelector('[data-polje="' + ime + '"]');
      if (el) el.innerHTML = html;
    }

    popuni("broj", "ZAPIS " + A.broj(z.broj));
    popuni("mesto", A.esc(A.mesto(z)));
    popuni("koordinate", A.koordinate(z.lat, z.lng));
    popuni("pise", z.link
      ? '<a href="' + A.esc(z.link) + '" target="_blank" rel="noopener nofollow ugc">' + A.esc(z.pise) + "</a>"
      : A.esc(z.pise));
    popuni("zvuk", A.esc(z.zvuk));
    popuni("naslov", A.esc(naslov));
    popuni("tekst", A.renderujTekst(z.tekst));

    // Odavde se čuje
    popuni("odavde", z.cuje.map(function (zvuk) {
      var cilj = A.poZvuku(zvuk);
      return cilj
        ? '<li><a href="' + A.linkPrice(cilj) + '">' + A.esc(zvuk) + "</a></li>"
        : '<li><a class="buduci" href="' + A.linkZapisi(zvuk) + '" title="Ovaj zvuk još nema svoju priču. Napiši je!">' + A.esc(zvuk) + "</a></li>";
    }).join(""));

    // Ovu priču čuju
    var cuju = A.kojeCuju(z.zvuk);
    popuni("cuju", cuju.length
      ? cuju.map(function (p) { return '<li><a href="' + A.linkPrice(p) + '">' + A.esc(p.zvuk) + "</a></li>"; }).join("")
      : '<li class="prazno">Ovaj zvuk se još ne čuje ni u jednoj drugoj priči.</li>');

    // Ostali zapisi iz grada (u krugu od 15 km)
    var gen = A.genitiv(z.grad);
    popuni("ostali-naslov", gen ? "Ostali zapisi iz " + A.esc(gen) : "Ostali zapisi iz okoline");
    var blizu = A.zapisi
      .filter(function (p) { return p.id !== z.id; })
      .map(function (p) { return { p: p, d: A.udaljenostKm(z, p) }; })
      .filter(function (x) { return x.d < 15; })
      .sort(function (a, b) { return a.d - b.d; });
    popuni("ostali", blizu.length
      ? blizu.map(function (x) {
          // grad već piše u naslovu liste: u redu ostaje samo deo grada, a ceo naziv samo ako je mesto drugo
          var gde = (x.p.grad === z.grad && x.p.kraj) ? x.p.kraj : A.mesto(x.p);
          return '<li><a href="' + A.linkPrice(x.p) + '">' + A.esc(x.p.zvuk) + "</a>" +
                 '<span class="km" title="udaljenost odavde">' + A.km(x.d) + "</span>" +
                 (gde ? '<span class="mesto">' + A.esc(gde) + "</span>" : "") + "</li>";
        }).join("")
      : '<li class="prazno">Odavde je za sada samo ovaj zapis.</li>');

    // oznaka na mapi
    var oznaka = document.querySelector("[data-polje='koordinate-mapa']");
    if (oznaka) oznaka.textContent = A.koordinate(z.lat, z.lng);
  });
})();
