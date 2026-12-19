/* ============================================================
   21:33 — ADMIN: jedna priča (admin/prica.html?id=n13)
   Izmena svih polja, pregled uživo i promena statusa.
   Dugmad za status su obični submit-dugmići forme
   (name="akcija" value="objavi" …), pa ih u Flask verziji
   prima jedna ruta: POST /21.33/admin/prica/<id>.
   ============================================================ */
(function () {
  "use strict";

  document.addEventListener("DOMContentLoaded", function () {
    var A = window.Atlas, S = window.AdminStanje, AD = window.Admin;
    var forma = document.querySelector("[data-urednik]");
    if (!forma) return;
    function $(s) { return document.querySelector(s); }
    function polje(ime) { return forma.querySelector('[name="' + ime + '"]'); }

    // na serveru id upisuje šablon (ADRESE.id), u prototipu je u adresi (?id=n13)
    var id = (window.ADRESE && window.ADRESE.id) || new URLSearchParams(location.search).get("id");
    var p = S.poId(id) || (AD.server ? null : S.poStatusu("cekanje")[0] || S.stanje.price[0]);
    if (!p) { location.href = AD.url("lista") + "?poruka=nema-price"; return; }
    var izvor = JSON.stringify(p);
    var nacrt = JSON.parse(izvor);              // ovo se menja dok urednik kuca
    var st = AD.STATUSI[p.status];

    document.title = p.zvuk + " · uredništvo · 21:33";

    /* ---------- navigacija: nazad na listu, prethodna, sledeća ---------- */
    var istog = S.poStatusu(p.status).slice().sort(function (a, b) {
      if (p.status === "objavljeno") return (b.broj || 0) - (a.broj || 0);
      return a.primljeno < b.primljeno ? -1 : 1;
    });
    var i = istog.indexOf(p);
    $("[data-nazad]").href = AD.url("lista") + "?status=" + p.status;
    $("[data-nazad]").textContent = "← " + st.ime;
    function nav(sel, z, tekst) {
      var a = $(sel);
      if (z) { a.href = AD.url("admin_prica", z.id); a.innerHTML = tekst.replace("%", A.esc(z.zvuk)); }
      else a.hidden = true;
    }
    nav("[data-prethodna]", istog[i - 1], "← %");
    nav("[data-sledeca]", istog[i + 1], "% →");
    $("[data-pozicija]").textContent = (i + 1) + " od " + istog.length + " · " + st.jednina;

    /* ---------- leva margina: podaci o priči ---------- */
    function meta() {
      var html =
        "<dt>STATUS</dt><dd><span class=\"status-oznaka s-" + p.status + "\">" + st.jednina + "</span></dd>" +
        "<dt>ZAPIS</dt><dd>" + (p.broj ? A.broj(p.broj) : "dobija broj kad se objavi") + "</dd>" +
        "<dt>PRIMLJENO</dt><dd>" + AD.datum(p.primljeno) + "</dd>" +
        (p.objavljeno ? "<dt>OBJAVLJENO</dt><dd>" + AD.datum(p.objavljeno) + "</dd>" : "") +
        "<dt>IZMENJENO</dt><dd>" + (p.izmenjeno ? AD.datum(p.izmenjeno) : "nije menjano") + "</dd>" +
        "<dt>ID</dt><dd>" + A.esc(p.id) + "</dd>" +
        (p.status === "objavljeno" ? '<dt>NA SAJTU</dt><dd><a href="' + AD.url("sajt_prica", p.id) + '" target="_blank">otvori priču 🡥</a></dd>' : "");
      $("[data-meta]").innerHTML = html;
    }
    meta();

    /* ---------- 01 naslov: zvuk iz leksikona ---------- */
    var sel = polje("zvuk");
    var moguci = S.stanje.leksikon.slice().sort(function (a, b) { return a.localeCompare(b, "sr"); });
    if (p.zvuk && moguci.indexOf(p.zvuk) === -1) moguci.unshift(p.zvuk);
    sel.innerHTML = moguci.map(function (z) {
      var drzi = S.drziZvuk(z, p.id), rez = S.rezervacija(z);
      var zauzet = (drzi || rez) && z !== p.zvuk;
      var opis = drzi ? (drzi.status === "objavljeno" ? " · ima priču" : " · na čekanju") : rez ? " · rezervisan" : "";
      return '<option value="' + A.esc(z) + '"' + (zauzet ? " disabled" : "") + (z === p.zvuk ? " selected" : "") + ">" +
             A.esc(z) + (z === p.zvuk && drzi ? " · ZAUZET" : opis) + "</option>";
    }).join("");

    /* ---------- 02 zvuci koji se čuju: naslovi objavljenih priča ---------- */
    var cipovi = $("[data-cuje]");
    var naslovi = S.poStatusu("objavljeno").map(function (z) { return z.zvuk; });
    p.cuje.forEach(function (c) { if (naslovi.indexOf(c) === -1) naslovi.push(c); }); // i zvuci bez priče
    naslovi.sort(function (a, b) { return a.localeCompare(b, "sr"); });
    function crtajCipove() {
      cipovi.innerHTML = naslovi.filter(function (z) { return z !== nacrt.zvuk; }).map(function (z) {
        var bezPrice = !S.poStatusu("objavljeno").some(function (x) { return x.zvuk === z; });
        return '<button type="button" class="cip' + (bezPrice ? " bez-price" : "") + '" data-zvuk="' + A.esc(z) + '" aria-pressed="' +
               (nacrt.cuje.indexOf(z) !== -1) + '"' + (bezPrice ? ' title="Ovaj zvuk još nema objavljenu priču"' : "") + ">" + A.esc(z) + "</button>";
      }).join("");
    }
    cipovi.addEventListener("click", function (e) {
      var b = e.target.closest("[data-zvuk]");
      if (!b) return;
      var z = b.getAttribute("data-zvuk"), k = nacrt.cuje.indexOf(z);
      if (k === -1) nacrt.cuje.push(z); else nacrt.cuje.splice(k, 1);
      b.setAttribute("aria-pressed", k === -1);
      osvezi();
    });

    /* ---------- popuni polja ---------- */
    ["tekst", "grad", "kraj", "pise", "link", "beleska"].forEach(function (k) { polje(k).value = p[k] || ""; });
    polje("lat").value = isFinite(p.lat) && p.lat !== null ? p.lat : "";
    polje("lng").value = isFinite(p.lng) && p.lng !== null ? p.lng : "";

    /* ---------- 04 mesto: mapa sa tačkom koja se pomera ---------- */
    var mapa = window.Mape.osnova($("[data-mapa-urednik]"), { tockic: true });
    var pin = null;
    function postaviPin(lat, lng, centriraj) {
      var ikona = window.Mape.ikona(window.Mape.oznaka("span", "trenutni", A.esc(nacrt.zvuk || "priča")));
      if (pin) pin.setLatLng([lat, lng]).setIcon(ikona);
      else pin = L.marker([lat, lng], { icon: ikona, draggable: true }).addTo(mapa)
        .on("dragend", function () {
          var t = pin.getLatLng();
          polje("lat").value = t.lat.toFixed(5); polje("lng").value = t.lng.toFixed(5);
          osvezi();
        });
      if (centriraj) mapa.setView([lat, lng], 10);
    }
    if (isFinite(p.lat) && p.lat !== null) postaviPin(p.lat, p.lng, true);
    else mapa.setView([44.2, 20.8], 7);
    mapa.on("click", function (e) {
      polje("lat").value = e.latlng.lat.toFixed(5); polje("lng").value = e.latlng.lng.toFixed(5);
      osvezi();
    });

    /* ---------- 03 tekst: ponovo poveži zvuke ---------- */
    $("[data-povezi]").addEventListener("click", function () {
      polje("tekst").value = A.oznaciZvuke(AD.bezOznaka(polje("tekst").value), nacrt.cuje);
      osvezi();
    });

    /* ---------- sve što se menja dok urednik kuca ---------- */
    function procitaj() {
      nacrt.zvuk = sel.value;
      ["tekst", "grad", "kraj", "pise", "link", "beleska"].forEach(function (k) {
        var v = polje(k).value.trim();
        if (v) nacrt[k] = k === "tekst" ? polje(k).value.replace(/\s+$/, "") : v; else delete nacrt[k];
      });
      var lat = parseFloat(polje("lat").value.replace(",", ".")), lng = parseFloat(polje("lng").value.replace(",", "."));
      nacrt.lat = isFinite(lat) ? lat : null; nacrt.lng = isFinite(lng) ? lng : null;
    }

    var akcije = $("[data-akcije]");
    function osvezi() {
      procitaj();
      $("[data-naslov]").textContent = nacrt.zvuk ? nacrt.zvuk.charAt(0).toUpperCase() + nacrt.zvuk.slice(1) : "Bez naslova";

      // pregled kao na sajtu
      var pregled = $("[data-pregled]");
      pregled.innerHTML = '<div class="pregled-naslov">PREGLED, KAO NA SAJTU</div><div class="tekst-price knjizevni-tekst">' +
        A.renderujTekst(nacrt.tekst || "") + "</div>";

      // pravila
      $("[data-pravila]").innerHTML = AD.proveri(nacrt).map(function (x) {
        return '<li data-pravilo="' + x.kljuc + '" class="' + (x.ok ? "ispunjeno" : "neispunjeno") + '"><span class="znak"></span><span>' + A.esc(x.naslov) +
               (x.detalj ? '<span class="detalj">' + A.esc(x.detalj) + "</span>" : "") + "</span></li>";
      }).join("");

      if (isFinite(nacrt.lat) && nacrt.lat !== null) postaviPin(nacrt.lat, nacrt.lng, false);

      var promena = JSON.stringify(nacrt) !== JSON.stringify(normalizuj(JSON.parse(izvor)));
      $("[data-nesacuvano]").hidden = !promena;
      document.body.classList.toggle("ima-izmena", promena);
    }
    // isti oblik kao nacrt, da poređenje ne javlja lažne izmene
    function normalizuj(x) {
      ["tekst", "grad", "kraj", "pise", "link", "beleska"].forEach(function (k) { if (!x[k]) delete x[k]; });
      if (x.tekst) x.tekst = x.tekst.replace(/\s+$/, "");
      return x;
    }
    nacrt = normalizuj(nacrt);
    forma.addEventListener("input", osvezi);
    // dugmad zvukova se crtaju ponovo samo kad se promeni naslov (inače bi se izgubio klik)
    forma.addEventListener("change", function (e) { if (e.target === sel) crtajCipove(); osvezi(); });

    /* ---------- dugmad za status ---------- */
    var DUGMAD = {
      cekanje: [["objavi", "Objavi priču", "glavno"], ["sacuvaj", "Sačuvaj izmene", ""], ["odbij", "Odbij", "tiho"]],
      objavljeno: [["sacuvaj", "Sačuvaj izmene", "glavno"], ["na-cekanje", "Skloni sa sajta (na čekanje)", ""], ["odbij", "Odbij", "tiho"]],
      odbijeno: [["na-cekanje", "Vrati na čekanje", "glavno"], ["sacuvaj", "Sačuvaj izmene", ""]]
    };
    var OPIS = {
      cekanje: "Na sajtu se još ne vidi. Kad je objaviš, dobija broj zapisa i pojavljuje se na mapi i u mreži.",
      objavljeno: "Vidi se na mapi i u mreži. Izmene su na sajtu odmah posle čuvanja.",
      odbijeno: "Ne vidi se na sajtu, a njen zvuk je slobodan. Čuva se u folderu odbijeno/."
    };
    $("[data-status-ime]").textContent = st.jednina.charAt(0).toUpperCase() + st.jednina.slice(1);
    $("[data-status-ime]").className = "s-" + p.status;
    $("[data-status-opis]").textContent = OPIS[p.status];
    akcije.innerHTML = DUGMAD[p.status].map(function (d) {
      return '<button type="submit" form="urednik" name="akcija" value="' + d[0] + '" class="' +
             (d[2] === "glavno" ? "dugme" : "dugme-okvir" + (d[2] === "tiho" ? " tiho" : "")) + '">' + d[1] + "</button>";
    }).join("");
    if (p.status === "odbijeno") {
      akcije.insertAdjacentHTML("beforeend",
        '<div class="brisanje"><label><input type="checkbox" form="urednik" name="potvrda" value="da" data-potvrda> Razumem: priča se briše zauvek i ne može da se vrati.</label>' +
        '<button type="submit" form="urednik" name="akcija" value="obrisi" class="dugme-okvir opasno" data-obrisi disabled>Obriši zauvek</button></div>');
      $("[data-potvrda]").addEventListener("change", function () { $("[data-obrisi]").disabled = !this.checked; });
    }

    /* ---------- slanje (u prototipu: upis u localStorage) ---------- */
    function slug(z) {
      var s = A.bezKvacica(z).replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") || "prica";
      var k = s, n = 2;
      while (S.stanje.price.some(function (x) { return x.id === k && x !== p; })) k = s + "-" + n++;
      return k;
    }

    forma.addEventListener("submit", function (e) {
      var akcija = e.submitter ? e.submitter.value : "sacuvaj";
      procitaj();
      var bio = p.status;

      if (AD.server) {
        // na serveru: forma ide na Flask; zvuci koji se čuju idu kao skriveno polje
        if ((akcija === "objavi" || akcija === "na-cekanje") && S.drziZvuk(nacrt.zvuk, p.id)) {
          e.preventDefault(); return AD.poruka("zauzet", true);
        }
        polje("cuje").value = JSON.stringify(nacrt.cuje);
        return;
      }
      e.preventDefault();

      if (akcija === "obrisi") {
        S.stanje.price.splice(S.stanje.price.indexOf(p), 1);
        S.sacuvaj();
        return AD.idiNa(AD.url("lista") + "?status=odbijeno", "obrisano");
      }
      if ((akcija === "objavi" || akcija === "na-cekanje") && S.drziZvuk(nacrt.zvuk, p.id)) {
        return AD.poruka("zauzet", true);
      }

      // prepiši polja iz nacrta
      Object.keys(p).forEach(function (k) {
        if (["id", "status", "broj", "primljeno", "objavljeno", "izmenjeno"].indexOf(k) === -1) delete p[k];
      });
      Object.keys(nacrt).forEach(function (k) {
        if (["id", "status", "broj", "primljeno", "objavljeno", "izmenjeno"].indexOf(k) === -1) p[k] = nacrt[k];
      });
      p.izmenjeno = S.iso(S.sada());

      var kljuc = "sacuvano";
      if (akcija === "objavi") {
        p.status = "objavljeno";
        if (!p.broj) p.broj = S.sledeciBroj();
        p.objavljeno = S.iso(S.sada());
        if (/^n\d+$/.test(p.id)) p.id = slug(p.zvuk);       // javna adresa: prica.html?id=truba
        S.stanje.rezerve = S.stanje.rezerve.filter(function (r) { return r.zvuk !== p.zvuk; });
        kljuc = "objavljeno";
      } else if (akcija === "na-cekanje") {
        p.status = "cekanje"; delete p.objavljeno; kljuc = "na-cekanju";
      } else if (akcija === "odbij") {
        p.status = "odbijeno"; delete p.objavljeno; kljuc = "odbijeno";
      }
      S.sacuvaj();

      if (akcija === "objavi" || akcija === "odbij") return AD.idiNa(AD.url("lista") + "?status=" + bio, kljuc);
      AD.idiNa(AD.url("admin_prica", p.id), kljuc);
    });

    crtajCipove();
    osvezi();
  });
})();
