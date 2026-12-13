/* ============================================================
   21:33 — ADMIN: zajedničko za sve strane uredništva
   prijava, odjava, poruke posle akcije, datumi, provera pravila.
   U Flask verziji prijavu i poruke radi server (session, flash);
   provera pravila ostaje i ovde, da se vidi dok urednik kuca.
   ============================================================ */
(function () {
  "use strict";

  var PRIJAVA = "2133-admin-prijavljen";
  var SERVER = !!(window.ADRESE && window.ADRESE.server);

  /* Adrese: u prototipu HTML fajlovi u folderu admin/, na serveru
     window.ADRESE iz Flask šablona (npr. admin_prica: "/21.33/admin/prica/{id}/"). */
  var PROTOTIP = { lista: "index.html", admin_prica: "prica.html?id={id}", zvuci: "zvuci.html",
                   prijava: "prijava.html", sajt_prica: "../prica.html?id={id}" };
  function url(ime, id) {
    var a = (window.ADRESE && window.ADRESE[ime]) || PROTOTIP[ime] || ime;
    return a.replace("{id}", encodeURIComponent(id == null ? "" : id));
  }

  // na serveru: akcija je obična POST forma sa CSRF ključem
  function posaljiFormu(adresa, polja) {
    var f = document.createElement("form");
    f.method = "post"; f.action = adresa;
    polja.csrf = window.ADRESE.csrf;
    Object.keys(polja).forEach(function (k) {
      var i = document.createElement("input");
      i.type = "hidden"; i.name = k; i.value = polja[k];
      f.appendChild(i);
    });
    document.body.appendChild(f);
    f.submit();
  }

  function prijavljen() {
    // u prototipu prijava traje 12 sati (u Flasku: kolačić sesije)
    try { return Number(localStorage.getItem(PRIJAVA)) > Date.now(); } catch (e) { return true; }
  }
  function strana() { return location.pathname.split("/").pop() || "index.html"; }
  function adresaBezPoruke(q) { return location.pathname + (q.toString() ? "?" + q : ""); }

  // strane uredništva traže prijavu (na serveru to proverava Flask)
  if (!SERVER && document.documentElement.hasAttribute("data-admin") && !prijavljen()) {
    location.replace(url("prijava") + "?dalje=" + encodeURIComponent(strana() + location.search));
    return;
  }

  /* ---------- poruke posle akcije (u Flasku: flash) ---------- */
  var PORUKE = {
    "sacuvano": "Izmene su sačuvane.",
    "objavljeno": "Priča je objavljena. Sad je na mapi i u mreži.",
    "na-cekanju": "Priča je vraćena na čekanje i sklonjena sa sajta.",
    "odbijeno": "Priča je odbijena. Njen zvuk je ponovo slobodan.",
    "obrisano": "Priča je obrisana zauvek.",
    "zvuk-dodat": "Zvuk je dodat u leksikon.",
    "zvuk-uklonjen": "Zvuk je uklonjen iz leksikona.",
    "rezervacija-oslobodjena": "Rezervacija je ukinuta. Zvuk je ponovo slobodan.",
    "dobrodoslica": "Dobro došao u uredništvo.",
    "zauzet": "Ne može: taj zvuk već ima priču. Promeni naslov pa pokušaj ponovo.",
    "nema-price": "Te priče nema. Možda je obrisana.",
    "nema-potvrde": "Za brisanje prvo štikliraj potvrdu.",
    "los-zvuk": "Taj zvuk ne može da se doda: samo slova latinice, najviše tri reči, i ne sme već postojati.",
    "istekla-sesija": "Forma je istekla (ili je otvorena u drugom prozoru). Pokušaj ponovo.",
    "pogresna": "Lozinka nije tačna. Pokušaj ponovo.",
    "zakljucano": "Previše pokušaja. Prijava je zaključana na 10 minuta.",
    "nije-podeseno": "Lozinka još nije podešena na serveru (vidi uputstvo: python -m atlas2133.lozinka).",
    "odjava": "Odjavljen si."
  };
  var GRESKE = ["zauzet", "nema-price", "nema-potvrde", "los-zvuk", "istekla-sesija", "pogresna", "zakljucano", "nije-podeseno"];
  function poruka(kljuc, greska) {
    var el = document.querySelector("[data-poruka]");
    if (!el || !kljuc) return;
    el.textContent = PORUKE[kljuc] || kljuc;
    el.classList.toggle("greska", !!greska || GRESKE.indexOf(kljuc) !== -1);
    el.hidden = false;
  }
  function idiNa(url, kljuc) {
    location.href = url + (kljuc ? (url.indexOf("?") === -1 ? "?" : "&") + "poruka=" + kljuc : "");
  }

  /* ---------- datumi i brojevi ---------- */
  function datum(s, kratko) {
    if (!s) return "—";
    var d = new Date(s);
    function n(x) { return (x < 10 ? "0" : "") + x; }
    var dan = d.getDate() + ". " + (d.getMonth() + 1) + ". " + (kratko ? "" : d.getFullYear() + ". ");
    return dan.trim() + " · " + n(d.getHours()) + ":" + n(d.getMinutes());
  }
  var MARKUP = /\[\[([^\]|]+?)(?:\|([^\]]+?))?\]\]/g;
  function bezOznaka(tekst) { return (tekst || "").replace(MARKUP, "$1"); }
  function brojReci(tekst) { var m = bezOznaka(tekst).match(/[^\s]+/g); return m ? m.length : 0; }
  function reci(n) {
    var d = n % 10, s = n % 100;
    return n + " " + (d === 1 && s !== 11 ? "reč" : (d >= 2 && d <= 4 && (s < 12 || s > 14)) ? "reči" : "reči");
  }

  /* ---------- pravila (ista kao u formi za slanje) ----------
     Urednik može da objavi i priču koja ih ne ispunjava:
     ovo je samo podsetnik. */
  function proveri(p) {
    var A = window.Atlas, S = window.AdminStanje;
    var plain = A.uLatinicu(bezOznaka(p.tekst));
    var out = [];

    var uLeksikonu = S.stanje.leksikon.indexOf(p.zvuk) !== -1;
    var drzi = S.drziZvuk(p.zvuk, p.id);
    out.push({ kljuc: "naslov", ok: !!p.zvuk && uLeksikonu && !drzi, naslov: "Naslov je slobodan zvuk iz leksikona",
      detalj: !p.zvuk ? "nema naslova" : !uLeksikonu ? "„" + p.zvuk + "“ nije u leksikonu" :
        drzi ? "„" + p.zvuk + "“ već ima priču (" + (drzi.status === "objavljeno" ? "objavljena" : "na čekanju") + ")" : p.zvuk });

    out.push({ kljuc: "zvuci", ok: p.cuje.length > 0, naslov: "Izabran je bar jedan zvuk",
      detalj: p.cuje.length ? p.cuje.join(", ") : "nijedan" });

    var pomenuti = [], nema = [];
    p.cuje.forEach(function (c) {
      var linkovan = (p.tekst || "").indexOf("|" + c + "]]") !== -1 || (p.tekst || "").indexOf("[[" + c + "]]") !== -1;
      (linkovan || A.nadjiZvuk(plain, c) ? pomenuti : nema).push(c);
    });
    out.push({ kljuc: "pominje", ok: pomenuti.length > 0, naslov: "Taj zvuk se pominje u priči",
      detalj: !p.cuje.length ? "" : nema.length ? (pomenuti.length ? "bez linka: " : "ne pominje se: ") + nema.join(", ") : "svi se pominju" });

    out.push({ kljuc: "vreme", ok: A.imaVreme(plain), naslov: "21:33 u bar jednom pasusu",
      detalj: A.imaVreme(plain) ? "" : "nema 21:33 ni 21.33" });

    var n = brojReci(p.tekst);
    out.push({ kljuc: "duzina", ok: n >= 5 && n <= 2000, naslov: "Dužina priče", detalj: reci(n) + " (od 5 do 2000)" });

    var mestoOk = isFinite(p.lat) && isFinite(p.lng) && p.lat !== null && Math.abs(p.lat) <= 90 && Math.abs(p.lng) <= 180;
    out.push({ kljuc: "mesto", ok: mestoOk, naslov: "Mesto na mapi", detalj: mestoOk ? A.mesto(p) || A.koordinate(p.lat, p.lng) : "nema koordinata" });

    out.push({ kljuc: "ime", ok: !!(p.pise && p.pise.trim()), naslov: "Ime ili nadimak", detalj: p.pise || "prazno" });
    return out;
  }

  var STATUSI = {
    cekanje: { ime: "Na čekanju", jednina: "na čekanju" },
    objavljeno: { ime: "Objavljene", jednina: "objavljena" },
    odbijeno: { ime: "Odbijene", jednina: "odbijena" }
  };

  document.addEventListener("DOMContentLoaded", function () {
    var q = new URLSearchParams(location.search);

    // poruka iz adrese (?poruka=sacuvano), pa je skloni iz adrese
    if (q.get("poruka")) {
      poruka(q.get("poruka"));
      q.delete("poruka");
      history.replaceState(null, "", adresaBezPoruke(q));
    }
    // CSRF ključ za sve forme na serveru
    if (SERVER) document.querySelectorAll('input[name="csrf"]').forEach(function (i) { i.value = window.ADRESE.csrf; });
    // u prototipu nema servera: sakrij šta je samo za server, i obrnuto
    document.querySelectorAll(SERVER ? "[data-samo-prototip]" : "[data-samo-server]").forEach(function (el) { el.hidden = true; });

    /* ---------- prijava ---------- */
    var forma = document.querySelector("[data-prijava]");
    if (forma) {
      if (q.get("odjava")) poruka("odjava");
      if (q.get("greska")) {
        var g0 = forma.querySelector("[data-greska]");
        g0.textContent = PORUKE[q.get("greska")] || q.get("greska"); g0.hidden = false;
      }
      if (q.get("dalje")) { var d = forma.querySelector('input[name="dalje"]'); if (d) d.value = q.get("dalje"); }
      var polje = forma.querySelector("[name=lozinka]");
      var greska = forma.querySelector("[data-greska]");
      var pokusaji = 0;
      forma.querySelector("[data-prikazi]").addEventListener("click", function () {
        var vidi = polje.type === "password";
        polje.type = vidi ? "text" : "password";
        this.textContent = vidi ? "sakrij" : "prikaži";
        this.setAttribute("aria-pressed", vidi);
        polje.focus();
      });
      forma.addEventListener("submit", function (e) {
        var l = polje.value;
        // na serveru forma ide pravo na Flask; ovde samo prazna lozinka ne ide
        if (SERVER) {
          if (!l) { e.preventDefault(); greska.textContent = "Upiši lozinku."; greska.hidden = false; polje.focus(); }
          return;
        }
        e.preventDefault();
        // PROTOTIP: prolazi svaka lozinka osim prazne i reči „pogrešno“.
        // Pravu lozinku proverava samo server (njen hash), nikad JavaScript.
        var poruke = "";
        if (!l) poruke = "Upiši lozinku.";
        else if (l === "pogrešno" || l === "pogresno") {
          pokusaji++;
          poruke = pokusaji >= 3
            ? "Previše pokušaja. Prijava je zaključana na 10 minuta."
            : "Lozinka nije tačna. Pokušaj ponovo.";
        }
        if (poruke) {
          greska.textContent = poruke; greska.hidden = false;
          forma.classList.remove("trese"); void forma.offsetWidth; forma.classList.add("trese");
          polje.select();
          return;
        }
        try { localStorage.setItem(PRIJAVA, String(Date.now() + 12 * 3600 * 1000)); } catch (err) { /* bez pamćenja */ }
        location.href = q.get("dalje") || url("lista") + "?poruka=dobrodoslica";
      });
      return;
    }

    /* ---------- zaglavlje ---------- */
    document.querySelectorAll("[data-odjava]").forEach(function (b) {
      b.addEventListener("click", function () {
        if (SERVER) return posaljiFormu(window.ADRESE.odjava, {});
        try { localStorage.removeItem(PRIJAVA); } catch (e) { /* nema veze */ }
        location.href = url("prijava") + "?odjava=1";
      });
    });
    document.querySelectorAll("[data-rezerva]").forEach(function (b) {
      b.addEventListener("click", function () {
        if (SERVER) { location.href = window.ADRESE.rezerva; return; }
        var d = new Date(), ime = "21-33-rezerva-" + window.AdminStanje.iso(d).slice(0, 10) + ".zip";
        poruka("U pravoj verziji ovde se preuzima " + ime + ": sve priče (objavljene, na čekanju, odbijene) i leksikon, kao JSON fajlovi.");
      });
    });
    document.querySelectorAll("[data-resetuj]").forEach(function (b) {
      b.addEventListener("click", function () { window.AdminStanje.resetuj(); location.href = url("lista"); });
    });
    // brojevi u meniju: koliko priča čeka
    document.querySelectorAll("[data-broj-cekanje]").forEach(function (el) {
      var n = window.AdminStanje.poStatusu("cekanje").length;
      el.textContent = n; el.hidden = !n;
    });
  });

  window.Admin = {
    poruka: poruka, idiNa: idiNa, url: url, server: SERVER, posaljiFormu: posaljiFormu, datum: datum, bezOznaka: bezOznaka, brojReci: brojReci, reci: reci,
    proveri: proveri, STATUSI: STATUSI, MARKUP: MARKUP
  };
})();
