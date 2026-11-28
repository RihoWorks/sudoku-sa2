# Sudoku uurimislogi

Uurime, kas Sudoku alternatiivne matemaatiline kuju aitab osaliselt täidetud ülesandes kandidaate välistada, lahendit leida või otsingut vähendada. Sissekanded on vanimast uusimani. Iga katse juurde jäävad algne hüpotees, metoodika, tulemused, interpretatsioon, otsused, lahtised küsimused ja kordamiseks vajalikud andmed. Hilisem korduskatse või parandatud järeldus saab oma kuupäevaga sissekande ja viite varasemale katsele.

## 2026-11-28 · 01 · Uurimisküsimus ja meetodite valik

Lähteidee tuli SVM-i kernelimeetodist. Kas kõrgemamõõtmeline esitus võib tuua esile omaduse, mis aitab leida tundmatut Sudoku lahendit? Valisime ühise lähtepunktina binaarse tensori \(x_{ijk}\), kus komponent märgib sümboli \(k\) esinemist lahtris \((i,j)\). Lahtri-, rea-, veeru- ja plokireeglid on selles esituses lineaarsed summatingimused.

Arutelus eristus kaks hüpoteesi. Täislaua korrektsust saab hinnata veaga \(\|Ax-b\|^2\), mis on lineaarne tunnustes \(x_i\) ja \(x_i x_j\). Sellise eraldaja olemasolu jätab lahtiseks, kuidas leida nullveaga binaarne laud. LP-relaksatsioon annab teise, otseselt kontrollitava küsimuse. Kui etteantud väärtused määravad ainsa diskreetse lahendi, kas lineaarsed summatingimused sunnivad kõiki muutujaid selle lahendi väärtustele?

### Seos varasema tööga

