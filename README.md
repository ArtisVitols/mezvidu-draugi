# 🌲 Mežvidu Draugi 🦊

Kopīga 3D piedzīvojumu spēle telefona pārlūkam līdz 4 draugiem. Viss latviski.

▶️ **Spēlēt:** https://artisvitols.github.io/mezvidu-draugi/

Pašreizējā versija: **2.7.0** (redzama sākuma ekrānā un ☰ izvēlnē). Izmaiņas: [CHANGELOG.md](CHANGELOG.md).

[Grafikas izstrādes žurnāls un dizaina vadlīnijas (angļu valodā)](DESIGN.md)

## Kā spēlēt
1. Atver spēles saiti telefonā (vislabāk guļus).
2. Ieraksti vārdu un izvēlies dzīvnieku (lācis, lapsa, zaķis, kaķis, cūciņa, suns, varde, pīle) un krāsas.
3. Izvēlies **spēli** (turpināt kādu no iepriekšējām vai „🆕 Jauna spēle visiem”) un spied **Izveidot istabu** — tu kļūsti par saimnieku un saņem 5 burtu kodu. Pogā 👥 ir „Dalīties ar saiti”.
4. Draugi ieraksta kodu un spiež **Pievienoties** (vai vienkārši atver saiti).
5. **Spēlēt vienam** darbojas arī bez interneta.

**Izvēlne ☰:** 📖 pamācība, ⚙️ iestatījumi (pilnekrāns, grafika), soma, uzdevumi, dārzs, istaba, karte, spēles, saglabāt un iziet.
🔊 Skaņas: soļi, putni, vējš, ūdens, uguns, dzinēji, darbu un balvu skaņas (CC0, sk. `assets/snd/LICENSE.txt`).

🗣️ Balsis: dzīvnieki runā latviski — takas draugi, tirgus pārdevēji, autobusa šoferis kaķis Kārlis un sacīkšu atpakaļskaitīšana. Skaļumu (arī atsevišķi balsīm un efektiem) un balsis var mainīt ⚙️ Iestatījumos (balsis — Microsoft neironu balsis Everita un Nils, sk. `assets/voice/LICENSE.txt`).
🔌 Ja savienojums uz brīdi pārtrūkst (piem. saimnieks samazina spēli), draugi paši pieslēdzas atpakaļ. Draugu un transporta kustība ir vienmērīga arī lēnākos telefonos.
🔁 Sākot piedzīvojumu no jauna, bebrs atkal būvē tiltu un roņa laiva atgriežas jūrā.
🐾 Mājdzīvnieks brauc tev līdzi visos transportos — mašīnā, velosipēdā, ragavās, autobusā, kartingā un pacēlājā.

**Vadība:** kreisā ekrāna puse — kursorsvira, labā puse — kamera (2 pirksti — tuvināt), ⤒ — lēkt, dzeltenā poga — darbība.
**Braucot** (kartings, mašīna, sniega motocikls): kreisajā pusē ⛽ gāze un 🛑 bremze, labajā ◀ ▶ stūre.
📲 Padoms Android telefonā: pārlūka izvēlnē „Pievienot sākuma ekrānam” — tad spēle atveras pilnekrānā bez paziņojuma apakšā.
Datorā: WASD / bultiņas, atstarpe, E, peles vilkšana.

## Jaunā Mežvidu sēta
![Dārza mājiņa un vējdzirnavas](docs/garden/high-house.jpg)

[Skats no krustojuma](docs/garden/high-start.jpg) · [Dārza vārti](docs/garden/high-gate.jpg) · [Mājiņas lievenis](docs/garden/high-porch.jpg)

Pie mājiņu logiem zied puķes, virs lieveņa deg lukturis, un līdz durvīm ved laukakmeņu taka. Pie krustojuma meklē laternas un tālumā vējdzirnavu spārnus. Gar žogiem aug bērzi un ozoli, pļavā zied pīpenes un lupīnas, virs zāles lidinās tauriņi, bet no dārza uz mājiņu ved iemīta taciņa. Uzartā zemē redzamas vagas. Aplaistītās dobes ir tumšākas.

