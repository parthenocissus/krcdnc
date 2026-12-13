/* ============================================================
   21:33 — prekidač latinica / ćirilica
   Tekst se piše latinicom; za ćirilicu se preslovljava u brauzeru.
   Elementi sa atributom data-bez-preslovljavanja ostaju kako jesu
   (adrese, nazivi fontova, reč „Latinica“ u prekidaču).
   Izabrano pismo važi na svim stranama dok ga korisnik sam ne promeni:
   pamti se u brauzeru, a na ćirilici ga nose i svi unutrašnji linkovi
   (?pismo=cir), pa radi i kad se sajt otvara iz fajlova sa diska.
   ============================================================ */
(function () {
  "use strict";

  var DVOSLOVI = { "Lj": "Љ", "LJ": "Љ", "lj": "љ", "Nj": "Њ", "NJ": "Њ", "nj": "њ", "Dž": "Џ", "DŽ": "Џ", "dž": "џ" };
  var SLOVA = {
    "A":"А","B":"Б","V":"В","G":"Г","D":"Д","Đ":"Ђ","E":"Е","Ž":"Ж","Z":"З","I":"И","J":"Ј","K":"К","L":"Л",
    "M":"М","N":"Н","O":"О","P":"П","R":"Р","S":"С","T":"Т","Ć":"Ћ","U":"У","F":"Ф","H":"Х","C":"Ц","Č":"Ч","Š":"Ш",
    "a":"а","b":"б","v":"в","g":"г","d":"д","đ":"ђ","e":"е","ž":"ж","z":"з","i":"и","j":"ј","k":"к","l":"л",
    "m":"м","n":"н","o":"о","p":"п","r":"р","s":"с","t":"т","ć":"ћ","u":"у","f":"ф","h":"х","c":"ц","č":"ч","š":"ш"
  };

  function preslovi(tekst) {
    var izlaz = "";
    for (var i = 0; i < tekst.length; i++) {
      var dva = tekst.substr(i, 2);
      if (DVOSLOVI[dva]) { izlaz += DVOSLOVI[dva]; i++; continue; }
      var jedno = tekst[i];
      izlaz += SLOVA[jedno] || jedno;
    }
    return izlaz;
  }

  var original = new WeakMap();

  function obidji(koren, pismo) {
    var setac = document.createTreeWalker(koren, NodeFilter.SHOW_TEXT, {
      acceptNode: function (cvor) {
        var el = cvor.parentElement;
        if (!el || el.closest("[data-bez-preslovljavanja], .leaflet-control-attribution, script, style")) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      }
    });
    var cvor;
    while ((cvor = setac.nextNode())) {
      if (!original.has(cvor)) original.set(cvor, cvor.nodeValue);
      cvor.nodeValue = pismo === "cir" ? preslovi(original.get(cvor)) : original.get(cvor);
    }
    // i opisni tekst u poljima forme
    koren.querySelectorAll("[placeholder]").forEach(function (el) {
      if (el.closest("[data-bez-preslovljavanja]")) return;
      if (!el.hasAttribute("data-placeholder-lat")) el.setAttribute("data-placeholder-lat", el.getAttribute("placeholder"));
      var lat = el.getAttribute("data-placeholder-lat");
      el.setAttribute("placeholder", pismo === "cir" ? preslovi(lat) : lat);
    });
  }

  function citajIzbor() {
    var izAdrese = new URLSearchParams(location.search).get("pismo");
    if (izAdrese === "cir" || izAdrese === "lat") return izAdrese;
    try { return localStorage.getItem("2133-pismo") || "lat"; } catch (e) { return "lat"; }
  }

  // unutrašnji linkovi nose izabrano pismo: prica.html?id=kisa&pismo=cir
  function obeleziLinkove(pismo) {
    document.querySelectorAll("a[href]").forEach(function (a) {
      var h = a.getAttribute("href");
      if (/^(https?:|mailto:|tel:|#)/i.test(h)) return;
      var hes = "", i = h.indexOf("#");
      if (i !== -1) { hes = h.slice(i); h = h.slice(0, i); }
      h = h.replace(/([?&])pismo=(cir|lat)(&|$)/, function (_, pre, p2, posle) { return posle ? pre : ""; }).replace(/[?&]$/, "");
      if (pismo === "cir") h += (h.indexOf("?") === -1 ? "?" : "&") + "pismo=cir";
      a.setAttribute("href", h + hes);
    });
  }

  // sacuvaj = true samo kad korisnik sam klikne na prekidač
  function postavi(pismo, sacuvaj) {
    document.documentElement.lang = pismo === "cir" ? "sr-Cyrl" : "sr-Latn";
    obidji(document.body, pismo);
    document.querySelectorAll("[data-pismo]").forEach(function (b) {
      b.setAttribute("aria-pressed", b.getAttribute("data-pismo") === pismo ? "true" : "false");
    });
    obeleziLinkove(pismo);
    if (sacuvaj) { try { localStorage.setItem("2133-pismo", pismo); } catch (e) { /* bez pamćenja */ } }
    window.PISMO = pismo;
  }

  // posle dinamičkih izmena strane: ponovo primeni pismo koje je već izabrano (ništa ne menja u izboru)
  // za skokove iz koda (npr. klik na čvor mreže): dodaj izabrano pismo u adresu
  function link(h) { return (window.PISMO === "cir") ? h + (h.indexOf("?") === -1 ? "?" : "&") + "pismo=cir" : h; }

  window.Pismo = { link: link, preslovi: preslovi, postavi: postavi, osvezi: function () { postavi(window.PISMO || citajIzbor(), false); } };

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll("[data-pismo]").forEach(function (b) {
      b.addEventListener("click", function () {
        var p = b.getAttribute("data-pismo");
        postavi(p, true);
        // i adresa ove strane prati izbor (da osvežavanje ne vrati staro pismo)
        try { var u = new URL(location.href); if (p === "cir") u.searchParams.set("pismo", "cir"); else u.searchParams.delete("pismo"); history.replaceState(null, "", u); } catch (e) { /* nema veze */ }
      });
    });
    // Sačekaj da ostali skriptovi upišu svoj tekst, pa preslovi.
    setTimeout(function () {
      var p = citajIzbor();
      // pismo stiglo kroz adresu postaje i zapamćen izbor
      if (new URLSearchParams(location.search).get("pismo")) { try { localStorage.setItem("2133-pismo", p); } catch (e) { /* nema veze */ } }
      postavi(p, false);
    }, 0);
  });
})();