- Binaarne täisarvuline mudel on varem avaldatud. Täpse lahendaja võrdlusbaasiks sobib täpne kate ja Algorithm X. [Bartlett jt](https://langvillea.people.charleston.edu/sudoku5.pdf) · [Knuth](https://arxiv.org/abs/cs/0011047)
- Sama lahendihulgaga SAT-kodeeringud võivad ühikpropagatsiooniga anda erinevaid järeldusi. [Lynce ja Ouaknine](https://sat.inesc-id.pt/~ines/publications/aimath06.pdf)
- Sudoku jaoks on uuritud nii Douglas–Rachfordi projektsioone binaarsel tensoril kui ka lineaarsüsteemi spektrit ja murdarvulist täiendamist. [Aragón Artacho jt](https://www.math.bas.bg/serdica/2013/2013-313-330.pdf) · [Dukes ja Nimegeers](https://numdam.org/articles/10.5802/alco.375/)
- 4 × 4 täislaudade teadaolevad sümmeetriaorbiidid suurustega 96 ja 192 võimaldavad vähendada ammendava katse kordustööd. Üldistatud Sudoku NP-täielikkus käib kasvava lauasuuruse kohta. [Arnold jt](https://educ.jmu.edu/~arnoldea/JCMCC.pdf) · [Yato ja Seta](https://ipsj.ixsq.nii.ac.jp/records/31947)

**Otsus.** Alustada 4 × 4 LP-katsest ja võrrelda relaksatsiooni kahe lihtsa propagatsioonireegliga. Geomeetria, spektraalsete tunnuste ja projektsioonide katsed jäid hilisemaks.

## 2026-11-28 · 02 · Ammendav 4 × 4 LP-katse

### Hüpotees

Vähemalt ühe ainsa diskreetse lahendiga 4 × 4 ülesande LP-relaksatsioon sisaldab lisapunkti. Sellise punkti olemasolu näitaks, et lineaarsed piirangud jätavad alles mõne murdarvulise tipu ka siis, kui etteantud väärtused sunnivad üht kindlat diskreetset lahendit. Valisime 4 × 4 laua, sest kõiki diskreetseid täislahendeid saab seal loendada.

### Metoodika

1. Genereerisime 288 korrektset täislauda nelja rea permutatsioonidest, kontrollides veerge ja 2 × 2 plokke. Võtsime kummastki sümmeetriaorbiidist ühe esindaja. Iga esindaja puhul vaatasime läbi kõik 65 536 etteantud lahtrite maski. Mask määrab ainsa lahendi, kui ükski teine täislaud ei lange esindajaga kokku kõigis maski lahtrites. Kaalusime esindajate tulemusi vastavalt 96 ja 192 lauaga. Iga ühe lahendiga osaline laud kuulub oma ainsa täislahendi juurde, seega kaalutud loenduses topeltkirjeid ei teki.
2. Rakendasime üksikkandidaatide reegleid kuni uute järelduste lakkamiseni. Kui lahtris jääb üks kandidaat või kui sümbolile jääb üks koht reas, veerus või plokis, peab vastav LP-muutuja summatingimuse tõttu olema 1. Mittenegatiivsus sunnib samas summas ülejäänud muutujad nulli. Kuni need sammud täidavad laua, tõendavad nad ka LP lubatud hulga ühesust.
3. Kui propagatsioon oleks peatunud enne täislahendit, oleksime maksimeerinud teadaoleva lahendiga vastuolus olevate muutujate summat. Optimum 0 sunnib kogu kaalu teadaolevale lahendile. Positiivne optimum annab lisapunkti. Teadaolevat täislahendit kasutatakse siin katsediagnostikaks. Lahendamiseks kasutatavaid kandidaadivälistusi saab kontrollida ka iga muutuja maksimumi eraldi leides.

Kontrolliks loendasime unikaalsed ülesanded teise algoritmiga, mis sorteerib iga maski korral kõigi 288 laua etteantud lahtrite kodeeringud ja loendab ühekordseid kirjeid. Seda loendust ei taandata sümmeetriaorbiitidele. Samuti tegime 26 otsest LP-kontrolli algsete piirangutega, ühe kummastki orbiidist iga etteantud lahtrite arvu kohta vahemikus 4–16. Optimumi nulliga võrdlemise tolerants oli \(10^{-8}\).

Valisime ka 100 erinevat lahendamatut lauda, 25 iga etteantud lahtrite arvu kohta vahemikus 5–8, kuni 10 000 katset igas rühmas. Välistasime etteantud väärtuste vahetud vastuolud ja kontrollisime lahendamatust kõigi 288 täislaua suhtes. Mitme lahendiga kontrolli jaoks valisime täislaudadest 0–3 etteantud lahtriga ülesandeid, alustades kolmest lahtrist. Proovisime iga lahtrite arvu kohta kuni 64 korda juhuslike täisarvuliste sihifunktsiooni kordajatega vahemikust −100 kuni 100. Kontrollisime leitud punkti võrrandeid täpselt, taastades punktide koordinaadid murdudena nimetajaga kuni 1000.

### Tulemused

| Mõõdik | Tulemus |
| --- | ---: |
| Korrektsed täislauad | 288 |
| Ühe lahendiga maskid orbiitide esindajatel | 41 401 ja 50 027 |
| Erinevad ühe lahendiga ülesanded, kaasa arvatud täielikud lauad | 13 579 680 |
| Neist nelja etteantud lahtriga | 25 728 |
| Üksikkandidaatide reeglitega täielikult lahendatud | 13 579 680 |
| Ühe lahendiga ülesanded, mille LP lubab lisapunkte | 0 |
| LP täiendavad kandidaadivälistused pärast propagatsiooni | 0 |

- **Loenduse sõltumatu kontroll.** Loendused klappisid iga etteantud lahtrite arvu kohta. Vahemikus 0–3 oli ühe lahendiga ülesandeid null.
- **Otsene LP-kontroll.** Kõigis 26 jooksus jäi valede kandidaatide maksimaalne kogukaal arvutustolerantsi piires nulli. Pärast propagatsiooni eraldi LP-lahendamist vajanud ühe lahendiga laudu oli null.
- **Lahendamatud kontrollülesanded.** Mõlemad meetodid tuvastasid vastuolu kõigil 100 laual.
- **Murdarvuline kontrollpunkt.** Laual `.... / .... / .1.. / 2..1` on 12 diskreetset lahendit. Leidsime LP võrrandeid ja etteantud väärtusi rahuldava murdarvulise punkti. Punkti kõik 16 lahtrivektorit ja loendused etteantud lahtrite arvu kaupa on raportis. [Tulemused ja kontrollpunkt](lp_results.json)

### Interpretatsioon

**Hüpotees lükati ümber.** Kõigi ühe lahendiga 4 × 4 ülesannete puhul määrasid üksikkandidaatide sammud kõik LP muutujad. Järeldus tuleneb ammendavast loendusest ja propagatsioonisammude loogikast. Otsesed LP-jooksud olid teostuse ristkontroll.

Mitme lahendiga kontrollülesande puhul võib LP lubatud hulk olla suurem kui päris lahendite kumer kate. Iga täislahend kasutab seal vähemalt üht kandidaati, mille kaal leitud LP-punktis on null. Täislahendite mittenegatiivne kaalutud keskmine ei saa sellist punkti anda. Lahendamatute laudade tulemus käib 100 kontrollnäite kohta. Jõudlust ja suuremaid laudu selles katses ei mõõdetud.

### Otsused

4 × 4 ühe lahendiga laudadel puudub selle LP-mudeli ja kahe propagatsioonireegli vahel kandidaadivälistuse erinevus. Seetõttu jääb see suurus mudeli ja teostuse kontrollimiseks. LP lisaväärtust uurime seal, kus samad kaks reeglit jätavad kandidaate alles. Spektraalsed tunnused ja projektsioonimeetodid jäävad eraldi uurimissuundadeks.

### Lahtised küsimused

Kas 9 × 9 ühe lahendiga ülesannetel, kus üksikkandidaatide reeglid peatuvad, suudab LP veel kandidaate välistada? Kavandatud katse kinnitab esmalt lahendi ühesuse täpse lahendajaga. Seejärel mõõdab see propagatsioonist üle jäänud kandidaatide arvu, LP lisavälistusi ja seda, kas relaksatsioon sisaldab ainsa diskreetse lahendi kõrval veel punkte.

### Reprodutseeritavus

- **Katse Git-commit** `e6e83b0ce914ee2ad7069907d6a6bfdd2cf730ab`. Commit sisaldab katsekoodi, salvestatud raportit, sõltuvuste versioone ja sõltumatut loenduskontrolli.
- **Keskkond** Python 3.12 Windowsis, NumPy 2.5.5, SciPy 1.18.1 ja SciPy LP-lahendaja `method="highs"`. [Sõltuvused](requirements.txt)
- **Juhuarvuseemned** `0` lahendamatute laudade valimile ja `1` murdarvulise kontrollpunkti otsingule. Ammendav loendus ja 26 otsest LP-kontrolli on deterministlikud.
- **Artefaktid** [Katse lähtekood](lp_experiment.py) · [Loenduskontroll](verify_unique_counts.py) · [Salvestatud raport](lp_results.json)

Giti algseisu kontrollimisel kordasime katset. Uuesti genereeritud JSON kattus salvestatud raportiga ning loenduskontroll kinnitas kõik arvud etteantud lahtrite arvu kaupa.

Käsud Git-commit’i töökaustas PowerShell 7 ja Python 3.12-ga. `Set-Content` kirjutab raporti uuesti ja loenduskontroll võrdleb sellega sõltumatut loendust.

```powershell
python -m pip install -r requirements.txt
python lp_experiment.py | Set-Content -Encoding utf8NoBOM lp_results.json
python verify_unique_counts.py
```

## 2026-11-28 · 03 · LP lisavälistused 9 × 9 Sudokul

### Hüpotees

Vähemalt mõnel ühe lahendiga 9 × 9 laual, kus lahtri ainus kandidaat ja sümboli ainus võimalik koht enam edasi ei vii, sunnivad lineaarsed summatingimused mõne allesjäänud kandidaadi nulli. Kontrollisime eraldi, kas LP-relaksatsioon võib ka 9 × 9 laual olla ühepunktiline ning kas see võib ainsa diskreetse lahendi kõrval sisaldada murdarvulisi punkte.

### Metoodika

1. Genereerisime täislauad juhusliku sümbolijärjestusega bitimaskidel tagurdusotsinguga. Otsing valis igal sammul kõige vähemate kandidaatidega lahtri. Igalt täislaualt eemaldasime etteantud väärtusi juhuslikus järjekorras. Jätsime iga eemaldamise alles ainult siis, kui täpne otsing leidis endiselt ühe lahendi. Otsing peatus teise lahendi leidmisel. Korduvad ülesanded jätsime valimist välja.
2. Kogusime 30 ülesannet, kus samad kaks propagatsioonireeglit nagu 4 × 4 katses peatusid, ning 10 kontrollülesannet, kus need reeglid lahendasid terve laua. Valimikvoodid täitusid 55 täieliku laua genereerimisega. Ülempiir oli 200. Peatunud rühmas oli ülesande kohta 22–27 ja kontrollrühmas 23–26 etteantud väärtust.
3. Moodustasime pärast propagatsiooni alles jäänud kandidaatide jaoks 324 summavõrrandiga hõreda LP. Muutujad on mittenegatiivsed ja iga lahtri summa 1. Maksimeerisime teadaoleva lahendiga vastuolus olevate kandidaatide kogukaalu, et kontrollida, kas leidub teine lubatud punkt. Seejärel maksimeerisime seni kontrollimata valede kandidaatide kaalu ükshaaval. Ühe lubatud punkti positiivsed koordinaadid tõestavad korraga mitme kandidaadi püsimist.
4. Nullmaksimumi kinnitasime täpse ratsionaalse duaalse tõendiga. Kandidaadi püsimist kinnitasime täpse ratsionaalse lubatud punktiga. HiGHS-i väljundist taastatud murdude nimetaja ülempiir oli 100 000 ja koordinaadimaksimumi nulliga võrdlemise tolerants \(10^{-8}\). Kõigi salvestatud ülesannete ühesust kontrollisime eraldi täpse katte algoritmiga. Kontrollisime salvestatud murdarvuliste punktide võrrandeid ning kordasime lisavälistuste ja LP ühesuse testi algsel 729 muutujaga mudelil ilma eelpropagatsioonita.

### Tulemused

| Mõõdik | Propagatsioon peatus | Propagatsioon lahendas |
| --- | ---: | ---: |
| Ülesandeid | 30 | 10 |
| Ülesandeid, kus LP välistas lisakandidaate | 29 | 0 |
| Valed kandidaadid pärast propagatsiooni | 2 862 | 0 |
| LP lisavälistused | 1 419 | 0 |
| LP-s endiselt võimalikud valed kandidaadid | 1 443 | 0 |
| Lisavälistused ülesande kohta, miinimum / mediaan / maksimum | 0 / 32,5 / 148 | 0 / 0 / 0 |
| Ülesandeid, kus LP määras vähemalt ühe lisalahtri | 20 | 0 |
| LP määratud lisalahtrid kokku | 451 | 0 |
| Ühepunktilise LP-ga ülesandeid | 9 | 10 |
| Murdarvulise punktiga ülesandeid | 21 | 0 |
| Katse LP-lahendamisi | 668 | 10 |

Ülesandel 44 jättis propagatsioon lahti 54 lahtrit. LP välistas kõik 148 alles jäänud valet kandidaati ja määras kogu laua. Ülesandel 42 jättis propagatsioon lahti 20 lahtrit. LP ei välistanud ühtegi lisakandidaati ning salvestatud murdarvulise punkti kogukaal valedel kandidaatidel oli 21/2. Ülesannete numbrid tähistavad genereerimiskorda. [Raport koos kõigi laudade, lahendite, välistuste ja murdarvuliste punktidega](lp_results_9x9.json)

### Interpretatsioon

**Hüpotees leidis kinnitust.** Selles valimis tuletas LP lisapiiranguid, milleni üksikkandidaatide reeglid ei jõudnud. Üheksal peatunud laual määrasid algsed LP võrrandid koos etteantud väärtustega kogu lahendi. Samal ajal leidus 21 peatunud laual täpne murdarvuline punkt ja ühel laual LP lisavälistusi üldse ei andnud. Ainsa diskreetse lahendi olemasolu seega 9 × 9 puhul LP ühesust ei taga.

Valim on fikseeritud kvootidega ja pärineb ühest generatsioonimeetodist. Suhtarvud kirjeldavad neid ülesandeid. Kiirust ja mälukasutust ei mõõdetud. Katse kasutab teadaolevat lahendit vale kogukaalu ja kandidaadivälistuste diagnostikas. Seetõttu kirjeldab LP-jooksude arv selle katse maksumust. Iseseisev lahendaja peaks kandidaate testima või terviklahendit kontrollima ilma ette teada oleva lahendita.

### Otsused

Säilitame need 40 lauda korduvkasutatava kontrollvalimina ja 42. ning 44. genereerimiskorra lauad vastandlike näidetena. Kandidaadivälistuste edasisel võrdlemisel kasutame tugevamat diskreetset baasmeetodit, sest praegune võrdlus mõõtis LP mõju ainult kahe üksikkandidaadi reegli suhtes.

### Lahtised küsimused

- Kui palju LP lisavälistusi jääb alles pärast tugevamat diskreetset propagatsiooni, näiteks paaride või ühikutevaheliste kandidaatide välistuste rakendamist samadel laudadel?
- Millistel laudadel tasub LP eeltöötluse kulu ära, kui võrrelda sama täpse otsingu sõlmede arvu ja koguaega LP-ga ning ilma?

### Reprodutseeritavus

- **Katse Git-commit** `24bf87b8b2ae8457f34136e53c9478d6c9ea8af5`.
- **Keskkond** Python 3.12 Windowsis, NumPy 2.5.5, SciPy 1.18.1 ja HiGHS. [Sõltuvused](requirements.txt)
- **Juhuarvuseeme** `291128` täislaudade ja kustutamisjärjekorra jaoks.
- **Artefaktid** [Katsekood](lp_experiment_9x9.py) · [Salvestatud raport](lp_results_9x9.json) · [Sõltumatu ühesuse ja algse LP kontroll](verify_lp_9x9.py)

Korduskäivitus andis sama raporti. Ühine propagatsioonifunktsioon andis ka 4 × 4 katses varasemaga identse JSON-raporti ning sõltumatu 4 × 4 loenduskontroll läbis.

```powershell
python -m pip install -r requirements.txt
python lp_experiment_9x9.py | Set-Content -Encoding utf8NoBOM lp_results_9x9.json
python verify_lp_9x9.py
```

## 2026-11-28 · 04 · LP lisavälistused pärast tugevamat propagatsiooni

### Hüpotees

Pärast lukustatud kandidaatide välistamist ja rea-, veeru- ning plokisisest täielike paaritamiste kontrolli suudab LP vähemalt mõnel sammul 03 kasutatud laual veel kandidaate välistada. Mõõtsime ka, kui sageli annavad allesjäänud välistused vähemalt ühe kindla lahtri või kogu lahendi.

### Metoodika

1. Kasutasime sammu 03 kõiki 40 lauda samade etteantud väärtuste ja kontrollitud täislahenditega. Põhivõrdlus käib 30 laua kohta, kus üksikkandidaatide reeglid peatusid. Ülejäänud kümme lauda olid kontrollrühm.
2. Esimesel tasemel rakendasime lukustatud kandidaate mõlemas suunas rea või veeru ning ploki vahel. Kui kõik sümboli võimalikud kohad ühes üksuses jäävad ühisossa, välistasime selle sümboli teise üksuse ülejäänud lahtritest. Kordasime lukustatud kandidaatide ja üksikkandidaatide reegleid kuni uute välistuste lakkamiseni.
3. Teisel tasemel lisasime igale reale, veerule ja plokile täieliku paaritamise kontrolli. Lahter ja sümbol jäävad paariks, kui nad esinevad koos vähemalt ühes täielikus paaritamises. See hõlmab ka üksusesiseseid kandidaatide paare ja suuremaid alamhulki. Paaritamise tugi arvutati dünaamilise programmeerimisega kasutatud sümbolite bitimaski järgi. Rakendasime kõiki kolme reeglit kuni uute välistuste lakkamiseni.
4. Mõlema taseme järel kordasime sammu 03 hõredat LP-katset, kasutades sama tolerantsi \(10^{-8}\) ja täpseid ratsionaalseid tõendeid. Iga laua puhul kontrollisime, et reeglite ja LP järel välistatud kandidaatide hulgad oleksid lõikumatud ning nende ühend kattuks täpselt algse LP välistustega. Eraldi kontrollisime lukustatud kandidaatide mõlemat suunda sünteetilistel näidetel. Paaritamise tuge võrdlesime alternatiivse SciPy suurima paaritamise algoritmiga kõigis 810 üksuses pärast lukustatud kandidaatide rakendamist 30 põhivalimi laual.

### Tulemused

| Mõõdik 30 laual | Üksikkandidaadid | Lisaks lukustatud kandidaadid | Lisaks täielikud paaritamised |
| --- | ---: | ---: | ---: |
| Reeglite lisavälistused võrreldes üksikkandidaatidega | 0 | 567 | 1 238 |
| Reeglitega täielikult lahendatud laudu | 0 | 2 | 8 |
| LP lisavälistused pärast reegleid | 1 419 | 852 | 181 |
| Laudu, kus LP tegi vähemalt ühe lisavälistuse | 29 | 23 | 10 |
| LP lisavälistused laua kohta, miinimum / mediaan / maksimum | 0 / 32,5 / 148 | 0 / 10,5 / 110 | 0 / 0 / 94 |
| LP määratud lisalahtrid kokku | 451 | 334 | 55 |
| Laudu, kus LP määras vähemalt ühe lisalahtri | 20 | 14 | 3 |
| Laudu, kus LP viis reeglite järel lõpuni | 9 | 7 | 1 |

Tugevaima propagatsiooni järel jäi alles 181 ehk 12,8% varasematest 1 419 LP lisavälistusest. Ülesandel 12 välistas LP veel 94 kandidaati ja määras viimased 49 lahtrit. Ülesannetel 24 ja 46 määras LP vastavalt 5 ja 1 lisalahtrit. Ülesanne 44, mille eelmises katses viis lõpuni LP, lahenes seekord täielikult diskreetsete reeglitega. Ülesandel 42 ei andnud kumbki uus reeglitase ega LP lisavälistusi. Kümnel kontrollülesandel määrasid kõik lahtrid juba üksikkandidaatide reeglid. [Raport koos kandidaatide loenditega laua ja reeglitaseme kaupa](lp_results_rules_9x9.json)

### Interpretatsioon

**Hüpotees leidis kinnitust.** LP-st jäänud 181 välistust näitavad, et kõigi lineaarsete piirangute koosmõju jõudis kaugemale kui selles katses kasutatud diskreetsed reeglid. Samas katsid tugevamad reeglid 87,2% varasematest LP lisavälistustest. Kahekümnel põhivalimi laual LP enam kandidaate ei välistanud ning 27 laual ei määranud LP pärast tugevaimat propagatsiooni ühtegi lisalahtrit.

Kattuvus on mudelist oodatav. Lukustatud kandidaadi välistus järeldub kahe üksuse sama sümboli summatingimusest. Iga üksuse murdarvuline lahter–sümbol tabel on topeltstohhastiline maatriks ja selle saab esitada permutatsioonimaatriksite kumera kombinatsioonina. Seega toetab iga LP-s positiivse kaaluga kandidaati vähemalt üks täielik paaritamine selles üksuses. LP lisavälistus näitab siin tugevamat järeldust kui nende reeglite kordamine. Võrdluses puudusid teised mitme üksuse diskreetsed võtted. Suhtarvud kirjeldavad fikseeritud valimit ja katse ei mõõtnud lahendamiskiirust.

### Otsused

Järgmises jõudluskatses kasutame võrdlusbaasina tugevaimat siin kontrollitud diskreetset propagatsiooni. Ülesanne 12 sobib LP suure lisamõjuga kontrolliks ja ülesanne 42 kontrolliks, kus LP lisavälistusi ei andnud. Mõõdame ka kogu valimit, et üksikud näited võrdlust ei määraks.

### Lahtised küsimused

- Kas tugev propagatsioon koos LP-ga vähendab sama täpse otsingu harude arvu ja koguaega? Käiguvalik ja ülejäänud otsingu algoritm peaksid mõlemas variandis samad olema.
- Millised mustrid ühendavad neid laudu, kus LP pärast täielikke paaritamisi veel kandidaate välistab? Kas täiendavad diskreetsed reeglid suudavad osa neist 181 välistusest taastada?

### Reprodutseeritavus

- **Katse Git-commit** `eb0b806250b2eaa9acb7202ed4e36304f812e905`. Lähtevalim on commit’is `24bf87b8b2ae8457f34136e53c9478d6c9ea8af5`.
- **Keskkond** Python 3.12 Windowsis, NumPy 2.5.5, SciPy 1.18.1 ja HiGHS. [Sõltuvused](requirements.txt)
- **Juhuarvuseeme** `291128` pärineb sammu 03 valimist. Siin uusi laudu ei genereeritud ning reeglid ja kontrollid töötasid deterministlikult.
- **Artefaktid** [Katsekood](lp_experiment_rules_9x9.py) · [Sisse loetud lähteraport](lp_results_9x9.json) · [Katseraport](lp_results_rules_9x9.json) · [Reeglite kontroll](verify_lp_rules_9x9.py)

Kordusjooks andis sama raporti. Ühise propagatsioonifunktsiooni muudatuse järel kattusid nii varasem 4 × 4 kui ka varasem 9 × 9 raport salvestatud raportitega.

```powershell
python -m pip install -r requirements.txt
python lp_experiment_rules_9x9.py | Set-Content -Encoding utf8NoBOM lp_results_rules_9x9.json
python verify_lp_rules_9x9.py
```

## 2026-11-28 · 05 · Kontrollvalim järgmisteks representatsioonikatseteks

### Hüpotees

Järgmise katsena kontrollime, kas kandidaatide omavaheliste korrutiste lisamine sunnib vähemalt mõnel senise LP jaoks lahendamata laual mõne kandidaadi nulli. Selle sammu eesmärk oli fikseerida lauad ja algseis, millel uut hüpoteesi kontrollida.

### Metoodika

Valisime sammu 04 põhivalimist kõik 20 lauda, kus tugevaima propagatsiooni järel jäi LP lisavälistuste arvuks null. Eristasime kaheksa juba lahendatud lauda ülejäänud kaheteistkümnest. Lisasime eraldi positiivse LP-kontrollina ülesande 12. Iga kirje sisaldab genereerimiskorda, 81 etteantud lahtrit või tühikut ning 81 kandidaadihulka pärast üksikkandidaate, lukustatud kandidaate ja täielikke paaritamisi. Kandidaadihulgad on reahaaval salvestatud numbristringid. Kontrollisime kõigi 21 laua kohta kandidaatide loendeid ja LP tulemusi uuesti sammu 04 raporti suhtes. Uue meetodi sisendiks piisab etteantud väärtustest ja kandidaadihulkadest. Täislahendite võrdlusandmed on sammu 03 lähteraportis.

### Tulemused

| Rühm | Laudu | Genereerimiskorrad |
| --- | ---: | --- |
| Tugev propagatsioon lahendas laua | 8 | 1, 2, 3, 21, 27, 44, 49, 54 |
| Tugev propagatsioon peatus ja LP ei välistanud midagi | 12 | 10, 13, 18, 23, 28, 30, 31, 32, 40, 42, 47, 51 |
| Positiivne LP-kontroll | 1 | 12 |

Kaheteistkümne lahendamata kontrollülesande puhul jäi lahti 20–49 lahtrit. Positiivsel kontrollülesandel 12 jäi lahti 49 lahtrit ja LP välistas kõik 94 valekandidaati, määrates kõik 49 lahtrit. Korduseksport andis identse faili. [Fikseeritud kontrollvalim ja kandidaatide algseisud](representation_controls_9x9.json)

### Interpretatsioon

Null lisavälistust juba lahendatud laual tähendab, et kandidaate oli alles üks lahtri kohta. Null lisavälistust kaheteistkümnel lahendamata laual annab järgmisele matemaatilisele katsele selge võrdluspunkti. Ülesanne 12 kontrollib, et uus esitus säilitab tavalise LP juba tõendatud järeldused. Need tulemused ei mõõda kiiruseelist ega anna alust teadusliku uudsuse väitele. Ruutliikmetega mudelit, spektraalmeetodit ja Gröbneri baase selles sammus veel ei katsetatud.

### Otsused

Uurimistöö põhifookus on matemaatilisel representatsioonil. Täpne diskreetne lahendaja jääb lahendi ja ühesuse kontrolliks. Esimesena katsetame ruutliikmetega laiendatud LP-d, sest selle tulemust saab võrrelda samade kandidaatide nullpiiridega. Alustame ülesannetest 12, 42 ja 28. Ülesanne 12 on positiivne LP-kontroll, ülesandel 42 on 20 lahtist lahtrit ja ülesandel 28 on neid 49. Seejärel rakendame sama katset kõigile 12 lahendamata kontrollülesandele.

### Lahtised küsimused

- **Ruutliikmed.** Säilitame algmudeli \(Ax=b\) ja lisame binaarseid korrutisi esindavad sümmeetrilised mittenegatiivsed muutujad \(y_{ab}\). Kasutame seoseid \(\sum_b A_{rb}y_{ab}=b_r x_a\), \(y_{aa}=x_a\) ja \(y_{ab}=0\) kokkusobimatute kandidaatide korral. Esmalt kontrollime, kas eelmises katses salvestatud murdarvulistele punktidele leiduvad sobivad \(y_{ab}\). Eraldi mõõdame uusi nullpiire, kindlaks määratud lahtisi lahtreid ja mudeli mõõtmeid. Murdarvulise punkti välistamine võib anda rangema relaksatsiooni ka siis, kui ükski kandidaadi ülempiir nulli ei lange. Selline korrutamine ja lineariseerimine on tuntud 0–1 optimeerimise võte. [Sherali ja Adams, 1990](https://epubs.siam.org/doi/10.1137/0403036)
- **Spektraalanalüüs.** Kas aktiivsete kandidaatide piirangumaatriksi singulaarväärtused või nullruumi struktuur aitavad ette ennustada, millised kandidaadid tugevama mudeli korral nulli sunnitakse?
- **Gröbneri baasid.** Milliseid kandidaate saab avaldada võrrandite \(Ax-b=0\) ja \(x_a^2-x_a=0\) elimineerimisega laudadel, mis jäävad pärast LP-d lahti? Võrdleme esmalt tuletatavaid järeldusi ja seejärel teisenduse maksumust.

### Reprodutseeritavus

- **Kontrollvalimi Git-commit** `52a8facb24381b46ea8cb964cdfdd56fb66e421d`. Lähteraportid pärinevad commit’idest `24bf87b8b2ae8457f34136e53c9478d6c9ea8af5` ja `eb0b806250b2eaa9acb7202ed4e36304f812e905`.
- **Keskkond ja juhuarvuseeme** Python 3.12, NumPy 2.5.5, SciPy 1.18.1. Seeme `291128` kuulub algsele valimile. Eksport ei kasuta uut juhuslikkust. [Sõltuvused](requirements.txt)
- **Artefaktid** [Ekspordiskript koos kontrollidega](build_representation_controls_9x9.py) · [Kontrollvalim](representation_controls_9x9.json)

```powershell
python -m pip install -r requirements.txt
python build_representation_controls_9x9.py | Set-Content -Encoding utf8NoBOM representation_controls_9x9.json
```

## 2026-11-28 · 06 · Ruutliikmetega laiendatud LP

### Hüpotees

Kandidaadipaaride muutujatega LP välistab vähemalt ühe tavalises LP-s võimaliku kandidaadi mõnel kaheteistkümnest sammus 05 fikseeritud lahendamata lauast. Eraldi kontrollime, kas uus mudel välistab varem salvestatud murdarvulisi punkte ja kui mitmel laual määrab ta kogu lahendi.

### Metoodika

1. Kasutasime fikseeritud kandidaatide algseise sammust 05. Piloodis olid lauad 12, 42 ja 28. Seejärel lisasime ülejäänud kümme lahendamata kontroll-lauda. Ülesanne 12 jäi positiivseks kontrolliks ning selle tulemusi ei liitnud uute välistuste kogusummasse.
2. Säilitasime tavalise LP võrrandid \(Ax=b\). Lisasime iga kokkusobiva kandidaatide paari jaoks sümmeetrilise mittenegatiivse muutuja \(y_{ab}\), seadsime \(y_{aa}=x_a\) ning jätsime kokkusobimatute paaride muutujad välja, mis vastab väärtusele null. Lisasime iga kandidaadi \(a\) jaoks võrrandid \(\sum_j A_{rj}y_{aj}=b_r x_a\). Juba kindlad lahtrid asendasime otseses mudelis konstantidega. Kontrollisime, et need asendused jätaksid alles täpselt need summavõrrandid, mis sisaldavad veel lahtiste lahtrite kandidaate. [Meetodi üldine taust, Sherali ja Adams 1990](https://epubs.siam.org/doi/10.1137/0403036)
3. Tõendasime välistused väiksemate LP-de abil. Kui ruutmudelis \(x_a>0\), siis jagamisel \(y_{aj}/x_a\) saadud vektor rahuldab algseisus tavalise LP võrrandeid ja selle komponent \(a\) on 1. Seega sunnib tavalise LP tõendatud ülempiir \(x_a<1\) ruutmudelis kandidaadi \(a\) nulli. Kui \(x_a=0\), sunnivad mittenegatiivsus, sümmeetria ja summavõrrandid nulli ka kõik sama kandidaati sisaldavad paarimuutujad. Nii saab tõendatud välistused üle kanda järgmisse ringi. Testisime iga lahtise lahtri kandidaati ilma referentslahendita. Kontrollisime iga välistuse jaoks HiGHS-i duaaltõendi täpsete murdudega. Murdude nimetaja ülempiir oli 100 000 ja uue tõendi otsingu arvutuslik lävi \(1-10^{-8}\).
4. Koostasime kõigile 13 lauale ka otsese hõreda ruutmudeli. Kontrollisime saadud binaarse lahendi ja selle korrutismaatriksi \(xx^\mathsf{T}\) kõiki võrrandeid täpsete täisarvudega ning võrdlesime lahendit varem täpse kattega kinnitatud lahendiga. Otseses LP-s maksimeerisime tuletatud lahendist erinevate kandidaatide kogukaalu. Arvutustolerants oli \(10^{-8}\) ja ühe otsese LP-jooksu ajapiir 20 sekundit. Salvestatud algsed murdarvulised punktid valideerisime tavalise LP suhtes täpsete murdudega ja otsisime vähemalt üht positiivset koordinaati, mille ruutmudel sundis nulli.

### Tulemused

| Mõõdik kaheteistkümnel kontroll-laual | Tavaline LP pärast tugevat propagatsiooni | Ruutliikmetega LP |
| --- | ---: | ---: |
| Kandidaatide lisavälistused | 0 | 754 |
| Täiendavalt määratud lahtrid | 0 | 430 |
| Täielikult määratud lauad | 0 / 12 | 12 / 12 |
| Varasemast salvestatud murdarvulisi punkte välistatud | 0 / 12 | 12 / 12 |

Kolmel laual piisas ühest tõendusringist ning üheksal kulus kaks. Näiteks laual 42 oli kandidaadi `r1c7=5` kaal varem salvestatud murdarvulises punktis \(1/2\). Tavalise LP täpne ülempiir jäi samuti \(1/2\) juurde. Lisasuhetest järeldus, et positiivne kaal eeldaks sama kandidaadi kaaluga 1 lubatud punkti. Seetõttu muutus kandidaadi ülempiir ruutmudelis nulliks.

Ülesanne 12 säilitas positiivse kontrolli tulemuse. Ruutmudel määras kõik 49 lahtrit, mis olid määratavad ka tavalise LP-ga. Kõik 13 otsest LP-jooksu andsid arvutustolerantsi piires nulli erinevatesse kandidaatidesse pandud suurimaks kogukaaluks. Kõigil 13 laual kattus tuletatud lahend täpse katte lahendiga. Koos positiivse kontrolliga tehti 1 588 väiksema mudeli LP-päringut. Otsestes mudelites oli 42–154 lahtiste lahtrite kandidaadimuutujat, 781–11 136 paarimuutujat ja 3 272–29 764 mittetühja võrrandit. [Raport koos täpsete piiride ja välistatud koordinaatidega](lp_results_quadratic_9x9.json)

### Interpretatsioon

**Hüpotees leidis kinnitust kõigil 12 laual.** Ruutmudeli projektsioon algsetele kandidaadimuutujatele sisaldas igal laual ainult korrektset lahendit. Täpne järeldus tugineb duaaltõenditele ja binaarse lahendi lubatavusele. Otsese ruutmudeli arvutused annavad eraldi arvulise ristkontrolli. Välistused tulid kandidaatide paarisseostest ilma kombinatoorse tagurdusotsinguta. Tagurdusotsingut ja täpset katet kasutati varasemates sammudes referentslahendite kontrollimiseks.

Valim valiti teadlikult selle järgi, et tavaline LP neil laudadel enam edasi ei jõudnud. Katse ei näita, kui suur osa teistest 9 × 9 ülesannetest samamoodi lahendub. Paarimuutujate arvu kasv ja 1 588 väiksema LP-päringu kulu jäävad eraldi võrdluseks. Katse ei mõõtnud kiiruseelist ega tõendanud meetodi teaduslikku uudsust.

### Otsused

Säilitame otsese ruutmudeli ja väiksemate LP-de kaudu saadud täpsed välistused kahe eraldi kontrollina. Edasiste matemaatiliste meetodite võrdluses on ruutmudel nüüd tugevam võrdlusbaas. Eriti väärtuslik järgmine kontroll on leida värske ühe lahendiga laud, kus ruutmudel jätab alles murdarvulise punkti.

### Lahtised küsimused

- Kui sageli jääb ruutmudel hätta sõltumatult koostatud 9 × 9 valimil ja milline oleks konkreetne vastunäide?
- Kas kandidaatide maatriksi spekter või nullruum aitab ette ennustada, millised tavalise LP kandidaadid ruutmudelis kaovad?
- Kui ilmub ruutmudelile vastunäide, kas mõni täiendav polünoomne seos või Gröbneri baasil põhinev elimineerimine annab seal uusi järeldusi?

### Reprodutseeritavus

- **Katse Git-commit** `88f4b59a72a9fc4e0e49c25d031cf7dbc7fa6cd1`. Fikseeritud sisend pärineb commit’ist `52a8facb24381b46ea8cb964cdfdd56fb66e421d`.
- **Keskkond** Python 3.12 Windowsis, NumPy 2.5.5, SciPy 1.18.1 ja HiGHS. Uut juhuslikkust ei kasutatud. Algse kontrollvalimi seeme on `291128`. [Sõltuvused](requirements.txt)
- **Artefaktid** [Katsekood ja tõendite kontroll](lp_experiment_quadratic_9x9.py) · [Kontrollvalim](representation_controls_9x9.json) · [Katseraport](lp_results_quadratic_9x9.json)

Korduskäivitus andis sama raporti. Valik `--pilot` piirab käivituse laudadega 12, 42 ja 28.

```powershell
python -m pip install -r requirements.txt
python lp_experiment_quadratic_9x9.py --pilot
python lp_experiment_quadratic_9x9.py | Set-Content -Encoding utf8NoBOM lp_results_quadratic_9x9.json
```