Telefonā sadaļā **Iestatījumi → Grafika** izvēlies **Auto**, lai spēle pielāgotos ierīces ātrumam. **Augsta** rāda vairāk zāles un detalizētākas ēnas. **Viszemākā** izslēdz dinamiskās ēnas. Savu iepriekšējo spēli vari turpināt.

## Ko var darīt
- 🌸 Mežvidu sētā gar alejām zied puķes. Meklē savus vārtus zem vīteņiem un koka mājiņu ar sarkanu dakstiņu jumtu.
- 🧸 Jauns, rotaļlietām līdzīgs izskats (1.37.0): visi tēli, dzīvnieki, transports, tirgus, sētas ēkas, augi un rotājumi pārveidoti — mīkstākas formas, augi šūpojas vējā, spēle telefonā zīmē ātrāk
- 🍄 Lasīt baravikas un gailenes mežā (sarkanās mušmires ir indīgas!)
- 🤝 Nedēļas kopīgais mērķis — katru pirmdienu jauns (sēnes, zivis, ogas, raža, dzīvnieki, sacīkstes); skaitās visu draugu darbi, progress saglabājas
- 🏡 **Sēta** (centrā): krustojuma 4 stūros 4 vienādas iežogotas sētas — katram draugam sava. Katrā sētā: dārzs 20 × 20 lauciņi,
  koka dārza mājiņa ar lieveni (var ieiet — iekšā galds, plaukts, paklājs), stikla siltumnīca ar tomātu dobēm un pagalms rotājumiem.
  Ceļi pie sētām taisni, tālāk līkumoti ar bērzu rindām; apkārt pļava un mežs.
  - 🪓 Nocērt kokus, ⛏️ novāc akmeņus, ⛏️ uzar 2,5 m lauciņus (līdz 400), 🌱 sēj, 💧 aplaisti, 🧺 novāc ražu un pārdod tirgū
  - 🌱 **Dārznieka līmenis** (poga 🌱 augšā): ⭐ par ražu, augļiem, uzaršanu un koku/akmeņu novākšanu. Ar katru līmeni — monētas un jaunas sēklas
    (sākumā burkāni, redīsi, kartupeļi; 24 līmeņi — 24. līmenī zvaigžņu auglis). Dārzs sākas 6 × 4 lauciņos pie vārtiem (iezīmēts ar virvi) un, augot līmenim, to var
    paplašināt par monētām līdz 20 × 20. Ilgāk augošas kultūras nes daudz vairāk.
  - 🌾 39 kultūras: redīsi, burkāni, spināti, auzas, salāti, kartupeļi, sīpoli, ķiploki, kvieši, zirņi, tulpes, tomāti, pupas, zemenes, bietes, kāposti, brokoļi, gurķi, kabači, saulgriezes, rabarberi, ķirbji, kukurūza, paprika, melones, arbūzi, lavanda, sparģeļi, baklažāni, rozes, ananāsi, zemesrieksti, čili pipari, magones, vīnogas, zelta burkāni, milzu ķirbji, varavīksnes ziedi, zvaigžņu augļi — dārgākās aug ilgāk (līdz 8 stundām), bet nes vairāk
  - 🌳 Augļu koki (ābele, bumbiere, ķirsis, plūme, aprikoze, persiks, valrieksts, citronkoks, apelsīnkoks, zelta ābele): iestādi stādu, tas izaug un tad atkal un atkal dod augļus
  - 🤲 Rotājumus savā sētā var pacelt, pārnest un novietot jebkur
  - Blakus lauciņi ar to pašu kultūru saaug vienā vienmērīgā laukā; dažādām kultūrām starp lauciņiem paliek sprauga
  - ⏰ Augi aug pēc pulksteņa — arī tad, kad spēle aizvērta
  - 👥 Draugu sētās var aiziet ciemos (👥 poga → „Ciemos”) un aplaistīt viņu dārzus
  - Visas 4 sētas ir vienādas (pagrieztas), tāpēc tavs dārzs paliek tāds pats, lai kurā sētā istabā tevi ieliek
  - 🪧 Abos sētas vārtos arkā karājas koka dēlis ar īpašnieka vārdu; krustojumā koka ceļa rādītājs, un katrā ceļā 100 m no krustojuma
    brūna ceļa zīme, kas rāda, kurp ceļš ved (otrā pusē — atpakaļ uz sētu)
