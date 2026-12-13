/* ============================================================
   21:33 — ADMIN: podaci (samo za prototip)
   U prototipu je „server“ ovaj fajl: sve priče (objavljene, na
   čekanju, odbijene), leksikon zvukova i rezervacije čuvaju se u
   brauzeru (localStorage). U Flask verziji isto to radi
   atlas2133/skladiste.py, a ovaj fajl se baca.

   Učitava se PRE js/zajednicko.js: objavljene priče i leksikon
   iz stanja postaju window.ATLAS.zapisi i window.ZVUCI, pa sve
   zajedničke funkcije (linkovi, pregled teksta) vide stanje admina.
   ============================================================ */
(function () {
  "use strict";

  var KLJUC = "2133-admin-primer-v1";
  var MIN = 60 * 1000;

  function sada() { return new Date(); }
  function iso(d) {
    function n(x) { return (x < 10 ? "0" : "") + x; }
    return d.getFullYear() + "-" + n(d.getMonth() + 1) + "-" + n(d.getDate()) + "T" + n(d.getHours()) + ":" + n(d.getMinutes());
  }
  function kopija(x) { return JSON.parse(JSON.stringify(x)); }

  // početno stanje: objavljene iz atlas.js + primer-podaci za admin
  function pocetno() {
    var objavljene = (window.ATLAS ? window.ATLAS.zapisi : []).map(function (z) {
      var p = kopija(z);
      p.status = "objavljeno";
      // izmišljeni datumi: priče su stizale od 26. oktobra
      var d = new Date(2026, 9, 26 + p.broj, 10 + (p.broj % 9), (p.broj * 7) % 60);
      p.primljeno = iso(d);
      p.objavljeno = iso(new Date(d.getTime() + 20 * 60 * MIN));
      return p;
    });
    var P = window.ADMIN_PRIMER || { na_cekanju: [], odbijeno: [], rezerve: [] };
    var cekanje = P.na_cekanju.map(function (z) { var p = kopija(z); p.status = "cekanje"; return p; });
    var odbijene = P.odbijeno.map(function (z) { var p = kopija(z); p.status = "odbijeno"; return p; });
    return {
      price: objavljene.concat(cekanje, odbijene),
      leksikon: (window.ZVUCI || []).slice(),
      rezerve: P.rezerve.map(function (r) { return { zvuk: r.zvuk, do: iso(new Date(sada().getTime() + r.minuta * MIN)) }; }),
      sledeciId: 17
    };
  }

  // na serveru stanje upisuje Flask šablon (window.ADMIN_STANJE) i ništa se ne čuva u brauzeru
  var SERVER = !!window.ADMIN_STANJE;
  var S;
  if (SERVER) S = window.ADMIN_STANJE;
  else {
    try { S = JSON.parse(localStorage.getItem(KLJUC)); } catch (e) { S = null; }
    if (!S || !S.price) S = pocetno();
  }

  function sacuvaj() {
    if (SERVER) return;
    try { localStorage.setItem(KLJUC, JSON.stringify(S)); } catch (e) { /* bez pamćenja */ }
  }
  function resetuj() {
    try { localStorage.removeItem(KLJUC); } catch (e) { /* nema veze */ }
  }

  // istekle rezervacije se brišu same
  S.rezerve = S.rezerve.filter(function (r) { return new Date(r.do) > sada(); });

  function poId(id) { return S.price.find(function (p) { return p.id === id; }); }
  function poStatusu(st) { return S.price.filter(function (p) { return p.status === st; }); }

  // ko drži zvuk: objavljena priča ili priča na čekanju (odbijena ga oslobađa)
  function drziZvuk(zvuk, osimId) {
    return S.price.find(function (p) { return p.zvuk === zvuk && p.status !== "odbijeno" && p.id !== osimId; });
  }
  function rezervacija(zvuk) { return S.rezerve.find(function (r) { return r.zvuk === zvuk; }); }

  // objavljene priče i leksikon postaju „atlas“ za zajedničke funkcije
  window.ATLAS = window.ATLAS || { zapisi: [], gradovi: [] };
  window.ATLAS.zapisi = poStatusu("objavljeno");
  window.ZVUCI = S.leksikon;

  window.AdminStanje = {
    stanje: S, server: SERVER, sacuvaj: sacuvaj, resetuj: resetuj, iso: iso, sada: sada,
    poId: poId, poStatusu: poStatusu, drziZvuk: drziZvuk, rezervacija: rezervacija,
    noviId: function () { return "n" + (S.sledeciId++); },
    sledeciBroj: function () {
      return poStatusu("objavljeno").reduce(function (m, p) { return Math.max(m, p.broj || 0); }, 0) + 1;
    }
  };
})();
