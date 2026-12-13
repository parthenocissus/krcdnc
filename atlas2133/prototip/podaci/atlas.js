/*
  PRIMER-PODACI ZA PROTOTIP
  Izmišljene priče, samo da mapa, mreža i stranice izgledaju stvarno.
  Kasnije ovaj oblik podataka daje server (atlas.json), a JS ga čita isto.

  id      — kratko ime za adresu (prica.html?id=frizider)
  broj    — redni broj zapisa
  zvuk    — naslov priče: jedan zvuk
  pise    — ime, nadimak ili izmišljeno ime
  link    — (nije obavezno) sajt ili Instagram autora
  grad    — grad (nije obavezno; za „Ostali zapisi iz …“)
  kraj    — deo grada (može prazno)
  lat/lng — koordinate (na sajtu zaokružene na oko 200 m)
  cuje    — zvuci koji se čuju u priči (linkovi ka drugim pričama)
  tekst   — pasusi razdvojeni praznim redom.
            [[pištaljku|pištaljka]] = reč u tekstu | zvuk na koji vodi
            [[tišina]]              = reč je ujedno i zvuk
*/
window.ATLAS = {
  zapisi: [
    {
      id: "frizider", broj: 7, zvuk: "frižider", pise: "Jelena M.",
      grad: "Novi Sad", kraj: "Liman", lat: 45.2441, lng: 19.8436,
      cuje: ["pištaljka", "tišina"],
      tekst: "Cele večeri frižider je brujao kao da zna nešto što mi ne znamo. Sestra je stajala pored prozora, mama je listala vesti na telefonu, a ja sam po treći put brisala isti tanjir, samo da ruke ne ostanu prazne.\n\nU 21:33 neko je na ulici dunuo u [[pištaljku|pištaljka]], pa još neko, pa je ceo Liman odjednom postao glasan. Sestra je otvorila prozor. Hladan vazduh, miris pečenog kestenja i radost kojoj nije bilo mesta ni u stanu ni na stepeništu.\n\nFrižider je i dalje brujao. Prvi put posle mnogo godina, taj zvuk mi je ličio na [[tišinu|tišina]]: na nešto postojano, što ostaje kad svi ostali glasovi utihnu."
    },
    {
      id: "kisa", broj: 3, zvuk: "kiša", pise: "Marko S.",
      grad: "Novi Sad", kraj: "Petrovaradin", lat: 45.2533, lng: 19.8696,
      cuje: ["frižider", "grmljavina"],
      tekst: "Popeo sam se na tvrđavu jer sam hteo da vidim grad odozgo. Ne znam šta sam očekivao da ću videti. Novi Sad noću sa Petrovaradina izgleda kao rasuta kutija šibica: svetla su sitna, uredna, i ništa ti ne kažu o ljudima ispod njih.\n\nKiša je počela tiho, kao da neko prosipa so po kamenu. Bilo nas je gore možda dvadesetak, kod sata sa obrnutim kazaljkama. Niko nije otišao. Neki momak držao je kišobran iznad svoje devojke, a iznad sebe ništa, i ona to nije primetila, ili jeste pa ćutala.\n\nU 21.33 telefon mi je zavibrirao u džepu. Poruka od brata, dve reči: „Gotovo je.“ Gledao sam svetla preko Dunava i nisam znao da li da se smejem ili da plačem, pa sam radio oboje, pod kapuljačom.\n\nOko mene ljudi su počeli da se grle, a ja sam stajao sa telefonom u ruci kao da držim nešto što može da se prospe. Odgovorio sam bratu jednim srcem i odmah se postideo, kao da je to premalo za ovakvo veče. Pa sam mu napisao: „Dolazim.“ Iako on živi u Berlinu.\n\nKad sam se vratio kući, mama je sedela u mraku i slušala kako [[frižider]] bruji. Rekla je da neće da pali televizor, da je čula sve što treba. Seo sam pored nje. Negde iza Fruške gore čula se daleka [[grmljavina]], a mama je rekla da tako grmi samo kad se menja vreme."
    },
    {
      id: "zvono", broj: 9, zvuk: "zvono", pise: "Ana P.",
      grad: "Novi Sad", kraj: "Detelinara", lat: 45.2617, lng: 19.8184,
      cuje: ["frižider", "sirena"],
      tekst: "Pekara u kojoj radim nalazi se u prizemlju zgrade od osam spratova u kojoj nijedan lift ne radi. Zvono iznad vrata je staro i promuklo, okačeno na savijenu žicu, pa svaki kupac uđe kao da se izvinjava. Gazda kaže da ga je kupio na buvljaku devedesetih, kad se u radnju ulazilo samo kad se baš moralo. Ja ga volim. Kad radiš noćnu smenu, zvono ti je jedini sat koji priča.\n\nTe nedelje došla sam u šest. Do devet su ulazili uobičajeni: taksista koji uzima dva bureka i jogurt za ženu, devojka iz teretane koja pita imamo li nešto bez brašna, deka iz trećeg ulaza koji svako veče kupi pola hleba i pita koliko košta, iako zna. Te večeri nije pitao. Rekao je samo: „Danas je važan dan, kćeri“, i otišao pre nego što sam stigla da mu vratim kusur.\n\nOko devet je počelo da se prazni. Na Detelinari se nedeljom uveče čuje sve: kako neko u dvorištu istresa tepih, kako deca vuku trotinet preko pločica, kako se negde ispod nas pali i gasi bojler. Slagala sam kifle u vitrinu i slušala radio koji gazda ostavlja na stanici sa narodnom muzikom, a ja ga, kad on ode, prebacim na vesti. Te večeri prebacila sam ga u pola devet i više ga nisam dirala.\n\nNa radiju su ponavljali brojeve. Procenti, izlaznost, preliminarni rezultati. Mama me je dvaput zvala da pita jesam li čula. Tata je u pozadini nešto dovikivao, ali nisam razabrala šta. Rekla sam da jesam, iako nisam razumela ništa osim da glas voditelja zvuči kao da ni on ne zna šta da radi sa rukama.\n\nU 21:33 zazvonilo je zvono i ušao je čovek bez kaputa. Bio je mokar od rose ili od znoja, nisam mogla da procenim, i disao je kao da je trčao od Futoške. Hteo je sve vekne koje imamo. „Za ljude ispred zgrade“, rekao je, i pokazao rukom negde iza sebe, ka parkingu na kome nikad nema nikoga. Nisam pitala koje ljude. Spakovala sam mu dvadeset dve vekne u tri kese i dodala sve kifle koje su ostale, besplatno. Ne znam ni danas zašto. Možda zato što mi se ruke nisu tresle samo od hladnoće.\n\nKad je izašao, zvono se još dugo ljuljalo. Ostala sam sama sa praznim rafovima i shvatila da je radio u međuvremenu utihnuo, ne zato što ga je neko ugasio, nego zato što voditelj prosto više nije ništa govorio. Nekoliko sekundi, možda deset, u eteru nije bilo ničega. Nikad nisam čula da radio tako ćuti.\n\nOnda je sa ulice krenulo. Prvo jedan glas, pa trube, pa ono što na Detelinari nikad ne čuješ u nedelju uveče: ljudi koji se dozivaju po imenu preko celog parkinga. Izašla sam na vrata, sa krpom u ruci. Čovek bez kaputa delio je hleb, a ljudi su ga lomili rukama i dodavali dalje, kao na nekoj slavi na kojoj niko nikoga ne poznaje.\n\nDeka iz trećeg ulaza stajao je kod klupe i plakao bez zvuka. Prišla sam da mu vratim kusur od ranije. Odmahnuo je rukom. „Zadrži“, rekao je, „za neki drugi dan.“\n\nDevojka iz teretane vratila se oko pola deset, u nečijoj jakni koja joj je bila prevelika. Pitala je imamo li još nešto. Nismo imali ništa. Dala sam joj kesu mrvica i komad pogače koju sam čuvala za sebe. Sela je na stepenik ispred vrata i jela polako, gledajući u telefon, pa u ljude, pa opet u telefon, kao da proverava da li je ovo ovde isto ono što tamo piše.\n\nTaksista se nije vratio, ali videla sam ga kako stoji kod svog auta na raskrsnici, sa otvorenim vratima, da mu se radio čuje do kraja ulice. Nije nikoga vozio. Kasnije mi je rekao da te noći posle deset nije naplatio nijednu vožnju, jer mu je bilo neprijatno da uzima pare od ljudi koji plaču.\n\nOko deset se vratila tišina, ali drugačija. Ne ona noćna, pekarska, u kojoj čekaš da prođe smena. Ova je bila kao soba posle slavlja: puna, topla, malo neuredna. Zatvorila sam vrata i krenula da brišem tezgu. U praznoj radnji čuo se samo [[frižider]] sa jogurtima, koji bruji isto već tri godine, i, negde daleko, [[sirena]] koja nikako nije prestajala, ni ka bolnici ni od bolnice, nego nekako ukrug, kao da ni ona nije znala kuda da krene.\n\nGazda je došao u ponoć, kao i uvek, da pokupi pazar. Gledao je u prazne rafove, pa u mene. Rekla sam mu da je bila gužva. Nije pitao kakva. Izbrojao je novac, odbio od moje plate dvadeset dve vekne i kifle, a onda se predomislio i vratio pare u kasu. „Pusti“, rekao je. „Neka bude na kuću.“\n\nKući sam išla pešice, preko Bulevara, iako je bilo hladno. Grad je bio budan kao za Novu godinu, samo bez vatrometa. Iz otvorenih prozora čulo se sve: televizori, smeh, neko je svirao harmoniku loše i ponosno. Na jednom balkonu dve žene sedele su u kaputima i pile čaj, ćuteći, kao da čuvaju nešto što bi moglo da pobegne ako se o tome glasno govori.\n\nKod zgrade sam stala i pogledala gore, u naš prozor. Mama je ostavila upaljeno svetlo u hodniku, kao kad sam bila mala i vraćala se sa rođendana. Popela sam se peške do sedmog sprata, jer lift, naravno, nije radio, i na svakom spratu iza nekih vrata čula se ista vest, malo ranije ili malo kasnije, kao eho koji se penje sa mnom. Na šestom spratu jedna komšinica otvorila je vrata i pitala me jesam li čula. Rekla sam da jesam. Ovog puta sam i razumela.\n\nNe znam da li ću se za deset godina sećati brojeva sa radija. Mislim da neću. Ali sećaću se težine one tri kese, i toga kako je zvono zazvonilo baš tada, ni sekund ranije, kao da je i ono znalo. Kad me neko bude pitao gde sam bila tog minuta, reći ću da sam bila tamo gde se deli hleb.\n\nSutradan, u ponedeljak, zvono je zazvonilo u šest i petnaest. Ušao je deka iz trećeg ulaza, uzeo pola hleba i pitao koliko košta. Rekla sam mu. Klimnuo je, kao da je sve u redu, i otišao. I bilo je, nekako. Zvono se ljuljalo još malo, pa stalo."
    },
    {
      id: "sirena", broj: 4, zvuk: "sirena", pise: "Luka D.",
      grad: "Novi Sad", kraj: "Telep", lat: 45.2380, lng: 19.8010,
      cuje: ["pištaljka"],
      tekst: "Sirena se prvo čula daleko, od Futoškog puta, pa sve bliže. Mi smo igrali fudbal na konzoli i niko nije skinuo pogled sa ekrana.\n\nU 21:33 smo ipak prekinuli igru. Na drugom ekranu, na telefonu, bio je čovek za govornicom, a sa ulice se čula jedna [[pištaljka]], pa deset, pa sto.\n\nSirena se vratila oko ponoći, ovog puta tiše. Utakmicu nikad nismo završili. Rezultat je i dalje 2:2."
    },
    {
      id: "pistaljka", broj: 1, zvuk: "pištaljka", pise: "Nina R.", link: "https://example.com",
      grad: "Beograd", kraj: "Slavija", lat: 44.8027, lng: 20.4665,
      cuje: ["aplauz", "sirena"],
      tekst: "Pištaljku nosim oko vrata već dve godine. Ne svira se u nju, u nju se diše.\n\nU 21:33 ceo trg je na sekund utihnuo, a onda je krenuo [[aplauz]] koji je trajao duže od svake pesme koju znam. Neko pored mene je plakao, neko je zvao mamu.\n\nDaleko, prema Mostarskoj petlji, čula se [[sirena]], i prvi put niko se nije okrenuo."
    },
    {
      id: "tramvaj", broj: 5, zvuk: "tramvaj", pise: "Stefan V.",
      grad: "Beograd", kraj: "Vračar", lat: 44.7980, lng: 20.4760,
      cuje: ["frižider"],
      tekst: "Sedeo sam u tramvaju koji je stajao nasred Bulevara već dvadeset minuta, jer niko nije mogao da prođe. Putnici su prestali da gledaju na sat. Jedna žena izvadila je pletivo. Dvojica srednjoškolaca delila su jedne slušalice i povremeno nešto uzvikivala, pa se izvinjavala svima, pa ponovo uzvikivala.\n\nNapolju su ljudi išli prugom kao trotoarom. Neko je kucnuo u prozor i mahnuo nam, kao da smo akvarijum. Vozačica je otvorila svoj prozorčić i zapalila cigaretu, iako se u tramvaju ne puši. Niko joj ništa nije rekao.\n\nU 21:33 vozačica je ugasila cigaretu, otvorila sva vrata i rekla kroz razglas: „Izađite, deco, danas niko ne ide nigde.“ Izašli smo svi. Izašla je i ona, ostavila tramvaj nasred pruge sa upaljenim svetlima i otišla u gužvu, kao da je ceo život čekala baš tu stanicu.\n\nŽena sa pletivom stala je pored mene i rekla da plete šal za unuka koji je u Kanadi. „Sad mogu da mu kažem da dođe“, rekla je, pa se zamislila. „Neće doći. Ali mogu da mu kažem.“\n\nPeške sam stigao do stana na Vračaru. Cimer je spavao sa slušalicama na ušima i ništa nije znao. Nisam hteo da ga budim. U kuhinji je bio samo [[frižider]], i mi smo se dugo gledali kao dva svedoka."
    },
    {
      id: "tisina", broj: 2, zvuk: "tišina", pise: "Iva K.",
      grad: "Pančevo", kraj: "", lat: 44.8708, lng: 20.6403,
      cuje: ["kiša"],
      tekst: "Moj deda ne čuje dobro, pa kod nas uvek vlada neka posebna tišina, puna titlova.\n\nU 21:33 deda je pročitao vest na dnu ekrana, skinuo naočare i rekao samo: „Doživeo sam.“ Ništa više.\n\nNapolju je počela [[kiša]]. Otvorila sam prozor da je čuje bar kao miris."
    },
    {
      id: "aplauz", broj: 6, zvuk: "aplauz", pise: "Teodora J.",
      grad: "Niš", kraj: "Medijana", lat: 43.3209, lng: 21.8958,
      cuje: ["lavež", "truba"],
      tekst: "Aplauz je na trgu počeo pre nego što je iko bilo šta zvanično rekao. Kao da su ruke znale pre glave.\n\nU 21:33 neko je sa bine rekao jednu rečenicu, a ja nisam čula nijednu reč. Samo [[trubu|truba]] sa nekog balkona i ljude koji se grle a ne poznaju se.\n\nKad sam se vratila na Medijanu, ulica je bila prazna. Jedino je komšijin pas pustio dug [[lavež]], kao da i on hoće da kaže svoje."
    },
    {
      id: "lavez", broj: 8, zvuk: "lavež", pise: "Vuk M.",
      grad: "Kragujevac", kraj: "", lat: 44.0128, lng: 20.9114,
      cuje: ["tišina"],
      tekst: "21:33.\nPas sa ulice ćuti —\nsamo [[tišina]]."
    },
    {
      id: "vatromet", broj: 10, zvuk: "vatromet", pise: "Sara L.",
      grad: "Subotica", kraj: "", lat: 46.1003, lng: 19.6656,
      cuje: ["aplauz", "zvono", "sat"],
      tekst: "Vatromet nad Suboticom ne liči ni na šta, jer se odbija od secesijskih fasada i vraća u boji.\n\nU 21.33 kazaljke velikog [[sata|sat]] na Gradskoj kući pokazivale su nešto drugo, jer kasne od leta. Ljudi ispod su pevali, a neko je, kao na koncertu, počeo [[aplauz]].\n\nKasnije je sa crkve zazvonilo [[zvono]]. Verovatno slučajno, ali te večeri niko nije hteo da veruje u slučajnosti."
    }
,
    {
      id: "dzezva", broj: 11, zvuk: "džezva", pise: "Amar H.",
      grad: "Novi Pazar", kraj: "", lat: 43.1390, lng: 20.5160,
      cuje: ["aplauz", "kiša"],
      tekst: "Džezva je na šporetu šištala treći put te večeri. Nana kaže da se kahva ne kuha kad se nešto čeka, ali te večeri smo svi nešto čekali.\n\nU 21:33 brat je ušao u kuhinju s telefonom u ruci i ništa nije rekao, samo ga je okrenuo prema nama. Iz avlije preko puta čuo se [[aplauz]], a onda je neko pustio muziku. Nana je skinula džezvu s vatre i prvi put te večeri sjela.\n\nVani je počela sitna [[kiša]]. Kahvu smo popili hladnu, i niko se nije bunio."
    },
    {
      id: "bura", broj: 12, zvuk: "bura", pise: "Lana B.",
      grad: "Rijeka", kraj: "Korzo", lat: 45.3265, lng: 14.4410,
      cuje: ["tišina", "zvono"],
      tekst: "Bura je cijelu večer udarala u prozore, kao da netko s Učke kuca da ga pustimo unutra. U kafiću na Korzu bilo nas je petero, a televizor je radio bez tona.\n\nU 21:33 konobar je pojačao ton. Netko je za šankom tiho rekao: „Eto.“ Zatim je nastala [[tišina]], ona gusta, riječka, u kojoj se čuju samo bura i nečija žličica u šalici.\n\nKad sam izašla na Korzo, s tornja je zazvonilo [[zvono]]. Vjerojatno slučajno. Bura je odnijela i to."
    }
  ],

  // gradovi: natpis na mapi i oblik u genitivu („Ostali zapisi iz Novog Sada“)
  gradovi: [
    { ime: "Novi Sad",   genitiv: "Novog Sada",  lat: 45.2860, lng: 19.8100 },
    { ime: "Beograd",    genitiv: "Beograda",    lat: 44.8280, lng: 20.4400 },
    { ime: "Pančevo",    genitiv: "Pančeva",     lat: 44.8550, lng: 20.6403 },
    { ime: "Kragujevac", genitiv: "Kragujevca",  lat: 43.9980, lng: 20.9114 },
    { ime: "Niš",        genitiv: "Niša",        lat: 43.3060, lng: 21.8958 },
    { ime: "Subotica",   genitiv: "Subotice",    lat: 46.0850, lng: 19.6656 },
    { ime: "Zrenjanin",  genitiv: "Zrenjanina",  lat: 45.3800, lng: 20.3900 },
    { ime: "Čačak",      genitiv: "Čačka",       lat: 43.8914, lng: 20.3497 },
    { ime: "Kraljevo",   genitiv: "Kraljeva",    lat: 43.7236, lng: 20.6873 },
    { ime: "Šabac",      genitiv: "Šapca",       lat: 44.7550, lng: 19.6900 },
    { ime: "Novi Pazar", genitiv: "Novog Pazara", lat: 43.1367, lng: 20.5122 },
    { ime: "Užice",      genitiv: "Užica",       lat: 43.8556, lng: 19.8425 },
    { ime: "Ljubljana",  genitiv: "Ljubljane",   lat: 46.0569, lng: 14.5058 },
    { ime: "Zagreb",     genitiv: "Zagreba",     lat: 45.8150, lng: 15.9819 },
    { ime: "Rijeka",     genitiv: "Rijeke",      lat: 45.3271, lng: 14.4422 },
    { ime: "Split",      genitiv: "Splita",      lat: 43.5081, lng: 16.4402 },
    { ime: "Osijek",     genitiv: "Osijeka",     lat: 45.5550, lng: 18.6955 },
    { ime: "Sarajevo",   genitiv: "Sarajeva",    lat: 43.8563, lng: 18.4131 },
    { ime: "Banja Luka", genitiv: "Banjaluke",   lat: 44.7722, lng: 17.1910 },
    { ime: "Mostar",     genitiv: "Mostara",     lat: 43.3438, lng: 17.8078 },
    { ime: "Podgorica",  genitiv: "Podgorice",   lat: 42.4304, lng: 19.2594 },
    { ime: "Priština",   genitiv: "Prištine",    lat: 42.6629, lng: 21.1655 },
    { ime: "Skoplje",    genitiv: "Skoplja",     lat: 41.9981, lng: 21.4254 },
    { ime: "Ohrid",      genitiv: "Ohrida",      lat: 41.1231, lng: 20.8016 },
    { ime: "Tirana",     genitiv: "Tirane",      lat: 41.3275, lng: 19.8187 },
    { ime: "Temišvar",   genitiv: "Temišvara",   lat: 45.7489, lng: 21.2087 },
    { ime: "Bukurešt",   genitiv: "Bukurešta",   lat: 44.4268, lng: 26.1025 },
    { ime: "Kluž",       genitiv: "Kluža",       lat: 46.7712, lng: 23.6236 },
    { ime: "Sofija",     genitiv: "Sofije",      lat: 42.6977, lng: 23.3219 },
    { ime: "Plovdiv",    genitiv: "Plovdiva",    lat: 42.1354, lng: 24.7453 },
    { ime: "Varna",      genitiv: "Varne",       lat: 43.2141, lng: 27.9147 },
    { ime: "Solun",      genitiv: "Soluna",      lat: 40.6401, lng: 22.9444 },
    { ime: "Atina",      genitiv: "Atine",       lat: 37.9838, lng: 23.7275 },
    { ime: "Budimpešta", genitiv: "Budimpešte",  lat: 47.4979, lng: 19.0402 },
    { ime: "Beč",        genitiv: "Beča",        lat: 48.2082, lng: 16.3738 }
  ]
};