- 🧺 Tirgus meža ciemata vidū: bruģēts laukums ar aku, ap to 5 koka tirgus būdas ar svītrainiem jumtiem, izkārtnēm un karodziņu virtenēm — Ūdrs Ojārs (sēklas, augļu koku stādi, makšķere), Āpsis Arnolds (uzpērk ražu, augļus, zivis, ogas), Pūce Paula (cepures, drēbes, kartinga krāsas), Suns Sprīdis (mājdzīvnieki), Lapsa Liene (dārza rotājumi); Bebrs Bruno lēnām stumj saldējuma ratiņus ap aku (kad pērc, viņš apstājas), velosipēdu statīvs ar 4 velosipēdiem. Ap tirgu — apļveida ceļš ar autobusa pieturu, aiz tā guļbūves.
  Katrai precei savs attēls.
- 🪙 Vēlēšanās aka ciemata vidū: iemet 5🪙 — dažreiz izkrīt kaut kas jauks
- 👕 Drēbes: krekli, brilles, kaklarotas, mugursoma, apmetnis, spārni, zābaki, kedas un cepures. 🎒 Somā redzams tavs tēls ar drēbēm un visas lietas režģī.
- 🎁 Lietas un monētas var uzdāvināt draugiem (somā)
- 🎣 Makšķerēšana ezeros: kad pludiņš raustās — „VILKT!”. Raudas, asari, līdakas, karpas, rets sams un zelta zivtiņa (no laipas ķeras labāk). Katrai zivij savs garums un svars — lielāka maksā vairāk
- 🫐 Ogas: mellenes mežā, avenes meža malās, dzērvenes purvā
- 🐾 Mājdzīvnieki, kas skrien līdzi (un ielec mašīnā!): ezītis, zaķēns, vāverīte, mežacūciņa, stirnēns
- 🏡 Dārza rotājumi: rūķis, puķu pods, putnu būrītis, soliņš, laterna, putnubiedēklis, Latvijas karogs, strūklaka — tos redz arī draugi
- 🗺️ Īpašās vietas: 🗼 skatu tornis (no tā kartē redz visas zvaigznes), ⛺ ugunskura vieta (tur var izcept sēnes), 🐸 purvs, 🏰 pilsdrupas, 🎣 makšķernieku laipa
- 💰 Dārgumu medības: savāc 3 kartes gabalus un atver lādi pilsdrupās (+150🪙 un bruņinieka ķivere)
- 🎲 Ķeramais un paslēpes ar draugiem
- 🏎️ **Sacīkšu trase** (rietumos): ~1,6 km aplis ar diviem tuneļiem cauri pakalniem un turbo bultām — 2 apļu sacīkstes ar draugiem un robotiem. Trasei abās pusēs barjeras (riepas, koka žogs, siena ķīpas) — ar kartu nevar aizbraukt no trases un apmaldīties. Ceļš no sētas ir līdzens un beidzas grants stāvlaukumā ar zilu „P” zīmi un 2 velosipēdiem; blakus spīdošs START aplis (sēsties kartā) un goda pjedestāls 1.–3. vietai.
- 🚌 **Autobuss**: divi zili autobusi (vada kaķis Kārlis, maršruts Nr. 1; otrais pusapli aiz pirmā) brauc pa lielu apli: ❄️ Ziemas laukums → 🏡 sēta → 🏁 sacīkšu trase → 🏡 sēta → 🛒 Mežvidu tirgus → 🏡 sēta → atpakaļ uz Ziemu. Katrā galā ir apļveida ceļš, ko autobuss apbrauc (neapgriežas uz vietas), un brauc atpakaļ pa labo ceļa pusi. Līkumos tas brauc lēnāk. Iekāpt un izkāpt var tikai pieturās 🚏 (Ziemas laukums, Sēta — ziemeļi, Sēta — rietumi, Sacīkšu trase, Sēta — austrumi, Mežvidu tirgus; sētā nojumes abās ceļa pusēs); brauciens maksā 2🪙. Pieturā redzams, pēc cik ilga laika atbrauks autobuss, bet autobusā — nākamā pietura.
- 🦌 Meža dzīvnieki: stirnas, zaķi, eži, mežacūkas, vāveres, stārķi — tos var paglaudīt
- 🧭 5 zemes (katra 630 × 630 m, dienvidu zeme 2× garāka): 🏡 sēta centrā, 🌲 Mežvidu mežs austrumos (ciems ar tirgu, sēnes, ogas, dzīvnieki, īpašās vietas), 🏁 sacīkšu trase rietumos, ❄️ Ziemas zeme ziemeļos, 🧭 Piedzīvojumu mežs dienvidos. No sētas uz katru zemi ved grants ceļš — pa tiem var braukt ar 🚙 mašīnu (arī uz citu zemi, līdz 4 draugiem vienā mašīnā) vai 🚲 velosipēdu. Sētas krustojumā stāv 2 mašīnas, pie katras sētas vārtiem velosipēds un vēl 4 velosipēdi meža tirgū un 2 trases stāvlaukumā — katrs ir viens vienīgs, ar to var braukt ikviens, un tas paliek tur, kur atstāts. Ziemas zemē ir 🛷 sniega motocikls un liels slēpošanas kalns.
  Pār robežu var pāriet jebkurā vietā, kur aiz tās ir cita zeme (robežu iezīmē sarkanbalti stabiņi, ārējās malās — žogs)
