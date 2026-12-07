/* =========================================================
   SADRŽAJ KURSA
   Svaka lekcija je jedan objekat u nizu. Motor (kurs.js) ih
   samo prikazuje, pa se lekcija dodaje ili menja samo ovde.

   Polja lekcije:
     id, naslov, kratko, mini (HTML za karticu na početnoj),
     uvod, objasnjenje (HTML),
     primer: { html, css }  → u kodu ⟦n|deo koda⟧ pravi fusnotu n
     napomene: { n: "objašnjenje fusnote n" }
     predlozi: [ ... ]       → ideje za "Probaj sam"
     vezbe: [ ... ]          → tip: "greska" | "kviz" | "dopuni"
                               dodatna: true → vežba ide u „Dodatne vežbe”
                               (ne ulazi u obavezni napredak)
     samoTacno (u vežbi „dopuni”): prihvati samo odgovore iz liste (npr. za :hover, koji se ne vidi bez miša)
     popravi (u vežbi „greska”): [[pogrešno, ispravno], ...] za dugme „Pokaži rešenje”
     provera (u vežbi „greska”) dobija alat t koji pokreće
     studentov kod u skrivenom okviru i čita šta kod RADI
     (izračunate stilove i animacije), ne kako je napisan.
     Zato prolazi svako ispravno rešenje, ma kako napisano.
   ========================================================= */

