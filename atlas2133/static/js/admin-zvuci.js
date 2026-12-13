/* ============================================================
   21:33 — ADMIN: leksikon zvukova (admin/zvuci.html)
   Stanje svakog zvuka, dodavanje novih, uklanjanje slobodnih
   i ukidanje rezervacija. U Flask verziji: leksikon.json i
   rezerve.json, a akcije su POST /21.33/admin/zvuci.
   ============================================================ */
(function () {
  "use strict";

  document.addEventListener("DOMContentLoaded", function () {
    var A = window.Atlas, S = window.AdminStanje, AD = window.Admin;
    var lista = document.querySelector("[data-zvuci]");
    if (!lista) return;

    var objavljene = S.poStatusu("objavljeno");

    function opis(zvuk) {
      var drzi = S.drziZvuk(zvuk), rez = S.rezervacija(zvuk);
      var cuju = objavljene.filter(function (p) { return p.cuje.indexOf(zvuk) !== -1; });
      var o = { zvuk: zvuk, cuju: cuju };
      if (drzi && drzi.status === "objavljeno") { o.stanje = "objavljeni"; o.oznaka = "ima priču"; o.p = drzi; }
      else if (drzi) { o.stanje = "cekanje"; o.oznaka = "priča na čekanju"; o.p = drzi; }
      else if (rez) {
        o.stanje = "rezervisani"; o.oznaka = "rezervisan";
        o.min = Math.max(1, Math.round((new Date(rez.do) - S.sada()) / 60000));
      }
      else if (cuju.length) { o.stanje = "traze-se"; o.oznaka = "traži se"; }
      else { o.stanje = "slobodni"; o.oznaka = "slobodan"; }
      return o;
    }

    var svi = S.stanje.leksikon.slice().sort(function (a, b) { return a.localeCompare(b, "sr"); }).map(opis);

    // filteri sa brojevima
    var filter = new URLSearchParams(location.search).get("filter") || "svi";
    document.querySelectorAll("[data-filter]").forEach(function (b) {
      var f = b.getAttribute("data-filter");
      var n = f === "svi" ? svi.length : svi.filter(function (o) { return o.stanje === f || (f === "slobodni" && o.stanje === "traze-se"); }).length;
      b.querySelector("[data-broj]").textContent = n;
      b.setAttribute("aria-pressed", f === filter);
      b.addEventListener("click", function () {
        filter = f;
        document.querySelectorAll("[data-filter]").forEach(function (x) { x.setAttribute("aria-pressed", x === b); });
        history.replaceState(null, "", location.pathname + (f === "svi" ? "" : "?filter=" + f));
        prikazi();
      });
    });

    function red(o) {
      var detalj = "", dugme = "";
      if (o.p) {
        detalj = '<a href="' + AD.url("admin_prica", o.p.id) + '">' +
          (o.p.broj && o.stanje === "objavljeni" ? "zapis " + A.broj(o.p.broj) + " · " : "") + A.esc(o.p.pise || "bez imena") + " →</a>";
      } else if (o.stanje === "rezervisani") {
        detalj = "neko upravo piše; ističe za " + o.min + " min";
        dugme = '<button type="button" class="veza-dugme" data-oslobodi="' + A.esc(o.zvuk) + '">ukini rezervaciju</button>';
      } else if (o.stanje === "slobodni") {
        dugme = '<button type="button" class="veza-dugme" data-ukloni="' + A.esc(o.zvuk) + '">ukloni iz leksikona</button>';
      }
      if (o.cuju.length) {
        detalj += (detalj ? '<br>' : "") + "čuje se u: " + o.cuju.map(function (p) {
          return '<a href="' + AD.url("admin_prica", p.id) + '">' + A.esc(p.zvuk) + "</a>";
        }).join(", ");
      }
      return '<li class="red-zvuka z-' + o.stanje + '">' +
        '<span class="z-ime">' + A.esc(o.zvuk) + "</span>" +
        '<span class="z-stanje"><span class="znacka">' + o.oznaka + "</span></span>" +
        '<span class="z-detalj">' + (detalj || "—") + "</span>" +
        '<span class="z-akcija">' + dugme + "</span></li>";
    }

    function prikazi() {
      var vidljivi = svi.filter(function (o) {
        return filter === "svi" || o.stanje === filter || (filter === "slobodni" && o.stanje === "traze-se");
      });
      lista.innerHTML = vidljivi.map(red).join("") || '<li class="prazno">Nijedan zvuk.</li>';
    }
    prikazi();

    lista.addEventListener("click", function (e) {
      var b = e.target.closest("[data-oslobodi], [data-ukloni]");
      if (!b) return;
      if (AD.server) {
        var osl = b.hasAttribute("data-oslobodi");
        return AD.posaljiFormu(location.pathname + location.search, {
          akcija: osl ? "oslobodi" : "ukloni", zvuk: b.getAttribute(osl ? "data-oslobodi" : "data-ukloni") });
      }
      if (b.hasAttribute("data-oslobodi")) {
        var z = b.getAttribute("data-oslobodi");
        S.stanje.rezerve = S.stanje.rezerve.filter(function (r) { return r.zvuk !== z; });
        S.sacuvaj(); AD.idiNa(AD.url("zvuci") + location.search, "rezervacija-oslobodjena");
      } else {
        var u = b.getAttribute("data-ukloni");
        S.stanje.leksikon.splice(S.stanje.leksikon.indexOf(u), 1);
        S.sacuvaj(); AD.idiNa(AD.url("zvuci") + location.search, "zvuk-uklonjen");
      }
    });

    // dodavanje novog zvuka
    var forma = document.querySelector("[data-novi-zvuk]");
    forma.addEventListener("submit", function (e) {
      var ulaz = forma.querySelector("[name=zvuk]"), greska = forma.querySelector("[data-greska]");
      var z = ulaz.value.trim().toLowerCase().replace(/\s+/g, " ");
      var g = !z ? "Upiši zvuk." :
        !/^[a-zčćšžđ]+( [a-zčćšžđ]+){0,2}$/.test(z) ? "Samo slova latinice, najviše tri reči." :
        z.length > 24 ? "Predugačko: najviše 24 slova." :
        S.stanje.leksikon.indexOf(z) !== -1 ? "„" + z + "“ je već u leksikonu." : "";
      if (g) { e.preventDefault(); greska.textContent = g; greska.hidden = false; ulaz.focus(); return; }
      if (AD.server) { ulaz.value = z; return; }        // forma ide pravo na server
      e.preventDefault();
      S.stanje.leksikon.push(z);
      S.sacuvaj(); AD.idiNa(AD.url("zvuci"), "zvuk-dodat");
    });
  });
})();