- 🐞 **Kļūdas vieta** (☰ izvēlnē): redzi kļūdu? Saglabā vietu — tiek pierakstīts, kur stāv visi spēlētāji un cik tālu ir taka. Nokopē aprakstu un aizsūti; pēc labojuma istabas saimnieks nospiež "▶ Turpināt no šejienes", un visi atgriežas tieši tur pat.
- 🧭 **Piedzīvojumu mežs** (uz dienvidiem, 630 × 1260 m — 2× lielāks par citām zemēm): biezs mežs un kalni ar čūskveida taku no sētas līdz jūrai — kalnos taka iet pa aizām starp stāvām klinšu kraujām; meža draugi stāv līdzenās pļavās.
  Pa ceļam satiec 7 meža draugus, kas stāv uz divām kājām un lūdz palīdzību — uzdevumi ir visai komandai kopā, un nākamais draugs dod uzdevumu tikai tad, kad iepriekšējais izpildīts:
  🐻 Lācis Brunis — sanest 8 malkas pagales šķūnītī · 🐿️ Vāverīte Čiekuriņa — salasīt 12 riekstus · 🦔 Ezītis Adatiņš — ienest 8 ābolus grozā ·
  🐱 Kaķis Murris pie dīķa — katram iedod makšķeri: makšķerējiet krastā, noķerto zivi nesiet uz grozu un nāciet atpakaļ, kopā 10 zivis ·
  🦫 Bebrs Dambītis — atnest 6 dēļus, lai uzbūvētu tiltu pāri strautam (bez tilta pāri netiek!) · 🦊 Lapsa Smilga pludmalē — salasīt 10 gliemežvākus ·
  🦭 Ronis Viļņuks — vētra aiznesa viņa laivu jūrā: aizpeldi līdz tai, iekāp un atbrauc uz piestātni starp bojām. Pēc tam 🚣 laiva ir brīva — brauc ar to pa jūru, cik gribi (draugs var braukt līdzi).
  ➡️ Kad uzdevums izpildīts, zaļa bulta virs takas rāda ceļu pie nākamā drauga.
  Runā ar draugu (dzeltenā poga „💬”), spied „🤝 Palīdzēsim!”, nes priekšmetus pa vienam. Par katru uzdevumu katram, kas ir šajā zemē, 🪙 un ⭐; visas takas beigās — ⚓ Jūrnieka cepure (tikai šeit). Progress redzams augšā joslā, uz kartes un burbulī virs drauga galvas. Pēc tam piedzīvojumu var sākt no jauna.
  ❌ Uzmanību: ja pēc uzdevuma pieņemšanas visi aiziet prom no uzdevuma vietas, uzdevums neizdodas un jāsāk no jauna.
  Taka nav visur vienāda — posmi ar savu mežu: 🌳 jauktais mežs, 🌿 bērzu birzs, 🌲 egļu biezoknis, 🌳 veco ozolu birzs, 🐸 purvs ar koka laipu un ūdens acīm, 🦫 bebru strauts (līkumo kā čūska, ar niedrēm, ūdensrozēm un bebru mītni), 🌲 priežu sils ar viršiem un 🏖️ jūrmala. Kalnos — ⛰️ klinšu tunelis ar laternām.
  🚧 Uz takas ir šķēršļi — 🌲 nogāzti koki, 🪨 akmeņu nogruvums tuneļa priekšā, 🌿 ērkšķu biezoknis. Lai tiktu tālāk, tie jānovāc kopā: stāvi pie šķēršļa un spied dzelteno pogu (🪓 zāģēt, ⛏️ skaldīt, ✂️ griezt) — sitieni saskaitās visiem. Sākot piedzīvojumu no jauna, šķēršļi atkal ir vietā.
  🐸 Mežā dzīvo dzīvnieki: vardes kurkst un lec ūdenī, pīles peld pa strautu, zaķi un stirnas ganās (un aizbēg, ja pienāc tuvu), stārķi brien pa purvu, pļavās lido tauriņi.