window.KURS_LEKCIJE = [

/* ---------------------------------------------------------
   0. OSNOVE
   --------------------------------------------------------- */
{
  id: "osnove",
  oznaka: "Uvod 1",
  naslov: "Osnove: @keyframes i animation",
  kratko: "Osnove",
  mini: '<span class="m-osn">Zdravo</span>',
  opis: "Dva dela svake animacije: šta se menja i kako.",
  uvod: "Pre nego što počnemo sa efektima, upoznaj dva alata koja koristi svaki od njih. Kad ovo savladaš, svaka sledeća lekcija je samo nova kombinacija istih delova.",
  objasnjenje: `
    <div class="zapamti"><strong>Ideja pre koda</strong><p>U animiranoj poeziji pokret nije ukras, nego deo značenja: reč „kiša” pada, stih „vazduh” diše, red koda se otkuca. Kad biraš efekat za svoj tekst, prvo pitaj šta pokret treba da kaže, pa tek onda traži kod.</p></div>
    <p>CSS animacija uvek ima <strong>dva dela</strong>:</p>
    <ol>
      <li><code>@keyframes ime { ... }</code> opisuje <strong>šta</strong> se menja: kako element izgleda na početku (<code>from</code> ili <code>0%</code>), na kraju (<code>to</code> ili <code>100%</code>) i, po želji, u koracima između (<code>50%</code>, <code>22%</code>...).</li>
      <li><code>animation: ...</code> na elementu kaže <strong>kako</strong>: koje <code>@keyframes</code> da pusti, koliko dugo, kojim ritmom, koliko puta i u kom smeru.</li>
    </ol>
    <p>Svojstvo <code>animation</code> je skraćenica (eng. <em>shorthand</em>) za osam pojedinačnih svojstava. Najčešće pišemo ovim redom:</p>
    <pre><code>animation: ime  trajanje  ritam  kašnjenje  ponavljanje  smer       pre/posle;
animation: pada 0.9s      ease   0.2s       infinite     alternate  both;</code></pre>
    <h3>Šta su from, to i procenti</h3>
    <p>Zamisli animaciju kao kratak film. <code>@keyframes</code> su <strong>ključni kadrovi</strong> tog filma: ti opišeš kako tekst izgleda u nekoliko trenutaka, a pregledač sam iscrta sve kadrove između njih.</p>
    <ul>
      <li><code>from</code> je prvi kadar, trenutak kad animacija počinje. Isto je što i <code>0%</code>.</li>
      <li><code>to</code> je poslednji kadar, trenutak kad se animacija završava. Isto je što i <code>100%</code>.</li>
      <li><code>50%</code>, <code>22%</code> i drugi procenti su kadrovi između. Procenat je deo trajanja: ako animacija traje 2s, <code>50%</code> je trenutak posle 1s, a <code>25%</code> posle pola sekunde.</li>
    </ul>
    <p>Između dva ključna kadra pregledač vrednosti menja <strong>postepeno</strong>. Ako je u <code>from</code> napisano <code>opacity: 0</code>, a u <code>to</code> <code>opacity: 1</code>, na pola puta tekst je upola providan (0.5). Brzinu tog prelaza (ravnomerno, ubrzano, usporeno) određuje ritam: <code>linear</code>, <code>ease</code> i ostali.</p>
    <p>Ako izostaviš <code>from</code> ili <code>to</code>, pregledač za taj kadar uzme običan izgled elementa, onaj iz njegovih CSS pravila. Zato u mnogim primerima piše samo <code>from</code>: „kreni odavde i dođi do normalnog izgleda”.</p>
    <p>Probaj sam ispod: povuci klizač i pomeraj vreme kroz animaciju koja ima tri ključna kadra.</p>
    <div class="vl-mesto"></div>
    <div class="zapamti"><strong>Zapamti</strong><p>Ako u <code>animation</code> napišeš dva vremena, <strong>prvo je uvek trajanje, a drugo kašnjenje</strong>. Ostali delovi se prepoznaju po samoj reči (npr. <code>infinite</code> je uvek ponavljanje), pa im redosled nije strog.</p></div>
    <h3>Ritam: kako pokret teče kroz vreme</h3>
    <p>Isti put može da se pređe ravnomerno, sa zaletom ili u skokovima. To određuje <strong>ritam</strong> (<code>animation-timing-function</code>). Na grafikonima vodoravno teče vreme, a uspravno napredak animacije, od početka do kraja. Tačka ispod svakog grafika se kreće tim ritmom.</p>
    <div class="ritmovi-mesto"></div>
    <p>Kod poslednje krive linija na trenutak prelazi isprekidanu crtu (cilj): slovo malo „preleti” cilj, pa se vrati, kao da je palo i odskočilo. Svoju krivu možeš da nacrtaš mišem na <code>cubic-bezier.com</code>.</p>
    <h3>Animacija ili tranzicija?</h3>
    <p>CSS ima dva načina da nešto pokrene. Liče jedan na drugi, ali služe za različite stvari:</p>
    <div class="uporedi">
      <div><b>transition</b><p>Iz stanja A u stanje B. Tranzicija čeka da se nešto promeni (miš pređe preko elementa, klik), pa tu promenu razvuče u vremenu. Bez promene nema ni pokreta.</p><pre><code>a { transition: letter-spacing 0.3s; }
a:hover { letter-spacing: 0.08em; }</code></pre></div>
      <div><b>animation</b><p>Pokret koji teče sam. Kreće čim se stranica učita, ima svoje ključne trenutke (<code>@keyframes</code>) i može da se ponavlja bez kraja.</p><pre><code>p { animation: treptaj 1s infinite; }
@keyframes treptaj {
  50% { opacity: 0; }
}</code></pre></div>
    </div>
    <p><code>transition</code> pišemo na <strong>osnovno</strong> pravilo, ne na <code>:hover</code>. Tako se promena dešava polako i kad miš dođe i kad ode. U lekcijama ćeš videti oba, često na istom elementu.</p>
    <h3>Šta se lepo animira</h3>
    <p>Najglađe se animiraju <code>transform</code> (pomeranje, rotacija, skaliranje) i <code>opacity</code>, jer ne pomeraju ostatak stranice. Za tipografiju su zanimljivi i <code>color</code>, <code>letter-spacing</code>, <code>font-weight</code> (kod varijabilnih fontova) i <code>text-underline-offset</code>.</p>
    <div class="podsetnik"><strong>Šta je &lt;span&gt;?</strong><p><code>&lt;span&gt;</code> je HTML oznaka koja sama po sebi <strong>ne radi ništa</strong>: ne menja izgled teksta, ne pravi novi red i nema posebno značenje. Služi samo da „obuhvati” deo teksta, jedno slovo, reč ili nekoliko reči, da bi CSS mogao baš taj deo da izabere i promeni.</p>
    <pre><code>&lt;p&gt;Zdravo, &lt;span class="ime"&gt;Mina&lt;/span&gt;!&lt;/p&gt;

.ime { color: #e9690a; }   /* narandžasto je samo ime */</code></pre>
    <p>Za ovaj kurs su važne tri stvari:</p>
    <ul>
      <li><strong>span je inline.</strong> Stoji u redu sa ostalim tekstom, kao obična reč, i ne prelazi u novi red. <code>&lt;p&gt;</code>, <code>&lt;div&gt;</code> i <code>&lt;h1&gt;</code> su blok elementi: svaki počinje u novom redu.</li>
      <li><strong>transform ne radi na inline elementima.</strong> Zato spanu koji treba da skače, pada ili se okreće dajemo <code>display: inline-block</code>. Tada ostaje u redu sa tekstom, ali postaje „kutija” koja može da se pomera.</li>
      <li><strong>Svako slovo ili reč u svom spanu</strong> znači da svako može da dobije svoje kašnjenje i da se pomera posebno. Tako nastaju slova koja padaju jedno za drugim.</li>
    </ul></div>
    <div class="zapamti"><strong>Zamka broj 1</strong><p><code>transform</code> <strong>ne radi</strong> na običnim inline elementima kao što je <code>&lt;span&gt;</code>. Zato im u skoro svakoj lekciji dajemo <code>display: inline-block</code>.</p></div>
  `,
  posebno: "graditelj",
  primer: {
    html: `<p class="pozdrav">Zdravo!</p>`,
    css: `.pozdrav {
  font-family: "Epilogue", sans-serif;
  font-size: 4.5rem;
  font-weight: 800;
  margin: 0;
  ⟦1|animation: ulaz 1.2s ease-out infinite alternate;⟧
}

⟦2|@keyframes ulaz⟧ {
  ⟦3|from⟧ {
    ⟦4|opacity: 0;⟧
    ⟦5|transform: translateX(-40px);⟧
  }
  ⟦6|to⟧ {
    opacity: 1;
    transform: none;
  }
}`
  },
  napomene: {
    1: "Skraćenica: <code>ulaz</code> je ime animacije, <code>1.2s</code> trajanje, <code>ease-out</code> ritam (brzo krene, polako stane), <code>infinite</code> ponavljaj zauvek, <code>alternate</code> svaki drugi put idi unazad, pa tekst ulazi i izlazi.",
    2: "Ovde imenujemo animaciju. Ime biraš sam, ali mora da bude <strong>potpuno isto</strong> kao ono u <code>animation</code>. Jedno pogrešno slovo i ništa se ne pomera, a pregledač ne prijavljuje grešku.",
    3: "<code>from</code> je isto što i <code>0%</code>: kako element izgleda u prvom trenutku animacije.",
    4: "<code>opacity: 0</code> znači potpuno providno. Vrednosti idu od 0 do 1.",
    5: "<code>translateX(-40px)</code> pomera tekst 40 piksela ulevo, a da ne gura ostale elemente na stranici.",
    6: "<code>to</code> je isto što i <code>100%</code>: kraj animacije. <code>transform: none</code> vraća tekst na njegovo prirodno mesto."
  },
  predlozi: [
    {"t": "Promeni <code>ease-out</code> u <code>linear</code> i uporedi ritam.", "izmena": [["ease-out", "linear"]], "objasni": "Ritam je treća reč u <code>animation</code>. Sa <code>linear</code> tekst ide istom brzinom do samog kraja, bez usporavanja."},
    {"t": "Obriši reč <code>alternate</code>. Šta se dešava na kraju svakog ciklusa?", "izmena": [[" infinite alternate;", " infinite;"]], "objasni": "Bez <code>alternate</code> svaki ciklus ide samo napred, pa na kraju tekst skoči nazad na početak i krene ponovo."},
    {"t": "Dodaj treći korak između: <code>50% { transform: translateX(20px); }</code>", "izmena": [["  }\n  to {", "  }\n  50% {\n    transform: translateX(20px);\n  }\n  to {"]], "objasni": "Novi kadar ide <strong>u isti <code>@keyframes</code></strong>, između <code>from</code> i <code>to</code>. Na pola vremena tekst je 20px desno od svog mesta, pa prvo pretera, a onda se vrati na mesto."}
  ],
  pogodi: [
    {
      promena: "Promeni ritam <code>ease-out</code> u <code>linear</code>.",
      gledaj: "kraj pokreta: levo tekst pred kraj jako uspori, desno stigne istom brzinom i naglo okrene nazad.",
      izmena: [["ease-out", "linear"]],
      opcije: ["Tekst ide ravnomerno, bez usporavanja pred kraj.", "Tekst se kreće u skokovima.", "Ništa se ne promeni."],
      tacno: 0,
      zasto: "<code>ease-out</code> brzo krene i polako stane. <code>linear</code> ide istom brzinom od početka do kraja, pa pokret deluje mehanički. Skokove pravi <code>steps()</code>."
    },
    {
      promena: "Obriši reč <code>alternate</code>.",
      gledaj: "trenutak kad tekst stigne desno: levo se polako vraća, desno u jednom kadru skoči na početak i krene ispočetka.",
      izmena: [[" infinite alternate;", " infinite;"]],
      opcije: ["Tekst se zaustavi posle prvog prolaza.", "Na kraju svakog ciklusa tekst skoči nazad na početak i krene ponovo.", "Tekst ide unazad."],
      tacno: 1,
      zasto: "Bez <code>alternate</code> svaki ciklus ide samo napred, od <code>from</code> do <code>to</code>. Posle kraja animacija se vrati na <code>from</code> u jednom kadru, pa se vidi skok."
    },
    {
      promena: "Obriši reč <code>infinite</code>.",
      gledaj: "Pusti oba zajedno: levo se pokret ponavlja, desno se tekst pomeri jednom i stane.",
      izmena: [[" infinite alternate;", " alternate;"]],
      opcije: ["Animacija se pusti jednom i tekst ostane na svom mestu.", "Animacija se ponavlja zauvek, kao i pre.", "Tekst ostane nevidljiv."],
      tacno: 0,
      zasto: "Bez broja ponavljanja animacija se pusti jednom. Posle kraja važi običan izgled elementa, a on je isti kao <code>to</code>, pa tekst mirno stoji. Dugme „Pokreni ponovo” je pušta iznova."
    }
  ],
  vezbe: [
    {
      tip: "greska",
      naslov: "Tekst stoji i ne mrda",
      simptom: "Ovaj tekst bi trebalo da ulazi sleva, ali stoji potpuno mirno.",
      html: `<p class="pozdrav">Zdravo!</p>`,
      css: `.pozdrav {
  font-size: 4rem;
  font-weight: 800;
  margin: 0;
  animation: ulaz 1.2s ease-out infinite;
}

@keyframes ulas {
  from {
    opacity: 0;
    transform: translateX(-40px);
  }
}`,
      linija: 8,
      popravi: [["@keyframes ulas", "@keyframes ulaz"]],
      nagovestaj: "Ovaj red je ispravan. Uporedi ime animacije u animation sa imenom posle @keyframes.",
      zasto: "Animacija se zove <code>ulaz</code>, a <code>@keyframes</code> se zove <code>ulas</code>. Pregledač traži keyframes po imenu, ne nađe ih i tiho ne uradi ništa. Primeti i da <code>to</code> nedostaje: to je u redu, jer se tada kraj uzima iz samog elementa.",
      provera: t => t.anims(".pozdrav").length ? true : "Animacija se još ne pokreće. Pregledač ne nalazi @keyframes sa imenom iz animation.",
      uspeh: "Tačno! Imena se sada poklapaju i tekst se pomera."
    },
    {
      tip: "kviz",
      pitanje: "Šta znači <code>animation: skok 2s ease 0.5s 3;</code>?",
      opcije: [
        { t: "Traje 2 sekunde, kreće posle pola sekunde, ponavlja se 3 puta.", tacno: true, zasto: "Tako je. Prvo vreme je trajanje, drugo je kašnjenje, a broj bez jedinice je broj ponavljanja." },
        { t: "Traje pola sekunde, kreće posle 2 sekunde, ponavlja se 3 puta.", zasto: "Obrnuto: prvo vreme je uvek trajanje (2s), drugo kašnjenje (0.5s)." },
        { t: "Traje 2 sekunde i ponavlja se zauvek, na svakih 3 sekunde.", zasto: "Za beskonačno ponavljanje piše se <code>infinite</code>. Broj 3 znači tačno tri puta." }
      ]
    },
    {
      tip: "dopuni",
      zadatak: "Dopuni red tako da se animacija ponavlja zauvek.",
      html: `<p class="pozdrav">Zdravo!</p>`,
      css: `.pozdrav {
  font-size: 4rem;
  font-weight: 800;
  margin: 0;
  animation: ulaz 1s ease-out ___ alternate;
}

@keyframes ulaz {
  from { opacity: 0; transform: translateX(-40px); }
}`,
      odgovori: ["infinite"],
      zasto: "<code>infinite</code> znači beskonačno. Umesto njega može da stoji i broj, npr. <code>3</code>."
    },
    {
      tip: "kviz",
      pitanje: "Hoćeš da se razmak između slova u linku polako raširi dok je miš iznad njega, i polako vrati kad miš ode. Šta koristiš?",
      opcije: [
        { t: "<code>@keyframes</code> i <code>animation: ... infinite</code> na linku.", zasto: "Animacija teče sama, bez obzira na miš. Za promenu koja zavisi od miša treba tranzicija." },
        { t: "<code>transition: letter-spacing 0.3s</code> na osnovnom pravilu linka, a novi razmak u <code>a:hover</code>.", tacno: true, zasto: "Tačno. Tranzicija čeka promenu (hover) i razvuče je u vremenu, u oba smera." },
        { t: "<code>transition</code> samo u pravilu <code>a:hover</code>.", zasto: "Tada razmak polako raste kad miš dođe, ali se naglo vrati kad ode, jer bez hovera tranzicija više ne važi. Zato <code>transition</code> ide na osnovno pravilo." }
      ]
    }
  ]
},

/* ---------------------------------------------------------
   1. FONTOVI I TIPOGRAFIJA
   --------------------------------------------------------- */
{
  id: "fontovi",
  oznaka: "Uvod 2",
  naslov: "Fontovi i tipografija na vebu",
  kratko: "Fontovi",
  mini: '<span class="m-font">Aa</span>',
  opis: "Kako se učitava font, šta je varijabilni font i koje jedinice koristimo.",
  uvod: "Sada znaš kako se tekst pokreće. Ali kako će pokret izgledati zavisi od fonta: neki font može glatko da tanji i deblja, a neki ne može. Ovde učiš kako se font učitava sa Google Fonts, šta je varijabilni font i kojim jedinicama se meri tekst. U primeru se pomera samo jedno, debljina imena, da vidiš šta varijabilni font omogućava.",
  objasnjenje: `
    <p>U Osnovama smo animirali položaj i providnost. Za animaciju <strong>teksta</strong> važni su i font, debljina, razmak slova i jedinice kojima ih merimo. Tipografija je oblikovanje teksta: izbor pisma, veličine, debljine, razmaka između slova i redova. Na vebu tekst nije slika. Pregledač ga slaže iznova svaki put kad prikazuje stranicu, slovo po slovo, na osnovu dve stvari: <strong>fonta</strong> i <strong>pravila u CSS-u</strong>. Zato svako slovo može da se pomera (više o tome u <a href="#dodatak">dodatku</a>).</p>
    <h3>Veb fontovi</h3>
    <p>Pregledač može da prikaže samo font koji ima. Ako u CSS-u napišeš <code>font-family: "Epilogue";</code>, a tog fonta nema na računaru posetioca, pregledač uzme neki drugi, najčešće Arial ili Times, i stranica izgleda drugačije nego kod tebe. Veb font rešava taj problem: fajl fonta stoji na serveru i preuzima se zajedno sa stranicom, kao slika.</p>
    <p>Najlakše je preko <strong>Google Fonts</strong>, besplatne kolekcije od preko 1.500 porodica fontova:</p>
    <ol>
      <li>Otvori <code>fonts.google.com</code> i pronađi font, na primer Epilogue.</li>
      <li>Klikni <strong>Get font</strong>, pa <strong>Get embed code</strong>.</li>
      <li>Izaberi debljine koje ti trebaju. Za varijabilni font možeš da uzmeš ceo raspon.</li>
      <li>Kopiraj ponuđeni <code>&lt;link&gt;</code> i nalepi ga u <code>&lt;head&gt;</code> svake stranice, <strong>iznad</strong> linka ka <code>stil.css</code>.</li>
    </ol>
    <h3>font-family i rezervni fontovi</h3>
    <p>Vrednost svojstva <code>font-family</code> je <strong>spisak</strong>, a ne jedan font: <code>font-family: "Inter", Arial, sans-serif;</code>. Pregledač ide redom: ako nema Inter, uzme Arial, a ako nema ni njega, uzme bilo koji font bez serifa. Poslednja reč je uvek opšta porodica: <code>serif</code>, <code>sans-serif</code> ili <code>monospace</code>. Imena sa razmakom pišemo pod navodnicima: <code>"Courier Prime"</code>.</p>
    <h3>Varijabilni fontovi</h3>
    <p>Klasičan font ima poseban fajl za svaku debljinu: Light, Regular, Bold, Black. <strong>Varijabilni font</strong> ima jedan fajl, a u njemu sve debljine od najtanje do najdeblje, i svaki broj između. Debljinu tada ne biramo sa spiska, nego je zadajemo brojem: <code>font-weight: 340;</code>.</p>
    <p>Zbog toga varijabilni font može da se <strong>animira</strong>: pregledač prelazi sa 900 na 100 kroz sve međukorake, pa slovo glatko tanji i deblja. Kod klasičnog fonta debljina bi skočila. Na Google Fonts varijabilne fontove nađeš tako što u filterima uključiš <strong>Show only variable fonts</strong>.</p>
    <div class="zapamti"><strong>Pažnja</strong><p>Da bi animacija debljine radila, u linku mora da stoji raspon, na primer <code>wght@100..900</code>. Ako učitaš samo <code>wght@700</code>, pregledač ima samo jednu debljinu i ne može da je menja.</p></div>
    <h3>Jedinice: px, rem i em</h3>
    <p>Veličine se zadaju brojem i jedinicom. Za početak su dovoljne tri:</p>
    <table class="tabela"><thead><tr><th>Jedinica</th><th>Šta znači</th><th>Primer</th></tr></thead><tbody>
      <tr><td><code>px</code></td><td>piksel, uvek ista veličina</td><td><code>margin: 16px</code></td></tr>
      <tr><td><code>rem</code></td><td>koliko puta veće od običnog teksta (obično 16px)</td><td><code>font-size: 4rem</code></td></tr>
      <tr><td><code>em</code></td><td>u odnosu na slova samog elementa</td><td><code>letter-spacing: 0.12em</code></td></tr>
    </tbody></table>
    <div class="zapamti"><strong>Zašto em?</strong><p>Pomeraji u animacijama teksta zadaju se u <code>em</code>. Tako veliko slovo skoči više, a malo manje, i pokret uvek izgleda isto u odnosu na slovo.</p></div>
    <details class="detaljnije"><summary>Za radoznale: adresa fonta deo po deo, spisak svojstava i ostale jedinice <span>(nije obavezno)</span></summary>
    <h4>Kako se čita adresa fonta</h4>
    <p>Jedan link može da učita više fontova. Adresa izgleda nečitko, ali se lako čita deo po deo:</p>
    <table class="tabela"><thead><tr><th>Deo adrese</th><th>Šta znači</th></tr></thead><tbody>
      <tr><td><code>family=Courier+Prime</code></td><td>font Courier Prime. Razmak u imenu se piše kao <code>+</code>.</td></tr>
      <tr><td><code>family=Epilogue:wght@100..900</code></td><td>Epilogue, sve debljine od 100 do 900. Dve tačke znače „od … do”.</td></tr>
      <tr><td><code>family=Inter:wght@400;500</code></td><td>Inter, samo debljine 400 i 500, odvojene tačkom i zarezom.</td></tr>
      <tr><td><code>&amp;</code></td><td>spaja delove adrese, kao „i”.</td></tr>
      <tr><td><code>display=swap</code></td><td>dok se font ne preuzme, tekst se prikazuje rezervnim fontom, pa se zameni.</td></tr>
    </tbody></table>
    <div class="zapamti"><strong>Savet</strong><p>Svaka debljina je novi fajl za preuzimanje. Učitaj samo one koje zaista koristiš. U ovom kursu to su Epilogue (naslovi i pesme), Inter (običan tekst) i Courier Prime (pesma koja se kuca).</p></div>
    <h4>Desetak svojstava za skoro svu tipografiju</h4>
    <table class="tabela"><thead><tr><th>Svojstvo</th><th>Šta radi</th><th>Primer</th></tr></thead><tbody>
      <tr><td><code>font-family</code></td><td>koji font</td><td><code>"Epilogue", Arial, sans-serif</code></td></tr>
      <tr><td><code>font-size</code></td><td>veličina slova</td><td><code>1.3rem</code></td></tr>
      <tr><td><code>font-weight</code></td><td>debljina, od 100 do 900</td><td><code>300</code></td></tr>
      <tr><td><code>font-style</code></td><td>kurziv</td><td><code>italic</code></td></tr>
      <tr><td><code>line-height</code></td><td>visina reda (prored)</td><td><code>1.5</code></td></tr>
      <tr><td><code>letter-spacing</code></td><td>razmak između slova</td><td><code>0.12em</code></td></tr>
      <tr><td><code>text-transform</code></td><td>sva velika slova (verzal)</td><td><code>uppercase</code></td></tr>
      <tr><td><code>text-decoration</code></td><td>podvlačenje</td><td><code>underline</code></td></tr>
      <tr><td><code>text-underline-offset</code></td><td>koliko je linija udaljena od slova</td><td><code>0.15em</code></td></tr>
      <tr><td><code>white-space</code></td><td>da li tekst sme da pređe u novi red</td><td><code>nowrap</code></td></tr>
      <tr><td><code>color</code></td><td>boja slova</td><td><code>#e9690a</code></td></tr>
    </tbody></table>
    <h4>Ostale jedinice koje se javljaju u kursu</h4>
    <table class="tabela"><thead><tr><th>Jedinica</th><th>U odnosu na šta</th><th>Gde je u kursu</th></tr></thead><tbody>
      <tr><td><code>ch</code></td><td>širina jednog znaka</td><td>red koji se kuca: <code>width: 16ch</code></td></tr>
      <tr><td><code>vw</code></td><td>1% širine prozora</td><td>naslov koji raste sa prozorom</td></tr>
      <tr><td><code>%</code></td><td>roditeljski element</td><td>pomeranje trake: <code>translateX(-50%)</code></td></tr>
    </tbody></table>
    <p><code>clamp(5rem, 16vw, 7.5rem)</code> iz lekcije sa slovima koja padaju znači: veličina prati širinu prozora, ali ostaje između 5rem i 7.5rem. Za animaciju to nije važno, pa ne moraš da ga pamtiš.</p>
    </details>
  `,
  posebno: "tipografija",
  primer: {
    html: `<link rel="stylesheet" href="https://fonts.googleapis.com/css2?⟦1|family=Courier+Prime⟧&family=⟦2|Epilogue:wght@100..900⟧&family=⟦3|Inter:wght@400;500⟧&⟦4|display=swap⟧">

<p class="oznaka">pesnikinja ✶ digitalna umetnica</p>
<h1 class="ime">Mina Petrović</h1>
<p class="bio">Piše pesme koje ne stoje mirno u tekstu, nego pokušavaju da pobegnu iz njega.</p>
<p class="kod">red po red, zatvaram zagrade</p>`,
    css: `body {
  ⟦5|font-family: "Inter", Arial, sans-serif;⟧
}

.oznaka {
  font-size: 13px;
  font-weight: 500;
  ⟦6|letter-spacing: 0.12em;⟧
  ⟦7|text-transform: uppercase;⟧
  color: #e9690a;
  margin: 0 0 10px;
}

.ime {
  ⟦8|font-family: "Epilogue", Arial, sans-serif;⟧
  ⟦9|font-size: 4rem;⟧
  ⟦10|font-weight: 200;⟧
  letter-spacing: -0.03em;
  ⟦11|line-height: 1;⟧
  margin: 0 0 16px;
  ⟦12|animation: debljina 3s ease-in-out infinite alternate;⟧
}

.bio {
  font-size: 1.1rem;
  line-height: 1.5;
  ⟦13|max-width: 34em;⟧
  margin: 0 0 14px;
}

.kod {
  ⟦14|font-family: "Courier Prime", "Courier New", monospace;⟧
  margin: 0;
}

⟦15|@keyframes debljina⟧ {
  from { font-weight: 100; }
  to   { font-weight: 900; }
}`
  },
  napomene: {
    1: "Font Courier Prime, u jedinoj debljini koju ima (400). Razmak u imenu fonta se u adresi piše kao <code>+</code>.",
    2: "Epilogue sa <strong>rasponom</strong> debljina: <code>100..900</code> znači sve od 100 do 900. Bez raspona varijabilni font ne može glatko da menja debljinu.",
    3: "Inter, samo debljine 400 i 500. Više debljina odvaja se tačkom i zarezom. Svaka debljina je poseban fajl, pa učitavamo samo one koje koristimo.",
    4: "<code>display=swap</code>: dok se font preuzima, tekst se odmah vidi u rezervnom fontu, a onda se zameni. Bez toga bi tekst na sporoj mreži neko vreme bio nevidljiv.",
    5: "Osnovni font cele stranice. Spisak se čita redom: Inter, pa Arial ako Intera nema, pa bilo koji font bez serifa. Poslednja reč je uvek opšta porodica.",
    6: "Razmak između slova u <code>em</code>, pa raste zajedno sa veličinom slova. Pozitivan broj razmiče slova, negativan ih zbija.",
    7: "Sva slova postaju velika (verzal), a u HTML-u tekst ostaje kako je napisan. Verzal sa malo većim razmakom je klasičan stil za male oznake.",
    8: "Naslov dobija Epilogue. Ime sa velikim slovom i razmakom ide pod navodnike, kao i svako ime fonta koje nije opšta porodica.",
    9: "Veličina naslova: <code>4rem</code> je četiri puta veće od običnog teksta.",
    10: "Tanka debljina, 200. Ovaj broj radi samo zato što je Epilogue učitan sa rasponom 100..900. Ovo je debljina naslova kad se ne pomera, na primer kad je u sistemu uključeno „manje pokreta”.",
    11: "Prored jednak veličini slova (1). Za velike naslove je manji prored lepši, za običan tekst je bolji 1.4 do 1.6.",
    12: "Zato se ovde nešto pomera: naslov polako tanji i deblja, između 100 i 900. To može samo varijabilni font. Ovo je ista <code>animation</code> kao u Osnovama; novo je samo to što se menja debljina, a to dozvoljava font.",
    13: "Širina reda u <code>em</code>: oko 34 slova širine. Predugački redovi se teško čitaju, pa im ograničavamo širinu.",
    14: "Font pisaće mašine. Svi znakovi su iste širine (<em>monospace</em>), pa je <code>ch</code> tačna širina jednog znaka. To nam treba za kucanje.",
    15: "Ključni kadrovi animacije: na početku debljina 100, na kraju 900. Pregledač iscrta svaku debljinu između, glatko, jer ih Epilogue sve ima u jednom fajlu."
  },
  pogodi: [
    {
      promena: "U <code>@keyframes debljina</code> promeni <code>900</code> u <code>400</code>.",
      gledaj: "najdeblji trenutak: levo ime postane skroz debelo, desno nikad ne pređe srednju debljinu.",
      brzina: 1,
      izmena: [["to   { font-weight: 900; }", "to   { font-weight: 400; }"]],
      opcije: ["Ime se menja samo između veoma tankog i srednjeg.", "Ime prestane da se menja.", "Ime skače između dve debljine."],
      tacno: 0,
      zasto: "Animacija ide samo do debljine 400, pa ime više nikad ne postane debelo. Pošto je Epilogue varijabilni, prelaz je i dalje gladak, kroz svaki broj između 100 i 400."
    },
    {
      promena: "U <code>.ime</code> obriši <code>\"Epilogue\", </code> iz <code>font-family</code>.",
      gledaj: "oblik slova u imenu: desno je Arial, širi i bez onih tankih, elegantnih linija.",
      brzina: 1,
      izmena: [['font-family: "Epilogue", Arial, sans-serif;', "font-family: Arial, sans-serif;"]],
      opcije: ["Ime ostane isto, font je već učitan.", "Ime se prikaže u Arial-u.", "Ime nestane."],
      tacno: 1,
      zasto: "Font se ne koristi samo zato što je učitan. Pregledač uzima prvi font sa spiska u <code>font-family</code>, a sada je to Arial."
    },
    {
      promena: "U <code>.oznaka</code> promeni <code>letter-spacing: 0.12em</code> u <code>-0.04em</code>.",
      gledaj: "narandžastu oznaku iznad imena: desno su slova zbijena.",
      brzina: 1,
      izmena: [["letter-spacing: 0.12em;", "letter-spacing: -0.04em;"]],
      opcije: ["Slova se još više razmaknu.", "Slova se zbiju i skoro dodirnu.", "Negativan razmak ne radi."],
      tacno: 1,
      zasto: "Negativan <code>letter-spacing</code> zbija slova. Kod verzala to brzo postane nečitko, zato se velikim slovima obično daje mali pozitivan razmak."
    }
  ],
  predlozi: [
    {"t": "Obriši red sa <code>animation</code>, pa menjaj <code>font-weight</code> naslova: <code>100</code>, <code>650</code>, <code>900</code>. Svaki broj daje drugačiju debljinu.", "izmena": [["  animation: debljina 3s ease-in-out infinite alternate;\n", ""], ["font-weight: 200;", "font-weight: 650;"]], "objasni": "Kad nema animacije, važi običan <code>font-weight</code> iz <code>.ime</code>. Ovde je 650; probaj i 100 ili 900. Svaki broj daje drugu debljinu, jer je Epilogue varijabilni font."},
    {"t": "Obriši <code>text-transform: uppercase</code> i uporedi oznaku.", "izmena": [["  text-transform: uppercase;\n", ""]], "objasni": "Oznaka se sada piše malim slovima, tačno onako kako je napisana u HTML-u."},
    {"t": "Promeni veličinu naslova sa <code>4rem</code> na <code>2rem</code>.", "izmena": [["font-size: 4rem;", "font-size: 2rem;"]], "objasni": "Naslov je sada upola manji. Animacija debljine radi isto, jer ne zavisi od veličine slova."}
  ],
  vezbe: [
    {
      tip: "greska",
      naslov: "Naslov je debeo, a treba da bude tanak",
      simptom: "Naslov ima <code>font-weight: 200</code>, a prikazuje se debeo. Font se ovde učitava pravilom <code>@import</code>, koje je isto što i <code>&lt;link&gt;</code>, samo napisano u CSS-u.",
      html: `<!--bez-fontova--><h1 class="ime">Mina Petrović</h1>`,
      css: `@import url("https://fonts.googleapis.com/css2?family=Epilogue:wght@700&display=swap");

.ime {
  font-family: "Epilogue", Arial, sans-serif;
  font-size: 4rem;
  font-weight: 200;
  margin: 0;
}`,
      linija: 1,
      popravi: [["wght@700", "wght@100..900"]],
      nagovestaj: "Ovaj red je u redu. Pogledaj koje debljine fonta se uopšte učitavaju.",
      zasto: "U adresi piše <code>wght@700</code>, pa pregledač ima samo debljinu 700. Kad tražiš 200, uzme najbližu koju ima, a to je 700. Rešenje je raspon <code>wght@100..900</code> (ili bar <code>wght@200</code>).",
      provera: t => {
        const r = t.pravila().find(x => x.href && /Epilogue/.test(x.href));
        if (!r) return "Font Epilogue se više ne učitava. Vrati red sa @import i promeni samo debljine.";
        const m = decodeURIComponent(r.href).match(/Epilogue:wght@([\d.;]+)/);
        if (!m) return "U adresi ne vidim debljine (wght@...).";
        const ima = m[1].split(";").some(d => { const [a, b] = d.split("..").map(Number); return b ? a <= 200 && 200 <= b : a === 200; });
        return ima ? true : "Debljina 200 se i dalje ne učitava. Upiši raspon koji je obuhvata, npr. 100..900.";
      },
      uspeh: "Tačno! Sada se učitava i tanka debljina, pa je naslov tanak."
    },
    {
      tip: "greska",
      naslov: "Naslov je u pogrešnom fontu",
      simptom: "Naslov treba da bude u Epilogue, a prikazuje se u fontu sa serifima, kao u novinama.",
      html: `<h1 class="ime">Mina Petrović</h1>`,
      css: `.ime {
  font-family: "Epilouge", Georgia, serif;
  font-size: 4rem;
  font-weight: 300;
  margin: 0;
}`,
      linija: 2,
      popravi: [['"Epilouge"', '"Epilogue"']],
      nagovestaj: "Ovaj red je u redu. Pročitaj ime fonta slovo po slovo.",
      zasto: "Ime fonta je pogrešno napisano (<code>Epilouge</code>). Pregledač ne nađe taj font i ne javlja grešku, nego tiho uzme sledeći sa spiska, Georgia. Zato je dobro da spisak uvek ima rezervne fontove: stranica se vidi i kad nešto pođe naopako.",
      provera: t => /(^|,)\s*"?Epilogue"?\s*(,|$)/.test(t.cs(".ime").fontFamily) ? true : "Ime fonta i dalje nije Epilogue. Uporedi slovo po slovo: E-p-i-l-o-g-u-e.",
      uspeh: "Tako je! Ime je ispravno i naslov je u Epilogue."
    },
    {
      tip: "kviz",
      pitanje: "Šta učitava deo adrese <code>family=Inter:wght@400;500</code>?",
      opcije: [
        { t: "Inter, sve debljine od 400 do 500.", zasto: "Raspon se piše sa dve tačke: <code>400..500</code>. Tačka i zarez odvajaju pojedinačne debljine." },
        { t: "Inter, samo debljine 400 i 500.", tacno: true, zasto: "Tačno. Tačka i zarez odvajaju pojedinačne debljine, a svaka je poseban fajl." },
        { t: "Dva fonta, Inter 400 i Inter 500, koji ne mogu zajedno na stranicu.", zasto: "To je jedan font u dve debljine, i obe mogu da se koriste na istoj stranici." }
      ]
    },
    {
      tip: "dopuni",
      zadatak: "Neka razmak između slova zavisi od veličine slova, pa raste kad slova rastu.",
      html: `<p class="oznaka">pesnikinja ✶ digitalna umetnica</p>`,
      css: `.oznaka {
  font-size: 1.4rem;
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 0.12___;
}`,
      odgovori: ["em"],
      samoTacno: true,
      zasto: "<code>em</code> je veličina slova samog elementa. <code>0.12em</code> je 12% veličine slova, pa se razmak sam prilagodi kad promeniš <code>font-size</code>."
    },
    {
      tip: "kviz",
      pitanje: "Zašto se pomeraji u animacijama teksta, kao <code>translateY(-0.7em)</code>, zadaju u <code>em</code>, a ne u pikselima?",
      opcije: [
        { t: "Jer je em uvek 16 piksela, pa je lakše računati.", zasto: "To važi za <code>rem</code> u korenu stranice (obično). <code>em</code> zavisi od veličine slova elementa." },
        { t: "Jer em zavisi od veličine slova, pa veliko slovo skoči više, a malo manje, i pokret uvek izgleda isto.", tacno: true, zasto: "Tačno. Isti kod radi i na velikom naslovu i na sitnom tekstu, na računaru i na telefonu." },
        { t: "Jer transform ne prima piksele.", zasto: "Prima: <code>translateY(-20px)</code> je ispravno. Samo ne raste zajedno sa slovima." }
      ]
    }
  ]
},

/* ---------------------------------------------------------
   RITAM POKRETA (EASING)
   --------------------------------------------------------- */
{
  id: "easing",
  iskljucena: true,   // lekcija je za sada izbačena iz kursa; obriši ovaj red da se vrati
  oznaka: "Uvod 3",
  naslov: "Ritam pokreta: easing",
  kratko: "Ritam (easing)",
  mini: '<span class="m-ease"><i></i></span>',
  opis: "Isti put, isto trajanje, drugačiji karakter: ease, cubic-bezier, steps i linear().",
  uvod: "Dva pokreta mogu da traju isto i pređu isti put, a da jedan deluje mehanički, a drugi živo. Razlika je u ritmu: gde pokret ubrzava, gde usporava i da li odskoči. Ovde upoznaješ sve ritmove koje CSS ima i učiš kad koji da koristiš.",
  objasnjenje: `
    <p>Engleska reč <em>easing</em> znači „ublažavanje”: pokret se ublaži na početku, na kraju ili na oba mesta. U CSS-u ritam zadaje svojstvo <code>animation-timing-function</code> (kod tranzicija <code>transition-timing-function</code>), a najčešće ga pišemo u skraćenici: <code>animation: ulaz 0.6s ease-out;</code>.</p>
    <p>Ritam ne menja <strong>gde</strong> pokret počinje i završava, ni <strong>koliko</strong> traje. Menja samo kako je brzina raspoređena kroz to vreme. Kao dva auta između dva semafora: oba stignu za deset sekundi, ali jedan krene naglo i koči na kraju, a drugi se polako zaleće.</p>
    <h3>Trka ritmova</h3>
    <p>Sve tačke ispod kreću u istom trenutku, prelaze isti put i traju isto. Pokreni trku i gledaj kako svaka drugačije raspodeli brzinu. Na cilj stižu zajedno (osim onih koje odskoče, pa se vrate).</p>
    <div class="trka-mesto"></div>
    <h3>Zašto linear izgleda mehanički</h3>
    <p>U prirodi ništa ne krene punom brzinom i ne stane u mestu: lopta, auto i ruka imaju inerciju, pa ubrzavaju i usporavaju. Zato nam pokret istom brzinom (<code>linear</code>) deluje kao mašina. Crtači Diznijevih filmova su to zapisali kao jedno od dvanaest pravila animacije, <strong>„polako ulazi, polako izlazi”</strong> (<em>slow in and slow out</em>), u knjizi <em>The Illusion of Life</em> iz 1981. CSS ritmovi su isto pravilo, zapisano brojevima.</p>
    <h3>Ritam govori o težini i karakteru</h3>
    <p>Ritam ne čini pokret samo lepšim, nego i nešto kaže. Lako slovo brzo krene i brzo se smiri; teško sporo kreće i dugo usporava. Odskok deluje razigrano, steps deluje kao mašina ili stari video-igrica, a mek <code>ease-in-out</code> deluje mirno. Isti tekst sa drugim ritmom ima drugi karakter, kao rečenica izgovorena drugim glasom. Ritam vodi i pažnju: oko prati ono što se poslednje smiri.</p>
    <h3>Pet ugrađenih ritmova</h3>
    <table class="tabela"><thead><tr><th>Ritam</th><th>Kako se kreće</th><th>Kad ga koristiš</th></tr></thead><tbody>
      <tr><td><code>linear</code></td><td>ista brzina od početka do kraja</td><td>pokret bez početka i kraja: okretanje, traka koja klizi</td></tr>
      <tr><td><code>ease</code></td><td>brzo ubrza, dugo usporava (podrazumevani ritam)</td><td>kad ne napišeš ništa; dobar za male promene</td></tr>
      <tr><td><code>ease-in</code></td><td>polako krene, pa ubrzava do kraja</td><td>nešto što <strong>izlazi</strong> ili nestaje sa ekrana</td></tr>
      <tr><td><code>ease-out</code></td><td>brzo krene, pa polako stane</td><td>nešto što <strong>ulazi</strong> ili se pojavljuje (najčešći izbor)</td></tr>
      <tr><td><code>ease-in-out</code></td><td>polako krene, ubrza u sredini, polako stane</td><td>pokret s mesta na mesto i pokret napred-nazad, kao dah</td></tr>
    </tbody></table>
    <div class="zapamti"><strong>Pravilo palca</strong><p>Ulazak: <code>ease-out</code>. Izlazak: <code>ease-in</code>. Sa mesta na mesto: <code>ease-in-out</code>. Bez kraja: <code>linear</code>. Ono što ulazi treba brzo da stigne i mirno se smesti; ono što odlazi polako se pokrene i ubrza dok ne nestane.</p></div>
    <h3>cubic-bezier(): svoja kriva od četiri broja</h3>
    <p>Svaki od pet ritmova je zapravo kriva, i svaki može da se napiše kao <code>cubic-bezier(x1, y1, x2, y2)</code>. Kriva uvek kreće iz donjeg levog ugla (početak) i završava u gornjem desnom (kraj). Četiri broja su dve <strong>ručke</strong> koje je savijaju: prva ručka oblikuje početak, druga kraj.</p>
    <ul>
      <li><code>x</code> je vreme i mora da bude između 0 i 1.</li>
      <li><code>y</code> je napredak i sme da izađe iz tog raspona. Ako je <code>y</code> veće od 1, pokret <strong>pređe cilj i vrati se</strong> (odskok). Ako je manje od 0, pokret se prvo malo <strong>vrati unazad</strong>, pa krene (zalet).</li>
    </ul>
    <p>Povuci narandžaste tačke i gledaj kako se pokret menja. Kod ispod se piše sam, i možeš da ga kopiraš u svoj CSS.</p>
    <div class="kriva-mesto"></div>
    <h3>steps(): skokovi umesto pokreta</h3>
    <p><code>steps(5)</code> deli animaciju na 5 jednakih skokova, bez ičega između. Tako radi kucanje (jedan skok, jedan znak) i treptanje kursora. Drugi deo kaže kada se skače:</p>
    <table class="tabela"><thead><tr><th>Zapis</th><th>Šta radi</th></tr></thead><tbody>
      <tr><td><code>steps(5)</code> ili <code>steps(5, jump-end)</code></td><td>skače na kraju svakog dela; prvi kadar se vidi odmah, poslednji tek kad se animacija završi</td></tr>
      <tr><td><code>steps(5, jump-start)</code></td><td>skače na početku svakog dela; prvi skok se desi odmah</td></tr>
      <tr><td><code>steps(5, jump-none)</code></td><td>pokazuje i početak i kraj; skokova je 4, a položaja 5</td></tr>
      <tr><td><code>steps(5, jump-both)</code></td><td>skače i na početku i na kraju; položaja je 6</td></tr>
      <tr><td><code>step-start</code>, <code>step-end</code></td><td>skraćenice za jedan jedini skok; <code>step-end</code> pali i gasi kursor</td></tr>
    </tbody></table>
    <h3>linear() sa tačkama: odskok lopte i opruga</h3>
    <p><code>cubic-bezier</code> ima samo dve ručke, pa može da odskoči najviše jednom. Za loptu koja odskače više puta postoji <code>linear()</code> sa spiskom tačaka. Pregledač ih spaja pravim linijama, a kad je tačaka dovoljno, pokret izgleda glatko:</p>
    <pre><code>/* stigne na cilj za pola vremena, pa čeka */
animation-timing-function: linear(0, 1 50%, 1);

/* lopta koja odskače */
animation-timing-function: linear(0, 0.063, 0.25, 0.563, 1 36.4%, 0.812, 0.75, 0.813, 1 72.7%, 0.953, 0.938, 0.953, 1 90.9%, 0.984, 1);</code></pre>
    <p>Svaki broj je napredak (0 je početak, 1 cilj), a procenat posle njega kaže u kom trenutku. Bez procenta, tačke se ravnomerno rasporede. Ovakve duge spiskove niko ne piše napamet: prave se u alatima (potraži „CSS linear() easing generator”). Radi u svim današnjim pregledačima od 2023.</p>
    <h3>Koliko dugo</h3>
    <ul>
      <li>Male promene u interfejsu (hover, boja, dugme): 150 do 300 ms. Duže deluje tromo.</li>
      <li>Veći pokret, ulazak naslova ili slova: 0.4 do 1 s.</li>
      <li>Ukrasni pokret u petlji (dah, traka, prsten): nekoliko sekundi, da ne privlači previše pažnje.</li>
    </ul>
    <p>Odskok koristi umereno: jednom, na nečemu važnom, kao ime koje pada. Ako sve na stranici odskače, ništa nije posebno.</p>
    <h3>Ritmovi u ovom kursu</h3>
    <ul>
      <li><a href="#slova-padaju">Slova padaju</a>: <code>cubic-bezier(0.2, 0.8, 0.3, 1.3)</code>, odskok jer je <code>y2</code> veće od 1.</li>
      <li><a href="#cink">Cink</a>: <code>ease-out</code>, udarac koji brzo krene i smiri se.</li>
      <li><a href="#dah">Dah</a> i <a href="#podvlaka">Podvlaka</a>: <code>ease-in-out</code>, pokret napred-nazad.</li>
      <li><a href="#traka">Traka</a> i <a href="#tekst-u-krugu">Tekst u krugu</a>: <code>linear</code>, pokret bez kraja.</li>
      <li><a href="#kucanje">Kucanje</a>: <code>steps(16)</code> i <code>step-end</code> za kursor.</li>
    </ul>
    <div class="zapamti"><strong>Zanimljivost</strong><p>Imena kao <em>easeOutBack</em> ili <em>easeInOutQuad</em>, koja ćeš sresti u alatima i na sajtu <code>easings.net</code>, potiču od programera Roberta Penera. Napisao je te jednačine početkom 2000-ih za animacije u Flash-u, i one se i danas koriste u skoro svakom programu za animaciju. Krive možeš da crtaš i na <code>cubic-bezier.com</code>, a Chrome ima isti editor: u F12 › Styles klikni na malu ikonicu krive pored vrednosti ritma.</p></div>
    <h3>Dalje čitanje</h3>
    <ul class="linkovi">
      <li><a href="https://easings.net/" target="_blank" rel="noopener">easings.net</a>: sve poznate krive (Sine, Quad, Back, Elastic, Bounce...) sa grafikom i <code>cubic-bezier</code> vrednošću za CSS.</li>
      <li><a href="https://www.svgator.com/blog/easing-functions/" target="_blank" rel="noopener">SVGator: Easing functions</a>: tekst o vrstama ritma, zašto ritam deluje prirodno i šta poručuje o težini pokreta.</li>
      <li><a href="https://cubic-bezier.com/" target="_blank" rel="noopener">cubic-bezier.com</a>: crtanje i poređenje sopstvenih krivih.</li>
    </ul>
  `,
  primer: {
    html: `<div class="red"><code>linear</code><span class="rec ⟦1|linear⟧">ulazim</span></div>
<div class="red"><code>ease-out</code><span class="rec ease-out">ulazim</span></div>
<div class="red"><code>ease-in</code><span class="rec ease-in">ulazim</span></div>
<div class="red"><code>odskok</code><span class="rec odskok">ulazim</span></div>
<div class="red"><code>lopta</code><span class="rec lopta">ulazim</span></div>`,
    css: `.red {
  display: flex;
  align-items: baseline;
  gap: 18px;
  margin: 4px 0;
}

.red code {
  width: 90px;
  font-size: 13px;
  color: #6e6e6e;
}

.rec {
  display: inline-block;
  font-family: "Epilogue", Arial, sans-serif;
  font-weight: 700;
  font-size: 2rem;
  ⟦2|animation: ulaz 2.4s infinite;⟧
}

⟦3|.linear⟧   { animation-timing-function: linear; }
.ease-out { ⟦4|animation-timing-function: ease-out;⟧ }
.ease-in  { ⟦5|animation-timing-function: ease-in;⟧ }
.odskok   { animation-timing-function: ⟦6|cubic-bezier(0.34, 1.56, 0.64, 1)⟧; }
.lopta    { animation-timing-function: ⟦7|linear(0, 0.063, 0.25, 0.563, 1 36.4%, 0.812, 0.75, 0.813, 1 72.7%, 0.953, 0.938, 0.953, 1 90.9%, 0.984, 1)⟧; }

@keyframes ulaz {
  from {
    opacity: 0;
    transform: translateX(-5em);
  }
  ⟦8|50%, 100%⟧ {
    opacity: 1;
    transform: none;
  }
}`
  },
  napomene: {
    1: "Svaki red ima istu reč i istu animaciju. Razlikuje se samo klasa, a klasa određuje ritam.",
    2: "Skraćenica bez ritma. Kad ritam nije napisan, važi <code>ease</code>. Klase ispod ga menjaju, a pošto stoje <strong>posle</strong> ovog pravila, one pobeđuju.",
    3: "Ista brzina sve vreme. Reč udari u svoje mesto punom brzinom, pa deluje kao da je neko gura.",
    4: "Brzo krene, polako stane. Reč se mirno smesti: najprirodniji ritam za nešto što ulazi.",
    5: "Polako krene, pa ubrzava. Za ulazak deluje pogrešno, jer reč udari u mesto. Zato se <code>ease-in</code> koristi za izlazak.",
    6: "Druga ručka ima <code>y = 1.56</code>, više od 1, pa reč pređe svoje mesto i vrati se. Ovu krivu sajt easings.net zove <em>easeOutBack</em>.",
    7: "<code>linear()</code> sa tačkama: napredak raste do 1 (udar u cilj), padne na 0.75 (odskok), pa opet 1, i tako tri puta, sve manje. To <code>cubic-bezier</code> ne može.",
    8: "Ritam važi između dva kadra, ovde od <code>from</code> do <code>50%</code>. Od 50% do 100% ništa se ne menja, pa reč stoji i čeka sledeći ciklus. Tako lakše uporediš kako je koja stigla."
  },
  pogodi: [
    {
      promena: "U <code>.ease-in</code> promeni <code>ease-in</code> u <code>ease-out</code>.",
      izmena: [[".ease-in  { animation-timing-function: ease-in; }", ".ease-in  { animation-timing-function: ease-out; }"]],
      opcije: ["Treća reč se kreće isto kao druga.", "Treća reč odskoči.", "Treća reč krene kasnije."],
      tacno: 0,
      zasto: "Put i trajanje su isti, pa je ritam jedina razlika. Sa istim ritmom dve reči se kreću potpuno isto.",
      visina: 280
    },
    {
      promena: "U <code>.odskok</code> promeni <code>1.56</code> u <code>1</code>.",
      izmena: [["cubic-bezier(0.34, 1.56, 0.64, 1)", "cubic-bezier(0.34, 1, 0.64, 1)"]],
      opcije: ["Odskok postane veći.", "Odskok nestane, a reč i dalje mirno stane.", "Reč se kreće unazad."],
      tacno: 1,
      zasto: "Odskok postoji samo kad <code>y</code> neke ručke pređe 1. Sa tačno 1 kriva ne izlazi iznad cilja, pa ostaje samo meko usporavanje.",
      visina: 280
    },
    {
      promena: "U <code>.linear</code> promeni <code>linear</code> u <code>steps(4)</code>.",
      izmena: [[".linear   { animation-timing-function: linear; }", ".linear   { animation-timing-function: steps(4); }"]],
      opcije: ["Prva reč ulazi u četiri skoka.", "Prva reč se ponovi četiri puta.", "Prva reč ulazi četiri puta brže."],
      tacno: 0,
      zasto: "<code>steps(4)</code> deli put na četiri jednaka skoka, bez ičega između. Isto se dešava i sa providnošću: reč postaje vidljiva u skokovima.",
      visina: 280
    }
  ],
  predlozi: [
    "Dodaj šesti red sa klasom <code>ease-in-out</code> i uporedi ga sa <code>ease-out</code>.",
    "Napravi „zalet”: <code>cubic-bezier(0.36, -0.4, 0.5, 1)</code>. Reč se prvo malo vrati, pa krene.",
    "U <code>@keyframes</code> promeni <code>50%, 100%</code> u <code>100%</code>. Sada ritam važi kroz ceo ciklus, bez čekanja."
  ],
  vezbe: [
    {
      tip: "kviz",
      pitanje: "Meni se otvara i ulazi na ekran sa strane. Koji ritam je najbolji?",
      opcije: [
        { t: "<code>ease-in</code>", zasto: "<code>ease-in</code> ubrzava do kraja, pa meni udari u svoje mesto. On je dobar za izlazak." },
        { t: "<code>ease-out</code>", tacno: true, zasto: "Tačno. Meni brzo stigne (korisnik ne čeka), a na kraju se mirno smesti." },
        { t: "<code>linear</code>", zasto: "<code>linear</code> deluje mehanički: meni krene i stane punom brzinom." }
      ]
    },
    {
      tip: "greska",
      naslov: "Zvezda se okreće trzavo",
      simptom: "Zvezda treba da se vrti ravnomerno, bez kraja. Umesto toga, svaki krug polako krene, ubrza i skoro stane.",
      html: `<p class="krug"><span class="zvezda">✶</span></p>`,
      css: `.krug {
  text-align: center;
  margin: 0;
}

.zvezda {
  display: inline-block;
  font-size: 5rem;
  color: #e9690a;
  animation: okret 3s infinite;
}

@keyframes okret {
  to { transform: rotate(360deg); }
}`,
      linija: 10,
      popravi: [["animation: okret 3s infinite;", "animation: okret 3s linear infinite;"]],
      nagovestaj: "Ovaj red je u redu. Koji ritam važi kad u animation nije napisan nijedan?",
      zasto: "Kad ritam nije napisan, važi <code>ease</code>: svaki krug ubrza i uspori, pa se vidi gde krug počinje. Za pokret bez kraja treba <code>linear</code>: <code>animation: okret 3s linear infinite;</code>",
      provera: t => /^(linear|cubic-bezier\(0, 0, 1, 1\))$/.test(t.cs(".zvezda").animationTimingFunction) ? true : "Ritam još nije ravnomeran. Svaki krug i dalje ubrzava i usporava.",
      uspeh: "Tako je! Sada se krug ne vidi, okretanje je ravnomerno."
    },
    {
      tip: "greska",
      naslov: "Naslov udari u svoje mesto",
      simptom: "Naslov ulazi sleva, ali krene sporo i na kraju udari punom brzinom. Treba da uđe brzo i mirno se smesti.",
      html: `<h1 class="naslov">Mina</h1>`,
      css: `.naslov {
  font-family: "Epilogue", Arial, sans-serif;
  font-size: 4rem;
  margin: 0;
  animation: ulaz 1.4s ease-in infinite;
}

@keyframes ulaz {
  from {
    opacity: 0;
    transform: translateX(-3em);
  }
  60%, 100% {
    opacity: 1;
    transform: none;
  }
}`,
      linija: 5,
      popravi: [["ease-in infinite", "ease-out infinite"]],
      nagovestaj: "Kadrovi su dobri. Pogledaj ritam u animation.",
      zasto: "<code>ease-in</code> ubrzava do samog kraja, pa naslov udari u mesto. Za ulazak treba ritam koji usporava na kraju: <code>ease-out</code> (ili neka kriva sa mekim krajem).",
      provera: t => {
        const f = t.cs(".naslov").animationTimingFunction;
        const K = { "ease": [0.25, 0.1, 0.25, 1], "ease-out": [0, 0, 0.58, 1], "ease-in-out": [0.42, 0, 0.58, 1], "ease-in": [0.42, 0, 1, 1], "linear": [0, 0, 1, 1] };
        const m = f.match(/^cubic-bezier\(([^)]+)\)$/);
        const b = K[f] || (m && m[1].split(",").map(Number));
        if (!b) return "Za ulazak izaberi glatki ritam koji usporava na kraju, npr. ease-out.";
        const nagib = b[2] === 1 ? Infinity : (1 - b[3]) / (1 - b[2]);  // brzina u poslednjem trenutku
        return nagib < 1 ? true : "Naslov i dalje stiže punom brzinom. Treba ritam koji pred kraj usporava.";
      },
      uspeh: "Tačno! Naslov sada brzo uđe i mirno se smesti."
    },
    {
      tip: "dopuni",
      zadatak: "Upiši drugi broj krive tako da slovo pređe svoje mesto i vrati se (odskok).",
      html: `<h1 class="mina"><span style="--i: 0">M</span><span style="--i: 1">i</span><span style="--i: 2">n</span><span style="--i: 3">a</span></h1>`,
      css: `.mina { font-family: "Epilogue", sans-serif; font-size: 5rem; font-weight: 300; margin: 0; }

.mina span {
  display: inline-block;
  animation: pada 0.9s both;
  animation-delay: calc(var(--i) * 0.12s);
  animation-timing-function: cubic-bezier(0.34, ___, 0.64, 1);
}

@keyframes pada {
  from { opacity: 0; transform: translateY(-1em); }
}`,
      odgovori: ["1.56"],
      prihvati: v => { const n = parseFloat(v); return /^\d*\.?\d+$/.test(v) && n > 1 && n <= 3; },
      zasto: "Drugi broj je <code>y1</code>, visina prve ručke. Kad je veća od 1, kriva izađe iznad cilja, pa slovo pređe svoje mesto i vrati se. Što je broj veći, veći je i odskok (1.56 je umeren)."
    },
    {
      tip: "kviz",
      pitanje: "U trci ritmova, šta je isto za <code>linear</code>, <code>ease-in</code> i <code>ease-out</code>?",
      opcije: [
        { t: "Prosečna brzina u svakom trenutku.", zasto: "Upravo to se razlikuje: jedna je brža na početku, druga na kraju." },
        { t: "Početak, cilj i trajanje. Stižu zajedno, samo drugačije rasporede brzinu.", tacno: true, zasto: "Tačno. Ritam ne menja put ni vreme, menja samo kako je brzina raspoređena." },
        { t: "Ništa, svaka traje koliko joj treba.", zasto: "Sve traju tačno onoliko koliko piše u <code>animation-duration</code>." }
      ]
    },
    {
      tip: "kviz",
      pitanje: "Šta radi <code>animation-timing-function: linear(0, 1 50%, 1);</code>?",
      opcije: [
        { t: "Isto što i linear.", zasto: "Običan <code>linear</code> je <code>linear(0, 1)</code>: do cilja stiže tek na kraju." },
        { t: "Stigne na cilj za pola vremena, pa čeka do kraja.", tacno: true, zasto: "Tačno. Tačka <code>1 50%</code> znači „na pola vremena napredak je 1”, a poslednja tačka <code>1</code> ga drži tamo." },
        { t: "Ide upola brže, pa se vrati na početak.", zasto: "Poslednja tačka je 1, a ne 0, pa ostaje na cilju." }
      ]
    }
  ]
},

