/*
  PRIMER-PODACI ZA ADMIN (samo za prototip)
  Objavljene priče su one iz podaci/atlas.js. Ovde su još:
  priče na čekanju, odbijene priče i trenutne rezervacije naslova.

  Na serveru će ovo biti JSON fajlovi u folderima
    na-cekanju/  odobreno/  odbijeno/  i  rezerve.json
  a oblik jedne priče biće isti kao ovde.

  Dodatna polja (vidi ih samo urednik):
  primljeno  — kad je priča poslata
  izmenjeno  — kad ju je urednik poslednji put izmenio
  objavljeno — kad je objavljena
  beleska    — beleška urednika, ne vidi se na sajtu
*/
window.ADMIN_PRIMER = {
  na_cekanju: [
    {
      id: "n13", zvuk: "truba", pise: "Milica T.",
      grad: "Niš", kraj: "Pantelej", lat: 43.3302, lng: 21.9216,
      cuje: ["aplauz"], primljeno: "2026-12-11T22:14",
      tekst: "Komšija sa trećeg sprata svira trubu samo za slave i sahrane. Tako bar kaže moja baba, koja zna sve što se dešava u ulazu, i ponešto što se nije desilo.\n\nU 21:33 prvo se sa ulice čuo [[aplauz]], kratak i neodlučan, kao kad publika nije sigurna da je koncert gotov. Onda je komšija otvorio prozor i zasvirao. Nije to bila nijedna pesma koju znam. Više je ličilo na nekoga ko pokušava da se seti melodije, pa odustaje, pa opet pokušava.\n\nBaba je ustala sa kauča, prišla prozoru i rekla: „Nije ni slava ni sahrana.“ Pa je ostala da sluša do kraja."
    },
    {
      id: "n14", zvuk: "grmljavina", pise: "Ivana D.",
      grad: "Sremski Karlovci", kraj: "", lat: 45.2027, lng: 19.9340,
      cuje: ["kiša"], primljeno: "2026-12-12T09:40",
      tekst: "Sedela sam u kuhinji kod tetke u Karlovcima i ljuštila orahe za kolače koje niko neće jesti. Televizor je bio uključen bez tona, jer tetka ne podnosi glas voditelja, ali voli da mu gleda kravatu.\n\nNegde iznad Fruške gore grmelo je ceo sat, dugo i tupo, kao da neko pomera nameštaj u stanu iznad nas. Kad je u 21:33 voditelj skinuo naočare i protrljao oči, tetka je rekla: „E, sad će.“ I baš tada je udarila prava [[kiša]], ona koja dobuje po limu i ne prestaje.\n\nNisam znala šta je tetka mislila, grom ili vest. Nisam ni pitala. Ljuštile smo orahe dalje, a ljuske su pucale jedna za drugom."
    },
    {
      id: "n15", zvuk: "sat", pise: "Petra", link: "https://instagram.com/petra.pise",
      grad: "Beograd", kraj: "Zemun", lat: 44.8430, lng: 20.4090,
      cuje: ["vatromet", "tišina"], primljeno: "2026-12-12T18:03",
      tekst: "Na zidu u dedinoj kući u Zemunu visi sat koji je deda doneo iz Nemačke sedamdeset i neke. Kasni tačno sedam minuta, već pola veka. Niko ga ne pomera, jer bi to, kaže deda, bilo nepošteno prema satu.\n\nZato je kod nas sve stiglo malo kasnije. Kad je na telefonu bilo 21:33, sat na zidu je pokazivao 21:26, i deda je mislio da ima vremena za još jednu rakiju pre vesti. Napolju je već počeo [[vatromet]], a u sobi je bila ona dedina [[tišina]], gusta, iz koje se ne izlazi dok on ne progovori.\n\nU 21:40 po zidnom satu deda je rekao: „Eto.“ I ništa više."
    },
    {
      id: "n16", zvuk: "radio", pise: "M.",
      grad: "Kraljevo", kraj: "", lat: 43.7238, lng: 20.6873,
      cuje: ["zvono"], primljeno: "2026-12-12T23:51",
      tekst: "Radio u autu je hvatao samo jednu stanicu, onu na kojoj puštaju narodnjake. Vozili smo se od Kraljeva ka Mataruškoj Banji i niko nije hteo da ga ugasi, iz inata.\n\nU 21:33 pesma je prekinuta. Voditeljka je pročitala vest glasom kao da čita vremensku prognozu, a onda je, bez pauze, pustila sledeću pesmu. Otac je skrenuo na makadam i zaustavio auto.\n\nSedeli smo u mraku i slušali tu pesmu do kraja. Nikad je pre toga nisam čuo, a sada je znam napamet."
    }
  ],
  odbijeno: [
    {
      id: "n11", zvuk: "petarda", pise: "Brzi krediti", link: "https://example.com/krediti",
      grad: "Beograd", kraj: "", lat: 44.8125, lng: 20.4612,
      cuje: ["tišina"], primljeno: "2026-12-09T03:12", izmenjeno: "2026-12-09T10:05",
      beleska: "Reklama.",
      tekst: "Najpovoljniji krediti bez papirologije! Odobrenje za 24 sata. Pozovite odmah, akcija traje do kraja meseca."
    },
    {
      id: "n12", zvuk: "voz", pise: "test",
      grad: "Novi Sad", kraj: "", lat: 45.2550, lng: 19.8450,
      cuje: ["kiša"], primljeno: "2026-12-10T14:22", izmenjeno: "2026-12-10T15:00",
      beleska: "Proba forme na času.",
      tekst: "proba da li radi forma 21:33 kiša proba proba"
    }
  ],
  // rezervacije naslova: koliko minuta je još ostalo (u prototipu se računa od trenutka otvaranja)
  rezerve: [
    { zvuk: "harmonika", minuta: 47 },
    { zvuk: "golub", minuta: 112 }
  ]
};
