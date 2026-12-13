/* ============================================================
   21:33 — zajedničke funkcije za sve strane
   Čita window.ATLAS (priče) i window.ZVUCI (rečnik zvukova).
   ============================================================ */
(function () {
  "use strict";

  var A = window.ATLAS || { zapisi: [], gradovi: [] };
  var RECNIK = window.ZVUCI || [];

  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  /* Ćirilica → latinica. Priče se čuvaju latinicom (kao i naslovi-zvuci),
     a čitalac ih vidi pismom koje izabere. Pisac može da kuca i ćirilicom. */
  var CIR = {
    "А":"A","Б":"B","В":"V","Г":"G","Д":"D","Ђ":"Đ","Е":"E","Ж":"Ž","З":"Z","И":"I","Ј":"J","К":"K","Л":"L","Љ":"Lj",
    "М":"M","Н":"N","Њ":"Nj","О":"O","П":"P","Р":"R","С":"S","Т":"T","Ћ":"Ć","У":"U","Ф":"F","Х":"H","Ц":"C","Ч":"Č","Џ":"Dž","Ш":"Š",
    "а":"a","б":"b","в":"v","г":"g","д":"d","ђ":"đ","е":"e","ж":"ž","з":"z","и":"i","ј":"j","к":"k","л":"l","љ":"lj",
    "м":"m","н":"n","њ":"nj","о":"o","п":"p","р":"r","с":"s","т":"t","ћ":"ć","у":"u","ф":"f","х":"h","ц":"c","ч":"č","џ":"dž","ш":"š"
  };
  function uLatinicu(s) {
    s = String(s == null ? "" : s);
    if (!/[\u0400-\u04FF]/.test(s)) return s;
    return s.replace(/[\u0400-\u04FF]/g, function (c, i) {
      var l = CIR[c];
      if (!l) return c;
      // Љ, Њ, Џ u reči pisanoj velikim slovima: LJ, NJ, DŽ
      if (l.length === 2 && /[\u0400-\u042F]/.test(s.charAt(i + 1) || "")) return l.toUpperCase();
      return l;
    });
  }

  function bezKvacica(s) {
    return s.toLowerCase().replace(/č|ć/g, "c").replace(/š/g, "s").replace(/ž/g, "z").replace(/đ/g, "dj");
  }

  function poId(id) { return A.zapisi.find(function (z) { return z.id === id; }); }
  function poZvuku(zvuk) { return A.zapisi.find(function (z) { return z.zvuk === zvuk; }); }
  /* Adrese strana. U prototipu su to HTML fajlovi; na serveru (Flask)
     šablon upisuje window.ADRESE sa pravim adresama, npr.
     { prica: "/21.33/prica/{id}/", zapisi: "/21.33/zapisi/", server: true }. */
  var PROTOTIP = { mapa: "index.html", mreza: "mreza.html", misija: "misija.html", zapisi: "zapisi.html", prica: "prica.html?id={id}" };
  function url(ime, id) {
    var a = (window.ADRESE && window.ADRESE[ime]) || PROTOTIP[ime] || ime;
    return a.replace("{id}", encodeURIComponent(id == null ? "" : id));
  }
  function naServeru() { return !!(window.ADRESE && window.ADRESE.server); }
  function linkPrice(z) { return url("prica", z.id); }
  function linkZapisi(zvuk) { return url("zapisi") + "?naslov=" + encodeURIComponent(zvuk); }

  // id priče: na serveru ga upisuje šablon, u prototipu je u adresi (prica.html?id=frizider)
  function trenutniId() {
    return (window.ADRESE && window.ADRESE.id) || new URLSearchParams(location.search).get("id") || "frizider";
  }

  // zvuci koji već imaju priču
  function zauzeti() { return A.zapisi.map(function (z) { return z.zvuk; }); }

  // zvuci iz rečnika koji još nemaju priču
  function slobodni() {
    var z = zauzeti();
    return RECNIK.filter(function (x) { return z.indexOf(x) === -1; });
  }

  // slobodni zvuci koji se već čuju u nekoj priči: „zvuci koji se traže“
  // (samo oni iz leksikona koji su trenutno slobodni: na serveru leksikon ne sadrži zauzete)
  function pozvani() {
    var z = zauzeti(), out = {};
    A.zapisi.forEach(function (p) {
      p.cuje.forEach(function (c) {
        if (z.indexOf(c) === -1 && RECNIK.indexOf(c) !== -1) { (out[c] = out[c] || []).push(p); }
      });
    });
    return out; // { "truba": [priča, …], … }
  }

  // priče u kojima se čuje dati zvuk
  function kojeCuju(zvuk) { return A.zapisi.filter(function (z) { return z.cuje.indexOf(zvuk) !== -1; }); }

  function udaljenostKm(a, b) {
    var R = 6371, r = Math.PI / 180;
    var dLat = (b.lat - a.lat) * r, dLng = (b.lng - a.lng) * r;
    var h = Math.sin(dLat / 2) * Math.sin(dLat / 2) +
            Math.cos(a.lat * r) * Math.cos(b.lat * r) * Math.sin(dLng / 2) * Math.sin(dLng / 2);
    return 2 * R * Math.asin(Math.sqrt(h));
  }
  function km(x) { return x.toFixed(1).replace(".", ",") + " km"; }

  function genitiv(grad) {
    var g = A.gradovi.find(function (x) { return x.ime === grad; });
    return g ? g.genitiv : null;
  }
  function mesto(z) { return [z.grad, z.kraj].filter(Boolean).join(", "); }
  // 45.24° N · 19.84° E; južno od ekvatora S, zapadno od Griniča W
  function koordinate(lat, lng) {
    return Math.abs(lat).toFixed(2) + "° " + (lat < 0 ? "S" : "N") + " · " + Math.abs(lng).toFixed(2) + "° " + (lng < 0 ? "W" : "E");
  }
  function broj(n) { return (n < 10 ? "0" : "") + n; }

  /* ---------- tekst priče ----------
     Pasusi su razdvojeni praznim redom.
     [[pištaljku|pištaljka]] i [[tišina]] postaju linkovi ka pričama;
     zvuk koji još nema priču postaje „budući link“.
     21:33 ili 21.33 se ističe, a pasus u kome stoji dobija oznaku. */
  var VREME = /\b21[:.]33\b/;

  function renderujTekst(tekst) {
    return tekst.trim().split(/\n\s*\n/).map(function (pasus) {
      var html = esc(pasus.trim()).replace(/\n/g, "<br>");
      // prvo vreme, pa tek onda linkovi: adresa sajta (/21.33/…) takođe sadrži „21.33“
      var ima = VREME.test(html);
      html = html.replace(/\b(21[:.]33)\b/g, '<span class="vreme-2133">$1</span>');
      html = html.replace(/\[\[([^\]|]+?)(?:\|([^\]]+?))?\]\]/g, function (_, rec, zvuk) {
        zvuk = (zvuk || rec).trim();
        var cilj = poZvuku(zvuk);
        return cilj
          ? '<a class="zvuk-link" href="' + linkPrice(cilj) + '">' + rec + "</a>"
          : '<span class="zvuk-link buduci" title="Zvuk „' + esc(zvuk) + '“ još nema svoju priču">' + rec + "</span>";
      });
      return '<p' + (ima ? ' class="pasus-2133"' : "") + ">" + html + "</p>";
    }).join("");
  }

  /* ---------- pronalaženje zvuka u običnom tekstu (forma) ----------
     Zvuk se traži po korenu, da bi radili i padeži:
     pištaljka → pištaljk… (pištaljku, pištaljkom), lavež → lavež… */
  function koren(zvuk) {
    var z = zvuk.toLowerCase();
    // i kratki zvuci: kiša → kiš… (kišu, kišom), bura → bur… (buru)
    return (z.length >= 4 && /[aeiou]$/.test(z)) ? z.slice(0, -1) : z;
  }

  function nadjiZvuk(tekst, zvuk) {
    var k = bezKvacica(koren(zvuk));
    var re = /[A-Za-zČĆŠŽĐčćšžđ]+/g, m;
    while ((m = re.exec(tekst))) {
      var rec = bezKvacica(m[0]);
      // kratak koren (kiš…) sme da dobije najviše dva slova, da „kiseli“ ne bi bio „kiša“
      if (rec.indexOf(k) === 0 && rec.length <= k.length + (k.length <= 3 ? 2 : 4)) return { rec: m[0], index: m.index };
    }
    return null;
  }

  // ubacuje [[oblik|zvuk]] na prvo pojavljivanje svakog izabranog zvuka
  function oznaciZvuke(tekst, zvuci) {
    zvuci.forEach(function (zvuk) {
      var n = nadjiZvuk(tekst, zvuk);
      if (n) {
        tekst = tekst.slice(0, n.index) + "[[" + n.rec + "|" + zvuk + "]]" + tekst.slice(n.index + n.rec.length);
      }
    });
    return tekst;
  }

  function imaVreme(tekst) { return VREME.test(tekst); }

  // brojevi u podnožju: <div data-stanje>
  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll("[data-stanje]").forEach(function (el) {
      var veza = A.zapisi.reduce(function (s, z) { return s + z.cuje.length; }, 0);
      var mesta = {};
      A.zapisi.forEach(function (z) { if (z.grad) mesta[z.grad] = 1; });
      el.innerHTML =
        "<div><b>" + A.zapisi.length + "</b>zapisa</div>" +
        "<div><b>" + veza + "</b>veza među pričama</div>" +
        "<div><b>" + Object.keys(mesta).length + "</b>gradova</div>";
    });
    document.querySelectorAll("[data-broj-zapisa]").forEach(function (el) { el.textContent = A.zapisi.length; });
    // „1 priča“, „3 priče“, „10 priča“, „22 priče“
    document.querySelectorAll("[data-broj-prica]").forEach(function (el) {
      var n = A.zapisi.length, d = n % 10, s = n % 100;
      el.textContent = n + " " + ((d >= 2 && d <= 4 && (s < 12 || s > 14)) ? "priče" : "priča");
    });
    // zvuci koji se već čuju, a još nemaju priču: <ul data-trazeni-zvuci>
    document.querySelectorAll("[data-trazeni-zvuci]").forEach(function (ul) {
      var p = pozvani();
      ul.innerHTML = Object.keys(p).map(function (zvuk) {
        return '<li><a class="buduci" href="' + linkZapisi(zvuk) + '">' + esc(zvuk) + "</a></li>";
      }).join("") || '<li class="prazno">Trenutno nijedan.</li>';
    });
  });

  window.Atlas = {
    zapisi: A.zapisi, gradovi: A.gradovi, recnik: RECNIK,
    esc: esc, bezKvacica: bezKvacica, uLatinicu: uLatinicu, poId: poId, poZvuku: poZvuku, linkPrice: linkPrice,
    url: url, naServeru: naServeru, linkZapisi: linkZapisi,
    trenutniId: trenutniId, zauzeti: zauzeti, slobodni: slobodni, pozvani: pozvani, kojeCuju: kojeCuju,
    udaljenostKm: udaljenostKm, km: km, genitiv: genitiv, mesto: mesto, koordinate: koordinate, broj: broj,
    renderujTekst: renderujTekst, nadjiZvuk: nadjiZvuk, oznaciZvuke: oznaciZvuke, imaVreme: imaVreme
  };
})();