/* ---------------------------------------------------------
   1. SLOVA PADAJU
   --------------------------------------------------------- */
{
  id: "slova-padaju",
  naslov: "Slova padaju jedno za drugim",
  kratko: "Slova padaju",
  mini: '<span class="m-pada"><span style="--i:0">M</span><span style="--i:1">i</span><span style="--i:2">n</span><span style="--i:3">a</span></span>',
  opis: "Svako slovo je poseban span, a CSS promenljiva određuje kašnjenje.",
  uvod: "Ime „Mina” se ne pojavi odjednom: slova padaju odozgo, jedno za drugim, i malo odskoče kad stignu. Pređi mišem preko slova da ih podebljaš.",
  objasnjenje: `
    <div class="podsetnik"><strong>Podsetnik: span</strong><p>Svako slovo imena je u svom <code>&lt;span&gt;</code>, jer CSS ne može da izabere jedno slovo unutar reči, ali može ceo span. <code>style="--i: 0"</code> daje slovu redni broj za kašnjenje, <code>display: inline-block</code> mu dozvoljava da pada, a <code>aria-hidden="true"</code> krije pojedinačna slova od čitača ekrana, koji umesto njih pročita <code>aria-label</code> celog naslova.</p></div>
    <p>Trik je u tome da <strong>svako slovo bude poseban element</strong>. Tek tada svako može da ima svoju animaciju i, što je važnije, svoje kašnjenje.</p>
    <p>Umesto da pišemo četiri pravila sa četiri različita <code>animation-delay</code>, svakom slovu u HTML-u damo redni broj kroz <strong>CSS promenljivu</strong> <code>--i</code>, a u CSS-u kašnjenje izračunamo jednom formulom: <code>calc(var(--i) * 0.12s)</code>. Slovo 0 kreće odmah, slovo 1 posle 0.12s, slovo 2 posle 0.24s... Ovakvo stepenasto kretanje zove se <em>stagger</em>.</p>
    <p>Odskok na kraju daje <code>cubic-bezier(0.2, 0.8, 0.3, 1.3)</code>: kriva ritma čiji je drugi broj na kraju veći od 1, pa animacija na trenutak „pretera” i vrati se.</p>
    <div class="zapamti"><strong>Pristupačnost</strong><p>Čitač ekrana bi „Minu” pročitao kao četiri odvojena slova. Zato naslov dobija <code>aria-label="Mina"</code>, a slova <code>aria-hidden="true"</code>.</p></div>
    <h3>Bonus: slovo koje reaguje na miš</h3>
    <p>Kad pređeš mišem preko slova, ono se podeblja i postane narandžasto. To nije animacija, nego <strong>tranzicija</strong>: pravilo <code>.mina span:hover</code> kaže kako slovo izgleda dok je miš iznad njega, a <code>transition: font-weight 0.4s, color 0.4s</code> kaže da promena traje 0.4s umesto da bude trenutna. Debljina može glatko da se menja samo zato što je Epilogue varijabilni font (učitan sa svim debljinama, od 100 do 900).</p>
    <p>Animacija se pusti samo jednom, kad se stranica učita. Dugmetom <strong>Pokreni ponovo</strong> ispod pregleda možeš da je gledaš koliko god puta želiš, a izborom brzine da je usporiš.</p>
  `,
  primer: {
    html: `<h1 class="mina" ⟦1|aria-label="Mina"⟧>
  <span ⟦2|style="--i: 0"⟧ aria-hidden="true">M</span><span style="--i: 1" aria-hidden="true">i</span><span style="--i: 2" aria-hidden="true">n</span><span style="--i: 3" aria-hidden="true">a</span>
</h1>`,
    css: `.mina {
  font-family: "Epilogue", Arial, sans-serif;
  ⟦3|font-size: clamp(5rem, 16vw, 7.5rem);⟧
  font-weight: 300;
  line-height: 0.8;
  letter-spacing: -0.04em;
  margin: 0;
  cursor: default;
}

.mina span {
  ⟦4|display: inline-block;⟧
  ⟦5|animation: pada 0.9s cubic-bezier(0.2, 0.8, 0.3, 1.3) both;⟧
  ⟦6|animation-delay: calc(var(--i) * 0.12s);⟧
  transition: font-weight 0.4s, color 0.4s;
}

⟦7|.mina span:hover⟧ {
  font-weight: 800;
  color: #e9690a;
}

@keyframes pada {
  from {
    opacity: 0;
    ⟦8|transform: translateY(-0.7em) rotate(-10deg);⟧
  }
  to {
    opacity: 1;
    transform: none;
  }
}`
  },
  napomene: {
    1: "Čitač ekrana pročita ovaj natpis, „Mina”, umesto četiri odvojena slova.",
    2: "Promenljiva <code>--i</code> zadata direktno na elementu. Imena CSS promenljivih uvek počinju sa dve crtice. Ovde je to redni broj slova: 0, 1, 2, 3.",
    3: "Veličina slova se sama prilagođava ekranu: na telefonu je manja, na velikom ekranu veća. Za animaciju ovo nije važno, pa ne moraš da ga pamtiš.",
    4: "Najvažniji red u lekciji. <code>&lt;span&gt;</code> je inline element, a <code>transform</code> na inline elementima ne radi. <code>inline-block</code> ga pretvara u „kutiju” koja može da se pomera i okreće, a i dalje stoji u redu sa ostalim slovima.",
    5: "Ime <code>pada</code>, traje 0.9s, ritam je kriva sa odskokom, a <code>both</code> određuje <strong>stanje pre i posle</strong> animacije (<code>animation-fill-mode</code>): <strong>pre</strong> početka slovo već izgleda kao <code>from</code> (nevidljivo), a <strong>posle</strong> kraja ostaje kao <code>to</code>. Bez toga bi slova bljesnula pre nego što krenu da padaju.",
    6: "Kašnjenje se računa iz promenljive: 0 × 0.12s = 0s, 1 × 0.12s = 0.12s, 2 × 0.12s = 0.24s, 3 × 0.12s = 0.36s. Jedno pravilo za sva slova.",
    7: "Bonus: na prelaz mišem slovo podeblja. To radi zato što je Epilogue <strong>varijabilni font</strong> koji ima sve debljine od 100 do 900, pa <code>transition</code> može glatko da ih menja.",
    8: "Početni položaj: 0.7em iznad (em zavisi od veličine slova, pa radi na svakoj veličini) i nakrivljeno 10 stepeni ulevo. Dve funkcije u jednom <code>transform</code> pišu se sa razmakom, bez zareza."
  },
  pogodi: [
    {
      promena: "U <code>animation-delay</code> promeni <code>0.12s</code> u <code>0s</code>.",
      gledaj: "redosled: levo slova kreću jedno za drugim, desno sva u istom trenutku.",
      izmena: [["calc(var(--i) * 0.12s)", "calc(var(--i) * 0s)"]],
      opcije: ["Slova padaju jedno po jedno, sporije.", "Sva slova padnu zajedno, kao jedna reč.", "Slova ne padnu uopšte."],
      tacno: 1,
      zasto: "Sa nulom je svako kašnjenje 0 (3 × 0s = 0s), pa sva slova kreću u istom trenutku. Upravo kašnjenje pravi utisak da slova padaju jedno za drugim.",
      visina: 220
    },
    {
      promena: "U <code>from</code> promeni <code>rotate(-10deg)</code> u <code>rotate(-90deg)</code>.",
      gledaj: "nagib slova dok padaju: desno su na početku položena na bok.",
      izmena: [["rotate(-10deg)", "rotate(-90deg)"]],
      opcije: ["Slova se prevrću dok padaju.", "Slova padaju koso i ostanu nakrivljena.", "Slova se okreću u krug bez kraja."],
      tacno: 0,
      zasto: "Slovo kreće položeno na bok (−90°) i vraća se do <code>transform: none</code>. Na kraju uvek stoji uspravno, jer je to vrednost iz <code>to</code>.",
      visina: 220
    },
    {
      promena: "U <code>from</code> promeni <code>translateY(-0.7em)</code> u <code>translateY(0.7em)</code>.",
      gledaj: "odakle slova dolaze: levo odozgo, desno odozdo.",
      izmena: [["translateY(-0.7em)", "translateY(0.7em)"]],
      opcije: ["Slova padaju sa još veće visine.", "Slova izranjaju odozdo.", "Ništa, smer ne zavisi od znaka."],
      tacno: 1,
      zasto: "Na vebu osa Y raste <strong>naniže</strong>. Negativan broj pomera gore, pozitivan dole. Zato slova sada kreću ispod svog mesta i penju se.",
      visina: 220
    }
  ],
  predlozi: [
    {"t": "Promeni <code>0.12s</code> u <code>0.4s</code>: slova padaju sporije, jedno po jedno.", "izmena": [["calc(var(--i) * 0.12s)", "calc(var(--i) * 0.4s)"]], "objasni": "Broj u <code>calc()</code> je razmak između dva slova. Sa 0.4s slovo „a” kreće tek posle 1.2s."},
    {"t": "Promeni <code>1.3</code> u <code>1</code> u cubic-bezier krivoj. Gde je nestao odskok?", "izmena": [["cubic-bezier(0.2, 0.8, 0.3, 1.3)", "cubic-bezier(0.2, 0.8, 0.3, 1)"]], "objasni": "Odskok postoji samo kad je poslednji broj krive veći od 1. Sa tačno 1 slovo mirno stane."},
    {"t": "Napiši svoje ime: za svako slovo novi <code>span</code> sa sledećim brojem <code>--i</code>.", "izmenaHtml": [["aria-label=\"Mina\"", "aria-label=\"Marko\""], ["<span style=\"--i: 0\" aria-hidden=\"true\">M</span><span style=\"--i: 1\" aria-hidden=\"true\">i</span><span style=\"--i: 2\" aria-hidden=\"true\">n</span><span style=\"--i: 3\" aria-hidden=\"true\">a</span>", "<span style=\"--i: 0\" aria-hidden=\"true\">M</span><span style=\"--i: 1\" aria-hidden=\"true\">a</span><span style=\"--i: 2\" aria-hidden=\"true\">r</span><span style=\"--i: 3\" aria-hidden=\"true\">k</span><span style=\"--i: 4\" aria-hidden=\"true\">o</span>"]], "objasni": "Primer sa imenom Marko. Svako slovo dobija svoj <code>span</code> i sledeći broj: 0, 1, 2, 3, 4. Promeni i <code>aria-label</code>. Ovo je izmena u HTML-u, pa se posle ubacivanja otvara kartica HTML."}
  ],
  vezbe: [
    {
      tip: "greska",
      naslov: "Slova se pojave, ali ne padaju",
      simptom: "Slova polako postanu vidljiva, ali uopšte ne padaju i ne okreću se.",
      html: `<h1 class="mina"><span style="--i: 0">M</span><span style="--i: 1">i</span><span style="--i: 2">n</span><span style="--i: 3">a</span></h1>`,
      css: `.mina {
  font-size: 6rem;
  font-weight: 300;
  margin: 0;
}

.mina span {
  display: inline;
  animation: pada 0.9s ease-out both;
  animation-delay: calc(var(--i) * 0.12s);
}

@keyframes pada {
  from {
    opacity: 0;
    transform: translateY(-0.7em) rotate(-10deg);
  }
}`,
      linija: 8,
      popravi: [["  display: inline;", "  display: inline-block;"]],
      nagovestaj: "Ovaj red je u redu. Providnost radi, a transform ne. Šta transform traži od elementa?",
      zasto: "<code>display: inline</code> je podrazumevano ponašanje spana, a <code>transform</code> na inline elementima ne radi. Zato <code>opacity</code> radi (slova se pojave), a pomeranje ne. Rešenje je <code>display: inline-block</code>.",
      provera: t => t.cs(".mina span").display !== "inline" ? true : "Span je i dalje inline, a na inline elementima transform ne radi.",
      uspeh: "Tako je! Sa inline-block slova sada padaju."
    },
    {
      tip: "greska",
      naslov: "Slova bljesnu pre pada",
      simptom: "Pokreni ponovo i gledaj pažljivo: poslednja slova se na trenutak vide na svom mestu, nestanu, pa tek onda padnu.",
      html: `<h1 class="mina"><span style="--i: 0">M</span><span style="--i: 1">i</span><span style="--i: 2">n</span><span style="--i: 3">a</span></h1>`,
      css: `.mina {
  font-size: 6rem;
  font-weight: 300;
  margin: 0;
}

.mina span {
  display: inline-block;
  animation: pada 0.9s ease-out;
  animation-delay: calc(var(--i) * 0.4s);
}

@keyframes pada {
  from {
    opacity: 0;
    transform: translateY(-0.7em) rotate(-10deg);
  }
}`,
      linija: 9,
      popravi: [["  animation: pada 0.9s ease-out;", "  animation: pada 0.9s ease-out both;"]],
      nagovestaj: "Ovaj red nije problem. Šta slovo radi dok čeka da počne svoju animaciju?",
      zasto: "Dok slovo čeka svoje kašnjenje, animacija još ne važi, pa se vidi njegov normalan izgled. Vrednost <code>both</code> (ili <code>backwards</code>) za stanje pre i posle animacije kaže pregledaču da i tokom čekanja primeni <code>from</code> stanje, pa je slovo nevidljivo dok ne krene.",
      provera: t => /both|backwards/.test(t.cs(".mina span", 3).animationFillMode) ? true : "Slova i dalje bljesnu: tokom čekanja ne važi stanje iz from. Treba both ili backwards (stanje pre i posle animacije).",
      uspeh: "Odlično! Slova sada čekaju nevidljiva."
    },
    {
      tip: "dopuni",
      zadatak: "Neka slova kreću u razmaku od pola sekunde.",
      html: `<h1 class="mina"><span style="--i: 0">M</span><span style="--i: 1">i</span><span style="--i: 2">n</span><span style="--i: 3">a</span></h1>`,
      css: `.mina { font-size: 6rem; font-weight: 300; margin: 0; }

.mina span {
  display: inline-block;
  animation: pada 0.9s ease-out both;
  animation-delay: calc(var(--i) * ___);
}

@keyframes pada {
  from { opacity: 0; transform: translateY(-0.7em) rotate(-10deg); }
}`,
      odgovori: ["0.5s", ".5s", "500ms"],
      zasto: "Pola sekunde se piše <code>0.5s</code> (ili <code>500ms</code>). Jedinica je obavezna: <code>calc(var(--i) * 0.5)</code> bi bio samo broj, a kašnjenje mora da bude vreme."
    },
    {
      tip: "kviz",
      pitanje: "Slovo „a” ima <code>--i: 3</code>, a korak je <code>0.12s</code>. Kada kreće njegova animacija?",
      opcije: [
        { t: "Posle 0.12s", zasto: "To je kašnjenje slova sa <code>--i: 1</code>." },
        { t: "Posle 0.36s", tacno: true, zasto: "Tačno: 3 × 0.12s = 0.36s." },
        { t: "Posle 3s", zasto: "Promenljiva se množi sa 0.12s, nije sama po sebi vreme." }
      ]
    },
    {
      tip: "greska",
      naslov: "Debljina skoči naglo",
      simptom: "Pređi mišem preko slova u pregledu: boja se menja polako, ali slovo naglo skoči sa tankog na debelo.",
      html: `<h1 class="mina"><span style="--i: 0">M</span><span style="--i: 1">i</span><span style="--i: 2">n</span><span style="--i: 3">a</span></h1>`,
      css: `.mina {
  font-family: "Epilogue", Arial, sans-serif;
  font-size: 6rem;
  font-weight: 300;
  margin: 0;
}

.mina span {
  display: inline-block;
  transition: color 0.4s;
}

.mina span:hover {
  font-weight: 800;
  color: #e9690a;
}`,
      linija: 10,
      popravi: [["transition: color 0.4s;", "transition: font-weight 0.4s, color 0.4s;"]],
      nagovestaj: "Ovaj red nije problem. Koje svojstvo kaže pregledaču šta da menja polako?",
      zasto: "<code>transition</code> menja polako samo svojstva koja su u njemu navedena. Ovde je navedena samo boja (<code>color</code>), pa se debljina menja odjednom. Zato u isti red treba dodati i <code>font-weight</code>, a dva svojstva se odvajaju zarezom. Ispravan red glasi: <code>transition: font-weight 0.4s, color 0.4s;</code>",
      provera: t => { const s = t.cs(".mina span"); const sv = s.transitionProperty.split(",").map(x => x.trim()); const tr = s.transitionDuration.split(",").map(t.sek); const i = sv.findIndex(x => x === "font-weight" || x === "all"); return i >= 0 && (tr[i] ?? tr[0]) > 0 ? true : "Debljina i dalje nije u tranziciji, pa se menja naglo."; },
      uspeh: "Tačno! Sada se i debljina menja glatko."
    },
    {
      tip: "greska",
      naslov: "Podebljaju se sva slova odjednom",
      simptom: "Pređi mišem preko jednog slova: umesto samo tog slova, podebljaju se i oboje sva četiri.",
      html: `<h1 class="mina"><span style="--i: 0">M</span><span style="--i: 1">i</span><span style="--i: 2">n</span><span style="--i: 3">a</span></h1>`,
      css: `.mina {
  font-family: "Epilogue", Arial, sans-serif;
  font-size: 6rem;
  font-weight: 300;
  margin: 0;
}

.mina span {
  display: inline-block;
  transition: font-weight 0.4s, color 0.4s;
}

.mina:hover span {
  font-weight: 800;
  color: #e9690a;
}`,
      linija: 13,
      popravi: [[".mina:hover span {", ".mina span:hover {"]],
      nagovestaj: "Ovaj red je u redu. Pogledaj selektor koji se primenjuje na prelaz mišem.",
      zasto: "<code>.mina:hover span</code> znači „svi spanovi u naslovu, kad je miš bilo gde iznad naslova”, pa se menjaju sva slova. <code>:hover</code> treba da stoji na samom slovu: <code>.mina span:hover</code> znači „baš onaj span preko kog je miš”.",
      provera: t => t.pravila().some(r => r.selectorText && /span:hover\b/.test(r.selectorText) && r.style && r.style.fontWeight) ? true : "Pravilo sa :hover i dalje ne stoji na samom slovu (span).",
      uspeh: "Tako je! Sada se menja samo slovo ispod miša."
    },
    {
      tip: "dopuni",
      zadatak: "Neka slovo podeblja i promeni boju kad se pređe mišem preko njega.",
      html: `<h1 class="mina"><span style="--i: 0">M</span><span style="--i: 1">i</span><span style="--i: 2">n</span><span style="--i: 3">a</span></h1>`,
      css: `.mina { font-family: "Epilogue", sans-serif; font-size: 6rem; font-weight: 300; margin: 0; }
.mina span { display: inline-block; transition: font-weight 0.4s, color 0.4s; }

.mina span:___ {
  font-weight: 800;
  color: #e9690a;
}`,
      odgovori: ["hover"],
      samoTacno: true,
      zasto: "<code>:hover</code> je pseudo-klasa: važi dok je miš iznad elementa. Pređi mišem preko slova u pregledu da probaš. (Na telefonu nema miša, pa se hover tamo uglavnom ne vidi.)"
    }
  ]
},

