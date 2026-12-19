/* ============================================================
   21:33 — forma „Zapiši svoju priču“
   U prototipu se ništa ne šalje: rezervacija naslova se čuva
   u brauzeru, a na kraju se pokaže potvrda.
   Na serveru (window.ADRESE.server) rezervaciju i priču prima
   Flask: POST na ADRESE.api_rezervisi i ADRESE.api_posalji.
   ============================================================ */
(function () {
  "use strict";

  var A, forma, stanje = { naslov: null, zvuci: [], lat: null, lng: null };
  var KLJUC = "2133-rezervacija";
  var TRAJANJE_MIN = 120; // koliko dugo je naslov rezervisan

  function $(sel) { return forma.querySelector(sel); }
  function promesaj(niz) {
    var a = niz.slice();
    for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t; }
    return a;
  }
  function osveziPismo() { if (window.Pismo) window.Pismo.osvezi(); }

  // POST sa JSON-om ka serveru; odgovor je uvek JSON { ok: true|false, poruka: … }
  function api(ime, podaci) {
    return fetch(window.ADRESE[ime], {
      method: "POST", credentials: "same-origin",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(podaci)
    }).then(function (r) {
      return r.json().catch(function () { return { ok: false, poruka: "Server ne odgovara kako treba. Pokušaj ponovo malo kasnije." }; });
    }, function () {
      return { ok: false, poruka: "Nema veze sa serverom. Proveri internet i pokušaj ponovo." };
    });
  }
  function procitajRezervaciju() {
    try { return JSON.parse(localStorage.getItem(KLJUC) || "null"); } catch (e) { return null; }
  }
  function sacuvajRezervaciju(r) {
    try { if (r) localStorage.setItem(KLJUC, JSON.stringify(r)); else localStorage.removeItem(KLJUC); } catch (e) { /* bez pamćenja */ }
  }

  /* ---------- 1. naslov ---------- */
  function predloziNaslove() {
    var pozvani = A.pozvani();
    var slobodni = A.slobodni();
    var prvo = Object.keys(pozvani);
    var ostalo = promesaj(slobodni.filter(function (z) { return prvo.indexOf(z) === -1; })).slice(0, Math.max(0, 9 - prvo.length));
    if (stanje.naslov && prvo.indexOf(stanje.naslov) === -1 && ostalo.indexOf(stanje.naslov) === -1) ostalo.unshift(stanje.naslov);
    var html = prvo.concat(ostalo).map(function (zvuk) {
      var poziv = pozvani[zvuk]
        ? '<span class="poziv">čuje se u: ' + pozvani[zvuk].map(function (p) { return p.zvuk; }).join(", ") + "</span>"
        : "";
      return '<button type="button" class="cip" data-naslov="' + A.esc(zvuk) + '" aria-pressed="' + (zvuk === stanje.naslov) + '">' + A.esc(zvuk) + poziv + "</button>";
    }).join("");
    $("[data-naslovi]").innerHTML = html;
    osveziPismo();
  }

  function rezervisi(zvuk) {
    if (A.naServeru()) {
      // server proverava da li je zvuk još slobodan i pamti rezervaciju za sve
      var stara = procitajRezervaciju();
      var el = $("[data-rezervacija]");
      return api("api_rezervisi", { zvuk: zvuk, token: stara && stara.token }).then(function (o) {
        if (!o.ok) {
          el.classList.add("vidljivo");
          el.innerHTML = A.esc(o.poruka || "Taj zvuk upravo nije slobodan. Izaberi drugi.");
          var b = forma.querySelector('[data-naslov="' + zvuk.replace(/"/g, "") + '"]');
          if (b && o.zauzet) b.disabled = true;
          osveziPismo();
          return;
        }
        sacuvajRezervaciju({ zvuk: o.zvuk, do: o.do, token: o.token });
        oznaciRezervaciju(o.zvuk, o.do);
      });
    }
    var do_ = Date.now() + TRAJANJE_MIN * 60000;
    sacuvajRezervaciju({ zvuk: zvuk, do: do_ });
    oznaciRezervaciju(zvuk, do_);
  }

  function oznaciRezervaciju(zvuk, do_) {
    stanje.naslov = zvuk;
    if (!forma.querySelector('[data-naslov="' + zvuk.replace(/"/g, "") + '"]')) predloziNaslove();
    forma.querySelectorAll("[data-naslov]").forEach(function (b) { b.setAttribute("aria-pressed", b.getAttribute("data-naslov") === zvuk); });
    prikaziRezervaciju(do_);
    if (pin) postaviPin(stanje.lat, stanje.lng); // natpis na pinu prati naslov
    proveri();
  }

  var satTajmer;
  function prikaziRezervaciju(do_) {
    var el = $("[data-rezervacija]");
    el.classList.add("vidljivo");
    clearInterval(satTajmer);
    function tik() {
      var ost = Math.max(0, do_ - Date.now());
      var h = Math.floor(ost / 3600000), m = Math.floor(ost % 3600000 / 60000), s = Math.floor(ost % 60000 / 1000);
      el.innerHTML = "Naslov <b>„" + A.esc(stanje.naslov) + "“</b> je rezervisan za tebe još " +
        '<span class="sat" data-bez-preslovljavanja>' + h + ":" + (m < 10 ? "0" : "") + m + ":" + (s < 10 ? "0" : "") + s + "</span>. " +
        "Drugi pisci ga za to vreme ne mogu da izaberu.";
      if (!ost) {
        clearInterval(satTajmer); el.innerHTML = "Rezervacija je istekla. Izaberi naslov ponovo.";
        stanje.naslov = null; sacuvajRezervaciju(null);
        forma.querySelectorAll("[data-naslov]").forEach(function (b) { b.setAttribute("aria-pressed", "false"); });
        proveri();
      }
      osveziPismo();
    }
    tik();
    satTajmer = setInterval(tik, 1000);
  }

  /* ---------- 2. zvuci koji se čuju ---------- */
  function ponudiZvuke() {
    var html = A.zauzeti().slice().sort(function (a, b) { return a.localeCompare(b, "sr"); }).map(function (zvuk) {
      return '<button type="button" class="cip" data-cuje="' + A.esc(zvuk) + '" aria-pressed="' + (stanje.zvuci.indexOf(zvuk) !== -1) + '">' + A.esc(zvuk) + "</button>";
    }).join("");
    $("[data-zvuci]").innerHTML = html;
    osveziPismo();
  }

  function prebaciZvuk(zvuk) {
    var i = stanje.zvuci.indexOf(zvuk);
    if (i === -1) stanje.zvuci.push(zvuk); else stanje.zvuci.splice(i, 1);
    forma.querySelectorAll("[data-cuje]").forEach(function (b) {
      b.setAttribute("aria-pressed", stanje.zvuci.indexOf(b.getAttribute("data-cuje")) !== -1);
    });
    proveri();
  }

  /* ---------- 4. mesto ---------- */
  var mapa, pin, prviPin = true;
  function postaviPin(lat, lng, pomeriMapu) {
    stanje.lat = lat; stanje.lng = lng;
    var natpis = stanje.naslov || "tvoja priča";
    var ikona = window.Mape.ikona(window.Mape.oznaka("span", "trenutni", A.esc(natpis)));
    if (pin) pin.setLatLng([lat, lng]).setIcon(ikona);
    else pin = L.marker([lat, lng], { icon: ikona, draggable: true }).addTo(mapa)
      .on("dragend", function () { var p = pin.getLatLng(); postaviPin(p.lat, p.lng); });
    $("[name=lat]").value = lat.toFixed(5);
    $("[name=lng]").value = lng.toFixed(5);
    // prvi put: približi mapu da se tačka lakše namesti
    if (pomeriMapu || prviPin) mapa.setView([lat, lng], Math.max(mapa.getZoom(), 12));
    prviPin = false;
    osveziPismo();
    proveri();
  }

  function procitajKoordinate() {
    var lat = parseFloat($("[name=lat]").value.replace(",", "."));
    var lng = parseFloat($("[name=lng]").value.replace(",", "."));
    if (isFinite(lat) && isFinite(lng) && Math.abs(lat) <= 90 && Math.abs(lng) <= 180) postaviPin(lat, lng, true);
  }

  /* ---------- provera pravila (desno) ---------- */
  function oznaci(ime, ispunjeno, detalj) {
    var li = document.querySelector('[data-pravilo="' + ime + '"]');
    if (!li) return ispunjeno;
    li.classList.toggle("ispunjeno", !!ispunjeno);
    li.querySelector(".znak").setAttribute("aria-label", ispunjeno ? "ispunjeno" : "nije ispunjeno");
    var d = li.querySelector(".detalj");
    if (d) d.textContent = detalj || "";
    return ispunjeno;
  }

  function pomenuti(tekst) { return stanje.zvuci.filter(function (z) { return !!A.nadjiZvuk(tekst, z); }); }

  function reci(tekst) { return (tekst.match(/[A-Za-zČĆŠŽĐčćšžđ]+/g) || []).length; }

  var pregledTajmer;
  function proveri() {
    // pisac može da kuca i ćirilicom: pravila se proveravaju na latiničnoj verziji
    var tekst = A.uLatinicu($("[name=tekst]").value);
    var ime = A.uLatinicu($("[name=pise]").value.trim());
    var grad = A.uLatinicu($("[name=grad]").value.trim());
    var brojReci = reci(tekst);

    var ok = [];
    ok.push(oznaci("naslov", !!stanje.naslov, stanje.naslov ? "„" + stanje.naslov + "“" : "izaberi jedan slobodan zvuk"));
    // prva priča u praznom atlasu nema koga da čuje: ta dva pravila se preskaču
    var prva = A.zauzeti().length === 0;
    ok.push(oznaci("zvuci", prva || stanje.zvuci.length > 0, prva ? "prva priča u atlasu: ne mora" : stanje.zvuci.length ? stanje.zvuci.join(", ") : "izaberi bar jedan"));

    // bar jedan izabrani zvuk mora zaista da se pomene u tekstu;
    // link ide samo na prvo pominjanje, a zvuk koji se ne pominje ne postaje link
    var uTekstu = pomenuti(tekst);
    var nisu = stanje.zvuci.filter(function (z) { return uTekstu.indexOf(z) === -1; });
    ok.push(oznaci("pominje", prva || uTekstu.length > 0, prva ? "prva priča u atlasu: ne mora" :
      !stanje.zvuci.length ? "prvo izaberi zvuk" :
      !uTekstu.length ? "pomeni u tekstu: " + stanje.zvuci.join(" ili ") :
      "u tekstu: " + uTekstu.join(", ") + (nisu.length ? " · bez linka: " + nisu.join(", ") : "")));
    ok.push(oznaci("vreme", A.imaVreme(tekst), A.imaVreme(tekst) ? "pasus sa 21:33 biće istaknut" : "napiši 21:33 ili 21.33 bar u jednom pasusu"));
    // od haikua do duže priče
    ok.push(oznaci("duzina", brojReci >= 5 && brojReci <= 2000, brojReci + " reči (od 5 do 2000)"));
    ok.push(oznaci("mesto", stanje.lat !== null,
      stanje.lat === null ? "klikni na mapu ili upiši koordinate" : (grad || A.koordinate(stanje.lat, stanje.lng))));
    ok.push(oznaci("ime", !!ime, ime || "ime, nadimak ili izmišljeno ime"));

    $("[data-posalji]").disabled = ok.indexOf(false) !== -1;

    clearTimeout(pregledTajmer);
    pregledTajmer = setTimeout(function () {
      var p = $("[data-pregled]");
      if (!tekst.trim()) { p.innerHTML = ""; return; }
      p.innerHTML = '<div class="pregled-naslov">PREGLED: OVAKO ĆE TEKST IZGLEDATI NA SAJTU</div>' +
        '<div class="tekst-price knjizevni-tekst">' + A.renderujTekst(A.oznaciZvuke(tekst, pomenuti(tekst))) + "</div>";
      osveziPismo();
    }, 250);
    osveziPismo();
  }

  // „@ime“ postaje Instagram, „sajt.rs“ dobija https://
  function normalizujLink(v) {
    v = (v || "").trim();
    if (!v) return "";
    if (/^@[A-Za-z0-9._]+$/.test(v)) return "https://instagram.com/" + v.slice(1);
    if (!/^https?:\/\//i.test(v)) v = "https://" + v;
    return v;
  }

  /* ---------- slanje ---------- */
  function posalji(e) {
    e.preventDefault();
    var tekst = A.uLatinicu($("[name=tekst]").value);   // čuva se latinicom
    var cuje = pomenuti(tekst);                 // samo zvuci koji se zaista pominju
    var zapis = {
      zvuk: stanje.naslov,
      cuje: cuje,
      tekst: A.oznaciZvuke(tekst, cuje),          // link na prvom pominjanju
      pise: A.uLatinicu($("[name=pise]").value.trim()),
      grad: A.uLatinicu($("[name=grad]").value.trim()),
      kraj: A.uLatinicu($("[name=kraj]").value.trim()),
      link: normalizujLink($("[name=link]").value),
      lat: Math.round(stanje.lat * 500) / 500,   // ~200 m
      lng: Math.round(stanje.lng * 500) / 500
    };
    if (A.naServeru()) {
      var dugme = $("[data-posalji]"), greska = $("[data-greska-slanja]");
      var rez = procitajRezervaciju() || {};
      zapis.token = rez.token || "";
      zapis.zamka = ($("[name=adresa_sajta]") || {}).value || "";   // polje-zamka za botove
      dugme.disabled = true; dugme.textContent = "Šaljem…";
      api("api_posalji", zapis).then(function (o) {
        if (o.ok) return zahvali(zapis);
        dugme.disabled = false; dugme.textContent = "Pošalji priču";
        if (greska) { greska.textContent = o.poruka || "Priča nije poslata. Pokušaj ponovo."; greska.hidden = false; }
        osveziPismo();
      });
      return;
    }
    // PROTOTIP: bez servera samo prikaz potvrde
    console.log("Ovo bi otišlo na server:", zapis);
    zahvali(zapis);
  }

  function zahvali(zapis) {
    sacuvajRezervaciju(null);
    clearInterval(satTajmer);
    document.querySelector("[data-forma-strana]").hidden = true;
    var hvala = document.querySelector("[data-hvala]");
    hvala.querySelector("[data-hvala-naslov]").textContent = "„" + zapis.zvuk + "“";
    hvala.classList.add("vidljivo");
    window.scrollTo(0, 0);
    osveziPismo();
  }

  document.addEventListener("DOMContentLoaded", function () {
    A = window.Atlas;
    forma = document.querySelector("[data-forma]");
    if (!forma) return;

    // ranija rezervacija iz ovog brauzera, ili naslov iz adrese (?naslov=truba)
    var trazeni = new URLSearchParams(location.search).get("naslov");
    var r = procitajRezervaciju();
    var vazi = r && r.do > Date.now() && (A.naServeru() ? !!r.token : A.slobodni().indexOf(r.zvuk) !== -1);
    if (vazi) stanje.naslov = r.zvuk; else if (r) sacuvajRezervaciju(null);

    predloziNaslove();
    ponudiZvuke();
    if (trazeni && trazeni !== stanje.naslov && A.slobodni().indexOf(trazeni) !== -1) rezervisi(trazeni);
    else if (stanje.naslov) {
      // na serveru: proveri da li rezervacija još važi (i produži prikaz istim rokom)
      if (A.naServeru()) rezervisi(stanje.naslov); else oznaciRezervaciju(r.zvuk, r.do);
    }

    forma.addEventListener("click", function (e) {
      var n = e.target.closest("[data-naslov]");
      if (n) { rezervisi(n.getAttribute("data-naslov")); return; }
      var z = e.target.closest("[data-cuje]");
      if (z) { prebaciZvuk(z.getAttribute("data-cuje")); return; }
      if (e.target.closest("[data-drugi-predlozi]")) predloziNaslove();
    });
    forma.addEventListener("input", function (e) {
      if (e.target.name === "lat" || e.target.name === "lng") procitajKoordinate();
      proveri();
    });
    forma.addEventListener("submit", posalji);

    mapa = window.Mape.osnova($("[data-mapa-forma]"), { tockic: true });
    mapa.setView([44.2, 20.8], 7);
    mapa.on("click", function (e) { postaviPin(e.latlng.lat, e.latlng.lng); });

    proveri();
  });
})();

/* Traka ispod menija na telefonu: prati koji je korak na ekranu. Samo dodaje i skida klase
   (.ima-traku, .menja-korak, .u-toku), izgled je u css/2133.css; na formu i slanje ne utiče. */
(function () {
  "use strict";
  document.addEventListener("DOMContentLoaded", function () {
    var strana = document.querySelector("[data-forma-strana]"), zaglavlje = document.querySelector("header");
    if (!strana || !zaglavlje) return;
    var koraci = strana.querySelectorAll("[data-forma] fieldset"), pre = null, ceka = false;
    function osvezi() {
      ceka = false;
      var dno = zaglavlje.getBoundingClientRect().bottom + 44, sada = null; // 44px je visina trake
      koraci.forEach(function (k) { if (k.getBoundingClientRect().top <= dno + 4) sada = k; });
      var ide = !!sada && strana.getBoundingClientRect().bottom > dno;
      if (!ide) strana.classList.remove("menja-korak");
      else if (sada !== pre && strana.classList.contains("ima-traku")) strana.classList.add("menja-korak"); // traka je već tu: menja se samo tekst
      pre = sada;
      if (sada) koraci.forEach(function (k) { k.classList.toggle("u-toku", k === sada); });
      strana.classList.toggle("ima-traku", ide);
    }
    function zakazi() { if (!ceka) { ceka = true; requestAnimationFrame(osvezi); } }
    window.addEventListener("scroll", zakazi, { passive: true });
    window.addEventListener("resize", zakazi);
    osvezi();
  });
})();