- ❄️ **Ziemas zeme** (uz ziemeļiem): sniegs, sniegputenis, sniegotas egles, guļbaļķu namiņš, Ziemassvētku egle, sniegavīri un ziemeļbrieži.
  Tēlam automātiski ir ziemas cepure, dūraiņi un plīvojoša šalle.
  - ⛷️ Liels slēpošanas kalns (~157 m augsts, ~330 m garš nobrauciens): brauc ar krēslu pacēlāju augšā un slēpo lejā (kursorsvira — stūrēt, uz leju — bremzēt, ⤒ — lēkt). Slēpot var visi kopā, un trasē slalomā brauc arī citi slēpotāji — zaķis, lapsa, kaķis un suns.
  - ❄️ Sniega piku kauja: laukumā ar sniega vaļņiem met pikas draugiem vai sniegavīru mērķiem (dzeltenā poga „Mest piku”).
- 🗺️ Minikarte griežas līdzi tev (bulta vienmēr uz augšu, N — ziemeļi). Pieskaries tai — liela tavas zemes karte ar visiem spēlētājiem un transportu; „🧭 Visas zemes” — visa pasaule
- 🌲 Dabiska pasaule: egļu, priežu, bērzu un ozolu meži, kas šūpojas vējā, pļavas ar ziediem, ezeri ar niedrēm un ūdensrozēm, guļbūvju ciemats
- ⭐ 15 zelta zvaigznes paslēptas kalnu virsotnēs
- 📜 Uzdevumi ar balvām

## Saglabāšana
Katra spēlētāja progress (monētas, soma, sētas lauks, koki, zvaigznes, uzdevumi, cepures un drēbes, mājdzīvnieki, rotājumi, zivis, atklātās vietas, kartes gabali, nedēļas mērķis, labākais aplis, zeme un vieta tajā) tiek saglabāts
**tā telefona pārlūkā** zem spēlētāja vārda — ik pēc 5 sekundēm un aizverot spēli. Nākamreiz ieraksti to pašu vārdu.
Pasaule visiem ir viena un tā pati, tāpēc nav svarīgi, kurš ir saimnieks: katrs atnāk ar savu progresu un savu dārzu.
Saimnieka telefons glabā tikai to, kur stāv kopīgās mašīnas.