/* ---------------------------------------------------------
   2. CINK
   --------------------------------------------------------- */
{
  id: "cink",
  naslov: "Cink: kratak udarac, pa tišina",
  kratko: "Cink",
  mini: '<span class="m-cink"><span style="--i:0">cink</span><span style="--i:1">cink</span><span style="--i:2">cink</span></span>',
  opis: "Procenti u @keyframes: udarac na početku ciklusa, pa mirovanje.",
  uvod: "U pesmi „Cink” reči kratko poskoče i bljesnu narandžasto, jedna za drugom, kao kašičica koja zazvoni o šolju. Ovde učimo kako procentima u @keyframes rasporediti vreme.",
  objasnjenje: `
    <div class="podsetnik"><strong>Podsetnik: span</strong><p>Ovde je svaka <strong>reč</strong> „cink” u svom <code>&lt;span&gt;</code>, pa svaka može da zazvoni u svoje vreme (<code>--i</code> je redni broj reči). Pravilo <code>.cink span</code> bira samo te spanove, a ne ceo pasus. Bez <code>display: inline-block</code> reči ne bi mogle da skaču.</p></div>
    <p>Do sada smo imali samo <code>from</code> i <code>to</code>. Ali <code>@keyframes</code> prima bilo koje procente, i oni su <strong>tačke na vremenskoj liniji</strong> jednog ciklusa. Ciklus traje 2.4s, pa je 6% isto što i 0.144s, a 22% je 0.528s.</p>
    <p>Ceo udarac (skok, odskok, smirivanje) staje u prvih 22% ciklusa. Od 22% do 100% ništa se ne menja: to je <strong>tišina</strong> do sledećeg udarca. Tako dobijamo ritam bez JavaScript-a i bez dodatnog kašnjenja.</p>
    <div class="zapamti"><strong>Zapamti</strong><p>Kad više procenata ima iste vrednosti, piši ih zajedno, odvojene zarezom: <code>22%, 100% { ... }</code>.</p></div>
    <p>Kao kod slova koja padaju, svaka reč ima svoj broj <code>--i</code>, pa reči udaraju jedna za drugom.</p>
  `,
  primer: {
    html: `<article class="pesma">
  <h2 class="pesma-naslov"><span>01</span> Cink</h2>
  <p>ujutru, uz čašu vode,</p>
  <p class="cink">
    <span ⟦1|style="--i: 0"⟧>cink</span>
    <span style="--i: 1">cink</span>
    <span style="--i: 2">cink</span>
    <span style="--i: 3">cink</span>
  </p>
  <p>kao tanak metalni zvuk kašičice</p>
  <p>o ivicu šolje.</p>
</article>`,
    css: `.pesma p {
  margin: 0;
  font-size: 1.3rem;
}

.pesma-naslov {
  font-size: 13px;
  font-weight: 500;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: #6e6e6e;
  margin: 0 0 20px;
}

.pesma-naslov span {
  color: #e9690a;
  margin-right: 0.8em;
}

.pesma .cink {
  ⟦2|display: flex;⟧
  flex-wrap: wrap;
  gap: 0 0.3em;
  font-family: "Epilogue", Arial, sans-serif;
  font-weight: 800;
  font-size: 3.2rem;
  line-height: 1;
  margin: 22px 0 18px;
}

.cink span {
  display: inline-block;
  ⟦3|color: #b3b3b3;⟧
  ⟦4|animation: cink 2.4s ease-out infinite;⟧
  ⟦5|animation-delay: calc(var(--i) * 0.3s);⟧
}

@keyframes cink {
  0% {
    transform: none;
    color: #b3b3b3;
  }
  ⟦6|6%⟧ {
    transform: translateY(-0.18em) rotate(-5deg);
    color: #e9690a;
  }
  ⟦7|14%⟧ {
    transform: translateY(0) rotate(2deg);
  }
  ⟦8|22%, 100%⟧ {
    transform: none;
    color: #b3b3b3;
  }
}`
  },
  napomene: {
    1: "Redni broj reči, isto kao <code>--i</code> kod slova koja padaju.",
    2: "Reči su u flex redu, sa razmakom <code>gap: 0 0.3em</code> (redovi, kolone). Ako ne stanu, <code>flex-wrap</code> ih prelomi u novi red.",
    3: "Osnovna boja, siva kao metal. Animacija je kratko menja u narandžastu.",
    4: "Ciklus traje 2.4s i ponavlja se zauvek. <code>ease-out</code> se primenjuje između <strong>svaka dva susedna koraka</strong>, pa svaki deo udarca brzo krene i polako se smiri.",
    5: "Reči kasne 0, 0.3, 0.6 i 0.9 sekundi, pa udaraju jedna za drugom, kao niz kucanja.",
    6: "Vrhunac udarca, posle 6% ciklusa (oko 0.14s): reč skoči malo gore, nagne se i bljesne narandžasto.",
    7: "Odskok: reč se vrati dole i nagne na drugu stranu (2deg). Boja ovde nije zadata, pa se meša između narandžaste i sive iz susednih koraka.",
    8: "Od 22% pa do kraja reč miruje. Taj dugi mir (78% ciklusa) je „tišina” posle zvuka. Dva procenta sa istim vrednostima pišemo u jednom pravilu."
  },
  pogodi: [
    {
      promena: "U <code>animation-delay</code> promeni <code>0.3s</code> u <code>0s</code>.",
      gledaj: "ritam: levo četiri udarca jedan za drugim, desno jedan zajednički udarac.",
      brzina: 1,
      izmena: [["calc(var(--i) * 0.3s)", "calc(var(--i) * 0s)"]],
      opcije: ["Sve četiri reči udare zajedno, kao jedan zvuk.", "Reči udaraju sporije.", "Reči prestanu da skaču."],
      tacno: 0,
      zasto: "Bez kašnjenja sve reči kreću u istom trenutku. Ritam „cink, cink, cink” nestaje i ostaje jedan udarac.",
      visina: 260
    },
    {
      promena: "Promeni trajanje <code>2.4s</code> u <code>1.2s</code>.",
      gledaj: "pauzu između dva niza udaraca: desno je upola kraća.",
      brzina: 1,
      izmena: [["cink 2.4s", "cink 1.2s"]],
      opcije: ["Udarci postanu duži, a tišina ista.", "Sve se dešava dvaput brže, i tišina je upola kraća.", "Reči udare samo jednom."],
      tacno: 1,
      zasto: "Procenti u <code>@keyframes</code> su delovi trajanja. Kad je ciklus upola kraći, i udarac (0 do 22%) i tišina (22 do 100%) traju upola kraće.",
      visina: 260
    },
    {
      promena: "Obriši <code>color: #e9690a;</code> iz kadra <code>6%</code>.",
      gledaj: "boju u trenutku skoka: levo bljesne narandžasto, desno ostaje siva.",
      brzina: 1,
      izmena: [["rotate(-5deg);\n    color: #e9690a;", "rotate(-5deg);"]],
      opcije: ["Reči i dalje skaču, ali više ne bljesnu narandžasto.", "Reči prestanu i da skaču.", "Reči postanu narandžaste zauvek."],
      tacno: 0,
      zasto: "Svako svojstvo u <code>@keyframes</code> se animira posebno. Kad boja nema svoj kadar, ostaje siva, a <code>transform</code> radi kao i pre.",
      visina: 260
    }
  ],
  predlozi: [
    {"t": "Promeni <code>22%, 100%</code> u <code>60%, 100%</code>: udarac se razvuče, tišina skrati.", "izmena": [["  22%, 100% {", "  60%, 100% {"]], "objasni": "Kadar koji završava udarac se pomera sa 22% na 60%. Udarac sada traje duže, a tišina do sledećeg je kraća."},
    {"t": "Promeni korak kašnjenja <code>0.3s</code> u <code>0.6s</code> (pazi da 4 × 0.6s ne pređe ciklus).", "izmena": [["calc(var(--i) * 0.3s)", "calc(var(--i) * 0.6s)"]], "objasni": "Poslednja reč kreće posle 3 × 0.6 = 1.8s, što još staje u ciklus od 2.4s. Sa 0.8s bi kretala tek posle 2.4s, u sledećem ciklusu."},
    {"t": "Dodaj u <code>6%</code> i <code>scale(1.2)</code> u transform.", "izmena": [["    transform: translateY(-0.18em) rotate(-5deg);\n    color: #e9690a;", "    transform: translateY(-0.18em) rotate(-5deg) scale(1.2);\n    color: #e9690a;"]], "objasni": "Više funkcija u jednom <code>transform</code> piše se jedna za drugom, sa razmakom i bez zareza. Reč u skoku sada i poraste."}
  ],
  vezbe: [
    {
      tip: "greska",
      naslov: "Sve reči udaraju zajedno",
      simptom: "Reči treba da zvone jedna za drugom, a sve skaču istovremeno.",
      html: `<p class="cink"><span style="--i: 0">cink</span> <span style="--i: 1">cink</span> <span style="--i: 2">cink</span> <span style="--i: 3">cink</span></p>`,
      css: `.cink {
  font-size: 3rem;
  font-weight: 800;
  margin: 0;
}

.cink span {
  display: inline-block;
  color: #b3b3b3;
  animation: cink 2.4s ease-out infinite;
  animation-delay: 0.3s;
}

@keyframes cink {
  6% {
    transform: translateY(-0.18em) rotate(-5deg);
    color: #e9690a;
  }
  22%, 100% {
    transform: none;
  }
}`,
      linija: 11,
      popravi: [["  animation-delay: 0.3s;", "  animation-delay: calc(var(--i) * 0.3s);"]],
      nagovestaj: "Ovaj red nije problem. Gde se koristi broj --i?",
      zasto: "Svaka reč ima svoj <code>--i</code>, ali ga CSS nigde ne koristi: sve reči kasne istih 0.3s. Kašnjenje treba izračunati iz promenljive: <code>calc(var(--i) * 0.3s)</code>.",
      provera: t => { const k = [0, 1, 2, 3].map(i => t.sek(t.cs(".cink span", i).animationDelay)); return k[1] > k[0] && k[2] > k[1] && k[3] > k[2] ? true : `Kašnjenja reči su sada ${k.map(x => x + "s").join(", ")}. Svaka reč treba da kasni više od prethodne.`; },
      uspeh: "Tačno! Sad zvone redom."
    },
    {
      tip: "greska",
      naslov: "Zazvoni samo jednom",
      simptom: "Reči udare jednom na početku i posle toga ćute zauvek.",
      html: `<p class="cink"><span style="--i: 0">cink</span> <span style="--i: 1">cink</span> <span style="--i: 2">cink</span></p>`,
      css: `.cink {
  font-size: 3rem;
  font-weight: 800;
  margin: 0;
}

.cink span {
  display: inline-block;
  color: #b3b3b3;
  animation: cink 2.4s ease-out;
  animation-delay: calc(var(--i) * 0.3s);
}

@keyframes cink {
  6% {
    transform: translateY(-0.18em) rotate(-5deg);
    color: #e9690a;
  }
  22%, 100% {
    transform: none;
  }
}`,
      linija: 10,
      popravi: [["  animation: cink 2.4s ease-out;", "  animation: cink 2.4s ease-out infinite;"]],
      nagovestaj: "Ovaj red je u redu. Koliko puta se animacija ponavlja ako to ne napišemo?",
      zasto: "Podrazumevano se animacija pusti <strong>jednom</strong>. Za stalno zvonjenje dodaj <code>infinite</code>.",
      provera: t => t.cs(".cink span").animationIterationCount === "infinite" ? true : "Animacija se i dalje ne ponavlja zauvek.",
      uspeh: "Tako je, sad zvoni stalno."
    },
    {
      tip: "dopuni",
      zadatak: "Udarac zauzima prvih 22% ciklusa. Koliko mora da traje ceo ciklus da bi udarac trajao tačno 0.44s?",
      html: `<p class="cink"><span style="--i: 0">cink</span> <span style="--i: 1">cink</span> <span style="--i: 2">cink</span></p>`,
      css: `.cink { font-size: 3rem; font-weight: 800; margin: 0; }

.cink span {
  display: inline-block;
  color: #b3b3b3;
  animation: cink ___ ease-out infinite;
  animation-delay: calc(var(--i) * 0.3s);
}

@keyframes cink {
  6% { transform: translateY(-0.18em) rotate(-5deg); color: #e9690a; }
  22%, 100% { transform: none; }
}`,
      odgovori: ["2s", "2.0s", "2000ms"],
      zasto: "22% od ciklusa = 0.44s, pa je ciklus 0.44 / 0.22 = <code>2s</code>."
    },
    {
      tip: "kviz",
      pitanje: "Šta reč radi između 22% i 100% ciklusa?",
      opcije: [
        { t: "Polako se vraća u sivu boju.", zasto: "U sivu se vrati već do 22%. Posle toga se ništa ne menja." },
        { t: "Ništa, miruje. To je pauza do sledećeg udarca.", tacno: true, zasto: "Tačno. Oba koraka imaju iste vrednosti, pa nema šta da se animira." },
        { t: "Ponavlja udarac još tri puta.", zasto: "Udarac se ponavlja tek u sledećem ciklusu, zahvaljujući <code>infinite</code>." }
      ]
    }
  ]
},

/* ---------------------------------------------------------
   3. DAH
   --------------------------------------------------------- */
{
  id: "dah",
  naslov: "Dah: tekst koji diše",
  kratko: "Dah",
  mini: '<span class="m-dah">vazduh</span>',
  opis: "Razmak između slova i debljina varijabilnog fonta, i negativno kašnjenje.",
  uvod: "U pesmi „Dah” dva reda se šire i skupljaju, tanje se i debljaju, kao pluća. Kad jedan udiše, drugi izdiše. Za to je dovoljan jedan @keyframes i jedan minus.",
  objasnjenje: `
    <p>Ovde ne pomeramo tekst, nego menjamo njegovu tipografiju: <code>letter-spacing</code> (razmak između slova) i <code>font-weight</code> (debljinu). Debljina može glatko da se animira samo kod <strong>varijabilnih fontova</strong>, koji u jednom fajlu imaju sve debljine. Epilogue je takav, a na Google Fonts ga učitavamo sa celim rasponom: <code>Epilogue:wght@100..900</code>.</p>
    <p>Oba reda koriste <strong>istu</strong> animaciju. Razlika je u kašnjenju: drugi red ima <code>animation-delay: -2s</code>. <strong>Negativno kašnjenje</strong> znači „počni kao da je animacija već trajala 2 sekunde”. Ciklus traje 4s, pa drugi red kreće od sredine, tačno suprotno od prvog.</p>
    <div class="zapamti"><strong>Zapamti</strong><p>Kad su <code>0%</code> i <code>100%</code> isti, petlja je bešavna: kraj jednog ciklusa je isti kao početak sledećeg, pa nema trzaja.</p></div>
  `,
  primer: {
    html: `<article class="pesma">
  <p>probudiš se,</p>
  <p>pogledaš u prozor:</p>
  <p class="dah udah">vazduh unutra</p>
  <p class="dah izdah">vazduh napolje</p>
  <p>tek onda vesti.</p>
</article>`,
    css: `.pesma p {
  margin: 0;
  font-size: 1.3rem;
}

.pesma .dah {
  ⟦1|font-family: "Epilogue", Arial, sans-serif;⟧
  font-size: 2.2rem;
  line-height: 1.25;
  ⟦2|animation: dah 4s ease-in-out infinite;⟧
}

.pesma .udah {
  margin-top: 18px;
}

.pesma .izdah {
  margin-bottom: 18px;
  ⟦3|animation-delay: -2s;⟧
}

@keyframes dah {
  ⟦4|0%, 100%⟧ {
    ⟦5|letter-spacing: -0.03em;⟧
    font-weight: 900;
  }
  50% {
    letter-spacing: 0.22em;
    ⟦6|font-weight: 100;⟧
  }
}`
  },
  napomene: {
    1: "Varijabilni font. Bez njega bi pregledač imao samo nekoliko debljina i skakao bi sa jedne na drugu umesto da ih glatko menja.",
    2: "Ciklus od 4s (udah + izdah), ritam <code>ease-in-out</code>: polako krene i polako stane na oba kraja, kao pravo disanje.",
    3: "Negativno kašnjenje: red kreće od sredine animacije (2s od 4s), pa je uvek u suprotnoj fazi od reda iznad. Dok se jedan širi, drugi se skuplja.",
    4: "Početak i kraj su isti, pa je petlja bešavna.",
    5: "Razmak između slova u <code>em</code>, srazmerno veličini slova. Negativan razmak približava slova.",
    6: "Najtanja debljina, 100. Sredina ciklusa: tekst je tanak i širok, kao pun udah."
  },
  pogodi: [
    {
      promena: "U <code>.izdah</code> promeni <code>animation-delay: -2s</code> u <code>0s</code>.",
      gledaj: "dva reda zajedno: levo je jedan debeo kad je drugi tanak, desno su uvek isti.",
      brzina: 1,
      izmena: [["animation-delay: -2s;", "animation-delay: 0s;"]],
      opcije: ["Oba reda dišu zajedno, u istom ritmu.", "Drugi red kreće dve sekunde kasnije.", "Drugi red prestane da diše."],
      tacno: 0,
      zasto: "Negativno kašnjenje pomera drugi red na sredinu ciklusa, pa radi suprotno od prvog. Sa nulom oba reda kreću od početka i dišu zajedno.",
      visina: 260
    },
    {
      promena: "Promeni trajanje <code>4s</code> u <code>1.5s</code>.",
      gledaj: "brzinu disanja: desno je skoro tri puta brže.",
      brzina: 1,
      izmena: [["dah 4s", "dah 1.5s"]],
      opcije: ["Disanje postane sporije i mirnije.", "Disanje postane brzo, zadihano.", "Animacija se pusti samo jednom."],
      tacno: 1,
      zasto: "Kraći ciklus znači brži dah. Pitanje za pesmu: šta ona želi, miran dah pred jutarnje vesti ili zadihanost? Isti kod, drugo značenje. (Kašnjenje −2s sada preskače više od celog ciklusa, pa se redovi više ne kreću tačno suprotno.)",
      visina: 260
    },
    {
      promena: "Promeni ritam <code>ease-in-out</code> u <code>linear</code>.",
      gledaj: "trenutak kad su slova najrazmaknutija: levo uspore i mirno okrenu, desno naglo promene smer.",
      brzina: 1,
      izmena: [["ease-in-out", "linear"]],
      opcije: ["Pokret postane mehanički, bez usporavanja na krajevima.", "Slova se menjaju u skokovima.", "Ništa se ne vidi drugačije."],
      tacno: 0,
      zasto: "<code>ease-in-out</code> usporava na početku i na kraju, kao pravi dah. <code>linear</code> ide istom brzinom i na krajevima naglo okrene smer.",
      visina: 260
    }
  ],
  predlozi: [
    {"t": "Promeni <code>-2s</code> u <code>0s</code>: redovi sada dišu zajedno.", "izmena": [["animation-delay: -2s;", "animation-delay: 0s;"]], "objasni": "Drugi red više ne kreće od sredine ciklusa, pa oba reda dišu zajedno."},
    {"t": "Ubrzaj disanje na <code>2s</code>. Šta onda treba da bude kašnjenje drugog reda?", "izmena": [["dah 4s", "dah 2s"], ["animation-delay: -2s;", "animation-delay: -1s;"]], "objasni": "Ciklus je sada 2s. Da bi drugi red i dalje radio suprotno, kašnjenje mora da bude pola ciklusa: <code>-1s</code>."},
    {"t": "Umesto letter-spacing animiraj <code>font-size</code> između 2rem i 2.6rem.", "izmena": [["    letter-spacing: -0.03em;\n    font-weight: 900;", "    font-size: 2rem;\n    font-weight: 900;"], ["    letter-spacing: 0.22em;\n    font-weight: 100;", "    font-size: 2.6rem;\n    font-weight: 100;"]], "objasni": "U oba kadra <code>letter-spacing</code> menjamo sa <code>font-size</code>. Slova sada rastu i smanjuju se umesto da se razmiču."}
  ],
  vezbe: [
    {
      tip: "greska",
      naslov: "Dišu kao jedan",
      simptom: "Redovi treba da budu u suprotnoj fazi (jedan se širi dok se drugi skuplja), a kreću se potpuno isto.",
      html: `<p class="dah">vazduh unutra</p><p class="dah izdah">vazduh napolje</p>`,
      css: `.dah {
  font-family: "Epilogue", sans-serif;
  font-size: 2.2rem;
  margin: 0;
  animation: dah 4s ease-in-out infinite;
}

.izdah {
  animation-delay: -4s;
}

@keyframes dah {
  0%, 100% {
    letter-spacing: -0.03em;
    font-weight: 900;
  }
  50% {
    letter-spacing: 0.22em;
    font-weight: 100;
  }
}`,
      linija: 9,
      popravi: [["animation-delay: -4s;", "animation-delay: -2s;"]],
      nagovestaj: "Ovaj red je ispravan. Gde se zadaje pomak drugog reda?",
      zasto: "Pomak od -4s je ceo ciklus, pa je drugi red opet na istom mestu kao prvi. Suprotna faza je pola ciklusa: <code>-2s</code>.",
      provera: t => { const a = t.cs(".dah", 0), b = t.cs(".izdah"); const T = t.sek(a.animationDuration); const r = (((t.sek(b.animationDelay) - t.sek(a.animationDelay)) % T) + T) % T; return Math.abs(r - T / 2) < 0.01 ? true : `Redovi su sada pomereni za ${r}s, a ciklus traje ${T}s. Za suprotnu fazu pomak mora da bude pola ciklusa.`; },
      uspeh: "Tačno, sada su u suprotnoj fazi."
    },
    {
      tip: "kviz",
      pitanje: "Šta bi se desilo kad bi <code>100%</code> imao <code>font-weight: 100</code>, a <code>0%</code> <code>font-weight: 900</code>?",
      opcije: [
        { t: "Ništa posebno, animacija bi bila ista.", zasto: "Razlika bi se jasno videla na kraju svakog ciklusa." },
        { t: "Na kraju svakog ciklusa tekst bi naglo skočio sa tankog na debeo.", tacno: true, zasto: "Tačno. Posle 100% sledi 0% sledećeg ciklusa. Ako nisu isti, nastaje trzaj." },
        { t: "Animacija se ne bi pokrenula.", zasto: "Pokrenula bi se, samo ne bi bila bešavna." }
      ]
    },
    {
      tip: "dopuni",
      zadatak: "Neka disanje polako kreće i polako staje na oba kraja.",
      html: `<p class="dah">vazduh unutra</p>`,
      css: `.dah {
  font-family: "Epilogue", sans-serif;
  font-size: 2.4rem;
  margin: 0;
  animation: dah 4s ___ infinite;
}

@keyframes dah {
  0%, 100% { letter-spacing: -0.03em; font-weight: 900; }
  50% { letter-spacing: 0.22em; font-weight: 100; }
}`,
      odgovori: ["ease-in-out"],
      zasto: "<code>ease-in</code> polako kreće, <code>ease-out</code> polako staje, a <code>ease-in-out</code> radi oba. Probaj i <code>linear</code> da vidiš kako mehanički izgleda."
    }
  ]
},

