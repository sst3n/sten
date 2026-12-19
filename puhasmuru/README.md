# Puhas Muru: koerajäätmete koristus (Eesti)

Puhas Muru korjab püsitellimusega eramuaedadest koerte väljaheiteid.
Alustame Tallinnast ja Harjumaa eramurajoonidest.

- `index.html` on valmis eestikeelne koduleht. See koosneb ühest failist, ei vaja ehitamist
  ja sisaldab hinnakalkulaatorit.
- Allpool on käivitusplaan.

> Kontrolli enne avaldamist. Äriregistri otsing ei leidnud ettevõtet nimega
> „Puhas Muru”. Kontrolli nime ise uuesti [äriregistris](https://ariregister.rik.ee).
> Kontrolli ka, kas domeen **puhasmuru.ee** on vaba. Seda ei ole veel kontrollitud.
> Telefon, e-post ja registrikood on lehel praegu kohatäitjad. Asenda need
> faili `index.html` jaluses ja kontaktiplokis.

## Miks see äri

- Eestis peetakse palju koeri ning eramuid ja ridamaju on palju. Teenuse
  peamised kliendid on Harku, Saue, Viimsi, Rae ja Tallinna eramurajoonid.
- Püsiteenuse pakkujat praegu sisuliselt ei ole. Otsing ei leidnud ühtegi
  Eesti ettevõtet, mis seda teenust pakuks. Konkurendid on ainult
  üldised hoolduse ja koristuse firmad.
- Kevadkoristus on Eestis eriti hea pakkumine. Kui lumi märtsis–aprillis
  sulab, tuleb välja kogu talve jagu jäätmeid ja seda näevad kõik.
- Alustamiseks on vaja ainult autot, kühvlit, kotte ja desinfitseerimisvahendit.
  Esimene investeering jääb alla 300 €.

## Hinnad

Need on lehel olevad hinnad. Muuda neid failis `index.html`. Kalkulaatori
hinnad tulevad nimekirja `<option value>` väärtustest.

| Pakett | Hind kuus | Ühe külastuse hind |
| --- | --- | --- |
| Kord kahe nädala jooksul | 29 € | ~14,5 € |
| Kord nädalas | 39 € | ~9 € |
| Kaks korda nädalas | 69 € | ~8 € |
| Kevadkoristus (ühekordne) | alates 49 € | – |

Iga lisakoer maksab +8 € kuus. Aia eest suurusega 800–1500 m² lisandub
+10 € kuus. Desinfitseerimine maksab 15 €.

Tasuvus on lihtne arvutada. Ühele külastusele kulub 10–15 minutit. Kui
kliendid on samas piirkonnas, jõuab päevas **20–25 aeda**. Kord nädalas
paketiga tähendab see ~200 € päevas.

| Kliente | Käive kuus | Mida see tähendab |
| --- | --- | --- |
| 25 | ~1 000 € | lisasissetulek |
| 60 | ~2 400 € | täiskohaga töö |
| 120 | ~4 800 € | aeg palgata esimene töötaja |

**Kõige tähtsam on hoida kliendid kompaktses piirkonnas.** Kui 20 klienti on
samas linnaosas, teenid palju rohkem kui siis, kui 40 klienti on üle Harjumaa
laiali. Esimese aasta jooksul ära võta kliente väljastpoolt oma piirkonda.

## Käivitusplaan

### 1. nädal: vormista äri

1. **Vali ettevõtlusvorm.**
   - Lihtsaim algus on **ettevõtluskonto** LHV-s või Swedbankis. Sel juhul
     pole vaja raamatupidamist ja pank peab maksu kinni automaatselt (~20 %
     käibest). See sobib, kui teenindad eraisikuid.
   - **OÜ** asutatakse e-äriregistris. Osakapital võib olla 0,01 € ja
     riigilõiv on ~265 €. OÜ on vajalik, kui tahad esitada arveid
     korteriühistutele ja lasteaedadele, palgata töötajaid või kui käive on üle
     ~25 000 € aastas.
   - Mõlemal juhul kontrolli tänased määrad üle [EMTA](https://www.emta.ee) lehelt.
2. EMTAK-kood on **81.29** („Muu puhastustegevus”).
3. Käibemaksukohustuslaseks tuleb end registreerida siis, kui käive ületab
   40 000 € aastas. Enne seda lisa lehele märge „Hinnad on lõplikud”.
4. **Võta vastutuskindlustus** (~150–300 € aastas). See on vajalik juhuks, kui
   koer pääseb lahtisest väravast välja. Selline juhtum on selles äris
   suurim risk.
5. **Lahenda jäätmete käitlemine.** Eestis kuuluvad koerte väljaheited
   segaolmejäätmete hulka. Selleks on kaks võimalust:
   - Kliendi nõusolekul paned kinniseotud kotid kliendi enda konteinerisse.
     See on lihtsaim ja odavaim variant.
   - Viid kotid ise jäätmejaama või sõlmid jäätmevedajaga lepingu oma
     konteineri kohta.

   Küsi Keskkonnaametilt või KOV-ilt, kas oma jäätmete vedamiseks on vaja
   luba. Väikeste koguste puhul tavaliselt ei ole, aga kontrolli see üle.

### 2. nädal: varustus ja koduleht

- Ostukorvi läheb: jäätmetangid ja kühvel, labidas, ämber kaanega, tugevad
  kotid, kummikud, kindad ja desinfitseerimisvahend. Desinfitseerimisvahendiga
  pead jalanõud ja tööriistad pärast iga aeda puhtaks.
- Lisa autole kleebis logo ja telefoninumbriga. See on eramurajoonis
  kõige odavam reklaam.
- **Kodulehe avaldamine:**
  - Pane fail `index.html` tasuta üles Netlify, Cloudflare Pages või GitHub Pages
    teenusesse.
  - Ühenda domeen. `.ee` domeeni saab registreerida näiteks Zone'is või Veebimajutuses.
  - Praegu avab kontaktivorm kasutaja e-postiprogrammi. Kindlama
    tulemuse saamiseks tee tasuta [Formspree](https://formspree.io)
    konto ja asenda vormi `action` saadud aadressiga.

### 3.–4. nädal: esimesed kliendid

1. Tee **Google'i ettevõtteprofiil** („Koerajäätmete koristus Tallinn”).
   Palu igalt kliendilt arvustust.
2. Postita **Facebooki gruppidesse**. Sobivad koerte grupid, valdade grupid,
   eramurajoonide grupid (nt Peetri, Muraste, Haabneeme) ja
   „Lemmikloomad Eestis”.
3. **Jaga flaiereid postkastidesse** valitud tänavatel, aga ainult sinna, kus on
   näha koeri ja aedu. Pakkumine: *„Esimene külastus tasuta”*.
4. **Tee koostööd** loomakliinikute, koerte trimmerite, koerakoolide ja
   koerahoidjatega. Nemad soovitavad sind ja sina soovitad neid.
5. **Kevadkampaania (märts–aprill):** vahetult enne lume sulamist käivita
   reklaam „Lumi sulas – mis nüüd?”. See on aasta suurim kliendivoog.
   Püüa iga kevadkoristuse klient muuta püsikliendiks ja paku selleks esimest
   püsikuud −50 %.

### Talv

Detsembrist veebruarini on lund palju ja töö pole võimalik. Selleks on kaks võimalust:

- Lase klientidel teenus tasuta pausile panna. Need kliendid tulevad kevadel
  automaatselt tagasi.
- Võta talvel lisatööna lumekoristus samadelt klientidelt. Siis töötab sama
  marsruut aasta läbi.

## Kasvuplaan

- **Korteriühistud, lasteaiad ja koerte jalutusalad.** Nende teenindamiseks on
  vaja OÜ-d ja arveid. Lepingud on suuremad ja kestavad kauem.
- **Lisateenused:** muru desinfitseerimine, lõhnaeemaldus, kevadine
  tuhlimine. Samuti koerajalutus, sest selle järele on Eestis üha suurem
  vajadus.
- **Laienemine:** Tartu (Tähtvere, Ropka), seejärel Pärnu.
- **Litsents või frantsiis:** kui süsteem töötab, saab sama brändi müüa
  partneritele teistes linnades.