**Vairākas spēles (1.28.0).** Katram spēlētājam ir atsevišķs saglabājums katrai spēlei. Saimnieks, veidojot istabu, izvēlas,
kuru spēli spēlēs: turpināt kādu iepriekšējo vai sākt **🆕 Jaunu spēli visiem** (ar nosaukumu un izvēli, ko paturēt:
👕 drēbes, cepures, mājdzīvniekus un kartus — pēc noklusējuma jā; 🌷 dārza rotājumus; 🪙 monētas). Katrs draugs, pievienojoties,
automātiski ielādē savu progresu tieši šai spēlei (ja tajā vēl nav spēlējis — sāk no sākuma). Vecās spēles nekad netiek izdzēstas —
tās var turpināt vēlāk. Spēles nosaukums un kods (#XXXX) redzams pogā 👥. Saglabājumi pirms 1.28.0 ir „Pirmā spēle”.

## Tehniski
- Tīrs HTML + JavaScript, [three.js](https://threejs.org) 3D grafikai, [PeerJS](https://peerjs.com) (WebRTC) tiešiem savienojumiem.
- Nav sava servera: saimnieka telefons ir „serveris”. PeerJS bezmaksas serviss palīdz tikai savienoties.
- Pasaule ģenerēta procedurāli no fiksētas sēklas (`WORLD_SEED`), tāpēc tā katram ir vienāda. 3D modeļi tiek uzbūvēti kodā; zemei, asfaltam un akmeņiem ir foto faktūras (`assets/tex`, ~2,6 MB).
- Versija: `js/version.js`; jaunu versiju iestata ar `node tools/bump-version.mjs X.Y.Z`.

### Publicēšana GitHub Pages
Repozitorijā: **Settings → Pages → Deploy from a branch → `main` / root**. Saite būs
`https://<lietotājs>.github.io/<repozitorijs>/`.

### Lokāli
```
python3 -m http.server 8000
```
un atver `http://localhost:8000`.

### Grafika
☰ izvēlnē ir poga **„🎨 Grafika”**: **Auto** (noklusējums) / Augsta / Vidēja / Zema / Viszemākā.
- **Augsta** — foto faktūras, ūdens atspulgi, mīkstas ēnas, krāsu korekcija, augstāka izšķirtspēja;
- **Vidēja** — foto faktūras un ēnas, bez atspulgiem un pēcapstrādes;
- **Zema** — vienkāršas krāsas, asas ēnas, retāka zāle, mazāks redzamības attālums;
- **Viszemākā** — asa bilde (pilna izšķirtspēja), bet bez ēnām, zāle tikai tuvumā, mazāk sīku detaļu, īsāks redzamības attālums — vājākajiem telefoniem.
  Ja telefons arī tad nevelk, Auto nedaudz samazina izšķirtspēju (ne vairāk kā līdz 85 %) un, kad kļūst ātrāk, atkal palielina.

**Auto** mēra, cik kadru sekundē telefons zīmē: ja spēle raustās, grafika kļūst vienkāršāka; ja telefons
ilgi tiek galā viegli, tā tiek uzlabota (līdz Augstai). Ja augstākais līmenis tomēr ir par smagu, Auto atgriežas zemāk un
to pašu mēģina vēlreiz pēc 30 s (tad pēc 1, 2, … līdz 5 min). Atrastais līmenis tiek atcerēts nākamajai reizei.
Grafika mainās uzreiz, bez pārlādes.
Faktūras un debesu attēls — [Poly Haven](https://polyhaven.com) (CC0), mapē `assets/`.

📊 Izvēlnē ☰ var ieslēgt **Ātruma mērītāju** — ekrāna augšā redzams fps, zīmēšanas izsaukumi un trijstūri (noder, lai salīdzinātu grafikas līmeņus savā telefonā).

### Zināmie ierobežojumi
- Ja saimnieks aizver spēli vai telefons aizmieg, istaba beidzas (pārējo progress saglabājas).
- Dažos mobilajos tīklos WebRTC savienojums var neizdoties — vislabāk visiem būt vienā Wi-Fi.