/* ---------------------------------------------------------
   4. BESKONAČNA TRAKA
   --------------------------------------------------------- */
{
  id: "traka",
  naslov: "Beskonačna traka",
  kratko: "Beskonačna traka",
  mini: '<div class="m-traka"><div><span>pišem ✶ brišem ✶</span><span>pišem ✶ brišem ✶</span></div></div>',
  opis: "Tekst napisan dvaput klizi bez kraja i bez vidljivog spoja.",
  uvod: "Traka „pišem ✶ brišem ✶ pišem ponovo” klizi preko stranice i nikad se ne završi. Tajna: tekst je napisan dva puta, a pomeramo ga za tačno polovinu.",
  objasnjenje: `
    <div class="podsetnik"><strong>Podsetnik: span</strong><p>Svaka fraza u traci je u svom <code>&lt;span&gt;</code>, a zvezdice su spanovi sa klasom <code>zvezda</code>. Spanovi ovde ne skaču, nego služe da CSS može da im da font, razmak i boju, i da zabrani prelamanje fraze u dva reda. Druga polovina teksta je ponovljena sa <code>aria-hidden="true"</code>, da je čitač ekrana ne pročita dvaput.</p></div>
    <p>Traka ima dva sloja: spoljni <code>.traka</code> je „prozor” koji krije sve što viri (<code>overflow: hidden</code>), a unutrašnji <code>.traka-sadrzaj</code> je dugačak red teksta koji se pomera ulevo.</p>
    <p>Sadržaj je napisan <strong>dvaput, jedan za drugim</strong>. Kad se red pomeri za tačno pola svoje širine (<code>translateX(-50%)</code>), na ekranu je druga polovina, a ona izgleda isto kao prva. U tom trenutku animacija skoči na početak, ali to oko ne vidi, jer je slika ista.</p>
    <div class="zapamti"><strong>Zapamti</strong><p>Procenat u <code>translateX</code> se računa od širine <strong>samog elementa</strong>, ne roditelja. Zato je važno <code>width: max-content</code>: red je širok koliko sav tekst u njemu.</p></div>
    <div class="zapamti"><strong>Zamka: kratak tekst na širokom ekranu</strong><p>Svaka polovina mora da bude <strong>bar široka koliko i sama traka</strong>. Ako nije, pred kraj ciklusa druga polovina ne stigne da popuni prozor i desno se vidi prazno. Zato je u primeru u svakoj polovini dovoljno teksta za i najšire ekrane. Ako je tvoj tekst kratak, ponovi ga više puta u svakoj polovini.</p></div>
    <p>Druga polovina ima <code>aria-hidden="true"</code>, da je čitač ekrana ne bi pročitao dva puta.</p>
  `,
  primer: {
    html: `<div class="traka">
  <div class="traka-sadrzaj">
    <span>pišem</span><span class="zvezda">✶</span>
    <span>brišem</span><span class="zvezda">✶</span>
    <span>pišem ponovo</span><span class="zvezda">✶</span>
    <span>čuvam kao pesma_final_FINAL2.html</span><span class="zvezda">✶</span>
    <span>zatvaram zagrade</span><span class="zvezda">✶</span>
    <span>brišem suvišne razmake</span><span class="zvezda">✶</span>
    <span>čekam da vidim gde će da pukne</span><span class="zvezda">✶</span>

    ⟦1|<span aria-hidden="true">pišem</span>⟧<span class="zvezda" aria-hidden="true">✶</span>
    <span aria-hidden="true">brišem</span><span class="zvezda" aria-hidden="true">✶</span>
    <span aria-hidden="true">pišem ponovo</span><span class="zvezda" aria-hidden="true">✶</span>
    <span aria-hidden="true">čuvam kao pesma_final_FINAL2.html</span><span class="zvezda" aria-hidden="true">✶</span>
    <span aria-hidden="true">zatvaram zagrade</span><span class="zvezda" aria-hidden="true">✶</span>
    <span aria-hidden="true">brišem suvišne razmake</span><span class="zvezda" aria-hidden="true">✶</span>
    <span aria-hidden="true">čekam da vidim gde će da pukne</span><span class="zvezda" aria-hidden="true">✶</span>
  </div>
</div>`,
    css: `.traka {
  ⟦2|overflow: hidden;⟧
  padding: 18px 0;
  border-top: 1px solid #000000;
  border-bottom: 1px solid #000000;
}

.traka-sadrzaj {
  ⟦3|display: flex;⟧
  ⟦4|width: max-content;⟧
  animation: traka 24s linear infinite;
}

.traka-sadrzaj span {
  font-family: "Epilogue", Arial, sans-serif;
  font-weight: 700;
  font-size: 2rem;
  ⟦5|white-space: nowrap;⟧
  ⟦6|padding-right: 0.5em;⟧
}

.traka-sadrzaj .zvezda {
  color: #e9690a;
}

.traka:hover .traka-sadrzaj {
  animation-play-state: paused;
}

@keyframes traka {
  from {
    transform: translateX(0);
  }
  to {
    ⟦7|transform: translateX(-50%);⟧
  }
}`
  },
  napomene: {
    1: "Odavde počinje druga, ista polovina. <code>aria-hidden=\"true\"</code> je skriva od čitača ekrana, ali je i dalje vidljiva.",
    2: "Prozor trake: sve što izađe iz njega se ne vidi. Bez ovoga bi dugačak red pravio horizontalni skrol na celoj stranici.",
    3: "Flexbox ređa sve spanove u jedan red, jedan do drugog.",
    4: "Red je širok tačno koliko sav tekst. Bez ovoga bi bio širok koliko prozor, pa bi -50% značilo pola prozora, a ne pola teksta, i spoj bi se video.",
    5: "Zabranjuje prelom unutar spana, npr. „pišem ponovo” ostaje u jednom komadu.",
    6: "Razmak posle svake reči, i posle poslednje zvezdice. Zato je razmak na spoju dve polovine isti kao svuda.",
    7: "Tačno pola širine. U tom trenutku druga polovina stoji tamo gde je na početku stajala prva, pa skok na početak ne može da se primeti."
  },
  pogodi: [
    {
      promena: "U <code>.traka</code> obriši <code>overflow: hidden;</code>.",
      gledaj: "ivice trake: desno tekst izlazi van nje (pomeri pregled u stranu).",
      brzina: 1,
      izmena: [["  overflow: hidden;\n", ""]],
      opcije: ["Ništa se ne promeni.", "Tekst izlazi iz trake preko cele stranice i vidi se kako trik radi.", "Traka prestane da se kreće."],
      tacno: 1,
      zasto: "<code>overflow: hidden</code> seče sve što izlazi levo i desno. Bez njega vidiš ceo dugački red sa obe polovine, a stranica dobija vodoravni skrol.",
      visina: 200
    },
    {
      promena: "U <code>@keyframes</code> promeni <code>translateX(-50%)</code> u <code>translateX(-100%)</code>.",
      gledaj: "desni kraj trake pred kraj kruga: desno nastane praznina, pa tekst skoči. Brzina je 4×, da ne čekaš.",
      brzina: 4,
      izmena: [["translateX(-50%)", "translateX(-100%)"]],
      opcije: ["Traka ide dvaput brže, i dalje bez skoka.", "Pred kraj kruga traka ostane prazna, pa tekst skoči nazad.", "Traka krene na drugu stranu."],
      tacno: 1,
      zasto: "Trik radi samo sa tačno pola: tada na mestu prve polovine stoji kopija koja izgleda isto. Sa −100% pobegne ceo tekst, ostane praznina, a na početku kruga se vidi skok.",
      visina: 200
    }
  ],
  predlozi: [
    {"t": "Promeni <code>24s</code> u <code>8s</code>.", "izmena": [["traka 24s", "traka 8s"]], "objasni": "Trajanje je vreme za pola trake. Sa 8s klizi tri puta brže."},
    {"t": "Promeni smer: neka <code>from</code> bude <code>-50%</code>, a <code>to</code> bude <code>0</code>.", "izmena": [["    transform: translateX(0);\n  }\n  to {\n    transform: translateX(-50%);", "    transform: translateX(-50%);\n  }\n  to {\n    transform: translateX(0);"]], "objasni": "Vrednosti u <code>from</code> i <code>to</code> zamene mesta, pa traka klizi udesno. (Isto radi i <code>animation-direction: reverse</code>.)"},
    {"t": "Obriši drugu polovinu teksta (sve sa aria-hidden) i gledaj kraj ciklusa.", "izmenaHtml": [["<div class=\"traka\">\n  <div class=\"traka-sadrzaj\">\n    <span>pišem</span><span class=\"zvezda\">✶</span>\n    <span>brišem</span><span class=\"zvezda\">✶</span>\n    <span>pišem ponovo</span><span class=\"zvezda\">✶</span>\n    <span>čuvam kao pesma_final_FINAL2.html</span><span class=\"zvezda\">✶</span>\n    <span>zatvaram zagrade</span><span class=\"zvezda\">✶</span>\n    <span>brišem suvišne razmake</span><span class=\"zvezda\">✶</span>\n    <span>čekam da vidim gde će da pukne</span><span class=\"zvezda\">✶</span>\n\n    <span aria-hidden=\"true\">pišem</span><span class=\"zvezda\" aria-hidden=\"true\">✶</span>\n    <span aria-hidden=\"true\">brišem</span><span class=\"zvezda\" aria-hidden=\"true\">✶</span>\n    <span aria-hidden=\"true\">pišem ponovo</span><span class=\"zvezda\" aria-hidden=\"true\">✶</span>\n    <span aria-hidden=\"true\">čuvam kao pesma_final_FINAL2.html</span><span class=\"zvezda\" aria-hidden=\"true\">✶</span>\n    <span aria-hidden=\"true\">zatvaram zagrade</span><span class=\"zvezda\" aria-hidden=\"true\">✶</span>\n    <span aria-hidden=\"true\">brišem suvišne razmake</span><span class=\"zvezda\" aria-hidden=\"true\">✶</span>\n    <span aria-hidden=\"true\">čekam da vidim gde će da pukne</span><span class=\"zvezda\" aria-hidden=\"true\">✶</span>\n  </div>\n</div>", "<div class=\"traka\">\n  <div class=\"traka-sadrzaj\">\n    <span>pišem</span><span class=\"zvezda\">✶</span>\n    <span>brišem</span><span class=\"zvezda\">✶</span>\n    <span>pišem ponovo</span><span class=\"zvezda\">✶</span>\n    <span>čuvam kao pesma_final_FINAL2.html</span><span class=\"zvezda\">✶</span>\n    <span>zatvaram zagrade</span><span class=\"zvezda\">✶</span>\n    <span>brišem suvišne razmake</span><span class=\"zvezda\">✶</span>\n    <span>čekam da vidim gde će da pukne</span><span class=\"zvezda\">✶</span>\n  </div>\n</div>"]], "objasni": "Briše se cela druga polovina, svi redovi sa <code>aria-hidden</code>. Sačekaj kraj ciklusa: traka ostane prazna, pa tekst skoči. Kopija je ono što krije spoj."},
    {"t": "Obriši poslednja tri spana iz obe polovine: na širokom ekranu pred kraj ciklusa desno ostane prazno. Zašto?", "izmenaHtml": [["<div class=\"traka\">\n  <div class=\"traka-sadrzaj\">\n    <span>pišem</span><span class=\"zvezda\">✶</span>\n    <span>brišem</span><span class=\"zvezda\">✶</span>\n    <span>pišem ponovo</span><span class=\"zvezda\">✶</span>\n    <span>čuvam kao pesma_final_FINAL2.html</span><span class=\"zvezda\">✶</span>\n    <span>zatvaram zagrade</span><span class=\"zvezda\">✶</span>\n    <span>brišem suvišne razmake</span><span class=\"zvezda\">✶</span>\n    <span>čekam da vidim gde će da pukne</span><span class=\"zvezda\">✶</span>\n\n    <span aria-hidden=\"true\">pišem</span><span class=\"zvezda\" aria-hidden=\"true\">✶</span>\n    <span aria-hidden=\"true\">brišem</span><span class=\"zvezda\" aria-hidden=\"true\">✶</span>\n    <span aria-hidden=\"true\">pišem ponovo</span><span class=\"zvezda\" aria-hidden=\"true\">✶</span>\n    <span aria-hidden=\"true\">čuvam kao pesma_final_FINAL2.html</span><span class=\"zvezda\" aria-hidden=\"true\">✶</span>\n    <span aria-hidden=\"true\">zatvaram zagrade</span><span class=\"zvezda\" aria-hidden=\"true\">✶</span>\n    <span aria-hidden=\"true\">brišem suvišne razmake</span><span class=\"zvezda\" aria-hidden=\"true\">✶</span>\n    <span aria-hidden=\"true\">čekam da vidim gde će da pukne</span><span class=\"zvezda\" aria-hidden=\"true\">✶</span>\n  </div>\n</div>", "<div class=\"traka\">\n  <div class=\"traka-sadrzaj\">\n    <span>pišem</span><span class=\"zvezda\">✶</span>\n    <span>brišem</span><span class=\"zvezda\">✶</span>\n    <span>pišem ponovo</span><span class=\"zvezda\">✶</span>\n    <span>čuvam kao pesma_final_FINAL2.html</span><span class=\"zvezda\">✶</span>\n\n    <span aria-hidden=\"true\">pišem</span><span class=\"zvezda\" aria-hidden=\"true\">✶</span>\n    <span aria-hidden=\"true\">brišem</span><span class=\"zvezda\" aria-hidden=\"true\">✶</span>\n    <span aria-hidden=\"true\">pišem ponovo</span><span class=\"zvezda\" aria-hidden=\"true\">✶</span>\n    <span aria-hidden=\"true\">čuvam kao pesma_final_FINAL2.html</span><span class=\"zvezda\" aria-hidden=\"true\">✶</span>\n  </div>\n</div>"]], "objasni": "Iz obe polovine se brišu ista tri spana. Polovina je sada kraća od širokog pregleda, pa pred kraj ciklusa desno ostane prazno. Zato pola trake mora da bude šire od ekrana."}
  ],
  vezbe: [
    {
      tip: "greska",
      naslov: "Traka ostane prazna pa skoči",
      simptom: "Pri kraju svakog ciklusa traka je skoro prazna, a onda tekst naglo iskoči nazad.",
      html: `<div class="traka"><div class="traka-sadrzaj"><span>pišem ✶</span><span>brišem ✶</span><span>pišem ponovo ✶</span><span aria-hidden="true">pišem ✶</span><span aria-hidden="true">brišem ✶</span><span aria-hidden="true">pišem ponovo ✶</span></div></div>`,
      css: `.traka {
  overflow: hidden;
  border-block: 1px solid #000;
  padding: 12px 0;
  max-width: 420px;
}

.traka-sadrzaj {
  display: flex;
  width: max-content;
  animation: traka 4s linear infinite;
}

.traka-sadrzaj span {
  font-size: 2rem;
  font-weight: 700;
  white-space: nowrap;
  padding-right: 0.5em;
}

@keyframes traka {
  to {
    transform: translateX(-100%);
  }
}`,
      linija: 23,
      popravi: [["translateX(-100%)", "translateX(-50%)"]],
      nagovestaj: "Ovaj red je u redu. Za koliko treba pomeriti red da bi na ekranu bila druga, ista polovina?",
      zasto: "Sa <code>-100%</code> ceo red izađe iz prozora pre nego što se animacija vrati. Tekst je napisan dvaput, pa treba pomeriti samo za polovinu: <code>-50%</code>.",
      provera: t => { const s = t.u(".traka-sadrzaj", 0.999); if (!s) return "Traka se ne animira."; const m = new t.w.DOMMatrix(s.transform === "none" ? "" : s.transform); const w = t.el(".traka-sadrzaj").offsetWidth; const pct = Math.round(-m.m41 / w * 100); return Math.abs(pct - 50) <= 1 ? true : `Na kraju ciklusa traka je pomerena za ${pct}% svoje širine. Treba tačno 50%.`; },
      uspeh: "Tačno, spoj se više ne vidi."
    },
    {
      tip: "greska",
      naslov: "Traka beži iz okvira",
      simptom: "Tekst trake viri izvan svojih linija i pravi horizontalni skrol.",
      html: `<div class="traka"><div class="traka-sadrzaj"><span>pišem ✶</span><span>brišem ✶</span><span>pišem ponovo ✶</span><span aria-hidden="true">pišem ✶</span><span aria-hidden="true">brišem ✶</span><span aria-hidden="true">pišem ponovo ✶</span></div></div>`,
      css: `.traka {
  overflow: visible;
  border-block: 1px solid #000;
  padding: 12px 0;
  max-width: 420px;
}

.traka-sadrzaj {
  display: flex;
  width: max-content;
  animation: traka 8s linear infinite;
}

.traka-sadrzaj span {
  font-size: 2rem;
  font-weight: 700;
  white-space: nowrap;
  padding-right: 0.5em;
}

@keyframes traka {
  to {
    transform: translateX(-50%);
  }
}`,
      linija: 2,
      popravi: [["overflow: visible;", "overflow: hidden;"]],
      nagovestaj: "Ovaj red ne odlučuje šta se vidi izvan okvira trake.",
      zasto: "<code>overflow: visible</code> (podrazumevano) pušta sadržaj da izađe iz okvira. Traci treba <code>overflow: hidden</code>, da bude prozor.",
      provera: t => /hidden|clip/.test(t.cs(".traka").overflowX) ? true : "Okvir .traka i dalje pušta sadržaj da izađe.",
      uspeh: "Tako je, traka je opet prozor."
    },
    {
      tip: "kviz",
      pitanje: "Zašto je tekst u traci napisan dva puta?",
      opcije: [
        { t: "Da bi traka bila duža i animacija trajala duže.", zasto: "Dužina nije cilj. Trajanje se podešava u <code>animation</code>." },
        { t: "Da bi u trenutku povratka na početak na ekranu bila ista slika, pa se skok ne vidi.", tacno: true, zasto: "Tačno. Posle pomeranja za -50% druga polovina stoji gde je stajala prva." },
        { t: "Zbog čitača ekrana.", zasto: "Naprotiv, drugu polovinu krijemo od čitača ekrana sa <code>aria-hidden</code>." }
      ]
    },
    {
      tip: "dopuni",
      zadatak: "Reči „pišem ponovo” se lome u dva reda. Neka svaki span ostane u jednom redu.",
      html: `<div class="kutija"><span>pišem ponovo</span> <span>brišem ponovo</span></div>`,
      css: `.kutija { width: 120px; font-size: 1.6rem; font-weight: 700; border: 1px dashed #aaa; }

.kutija span {
  display: inline-block;
  white-space: ___;
}`,
      odgovori: ["nowrap"],
      zasto: "<code>white-space: nowrap</code> zabranjuje prelom reda unutar elementa. U traci je to neophodno, inače bi se tekst lomio umesto da ide u jednom dugačkom redu."
    }
  ]
},

