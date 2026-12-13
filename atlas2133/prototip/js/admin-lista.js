/* ============================================================
   21:33 — ADMIN: lista priča (admin/index.html?status=cekanje)
   Tri kartice: na čekanju, objavljene, odbijene.
   U Flask verziji listu ispisuje šablon; JS ostaje samo za pretragu.
   ============================================================ */
(function () {
  "use strict";

  document.addEventListener("DOMContentLoaded", function () {
    var A = window.Atlas, S = window.AdminStanje, AD = window.Admin;
    var lista = document.querySelector("[data-lista]");
    if (!lista) return;

    var q = new URLSearchParams(location.search);
    var status = AD.STATUSI[q.get("status")] ? q.get("status") : "cekanje";

    // kartice sa brojevima
    document.querySelectorAll("[data-kartica]").forEach(function (a) {
      var st = a.getAttribute("data-kartica");
      a.querySelector("[data-broj]").textContent = S.poStatusu(st).length;
      if (st === status) { a.classList.add("aktivno"); a.setAttribute("aria-current", "page"); }
    });

    var OPIS = {
      cekanje: "Priče koje su stigle preko forme i čekaju da ih pročitaš. Na sajtu se ne vide. Najstarija je prva.",
      objavljeno: "Priče koje su na mapi i u mreži. I njih možeš da ispraviš ili skloniš sa sajta.",
      odbijeno: "Priče koje nisu objavljene. Čuvaju se ovde (u folderu odbijeno/), pa svaku možeš da vratiš na čekanje ili da je obrišeš zauvek."
    };
    document.querySelector("[data-opis]").textContent = OPIS[status];

    var price = S.poStatusu(status).slice().sort(function (a, b) {
      if (status === "cekanje") return a.primljeno < b.primljeno ? -1 : 1;
      if (status === "objavljeno") return (b.broj || 0) - (a.broj || 0);
      return (b.izmenjeno || b.primljeno) < (a.izmenjeno || a.primljeno) ? -1 : 1;
    });

    function red(p) {
      var pravila = AD.proveri(p);
      var lose = pravila.filter(function (x) { return !x.ok; });
      var provera = lose.length
        ? '<span class="znacka upozorenje" title="' + A.esc(lose.map(function (x) { return x.naslov + (x.detalj ? ": " + x.detalj : ""); }).join("\n")) + '">' +
            lose.length + (lose.length === 1 ? " napomena" : lose.length < 5 ? " napomene" : " napomena") + "</span>" +
          '<span class="koje-napomene">' + A.esc(lose.map(function (x) { return x.detalj || x.naslov; }).join(" · ")) + "</span>"
        : '<span class="znacka u-redu">pravila ispunjena</span>';
      var levo = status === "objavljeno" ? "ZAPIS " + A.broj(p.broj) : AD.datum(p.primljeno);
      var dodatak = status === "odbijeno" && p.beleska ? '<span class="beleska">' + A.esc(p.beleska) + "</span>" : "";
      return '<li><a class="red-price" href="' + AD.url("admin_prica", p.id) + '">' +
        '<span class="k-vreme">' + levo + "</span>" +
        '<span class="k-naslov"><b>' + A.esc(p.zvuk) + "</b>" +
          '<span class="mesto">' + A.esc(A.mesto(p) || A.koordinate(p.lat, p.lng)) + "</span></span>" +
        '<span class="k-pise">' + A.esc(p.pise || "—") + "</span>" +
        '<span class="k-reci">' + AD.reci(AD.brojReci(p.tekst)) + "</span>" +
        '<span class="k-provera">' + provera + dodatak + "</span>" +
        '<span class="k-strelica" aria-hidden="true">→</span>' +
        "</a></li>";
    }

    var pretraga = document.querySelector("[data-pretraga]");
    function prikazi() {
      var t = A.bezKvacica((pretraga && pretraga.value || "").trim());
      var vidljive = price.filter(function (p) {
        if (!t) return true;
        return A.bezKvacica([p.zvuk, p.pise, p.grad, p.kraj, AD.bezOznaka(p.tekst)].join(" ")).indexOf(t) !== -1;
      });
      lista.innerHTML = vidljive.map(red).join("") ||
        '<li class="prazno">' + (t ? "Nijedna priča ne odgovara pretrazi." :
          status === "cekanje" ? "Nijedna priča ne čeka. Sve je pročitano." : "Ovde još nema priča.") + "</li>";
    }
    if (pretraga) pretraga.addEventListener("input", prikazi);
    prikazi();
  });
})();
