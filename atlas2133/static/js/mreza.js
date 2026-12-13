/* ============================================================
   21:33 — mreža priča (D3, živi force layout)
   Čvor = priča (naslov je zvuk). Luk = zvuk koji se čuje u priči
   i vodi ka priči koja nosi to ime. Zvuci koji još nemaju priču
   su prazni čvorovi sa isprekidanim lukovima: pozivi piscima.
   Čvorovi se pri otvaranju razmeštaju pred očima, zatim stalno
   blago plutaju, a mogu i da se vuku mišem. Lukovi su kružni,
   kao kod Lombardija.
   ============================================================ */
(function () {
  "use strict";

  function sirinaTeksta(tekst, font) {
    var c = sirinaTeksta.c || (sirinaTeksta.c = document.createElement("canvas").getContext("2d"));
    c.font = font;
    return c.measureText(tekst).width;
  }

  var sim; // jedna simulacija po strani

  // blago plutanje: svaki čvor dobija mali, spori, talasasti podsticaj
  function lutanje(cvorovi) {
    var t = 0, jacina = 0.05;
    return function () {
      t++;
      cvorovi.forEach(function (n) {
        n.vx += Math.sin(t * 0.010 + n.faza) * jacina;
        n.vy += Math.cos(t * 0.013 + n.faza * 1.3) * jacina;
      });
    };
  }

  function nacrtaj(svgEl) {
    var A = window.Atlas;
    var usko = svgEl.clientWidth < 700;            // telefon: mreža ide u visinu
    svgEl.style.height = usko ? "1050px" : "";
    var W = svgEl.clientWidth, H = svgEl.clientHeight;
    var velicina = usko ? 16 : 19;
    var font = velicina + "px Etar, sans-serif";
    var marg = usko ? { l: 14, d: 14, g: 30, n: 30 } : { l: 60, d: 60, g: 140, n: 60 };

    // čvorovi i veze
    var cvorovi = A.zapisi.map(function (z) { return { id: z.id, zvuk: z.zvuk, tip: "prica", zapis: z }; });
    var buduci = {}, veze = [];
    A.zapisi.forEach(function (z) {
      z.cuje.forEach(function (zvuk) {
        var cilj = A.poZvuku(zvuk);
        var ciljId = cilj ? cilj.id : "buduci-" + zvuk;
        if (!cilj && !buduci[zvuk]) { buduci[zvuk] = { id: ciljId, zvuk: zvuk, tip: "buduci" }; cvorovi.push(buduci[zvuk]); }
        veze.push({ source: z.id, target: ciljId, buduci: !cilj });
      });
    });
    var cx = marg.l + (W - marg.l - marg.d) / 2, cy = marg.g + (H - marg.g - marg.n) / 2;
    cvorovi.forEach(function (c, i) {
      c.ulaz = veze.filter(function (v) { return v.target === c.id; }).length;
      c.r = c.tip === "buduci" ? 6 : 5 + 2.2 * c.ulaz;
      c.w = sirinaTeksta(c.zvuk, font);
      // početak: svi u malom krugu u sredini, pa se razlete
      var u = i / cvorovi.length * Math.PI * 2;
      c.x = cx + Math.cos(u) * 40; c.y = cy + Math.sin(u) * 40;
      c.faza = Math.random() * Math.PI * 2;      // svaki čvor pluta svojim ritmom
    });

    var svg = d3.select(svgEl);
    svg.selectAll("*").remove();
    svg.append("defs").append("marker")
      .attr("id", "strelica").attr("viewBox", "0 0 10 10").attr("refX", 9).attr("refY", 5)
      .attr("markerWidth", 7).attr("markerHeight", 7).attr("orient", "auto-start-reverse")
      .append("path").attr("d", "M0,1 L9,5 L0,9").attr("fill", "none").attr("stroke", "currentColor").attr("stroke-width", 1.4);

    var lukovi = svg.append("g").selectAll("path").data(veze).join("path")
      .attr("class", function (v) { return "mreza-luk" + (v.buduci ? " ka-buducem" : ""); })
      .attr("marker-end", "url(#strelica)")
      .style("color", function (v) { return v.buduci ? "#6b6b6b" : "#000"; });

    var cv = svg.append("g").selectAll("g").data(cvorovi).join("g")
      .attr("class", function (d) { return "mreza-cvor" + (d.tip === "buduci" ? " buduci" : ""); })
      .attr("tabindex", 0).attr("role", "link")
      .attr("aria-label", function (d) { return d.tip === "buduci" ? d.zvuk + ": zvuk koji čeka svoju priču" : "Priča " + d.zvuk; });
    cv.append("circle").attr("r", function (d) { return d.r; });
    cv.append("text").attr("x", function (d) { return d.r + 9; }).attr("y", 6).text(function (d) { return d.zvuk; });

    function luk(v) {
      var a = v.source, b = v.target;
      var dx = b.x - a.x, dy = b.y - a.y, d = Math.sqrt(dx * dx + dy * dy) || 1;
      var x1 = a.x + dx / d * (a.r + 3), y1 = a.y + dy / d * (a.r + 3);
      var x2 = b.x - dx / d * (b.r + 6), y2 = b.y - dy / d * (b.r + 6);
      var r = d * 0.85;
      return "M" + x1 + "," + y1 + " A" + r + "," + r + " 0 0,1 " + x2 + "," + y2;
    }
    function crtaj() {
      // čvorovi ostaju unutar platna (zajedno sa natpisom)
      cvorovi.forEach(function (d) {
        d.x = Math.max(marg.l + d.r, Math.min(W - marg.d - d.r - 12 - d.w, d.x));
        d.y = Math.max(marg.g + d.r, Math.min(H - marg.n - d.r, d.y));
      });
      lukovi.attr("d", luk);
      cv.attr("transform", function (d) { return "translate(" + d.x + "," + d.y + ")"; });
    }

    if (sim) sim.stop();
    sim = d3.forceSimulation(cvorovi)
      .force("veze", d3.forceLink(veze).id(function (d) { return d.id; }).distance(usko ? 120 : 170).strength(0.5))
      .force("odbijanje", d3.forceManyBody().strength(usko ? -500 : -900))
      .force("sudar", d3.forceCollide(function (d) { return d.w / 2 + d.r + 18; }))
      .force("x", d3.forceX(cx).strength(usko ? 0.3 : 0.04))
      .force("y", d3.forceY(cy).strength(usko ? 0.01 : 0.07))
      .force("lutanje", lutanje(cvorovi))
      .alphaDecay(0.015)          // razmeštanje traje nekoliko sekundi, pred očima
      .alphaTarget(0.03)          // simulacija se nikad ne gasi: mreža stalno blago pluta
      .on("tick", crtaj);

    // vučenje čvorova mišem ili prstom
    cv.call(d3.drag().clickDistance(4)
      .on("start", function (e, d) { if (!e.active) sim.alphaTarget(0.25).restart(); d.fx = d.x; d.fy = d.y; })
      .on("drag", function (e, d) { d.fx = e.x; d.fy = e.y; })
      .on("end", function (e, d) { if (!e.active) sim.alphaTarget(0.03); d.fx = null; d.fy = null; }));

    // fokus: pređi mišem preko priče
    var okvir = svgEl.closest(".mreza");
    function fokus(d) {
      okvir.classList.add("fokus");
      var susedi = {};
      lukovi.classed("aktivan", function (v) {
        var da = v.source.id === d.id || v.target.id === d.id;
        if (da) { susedi[v.source.id] = 1; susedi[v.target.id] = 1; }
        return da;
      });
      cv.classed("aktivan", function (c) { return c.id === d.id; })
        .classed("sused", function (c) { return !!susedi[c.id] && c.id !== d.id; });
    }
    function bezFokusa() {
      okvir.classList.remove("fokus");
      lukovi.classed("aktivan", false);
      cv.classed("aktivan", false).classed("sused", false);
    }
    function otvori(d) {
      var h = d.tip === "buduci" ? A.linkZapisi(d.zvuk) : A.linkPrice(d.zapis);
      location.href = window.Pismo ? window.Pismo.link(h) : h;
    }
    cv.on("mouseenter focus", function (e, d) { fokus(d); })
      .on("mouseleave blur", bezFokusa)
      .on("click", function (e, d) { if (!e.defaultPrevented) otvori(d); })
      .on("keydown", function (e, d) { if (e.key === "Enter") otvori(d); });
  }

  document.addEventListener("DOMContentLoaded", function () {
    var svgEl = document.querySelector("[data-mreza]");
    if (!svgEl) return;
    var pokreni = function () { nacrtaj(svgEl); if (window.Pismo) window.Pismo.osvezi(); };
    (document.fonts ? document.fonts.ready : Promise.resolve()).then(pokreni);
    var tajmer, sirina = window.innerWidth;
    window.addEventListener("resize", function () {
      if (Math.abs(window.innerWidth - sirina) < 40) return; // telefon menja visinu pri skrolu
      sirina = window.innerWidth;
      clearTimeout(tajmer); tajmer = setTimeout(pokreni, 250);
    });
  });
})();