/* ---------------------------------------------------------
   5. PODVLAKA
   --------------------------------------------------------- */
{
  id: "podvlaka",
  naslov: "Linija koja prolazi kroz slova",
  kratko: "Podvlaka",
  mini: '<span class="m-pod">mina@example.com</span>',
  opis: "text-underline-offset, i razlika između animacije i tranzicije.",
  uvod: "Linkovi u odeljku „Javi se” imaju narandžastu podvlaku koja se penje kroz slova i vraća se. Pređi mišem preko linka da se slova razmaknu.",
  objasnjenje: `
    <div class="podsetnik"><strong>Podsetnik: span</strong><p>U svakom redu kontakta reč „Pošta” ili „Instagram” je u <code>&lt;span&gt;</code>, da bi CSS mogao da joj da manja, siva slova, drugačija od linka pored nje. Animira se link (<code>&lt;a&gt;</code>), a span je samo oznaka ispred njega.</p></div>
    <p>Podvlaka (<code>text-decoration</code>) ima nekoliko svojstava koja možemo da podesimo: debljinu, boju, i <strong>udaljenost od teksta</strong>, <code>text-underline-offset</code>. Kad je udaljenost negativna, linija ide gore, kroz sama slova. Animacijom te vrednosti linija putuje.</p>
    <p>Na istom elementu imamo i animaciju i tranziciju:</p>
    <ul>
      <li><code>animation</code> stalno pomera liniju, bez ikakve akcije korisnika;</li>
      <li><code>transition</code> čeka promenu (<code>:hover</code>) i tek tada glatko razmakne slova.</li>
    </ul>
    <div class="zapamti"><strong>Zapamti</strong><p>Pregledači po pravilu prekidaju podvlaku oko delova slova (npr. ispod „g” i „p”). <code>text-decoration-skip-ink: none</code> to isključuje, pa je linija puna i kad prolazi kroz slova.</p></div>
  `,
  primer: {
    html: `<ul class="kontakt-lista">
  <li><span>Pošta</span> <a href="#">mina@example.com</a></li>
  <li><span>Instagram</span> <a href="#">@mina.u.pokretu</a></li>
</ul>`,
    css: `.kontakt-lista {
  list-style: none;
  padding: 0;
  margin: 0;
  font-size: 1.3rem;
}

.kontakt-lista li {
  ⟦1|display: grid;⟧
  grid-template-columns: 130px 1fr;
  gap: 24px;
  padding: 14px 0;
  border-top: 1px solid #dddddd;
}

.kontakt-lista span {
  font-size: 15px;
  color: #6e6e6e;
  padding-top: 6px;
}

.kontakt-lista a {
  color: #000000;
  text-decoration: underline;
  ⟦2|text-decoration-thickness: 2px;⟧
  text-decoration-color: #e9690a;
  ⟦3|text-decoration-skip-ink: none;⟧
  animation: podvlaka 3s ease-in-out infinite;
  ⟦4|transition: letter-spacing 0.3s;⟧
}

⟦5|.kontakt-lista li:nth-child(2) a⟧ {
  animation-delay: 0.6s;
}

.kontakt-lista a:hover {
  letter-spacing: 0.08em;
}

@keyframes podvlaka {
  0%, 100% {
    text-underline-offset: 0.15em;
  }
  40% {
    ⟦6|text-underline-offset: -0.35em;⟧
  }
}`
  },
  napomene: {
    1: "Svaki red liste je mali grid: naziv levo (130px), podatak desno (ostatak).",
    2: "Debljina linije. Podrazumevana je tanka i zavisi od fonta.",
    3: "Linija se ne prekida oko slova. Bez ovoga bi, dok prolazi kroz tekst, bila isprekidana.",
    4: "Tranzicija se ne pokreće sama. Čeka da se <code>letter-spacing</code> promeni (na <code>:hover</code>) i tada ga menja glatko, za 0.3s.",
    5: "<code>:nth-child(2)</code> bira drugi <code>li</code> u listi. Njegov link kasni 0.6s, pa se dve linije ne kreću zajedno.",
    6: "Negativna udaljenost: linija ide 0.35em iznad osnovne linije teksta, kroz sredinu slova. Ritam <code>ease-in-out</code> na 3s daje mirno „plutanje”."
  },
  pogodi: [
    {
      promena: "U kadru <code>40%</code> promeni <code>-0.35em</code> u <code>-1em</code>.",
      gledaj: "najvišu tačku linije: levo prolazi kroz slova, desno ide iznad njih.",
      brzina: 1,
      izmena: [["text-underline-offset: -0.35em;", "text-underline-offset: -1em;"]],
      opcije: ["Linija se penje iznad slova.", "Linija ostaje ispod slova.", "Linija nestaje."],
      tacno: 0,
      zasto: "Što je broj negativniji, linija je viša. Na −1em prolazi skroz kroz slova i izađe iznad njih.",
      visina: 200
    },
    {
      promena: "Obriši <code>text-decoration-skip-ink: none;</code>.",
      gledaj: "liniju dok prolazi kroz slova g, j, p i @: desno se prekida oko njih. Najbolje se vidi na 0.25×.",
      brzina: 0.25,
      izmena: [["  text-decoration-skip-ink: none;\n", ""]],
      opcije: ["Linija postane deblja.", "Kad prolazi kroz slova, linija se kida oko njih.", "Ništa se ne promeni."],
      tacno: 1,
      zasto: "Pregledač inače prekida podvlaku oko slova koja silaze ispod reda (g, j, p, @). Kad linija ide kroz slova, prekida se na mnogo mesta. Gledaj usporeno, na 0.25×.",
      visina: 200
    },
    {
      promena: "U drugom redu promeni <code>animation-delay: 0.6s</code> u <code>0s</code>.",
      gledaj: "dve linije: levo se kreću jedna za drugom, desno zajedno.",
      brzina: 1,
      izmena: [["animation-delay: 0.6s;", "animation-delay: 0s;"]],
      opcije: ["Obe linije se kreću istovremeno.", "Drugi red prestane da se kreće.", "Drugi red kreće 6 sekundi kasnije."],
      tacno: 0,
      zasto: "Kašnjenje od 0.6s razmiče dve linije, pa pokret putuje niz listu. Bez njega se obe linije kreću kao jedna.",
      visina: 200
    }
  ],
  predlozi: [
    {"t": "Probaj <code>-0.6em</code> u koraku 40%: linija ide skroz gore.", "izmena": [["text-underline-offset: -0.35em;", "text-underline-offset: -0.6em;"]], "objasni": "Što je broj negativniji, linija je viša. Na −0.6em prolazi kroz gornji deo slova."},
    {"t": "Promeni <code>text-decoration-thickness</code> u <code>0.5em</code>: podvlaka postaje traka.", "izmena": [["text-decoration-thickness: 2px;", "text-decoration-thickness: 0.5em;"]], "objasni": "Debljina u <code>em</code> raste sa slovima. Na 0.5em podvlaka je široka traka koja prolazi kroz reč."},
    {"t": "Dodaj treći <code>li</code> i daj mu <code>animation-delay: 1.2s</code>.", "izmenaHtml": [["  <li><span>Instagram</span> <a href=\"#\">@mina.u.pokretu</a></li>", "  <li><span>Instagram</span> <a href=\"#\">@mina.u.pokretu</a></li>\n  <li><span>Sajt</span> <a href=\"#\">mina.rs</a></li>"]], "izmena": [[".kontakt-lista a:hover {", ".kontakt-lista li:nth-child(3) a {\n  animation-delay: 1.2s;\n}\n\n.kontakt-lista a:hover {"]], "objasni": "Dve izmene: novi <code>li</code> u HTML-u i novo pravilo u CSS-u. <code>:nth-child(3)</code> bira treći red liste, a 1.2s je dvaput više od drugog reda, pa pokret putuje niz listu."}
  ],
  vezbe: [
    {
      tip: "greska",
      naslov: "Linija se ne pomera",
      simptom: "Podvlaka je narandžasta, ali stoji u mestu.",
      html: `<p><a href="#" class="link">mina@example.com</a></p>`,
      css: `.link {
  font-size: 2rem;
  color: #000;
  text-decoration: underline;
  text-decoration-thickness: 2px;
  text-decoration-color: #e9690a;
  text-decoration-skip-ink: none;
  animation: podvlaka 3s ease-in-out infinite;
}

@keyframes podvlaka {
  0%, 100% {
    text-decoration-offset: 0.15em;
  }
  40% {
    text-decoration-offset: -0.35em;
  }
}`,
      linija: [13, 16],
      popravi: [["text-decoration-offset", "text-underline-offset"]],
      nagovestaj: "Ovaj red je u redu. Proveri ime svojstva koje se animira.",
      zasto: "Svojstvo <code>text-decoration-offset</code> ne postoji. Pravo ime je <code>text-underline-offset</code>. Pregledač preskače nepoznata svojstva bez upozorenja, pa animacija nema šta da menja. Ista greška je u dva reda (13. i 16.), popravi oba.",
      provera: t => { const s = t.u(".link", 0.4); return s && parseFloat(s.textUnderlineOffset) < 0 ? true : "Linija se i dalje ne penje kroz slova: na 40% ciklusa udaljenost podvlake nije negativna."; },
      uspeh: "Tačno, sad linija putuje."
    },
    {
      tip: "greska",
      naslov: "Isprekidana linija",
      simptom: "Dok prolazi kroz slova, linija je puna rupa.",
      html: `<p><a href="#" class="link">pogledaj gde je</a></p>`,
      css: `.link {
  font-size: 2.4rem;
  color: #000;
  text-decoration: underline;
  text-decoration-thickness: 3px;
  text-decoration-color: #e9690a;
  text-decoration-skip-ink: auto;
  animation: podvlaka 3s ease-in-out infinite;
}

@keyframes podvlaka {
  0%, 100% {
    text-underline-offset: 0.15em;
  }
  40% {
    text-underline-offset: -0.35em;
  }
}`,
      linija: 7,
      popravi: [["skip-ink: auto;", "skip-ink: none;"]],
      nagovestaj: "Ovaj red ne utiče na prekide u liniji.",
      zasto: "<code>skip-ink: auto</code> kaže pregledaču da prekida liniju oko slova. Za punu liniju kroz slova treba <code>none</code>.",
      provera: t => t.cs(".link").textDecorationSkipInk === "none" ? true : "Linija se i dalje prekida oko slova.",
      uspeh: "Tako je, linija je puna."
    },
    {
      tip: "kviz",
      pitanje: "Šta je tačno za <code>transition</code> u ovoj lekciji?",
      opcije: [
        { t: "Pokreće se sama čim se stranica učita.", zasto: "To radi <code>animation</code>. Tranzicija čeka promenu." },
        { t: "Glatko menja letter-spacing tek kad se pređe mišem preko linka.", tacno: true, zasto: "Tačno. Tranzicija animira promenu vrednosti između dva stanja." },
        { t: "Može da ima korake 0%, 40% i 100%.", zasto: "Koraci postoje samo u <code>@keyframes</code>. Tranzicija uvek ide samo od A do B." }
      ]
    },
    {
      tip: "dopuni",
      zadatak: "Izaberi DRUGI red liste i daj njegovom linku kašnjenje.",
      html: `<ul class="lista"><li><a href="#">prvi</a></li><li><a href="#">drugi</a></li><li><a href="#">treći</a></li></ul>`,
      css: `.lista { list-style: none; padding: 0; margin: 0; font-size: 1.8rem; }
.lista a { color: #000; text-decoration: underline 2px #e9690a; text-decoration-skip-ink: none; animation: podvlaka 3s ease-in-out infinite; }

.lista li:___(2) a {
  animation-delay: 0.6s;
}

@keyframes podvlaka {
  0%, 100% { text-underline-offset: 0.15em; }
  40% { text-underline-offset: -0.35em; }
}`,
      odgovori: ["nth-child"],
      zasto: "<code>:nth-child(2)</code> bira element koji je drugo dete svog roditelja. Postoji i <code>:nth-child(odd)</code> (neparni), <code>:last-child</code> i slično."
    }
  ]
},

