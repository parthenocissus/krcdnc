/* =========================================================
   MOTOR KURSA
   Čita window.KURS_LEKCIJE (lekcije.js) i crta stranice.
   Delovi: ruter (#hash), bočni meni, kod sa fusnotama,
   živi pregled (iframe), editor, vežbe, graditelj, napredak.
   ========================================================= */
{
// lekcije sa iskljucena: true (npr. „Ritam pokreta: easing”) ostaju u lekcije.js, ali se ne prikazuju
const LEK = window.KURS_LEKCIJE.filter(l => !l.iskljucena);
/* Završni zadatak (efekti na portfolio sajtu) je za sada ISKLJUČEN.
   Kod i sadržaj su sačuvani (funkcija zavrsni() ispod i KURS_PORTFOLIO
   u lekcije.js). Da ga vratiš u meni, početnu i navigaciju: true. */
const ZAVRSNI = false;
const REF = window.KURS_REFERENCA;
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const escA = s => esc(s).replace(/"/g, "&quot;");

/* ---------- Pamćenje (localStorage, ako postoji) ---------- */
const mem = {
  get(k, d) { try { const v = localStorage.getItem("kurs-anim:" + k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } },
  set(k, v) { try { localStorage.setItem("kurs-anim:" + k, JSON.stringify(v)); } catch (e) {} }
};
let gotovo = new Set(mem.get("gotovo", []));
const oznaciGotovo = id => { gotovo.add(id); mem.set("gotovo", [...gotovo]); osveziNapredak(); };

/* ---------- Fusnote: ⟦n|tekst⟧ ---------- */
const OTV = "", ZAT = "";
function izvuci(src) {           // vraća čist kod i kod sa oznakama
  const brojevi = [];
  const oznacen = src.replace(/⟦(\d+)\|/g, (m, n) => { brojevi.push(n); return OTV; }).replace(/⟧/g, ZAT);
  const cist = src.replace(/⟦\d+\|/g, "").replace(/⟧/g, "");
  return { cist, oznacen, brojevi };
}

/* ---------- Bojenje sintakse (jednostavno, za nastavu) ---------- */
const RE_CSS = /(\/\*[\s\S]*?\*\/)|("[^"\n]*")|(@[\w-]+)|(#[0-9a-fA-F]{3,8}\b)|^([\s]*)([\w-]+)(?=\s*:[^;{]*;)|^([\s]*)([^\s{}\/][^{}\n]*?)(?=\s*\{)|((?<![\w#.\-])-?\d*\.?\d+(?:ms|s|px|em|rem|ch|deg|vw|vh|fr|%)?)/gm;
const RE_HTML = /(&lt;!--[\s\S]*?--&gt;)|(&lt;\/?)([\w-]+)|(\s)([\w:-]+)(?==)|("[^"\n]*")/g;
function boji(kod, jezik) {
  const s = esc(kod);
  if (jezik === "css") {
    return s.replace(RE_CSS, (m, kom, str, at, hex, p1, prop, p2, sel, num) =>
      kom ? `<span class="k-com">${kom}</span>` :
      str ? `<span class="k-str">${str}</span>` :
      at ? `<span class="k-at">${at}</span>` :
      hex ? `<span class="k-hex">${hex}</span>` :
      prop ? `${p1}<span class="k-prop">${prop}</span>` :
      sel ? `${p2}<span class="k-sel">${sel}</span>` :
      num ? `<span class="k-num">${num}</span>` : m);
  }
  return s.replace(RE_HTML, (m, kom, lt, tag, sp, attr, str) =>
    kom ? `<span class="k-com">${kom}</span>` :
    tag ? `${lt}<span class="k-tag">${tag}</span>` :
    attr ? `${sp}<span class="k-attr">${attr}</span>` :
    str ? `<span class="k-str">${str}</span>` : m);
}
function bojiSaFusnotama(src, jezik) {
  const { oznacen, brojevi } = izvuci(src);
  let i = 0, j = 0;
  return boji(oznacen, jezik)
    .replace(//g, () => { const n = brojevi[i++]; return `<button type="button" class="fn" data-n="${n}" aria-label="Fusnota ${n}">`; })
    .replace(//g, () => `<sup>${brojevi[j++]}</sup></button>`);
}

/* ---------- Živi pregled ---------- */
const FONTOVI = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Courier+Prime&family=Epilogue:wght@100..900&family=Inter:wght@400;500&display=swap">';
const OSNOVA = "html{color-scheme:light}*{box-sizing:border-box}body{margin:0;min-height:100vh;padding:24px 28px;display:flex;flex-direction:column;justify-content:center;font:18px/1.5 Inter,Arial,sans-serif;color:#111;background:#fff}a{color:#000}";
let brojac = 0;
// HTML sa oznakom <!--bez-fontova--> dobija pregled BEZ unapred učitanih fontova
// (za vežbe u kojima student sam učitava font, pa se greška zaista vidi)
function dokument(html, css) {
  const fontovi = html.includes("<!--bez-fontova-->") ? "" : FONTOVI;
  return `<!DOCTYPE html><html lang="sr"><meta charset="utf-8">${fontovi}<style>${OSNOVA}</style><style>${css}</style><body>${html}<!--${++brojac}--></body></html>`;
}
// „Manje pokreta” u pregledu: upit se pretvara u uslov koji uvek važi,
// pa se vidi šta bi video korisnik koji je tu opciju uključio
const simRM = css => css.replace(/prefers-reduced-motion\s*:\s*reduce\b/g, "min-width: 0px");
// oznaka lekcije: lekcije bez polja oznaka su efekti i broje se redom
const efekti = () => LEK.filter(l => !l.oznaka);
const oznakaLek = l => l.oznaka || `Efekat ${efekti().indexOf(l) + 1}`;
function pregled(iframe) {
  let brzina = 1, pauza = false, posl = ["", ""];
  const primeni = () => {
    try {
      const d = iframe.contentDocument;
      if (!d || !d.getAnimations) return;
      for (const a of d.getAnimations()) { a.playbackRate = brzina; if (pauza) a.pause(); else if (a.playState === "paused") a.play(); }
    } catch (e) {}
  };
  iframe.addEventListener("load", () => {
    primeni();
    try {
      const d = iframe.contentDocument;
      d.addEventListener("animationstart", primeni);
      d.addEventListener("transitionrun", primeni);
      d.addEventListener("click", e => { if (e.target.closest("a")) e.preventDefault(); });
    } catch (e) {}
  });
  return {
    postavi(html, css) { posl = [html, css]; iframe.srcdoc = dokument(html, css); },
    ponovo() { iframe.srcdoc = dokument(posl[0], posl[1]); },
    brzina(b) { brzina = b; primeni(); },
    pauza(p) { pauza = p; primeni(); }
  };
}
function alatiPregleda(pr, saPonovo = true) {
  const w = document.createElement("div");
  w.className = "alati";
  w.innerHTML = `${saPonovo ? '<button type="button" class="dug" data-a="ponovo">↻ Pokreni ponovo</button>' : ""}
    <button type="button" class="dug" data-a="pauza" aria-pressed="false">❚❚ Pauza</button>
    <label>Brzina <select data-a="brzina"><option value="1">1×</option><option value="0.5">0.5×</option><option value="0.25">0.25×</option><option value="0.1">0.1×</option></select></label>`;
  w.addEventListener("click", e => {
    const b = e.target.closest("button"); if (!b) return;
    if (b.dataset.a === "ponovo") pr.ponovo();
    if (b.dataset.a === "pauza") {
      const p = b.getAttribute("aria-pressed") !== "true";
      b.setAttribute("aria-pressed", p); b.textContent = p ? "▶ Nastavi" : "❚❚ Pauza"; pr.pauza(p);
    }
  });
  w.querySelector("select").addEventListener("change", e => pr.brzina(+e.target.value));
  return w;
}
function okvirPregleda(html, css, visina) {
  const box = document.createElement("div");
  box.className = "pregled";
  const f = document.createElement("iframe");
  f.title = "Pregled";
  if (visina) f.style.height = visina + "px";
  box.appendChild(f);
  const pr = pregled(f);
  box.appendChild(alatiPregleda(pr));
  pr.postavi(html, css);
  return { box, pr };
}

/* ---------- Provera po ponašanju ----------
   Studentov kod se pokreće u skrivenom okviru, pa čitamo šta kod
   zaista radi: izračunate stilove, animacije i njihove korake.
   Tako prolazi svako ispravno rešenje (skraćenica ili pojedinačna
   svojstva, 500ms ili 0.5s, -2s ili 2s...), a ne samo jedno napisano. */
let ispitni = null, red = Promise.resolve();
function ispitaj(html, css) { return ispitajDok(dokument(html, css), css, 900); }
function ispitajDok(dok, css, sirina) {
  const posao = red.then(() => new Promise(res => {
    if (!ispitni) {
      ispitni = document.createElement("iframe");
      ispitni.setAttribute("aria-hidden", "true");
      ispitni.tabIndex = -1;
      ispitni.title = "Provera";
      ispitni.style.cssText = "position:fixed;left:-10000px;top:0;width:900px;height:500px;border:0;visibility:hidden;pointer-events:none";
      document.body.appendChild(ispitni);
    }
    ispitni.style.width = (sirina || 900) + "px";
    let gotov = false;
    const zavrsi = () => { if (gotov) return; gotov = true; requestAnimationFrame(() => res(alatiTesta(ispitni.contentDocument, css))); };
    ispitni.onload = zavrsi;
    setTimeout(zavrsi, 1500);
    ispitni.srcdoc = dok;
  }));
  red = posao.catch(() => {});
  return posao;
}
function alatiTesta(d, css) {
  const w = d.defaultView;
  const el = (s, i = 0) => d.querySelectorAll(s)[i];
  const cs = (s, i = 0) => { const e = el(s, i); return e ? w.getComputedStyle(e) : null; };
  const anims = (s, i = 0) => { const e = el(s, i); return e && e.getAnimations ? e.getAnimations().filter(a => a.animationName && a.effect && a.effect.getKeyframes().length) : []; };
  const sek = v => { v = String(v).split(",")[0].trim(); return v.endsWith("ms") ? parseFloat(v) / 1000 : parseFloat(v); };
  const u = (s, deo, i = 0) => {     // izgled elementa u delu ciklusa (0 = početak, 1 = kraj)
    const a = anims(s, i)[0]; if (!a) return null;
    const t = a.effect.getTiming();
    a.pause(); a.currentTime = Math.max(0, t.delay || 0) + t.duration * deo;
    return w.getComputedStyle(el(s, i));
  };
  const sveAnimacije = () => [...d.body.querySelectorAll("*")].flatMap(e => (e.getAnimations ? e.getAnimations() : []).filter(a => a.animationName && a.effect).map(a => ({ e, a })));
  const pravila = () => {
    const out = [];
    const idi = rules => { for (const r of rules) { out.push(r); if (r.cssRules) idi(r.cssRules); } };
    for (const sh of d.styleSheets) { try { idi(sh.cssRules); } catch (e) {} }
    return out;
  };
  return { d, w, el, cs, anims, sek, u, sveAnimacije, pravila, css };
}
const OTISAK = ["display", "animationName", "animationDuration", "animationTimingFunction", "animationDelay", "animationIterationCount", "animationDirection", "animationFillMode", "animationPlayState", "whiteSpace"];
// ključne reči ritma pretvaramo u njihove krive, da ease-in-out i cubic-bezier(0.42, 0, 0.58, 1) budu isto
const RITMOVI = { "ease-in-out": "cubic-bezier(0.42, 0, 0.58, 1)", "ease-in": "cubic-bezier(0.42, 0, 1, 1)", "ease-out": "cubic-bezier(0, 0, 0.58, 1)", "ease": "cubic-bezier(0.25, 0.1, 0.25, 1)", "linear": "cubic-bezier(0, 0, 1, 1)" };
const normRitam = s => s.replace(/\b(ease-in-out|ease-in|ease-out|ease|linear)\b(?![-(])/g, m => RITMOVI[m]);
async function otisak(html, css) {   // "otisak" ponašanja: isti otisak = isto ponašanje
  const t = await ispitaj(html, css);
  return [...t.d.body.querySelectorAll("*")].map(e => {
    const s = t.w.getComputedStyle(e);
    const kf = (e.getAnimations ? e.getAnimations() : []).map(a => JSON.stringify(a.effect.getKeyframes().map(k => { const { offset, easing, composite, ...r } = k; return r; })));
    return normRitam(OTISAK.map(p => s[p]).join("|") + "#" + kf.join(","));
  }).join("\n");
}

/* ---------- Editor "Probaj sam" ---------- */
function editor(mesto, { html, css, kljuc, samoCss = false, naPromenu, prevod = x => x }) {
  const sacuvano = kljuc ? mem.get("ed:" + kljuc, null) : null;
  const stanje = { html: sacuvano?.html ?? html, css: sacuvano?.css ?? css };
  const ed = document.createElement("div");
  ed.className = "editor";
  ed.innerHTML = `
    <div class="ed-levo">
      <div class="tabovi" role="tablist">
        <button type="button" role="tab" data-t="css" aria-selected="true">CSS</button>
        ${samoCss ? "" : '<button type="button" role="tab" data-t="html" aria-selected="false">HTML</button>'}
      </div>
      <textarea spellcheck="false" autocapitalize="off" autocomplete="off" aria-label="Kod"></textarea>
    </div>
    <div class="ed-desno"><iframe title="Živi pregled"></iframe></div>`;
  mesto.appendChild(ed);
  const ta = $("textarea", ed), f = $("iframe", ed);
  const pr = pregled(f);
  let tab = "css", tajmer;
  ta.value = stanje.css;
  const osvezi = () => { pr.postavi(stanje.html, prevod(stanje.css)); naPromenu && naPromenu(stanje); };
  ta.addEventListener("input", () => {
    stanje[tab] = ta.value;
    if (kljuc) mem.set("ed:" + kljuc, stanje);
    clearTimeout(tajmer); tajmer = setTimeout(osvezi, 350);
  });
  ta.addEventListener("keydown", e => {
    if (e.key === "Tab" && !e.shiftKey) {
      e.preventDefault();
      const s = ta.selectionStart;
      ta.setRangeText("  ", s, ta.selectionEnd, "end");
      ta.dispatchEvent(new Event("input"));
    }
  });
  $$(".tabovi button", ed).forEach(b => b.addEventListener("click", () => {
    tab = b.dataset.t;
    $$(".tabovi button", ed).forEach(x => x.setAttribute("aria-selected", x === b));
    ta.value = stanje[tab]; ta.focus();
  }));
  const alati = alatiPregleda(pr);
  alati.insertAdjacentHTML("beforeend", `<button type="button" class="dug" data-a="vrati">Vrati početni kod</button><button type="button" class="dug" data-a="kopiraj">Kopiraj ${samoCss ? "CSS" : "kod"}</button>`);
  alati.addEventListener("click", async e => {
    const b = e.target.closest("button"); if (!b) return;
    if (b.dataset.a === "vrati") {
      stanje.html = html; stanje.css = css; ta.value = stanje[tab];
      if (kljuc) mem.set("ed:" + kljuc, null);
      osvezi();
    }
    if (b.dataset.a === "kopiraj") {
      const t = samoCss ? stanje.css : `<!-- HTML -->\n${stanje.html}\n\n/* CSS */\n${stanje.css}`;
      try { await navigator.clipboard.writeText(t); b.textContent = "Kopirano ✓"; }
      catch (err) { ta.select(); b.textContent = "Označeno, kopiraj sa Ctrl+C"; }
      setTimeout(() => b.textContent = `Kopiraj ${samoCss ? "CSS" : "kod"}`, 2000);
    }
  });
  ed.appendChild(alati);
  osvezi();
  const postavi = (h, c, naTab) => {
    stanje.html = h; stanje.css = c;
    if (kljuc) mem.set("ed:" + kljuc, stanje);
    if (naTab && !samoCss) { tab = naTab; $$(".tabovi button", ed).forEach(x => x.setAttribute("aria-selected", x.dataset.t === tab)); }
    ta.value = stanje[tab];
    osvezi();
  };
  return { stanje, pr, postavi };
}

/* ---------- Blok koda sa fusnotama ---------- */
function blokKoda(naslov, src, jezik, napomene) {
  const el = document.createElement("div");
  el.className = "blok";
  el.innerHTML = `<div class="blok-zag"><span>${naslov}</span><button type="button" class="dug">Kopiraj</button></div>
    <pre><code>${bojiSaFusnotama(src, jezik)}</code></pre>
    <div class="fn-panel" aria-live="polite"></div>`;
  const panel = $(".fn-panel", el);
  const sve = $$(".fn", el);
  const pocetak = () => {
    panel.innerHTML = sve.length
      ? `<div class="fn-tekst"><span class="prazno">Klikni na narandžasto obeležen deo koda, ili prođi redom kroz svih ${sve.length} fusnota.</span></div><div class="fn-nav"><button type="button" class="dug glavno" data-k="0">Kreni redom →</button></div>`
      : `<div class="fn-tekst"><span class="prazno">Ovaj blok nema fusnote.</span></div>`;
  };
  const prikazi = k => {
    const fn = sve[k];
    $$(".fn.akt", el.closest("section")).forEach(x => x.classList.remove("akt"));
    fn.classList.add("akt");
    const n = fn.dataset.n;
    panel.innerHTML = `<div class="fn-tekst"><span class="br">${n}</span><code>${esc(fn.textContent.replace(/\d+$/, "").trim())}</code><p>${napomene[n] || ""}</p></div>
      <div class="fn-nav"><span class="fn-brojac">${k + 1} / ${sve.length}</span>
        <button type="button" class="dug" data-k="${k - 1}" ${k === 0 ? "disabled" : ""} aria-label="Prethodna fusnota">←</button>
        <button type="button" class="dug" data-k="${k + 1}" ${k === sve.length - 1 ? "disabled" : ""} aria-label="Sledeća fusnota">→</button></div>`;
    const r = fn.getBoundingClientRect();
    if (r.top < 130 || r.bottom > innerHeight - panel.offsetHeight - 10) fn.scrollIntoView({ block: "center", behavior: "smooth" });
  };
  pocetak();
  el.addEventListener("click", async e => {
    const nav = e.target.closest("[data-k]");
    if (nav) { const k = +nav.dataset.k; if (sve[k]) prikazi(k === sve.length ? 0 : k); return; }
    const fn = e.target.closest(".fn");
    if (fn) { prikazi(sve.indexOf(fn)); return; }
    if (e.target.closest(".blok-zag .dug")) {
      const b = e.target;
      try { await navigator.clipboard.writeText(izvuci(src).cist); b.textContent = "Kopirano ✓"; } catch (err) { b.textContent = "Nije uspelo"; }
      setTimeout(() => b.textContent = "Kopiraj", 1800);
    }
  });
  return el;
}

/* ---------- Vežbe ---------- */
function vezbaGreska(v, id) {
  const el = document.createElement("div");
  const linije = v.css.split("\n");
  el.innerHTML = `<p class="simptom"><strong>Šta ne valja:</strong> ${v.simptom}</p>
    <div class="sim-mesto"></div>
    <p class="korak"><span>1</span> Klikni na red u kome je greška.</p>
    <ol class="linije">${linije.map((l, i) => `<li><button type="button" data-i="${i + 1}"><span>${boji(l, "css") || " "}</span></button></li>`).join("")}</ol>
    <div class="poruka" aria-live="polite"></div>
    <div class="dopuni-red"><button type="button" class="dug" data-a="pokazi">Pokaži rešenje</button></div>
    <div class="resenje-k" hidden></div>
    <div class="popravka" hidden>
      <p class="korak"><span>2</span> Popravi kod. Pregled se menja dok kucaš, a dugme Proveri kaže da li je ispravno.</p>
      <p class="kako-pop">Kucaj direktno u kod levo, u <strong>${[].concat(v.linija).join(". i ")}. redu</strong>. Pregled desno se menja odmah. Kad misliš da je dobro, klikni <strong>Proveri</strong>. Ne znaš šta da upišeš? Klikni <strong>Pokaži rešenje</strong>: videćeš šta se briše, a šta dodaje, i ispravan kod se sam ubaci.</p>
      <div class="ed-mesto"></div>
      <div class="dopuni-red"><button type="button" class="dug akcenat" data-a="proveri">Proveri</button><button type="button" class="dug" data-a="pokazi">Pokaži rešenje</button></div>
      <div class="poruka p2" aria-live="polite"></div>
    </div>`;
  // simulirajRM: pregled i provera rade kao da je u sistemu uključeno „manje pokreta”
  const prevod = v.simulirajRM ? simRM : (x => x);
  const sim = okvirPregleda(v.html, prevod(v.css), 180);
  $(".sim-mesto", el).appendChild(sim.box);
  sim.box.parentElement.classList.add("simptom");
  if (v.simulirajRM) sim.box.insertAdjacentHTML("afterbegin", '<p class="sim-rm">Pregled radi kao da je u sistemu uključeno „manje pokreta”.</p>');
  let promasaji = 0, neuspeh = 0, ed;
  const poruka = $(".poruka", el);
  const otvoriPopravku = (css = v.css) => {
    const pop = $(".popravka", el);
    if (!pop.hidden && css === v.css) return;
    pop.hidden = false;
    $(".ed-mesto", el).innerHTML = "";
    ed = editor($(".ed-mesto", el), { html: v.html, css, samoCss: true, prevod });
  };
  const resenjeCss = () => (v.popravi || []).reduce((c, [a, b]) => c.split(a).join(b), v.css);
  const pokaziResenje = () => {
    const tacne = [].concat(v.linija);
    $$(".linije button", el).forEach(x => { x.classList.remove("pogresno"); x.classList.toggle("tacno", tacne.includes(+x.dataset.i)); });
    poruka.className = "poruka ok";
    poruka.innerHTML = `<strong>Greška je u ${tacne.join(". i ")}. redu.</strong><p>${v.zasto}</p>`;
    const rk = $(".resenje-k", el);
    rk.hidden = false;
    rk.innerHTML = `<b>Rešenje</b>${(v.popravi || []).map(([a, b]) => `<div class="diff"><span class="d-ne">− <code>${esc(a.trim())}</code></span><span class="d-da">+ <code>${esc(b.trim())}</code></span></div>`).join("")}<p>Ispravljen kod je ubačen u editor ispod. Pogledaj pregled, pa klikni „Proveri” da vežba bude urađena.</p>`;
    otvoriPopravku(resenjeCss());
    $(".popravka", el).scrollIntoView({ behavior: "smooth", block: "nearest" });
  };
  $(".linije", el).addEventListener("click", e => {
    const b = e.target.closest("button"); if (!b) return;
    const i = +b.dataset.i;
    const tacne = [].concat(v.linija);
    if (tacne.includes(i)) {
      $$(".linije button", el).forEach(x => x.classList.remove("pogresno"));
      b.classList.add("tacno");
      poruka.className = "poruka ok";
      poruka.innerHTML = `<strong>✓ Tačno, greška je u ${i}. redu.</strong><p>${v.zasto}</p>`;
      otvoriPopravku();
    } else {
      b.classList.add("pogresno");
      promasaji++;
      poruka.className = "poruka ne";
      poruka.innerHTML = `<strong>✗ Nije ${i}. red.</strong><p>${v.nagovestaj}${promasaji >= 3 ? ` <br>Mali savet: pogledaj <strong>${[].concat(v.linija)[0]}. red</strong>.` : ""}</p>`;
    }
  });
  el.addEventListener("click", async e => {
    if (e.target.dataset.a === "pokazi") { pokaziResenje(); return; }
    if (e.target.dataset.a !== "proveri" || !ed) return;
    const p = $(".p2", el);
    p.className = "poruka p2 info"; p.textContent = "Proveravam šta tvoj kod radi…";
    let r;
    try { r = await v.provera(await ispitaj(v.html, prevod(ed.stanje.css))); } catch (err) { r = "Kod ne može da se proveri. Da li negde fali zagrada?"; }
    if (r === true) { p.className = "poruka p2 ok"; p.innerHTML = `<strong>✓ ${v.uspeh}</strong>`; oznaciGotovo(id); el.closest(".vezba").classList.add("uradjena"); }
    else { neuspeh++; p.className = "poruka p2 ne"; p.innerHTML = `<strong>✗ Još nije ispravno.</strong><p>${r}</p>${neuspeh >= 2 ? "<p>Zapelo je? Klikni „Pokaži rešenje” i videćeš tačno šta treba promeniti.</p>" : ""}`; }
  });
  return el;
}

function vezbaKviz(v, id) {
  const el = document.createElement("div");
  el.innerHTML = `<p>${v.pitanje}</p><div class="opcije">${v.opcije.map((o, i) => `<button type="button" data-i="${i}">${o.t}</button>`).join("")}</div><div class="poruka" aria-live="polite"></div><div class="dopuni-red"><button type="button" class="dug" data-a="pokazi">Pokaži tačan odgovor</button></div>`;
  $("[data-a=pokazi]", el).addEventListener("click", () => {
    const i = v.opcije.findIndex(o => o.tacno), o = v.opcije[i];
    $$(".opcije button", el).forEach(b => b.classList.toggle("tacno", +b.dataset.i === i));
    const p = $(".poruka", el);
    p.className = "poruka ok";
    p.innerHTML = `<strong>Tačan odgovor: ${o.t}</strong><p>${o.zasto}</p><p>Klikni na taj odgovor da vežba bude urađena.</p>`;
  });
  $(".opcije", el).addEventListener("click", e => {
    const b = e.target.closest("button"); if (!b) return;
    const o = v.opcije[+b.dataset.i];
    const p = $(".poruka", el);
    b.classList.add(o.tacno ? "tacno" : "pogresno");
    p.className = "poruka " + (o.tacno ? "ok" : "ne");
    p.innerHTML = `<strong>${o.tacno ? "✓ Tačno!" : "✗ Nije to."}</strong><p>${o.zasto}</p>`;
    if (o.tacno) { oznaciGotovo(id); el.closest(".vezba").classList.add("uradjena"); }
  });
  return el;
}

function vezbaDopuni(v, id) {
  const el = document.createElement("div");
  el.className = "dopuni-kod";
  const [pre, posle] = v.css.split("___");
  el.innerHTML = `
    <pre><code>${boji(pre, "css")}<input type="text" aria-label="Odgovor" spellcheck="false" autocapitalize="off" autocomplete="off">${boji(posle, "css")}</code></pre>
    <div class="dopuni-red"><button type="button" class="dug akcenat" data-a="proveri">Proveri i pokreni</button><button type="button" class="dug" data-a="resenje">Pokaži rešenje</button></div>
    <div class="poruka" aria-live="polite"></div>
    <div class="dp-mesto"></div>`;
  const inp = $("input", el), p = $(".poruka", el);
  let sim;
  const pokreni = val => {
    const css = pre + val + posle;
    if (!sim) { sim = okvirPregleda(v.html, css, 190); $(".dp-mesto", el).appendChild(sim.box); }
    else sim.pr.postavi(v.html, css);
  };
  const proveri = async () => {
    const val = inp.value.trim();
    if (!val) { p.className = "poruka info"; p.textContent = "Upiši odgovor u obeleženo polje."; return; }
    // brzo: poklapa se sa nekim od očekivanih odgovora; inače: da li RADI isto kao rešenje
    let ok = v.odgovori.some(o => o.toLowerCase() === val.toLowerCase().replace(/\s+/g, ""));
    if (!ok && v.prihvati) ok = !!v.prihvati(val);
    if (!ok && !v.samoTacno && !v.prihvati) { try { ok = (await otisak(v.html, pre + val + posle)) === (await otisak(v.html, pre + v.odgovori[0] + posle)); } catch (err) {} }
    pokreni(val);
    if (ok) { p.className = "poruka ok"; p.innerHTML = `<strong>✓ Tačno!</strong><p>${v.zasto}</p>`; oznaciGotovo(id); el.closest(".vezba").classList.add("uradjena"); }
    else { p.className = "poruka ne"; p.innerHTML = `<strong>✗ „${esc(val)}” nije ono što tražimo.</strong><p>Pogledaj pregled ispod: tako izgleda tvoja vrednost. Probaj ponovo.</p>`; }
  };
  el.addEventListener("click", e => {
    if (e.target.dataset.a === "proveri") proveri();
    if (e.target.dataset.a === "resenje") {
      inp.value = v.odgovori[0];
      pokreni(v.odgovori[0]);
      p.className = "poruka ok";
      p.innerHTML = `<strong>Rešenje: <code>${esc(v.odgovori[0])}</code></strong><p>${v.zasto}</p><p>Pregled ispod pokazuje rešenje. Klikni „Proveri i pokreni” da vežba bude urađena.</p>`;
    }
  });
  inp.addEventListener("keydown", e => { if (e.key === "Enter") proveri(); });
  return el;
}

const TIPOVI = { greska: ["Pronađi grešku", vezbaGreska], kviz: ["Pitanje", vezbaKviz], dopuni: ["Dopuni kod", vezbaDopuni] };
function vezba(v, lid, i, rb, ukupno) {
  const id = `${lid}-${i}`;
  const [ime, fn] = TIPOVI[v.tip];
  const el = document.createElement("div");
  el.className = "vezba" + (gotovo.has(id) ? " uradjena" : "");
  el.dataset.id = id;
  el.innerHTML = `<div class="vezba-zag"><span class="v-rb" aria-hidden="true">${gotovo.has(id) ? "✓" : rb}</span><div><small>${v.dodatna ? "Dodatna vežba" : `Vežba ${rb} od ${ukupno}`} · ${ime}</small><h3>${v.naslov || v.zadatak || "Proveri da li razumeš"}</h3></div><span class="oznaka st">${gotovo.has(id) ? "Urađeno" : "Nije urađeno"}</span></div>`;
  el.appendChild(fn(v, id));
  return el;
}


/* ---------- Vremenska linija (lekcija Osnove): from, 50%, to ---------- */
const VL_CSS = `.tekst {
  font-family: "Epilogue", sans-serif;
  font-size: 4rem;
  font-weight: 800;
  margin: 0 auto;
  width: max-content;
  animation: put 2s linear both paused;
}

@keyframes put {
  from {
    opacity: 0;
    transform: translateX(-160px);
  }
  50% {
    opacity: 1;
    transform: none;
    color: #111111;
  }
  to {
    transform: translateX(160px);
    color: #e9690a;
  }
}`;
const VL_KADROVI = [
  [0, "from (0%)", "tekst je providan (opacity: 0) i pomeren 160px ulevo"],
  [50, "50%", "tekst je potpuno vidljiv i stoji na svom mestu"],
  [100, "to (100%)", "tekst je pomeren 160px udesno i narandžast"]
];
function vremenskaLinija() {
  const el = document.createElement("div");
  el.className = "vl";
  el.innerHTML = `<div class="vl-gore"><div class="vl-pr pregled"><iframe title="Vremenska linija" style="height:170px"></iframe></div>
      <div class="vl-kod blok"><div class="blok-zag"><span>@keyframes put (traje 2s)</span></div><pre><code>${boji(VL_CSS.slice(VL_CSS.indexOf("@keyframes")), "css")}</code></pre></div></div>
    <div class="vl-kontrola">
      <button type="button" class="dug" data-a="pusti">▶ Pusti</button>
      <div class="vl-traka">
        <input type="range" min="0" max="100" step="1" value="0" aria-label="Trenutak u animaciji">
        <div class="vl-oznake">${VL_KADROVI.map(([p, n]) => `<span style="left:${p}%">${n}</span>`).join("")}</div>
      </div>
    </div>
    <p class="vl-opis poruka info" aria-live="polite"></p>`;
  const f = $("iframe", el), r = $("input", el), opis = $(".vl-opis", el);
  const postavi = () => {
    const pct = +r.value;
    try { const a = f.contentDocument.getAnimations()[0]; if (a) { a.pause(); a.currentTime = pct / 100 * 2000; } } catch (e) {}
    const sek = (pct / 100 * 2).toFixed(2).replace(/0$/, "");
    const tacan = VL_KADROVI.find(([p]) => p === pct);
    let t;
    if (tacan) t = `<strong>${sek}s, ključni kadar ${tacan[1]}:</strong> ${tacan[2]}.`;
    else {
      const [a, b] = pct < 50 ? [VL_KADROVI[0], VL_KADROVI[1]] : [VL_KADROVI[1], VL_KADROVI[2]];
      const deo = Math.round((pct - a[0]) / (b[0] - a[0]) * 100);
      t = `<strong>${sek}s (${pct}%):</strong> između kadrova ${a[1]} i ${b[1]}, ${deo}% puta. Ove kadrove niko nije napisao, pregledač ih računa sam.`;
    }
    opis.innerHTML = t;
    r.style.setProperty("--p", pct + "%");
  };
  f.addEventListener("load", postavi);
  f.srcdoc = dokument('<p class="tekst">Zdravo!</p>', VL_CSS);
  r.addEventListener("input", postavi);
  let raf = null;
  $("[data-a=pusti]", el).addEventListener("click", e => {
    const b = e.currentTarget;
    if (raf) { cancelAnimationFrame(raf); raf = null; b.textContent = "▶ Pusti"; return; }
    if (+r.value >= 100) r.value = 0;
    b.textContent = "❚❚ Stani";
    let pre = performance.now();
    const korak = t => {
      const v = Math.min(100, +r.value + (t - pre) / 20); pre = t;
      r.value = v; postavi();
      if (v < 100) raf = requestAnimationFrame(korak); else { raf = null; b.textContent = "▶ Pusti"; }
    };
    raf = requestAnimationFrame(korak);
  });
  return el;
}
/* ---------- Graditelj (lekcija Osnove) ---------- */
const KF = {
  ulaz: "@keyframes ulaz {\n  from {\n    opacity: 0;\n    transform: translateX(-60px);\n  }\n  to {\n    opacity: 1;\n    transform: none;\n  }\n}",
  skok: "@keyframes skok {\n  0%, 100% {\n    transform: none;\n  }\n  50% {\n    transform: translateY(-40px);\n  }\n}",
  okret: "@keyframes okret {\n  to {\n    transform: rotate(360deg);\n  }\n}",
  treptaj: "@keyframes treptaj {\n  50% {\n    opacity: 0;\n  }\n}",
  boja: "@keyframes boja {\n  to {\n    color: #e9690a;\n    letter-spacing: 0.2em;\n  }\n}"
};
function graditelj() {
  const el = document.createElement("section");
  el.innerHTML = `<h2>Sastavi animaciju</h2>
    <p>Menjaj delove svojstva <code>animation</code> i gledaj šta se dešava. Kod ispod se piše sam. Za stanje pre i posle (<code>animation-fill-mode</code>) postavi kašnjenje na 1s, ponavljanje na 1 i pusti ponovo: sa <code>none</code> tekst se vidi dok čeka, pa skoči; sa <code>backwards</code> čeka u izgledu iz <code>from</code>; sa <code>forwards</code> posle kraja ostaje kao u <code>to</code>.</p>
    <div class="graditelj">
      <div class="kontrole">
        <label>@keyframes <select data-k="ime">${Object.keys(KF).map(k => `<option>${k}</option>`).join("")}</select></label>
        <label><span>trajanje <output data-o="tr">1.2s</output></span><input type="range" data-k="tr" min="0.2" max="5" step="0.1" value="1.2"></label>
        <label>ritam <select data-k="ritam"><option>ease</option><option>linear</option><option>ease-in</option><option selected>ease-out</option><option>ease-in-out</option><option>steps(5)</option><option>cubic-bezier(0.2, 0.8, 0.3, 1.3)</option></select></label>
        <label><span>kašnjenje <output data-o="ka">0s</output></span><input type="range" data-k="ka" min="0" max="2" step="0.1" value="0"></label>
        <label>ponavljanje <select data-k="pon"><option>1</option><option>2</option><option>3</option><option selected>infinite</option></select></label>
        <label>smer <select data-k="smer"><option>normal</option><option>reverse</option><option selected>alternate</option><option>alternate-reverse</option></select></label>
        <label>stanje pre i posle (fill-mode) <select data-k="isp"><option>none</option><option>forwards</option><option>backwards</option><option>both</option></select></label>
      </div>
      <div class="g-desno">
        <div class="g-pregled"></div>
        <div class="blok"><div class="blok-zag"><span>Tvoj CSS</span><button type="button" class="dug">Kopiraj</button></div><pre><code class="g-kod"></code></pre></div>
      </div>
    </div>`;
  const pr = okvirPregleda("", "", 200);
  $(".g-pregled", el).appendChild(pr.box);
  const html = '<p class="tekst">Tekst</p>';
  let css = "";
  const val = k => $(`[data-k="${k}"]`, el).value;
  const crtaj = () => {
    $('[data-o="tr"]', el).textContent = val("tr") + "s";
    $('[data-o="ka"]', el).textContent = val("ka") + "s";
    const ka = +val("ka") ? ` ${val("ka")}s` : "";
    const isp = val("isp") !== "none" ? ` ${val("isp")}` : "";
    const smer = val("smer") !== "normal" ? ` ${val("smer")}` : "";
    const pon = val("pon") !== "1" ? ` ${val("pon")}` : "";
    css = `.tekst {\n  font-family: "Epilogue", sans-serif;\n  font-size: 4rem;\n  font-weight: 800;\n  margin: 0 auto;\n  width: max-content;\n  animation: ${val("ime")} ${val("tr")}s ${val("ritam")}${ka}${pon}${smer}${isp};\n}\n\n${KF[val("ime")]}`;
    $(".g-kod", el).innerHTML = boji(css, "css");
    pr.pr.postavi(html, css);
  };
  el.addEventListener("input", e => { if (e.target.dataset.k) crtaj(); });
  $(".blok-zag .dug", el).addEventListener("click", async e => {
    try { await navigator.clipboard.writeText(css); e.target.textContent = "Kopirano ✓"; } catch (err) { e.target.textContent = "Nije uspelo"; }
    setTimeout(() => e.target.textContent = "Kopiraj", 1800);
  });
  crtaj();
  return el;
}

/* ---------- Četiri ritma (lekcija Osnove) ---------- */
const RITAM_KRIVE = [
  ["linear", "linear", "M0,100 L100,0", "ista brzina sve vreme", "tekst-u-krugu", "Tekst u krugu, traka"],
  ["ease-in-out", "ease-in-out", "M0,100 C42,100 58,0 100,0", "polako krene, ubrza, polako stane", "dah", "Dah, podvlaka"],
  ["steps(5)", "steps(5)", "M0,100 H20 V80 H40 V60 H60 V40 H80 V20 H100 V0", "bez prelaza, samo skokovi", "kucanje", "Kucanje"],
  ["cubic-bezier(0.2, 0.8, 0.3, 1.3)", "cubic-bezier(0.2, 0.8, 0.3, 1.3)", "M0,100 C20,20 30,-30 100,0", "pređe cilj i vrati se (odskok)", "slova-padaju", "Slova padaju"]
];
function ritmovi() {
  const el = document.createElement("div");
  el.className = "ritmovi";
  el.innerHTML = RITAM_KRIVE.map(([ime, fn, put, opis, lid, gde]) => `<figure class="ritam">
      <svg viewBox="-10 -26 120 140" aria-hidden="true"><path class="r-osa" d="M0,0 V100 H100"/><path class="r-cilj" d="M0,0 H100"/><path class="r-kriva" d="${put}"/><text x="50" y="112" text-anchor="middle">vreme →</text></svg>
      <div class="r-staza" aria-hidden="true"><i style="animation-timing-function:${fn}"></i></div>
      <figcaption><code>${ime}</code><span>${opis}</span><a href="#${lid}">U lekciji: ${gde}</a></figcaption>
    </figure>`).join("");
  return el;
}

/* ---------- Trka ritmova (lekcija Ritam) ---------- */
const ODSKOK_LOPTE = "linear(0, 0.063, 0.25, 0.563, 1 36.4%, 0.812, 0.75, 0.813, 1 72.7%, 0.953, 0.938, 0.953, 1 90.9%, 0.984, 1)";
const STAZE = [
  ["linear", "linear", "mašina"],
  ["ease", "ease", "podrazumevano"],
  ["ease-in", "ease-in", "za izlazak"],
  ["ease-out", "ease-out", "za ulazak"],
  ["ease-in-out", "ease-in-out", "s mesta na mesto"],
  ["steps(6)", "steps(6)", "skokovi"],
  ["cubic-bezier(…)", "cubic-bezier(0.34, 1.56, 0.64, 1)", "odskok: pređe cilj i vrati se"],
  ["cubic-bezier(…)", "cubic-bezier(0.36, 0, 0.66, -0.56)", "zalet: malo unazad, pa udar"],
  ["linear(…)", ODSKOK_LOPTE, "lopta: odskoči tri puta"]
];
function trka() {
  const el = document.createElement("div");
  el.className = "trka";
  el.innerHTML = `<div class="alati t-alati"><button type="button" class="dug akcenat" data-a="kreni">▶ Pokreni trku</button>
      <label>Trajanje <input type="range" min="0.5" max="4" step="0.1" value="1.6" data-k="d"> <output>1.6s</output></label>
      <label class="cek"><input type="checkbox" data-k="pon"><span>ponavljaj</span></label></div>
    <div class="staze">${STAZE.map(([ime, fn, opis]) => `<div class="staza"><div class="s-ime" title="${fn}"><code>${ime}</code><small>${opis}</small></div><div class="s-put" aria-hidden="true"><i style="--fn:${fn}"></i></div></div>`).join("")}</div>`;
  const d = $("[data-k=d]", el), pon = $("[data-k=pon]", el), staze = $(".staze", el);
  const kreni = () => {
    staze.classList.remove("krece"); void staze.offsetWidth;
    staze.style.setProperty("--d", d.value + "s");
    staze.classList.toggle("stalno", pon.checked);
    staze.classList.add("krece");
  };
  $("[data-a=kreni]", el).addEventListener("click", kreni);
  d.addEventListener("input", () => { $("output", el).textContent = d.value + "s"; staze.style.setProperty("--d", d.value + "s"); });
  pon.addEventListener("change", kreni);
  return el;
}

/* ---------- Editor krive cubic-bezier (lekcija Ritam) ---------- */
const KRIVE = [
  ["ease", [0.25, 0.1, 0.25, 1]], ["ease-in", [0.42, 0, 1, 1]], ["ease-out", [0, 0, 0.58, 1]], ["ease-in-out", [0.42, 0, 0.58, 1]],
  ["odskok", [0.34, 1.56, 0.64, 1]], ["zalet", [0.36, -0.4, 0.5, 1]], ["oštro pa meko", [0.16, 1, 0.3, 1]]
];
function kriva() {
  const el = document.createElement("div");
  el.className = "kriva";
  const X = x => x * 200, Y = y => (1 - y) * 200;
  el.innerHTML = `<div class="k-levo">
      <svg viewBox="-20 -105 240 410" class="k-svg" role="img" aria-label="Kriva ritma, povuci tačke">
        <rect x="0" y="0" width="200" height="200" class="k-okvir"/>
        <line x1="0" y1="0" x2="200" y2="0" class="k-cilj"/>
        <text x="204" y="4" class="k-tx">cilj</text><text x="204" y="204" class="k-tx">početak</text>
        <text x="100" y="222" text-anchor="middle" class="k-tx">vreme →</text>
        <line class="k-r1"/><line class="k-r2"/><path class="k-put"/>
        <circle r="11" class="k-t" data-t="1" tabindex="0"/><circle r="11" class="k-t" data-t="2" tabindex="0"/>
      </svg></div>
    <div class="k-desno">
      <div class="k-pre">${KRIVE.map(([n], i) => `<button type="button" class="dug" data-p="${i}">${n}</button>`).join("")}</div>
      <div class="k-demo" aria-hidden="true"><div class="k-staza"><i></i></div><span class="k-rec">ritam</span></div>
      <div class="blok"><div class="blok-zag"><span>Tvoj ritam</span><button type="button" class="dug" data-a="kop">Kopiraj</button></div><pre><code class="k-kod"></code></pre></div>
      <p class="k-opis"></p>
    </div>`;
  let b = [0.34, 1.56, 0.64, 1];
  const svg = $("svg", el);
  const fmt = n => (Math.round(n * 100) / 100).toString();
  const opis = () => {
    const [x1, y1, x2, y2] = b;
    if (y1 > 1 || y2 > 1) return "Kriva izlazi <strong>iznad cilja</strong>: pokret pređe svoje mesto i vrati se (odskok).";
    if (y1 < 0 || y2 < 0) return "Kriva ide <strong>ispod početka</strong>: pokret se prvo vrati unazad, pa krene (zalet).";
    if (Math.abs(x1 - y1) < 0.02 && Math.abs(x2 - y2) < 0.02) return "Kriva je prava linija: to je <code>linear</code>, ista brzina sve vreme.";
    const kraj = x2 === 1 ? 9 : (1 - y2) / (1 - x2), pocetak = x1 === 0 ? 9 : y1 / x1;
    if (pocetak < 1 && kraj > 1) return "Strmo na kraju: pokret ubrzava i udari u cilj, kao <code>ease-in</code>. Dobro za izlazak.";
    if (pocetak > 1 && kraj < 1) return "Strmo na početku, ravno na kraju: brzo krene i mirno stane, kao <code>ease-out</code>. Dobro za ulazak.";
    return "Ravno na oba kraja: polako krene i polako stane, kao <code>ease-in-out</code>.";
  };
  const crtaj = () => {
    const [x1, y1, x2, y2] = b;
    $(".k-put", el).setAttribute("d", `M0,200 C${X(x1)},${Y(y1)} ${X(x2)},${Y(y2)} 200,0`);
    const r1 = $(".k-r1", el), r2 = $(".k-r2", el);
    r1.setAttribute("x1", 0); r1.setAttribute("y1", 200); r1.setAttribute("x2", X(x1)); r1.setAttribute("y2", Y(y1));
    r2.setAttribute("x1", 200); r2.setAttribute("y1", 0); r2.setAttribute("x2", X(x2)); r2.setAttribute("y2", Y(y2));
    const [t1, t2] = $$(".k-t", el);
    t1.setAttribute("cx", X(x1)); t1.setAttribute("cy", Y(y1)); t2.setAttribute("cx", X(x2)); t2.setAttribute("cy", Y(y2));
    const fn = `cubic-bezier(${b.map(fmt).join(", ")})`;
    $(".k-kod", el).innerHTML = boji(`animation-timing-function: ${fn};`, "css");
    $(".k-demo", el).style.setProperty("--fn", fn);
    $(".k-opis", el).innerHTML = opis();
  };
  let vuce = null;
  const tacka = e => { const p = svg.createSVGPoint(); p.x = e.clientX; p.y = e.clientY; return p.matrixTransform(svg.getScreenCTM().inverse()); };
  const pomeri = (t, x, y) => {
    x = Math.min(1, Math.max(0, x)); y = Math.min(1.5, Math.max(-0.5, y));
    if (t === 1) { b[0] = x; b[1] = y; } else { b[2] = x; b[3] = y; }
    crtaj();
  };
  svg.addEventListener("pointerdown", e => { const c = e.target.closest(".k-t"); if (!c) return; vuce = +c.dataset.t; svg.setPointerCapture(e.pointerId); e.preventDefault(); });
  svg.addEventListener("pointermove", e => { if (!vuce) return; const p = tacka(e); pomeri(vuce, p.x / 200, 1 - p.y / 200); });
  svg.addEventListener("pointerup", () => { vuce = null; });
  svg.addEventListener("keydown", e => {   // tastatura: strelice pomeraju izabranu tačku
    const c = e.target.closest(".k-t"); if (!c) return;
    const t = +c.dataset.t, k = { ArrowLeft: [-0.05, 0], ArrowRight: [0.05, 0], ArrowUp: [0, 0.05], ArrowDown: [0, -0.05] }[e.key];
    if (!k) return; e.preventDefault();
    const [x, y] = t === 1 ? [b[0], b[1]] : [b[2], b[3]];
    pomeri(t, x + k[0], y + k[1]);
  });
  el.addEventListener("click", async e => {
    const p = e.target.closest("[data-p]");
    if (p) { b = [...KRIVE[+p.dataset.p][1]]; crtaj(); }
    if (e.target.dataset.a === "kop") {
      try { await navigator.clipboard.writeText(`animation-timing-function: cubic-bezier(${b.map(fmt).join(", ")});`); e.target.textContent = "Kopirano ✓"; } catch (err) { e.target.textContent = "Nije uspelo"; }
      setTimeout(() => e.target.textContent = "Kopiraj", 1800);
    }
  });
  crtaj();
  return el;
}

/* ---------- Tipografska laboratorija (lekcija Fontovi) ---------- */
const LAB_FONTOVI = [
  ["Epilogue", '"Epilogue", Arial, sans-serif', "Epilogue je <strong>varijabilni</strong> font i učitan je sa rasponom <code>wght@100..900</code>: svaki broj daje drugačiju debljinu, pa debljina može glatko da se animira."],
  ["Inter", '"Inter", Arial, sans-serif', "Inter je ovde učitan samo u debljinama <code>400</code> i <code>500</code>. Pomeri klizač za debljinu: slova ne tanje i ne debljaju glatko, nego <strong>skaču</strong> (a iznad 600 pregledač sam „podeblja” slova, što izgleda lošije od pravog fonta)."],
  ["Courier Prime", '"Courier Prime", "Courier New", monospace', "Courier Prime ima samo jednu debljinu (400). Svi znakovi su iste širine (<em>monospace</em>), pa je jedinica <code>ch</code> tačna širina jednog znaka. Zato se koristi za kucanje."]
];
function tipografskiLab() {
  const el = document.createElement("section");
  el.innerHTML = `<h2>Probaj tipografiju</h2>
    <p>Menjaj font, debljinu i razmak slova. Kod ispod se piše sam. Uporedi kako se debljina menja kod varijabilnog i kod običnog fonta.</p>
    <div class="graditelj tip-lab">
      <div class="kontrole">
        <label>font-family <select data-k="font">${LAB_FONTOVI.map(([n], i) => `<option value="${i}">${n}</option>`).join("")}</select></label>
        <label><span>font-weight <output data-o="w">300</output></span><input type="range" data-k="w" min="100" max="900" step="1" value="300"></label>
        <label><span>letter-spacing <output data-o="ls">0em</output></span><input type="range" data-k="ls" min="-0.06" max="0.4" step="0.01" value="0"></label>
        <label><span>font-size <output data-o="fs">4rem</output></span><input type="range" data-k="fs" min="1" max="6" step="0.1" value="4"></label>
        <label class="cek"><input type="checkbox" data-k="up"><span>text-transform: uppercase</span></label>
      </div>
      <div class="g-desno">
        <div class="pregled"><iframe title="Tipografija" style="height:230px"></iframe></div>
        <p class="poruka info lab-opis"></p>
        <div class="blok"><div class="blok-zag"><span>Tvoj CSS</span></div><pre><code class="g-kod"></code></pre></div>
      </div>
    </div>`;
  const f = $("iframe", el);
  const val = k => $(`[data-k="${k}"]`, el);
  let css = "";
  const crtaj = () => {
    const [, fam, opis] = LAB_FONTOVI[+val("font").value];
    const w = val("w").value, ls = (+val("ls").value).toFixed(2).replace(/\.?0+$/, "") || "0", fs = val("fs").value;
    $('[data-o="w"]', el).textContent = w;
    $('[data-o="ls"]', el).textContent = ls + "em";
    $('[data-o="fs"]', el).textContent = fs + "rem";
    css = `.rec {\n  font-family: ${fam};\n  font-size: ${fs}rem;\n  font-weight: ${w};\n  letter-spacing: ${ls}em;${val("up").checked ? "\n  text-transform: uppercase;" : ""}\n}`;
    $(".g-kod", el).innerHTML = boji(css, "css");
    $(".lab-opis", el).innerHTML = opis;
    try { const s = f.contentDocument.getElementById("lab"); if (s) s.textContent = css + "\n.rec{margin:0;text-align:center;line-height:1.1}"; } catch (e) {}
  };
  f.addEventListener("load", crtaj);
  f.srcdoc = dokument('<p class="rec">pesnikinja</p>', "").replace("</style><body>", '</style><style id="lab"></style><body>');
  el.addEventListener("input", e => { if (e.target.dataset.k) crtaj(); });
  return el;
}

/* ---------- Manje pokreta: dva pregleda jedan pored drugog ---------- */
function rmUporedi(html, css) {
  const el = document.createElement("section");
  const ukljuceno = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  el.innerHTML = `<h2>Isti kod, dva korisnika</h2>
    <p>Levo je stranica kakvu vidi većina ljudi. Desno je ista stranica za nekoga ko je u sistemu uključio „manje pokreta”. Kod je isti, razlika je samo u podešavanju sistema.</p>
    <div class="rm-dva"><div><b>Običan korisnik</b><div class="rm-a"></div></div><div><b>Uključeno „manje pokreta”</b><div class="rm-b"></div></div></div>
    <div class="poruka ${ukljuceno ? "ne" : "info"}">${ukljuceno
      ? "<strong>Na ovom računaru je „manje pokreta” uključeno.</strong><p>Zato i levi pregled miruje. Upravo ovo se dešava na mnogim računarima u učionici: kod je ispravan, a animacije se ne vide.</p>"
      : "<strong>Na ovom računaru je „manje pokreta” isključeno.</strong><p>Zato levi pregled radi normalno. Desni pregled pokazuje šta bi se videlo da je opcija uključena.</p>"}</div>`;
  $(".rm-a", el).appendChild(okvirPregleda(html, css, 220).box);
  $(".rm-b", el).appendChild(okvirPregleda(html, simRM(css), 220).box);
  return el;
}

/* ---------- Pogodi pa proveri ----------
   Za svaku izmenu jednog broja: student prvo izabere šta misli da će se
   desiti, pa dobije objašnjenje i dva pregleda (pre i posle izmene). */
// redovi koji su se promenili (za prikaz „− staro / + novo”)
function razlikaRedova(pre, posle) {
  const A = pre.split("\n").map(x => x.trim()).filter(Boolean), B = posle.split("\n").map(x => x.trim()).filter(Boolean);
  const minus = (X, Y) => { const ost = [...Y]; return X.filter(x => { const i = ost.indexOf(x); if (i < 0) return true; ost.splice(i, 1); return false; }); };
  return [minus(A, B).slice(0, 4), minus(B, A).slice(0, 4)];
}
function pogodiBlok(l, css, html) {
  const el = document.createElement("div");
  el.className = "pogodi";
  l.pogodi.forEach((p, k) => {
    const posle = p.izmena.reduce((c, [a, b]) => c.split(a).join(b), css);
    const posleHtml = (p.izmenaHtml || []).reduce((c, [a, b]) => c.split(a).join(b), html);
    const [rc, dc] = razlikaRedova(css, posle), [rh, dh] = razlikaRedova(html, posleHtml);
    const ne = [...rc, ...rh], da = [...dc, ...dh];
    const brzina = p.brzina || 0.5;
    const kar = document.createElement("div");
    kar.className = "pg";
    kar.innerHTML = `<div class="pg-zag"><span class="pg-br">${k + 1}</span><div><small>Izmena</small><b>${p.promena}</b></div></div>
      <div class="pg-diff">${ne.map(x => `<span class="d-ne">− <code>${esc(x)}</code></span>`).join("")}${da.map(x => `<span class="d-da">+ <code>${esc(x)}</code></span>`).join("")}${da.length ? "" : '<span class="d-da">+ <em>(red je obrisan)</em></span>'}</div>
      <p class="pg-pit">Šta misliš, šta će se desiti?</p>
      <div class="opcije">${p.opcije.map((o, i) => `<button type="button" data-i="${i}">${o}</button>`).join("")}</div>
      <div class="poruka" aria-live="polite"></div>
      <div class="pg-rez" hidden>
        ${p.gledaj ? `<p class="pg-gledaj"><b>Gledaj:</b> ${p.gledaj}</p>` : ""}
        ${p.simRM ? '<p class="sim-rm">Oba pregleda rade kao da je u sistemu uključeno „manje pokreta”.</p>' : ""}
        <div class="alati pg-alati"><button type="button" class="dug akcenat" data-a="oba">↻ Pusti oba zajedno</button><button type="button" class="dug" data-a="pauza" aria-pressed="false">❚❚ Pauza</button>
          <label>Brzina <select data-a="brzina">${[0.25, 0.5, 1, 2, 4].map(b => `<option value="${b}" ${b === brzina ? "selected" : ""}>${b}×</option>`).join("")}</select></label></div>
        <div class="pg-dva"><div class="pg-pre"><b>Pre izmene</b><div class="pg-a"></div></div><div class="pg-posle"><b>Posle izmene</b><div class="pg-b"></div></div></div>
      </div>`;
    let A, B;
    const brz = () => +$("[data-a=brzina]", kar).value;
    const pusti = () => { [A, B].forEach(x => { x.pr.ponovo(); x.pr.brzina(brz()); x.pr.pauza(false); }); const pb = $("[data-a=pauza]", kar); pb.setAttribute("aria-pressed", "false"); pb.textContent = "❚❚ Pauza"; };
    $(".opcije", kar).addEventListener("click", e => {
      const b = e.target.closest("button"); if (!b) return;
      const i = +b.dataset.i, ok = i === p.tacno;
      $$(".opcije button", kar).forEach(x => x.classList.toggle("tacno", +x.dataset.i === p.tacno));
      if (!ok) b.classList.add("pogresno");
      const m = $(".poruka", kar);
      m.className = "poruka " + (ok ? "ok" : "ne");
      m.innerHTML = `<strong>${ok ? "✓ Pogodio/la si!" : "✗ Nije to, ali sad znaš."}</strong><p>${p.zasto}</p>`;
      const rez = $(".pg-rez", kar);
      if (rez.hidden) {
        rez.hidden = false;
        const pv = p.simRM ? simRM : (x => x);
        A = okvirPregleda(html, pv(css), p.visina || 190);
        B = okvirPregleda(posleHtml, pv(posle), p.visina || 190);
        $(".pg-a", kar).appendChild(A.box); $(".pg-b", kar).appendChild(B.box);
        A.pr.brzina(brz()); B.pr.brzina(brz());
      }
    });
    $(".pg-alati", kar).addEventListener("click", e => {
      const b = e.target.closest("button"); if (!b || !A) return;
      if (b.dataset.a === "oba") pusti();
      if (b.dataset.a === "pauza") {
        const pz = b.getAttribute("aria-pressed") !== "true";
        b.setAttribute("aria-pressed", pz); b.textContent = pz ? "▶ Nastavi" : "❚❚ Pauza";
        A.pr.pauza(pz); B.pr.pauza(pz);
      }
    });
    $("[data-a=brzina]", kar).addEventListener("change", () => { if (A) { A.pr.brzina(brz()); B.pr.brzina(brz()); } });
    el.appendChild(kar);
  });
  return el;
}

/* ---------- Stranice ---------- */
// srpska množina: 2, 3, 4, 22, 33... vežbe; ostalo vežbi (11-14 su izuzetak)
const vezbiRec = n => (n % 10 >= 2 && n % 10 <= 4 && !(n % 100 >= 12 && n % 100 <= 14)) ? "vežbe" : "vežbi";
const main = $("#sadrzaj");
const osnovne = l => l.vezbe.map((v, i) => [v, i]).filter(([v]) => !v.dodatna);
const brojVezbi = l => osnovne(l).length;
const uradjenoU = l => osnovne(l).filter(([v, i]) => gotovo.has(`${l.id}-${i}`)).length;
const ukupnoOsn = () => LEK.reduce((s, l) => s + brojVezbi(l), 0);
const uradjenoOsn = () => LEK.reduce((s, l) => s + uradjenoU(l), 0);

function bocni(aktivno) {
  const b = $("#bocni");
  const uk = ukupnoOsn(), ur = uradjenoOsn();
  b.innerHTML = `<div class="b-napredak"><div><b>Tvoj napredak</b><span>${ur} od ${uk} ${vezbiRec(uk)}</span></div><div class="traka-n" role="progressbar" aria-label="Napredak" aria-valuemin="0" aria-valuemax="${uk}" aria-valuenow="${ur}"><i style="width:${uk ? ur / uk * 100 : 0}%"></i></div></div>
    <a href="#" ${aktivno === "" ? 'aria-current="page"' : ""}><span class="br">✶</span>O kursu</a>
    <h2>Lekcije</h2>
    ${LEK.map((l, i) => {
      const u = uradjenoU(l), n = brojVezbi(l);
      return `<a href="#${l.id}" class="${u === n ? "gotovo" : ""}" ${aktivno === l.id ? 'aria-current="page"' : ""}><span class="br">${u === n ? "✓" : i}</span>${l.kratko}<span class="rez">${u === n ? "gotovo" : `${u}/${n}`}</span></a>`;
    }).join("")}
    <h2>Na kraju</h2>
    ${ZAVRSNI ? `<a href="#zavrsni" class="${gotovo.has("zavrsni") ? "gotovo" : ""}" ${aktivno === "zavrsni" ? 'aria-current="page"' : ""}><span class="br">${gotovo.has("zavrsni") ? "✓" : "★"}</span>Završni zadatak<span class="rez">${gotovo.has("zavrsni") ? "gotovo" : ""}</span></a>` : ""}
    <a href="#pomoc" ${aktivno === "pomoc" ? 'aria-current="page"' : ""}><span class="br">?</span>Kad nešto ne radi</a>
    <a href="#referenca" ${aktivno === "referenca" ? 'aria-current="page"' : ""}><span class="br">≡</span>Referenca</a>
    <h2>Dodatak</h2>
    <a href="#dodatak" ${aktivno === "dodatak" ? 'aria-current="page"' : ""}><span class="br">+</span>Slika i živ tekst</a>
    <p class="b-gde">Napredak se čuva u ovom pregledaču.</p>`;
}
function osveziNapredak() {
  const uk = ukupnoOsn(), ur = uradjenoOsn();
  $("#napredak").textContent = `${ur} od ${uk} ${vezbiRec(uk)}`;
  $("#vrh-traka").style.width = (uk ? ur / uk * 100 : 0) + "%";
  bocni(trenutno);
  $$(".vezba.uradjena").forEach(v => { $(".oznaka.st", v).textContent = "Urađeno"; $(".v-rb", v).textContent = "✓"; });
  const l = LEK.find(x => x.id === trenutno);
  if (l) {
    const u = uradjenoU(l), n = brojVezbi(l);
    const ln = $(".l-napredak");
    if (ln) { $("i", ln).style.width = (u / n * 100) + "%"; $("span", ln).textContent = u === n ? "Lekcija završena ✓" : `Vežbe: ${u} od ${n}`; }
    const kraj = $(".kraj-lekcije");
    if (kraj) kraj.hidden = u !== n;
  }
}

function pocetna() {
  const naslov = "Tekst u pokretu";
  let k = 0;
  const slova = [...naslov].map(c => c === " " ? '<span class="razmak" aria-hidden="true"> </span>' : `<span style="--i:${k++}" aria-hidden="true">${c}</span>`).join("");
  const sledeca = LEK.find(l => uradjenoU(l) < brojVezbi(l));
  const poceo = uradjenoOsn() > 0;
  main.innerHTML = `<div class="strana">
    <section class="heroj">
      <div class="h-tekst">
        <p class="put">Kurs CSS animacija tipografije</p>
        <h1 aria-label="${naslov}" title="Klikni da slova padnu ponovo">${slova}</h1>
        <p class="lead">Nauči da pokreneš tipografiju samo pomoću CSS-a. Kurs ide od osnova do naprednih efekata, korak po korak.</p>
        <p class="h-opis">U svakoj lekciji gledaš živi primer, klikom na kod dobijaš objašnjenje, menjaš kod u editoru i na kraju sam tražiš i popravljaš greške.</p>
        <div class="alati"><a class="dug glavno veliko" href="#osnove">Započni kurs →</a><span class="h-info">${LEK.length} lekcija · ${LEK.reduce((x, l) => x + l.vezbe.length, 0)} ${vezbiRec(LEK.reduce((x, l) => x + l.vezbe.length, 0))}${ZAVRSNI ? " · završni zadatak" : ""}</span></div>
      </div>
      <div class="h-scena" aria-hidden="true">
        <div class="h-red"><small>Slova padaju</small><span class="m-pada h-vel"><span style="--i:0">M</span><span style="--i:1">i</span><span style="--i:2">n</span><span style="--i:3">a</span></span></div>
        <div class="h-red"><small>Cink</small><span class="m-cink"><span style="--i:0">cink</span><span style="--i:1">cink</span><span style="--i:2">cink</span></span></div>
        <div class="h-red"><small>Dah</small><span class="m-dah">vazduh</span></div>
        <div class="h-red"><small>Kucanje</small><span class="m-kuc">red po red</span></div>
        <div class="h-red h-traka"><small>Beskonačna traka</small><div class="m-traka"><div><span>pišem ✶ brišem ✶ pišem ponovo ✶</span><span>pišem ✶ brišem ✶ pišem ponovo ✶</span></div></div></div>
      </div>
    </section>
    <div class="kako">
      <div><i>1</i><b>Pogledaj</b><span>živi primer, uz usporavanje i pauzu</span></div>
      <div><i>2</i><b>Razumi</b><span>klik na obeleženi kod otvara fusnotu</span></div>
      <div><i>3</i><b>Probaj</b><span>menjaj kod, pregled se menja dok kucaš</span></div>
      <div><i>4</i><b>Vežbaj</b><span>nađi grešku, popravi je, proveri</span></div>
    </div>
    <h2>Lekcije</h2>
    <p class="pod-h2">Lekcije idu od lakše ka težoj. Posle svake lekcije su vežbe${ZAVRSNI ? ", a na kraju je završni zadatak" : ""}.</p>
    <div class="kartice">${LEK.map((l, i) => { const u = uradjenoU(l), n = brojVezbi(l); return `<a class="kartica${u === n ? " gotova" : ""}" href="#${l.id}"><div class="mini" aria-hidden="true">${l.mini}</div><small>${oznakaLek(l)}</small><b>${l.naslov}</b><p>${l.opis}</p><span class="st">${u === n ? "✓ Završeno" : u ? `${u} od ${n} ${vezbiRec(n)}` : "Nije početo"}</span></a>`; }).join("")}
      ${ZAVRSNI ? `<a class="kartica${gotovo.has("zavrsni") ? " gotova" : ""}" href="#zavrsni"><div class="mini" aria-hidden="true"><span class="m-pada"><span style="--i:0">★</span></span></div><small>Na kraju</small><b>Završni zadatak</b><p>Ubaci bar tri efekta u svoj portfolio sajt: gotov kod, saveti i provera tvog koda.</p><span class="st">${gotovo.has("zavrsni") ? "✓ Završeno" : "Kod spreman za kopiranje"}</span></a>` : ""}
      <a class="kartica" href="#referenca"><div class="mini" aria-hidden="true"><span class="m-ref">animation: …</span></div><small>Podsetnik</small><b>Referenca</b><p>Sva svojstva iz kursa na jednom mestu.</p></a>
      <a class="kartica" href="#pomoc"><div class="mini" aria-hidden="true"><span class="m-ref">F12 ›</span></div><small>Pomoć</small><b>Kad nešto ne radi</b><p>Redosled provera, alati u pregledaču i najčešće greške.</p></a>
    </div>
    <h2>Dodatak</h2>
    <p class="pod-h2">Za radoznale: zašto je tekst na vebu živ i kako je konkretna poezija došla do animacije.</p>
    <div class="kartice"><a class="kartica" href="#dodatak"><div class="mini" aria-hidden="true"><span class="m-piks">Aa</span><span class="m-ziv">Aa</span></div><small>Dodatak</small><b>Tekst kao slika i živ tekst</b><p>Ista reč kao PNG i kao HTML, uvećana osam puta.</p></a></div>
    <p class="napomena-dno">Napredak u vežbama i izmene u editoru pamte se u ovom pregledaču.</p>
  </div>`;
  const h = $(".heroj h1");
  h.addEventListener("click", () => { h.innerHTML = slova; });
}

/* ---------- „Pokaži kako” za Ideje za probu ---------- */
const primeniPredlog = (p, html, css) => [
  (p.izmenaHtml || []).reduce((c, [a, b]) => c.split(a).join(b), html),
  (p.izmena || []).reduce((c, [a, b]) => c.split(a).join(b), css)
];
function diffRedovi(A, B) {      // najduži zajednički podniz, red po red
  const n = A.length, m = B.length, T = Array.from({ length: n + 1 }, () => new Array(m + 1).fill(0));
  for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--) T[i][j] = A[i] === B[j] ? T[i + 1][j + 1] + 1 : Math.max(T[i + 1][j], T[i][j + 1]);
  const out = []; let i = 0, j = 0;
  while (i < n && j < m) { if (A[i] === B[j]) { out.push([" ", A[i]]); i++; j++; } else if (T[i + 1][j] >= T[i][j + 1]) out.push(["-", A[i++]]); else out.push(["+", B[j++]]); }
  while (i < n) out.push(["-", A[i++]]); while (j < m) out.push(["+", B[j++]]);
  return out;
}
function prikazRazlike(pre, posle, jezik) {
  const d = diffRedovi(pre.split("\n"), posle.split("\n"));
  const vazno = d.map((x, i) => x[0] !== " " ? i : -1).filter(i => i >= 0);
  if (!vazno.length) return "";
  const pokazi = new Set(); vazno.forEach(i => { for (let k = i - 2; k <= i + 2; k++) pokazi.add(k); });
  let html = "", preskok = false;
  d.forEach(([z, red], i) => {
    if (!pokazi.has(i)) { if (!preskok) { html += '<span class="r-pre">  …</span>'; preskok = true; } return; }
    preskok = false;
    html += `<span class="r-${z === "+" ? "da" : z === "-" ? "ne" : "isto"}">${z === " " ? " " : z} ${boji(red, jezik) || " "}</span>`;
  });
  return `<div class="pr-kod"><div class="blok-zag"><span>${jezik.toUpperCase()}</span></div><pre><code>${html}</code></pre></div>`;
}
function predlogResenje(p, html, css) {
  const [h2, c2] = primeniPredlog(p, html, css);
  const kod = prikazRazlike(html, h2, "html") + prikazRazlike(css, c2, "css");
  return `${p.objasni ? `<p>${p.objasni}</p>` : ""}${kod}${kod ? `<p class="pr-leg"><span class="d-ne">− red koji se briše</span> <span class="d-da">+ red koji se dodaje</span></p><div class="dopuni-red"><button type="button" class="dug akcenat" data-a="ubaci">Ubaci u editor</button><small>Ovo zamenjuje kod u editoru ispod. „Vrati početni kod” ga vraća.</small></div>` : ""}`;
}
const odeljci = l => [["primer", "Primer"], ["kako", "Kako radi"], ["kod", "Kod"], ...(l.pogodi ? [["pogodi", "Pogodi"]] : []), ["probaj", "Probaj sam"], ["vezbe", "Vežbe"]];
let posmatrac = null;
function lekcija(l) {
  const idx = LEK.indexOf(l);
  const pret = LEK[idx - 1], sled = LEK[idx + 1];
  const html = izvuci(l.primer.html).cist, css = izvuci(l.primer.css).cist;
  const osn = l.vezbe.map((v, i) => [v, i]).filter(([v]) => !v.dodatna);
  const dod = l.vezbe.map((v, i) => [v, i]).filter(([v]) => v.dodatna);
  const brFn = Object.keys(l.napomene).length;
  const ODELJCI = odeljci(l);
  main.innerHTML = `<article class="lekcija">
    <header class="l-zag">
      <p class="put"><a href="#">Kurs</a> / ${l.oznaka || `${oznakaLek(l)} od ${efekti().length}`}</p>
      <h1>${l.naslov}</h1>
      <p class="lead">${l.uvod}</p>
      <div class="l-napredak"><div class="traka-n"><i></i></div><span></span></div>
    </header>
    <nav class="odeljci" aria-label="Delovi lekcije">${ODELJCI.map(([id, t]) => `<button type="button" data-cilj="${id}">${t}</button>`).join("")}</nav>
    <section class="demo" id="o-primer"><div class="s-zag"><h2>Živi primer</h2><span>Uspori ga ili pauziraj da vidiš svaki korak.</span></div></section>
    <section class="tekst" id="o-kako"><h2>Kako radi</h2>${l.objasnjenje}</section>
    <div class="posebno"></div>
    <section class="kod" id="o-kod"><h2>Kod, deo po deo</h2><p>Kod ima ${brFn} fusnota. Klikni na narandžasto obeležen deo, ili dugmetom „Kreni redom” prođi kroz sve.</p><div class="blokovi"></div>
      <details class="sve-fusnote"><summary>Prikaži sve fusnote kao spisak</summary><ol>${Object.entries(l.napomene).map(([n, t]) => `<li value="${n}">${t}</li>`).join("")}</ol></details>
    </section>
    ${l.pogodi ? `<section class="pogodi-s" id="o-pogodi"><h2>Pogodi pa proveri</h2><p>Svaka kartica menja samo jedan deo koda. Pre nego što vidiš rezultat, izaberi šta misliš da će se desiti. Tako se najbrže uči šta koji broj radi.</p><div class="pg-mesto"></div></section>` : ""}
    <section class="probaj" id="o-probaj"><h2>Probaj sam</h2><p>Kod iz primera je sada tvoj. Menjaj ga i gledaj pregled. Izmene se pamte, a „Vrati početni kod” ih briše.</p>
      <div class="predlozi-k"><b>Ideje za probu</b><ul class="predlozi">${l.predlozi.map((p, i) => `<li data-p="${i}"><div class="pr-red"><span>${typeof p === "string" ? p : p.t}</span>${typeof p === "string" ? "" : '<button type="button" class="dug pr-dug" aria-expanded="false">Pokaži kako</button>'}</div><div class="pr-res" hidden></div></li>`).join("")}</ul></div>
      <div class="ed-mesto"></div>
    </section>
    <section class="vezbe" id="o-vezbe"><h2>Vežbe</h2><p>U vežbi „Pronađi grešku” prvo klikneš na red za koji misliš da je pogrešan i saznaš zašto jeste ili nije, a onda grešku sam popraviš.</p>
      <div class="v-osn"></div>
      <div class="kraj-lekcije" hidden><b>✓ Lekcija je završena.</b><span>${sled ? `Sledeća je „${sled.naslov}”.` : (ZAVRSNI ? "Ostao je još završni zadatak." : "Ovo je bila poslednja lekcija. Za ponavljanje pogledaj referencu.")}</span>${sled ? `<a class="dug akcenat" href="#${sled.id}">Sledeća lekcija →</a>` : (ZAVRSNI ? '<a class="dug akcenat" href="#zavrsni">Završni zadatak →</a>' : '<a class="dug akcenat" href="#referenca">Referenca →</a>')}</div>
      ${dod.length ? `<details class="dodatne"><summary><b>Dodatne vežbe (${dod.length})</b><span>Za one koji žele više. Ne ulaze u obavezni napredak.</span></summary><div class="v-dod"></div></details>` : ""}
    </section>
    <nav class="dalje" aria-label="Lekcije">
      ${pret ? `<a href="#${pret.id}"><small>← Prethodna</small>${pret.naslov}</a>` : '<a href="#"><small>← Nazad</small>O kursu</a>'}
      ${sled ? `<a class="sl" href="#${sled.id}"><small>Sledeća →</small>${sled.naslov}</a>` : (ZAVRSNI ? '<a class="sl" href="#zavrsni"><small>Na kraju →</small>Završni zadatak</a>' : '<a class="sl" href="#referenca"><small>Na kraju →</small>Referenca</a>')}
    </nav>
  </article>`;
  const demo = okvirPregleda(html, css);
  $(".demo", main).appendChild(demo.box);
  if (l.posebno === "graditelj") $(".posebno", main).appendChild(graditelj());
  if (l.posebno === "tipografija") $(".posebno", main).appendChild(tipografskiLab());
  if (l.posebno === "manje-pokreta") $(".posebno", main).appendChild(rmUporedi(html, css));
  const vlm = $(".vl-mesto", main); if (vlm) vlm.appendChild(vremenskaLinija());
  const rtm = $(".ritmovi-mesto", main); if (rtm) rtm.appendChild(ritmovi());
  const trm = $(".trka-mesto", main); if (trm) trm.appendChild(trka());
  const krm = $(".kriva-mesto", main); if (krm) krm.appendChild(kriva());
  if (l.pogodi) $(".pg-mesto", main).appendChild(pogodiBlok(l, css, html));
  const bl = $(".blokovi", main);
  bl.appendChild(blokKoda("HTML", l.primer.html, "html", l.napomene));
  bl.appendChild(blokKoda("CSS", l.primer.css, "css", l.napomene));
  const ed = editor($(".probaj .ed-mesto", main), { html, css, kljuc: l.id });
  $(".predlozi", main).addEventListener("click", e => {
    const li = e.target.closest("li[data-p]"); if (!li) return;
    const p = l.predlozi[+li.dataset.p]; if (typeof p === "string") return;
    const res = $(".pr-res", li), dug = $(".pr-dug", li);
    if (e.target === dug) {
      if (!res.innerHTML) res.innerHTML = predlogResenje(p, html, css);
      res.hidden = !res.hidden;
      dug.setAttribute("aria-expanded", !res.hidden); dug.textContent = res.hidden ? "Pokaži kako" : "Sakrij";
    }
    if (e.target.dataset.a === "ubaci") {
      const [h2, c2] = primeniPredlog(p, html, css);
      ed.postavi(h2, c2, p.izmena && p.izmena.length ? "css" : "html");
      e.target.textContent = "Ubačeno ✓ Pogledaj pregled";
      $(".probaj .editor", main).scrollIntoView({ behavior: "smooth", block: "center" });
      setTimeout(() => e.target.textContent = "Ubaci u editor", 2500);
    }
  });
  osn.forEach(([v, i], k) => $(".v-osn", main).appendChild(vezba(v, l.id, i, k + 1, osn.length)));
  dod.forEach(([v, i]) => $(".v-dod", main).appendChild(vezba(v, l.id, i, "+", 0)));
  // delovi lekcije: dugmad, ne linkovi, jer je #hash rezervisan za izbor lekcije
  const nav = $(".odeljci", main);
  nav.addEventListener("click", e => {
    const b = e.target.closest("[data-cilj]"); if (!b) return;
    $("#o-" + b.dataset.cilj).scrollIntoView({ behavior: "smooth", block: "start" });
  });
  if (posmatrac) posmatrac.disconnect();
  posmatrac = new IntersectionObserver(st => {
    for (const s of st) if (s.isIntersecting) {
      const id = s.target.id.slice(2);
      $$("button", nav).forEach(b => b.classList.toggle("akt", b.dataset.cilj === id));
    }
  }, { rootMargin: "-130px 0px -60% 0px" });
  ODELJCI.forEach(([id]) => posmatrac.observe($("#o-" + id)));
}

/* ---------- Završni zadatak: efekti na portfolio sajtu ---------- */
function kodBlok(naslov, kod, jezik) {
  const el = document.createElement("div");
  el.className = "blok";
  el.innerHTML = `<div class="blok-zag"><span>${naslov}</span><button type="button" class="dug">Kopiraj</button></div><pre><code>${boji(kod, jezik)}</code></pre>`;
  $(".dug", el).addEventListener("click", async e => {
    try { await navigator.clipboard.writeText(kod); e.target.textContent = "Kopirano ✓"; } catch (err) { e.target.textContent = "Nije uspelo, označi i kopiraj"; }
    setTimeout(() => e.target.textContent = "Kopiraj", 1800);
  });
  return el;
}
// studentova stranica onakva kakva jeste, bez osnovnog stila kursa i bez skripti
function sirovDokument(html, css) {
  let body = html.replace(/<script[\s\S]*?<\/script>/gi, "");
  const m = body.match(/<body[^>]*>([\s\S]*?)(<\/body>|$)/i);
  if (m) body = m[1];
  return `<!DOCTYPE html><html lang="sr"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">${FONTOVI}<style>${css}</style><body>${body}</body></html>`;
}
const PROVERE_SAJTA = [
  ["tri", "Bar tri efekta zaista rade na stranici", t => {
    // po elementu brojimo samo prvu animaciju, da kucanje + kursor ne budu dva efekta
    const prva = new Map();
    for (const { e, a } of t.sveAnimacije()) if (a.effect.getKeyframes().length && !prva.has(e)) prva.set(e, a.animationName);
    const imena = [...new Set(prva.values())];
    return [imena.length >= 3, imena.length ? `Pronađene animacije: ${imena.join(", ")}.` : "Nijedna animacija ne radi."];
  }],
  ["kf", "Svaka animacija ima svoje @keyframes (ime se poklapa)", t => {
    const kf = new Set(t.pravila().filter(r => r.type === 7 || r.constructor.name === "CSSKeyframesRule").map(r => r.name));
    const trazi = new Set();
    for (const e of t.d.body.querySelectorAll("*")) for (const n of t.w.getComputedStyle(e).animationName.split(",")) { const x = n.trim(); if (x && x !== "none") trazi.add(x); }
    const fali = [...trazi].filter(n => !kf.has(n));
    return [fali.length === 0, fali.length ? `Nema @keyframes za: ${fali.join(", ")}. Proveri da li je ime isto, slovo po slovo.` : "Sva imena se poklapaju."];
  }],
  ["inline", "Nijedan pomereni element nije inline (transform radi)", t => {
    const losi = t.sveAnimacije().filter(({ e, a }) => t.w.getComputedStyle(e).display === "inline" && a.effect.getKeyframes().some(k => "transform" in k)).map(({ e }) => `<${e.tagName.toLowerCase()}${e.className ? ` class="${e.className}"` : ""}>`);
    return [losi.length === 0, losi.length ? `Transform ne radi na: ${[...new Set(losi)].join(", ")}. Dodaj im display: inline-block.` : "Svi pomereni elementi mogu da se pomeraju."];
  }],
  ["skrol", "Nema horizontalnog skrola, ni na telefonu (390px)", (t, ctx) => {
    const r = [ctx.racunar ? "računaru" : "", ctx.telefon ? "telefonu" : ""].filter(Boolean);
    return [r.length === 0, r.length ? `Stranica je šira od ekrana na ${r.join(" i ")}. Najčešće: traka bez overflow: hidden, dah ili kucanje u preuskom redu.` : "Stranica staje u ekran."];
  }],
  ["rm", "Poštuješ „manje pokreta” (@media prefers-reduced-motion)", t => {
    const ok = t.pravila().some(r => r.conditionText && r.conditionText.includes("prefers-reduced-motion"));
    return [ok, ok ? "Upit postoji." : "Dodaj kod iz koraka 3 na kraj stil.css."];
  }]
];
const RUCNO = ["Pogledao/la sam sajt na telefonu (ili u uskom prozoru)", "Efekti ne smetaju čitanju i ima ih 2 do 4 na celom sajtu", "Promenio/la sam tekst primera u svoj (ime, aria-label, broj znakova kod kucanja)", "Sajt je objavljen i efekti rade i na objavljenoj verziji"];

function zavrsni() {
  const P = window.KURS_PORTFOLIO;
  const rucno = mem.get("rucno", []);
  main.innerHTML = `<article class="lekcija">
    <header class="l-zag">
      <p class="put"><a href="#">Kurs</a> / Završni zadatak</p>
      <h1>Završni zadatak: efekti na tvom portfolio sajtu</h1>
      <p class="lead">Sve što si naučio sada ide na tvoj sajt. Izaberi bar tri efekta, ubaci ih na mesta gde imaju smisla, prilagodi ih svom tekstu i proveri kod pre nego što objaviš sajt.</p>
    </header>
    <section><h2><span class="kr">1</span> Učitaj fontove</h2><p>Na svakoj stranici sajta, u <code>&lt;head&gt;</code>, pre linka na <code>stil.css</code>:</p><div class="p-font"></div></section>
    <section><h2><span class="kr">2</span> Izaberi efekte i kopiraj kod</h2>
      <p>HTML ide na mesto na stranici gde želiš efekat, a CSS na <strong>kraj</strong> tvog <code>stil.css</code>. Imena klasa su opšta, pa odgovaraju svakom sajtu. Ako tvoj sajt već ima klasu sa istim imenom, preimenuj je i u HTML-u i u CSS-u.</p>
      <div class="ef-tabovi" role="tablist">${P.efekti.map((e, i) => `<button type="button" role="tab" data-e="${i}" aria-selected="${i === 0}">${e.naslov}</button>`).join("")}</div>
      <div class="ef-panel"></div>
    </section>
    <section><h2><span class="kr">3</span> Dodaj „manje pokreta”</h2><p>Neki ljudi u sistemu isključe animacije (zbog vrtoglavice ili pažnje). Ovaj kod ide na sam kraj <code>stil.css</code>:</p><div class="p-rm"></div></section>
    <section><h2><span class="kr">4</span> Proveri svoj kod</h2>
      <p>Nalepi HTML jedne stranice svog sajta (može ceo fajl) i ceo svoj <code>stil.css</code>. Provera pokreće tvoju stranicu i gleda šta kod zaista radi. Slike se ovde ne vide, to je u redu.</p>
      <div class="p-unos">
        <label>HTML stranice<textarea class="p-html" spellcheck="false" autocapitalize="off" placeholder="<header> ... </header>"></textarea></label>
        <label>stil.css<textarea class="p-css" spellcheck="false" autocapitalize="off" placeholder="body { ... }"></textarea></label>
      </div>
      <div class="alati"><button type="button" class="dug akcenat veliko" data-a="proveri">Proveri moj kod</button><button type="button" class="dug veliko" data-a="primer">Učitaj primer sajta</button></div>
      <ul class="uslovi p-rez">${PROVERE_SAJTA.map(([id, t]) => `<li data-u="${id}"><span class="u-ik" aria-hidden="true">○</span><span><b>${t}</b><small>Još nije provereno.</small></span></li>`).join("")}</ul>
      <div class="p-pregled" hidden><h3>Tvoja stranica</h3><div class="pregled"><iframe title="Tvoja stranica" style="height:520px"></iframe></div></div>
      <h3>Pre objavljivanja</h3>
      <ul class="uslovi rucno">${RUCNO.map((t, i) => `<li><label class="cek"><input type="checkbox" data-r="${i}" ${rucno.includes(i) ? "checked" : ""}><span>${t}</span></label></li>`).join("")}</ul>
      <p class="poruka info zav-st" aria-live="polite">Kad provera prođe i štikliraš sve iznad, zadatak je završen.</p>
    </section>
    <section><h2>Najčešće zamke</h2><dl class="zamke">${P.zamke.map(([n, t]) => `<div><dt>${n}</dt><dd>${t}</dd></div>`).join("")}</dl></section>
  </article>`;
  $(".p-font", main).appendChild(kodBlok("HTML, u &lt;head&gt;", P.fontovi, "html"));
  $(".p-rm", main).appendChild(kodBlok("CSS, na kraj stil.css", P.manjePokreta, "css"));
  const panel = $(".ef-panel", main);
  const prikazi = i => {
    const e = P.efekti[i];
    $$(".ef-tabovi button", main).forEach(b => b.setAttribute("aria-selected", +b.dataset.e === i));
    panel.innerHTML = `<div class="ef-gde"><b>Gde ima smisla</b><p>${e.gde}</p><a href="#${e.id}">Lekcija: ${esc(LEK.find(l => l.id === e.id)?.naslov || e.naslov)} →</a></div><div class="ef-pr"></div><div class="ef-kod"></div><div class="ef-paz"><b>Na šta da paziš</b><ul>${e.paznja.map(p => `<li>${p}</li>`).join("")}</ul></div>`;
    $(".ef-pr", panel).appendChild(okvirPregleda(e.html.replace('src="ja.jpg"', 'src="data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 4 5%27%3E%3Crect width=%274%27 height=%275%27 fill=%27%23e9690a%27/%3E%3C/svg%3E" style="width:160px"').replace('<div class="portret">', '<div class="portret" style="width:160px;margin:100px auto 20px">'), e.css, e.id === "tekst-u-krugu" ? 340 : 220).box);
    $(".ef-kod", panel).append(kodBlok("HTML, na mesto u stranici", e.html, "html"), kodBlok("CSS, na kraj stil.css", e.css, "css"));
  };
  $(".ef-tabovi", main).addEventListener("click", e => { const b = e.target.closest("[data-e]"); if (b) prikazi(+b.dataset.e); });
  prikazi(0);

  const taH = $(".p-html", main), taC = $(".p-css", main);
  taH.value = mem.get("p-html", ""); taC.value = mem.get("p-css", "");
  taH.addEventListener("input", () => mem.set("p-html", taH.value));
  taC.addEventListener("input", () => mem.set("p-css", taC.value));
  let prosla = false;
  const status = () => {
    const sve = $$(".rucno input", main).every(c => c.checked);
    const s = $(".zav-st", main);
    if (prosla && sve) { s.className = "poruka ok zav-st"; s.innerHTML = "<strong>✓ Završni zadatak je gotov.</strong><p>Tvoj sajt ima efekte koji rade, staju u ekran i poštuju „manje pokreta”.</p>"; if (!gotovo.has("zavrsni")) oznaciGotovo("zavrsni"); }
    else { s.className = "poruka info zav-st"; s.textContent = prosla ? "Provera koda je prošla. Još štikliraj sve stavke iznad." : "Kad provera prođe i štikliraš sve iznad, zadatak je završen."; }
  };
  $(".rucno", main).addEventListener("change", () => { mem.set("rucno", $$(".rucno input", main).filter(c => c.checked).map(c => +c.dataset.r)); status(); });
  const proveri = async () => {
    if (!taC.value.trim() || !taH.value.trim()) { const s = $(".zav-st", main); s.className = "poruka ne zav-st"; s.textContent = "Nalepi i HTML i stil.css, pa klikni Proveri."; return; }
    const dok = sirovDokument(taH.value, taC.value);
    // isti skriveni okvir služi za obe širine, pa prvo završimo sve na računaru, pa tek onda učitamo telefon
    const siri = x => x.d.documentElement.scrollWidth > x.d.documentElement.clientWidth + 1;
    const ctx = {}, rez = {};
    const t = await ispitajDok(dok, taC.value, 1200);
    ctx.racunar = siri(t);
    for (const [id, , f] of PROVERE_SAJTA) if (id !== "skrol") { try { rez[id] = f(t, ctx); } catch (err) { rez[id] = [false, "Provera nije uspela. Da li negde fali zagrada?"]; } }
    const tm = await ispitajDok(dok, taC.value, 390);
    ctx.telefon = siri(tm);
    rez.skrol = PROVERE_SAJTA.find(x => x[0] === "skrol")[2](tm, ctx);
    let sve = true;
    for (const [id] of PROVERE_SAJTA) {
      const [ok, poruka] = rez[id];
      sve = sve && ok;
      const li = $(`.p-rez [data-u="${id}"]`, main);
      li.classList.toggle("ok", ok); li.classList.toggle("ne", !ok);
      $(".u-ik", li).textContent = ok ? "✓" : "✗"; $("small", li).textContent = poruka;
    }
    prosla = sve;
    const pp = $(".p-pregled", main); pp.hidden = false; $("iframe", pp).srcdoc = dok;
    status();
  };
  main.addEventListener("click", e => {
    const a = e.target.closest("[data-a]")?.dataset.a;
    if (a === "proveri") proveri();
    if (a === "primer") {
      taH.value = `<header>\n  <a href="index.html" class="ime">Mina Petrović</a>\n  <nav><a href="index.html">Projekti</a> <a href="kontakt.html">Kontakt</a></nav>\n</header>\n<section id="uvod">\n  <h1 class="ime-pada" aria-label="Mina">${"Mina".split("").map((c, i) => `<span style="--i: ${i}" aria-hidden="true">${c}</span>`).join("")}</h1>\n  <p class="kucanje">dizajnerka i ilustratorka</p>\n</section>\n${P.efekti[3].html}\n<p>Piši mi: <a class="podvlaka" href="#">mina@example.com</a></p>`;
      taC.value = `body {\n  font-family: "Inter", Arial, sans-serif;\n  margin: 0;\n  padding: 0 5vw;\n}\n\nheader {\n  display: flex;\n  justify-content: space-between;\n  padding: 28px 0;\n}\n\nh1 {\n  font-family: "Epilogue", Arial, sans-serif;\n  font-size: 3.5rem;\n  margin: 0;\n}\n\n${P.efekti[0].css}\n\n${P.efekti[3].css}\n\n${P.efekti[4].css}\n\n${P.efekti[5].css}\n\n${P.manjePokreta}`;
      mem.set("p-html", taH.value); mem.set("p-css", taC.value);
      proveri();
    }
  });
  if (taH.value && taC.value) proveri();
}

function referenca() {
  const ime = id => LEK.find(l => l.id === id)?.kratko || id;
  main.innerHTML = `<div class="strana">
    <p class="put">Na kraju</p>
    <h1>Referenca</h1>
    <p class="lead">Sva svojstva i trikovi iz kursa na jednom mestu, sa linkom na lekciju u kojoj se prvi put koriste.</p>
    <table class="tabela"><thead><tr><th>Svojstvo</th><th>Šta radi</th><th>Lekcija</th></tr></thead>
      <tbody>${REF.map(([s, t, l]) => `<tr><td><code>${esc(s)}</code></td><td>${esc(t)}</td><td><a href="#${l}">${esc(ime(l))}</a></td></tr>`).join("")}</tbody></table>
    <h2>Redosled u skraćenici animation</h2>
    <pre class="blok"><code>${boji("animation: ime trajanje ritam kašnjenje ponavljanje smer pre/posle;\nanimation: pada 0.9s cubic-bezier(0.2, 0.8, 0.3, 1.3) 0.2s 1 normal both;", "css")}</code></pre>
    <h2>Učitavanje fontova</h2>
    <pre class="blok"><code>${boji('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Epilogue:wght@100..900&family=Inter:wght@400;500&display=swap">', "html")}</code></pre>
    <h2>Manje pokreta</h2>
    <p>Neki korisnici u sistemu uključe opciju „manje pokreta”. Na pravom sajtu je obavezno poštovati je (lekcija <a href="#manje-pokreta">Manje pokreta</a>):</p>
    <pre class="blok"><code>${boji("@media (prefers-reduced-motion: reduce) {\n  *, *::before, *::after {\n    animation: none !important;\n    transition: none !important;\n  }\n}", "css")}</code></pre>
    <p>U ovom kursu taj upit namerno ne gasi preglede, jer je na mnogim računarima u učionicama ta opcija uključena. Kad nešto ne radi, pogledaj <a href="#pomoc">redosled provera</a>.</p>
  </div>`;
}


/* ---------- Kad nešto ne radi ---------- */
function pomoc() {
  const P = window.KURS_POMOC;
  const ime = id => LEK.find(l => l.id === id)?.kratko || id;
  main.innerHTML = `<div class="strana">
    <p class="put">Na kraju</p>
    <h1>Kad nešto ne radi</h1>
    <p class="lead">${P.uvod}</p>
    <h2>Prvo ovih sedam provera, redom</h2>
    <p class="pod-h2">Prve tri rešavaju većinu problema za manje od minuta.</p>
    <ol class="provere">${P.koraci.map(([n, t]) => `<li><b>${n}</b><span>${t}</span></li>`).join("")}</ol>
    <h2>Pitaj pregledač: Inspect</h2>
    <p>${P.inspect.uvod}</p>
    <div class="znaci">${P.inspect.znaci.map(([n, t]) => `<div><b>${n}</b><p>${t}</p></div>`).join("")}</div>
    <h2>Pogledaj animaciju usporeno</h2>
    <p>${P.animacije}</p>
    <h2>Šta vidiš i šta to znači</h2>
    <table class="tabela greske"><thead><tr><th>Šta vidiš</th><th>Zašto se dešava</th><th>Rešenje</th><th>Lekcija</th></tr></thead>
      <tbody>${P.greske.map(([v, z, r, l]) => `<tr><td>${v}</td><td>${z}</td><td>${r}</td><td>${l ? `<a href="#${l}">${esc(ime(l))}</a>` : ""}</td></tr>`).join("")}</tbody></table>
    <div class="zapamti"><strong>Savet</strong><p>${P.savet}</p></div>
  </div>`;
}

/* ---------- Dodatak: tekst kao slika i živ tekst ---------- */
function dodatak() {
  const D = window.KURS_DODATAK;
  main.innerHTML = `<div class="strana">
    <p class="put">Dodatak</p>
    <h1>Tekst kao slika i živ tekst</h1>
    <p class="lead">${D.uvod}</p>
    <div class="sl-ziv">
      <div class="sz-kol"><b>Slika (PNG)</b><div class="sz-okvir"><img class="sz-img" alt="Reč Mina kao slika"></div><p>${D.slika}</p></div>
      <div class="sz-kol"><b>Živ tekst (HTML i CSS)</b><div class="sz-okvir"><span class="sz-tekst">Mina</span></div><p>${D.zivi}</p></div>
    </div>
    <div class="alati sz-alati"><label>Uvećanje <input type="range" min="1" max="8" step="1" value="1" data-z> <output>1×</output></label><span class="sz-sav">Probaj i da označiš reč mišem, u oba okvira.</span></div>
    <table class="tabela"><thead><tr><th></th><th>Slika</th><th>Živ tekst</th></tr></thead>
      <tbody>${D.poredjenje.map(([a, b, c]) => `<tr><td><b>${a}</b></td><td>${b}</td><td>${c}</td></tr>`).join("")}</tbody></table>
    <h2>Tekst koji se pomera</h2>
    ${D.istorija}
    <div class="konkretna"></div>
    <h2>Zašto je ovo važno za animaciju</h2>
    ${D.vaznost}
    <nav class="dalje" aria-label="Dalje"><a href="#"><small>← Nazad</small>O kursu</a><a class="sl" href="#fontovi"><small>Kreni →</small>${esc(LEK[0].naslov)}</a></nav>
  </div>`;
  // slika: reč nacrtana u malom platnu, pa uvećana bez zaglađivanja (vide se pikseli)
  const SIR = 92, VIS = 40, VEL = 30;
  const img = $(".sz-img", main), txt = $(".sz-tekst", main), r = $("[data-z]", main), out = $(".sz-alati output", main);
  const crtaj = () => {
    const c = document.createElement("canvas"); c.width = SIR; c.height = VIS;
    const g = c.getContext("2d");
    g.fillStyle = "#fff"; g.fillRect(0, 0, SIR, VIS);
    g.fillStyle = "#111"; g.font = `300 ${VEL}px Epilogue, Arial, sans-serif`; g.textBaseline = "alphabetic";
    g.fillText("Mina", 4, 31);
    img.src = c.toDataURL("image/png");
  };
  const zum = () => {
    const z = +r.value; out.textContent = z + "×";
    img.style.width = SIR * z + "px";
    txt.style.fontSize = VEL * z + "px";
    txt.style.padding = `0 0 0 ${4 * z}px`;
  };
  (document.fonts ? document.fonts.load(`300 ${VEL}px Epilogue`).catch(() => {}) : Promise.resolve()).then(crtaj);
  r.addEventListener("input", zum); zum();
  const pr = okvirPregleda(D.primer.html, D.primer.css, 260);
  $(".konkretna", main).appendChild(pr.box);
}

/* ---------- Bez usamljene reči na kraju pasusa ----------
   Poslednji razmak u pasusu postaje tvrdi razmak (nbsp), pa poslednja
   reč nikad ne ostane sama u redu. CSS text-wrap: pretty radi isto
   u novijim pregledačima; ovo je za sve ostale. */
const UDOVICE = "p, li, dd, dt, small, .lead, h1, h2, h3, b, label, .poruka strong";
function bezUdovica(koren) {
  for (const el of koren.querySelectorAll(UDOVICE)) {
    if (el.closest("pre, code, textarea, .linije, .h-scena, .heroj h1, .mini") || el.dataset.ud) continue;
    el.dataset.ud = "1";
    const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT, { acceptNode: n => n.parentElement.closest("pre, code, button, input, select, option, textarea, output") ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT });
    let posl = null, n;
    while ((n = w.nextNode())) if (n.nodeValue.trim()) posl = n;
    if (!posl) continue;
    const t = posl.nodeValue.replace(/\s+$/, "");
    const i = t.lastIndexOf(" ");
    if (i > 0 && t.slice(i + 1).length < 14) posl.nodeValue = t.slice(0, i) + " " + t.slice(i + 1) + posl.nodeValue.slice(t.length);
  }
}
let udTajmer;
const udPosmatrac = new MutationObserver(() => { clearTimeout(udTajmer); udTajmer = setTimeout(() => bezUdovica(document.body), 60); });
udPosmatrac.observe(document.body, { childList: true, subtree: true });
/* ---------- Ruter ---------- */
let trenutno = null;
function idi() {
  const h = location.hash.slice(1);
  const l = LEK.find(x => x.id === h);
  trenutno = l ? l.id : (["referenca", "pomoc", "dodatak"].includes(h) || (ZAVRSNI && h === "zavrsni")) ? h : "";
  if (l) { lekcija(l); document.title = `${l.kratko} · Tekst u pokretu`; }
  else if (ZAVRSNI && h === "zavrsni") { zavrsni(); document.title = "Završni zadatak · Tekst u pokretu"; }
  else if (h === "referenca") { referenca(); document.title = "Referenca · Tekst u pokretu"; }
  else if (h === "pomoc") { pomoc(); document.title = "Kad nešto ne radi · Tekst u pokretu"; }
  else if (h === "dodatak") { dodatak(); document.title = "Tekst kao slika i živ tekst · Tekst u pokretu"; }
  else { pocetna(); document.title = "Tekst u pokretu"; }
  osveziNapredak();
  $("#bocni").classList.remove("otvoren");
  $(".meni-dugme").setAttribute("aria-expanded", "false");
  window.scrollTo(0, 0);
}
window.addEventListener("hashchange", idi);
$(".meni-dugme").addEventListener("click", e => {
  const o = $("#bocni").classList.toggle("otvoren");
  e.currentTarget.setAttribute("aria-expanded", o);
});
idi();
}