/* ---------------------------------------------------------
   6. KUCANJE
   --------------------------------------------------------- */
{
  id: "kucanje",
  naslov: "Kucanje: slovo po slovo",
  kratko: "Kucanje",
  mini: '<span class="m-kuc">red po red</span>',
  opis: "steps() i jedinica ch: tekst se otkucava znak po znak.",
  uvod: "Poslednji red pesme „Kursor” sam sebe kuca i briše, uz kursor koji treperi. Ovde upoznaješ ritam steps() i jedinicu ch.",
  objasnjenje: `
    <p>Tekst se zapravo ne kuca. Ceo red je tu sve vreme, ali je element na početku širok 0, a <code>overflow: hidden</code> krije sve što ne stane. Kad širina raste, otkriva se sve više teksta.</p>
    <p>Da bi širina rasla <strong>skokovito</strong>, znak po znak, koristimo ritam <code>steps(16)</code>: umesto glatkog prelaza, animacija ima 16 jednakih skokova. Red „gde će da pukne.” ima tačno 16 znakova (i razmaci i tačka se broje).</p>
    <p>Jedinica <code>ch</code> je širina jednog znaka. Kod fontova pisaće mašine (monospace), kao što je Courier Prime, svi znakovi su iste širine, pa je <code>16ch</code> tačno širina celog reda, a svaki korak otkrije tačno jedno slovo.</p>
    <div class="zapamti"><strong>Dve animacije odjednom</strong><p>U jednom <code>animation</code> možeš da navedeš više animacija, odvojenih zarezom. Ovde jedna kuca tekst, a druga, nezavisno, trepće kursorom.</p></div>
  `,
  primer: {
    html: `<p class="kucanje">gde će da pukne.</p>`,
    css: `.kucanje {
  ⟦1|font-family: "Courier Prime", "Courier New", monospace;⟧
  font-size: 1.6rem;
  margin: 0;
  ⟦2|width: 16ch;⟧
  ⟦3|box-sizing: content-box;⟧
  ⟦4|white-space: nowrap;⟧
  ⟦5|overflow: hidden;⟧
  ⟦6|border-right: 0.12em solid #e9690a;⟧
  ⟦7|animation:
    kucanje 4s steps(16) infinite alternate,
    kursor 0.7s step-end infinite;⟧
}

@keyframes kucanje {
  0% {
    width: 0;
  }
  ⟦8|70%, 100%⟧ {
    width: 16ch;
  }
}

@keyframes kursor {
  ⟦9|50%⟧ {
    border-color: transparent;
  }
}`
  },
  napomene: {
    1: "Font pisaće mašine: svi znakovi su iste širine. Bez toga <code>ch</code> ne bi odgovarao svakom slovu i koraci bi sekli slova na pola.",
    2: "<code>ch</code> = širina znaka „0” u tom fontu. 16 znakova = <code>16ch</code>.",
    3: "Širina ne uključuje okvir (border). Inače bi kursor „pojeo” deo poslednjeg slova. (Mnogi sajtovi svuda postavljaju border-box, pa ovde vraćamo podrazumevano.)",
    4: "Tekst ne sme da pređe u novi red dok je element uzan, inače bi se slova ređala jedno ispod drugog.",
    5: "Ono što još nije „otkucano” je tu, samo se ne vidi.",
    6: "Desna ivica elementa je kursor. Pošto se širina menja, ivica uvek stoji tik iza poslednjeg vidljivog slova.",
    7: "Dve animacije: <code>kucanje</code> u 16 koraka, napred pa nazad (<code>alternate</code> = kuca, pa briše), i <code>kursor</code> sa ritmom <code>step-end</code>: boja se menja naglo, bez bleđenja, pa kursor treperi kao pravi.",
    8: "Kucanje se završi već na 70% ciklusa, a red zatim stoji ceo do kraja. Sa <code>alternate</code> ta pauza postoji i pre brisanja.",
    9: "Na pola ciklusa kursor postane providan. Nema <code>from</code> i <code>to</code>, pa se oni uzimaju iz elementa (narandžasta ivica)."
  },
  pogodi: [
    {
      promena: "Promeni <code>steps(16)</code> u <code>linear</code>.",
      gledaj: "desnu ivicu reda dok se otkriva: levo se pojavljuje ceo znak, desno se slova seku na pola.",
      brzina: 1,
      izmena: [["steps(16)", "linear"]],
      opcije: ["Red se otkriva glatko, kao zavesa, i slova se seku na pola.", "Kucanje postane brže.", "Ništa se ne promeni."],
      tacno: 0,
      zasto: "<code>steps(16)</code> pravi 16 skokova, po jedan znak. Bez koraka širina raste glatko, pa to više ne liči na kucanje.",
      visina: 160
    },
    {
      promena: "Promeni <code>16ch</code> u <code>8ch</code>, na oba mesta.",
      gledaj: "gde kucanje stane: desno na pola reda.",
      brzina: 1,
      izmena: [["16ch", "8ch"]],
      opcije: ["Slova postanu upola manja.", "Kucanje stane na pola reda.", "Kucanje traje upola kraće, ali otkuca ceo red."],
      tacno: 1,
      zasto: "Širina od 8ch je mesto za 8 znakova, pa se vidi samo „gde će d”. Broj u <code>steps()</code> i broj u <code>ch</code> uvek moraju da odgovaraju broju znakova.",
      visina: 160
    },
    {
      promena: "Obriši <code>box-sizing: content-box;</code>.",
      gledaj: "poslednji znak, tačku, kad je red ceo: desno je kursor prekriva.",
      brzina: 1,
      izmena: [["  box-sizing: content-box;\n", ""]],
      opcije: ["Kursor nestane.", "Poslednji znak se ne vidi, jer kursor zauzme njegovo mesto.", "Ništa se ne promeni."],
      tacno: 1,
      zasto: "Ovde (kao i u stil.css) svi elementi imaju <code>border-box</code>, pa se ivica (kursor) računa u 16ch i pojede kraj reda. <code>content-box</code> ostavlja punih 16ch za tekst.",
      visina: 160
    }
  ],
  predlozi: [
    {"t": "Promeni <code>steps(16)</code> u <code>steps(4)</code>. Šta se dešava sa slovima?", "izmena": [["steps(16)", "steps(4)"]], "objasni": "Sa 4 koraka svaki skok otkrije 4 znaka odjednom, pa to više ne liči na kucanje slovo po slovo."},
    {"t": "Obriši <code>alternate</code>: tekst se kuca, pa nestane odjednom.", "izmena": [["infinite alternate,", "infinite,"]], "objasni": "Bez <code>alternate</code> animacija ide samo napred: posle kucanja red nestane u jednom kadru i kreće ispočetka."},
    {"t": "Napiši svoj red teksta, prebroj znakove i promeni oba <code>16</code>.", "izmenaHtml": [["gde će da pukne.", "red po red."]], "izmena": [["16ch", "11ch"], ["steps(16)", "steps(11)"]], "objasni": "„red po red.” ima 11 znakova: slova, dva razmaka i tačka. Menjaju se tri mesta: <code>width</code>, <code>steps()</code> i širina u <code>@keyframes</code>."}
  ],
  vezbe: [
    {
      tip: "greska",
      naslov: "Slova se seku na pola",
      simptom: "Tekst se otkriva u skokovima, ali se slova povremeno vide samo do pola.",
      html: `<p class="kucanje">gde će da pukne.</p>`,
      css: `.kucanje {
  font-family: "Courier Prime", monospace;
  font-size: 1.6rem;
  margin: 0;
  width: 16ch;
  box-sizing: content-box;
  white-space: nowrap;
  overflow: hidden;
  border-right: 0.12em solid #e9690a;
  animation: kucanje 4s steps(10) infinite alternate;
}

@keyframes kucanje {
  0% {
    width: 0;
  }
  70%, 100% {
    width: 16ch;
  }
}`,
      linija: 10,
      popravi: [["steps(10)", "steps(16)"]],
      nagovestaj: "Ovaj red je u redu. Koliko znakova ima tekst, a koliko koraka animacija?",
      zasto: "Tekst ima 16 znakova, a <code>steps(10)</code> deli put na 10 koraka, pa svaki korak otkrije 1.6 slova. Broj koraka mora da bude jednak broju znakova: <code>steps(16)</code>.",
      provera: t => { const m = t.cs(".kucanje").animationTimingFunction.match(/steps\((\d+)/); const n = t.el(".kucanje").textContent.length; return m && +m[1] === n ? true : `Tekst ima ${n} znakova, a animacija ima ${m ? m[1] : "glatke, ne skokovite"} korake.`; },
      uspeh: "Tačno, sad je svaki korak jedno slovo."
    },
    {
      tip: "greska",
      naslov: "Slova padaju u nove redove",
      simptom: "Dok se tekst otkriva, slova se ređaju jedno ispod drugog umesto u jednom redu.",
      html: `<p class="kucanje">gde će da pukne.</p>`,
      css: `.kucanje {
  font-family: "Courier Prime", monospace;
  font-size: 1.6rem;
  margin: 0;
  width: 16ch;
  box-sizing: content-box;
  white-space: normal;
  overflow: hidden;
  border-right: 0.12em solid #e9690a;
  animation: kucanje 4s steps(16) infinite alternate;
}

@keyframes kucanje {
  0% {
    width: 0;
  }
  70%, 100% {
    width: 16ch;
  }
}`,
      linija: 7,
      popravi: [["white-space: normal;", "white-space: nowrap;"]],
      nagovestaj: "Ovaj red nije razlog. Koje svojstvo odlučuje da li tekst sme da pređe u novi red?",
      zasto: "Sa <code>white-space: normal</code> tekst se prelama čim nema mesta, a element je na početku vrlo uzan. <code>nowrap</code> drži sve u jednom redu.",
      provera: t => /^(nowrap|pre)$/.test(t.cs(".kucanje").whiteSpace) || t.cs(".kucanje").textWrapMode === "nowrap" ? true : "Tekst i dalje sme da se prelama u nove redove.",
      uspeh: "Tako je, nowrap drži tekst u jednom redu."
    },
    {
      tip: "dopuni",
      zadatak: "Novi tekst „zdravo, svete!” ima 14 znakova. Dopuni širinu na kraju kucanja.",
      html: `<p class="kucanje">zdravo, svete!</p>`,
      css: `.kucanje {
  font-family: "Courier Prime", monospace;
  font-size: 1.8rem;
  margin: 0;
  box-sizing: content-box;
  white-space: nowrap;
  overflow: hidden;
  border-right: 0.12em solid #e9690a;
  animation: kucanje 3s steps(14) infinite alternate;
}

@keyframes kucanje {
  0% { width: 0; }
  70%, 100% { width: ___; }
}`,
      odgovori: ["14ch"],
      zasto: "14 znakova (zarez, razmak i uzvičnik se broje) = <code>14ch</code>. Probaj i <code>12ch</code>: poslednja dva znaka se nikad ne vide."
    },
    {
      tip: "kviz",
      pitanje: "Zašto kursor koristi <code>step-end</code>, a ne <code>linear</code>?",
      opcije: [
        { t: "Da bi se kursor naglo palio i gasio, umesto da polako bledi.", tacno: true, zasto: "Tačno. Sa <code>linear</code> bi kursor glatko bledeo i ponovo se pojavljivao, što ne liči na pravi kursor." },
        { t: "Zato što linear ne radi sa border-color.", zasto: "Radi, boja okvira može glatko da se animira. Samo ne izgleda kao kursor." },
        { t: "Da bi kursor treperio sporije.", zasto: "Brzinu treperenja određuje trajanje (0.7s), ne ritam." }
      ]
    }
  ]
},

/* ---------------------------------------------------------
   7. TEKST U KRUGU
   --------------------------------------------------------- */
{
  id: "tekst-u-krugu",
  naslov: "Tekst u krugu koji se okreće",
  kratko: "Tekst u krugu",
  mini: '<span class="m-krug">✶</span>',
  opis: "SVG ispisuje tekst po krugu, CSS ga okreće.",
  uvod: "Poslednja i najteža lekcija: ovde se CSS animaciji pridružuje SVG. Oko portreta kruži natpis „pesnikinja ✶ digitalna umetnica ✶ programerka”. Ovde se dva jezika dele posao: SVG crta tekst po krugu, a CSS ceo krug okreće.",
  objasnjenje: `
    <div class="podsetnik"><strong>Podsetnik: span</strong><p>Zvezdica u sredini kruga je jedan <code>&lt;span class="centar"&gt;</code>. Ona se ne okreće, nego je CSS samo postavi tačno u centar. Tekst u krugu nije u spanovima, nego u SVG oznaci <code>&lt;textPath&gt;</code>, jer običan HTML tekst ne može da prati krivu liniju.</p></div>
    <p>Sam CSS ne ume da postavi tekst po krivoj liniji, ali SVG ume. U SVG-u nacrtamo nevidljivu putanju (<code>&lt;path&gt;</code>) u obliku kruga i kažemo tekstu da ide po njoj (<code>&lt;textPath&gt;</code>).</p>
    <p>Onda CSS-om okrećemo <strong>ceo SVG</strong>, kao ploču na gramofonu. Koristimo ritam <code>linear</code>: brzina je ista sve vreme, pa se spoj između dva kruga ne primećuje.</p>
    <div class="zapamti"><strong>Zapamti</strong><p>U SVG-u boju teksta zadajemo sa <code>fill</code>, ne sa <code>color</code>.</p></div>
    <p>Kad pređeš mišem preko kruga, on stane: <code>animation-play-state: paused</code> zamrzava animaciju tačno tamo gde jeste, a kad skloniš miš, nastavlja odatle.</p>
  `,
  primer: {
    html: `<div class="scena">
  <svg class="prsten" ⟦1|viewBox="0 0 200 200"⟧ aria-hidden="true">
    <defs>
      <path id="krug" ⟦2|d="M 100,100 m -78,0 a 78,78 0 1,1 156,0 a 78,78 0 1,1 -156,0"⟧/>
    </defs>
    <text>
      ⟦3|<textPath href="#krug" textLength="489">⟧pesnikinja&#160;✶&#160;digitalna umetnica&#160;✶&#160;programerka&#160;✶&#160;</textPath>
    </text>
  </svg>
  <span class="centar">✶</span>
</div>`,
    css: `.scena {
  ⟦4|position: relative;⟧
  width: 220px;
  height: 220px;
  margin: auto;
}

.prsten {
  width: 220px;
  ⟦5|animation: okret 24s linear infinite;⟧
}

.prsten text {
  font-family: "Inter", Arial, sans-serif;
  font-size: 13.5px;
  font-weight: 500;
  text-transform: uppercase;
  ⟦6|fill: #000000;⟧
}

.centar {
  position: absolute;
  inset: 0;
  display: grid;
  place-items: center;
  font-size: 2.5rem;
  color: #e9690a;
}

⟦7|.scena:hover .prsten⟧ {
  animation-play-state: paused;
}

@keyframes okret {
  ⟦8|to⟧ {
    transform: rotate(360deg);
  }
}`
  },
  napomene: {
    1: "<code>viewBox</code> je unutrašnji „koordinatni papir” SVG-a: 200 × 200 jedinica. Koliko god SVG bio velik na ekranu, crtež se razvuče srazmerno.",
    2: "Putanja kruga poluprečnika 78 sa centrom u (100, 100): kreni u centar, pomeri se 78 ulevo, pa nacrtaj dva polukruga (<code>a</code> = luk). Putanja se ne vidi, služi samo kao šina za tekst.",
    3: "<code>textPath</code> postavlja tekst po putanji <code>#krug</code>. <code>textLength=\"489\"</code> rasteže tekst tačno na obim kruga (2 × π × 78 ≈ 490), pa se kraj lepo spoji sa početkom. <code>&amp;#160;</code> je razmak koji SVG ne briše.",
    4: "Roditelj sa <code>position: relative</code> postaje oslonac za element <code>.centar</code> koji ima <code>position: absolute</code>.",
    5: "Jedan krug traje 24 sekunde, ritam je <code>linear</code> (bez ubrzavanja i usporavanja), ponavlja se zauvek.",
    6: "U SVG-u je boja teksta <code>fill</code> (ispuna). Svojstvo <code>color</code> ovde ne bi promenilo ništa.",
    7: "Pseudo-klasa <code>:hover</code> na roditelju, a menjamo dete. Tako krug stane čim je miš bilo gde na sceni.",
    8: "Nema <code>from</code>: animacija kreće od trenutnog stanja elementa, a to je rotacija 0. Dovoljno je reći gde da stigne: pun krug, 360 stepeni."
  },
  pogodi: [
    {
      promena: "Promeni trajanje <code>24s</code> u <code>4s</code>.",
      gledaj: "brzinu prstena: desno se okrene ceo krug za 4 sekunde.",
      brzina: 1,
      izmena: [["okret 24s", "okret 4s"]],
      opcije: ["Prsten se vrti brzo i tekst se teško čita.", "Prsten se vrti sporije.", "Prsten se okrene samo jednom."],
      tacno: 0,
      zasto: "Ceo krug sada traje 4 sekunde. Spor pokret se primeti, a ne smeta čitanju. Brz pokret privlači pažnju i tera oko da ga prati.",
      visina: 300
    },
    {
      promena: "Promeni ritam <code>linear</code> u <code>ease-in-out</code>.",
      gledaj: "brzinu prstena: levo je uvek ista, desno ubrzava i usporava, skoro stane. Brzina je 4×, da vidiš više krugova.",
      brzina: 4,
      izmena: [["okret 24s linear", "okret 24s ease-in-out"]],
      opcije: ["Ništa se ne vidi, krug je krug.", "Svaki krug polako krene i zakoči, pa se vidi gde krug počinje.", "Prsten se okreće u skokovima."],
      tacno: 1,
      zasto: "Za pokret koji se vrti bez kraja bolji je <code>linear</code>: kraj jednog kruga je početak sledećeg, pa se spoj ne vidi. Sa <code>ease-in-out</code> prsten svaki put stane. Ubrzaj na 0.5× pa pogledaj pažljivo, ili privremeno stavi 4s.",
      visina: 300
    },
    {
      promena: "U HTML-u promeni <code>textLength=\"489\"</code> u <code>textLength=\"300\"</code>.",
      gledaj: "mesto gde se kraj teksta spaja sa početkom: desno ostaje prazan deo kruga.",
      brzina: 1,
      izmena: [],
      izmenaHtml: [['textLength="489"', 'textLength="300"']],
      opcije: ["Tekst se skupi i ostane prazan deo kruga.", "Tekst se razvuče preko kruga dvaput.", "Slova postanu veća."],
      tacno: 0,
      zasto: "<code>textLength</code> kaže koliko dugačak treba da bude tekst. Obim kruga je oko 490, pa se sa 300 kraj teksta više ne spaja sa početkom.",
      visina: 300
    }
  ],
  predlozi: [
    {"t": "Ubrzaj krug: <code>24s</code> zameni sa <code>6s</code>.", "izmena": [["okret 24s", "okret 6s"]], "objasni": "Ceo krug sada traje 6 sekundi, četiri puta brže."},
    {"t": "Okreni ga na drugu stranu: <code>rotate(-360deg)</code>.", "izmena": [["rotate(360deg)", "rotate(-360deg)"]], "objasni": "Negativan ugao okreće suprotno od kazaljke na satu."},
    {"t": "Napiši svoj tekst u <code>textPath</code>. Ako je kraći ili duži, menjaj <code>textLength</code> da se krajevi spoje.", "izmenaHtml": [["pesnikinja&#160;✶&#160;digitalna umetnica&#160;✶&#160;programerka&#160;✶&#160;", "dizajnerka&#160;✶&#160;ilustratorka&#160;✶&#160;dizajnerka&#160;✶&#160;ilustratorka&#160;✶&#160;"]], "objasni": "Novi tekst ide između <code>&lt;textPath&gt;</code> i <code>&lt;/textPath&gt;</code>, a razmaci se pišu kao <code>&amp;#160;</code>. Kratak tekst je ponovljen dvaput, da ga <code>textLength</code> ne razvuče previše."}
  ],
  vezbe: [
    {
      tip: "greska",
      naslov: "Krug šepa",
      simptom: "Krug se okreće, ali na svakom krugu krene sporo, ubrza pa uspori, kao da zastaje.",
      html: `<svg class="prsten" viewBox="0 0 200 200"><defs><path id="krug" d="M 100,100 m -78,0 a 78,78 0 1,1 156,0 a 78,78 0 1,1 -156,0"/></defs><text><textPath href="#krug" textLength="489">pesnikinja&#160;✶&#160;digitalna umetnica&#160;✶&#160;programerka&#160;✶&#160;</textPath></text></svg>`,
      css: `.prsten {
  display: block;
  width: 200px;
  margin: auto;
  animation: okret 4s ease-in-out infinite;
}

.prsten text {
  font-size: 13.5px;
  text-transform: uppercase;
}

@keyframes okret {
  to {
    transform: rotate(360deg);
  }
}`,
      linija: 5,
      popravi: [["ease-in-out", "linear"]],
      nagovestaj: "Ovaj red je ispravan. Šta određuje da li je brzina ista sve vreme?",
      zasto: "<code>ease-in-out</code> polako kreće i polako staje, i to na svakom ponavljanju. Za kretanje koje nikad ne staje potreban je <code>linear</code>.",
      provera: t => t.cs(".prsten").animationTimingFunction.split(",")[0].trim() === "linear" ? true : "Ritam i dalje nije ravnomeran (linear).",
      uspeh: "Tačno, sad se okreće ravnomerno."
    },
    {
      tip: "greska",
      naslov: "Tekst nije narandžast",
      simptom: "Tekst u krugu je trebalo da bude narandžast, ali je ostao crn.",
      html: `<svg class="prsten" viewBox="0 0 200 200"><defs><path id="krug" d="M 100,100 m -78,0 a 78,78 0 1,1 156,0 a 78,78 0 1,1 -156,0"/></defs><text><textPath href="#krug" textLength="489">pesnikinja&#160;✶&#160;digitalna umetnica&#160;✶&#160;programerka&#160;✶&#160;</textPath></text></svg>`,
      css: `.prsten {
  display: block;
  width: 200px;
  margin: auto;
  animation: okret 24s linear infinite;
}

.prsten text {
  font-size: 13.5px;
  text-transform: uppercase;
  color: #e9690a;
}

@keyframes okret {
  to {
    transform: rotate(360deg);
  }
}`,
      linija: 11,
      popravi: [["  color: #e9690a;", "  fill: #e9690a;"]],
      nagovestaj: "Taj red ne utiče na boju. Potraži red koji pokušava da oboji tekst.",
      zasto: "SVG tekst se boji svojstvom <code>fill</code>. <code>color</code> sam po sebi ne menja SVG tekst (osim ako napišeš <code>fill: currentColor</code>).",
      provera: t => { const f = t.cs(".prsten text").fill; return f && f !== "none" && !/^rgb\(0, 0, 0\)$/.test(f) ? true : "Tekst je i dalje crn. U SVG-u boju određuje fill."; },
      uspeh: "Bravo, fill je pravo svojstvo."
    },
    {
      tip: "dopuni",
      zadatak: "Krug treba da stane kad se pređe mišem preko njega.",
      html: `<svg class="prsten" viewBox="0 0 200 200"><defs><path id="krug" d="M 100,100 m -78,0 a 78,78 0 1,1 156,0 a 78,78 0 1,1 -156,0"/></defs><text><textPath href="#krug" textLength="489">pređi mišem preko mene&#160;✶&#160;pređi mišem preko mene&#160;✶&#160;</textPath></text></svg>`,
      css: `.prsten { display: block; width: 170px; margin: auto; animation: okret 6s linear infinite; }
.prsten text { font-size: 13px; text-transform: uppercase; }

.prsten:hover {
  animation-play-state: ___;
}

@keyframes okret { to { transform: rotate(360deg); } }`,
      odgovori: ["paused"],
      zasto: "<code>animation-play-state</code> ima dve vrednosti: <code>running</code> (podrazumevano) i <code>paused</code>. Pauza ne vraća animaciju na početak, nego je zamrzne gde jeste."
    },
    {
      tip: "kviz",
      pitanje: "Zašto u <code>@keyframes okret</code> ne piše <code>from</code>?",
      opcije: [
        { t: "Greška je, ali pregledač je ispravi.", zasto: "Nije greška, to je dozvoljeno i namerno." },
        { t: "Kad nema from, animacija kreće od trenutnog stanja elementa (ovde rotacija 0).", tacno: true, zasto: "Tačno. Isto važi i za <code>to</code>: ako ga nema, kraj se uzima iz samog elementa." },
        { t: "Zato što rotate radi samo sa to.", zasto: "<code>rotate</code> može da stoji i u <code>from</code>, npr. <code>from { transform: rotate(90deg); }</code>." }
      ]
    }
  ]
},

/* ---------------------------------------------------------
   9. MANJE POKRETA I PRISTUPAČNOST
   --------------------------------------------------------- */
{
  id: "manje-pokreta",
  oznaka: "Na kraju",
  naslov: "Manje pokreta i pristupačnost",
  kratko: "Manje pokreta",
  mini: '<span class="m-rm"><span>❚❚</span> mirno</span>',
  opis: "Kako da animacije ne smetaju nikome: prefers-reduced-motion, pauza i čitači ekrana.",
  uvod: "Nekim ljudima pokret na ekranu smeta. Ovde učiš kako stranica sama sazna da korisnik želi manje pokreta, kako da tada smiri animacije i kako da razbijen tekst ostane čitljiv i čitaču ekrana.",
  objasnjenje: `
    <div class="podsetnik"><strong>Podsetnik: span</strong><p>Primer koristi iste spanove kao lekcija Cink: svaka reč „cink” je u svom <code>&lt;span&gt;</code> i sama skače. Upit za „manje pokreta” gasi animaciju baš na tim spanovima, a reči ostaju na mestu i čitljive.</p></div>
    <p>Kod nekih ljudi pokret na ekranu izaziva vrtoglavicu ili mučninu, a nekima otežava čitanje i pažnju. Zato operativni sistemi imaju podešavanje koje gasi animacije, a pregledač to podešavanje javlja stranici. CSS može da ga pročita upitom <code>@media (prefers-reduced-motion: reduce)</code>.</p>
    <h3>Gde se to podešava</h3>
    <table class="tabela"><thead><tr><th>Sistem</th><th>Gde je podešavanje</th></tr></thead><tbody>
      <tr><td>Windows</td><td>Settings › Accessibility › Visual effects › Animation effects. Isključeno znači „manje pokreta”.</td></tr>
      <tr><td>macOS</td><td>System Settings › Accessibility › Display › Reduce motion. Uključeno znači „manje pokreta”.</td></tr>
      <tr><td>iPhone</td><td>Settings › Accessibility › Motion › Reduce Motion.</td></tr>
      <tr><td>Android</td><td>Settings › Accessibility, opcija „Ukloni animacije” (naziv se razlikuje od telefona do telefona).</td></tr>
      <tr><td>Chrome, za proveru</td><td>F12 › tri tačke (⋮) › More tools › Rendering › Emulate CSS media feature prefers-reduced-motion. Ovako proveravaš stranicu bez menjanja sistema.</td></tr>
    </tbody></table>
    <h3>Kod koji poštuje „manje pokreta”</h3>
    <p>Ovo pravilo ide na <strong>sam kraj</strong> <code>stil.css</code>. Ako je podešavanje uključeno, gasi sve animacije i tranzicije na stranici. Ako nije, pregledač ga preskače i sve radi kao pre.</p>
    <pre><code>@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation: none !important;
    transition: none !important;
  }
}</code></pre>
    <p><code>!important</code> je ovde potreban, a ne ukras. Selektor <code>*</code> je najslabiji u CSS-u, pa bi ga svako pravilo sa klasom (na primer <code>.cink span</code>) pobedilo. Sa <code>!important</code> ovo pravilo je jače od svih <code>animation</code> pravila iznad njega.</p>
    <div class="zapamti"><strong>Zamka u učionici</strong><p>Na mnogim računarima, i u učionicama, „manje pokreta” je već uključeno. Tada stranica sa ovim pravilom izgleda kao da animacije ne rade. Kod je ispravan! Dok učiš, pravilo možeš da staviš u komentar, a na pravom sajtu ga obavezno vrati.</p></div>
    <h3>Ne mora sve da nestane</h3>
    <p>„Manje pokreta” ne znači „bez ikakve promene”. Smetaju pomeranje, okretanje i treperenje. Promena boje ili blago pojavljivanje obično ne smetaju. Zato umesto da sve ugasiš, možeš da ostaviš mirnu verziju efekta:</p>
    <pre><code>@media (prefers-reduced-motion: reduce) {
  .cink span {
    animation: cink-boja 2.4s ease-out infinite;
  }
}

@keyframes cink-boja {
  6%       { color: #e9690a; }
  22%, 100% { color: #b3b3b3; }
}</code></pre>
    <h3>Pauza za pokret koji traje</h3>
    <p>Pokret koji se sam ponavlja duže od nekoliko sekundi (traka, prsten) treba da može da se zaustavi. Zato traka i tekst u krugu imaju <code>animation-play-state: paused</code> na <code>:hover</code>: kad miš dođe, pokret stane, pa tekst može mirno da se pročita. I uopšte: tekst mora da može da se pročita i dok se pomera.</p>
    <h3>Razbijen tekst i čitač ekrana</h3>
    <p>Slepi i slabovidi koriste čitač ekrana, program koji tekst stranice čita naglas. Kad reč razbijemo u slova, čitač više ne zna da je to jedna reč. Dva pravila iz kursa:</p>
    <ul>
      <li>Reč razbijena u slova dobija <code>aria-label</code> sa celom rečju, a slova <code>aria-hidden="true"</code>, kao u lekciji <a href="#slova-padaju">Slova padaju</a>.</li>
      <li>Tekst koji se ponavlja samo zbog efekta dobija <code>aria-hidden="true"</code>, kao druga polovina <a href="#traka">beskonačne trake</a>.</li>
    </ul>
    <p>Reči „cink” su cele reči u spanovima, pa ih čitač čita normalno, i za njih ništa ne treba dodati.</p>
  `,
  posebno: "manje-pokreta",
  primer: {
    html: `<p class="cink"><span style="--i: 0">cink</span> <span style="--i: 1">cink</span> <span style="--i: 2">cink</span></p>
<p class="link"><a href="#">mina@example.com</a></p>`,
    css: `.cink {
  margin: 0 0 18px;
}

.cink span {
  display: inline-block;
  font-family: "Epilogue", Arial, sans-serif;
  font-weight: 800;
  font-size: 3rem;
  color: #b3b3b3;
  animation: cink 2.4s ease-out infinite;
  animation-delay: calc(var(--i) * 0.3s);
}

.link {
  margin: 0;
  font-size: 1.3rem;
}

.link a {
  text-decoration-color: #e9690a;
  text-underline-offset: 0.15em;
  transition: letter-spacing 0.3s;
}

.link a:hover {
  letter-spacing: 0.08em;
}

@keyframes cink {
  0%, 22%, 100% {
    transform: none;
    color: #b3b3b3;
  }
  6% {
    transform: translateY(-0.18em) rotate(-5deg);
    color: #e9690a;
  }
}

⟦1|@media (prefers-reduced-motion: reduce)⟧ {
  ⟦2|*, *::before, *::after⟧ {
    animation: none ⟦3|!important⟧;
    ⟦4|transition: none !important;⟧
  }
}`
  },
  napomene: {
    1: "Upit koji važi samo kad je u sistemu uključeno „manje pokreta”. Kod većine korisnika ne važi, pa pregledač preskoči sve unutar njega.",
    2: "Svi elementi na stranici, i njihovi <code>::before</code> i <code>::after</code> delovi (i oni mogu da imaju animacije).",
    3: "Bez <code>!important</code> bi pravilo sa klasom, npr. <code>.cink span</code>, pobedilo selektor <code>*</code>, pa bi cink i dalje skakao.",
    4: "Gasimo i tranzicije: širenje slova na hover tada postaje trenutno. Ako tranzicija ne pomera ništa (na primer samo boja), možeš i da je ostaviš."
  },
  pogodi: [
    {
      promena: "Iz pravila u <code>@media</code> obriši oba <code>!important</code>, pa zamisli da je „manje pokreta” uključeno.",
      gledaj: "Oba pregleda rade kao da je „manje pokreta” uključeno: levo sve miruje, desno cink skače.",
      brzina: 1,
      izmena: [[" !important", ""]],
      simRM: true,
      opcije: ["Sve i dalje miruje.", "Cink opet skače, iako je „manje pokreta” uključeno.", "Stranica postane prazna."],
      tacno: 1,
      zasto: "Selektor <code>*</code> je najslabiji. Pravilo <code>.cink span</code> ga pobeđuje, pa animacija ostaje. Zato je ovde potreban <code>!important</code>. (Oba pregleda rade kao da je „manje pokreta” uključeno.)"
    },
    {
      promena: "Napiši <code>reduced</code> umesto <code>reduce</code> u upitu, pa zamisli da je „manje pokreta” uključeno.",
      gledaj: "Oba pregleda rade kao da je „manje pokreta” uključeno: levo sve miruje, desno cink skače.",
      brzina: 1,
      izmena: [["prefers-reduced-motion: reduce", "prefers-reduced-motion: reduced"]],
      simRM: true,
      opcije: ["Radi isto, pregledač razume i reduced.", "Upit više nikad ne važi, pa cink skače i kod onih koji su tražili manje pokreta."],
      tacno: 1,
      zasto: "Pogrešna vrednost u upitu znači da upit nikad ne važi, a pregledač ne javlja grešku. Ovo je teško primetiti jer na tvom računaru (bez „manje pokreta”) sve izgleda isto."
    }
  ],
  predlozi: [
    {"t": "U Chrome-u otvori F12 › ⋮ › More tools › Rendering i uključi emulaciju prefers-reduced-motion. Šta se desi sa pregledom?", "objasni": "Ovo se radi u pregledaču, ne u kodu: F12, pa tri tačke (⋮) › More tools › Rendering, i u polju „Emulate CSS media feature prefers-reduced-motion” izaberi <code>reduce</code>. Cink u pregledu stane, a adresa se na hover širi odjednom, jer su ugašene i tranzicije."},
    {"t": "Napiši blažu verziju: u <code>@media</code> ostavi cink, ali samo da menja boju, bez skakanja.", "izmena": [["    animation: none !important;\n    transition: none !important;\n  }\n}", "    animation: none !important;\n    transition: none !important;\n  }\n\n  .cink span {\n    animation: cink-boja 2.4s ease-out infinite !important;\n    animation-delay: calc(var(--i) * 0.3s) !important;\n  }\n}\n\n@keyframes cink-boja {\n  6% { color: #e9690a; }\n  22%, 100% { color: #b3b3b3; }\n}"]], "objasni": "Unutar upita dodajemo mirnu verziju: reči samo bljesnu bojom, bez skoka. <code>!important</code> je potreban jer ga ima i pravilo sa <code>*</code>, a <code>.cink span</code> je od njega jače. Razlika se vidi samo uz uključeno „manje pokreta” (npr. emulacija u Chrome-u)."},
    {"t": "Obriši red sa <code>transition</code> u <code>@media</code> i proveri da li se slova na hover i dalje polako šire.", "izmena": [["    transition: none !important;\n", ""]], "objasni": "Sada upit gasi samo animacije, a širenje slova na hover ostaje polako. Uz uključeno „manje pokreta” cink miruje, a hover radi."}
  ],
  vezbe: [
    {
      tip: "greska",
      naslov: "Manje pokreta je uključeno, a cink i dalje skače",
      simptom: "Korisnik je u sistemu uključio „manje pokreta”, a reči i dalje skaču. Upit je napisan, ali ne radi.",
      simulirajRM: true,
      html: `<p class="cink"><span style="--i: 0">cink</span> <span style="--i: 1">cink</span> <span style="--i: 2">cink</span></p>`,
      css: `.cink span {
  display: inline-block;
  font-size: 3rem;
  font-weight: 800;
  color: #b3b3b3;
  animation: cink 2.4s ease-out infinite;
  animation-delay: calc(var(--i) * 0.3s);
}

@keyframes cink {
  0%, 22%, 100% { transform: none; color: #b3b3b3; }
  6% { transform: translateY(-0.18em) rotate(-5deg); color: #e9690a; }
}

@media (prefers-reduced-motion: reduce) {
  * {
    animation: none;
  }
}`,
      linija: 17,
      popravi: [["    animation: none;", "    animation: none !important;"]],
      nagovestaj: "Upit je dobro napisan. Pogledaj koje pravilo pobeđuje: * ili .cink span?",
      zasto: "Selektor <code>*</code> je najslabiji u CSS-u, pa ga pravilo <code>.cink span</code> pobeđuje, iako je upit uključen. <code>animation: none !important;</code> je jače od svih običnih pravila. (Radi i <code>.cink span { animation: none; }</code> unutar upita, ali <code>*</code> sa <code>!important</code> važi za ceo sajt odjednom.)",
      provera: t => t.anims(".cink span").length === 0 ? true : "Animacija i dalje radi kad je „manje pokreta” uključeno. Pravilo u upitu je slabije od .cink span.",
      uspeh: "Tačno! Sada sve miruje za one koji su tražili manje pokreta."
    },
    {
      tip: "greska",
      naslov: "Upit nikad ne važi",
      simptom: "I ovde je „manje pokreta” uključeno, a cink skače. Ovoga puta !important postoji.",
      simulirajRM: true,
      html: `<p class="cink"><span style="--i: 0">cink</span> <span style="--i: 1">cink</span> <span style="--i: 2">cink</span></p>`,
      css: `.cink span {
  display: inline-block;
  font-size: 3rem;
  font-weight: 800;
  color: #b3b3b3;
  animation: cink 2.4s ease-out infinite;
  animation-delay: calc(var(--i) * 0.3s);
}

@keyframes cink {
  0%, 22%, 100% { transform: none; color: #b3b3b3; }
  6% { transform: translateY(-0.18em) rotate(-5deg); color: #e9690a; }
}

@media (prefers-reduced-motion: reduced) {
  * {
    animation: none !important;
  }
}`,
      linija: 15,
      popravi: [["prefers-reduced-motion: reduced", "prefers-reduced-motion: reduce"]],
      nagovestaj: "Ovaj red je ispravan. Pročitaj sam upit, reč po reč.",
      zasto: "Upit ima dve moguće vrednosti: <code>reduce</code> i <code>no-preference</code>. <code>reduced</code> ne postoji, pa upit nikad ne važi, a pregledač ne javlja grešku.",
      provera: t => t.anims(".cink span").length === 0 ? true : "Upit i dalje ne važi. Proveri vrednost posle dvotačke.",
      uspeh: "Tako je! Upit sada prepoznaje podešavanje."
    },
    {
      tip: "kviz",
      pitanje: "Na računaru u učionici se ništa ne pomera, a hover na linkovima radi. Kod je isti kao kod tebe kući, gde sve radi. Šta je najverovatnije?",
      opcije: [
        { t: "Računar je spor, pa ne stiže da prikaže animacije.", zasto: "Ove animacije su lake i rade i na slabim računarima. Spor računar bi ih seckao, ne bi ih ugasio." },
        { t: "Na tom računaru je uključeno „manje pokreta”, a stranica ga poštuje.", tacno: true, zasto: "Tačno. Upit gasi animacije, a hover (tranzicija) radi ako je upit ne gasi. Proveri podešavanje sistema ili emulaciju u Chrome-u." },
        { t: "Pregledač u školi ne podržava @keyframes.", zasto: "Svi današnji pregledači podržavaju <code>@keyframes</code> već godinama." }
      ]
    },
    {
      tip: "kviz",
      pitanje: "Zašto druga polovina beskonačne trake ima <code>aria-hidden=\"true\"</code>?",
      opcije: [
        { t: "Da je pregledač ne prikaže dok se prva ne pomeri.", zasto: "<code>aria-hidden</code> ne menja izgled. Tekst se vidi isto, samo ga čitač ekrana preskače." },
        { t: "Da čitač ekrana rečenicu pročita jednom, a ne dvaput.", tacno: true, zasto: "Tačno. Druga polovina postoji samo zbog efekta, pa je sakrivamo od čitača ekrana." },
        { t: "Zato što bez toga traka ne može da se animira.", zasto: "Animacija radi i bez toga. <code>aria-hidden</code> služi samo pristupačnosti." }
      ]
    },
    {
      tip: "dopuni",
      zadatak: "Dopuni upit tako da važi kad je u sistemu uključeno „manje pokreta”.",
      html: `<p class="cink"><span style="--i: 0">cink</span> <span style="--i: 1">cink</span> <span style="--i: 2">cink</span></p>`,
      css: `.cink span {
  display: inline-block;
  font-size: 3rem;
  font-weight: 800;
  animation: skok 1s ease-in-out infinite alternate;
  animation-delay: calc(var(--i) * 0.2s);
}

@keyframes skok {
  to { transform: translateY(-0.3em); }
}

@media (prefers-reduced-motion: ___) {
  * {
    animation: none !important;
  }
}`,
      odgovori: ["reduce"],
      samoTacno: true,
      zasto: "Vrednost je <code>reduce</code>: korisnik želi manje pokreta. Druga moguća vrednost je <code>no-preference</code>. (Pregled ispod pokazuje tvoj sistem: ako „manje pokreta” nije uključeno, reči i dalje skaču, i to je ispravno.)"
    }
  ]
}

];


/* Podsetnik na kraju kursa (strana "Referenca") */
window.KURS_REFERENCA = [
  ["<link> ka Google Fonts", "Učitava veb font. Raspon wght@100..900 je obavezan za animaciju debljine.", "fontovi"],
  ["font-family", "Spisak fontova: prvi koji postoji se koristi. Na kraju opšta porodica (sans-serif, serif, monospace).", "fontovi"],
  ["varijabilni font", "Sve debljine u jednom fajlu, pa font-weight može da bude bilo koji broj i da se animira.", "fontovi"],
  ["em, rem, ch, vw", "em: veličina slova elementa; rem: veličina slova stranice; ch: širina znaka; vw: 1% širine prozora.", "fontovi"],
  ["clamp(min, želja, max)", "Vrednost koja prati prozor, ali ostaje između najmanje i najveće.", "fontovi"],
  ["@keyframes ime { }", "Opisuje šta se menja: korake from/to ili procente.", "osnove"],
  ["animation-name", "Koji @keyframes se pušta.", "osnove"],
  ["animation-duration", "Trajanje jednog ciklusa, npr. 0.9s ili 900ms.", "osnove"],
  ["animation-timing-function", "Ritam: linear, ease, ease-in, ease-out, ease-in-out, cubic-bezier(), steps().", "slova-padaju"],
  ["animation-delay", "Kašnjenje pre početka. Negativno: kreni od sredine.", "dah"],
  ["animation-iteration-count", "Broj ponavljanja, ili infinite.", "cink"],
  ["animation-direction", "normal, reverse, alternate (napred pa nazad), alternate-reverse.", "kucanje"],
  ["animation-fill-mode", "Šta važi pre i posle animacije: none, forwards, backwards, both.", "slova-padaju"],
  ["animation-play-state", "running ili paused.", "tekst-u-krugu"],
  ["transition", "Glatka promena između dva stanja, npr. na :hover.", "podvlaka"],
  ["transform", "translate, rotate, scale. Ne radi na inline elementima.", "slova-padaju"],
  ["var(--i) i calc()", "Promenljiva po elementu za stepenasto kašnjenje.", "slova-padaju"],
  ["steps(n)", "Ritam u n skokova umesto glatko.", "kucanje"],
  ["cubic-bezier()", "Sopstvena kriva ritma; vrednost iznad 1 daje odskok.", "slova-padaju"],
  ["jedinica ch", "Širina jednog znaka fonta.", "kucanje"],
  ["text-underline-offset", "Udaljenost podvlake od teksta; negativno ide kroz slova.", "podvlaka"],
  ["letter-spacing, font-weight", "Tipografija koja se animira (debljina samo kod varijabilnih fontova).", "dah"],
  ["SVG textPath", "Tekst po putanji; boja se zadaje sa fill.", "tekst-u-krugu"],
  ["transition vs animation", "Tranzicija čeka promenu (hover) i ide od A do B; animacija teče sama i može da se ponavlja.", "osnove"],
  ["prefers-reduced-motion", "Upit za korisnike koji žele manje pokreta. Na pravom sajtu ugasi ili smiri animacije (uz !important).", "manje-pokreta"],
  ["aria-label, aria-hidden", "Razbijena reč dobija aria-label, slova i ponovljeni tekst aria-hidden, da čitač ekrana čita normalno.", "manje-pokreta"]
];


/* =========================================================
   ZAVRŠNI ZADATAK: efekti na portfolio sajtu
   Za svaki efekat: gde ima smisla, HTML, CSS (spremno za
   kopiranje na kraj stil.css) i na šta treba paziti.
   Imena klasa su opšta (ne .mina), da odgovaraju svakom sajtu.
   ========================================================= */
window.KURS_PORTFOLIO = {
  fontovi: `<!-- U <head> svake stranice, PRE linka na stil.css.
     Epilogue mora da ima ceo raspon debljina (100..900),
     inače efekti sa debljinom (dah, hover na slovima) ne rade. -->
<link rel="stylesheet"
      href="https://fonts.googleapis.com/css2?family=Courier+Prime&family=Epilogue:wght@100..900&family=Inter:wght@400;500&display=swap">`,
  manjePokreta: `/* Na kraju stil.css: ko u sistemu uključi "manje pokreta",
   dobija stranicu bez animacija. */
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation: none !important;
    transition: none !important;
  }
}`,
  efekti: [
    {
      id: "slova-padaju", naslov: "Slova padaju",
      gde: "Tvoje ime: veliki naslov na stranici Kontakt ili uvod na početnoj. Jednom, kad se stranica učita.",
      html: `<h1 class="ime-pada" aria-label="Mina">
  <span style="--i: 0" aria-hidden="true">M</span><span style="--i: 1" aria-hidden="true">i</span><span style="--i: 2" aria-hidden="true">n</span><span style="--i: 3" aria-hidden="true">a</span>
</h1>`,
      css: `/* Slova padaju */
.ime-pada span {
  display: inline-block;
  animation: ime-pada 0.9s cubic-bezier(0.2, 0.8, 0.3, 1.3) both;
  animation-delay: calc(var(--i) * 0.12s);
  transition: font-weight 0.4s, color 0.4s;
}

.ime-pada span:hover {
  font-weight: 800;
  color: #e9690a;
}

@keyframes ime-pada {
  from {
    opacity: 0;
    transform: translateY(-0.7em) rotate(-10deg);
  }
}`,
      paznja: [
        "Svako slovo je poseban span, bez razmaka između tagova. Za ime od dve reči, razmak napiši kao poseban span sa <code>&amp;nbsp;</code>.",
        "Promeni <code>aria-label</code> u svoje ime, inače čitač ekrana čita „Mina”.",
        "Debljina na hover radi samo sa varijabilnim fontom (link za fontove je gore)."
      ]
    },
    {
      id: "cink", naslov: "Cink",
      gde: "Jedna ili dve reči koje hoćeš da istakneš u biografiji, u opisu projekta ili u podnaslovu.",
      html: `<p>Pravim
  <span class="cink" style="--i: 0">slova</span>,
  <span class="cink" style="--i: 1">zvuk</span> i
  <span class="cink" style="--i: 2">pokret</span>.
</p>`,
      css: `/* Cink: reči kratko poskoče, jedna za drugom */
.cink {
  display: inline-block;
  animation: cink 2.4s ease-out infinite;
  animation-delay: calc(var(--i) * 0.3s);
}

@keyframes cink {
  6% {
    transform: translateY(-0.18em) rotate(-5deg);
    color: #e9690a;
  }
  14% {
    transform: rotate(2deg);
  }
  22%, 100% {
    transform: none;
  }
}`,
      paznja: [
        "Boja se vraća na boju teksta oko reči, pa radi u svakom pasusu.",
        "Ne stavljaj ga u svaki pasus: jedna reč koja zvoni privuče pažnju, deset reči odvlače."
      ]
    },
    {
      id: "dah", naslov: "Dah",
      gde: "Kratak citat, moto ili jedan red u uvodu. Najbolje kao samostalan red, jer se tekst širi.",
      html: `<p class="dah">dizajn je disanje</p>`,
      css: `/* Dah: razmak i debljina se šire i skupljaju */
.dah {
  font-family: "Epilogue", Arial, sans-serif;
  animation: dah 4s ease-in-out infinite;
}

@keyframes dah {
  0%, 100% {
    letter-spacing: -0.03em;
    font-weight: 900;
  }
  50% {
    letter-spacing: 0.22em;
    font-weight: 100;
  }
}`,
      paznja: [
        "Tekst se širi, pa red mora da ima mesta: na telefonu proveri da ne pravi horizontalni skrol (smanji <code>0.22em</code> ili veličinu fonta u <code>@media</code>).",
        "Za dva reda u suprotnoj fazi, drugom daj <code>animation-delay: -2s</code>."
      ]
    },
    {
      id: "traka", naslov: "Beskonačna traka",
      gde: "Između uvoda i mreže projekata, ili iznad podnožja. Spisak veština, alata ili tema kojima se baviš.",
      html: `<div class="traka">
  <div class="traka-sadrzaj">
    <span>ilustracija ✶</span><span>tipografija ✶</span><span>animacija ✶</span><span>veb dizajn ✶</span><span>knjiga ✶</span><span>plakat ✶</span>
    <span aria-hidden="true">ilustracija ✶</span><span aria-hidden="true">tipografija ✶</span><span aria-hidden="true">animacija ✶</span><span aria-hidden="true">veb dizajn ✶</span><span aria-hidden="true">knjiga ✶</span><span aria-hidden="true">plakat ✶</span>
  </div>
</div>`,
      css: `/* Beskonačna traka */
.traka {
  overflow: hidden;
  padding: 18px 0;
  border-top: 1px solid #000000;
  border-bottom: 1px solid #000000;
}

.traka-sadrzaj {
  display: flex;
  width: max-content;
  animation: traka 30s linear infinite;
}

.traka-sadrzaj span {
  font-family: "Epilogue", Arial, sans-serif;
  font-weight: 700;
  font-size: 2rem;
  white-space: nowrap;
  padding-right: 0.5em;
}

.traka:hover .traka-sadrzaj {
  animation-play-state: paused;
}

@keyframes traka {
  to {
    transform: translateX(-50%);
  }
}`,
      paznja: [
        "Svaka polovina mora da bude šira od ekrana. Ako je tvoj spisak kratak, ponovi ga više puta u <strong>obe</strong> polovine (isto u obe).",
        "Ako je traka unutar elementa sa paddingom (npr. <code>body</code> ima <code>padding: 0 5vw</code>), traka neće ići od ivice do ivice. To je u redu, ili joj daj <code>margin: 0 -5vw</code>.",
        "Traka ne sme da ostane bez <code>overflow: hidden</code>, inače cela stranica dobija horizontalni skrol."
      ]
    },
    {
      id: "podvlaka", naslov: "Podvlaka kroz slova",
      gde: "Kontakt linkovi (mejl, Instagram) ili linkovi u tekstu. Za meni u zaglavlju je previše nemirno.",
      html: `<a class="podvlaka" href="mailto:ime@example.com">ime@example.com</a>`,
      css: `/* Podvlaka koja prolazi kroz slova */
.podvlaka {
  text-decoration: underline;
  text-decoration-thickness: 2px;
  text-decoration-color: #e9690a;
  text-decoration-skip-ink: none;
  animation: podvlaka 3s ease-in-out infinite;
  transition: letter-spacing 0.3s;
}

.podvlaka:hover {
  letter-spacing: 0.08em;
}

@keyframes podvlaka {
  0%, 100% {
    text-underline-offset: 0.15em;
  }
  40% {
    text-underline-offset: -0.35em;
  }
}`,
      paznja: [
        "Ako tvoj stil.css ima <code>a { text-decoration: none; }</code>, to je u redu: klasa <code>.podvlaka</code> je jača od selektora <code>a</code>.",
        "Ali pravilo kao <code>nav a</code> ili <code>#kontakt a</code> je jače od <code>.podvlaka</code>. Tada napiši <code>#kontakt .podvlaka</code>.",
        "Više linkova jedan ispod drugog: drugom daj <code>animation-delay: 0.6s</code> da se ne kreću zajedno."
      ]
    },
    {
      id: "kucanje", naslov: "Kucanje",
      gde: "Kratak podnaslov ispod imena: zanimanje ili jedna rečenica. Najviše oko 30 znakova.",
      html: `<p class="kucanje">dizajnerka i ilustratorka</p>`,
      css: `/* Kucanje: promeni OBA broja (25) u broj znakova tvog teksta */
.kucanje {
  font-family: "Courier Prime", "Courier New", monospace;
  width: 25ch;
  box-sizing: content-box;
  white-space: nowrap;
  overflow: hidden;
  border-right: 0.12em solid #e9690a;
  animation:
    kucanje 4s steps(25) infinite alternate,
    kursor 0.7s step-end infinite;
}

@keyframes kucanje {
  0% {
    width: 0;
  }
  70%, 100% {
    width: 25ch;
  }
}

@keyframes kursor {
  50% {
    border-color: transparent;
  }
}`,
      paznja: [
        "Prebroj znakove svog teksta (i razmake i znakove interpunkcije) i promeni sva tri broja 25.",
        "Font mora da bude monospace (sva slova iste širine), inače se slova seku.",
        "Na telefonu proveri da red staje u ekran; ako ne staje, smanji <code>font-size</code> u <code>@media</code>."
      ]
    },
    {
      id: "tekst-u-krugu", naslov: "Tekst u krugu",
      gde: "Oko portreta na stranici Kontakt, ili kao mali znak u uglu početne strane.",
      html: `<div class="portret">
  <img src="ja.jpg" alt="Moj portret">
  <svg class="prsten" viewBox="0 0 200 200" aria-hidden="true">
    <defs>
      <path id="krug" d="M 100,100 m -78,0 a 78,78 0 1,1 156,0 a 78,78 0 1,1 -156,0"/>
    </defs>
    <text>
      <textPath href="#krug" textLength="489">dizajnerka&#160;✶&#160;ilustratorka&#160;✶&#160;studentkinja&#160;✶&#160;</textPath>
    </text>
  </svg>
</div>`,
      css: `/* Tekst u krugu, na gornjem levom uglu portreta */
.portret {
  position: relative;
}

.portret img {
  width: 100%;
  display: block;
}

.prsten {
  position: absolute;
  top: -92px;
  left: -92px;
  width: 184px;
  animation: okret 24s linear infinite;
}

.prsten text {
  font-family: "Inter", Arial, sans-serif;
  font-size: 13.5px;
  font-weight: 500;
  text-transform: uppercase;
  fill: #000000;
}

.portret:hover .prsten {
  animation-play-state: paused;
}

@keyframes okret {
  to {
    transform: rotate(360deg);
  }
}`,
      paznja: [
        "Prsten viri preko ugla, pa iznad portreta treba mesta (npr. <code>margin-top: 120px</code> na roditelju).",
        "Ako ti je zaglavlje <code>position: sticky</code>, daj mu <code>z-index: 10</code> da prsten ne prelazi preko njega pri skrolovanju.",
        "Ako tekst ne staje lepo u krug, menjaj <code>textLength</code> (obim kruga je oko 490).",
        "Na telefonu prsten može da izađe iz ekrana: u <code>@media (max-width: 700px)</code> ga pomeri udesno (<code>left: auto; right: 0;</code>)."
      ]
    }
  ],
  zamke: [
    ["Ništa se ne pomera", "Proveri da li je ime u <code>animation</code> isto kao posle <code>@keyframes</code>, slovo po slovo. Pregledač ne javlja grešku."],
    ["Pomera se boja, ali ne i položaj", "Element je inline (npr. <code>span</code> ili <code>a</code>). Dodaj mu <code>display: inline-block</code>."],
    ["Moje pravilo ne važi", "Neko drugo pravilo je jače (specifičnost). <code>#kontakt h2</code> je jače od <code>.naslov</code>. Rešenje je da i ti dodaš roditelja: <code>#kontakt .naslov</code>. Izbegavaj <code>!important</code>."],
    ["Stranica se pomera levo-desno", "Nešto je šire od ekrana: traka bez <code>overflow: hidden</code>, tekst koji se širi (dah) ili kucanje na telefonu. Proveri na užem prozoru."],
    ["Dva efekta imaju isto ime", "Dva <code>@keyframes</code> sa istim imenom: važi poslednji. Zato su u kodu gore imena jedinstvena (<code>ime-pada</code>, <code>okret</code>...)."],
    ["Previše pokreta", "Dva ili tri efekta na celom sajtu su dovoljna. Animacija treba da istakne ono najvažnije, ne sve."]
  ]
};


/* Stranica „Kad nešto ne radi” */
window.KURS_POMOC = {
  uvod: "Kad efekat ne radi, greška je skoro uvek jedno slovo, jedna zagrada ili nesačuvan fajl. Idi redom kroz provere ispod, pa tek onda traži dalje.",
  koraci: [
    ["Da li je fajl sačuvan?", "Kružić umesto × na kartici fajla u editoru znači da fajl nije sačuvan. Ctrl + S (na Mac-u Cmd + S), pa F5 u pregledaču. Animacija koja se pušta jednom, kao slova koja padaju, vidi se ponovo tek posle osvežavanja."],
    ["Da li gledaš pravi fajl?", "Često se menja jedan fajl, a u pregledaču je otvoren drugi, na primer kopija iz foldera Downloads. Pogledaj adresu stranice u pregledaču."],
    ["Da li se imena slažu?", "Ime u <code>animation</code> i posle <code>@keyframes</code> mora biti isto, slovo po slovo. Isto važi za klasu u HTML-u (<code>class=\"dah\"</code>) i u CSS-u (<code>.dah</code>)."],
    ["Zagrade i tačka-zarez", "Jedna zaboravljena <code>}</code> kvari sva pravila ispod nje. Ako ništa ispod nekog mesta ne radi, traži tamo. Svaki red sa svojstvom završava se sa <code>;</code>."],
    ["Span ne skače", "Fali <code>display: inline-block;</code>. Bez njega <code>transform</code> ne radi na <code>&lt;span&gt;</code> i <code>&lt;a&gt;</code>."],
    ["Ništa se ne pomera, a hover radi", "U sistemu je uključeno „manje pokreta”, a u CSS-u postoji pravilo <code>prefers-reduced-motion</code>. Vidi lekciju <a href=\"#manje-pokreta\">Manje pokreta</a>."],
    ["Debljina se ne menja", "U linku ka Google Fonts mora da piše raspon, npr. <code>wght@100..900</code>, i font mora biti varijabilni. Vidi lekciju <a href=\"#fontovi\">Fontovi</a>."]
  ],
  inspect: {
    uvod: "Ako ni posle toga nije jasno, pitaj pregledač. Desni klik na element koji ne radi, pa <strong>Inspect</strong> (ili F12). Desno, u kartici <strong>Styles</strong>, vide se sva pravila koja važe za taj element. Traži tri stvari:",
    znaci: [
      ["Pravila nema uopšte", "Selektor u CSS-u ne odgovara elementu (pogrešna klasa), ili <code>stil.css</code> nije povezan sa stranicom."],
      ["Pravilo je precrtano", "Neko drugo pravilo ga pobeđuje, jer je jače (specifičnije) ili stoji kasnije. Iznad precrtanog reda vidiš pravilo koje pobeđuje."],
      ["Žuti trougao pored svojstva", "Svojstvo ili vrednost su pogrešno napisani, npr. <code>leter-spacing</code> ili broj bez jedinice. Pregledač taj red preskače."]
    ]
  },
  animacije: "Chrome ima alat baš za animacije: <strong>F12 › tri tačke (⋮) › More tools › Animations</strong>. Kad se animacija pokrene, pojavi se u tom panelu. Možeš da je usporiš na 25% ili 10% i pustiš ponovo, pa vidiš svaki kadar. Ime animacije vodi do njenog <code>@keyframes</code>. U ovom kursu istu stvar radi izbor brzine ispod svakog pregleda.",
  greske: [
    ["Nijedna animacija ne radi, a hover radi.", "U sistemu je uključeno „manje pokreta”, a u CSS-u je pravilo <code>prefers-reduced-motion</code>.", "Proveri podešavanje sistema, ili dok učiš stavi pravilo u komentar.", "manje-pokreta"],
    ["Jedna animacija se ne vidi.", "Ime u <code>animation</code> i u <code>@keyframes</code> nije isto.", "Uporedi ih slovo po slovo.", "osnove"],
    ["<code>transform</code> ne pomera slovo.", "<code>&lt;span&gt;</code> je inline element.", "Dodaj <code>display: inline-block</code>.", "slova-padaju"],
    ["Slova se vide, pa nestanu, pa padnu.", "Tokom kašnjenja važi običan CSS, a ne prvi kadar.", "Dodaj <code>both</code> u <code>animation</code>.", "slova-padaju"],
    ["Debljina skače ili se ne menja.", "Učitane su samo neke debljine, ili font nije varijabilni.", "U linku stavi raspon: <code>wght@100..900</code>.", "fontovi"],
    ["Font izgleda kao Arial ili Times.", "Nema linka ka Google Fonts, ili je ime u <code>font-family</code> pogrešno.", "Proveri <code>&lt;link&gt;</code> u <code>&lt;head&gt;</code> i ime fonta pod navodnicima.", "fontovi"],
    ["Kucanje staje pre kraja ili seče slovo.", "Broj znakova nije tačan, ili je ostalo <code>border-box</code>.", "Prebroj znakove; dodaj <code>box-sizing: content-box</code>.", "kucanje"],
    ["Kucanje staje usred slova.", "Font nije monospace.", "Koristi Courier Prime ili drugi monospace font.", "kucanje"],
    ["Traka skoči na kraju kruga.", "Dve polovine sadržaja nisu iste.", "Kopiraj prvu polovinu tačno.", "traka"],
    ["Traka ide preko cele stranice.", "Nedostaje <code>overflow: hidden</code>.", "Dodaj ga spoljnoj traci.", "traka"],
    ["Stranica se na telefonu pomera levo-desno.", "Nešto je šire od ekrana: traka bez <code>overflow: hidden</code>, dah ili kucanje u preuskom redu.", "Proveri u uskom prozoru (F12 i ikonica telefona).", "traka"],
    ["Zvezdica u krugu je zalepljena za reč.", "SVG briše razmak na kraju teksta.", "Umesto razmaka piši <code>&amp;#160;</code>.", "tekst-u-krugu"],
    ["Linija kroz slova je isprekidana.", "Pregledač preskače delove linije oko slova.", "<code>text-decoration-skip-ink: none</code>.", "podvlaka"],
    ["Moje pravilo ne važi (u Inspect je precrtano).", "Drugo pravilo je jače, npr. <code>#kontakt h2</code> je jače od <code>.naslov</code>.", "Dodaj roditelja u svoj selektor: <code>#kontakt .naslov</code>. Izbegavaj <code>!important</code>.", ""]
  ],
  savet: "Kad ne znaš šta je greška, uporedi svoj kod sa kodom iz lekcije, red po red. Greška je skoro uvek jedno slovo, jedna zagrada ili jedan nesačuvan fajl."
};


/* Dodatak: tekst kao slika i živ tekst */
window.KURS_DODATAK = {
  uvod: "Na vebu tekst nije slika. Pregledač ga slaže iznova svaki put kad prikazuje stranicu, slovo po slovo, na osnovu fonta i pravila u CSS-u. Pomeri klizač i uporedi istu reč, sačuvanu kao sliku i napisanu kao tekst.",
  slika: "Tekst zarobljen u pikselima, sačuvan kao PNG ili JPG. Izgleda isto na svakom računaru, ali ne može da se označi ni pretraži, čitač ekrana ga ne čita, a pri uvećanju se vide kockice.",
  zivi: "Slova zapisana kao tekst, u HTML-u i CSS-u. Mogu da se označe, kopiraju, pretraže i prevedu, a pri uvećanju ostaju oštra. CSS može da ih razmakne, podeblja i pokrene.",
  poredjenje: [
    ["Uvećanje", "vide se kockice (pikseli)", "uvek oštro"],
    ["Označavanje i kopiranje", "ne može", "može"],
    ["Pretraga (Ctrl + F, Google)", "ne nalazi tekst", "nalazi"],
    ["Čitač ekrana", "ne čita (osim opisa u alt)", "čita"],
    ["Izmena", "u programu za slike", "jedna reč u kodu"],
    ["Animacija", "pomera se samo cela slika", "svako slovo posebno"]
  ],
  istorija: `<p>Pesnici <strong>konkretne poezije</strong> su pedesetih godina 20. veka počeli da raspoređuju reči po papiru kao slike: reč „kiša” pada niz stranicu, reč „more” se talasa. Papir je mogao da pokaže samo jedan trenutak. Veb dodaje vreme: reč sada može zaista da padne, da diše ili da se otkuca pred čitaocem.</p>
    <p>Ispod je mala konkretna pesma u pokretu, napravljena samo od HTML-a i CSS-a, istim alatima kao u kursu: <code>span</code> za svako slovo, <code>--i</code> za kašnjenje i <code>@keyframes</code>.</p>`,
  primer: {
    html: `<div class="pesma-k">
  <p class="kisa" aria-label="kiša"><span style="--i: 0" aria-hidden="true">k</span><span style="--i: 1" aria-hidden="true">i</span><span style="--i: 2" aria-hidden="true">š</span><span style="--i: 3" aria-hidden="true">a</span></p>
  <p class="more" aria-label="more more more"><span style="--i: 0" aria-hidden="true">more</span> <span style="--i: 1" aria-hidden="true">more</span> <span style="--i: 2" aria-hidden="true">more</span></p>
</div>`,
    css: `.pesma-k {
  display: flex;
  gap: 12vw;
  justify-content: center;
  align-items: center;
  font-family: "Epilogue", Arial, sans-serif;
}

.kisa {
  display: flex;
  flex-direction: column;
  margin: 0;
  font-size: 2.2rem;
  font-weight: 300;
  line-height: 1;
}

.kisa span {
  animation: kisa 2.4s ease-in infinite;
  animation-delay: calc(var(--i) * 0.25s);
}

@keyframes kisa {
  0% { opacity: 0; transform: translateY(-1.5em); }
  30%, 70% { opacity: 1; transform: none; }
  100% { opacity: 0; transform: translateY(1.5em); }
}

.more {
  margin: 0;
  font-size: 2rem;
  font-weight: 700;
  color: #e9690a;
}

.more span {
  display: inline-block;
  animation: talas 3s ease-in-out infinite;
  animation-delay: calc(var(--i) * -0.5s);
}

@keyframes talas {
  0%, 100% { transform: translateY(0.25em); }
  50% { transform: translateY(-0.25em); }
}`
  },
  vaznost: `<p>Za ovaj kurs najvažnije je ovo: svako slovo živog teksta je deo stranice koji CSS može da izabere i promeni. Kad slovo stavimo u poseban element (<code>&lt;span&gt;</code>), možemo da ga pomerimo, okrenemo, istanjimo ili ugasimo. Sa slikom to ne ide: ona se pomera samo cela.</p>
    <p>Zato su svi efekti u kursu napravljeni od pravog teksta. Natpise sačuvane kao slike na sajtu treba izbegavati, a kad baš mora, slika dobija <code>alt</code> sa tekstom koji je na njoj.</p>`
};
