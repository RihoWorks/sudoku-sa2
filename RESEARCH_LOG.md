# Sudoku uurimislogi

**Tööpealkiri** Adaptive Sparse Sherali–Adams Relaxation for Sudoku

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
- **Murdarvuline kontrollpunkt.** Laual `.... / .... / .1.. / 2..1` on 12 diskreetset lahendit. Leidsime LP võrrandeid ja etteantud väärtusi rahuldava murdarvulise punkti. Punkti kõik 16 lahtrivektorit ja loendused etteantud lahtrite arvu kaupa on raportis. [Tulemused ja kontrollpunkt](results/step02/lp_results.json)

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
- **Artefaktid** [Katse lähtekood](sudoku_lp/lp_experiment.py) · [Loenduskontroll](experiments/verify_unique_counts.py) · [Salvestatud raport](results/step02/lp_results.json)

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

Ülesandel 44 jättis propagatsioon lahti 54 lahtrit. LP välistas kõik 148 alles jäänud valet kandidaati ja määras kogu laua. Ülesandel 42 jättis propagatsioon lahti 20 lahtrit. LP ei välistanud ühtegi lisakandidaati ning salvestatud murdarvulise punkti kogukaal valedel kandidaatidel oli 21/2. Ülesannete numbrid tähistavad genereerimiskorda. [Raport koos kõigi laudade, lahendite, välistuste ja murdarvuliste punktidega](results/step03/lp_results_9x9.json)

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
- **Artefaktid** [Katsekood](sudoku_lp/lp_experiment_9x9.py) · [Salvestatud raport](results/step03/lp_results_9x9.json) · [Sõltumatu ühesuse ja algse LP kontroll](experiments/verify_lp_9x9.py)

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

Tugevaima propagatsiooni järel jäi alles 181 ehk 12,8% varasematest 1 419 LP lisavälistusest. Ülesandel 12 välistas LP veel 94 kandidaati ja määras viimased 49 lahtrit. Ülesannetel 24 ja 46 määras LP vastavalt 5 ja 1 lisalahtrit. Ülesanne 44, mille eelmises katses viis lõpuni LP, lahenes seekord täielikult diskreetsete reeglitega. Ülesandel 42 ei andnud kumbki uus reeglitase ega LP lisavälistusi. Kümnel kontrollülesandel määrasid kõik lahtrid juba üksikkandidaatide reeglid. [Raport koos kandidaatide loenditega laua ja reeglitaseme kaupa](results/step04/lp_results_rules_9x9.json)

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
- **Artefaktid** [Katsekood](sudoku_lp/lp_experiment_rules_9x9.py) · [Sisse loetud lähteraport](results/step03/lp_results_9x9.json) · [Katseraport](results/step04/lp_results_rules_9x9.json) · [Reeglite kontroll](experiments/verify_lp_rules_9x9.py)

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

Kaheteistkümne lahendamata kontrollülesande puhul jäi lahti 20–49 lahtrit. Positiivsel kontrollülesandel 12 jäi lahti 49 lahtrit ja LP välistas kõik 94 valekandidaati, määrates kõik 49 lahtrit. Korduseksport andis identse faili. [Fikseeritud kontrollvalim ja kandidaatide algseisud](data/representation_controls_9x9.json)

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
- **Artefaktid** [Ekspordiskript koos kontrollidega](experiments/build_representation_controls_9x9.py) · [Kontrollvalim](data/representation_controls_9x9.json)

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

Ülesanne 12 säilitas positiivse kontrolli tulemuse. Ruutmudel määras kõik 49 lahtrit, mis olid määratavad ka tavalise LP-ga. Kõik 13 otsest LP-jooksu andsid arvutustolerantsi piires nulli erinevatesse kandidaatidesse pandud suurimaks kogukaaluks. Kõigil 13 laual kattus tuletatud lahend täpse katte lahendiga. Koos positiivse kontrolliga tehti 1 588 väiksema mudeli LP-päringut. Otsestes mudelites oli 42–154 lahtiste lahtrite kandidaadimuutujat, 781–11 136 paarimuutujat ja 3 272–29 764 mittetühja võrrandit. [Raport koos täpsete piiride ja välistatud koordinaatidega](results/step06/lp_results_quadratic_9x9.json)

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
- **Artefaktid** [Katsekood ja tõendite kontroll](sudoku_lp/lp_experiment_quadratic_9x9.py) · [Kontrollvalim](data/representation_controls_9x9.json) · [Katseraport](results/step06/lp_results_quadratic_9x9.json)

Korduskäivitus andis sama raporti. Valik `--pilot` piirab käivituse laudadega 12, 42 ja 28.

```powershell
python -m pip install -r requirements.txt
python lp_experiment_quadratic_9x9.py --pilot
python lp_experiment_quadratic_9x9.py | Set-Content -Encoding utf8NoBOM lp_results_quadratic_9x9.json
```

## 2026-11-28 · 07 · Seos Sherali–Adamsi hierarhiaga

### Hüpotees ja metoodika

Kontrollisime, kas sammu 06 otsene paarimuutujatega LP on samaväärne Sherali–Adamsi astmega, kus suurim monoomiaste on kaks. Võrdlesime `build_quadratic_lift` loodud võrrandeid Sherali–Adamsi lineaarsete piirangutega Sudoku konkreetsel sõnastusel. Pärast kindlate väärtuste asendamist on iga ülejäänud piirang kujul \(\sum_{i\in S}x_i=1\) ja \(0\le x_i\le1\). [Sherali ja Adams, 1990](https://doi.org/10.1137/0403036) · [Laurent, definitsioon ja astmete võrdlus, §3.2](https://pure.uvt.nl/ws/files/1215671/Comparison.pdf)

### Tulemused

**Otsene mudel on selle sõnastuse astme 2 Sherali–Adamsi relaksatsioon.** Astet nimetame monoomide järgi, sest hierarhia nummerdus sõltub allikast. Võrrandi korrutamine \(x_a\)-ga annab \(\sum_{i\in S}y_{ai}=x_a\). Sama võrrandi korrutis \(1-x_a\)-ga saadakse algvõrrandist esimese korrutise lahutamisel. Diagonaalil on \(y_{aa}=x_a\). Kui \(a\) ja \(b\) kuuluvad samasse summavõrrandisse, jääb diagonaali järel üle ainult nullkogukaal. Seega \(y_{ab}=0\), nagu implementatsioonis.

Ka paaride ülejäänud Sherali–Adamsi piirangud järelduvad kasutatud võrranditest. Valime kummagi kandidaadi lahtrivõrrandi, \(a\in S\) ja \(b\in T\). Mittenegatiivse tabeli \(Y_{S,T}\) rea- ja veerusummad on vastavalt \(x_i\) ja \(x_j\) ning kogu summa on 1. Lahter \((a,b)\), selle rea ülejäänud osa, veeru ülejäänud osa ja tabeli ülejäänud ristkülik annavad vastavalt mittenegatiivsed väärtused \(y_{ab}\), \(x_a-y_{ab}\), \(x_b-y_{ab}\) ning \(1-x_a-x_b+y_{ab}\). Need on kõik astme 2 korrutistest tekkivad piirangud. Seega kehtib samaväärsus mõlemas suunas ka enne projektsiooni \(x\)-ruumi.

### Interpretatsioon ja otsused

Sammu 06 väiksemate tingimuslike LP-de kordamine on korrektne viis tõendada üksikuid nullpiire. See kontrollib iga kandidaati eraldi. Täismudel peab lisaks sobitama kõik tingimuslikud tabelid ühte sümmeetrilisse paarimuutujate lahendisse. Seetõttu käsitleme tingimusliku meetodi seisakut ja täismudeli murdarvulist vastunäidet eraldi tulemustena.

### Lahtised küsimused

Millistel laudadel jäävad tingimusliku meetodi eraldi testid hätta, kuigi ühine paarimuutujate mudel määrab kogu lahendi? Millistel jääb ühisesse mudelisse alles täpselt kontrollitav murdarvuline punkt?

### Reprodutseeritavus

Võrrandite kontroll põhineb commit’i `88f4b59a72a9fc4e0e49c25d031cf7dbc7fa6cd1` otsesel mudelil. Samaväärsuse tuletus on algebrailine ja ei kasuta juhuslikkust ega sõltuvusi. [Otsese mudeli ja tingimuslike testide teostus](sudoku_lp/lp_experiment_quadratic_9x9.py)

## 2026-11-28 · 08 · Sõltumatu valim, 16 × 16 ja vastunäite otsing

### Hüpotees

Eelmise katse tulemus püsib vähemalt mõnel sõltumatul raskel 9 × 9 laual ja ühel 16 × 16 laual. Otsisime ka ühe diskreetse lahendiga lauda, mille astme 2 Sherali–Adamsi mudel lubaks täpselt kontrollitavat murdarvulist projektsiooni. Seadsime eraldi eesmärgi leida juhte, kus tingimuslike LP-de iteratsioon enam ühtegi kandidaati ei välista.

### Metoodika

Kasutasime kõiki Norvigi `top95` ja `hardest` laudu ning Tdoku `forum_hardest_1106` faili kolme esimest ülesannet. Kokku oli 109 erinevat 9 × 9 lauda. Kontrollisime kõigi lahendite ühesust ammendava otsinguga. 16 × 16 kontroll oli Scaled Sudoku Instances andmestiku esimene 16 × 16 põhiülesanne 94 etteantud väärtusega. Selle avaldatud lahend kontrolliti etteantud väärtuste ja kõigi üksuste suhtes. [Norvigi kogude kirjeldus](https://www.norvig.com/sudoku.html) · [Tdoku testkogud](https://github.com/t-dillon/tdoku/blob/master/benchmarks/README.md) · [16 × 16 fikseeritud lähtefail](https://github.com/zayenz/scaled-sudoku-instances/blob/a8596ccaa29587c821c1ccf29225a66a7b4d5a13/base/16x16/chunk-0001/puzzle-000001.sdk.txt)

Rakendasime sammu 04 tugevaimat propagatsiooni, lahendasime tavalise LP ning käivitasime sammu 06 tingimuslikud LP-testid. Nulliks sunnitud kandidaadid tõendasime täpsete murdudega. Tingimusliku meetodi seiskumisel fikseerisime iga allesjäänud lahtise lahtri kandidaadi eraldi väärtusele 1 ja valideerisime tavalise LP lahendi täpsete murdudega. See kinnitab testi piiri ka lahendaja tolerantsist sõltumatult. Täismudeliga mõõtsime kas valede kandidaatide maksimaalset kogukaalu või otsisime lubatud punkti, mille valede kandidaatide kogukaal on vähemalt 1. Matemaatiliseks vastunäiteks nõudsime positiivset kaalu ja kõikide paarivõrrandite täpset rahuldamist. Tulemuse puudumise järel kasutasime pikemaid jooksupiire ja juba tõestatud nullidega väiksemaid mudeleid. `top95` peal piirdusime täpsete tingimuslike tõenditega.

Otsese võrdluse iga laud jooksis eraldi Pythoni protsessis. Ajad on ühekordse jooksu seinakellaajad. Mälu on Windowsi protsessi kumulatiivne töökomplekti tipp pärast vastavat sammu, mis sisaldab Pythoni, SciPyt ning reeglite ja lahendaja tööd. Salvestasime eraldi hõreda CSR-maatriksi puhvrite mõõdu. Tavalise LP ja astme 2 mudeli diagnostiline sihifunktsioon kasutab võrdluslahendit. Tingimuslikud välistused tehakse sellest sõltumatult.

### Tulemused

| 9 × 9 kogu | Laudu | Propagatsioon lahendas | Tingimuslikud LP-d viisid lõpuni | Tingimuslikud LP-d peatusid |
| --- | ---: | ---: | ---: | ---: |
| Norvig `top95` | 95 | 29 | 66 | 0 |
| Norvig `hardest` | 11 | 3 | 6 | 2 |
| Tdoku `forum_hardest_1106`, esimesed kolm | 3 | 0 | 1 | 2 |
| Kokku | 109 | 32 | 73 | 4 |

| Tingimusliku meetodi täpselt kinnitatud seisak | Enne seisakut välistatud kandidaate | Lahtisi lahtreid | Allesjäänud kandidaate, mille kaal 1 on tavalises LP-s täpselt lubatud |
| --- | ---: | ---: | ---: |
| Norvig `hardest` nr 2 | 5 | 56 | 199 |
| Norvig `hardest` nr 6 | 8 | 57 | 208 |
| Tdoku 1106 nr 1 | 28 | 58 | 212 |
| Tdoku 1106 nr 2 | 6 | 58 | 236 |

**Tdoku 1106 nr 1 eristab kahte meetodit täpselt.** Pärast 28 kandidaadi välistamist suudab tingimuslik kontroll veel iga allesjäänud kandidaadi jaoks eraldi leida tavalise LP punkti kaaluga 1. Ühine astme 2 mudel sunnib samas kogu kaalu korrektsele täislahendile. Kontrollisime nulloptimumi täpse duaaltõendiga ja binaarse lahendi täpse lubatavusega. Duaaltõendi korduskontroll loeb salvestatud 1 885 mittenullist ratsionaalset kordajat ning kontrollib kõiki duaali veerupiiranguid ja sihifunktsiooni väärtust. Pärast tõestatud nullide eemaldamist lahendas HiGHS selle mudeli ühes jooksus ligikaudu 0,22 sekundiga. [Tdoku nr 1 koos salvestatud tõendiga](results/step08/lp_external_forum_line1_reduced.json)

**Täismudeli matemaatilist vastunäidet ei kinnitanud.** Norvigi `hardest` nr 2 vähendatud täismudeli valede kandidaatide suurim arvuline kogukaal oli umbes \(1{,}8\times10^{-9}\). Täpse nullpiiri ega täpse murdarvulise punkti taastamine ei õnnestunud. Norvigi nr 6 ja Tdoku 1106 nr 2 otsesed mudelid jõudsid ajapiirini ka pärast tõendatud nullide eemaldamist. Pikem Norvigi nr 6 algmudeli jooks jõudis samuti 75 sekundi ajapiirini. [Norvig nr 2](results/step08/lp_external_hardest_line2_reduced.json) · [Norvig nr 6, pikem jooks](results/step08/lp_external_hardest_line6_extended.json) · [Tdoku nr 2](results/step08/lp_external_forum_line2_reduced.json)

16 × 16 laual jäi pärast tugevat propagatsiooni lahti 148 lahtrit. Tingimuslikud LP-d välistasid nelja ringiga 132, 211, 203 ja 11 kandidaati, kokku **557**. Kõik 148 lahtrit said kindla väärtuse ning saadud laud kattus avaldatud lahendiga. Astme 2 lubatavuse ja nende täpsete välistuste koosmõju tõendab selle mudeli lahendi ühesust. Otsene suur LP jõudis 20 sekundi piirini.

| Mõõdik | Norvig `hardest` nr 11, 9 × 9 | Scaled Sudoku 16 × 16 nr 1 |
| --- | ---: | ---: |
| Tavalise LP muutujad pärast propagatsiooni, koos kindlatega | 223 | 813 |
| Paarimuutujad otseses mudelis | 18 729 | 242 532 |
| Mittetühjad lõpliku mudeli võrrandid | 44 804 | 415 132 |
| Tavalise LP protsessi mälutipp | 77,1 MiB | 79,5 MiB |
| Tingimuslike testide aeg | 0,75 s | 19,46 s |
| Otsese mudeli lahendusaeg | 0,19 s | 20,29 s ja ajapiir |
| Otsese mudeli protsessi mälutipp | 147,3 MiB | 735,9 MiB |

16 × 16 otsese LP CSR-puhvrid võtsid 28,6 MiB. Protsessi töökomplekti tipp oli sellest suurem, sest see hõlmab ka mudeli koostamist, lahendajat ja varasemaid samme. [9 × 9 mõõtmised](results/step08/lp_external_hardest.json) · [16 × 16 mõõtmised](results/step08/lp_external_scaled16.json) · [Täpselt kontrollitud tingimuslikud seisakud](results/step08/lp_external_conditional_stalls.json)

### Interpretatsioon

Sõltumatute laudade tulemused kinnitavad representatsiooni kasu ning näitavad, et täismudeli ja väiksemate tingimuslike LP-de arvutuslikku käitumist tuleb eraldi hinnata. Tingimuslike testide täpne seisak tähendab, et iga kandidaadi jaoks leidub eraldi lubatud tunnistaja tavalises LP-s. Täismudel nõuab nende tunnistajate ühist sümmeetrilist paaritabelit. Ajapiir või väga väike arvuline positiivne kogukaal ei tõenda selle tabeli murdarvulist lahendit. Valim ei ole juhuvalim universaalsest raskete Sudokude populatsioonist ning üks 16 × 16 laud ei näita üldist skaleeruvust.

### Otsused

Säilitame neli täpset tingimusliku meetodi seisakut. Neist Tdoku nr 1 on täpselt tõendatud näide, kus täismudel on rangem. Kolme ülejäänud täismudeli seisu jätame lahtiseks. Märgime ajapiiri ja ümardustundlikud järeldused eraldi. Laiem 16 × 16 võrdlus vajab rohkem kui üht kontroll-lauda.

### Lahtised küsimused

Kuidas leida ühe lahendiga laual ratsionaalne paarimuutujate tunnistaja, millel on positiivne valede kandidaatide kogukaal? Üks võimalus on töötada paarimuutujate alamruumis pärast üleliigsete võrrandite kõrvaldamist ning valideerida saadud punkt algses hõredas mudelis. Teine küsimus on, kas tingimuslike nullide täpne eeltöötlus teistel rasketel laudadel vähendab otsese mudeli kulu sama tugevalt kui Tdoku nr 1 puhul.

### Reprodutseeritavus

- **Katse Git-commit** `599b13c135ceae4d8ed39c9a67c5c6a960a4d000`.
- **Keskkond** Python 3.12 Windowsis, NumPy 2.5.5, SciPy 1.18.1 ja HiGHS. Salvestatud raportites on platvormi andmed ja iga arvulise jooksu ajapiir. Raportis olevad ajad ja protsessi mälutipud sõltuvad käivituskeskkonnast.
- **Valik ja seemned** Põhikatse järjekord oli allikate failijärjekord. Tdoku 1106 esimesed kolm kirjet pärinevad commit’i `af426180dc53aef89b82868e7b3fdfcf42165654` failist `data.zip`. Katsekood ei kasuta juhuslikkust.
- **Artefaktid** [Mõõtekood](sudoku_lp/lp_benchmark_external.py) · [Tingimuslike seisakute ja salvestatud duaaltõendi kontroll](experiments/verify_conditional_stalls.py) · [Norvig top95 tulemused](results/step08/lp_external_top95.json) · [Norvig hardest tulemused](results/step08/lp_external_hardest.json) · [Tdoku tulemused](results/step08/lp_external_forum.json) · [16 × 16 tulemused](results/step08/lp_external_scaled16.json)

```powershell
python -m pip install -r requirements.txt
python lp_benchmark_external.py top95 --conditioning-only
python lp_benchmark_external.py hardest
python lp_benchmark_external.py forum --witness-feasibility --method highs-ipm --direct-limit 32
python lp_benchmark_external.py scaled16
python lp_benchmark_external.py hardest --line 2 --direct-limit 75
python lp_benchmark_external.py hardest --line 6 --direct-limit 75
python lp_benchmark_external.py hardest --line 2 --apply-certified-zeros --direct-limit 40
python lp_benchmark_external.py hardest --line 6 --apply-certified-zeros --direct-limit 40
python lp_benchmark_external.py forum --line 1 --apply-certified-zeros --direct-limit 40
python lp_benchmark_external.py forum --line 2 --apply-certified-zeros --direct-limit 40
python verify_conditional_stalls.py
```

## 2026-11-28 · 09 · Paarisseoste valik duaaltõendi ja LP-punktide järgi

### Hüpotees

Tdoku 1106 ülesande nr 1 lahendi ühesuse tõendamiseks piisab ainult osast Sherali–Adamsi paarivõrranditest ja paarimuutujatest. Kontrollisime kahte eraldi küsimust. Kui väike mudel jääb alles juba teadaoleva duaaltõendi põhjal? Kas piisava mudeli saab leida ka jooksvalt, ilma et täismudel või ülesande referentslahend oleks valikualgoritmi sisend?

### Metoodika

Kõik variandid alustasid sammu 08 fikseeritud seisust pärast 28 täpset tingimuslikku välistust. Lahti oli 58 lahtrit ning nendes 212 kandidaati. Võrdlesime nelja varianti.

1. **Täismudel.** Koostasime vana otsese mudeli samalt algseisult ja maksimeerisime referentslahendist erinevate kandidaatide kaalu.
2. **Salvestatud duaaltõendi audit.** Loendasime täismudeli ridade aadressid ilma paariveerge loomata. Koostasime ainult 1 885 võrrandit, mille duaalne kordaja oli mittenulline, ning ainult nende võrrandites esinevad paariveerud. Jätsime alles kõik 212 algset kandidaadimuutujat, sest nende seas on sihifunktsiooni veerud. Kontrollisime ratsionaalset duaalset lubatavust ja nulloptimumi ning kontrollisime täisarvulise lahendi korrutismaatriksi lubatavust. Hilisem LP-jooks oli eraldi arvuline ristkontroll.
3. **Dünaamiline valik referentsiga.** Alustasime ainult baasvõrranditest. Iga jooksu järel lisasime kuni kaheksa veel valimata kandidaadi korrutisvõrrandid. Järjestamisel eelistasime kandidaati \(a\), kui mõne nõude kokkusobivate partnerite kaalude summa jooksvas punktis jäi alla \(x_a\). See on täismudeli vajalik tingimus, sest \(y_{ab}\le x_b\). Seejärel eelistasime väärtusi 0,5 lähedal. Murdosa järgi tehtud valiku järel lisasime valitud kandidaatide võrrandid ning lõime paariveerud alles nende esimesel kasutusel. Maximeeritav vale kogukaal kasutas selles variandis referentslahendit.
4. **Dünaamiline valik etteantud vastuseta.** Kasutasime sama valikureeglit fikseeritud seemnega valitud lineaarse sihifunktsiooni peal. Kui projektsioon andis binaarse korrektse laua, kasutasime äsja leitud lahendit järgmises LP-s kõigi teiste lahendite välistamiseks. Referentslahendit lugesime ainult järelkontrolliks. Võrdlesime seemneid 0–4. Mõlema dünaamilise variandi ankrupiir oli 64, ploki suurus 8 ja iga LP ajapiir 15 sekundit.

Duaaltõend annab väiksema mudeli, sest nullkordajaga võrrandite eemaldamine säilitab duaalse sihiväärtuse. Kui paariveerg ei esine üheski allesjäänud võrrandis ja selle sihikaal on null, on ka veeru duaalkitsendus automaatselt täidetud. Iga täismudeli punkt rahuldab valitud võrrandid. Seega tõendab isegi nõrgema mudeli nulloptimum, et täismudeli projektsioonil on ainult üks punkt.

### Tulemused

| Variant | Võrrandeid | Paarimuutujaid | Protsessi mälutipp | Seinakellaaeg |
| --- | ---: | ---: | ---: | ---: |
| Täismudel | 48 568 | 21 318 | 153,9 MiB | 0,27 s |
| Varasema duaaltõendi alammudel | 1 885 | 3 138 | 82,1 MiB | 0,05 s |
| Dünaamiline, referentsiga | 7 528 | 5 984 | 94,9 MiB | 2,93 s |
| Dünaamiline, etteantud vastuseta ja seemnega 0 | 5 704 | 4 583 | 90,9 MiB | 1,89 s |

Varasema tõendi alammudelis on alles 36 algset summavõrrandit ja 1 849 korrutisvõrrandit 195 kandidaadi kohta. Täpse duaali ranged veerupiirid sunnivad 1 304 selles mudelis esinevat paarimuutujat nulli. Raport loetleb kasutatud algsete piirangute numbrid, paaride mõlemad kandidaadid ja ranged nullid. Algsete piirangute numbrid on nullist indekseeritud. Esimesed 81 on lahtrid ning ülejäänud järjestuvad rea-, veeru- ja plokirühma ning sümboli järgi. [Varasema tõendi audit ja paaride loend](results/step09/lp_adaptive_audit.json)

Ilma etteantud vastuseta jooks leidis täieliku laua 24 valitud kandidaadi järel. Täiendav LP andis samade võrranditega täpse ühesustõendi. Võrreldes täismudeliga lõi jooks **78,5% vähem paarimuutujaid**. Salvestatud 1 326 mittenullist duaalkordajast piisas omakorda alammudeli jaoks, milles oli vaid **1 742 paarimuutujat**. Kontrollija valideeris nii dünaamilise mudeli kui ka sellest eraldatud väiksema tõendi täpsete murdudega ilma LP-lahendajat käivitamata. [Ilma etteantud vastuseta jooks ja tõend](results/step09/lp_adaptive_blind.json) · [Tõendi kontroll](results/step09/lp_adaptive_verified_blind.json)

Kõigi viie seemnega leiti korrektne täislaud. Täpne alammudeli ühesustõend saadi kolmel seemnel viiest. Seemnete 2 ja 3 korduskatses jäi HiGHS-i arvuline valede kandidaatide kogukaal alla \(2\times10^{-12}\), kuid täpset duaaltõendit ei taastunud. Seemne 0 jooksus ja referentsiga võrdlusjooksus ei leidnud lihtne partnerikaalu test ühtki rikkuvat kandidaati. Neil jooksudel määras valiku seega kandidaadi kaal 0,5 lähedal. [Seemnete võrdlus](results/step09/lp_adaptive_seed_check.json) · [Referentsiga jooks](results/step09/lp_adaptive_guided.json) · [Täismudeli mõõtmine](results/step09/lp_adaptive_full.json)

### Interpretatsioon

**Hüpotees leidis sellel laual kinnitust.** Paarivõrrandite alamhulk oli piisav isegi siis, kui selle valimine algas ilma referentslahendi ja täismudeli andmeteta. Duaaltõend annab konkreetse piisava alamhulga. Iga selles tõendis kasutatud võrrandi või paari vältimatust ja alamhulga minimaalsust katse ei kinnita.

Seemne 0 puhul tähendas väiksem mudel ka väiksemat protsessi mälutippu, kuid dünaamiline variant lahendas mitu LP-d ja võttis sellel laual kauem aega kui täismudel. Tagantjärele auditi aeg algab salvestatud duaaltõendi olemasolust. Tabeli mälutipud on eraldi Windowsi protsesside töökomplekti tipud ja ajad üksikjooksude näidud. Katse algab varem tõendatud 28 välistuse järel ning mõõdud ei sisalda selle algseisu leidmist. Tulemuse ulatus on üks 9 × 9 laud ja viis algset sihifunktsiooni.

### Otsused

Säilitame automaatselt leitud võrrandite järjekorra ja täpse duaaltõendi koos kontrollijaga. Kasutame edaspidi eraldi mõõdikutena avastamiseks kulunud arvutust, avastuse käigus loodud paaride arvu ja lõpliku tõendi suurust. Lihtne partnerikaalu kontroll jääb võrdlusena alles, sest katse põhijooksudes selle eelistus ei rakendunud.

### Lahtised küsimused

- Kas täpsem tingimusliku tabeli lubatavuse test leiab paremaid lisatavaid võrrandeid kui järjestamine 0,5 läheduse järgi?
- Kas korraga terve kandidaadiploki lisamise asemel saab lisada üksikuid piiranguid või väikeseid eraldavaid plokke ja jätkata eelmisest LP-st?
- Kas sama lähenemine vähendaks otsese mudeli mälukulu ka varasemal 16 × 16 laual ning leiaks tõendi seal, kus odavamad tingimuslikud testid üksi hätta jäävad?

### Reprodutseeritavus

- **Katse Git-commit** `198d534f387cbe608bb5632ba0366eb949875d62`. Fikseeritud kandidaadid ja varasem tõend pärinevad sammust 08, commit `599b13c135ceae4d8ed39c9a67c5c6a960a4d000`. [Lähtejuht](results/step08/lp_external_forum_line1_reduced.json)
- **Keskkond** Python 3.12 Windowsis, NumPy 2.5.5, SciPy 1.18.1 ja HiGHS. [Sõltuvused](requirements.txt)
- **Seemned** Käivitasime etteantud vastuseta variandi seemnetega 0–4. Salvestatud ja ilma LP-lahendajata kontrollitav tõend on seemnelt 0. Selle korduskäivitus andis sama kandidaatide järjekorra, lahendi ja duaaltõendi.
- **Kood ja tõendid** [Katsekood](sudoku_lp/lp_experiment_adaptive_9x9.py) · [Seemne 0 tõend](results/step09/lp_adaptive_blind.json) · [Kontrolli väljund](results/step09/lp_adaptive_verified_blind.json)

```powershell
python -m pip install -r requirements.txt
python lp_experiment_adaptive_9x9.py full
python lp_experiment_adaptive_9x9.py audit
python lp_experiment_adaptive_9x9.py adaptive
python lp_experiment_adaptive_9x9.py blind --seed 0
python lp_experiment_adaptive_9x9.py verify --proof lp_adaptive_blind.json
0..4 | ForEach-Object { python lp_experiment_adaptive_9x9.py blind --seed $_ }
```

## 2026-11-28 · 10 · Baasi taaskasutus, võrrandite eksport ja tõendi taastamine

### Hüpotees

Sama adaptiivse LP-voorude jada puhul võib simplex’i baasi säilitamine vähendada iteratsioonide arvu ja lahendamisaega. Uurisime ka, kas graafipõhine kandidaatide valik leiab väiksema mudeli ning kas kahe ebaõnnestunud täpse tõendi taga on duaalkordajate taastamine. Täiendav eesmärk oli anda maatriksi ja kogu eeltöötluse tõend, mida saab kontrollida algsetest etteantud numbritest alates.

### Metoodika

- **Incremental LP.** Taasesitasime sammu 09 seemne 0 salvestatud viis LP-d täpselt samade ankruplokkide, rea- ja veerujärjekorra ning sihifunktsioonidega. HiGHS jäi kogu jada ajaks samasse Pythoni protsessi ning uusi veerge ja ridu lisati `addCols` ja `addRows` abil. Võrdlesime ühe lõimega duaal-simplex’i nelja kombinatsiooni, säilitatud või kustutatud baas ning sisse või välja lülitatud eeltöötlus. Mõõtsime viie korduse mediaani ja kontrollisime, et kõigi jooksude optimumid klapiksid. [HiGHS-i juhend LP-andmete muutmise ja baasi kohta](https://github.com/ERGO-Code/HiGHS/blob/master/docs/src/guide/further.md)
- **16 × 16 koormusproov.** Võtsime sama 94 etteantud väärtusega laua nagu sammus 08 pärast tugevat propagatsiooni. Esimese LP põhjal valisime ette fikseeritud kolm kaheksa ankruga plokki ja proovisime samu nelja solveriseadistust. See oli ühe jooksuga algusjada mõõtmine neljasekundilise solveri kogueelarvega.
- **Graafipõhine valik.** Võrdlesime Tdoku nr 1 laual sama juhuseemnega 0. Uus skoor korrutas kandidaadi murdarvulisuse temaga kokkusobimatute kandidaatide murdarvulisuse summaga. Täpse tõendi alamhulka kontrollisime ilma LP-d uuesti lahendamata.
- **Duaali taastamine.** Seemnete 2 ja 3 lõppmudelitel kontrollisime nimetajapiire 10 000, 100 000 ja 1 000 000, loendades täpselt rikutud veeruvõrratusi. Seejärel otsisime sama mudeli jaoks uut nullväärtusega duaali, mis minimeerib kordajate absoluutväärtuste summat. Otsing piirdus algse arvulise duaali mittenulliste ridadega (lävi \(10^{-8}\)). Vajaduse korral lisasime võrdustena ka teadaolevad pingul veerud, mis vastavad täisarvulise lahendi positiivsetele koordinaatidele.
- **Tõendipakett.** Eksportisime algse 324 × 553 maatriksi ja lõpliku 5 704 × 4 795 hõreda täisarvulise maatriksi Matrix Marketi kujul ning JSON-is koostamise indeksid, parema poole, sihivektori ja ratsionaalsed duaalkordajad. Lisasime algsete etteantud numbrite pealt tõendi 290 propagatsioonivälistuse kohta ja eraldi tõendid 28 tingimusliku välistuse kohta. Standardteegi kontrollija taastab Sudoku piirangud eraldi ning kontrollib kõiki tõendeid täpsete murdudega. [Andmevorming ja koostamisreeglid](docs/ADAPTIVE_CERTIFICATE.md)

### Tulemused

| 9 × 9 replay, viis kordust | Simplex’i iteratsioonid | Kogu replay aeg |
| --- | ---: | ---: |
| Külm, eeltöötluseta | 23 514 | 2,24 s |
| Soe, eeltöötluseta | 13 146 | 2,09 s |
| Külm, eeltöötlusega | 21 762 | 1,56 s |
| Soe, eeltöötluse seade sees | 11 303 | 1,74 s |

Soojal jooksjal oli pärast esimest vooru igas voorus kehtiv baas. Eeltöötluseta võrdluses hoidis see kokku 44,1% iteratsioonidest ja umbes 7% koguaega. Ajaliselt parim oli siin külm jooks eeltöötlusega. 16 × 16 algusjada teises LP-s, kus oli 5 495 paariveergu, kulus soojal eeltöötluse seadistusel 2,82 s ning külmal eeltöötlusega variandil 0,84 s. Kõik neli varianti jõudsid kolmandas LP-s (10 964 paari) nelja sekundi kogueelarveni. [9 × 9 mõõtmised](results/step10/lp_incremental_benchmark.json) · [16 × 16 algusjada](results/step10/lp_incremental_16x16_prefix.json)

Graafiskoor vajas lahendi ja täpse tõendi leidmiseks 32 ankrut ning 5 978 paariveergu. Varasem murdarvulisuse skoor vajas 24 ankrut ja 4 583 paariveergu. Samas oli graafivariandi lõplik täpne tõend väiksem. Sellele piisas 1 079 võrrandist ja 1 384 paariveerust. Võrreldes täismudeliga on see umbes 2,2% võrranditest ja 6,5% paariveergudest. [Graafivariandi käik ja duaaltõend](results/step10/lp_adaptive_graph_pilot.json)

Seemnete 2 ja 3 algsed duaalkordajad andsid täpseteks murdudeks teisendamisel rikutud veeruvõrratusi. Seemnel 3 leidis eraldi \(\ell_1\)-minimeerimine **täpse 3 058 mittenullise kordajaga tõendi samale mudelile**. Seemnel 2 jäi suurima nimetajapiiriga taaste järel 17 rikutud võrratust. Suurim rikkumine oli umbes \(4{,}1\times10^{-11}\) ja jäi alles ka teadaolevate pingul veergude lisamisel. Seemne 2 alammudeli ühesus jäi täpselt kinnitamata. [Seemne 2 diagnostika](results/step10/lp_dual_diagnostic_2.json) · [Seemne 3 diagnostika](results/step10/lp_dual_diagnostic_3.json) · [Seemne 3 taastatud tõend](results/step10/lp_seed3_recovered_proof.json)

**Kasutaja teatatud sõltumatu kontroll.** Kasutaja enda kood rekonstrueeris sammu 09 jaoks 212 kandidaati, 24 ankrut, 5 704 võrrandit ja kõik paariseosed. See kinnitas 1 326 salvestatud duaalkordajat, duaalse nullobjektiivi, kõik duaalsed võrratused ja 1 742 paariveeruga tõendi alamhulga. Kasutaja teatel kinnitas eraldi MRV-tagurdusotsing 30 074 sõlmega ka algse Sudoku ühesust ja sai sama täislahendi. Kasutaja kontroll ei kasutanud meie kontrollifunktsiooni ega LP-lahendajat. Eraldi läbis uus maatriksipakett meie standardteegi kontrolli, sealhulgas kõik 318 enne paarimudelit tehtud välistust.

### Interpretatsioon

Baasi säilitamine aitas sama eeltöötluseta töövoo puhul. Iteratsioonide hinnad erinesid ja võit kadus, kui võrdlusbaasiks oli külm jooks eeltöötlusega. 16 × 16 üksik osaline jooks ei andnud murdepunkti. Graafiskoor tõi ühel laual kaasa suurema otsinguaegse mudeli ja väiksema lõpliku tõendi. Neid kahte suurust tuleb jätkuvalt mõõta eraldi.

### Otsused

Säilitame tööpealkirja ja sõltumatult kontrollitava maatriksipaketi. Baasi taaskasutuse võrdlusel mõõdame ka eeltöötlusega külma varianti. Duaali taastamise edukust mõõdame eraldi sellest, kas HiGHS nimetas arvulist tulemust optimaalseks.

### Lahtised küsimused

Kas järgmise LP puhul saab jooksvalt valida baasi säilitamise või eeltöötluse vahel? Kas väiksemate lisatavate plokkide korral ilmneb 16 × 16 mõõdul ajaline murdepunkt? Millise mudeli ja tõendi suuruse annab spektraalne skoor? Seemne 2 puhuks jääb lahtiseks tõhusam täpne duaali taastamine.

### Reprodutseeritavus

- **Katse Git-commit** `55937083fd12d62155d6d9de47282d6d39b0431a`. Salvestatud viie vooru algne jada pärineb commit’ist `198d534f387cbe608bb5632ba0366eb949875d62`.
- **Keskkond** Python 3.12 Windowsis, NumPy 2.5.5, SciPy 1.18.1 ja eraldi HiGHS `highspy` 1.16.0. Kontrollipaketi käivitamiseks piisab Pythoni standardteegist. [Mõõtmise sõltuvused](requirements-incremental.txt)
- **Seemned ja piirid** 9 × 9 replay kasutab varem salvestatud seemet 0 ja viit kordust. 16 × 16 valik kasutab seemet 0, üht kordust ja nelja sekundi solverieelarvet. Duaali taaste kontrollib varem ebaõnnestunud seemneid 2 ja 3. Graafikatse kasutab seemet 0 ning sama ploki- ja ankrupiiri nagu varasem valik.
- **Artefaktid** [Maatriksite ja tõendi kirjeldus](docs/ADAPTIVE_CERTIFICATE.md) · [Baasi taaskasutuse kood](experiments/lp_benchmark_incremental.py) · [Duaali taastamise kood](sudoku_lp/diagnose_adaptive_duals.py)

```powershell
python -m pip install -r requirements-incremental.txt
python lp_benchmark_incremental.py --output lp_incremental_benchmark.json
python lp_benchmark_incremental.py --size 16 --repeats 1 --limit 4 --output lp_incremental_16x16_prefix.json
python lp_experiment_adaptive_9x9.py blind --selector graph --seed 0
python diagnose_adaptive_duals.py 2
python diagnose_adaptive_duals.py 3 --proof-output lp_seed3_recovered_proof.json
python lp_experiment_adaptive_9x9.py verify --proof lp_seed3_recovered_proof.json
python export_adaptive_certificate.py
python -I -S verify_adaptive_certificate.py
```

## 2026-11-28 · 11 · Jagatud paarid täpsetes tõendites

### Hüpotees

Täpsed duaaltõendid kasutavad mõne kandidaatide paari muutujat sagedamini mõlema kandidaadi ankru võrrandites, kui eeldaks sama arvu ja sama tüüpi võrrandite juhuvalikul. Kontrollime eraldi, kas eri tõendites korduvad ka paaride konkreetsed identiteedid ja kas senine adaptiivne valik leiab väikeseid tõendeid teistel laudadel. Lisaks proovisime kahel varem lahtiseks jäänud laual otsida otsest murdarvulist vastunäidet.

### Metoodika

- **Tõendid.** Analüüsisime sammu 08 Tdoku 1106 nr 1 täismudeli tõendit ning nelja adaptiivset tõendit sammudest 09 ja 10. Lisavõrdluseks valisime Norvigi `hardest` lauad 3, 7, 8, 10 ja 11. Neil oli pärast tugevat propagatsiooni tavalises LP-s veel valekaalu, kuid samm 08 kinnitas lahendi ühesuse astme 2 mudelis. Nende viie laua täismudelite duaaltõendid arvutasime uuesti ja kontrollisime täpsete murdudega. [Norvigi andmekogu taust](https://www.norvig.com/sudoku.html) · [Varasem sõltumatu katse](results/step08/lp_external_hardest.json)
- **Graaf.** Võtsime ainult võrrandid, mille duaalkordaja on mittenulline. Paarimuutuja esineb mõlema ankru juures, kui see esineb vähemalt ühes allesjäänud võrrandis kummagi kandidaadi ankruga. Need paarid moodustavad ankrute vahelise graafi. Mõõtsime nende paaride arvu, osakaalu, suurimat siduskomponenti, laua geomeetrilist lähedust ja ühiste konfliktinaabrite Jaccardi sarnasust.
- **Nullmudel.** Võtsime iga tõendi enda lähtemudelist 200 juhuvalimit ilma tagasipanekuta. Võrdlesime nii sama arvu paarivõrrandeid kui ka rangemat kontrolli, mis säilitas iga ankru kohta lahtri-, rea-, veeru- ja plokivõrrandite arvu iga paariveergude arvuga rea kohta. Paaridega seotud tunnustes algsed summavõrrandid ei osale. Eri tõendite kattuvust hinnates võtsime sobitatud juhuvalimite paaridest lisaks juhusliku alamvalimi, et eri tõendite paaride koguarvud täpselt ühtiksid.
- **Ülekanne.** Käivitasime viiel Norvigi laual senise kandidaadi murdarvulisuse järgi valiva adaptiivse meetodi. Kasutasime kõigil sama seemet 0, kaheksast ankrust koosnevaid plokke ja kuni 32 ankrut. Ühtegi uut skoori nende laudade põhjal ei kohandanud. Lahendit ei antud sisendiks. Võrdlesime saadud lahendit varem kontrollitud täislahendiga ja valideerisime salvestatud duaaltõendid täpselt.
- **Vastunäide.** Kontrollisime Norvigi `hardest` nr 6 ja Tdoku 1106 nr 2 diskreetse lahendi ühesust uuesti. Pärast varem kasutatud tingimuslikke välistusi valisime tavalise LP punktist suurima kaaluga vale kandidaadi. Otsisime astme 2 mudelis lubatud punkti, kus selle kandidaadi kaal oleks vähemalt \(1/16\). HiGHS-i ajapiir oli 15 sekundit laua kohta. [Vastunäite proovi andmed](results/step11/lp_structure_counterexample_probe.json)

### Tulemused

| Mõõdik tõendi kohta | Võrdlus sobitatud juhuvalimiga |
| --- | --- |
| Mõlema ankru võrrandites esinevate paaride arv ja osakaal | Mõlemad üle 95. protsentiili kõigil 10 tõendil |
| Erinevate paaride koguarv | Alla 5. protsentiili kõigil 10 tõendil |
| Ühiste konfliktinaabrite keskmine Jaccardi sarnasus | Üle 95. protsentiili 9 tõendil 10-st |
| Sama Sudoku üksust jagavate lahtrite paaride osakaal | Üle 95. protsentiili 5 tõendil 10-st |
| Suurim mõlemapoolsete paaride siduskomponent | Kattis kõik kasutatud ankrud kõigil 10 tõendil. Üle nullmudeli 95. protsentiili 8 tõendil 10-st. |

Seemne 0 Tdoku tõendis kasutasid mõlemad ankrud 101 paari, sobitatud juhuvalimis keskmiselt 68,9. Norvigi nr 11 täismudeli tõendis olid vastavad arvud 585 ja 102,9. Tdoku eri tõendite konkreetsed paariloendid kattusid vähe, Jaccardi sarnasused jäid vahemikku 0,036–0,159. Kui kontrollis võrdsustasime ka tõendite paariloendite kogusuuruse, oli tegelik kattuvus üle 95. protsentiili viiel võrdlusel kümnest. Ükski võrdlus ei jäänud alla 5. protsentiili. [Struktuurimõõdikud ja kattuvused](results/step11/lp_structure_results.json)

| Norvigi `hardest` laud | Täismudeli paare | Adaptiivselt loodud paare | Täpse tõendi paarid | Osakaal täismudelist |
| --- | ---: | ---: | ---: | ---: |
| 3 | 11 985 | 4 357 | 460 | 3,84% |
| 7 | 3 858 | 662 | 24 | 0,62% |
| 8 | 4 585 | 714 | 148 | 3,23% |
| 10 | 10 251 | 1 094 | 112 | 1,09% |
| 11 | 18 729 | 2 922 | 636 | 3,40% |

Adaptiivne meetod leidis kõigil viiel laual korrektse lahendi ja täpse ühesustõendi. Vastunäite otsingul jõudsid mõlemad LP-jooksud ajapiirini. Täpset murdarvulist tunnistajat ei leitud.

### Interpretatsioon

**Kõige järjepidevam seos oli sama paarimuutuja kasutamine mõlema ankru juures.** See püsis ka pärast ankrute, Sudoku võrrandipere ja iga rea paaride arvu sobitamist. Absoluutarvu tulemus välistab selgituse, et suurem osakaal tulenes ainult väiksemast nimetajast. Üksuse jagamine ja konkreetsete paaride kordumine olid ebaühtlasemad. Viis Tdoku tõendit käivad sama laua kohta ja tulemused on kirjeldavad. Nullmudel ei näita, kas mõlemapoolsete paaride teadlik lisamine põhjustab väiksema tõendi.

Fikseeritud \(x\) korral saab paarimudeli lubatavust kontrollida selle jagatud muutujate graafi siduskomponentide kaupa. Iga paariveerg võib esineda ainult tema kahe ankru võrrandites. Siin kattis üks komponent iga täpse tõendi kogu ankrute hulga, mistõttu selle graafi lihtne tükeldamine väikesteks eraldatud probleemideks neil näidetel ei rakendu.

Ülekandekatse näitab, et väike tõend ja selle automaatne leidmine kordusid teistel laudadel. Valisime lauad eelneva teadaoleva astme 2 edu põhjal, seega viiest viis ei hinda meetodi edukust üldisel raskete Sudokude hulgal. Ajapiiridega proovid jätavad täismudeli matemaatilise vastunäite küsimuse endiselt lahtiseks.

### Otsused

Säilitame mõlema ankru kasutuse ja ühiste konfliktinaabrite arvu kandidaatsete struktuuritunnustena. Järgmisel katsel võrdleme neid varasema 0,5 läheduse järgi järjestamisega samadel algdomeenidel. Võrdluses tuleb hoida lahus valiku käigus tekkinud mudeli suurus ja lõpuks tõendile piisava alamhulga suurus. Mõõtmise tulemused ja uued täpsed duaaltõendid on salvestatud samas raportis.

### Lahtised küsimused

- Kas jagatud paaride teadlik valimine vähendab vajalike ankrute arvu varem valimata laudadel?
- Kas kompaktses, kuid sidusas tõendigraafis leidub väikeseid lõikeid, mille abil leida kohalikke vastuolusid?
- Millisel üheselt lahenduval 9 × 9 laual saab astme 2 mudeli täpset murdarvulist punkti näidata?

### Reprodutseeritavus

- **Katse Git-commit** `38122fdfdedb944566247b6ad9c790e7445f3b52`.
- **Keskkond** Python 3.12.14 Windowsis, NumPy 2.5.5, SciPy 1.18.1 ja SciPy HiGHS. [Sõltuvused](requirements.txt)
- **Seemned** Juhuvalimite seeme `291129`, igas kontrollis 200 valimit. Ülekandekatse sihifunktsiooni seeme `0`.
- **Artefaktid** [Struktuurikatse kood](sudoku_lp/analyze_adaptive_structure.py) · [Struktuuritulemused ja täpsed duaaltõendid](results/step11/lp_structure_results.json) · [Vastunäite proovi kood](experiments/probe_quadratic_counterexample.py) · [Vastunäite proovi tulemused](results/step11/lp_structure_counterexample_probe.json)

Struktuurikatse kordusjooks andis sama JSON-i. Vastunäite proovi kontrollisime salvestatud staatuste põhjal. Ajapiiriga LP-jooksude käitumine võib erinevas arvutuskeskkonnas muutuda.

```powershell
python -m pip install -r requirements.txt
python analyze_adaptive_structure.py --samples 200 --transfer --output lp_structure_results.json
python probe_quadratic_counterexample.py --time-limit 15 --output lp_structure_counterexample_probe.json
```

## 2026-11-28 · 12 · Ankruvõrgustiku laiendamine paarivõrrandite valikul

### Hüpotees

Sammu 11 täpsetes tõendites kasutati sama paarimuutujat sageli mõlema ankru võrrandites ja ankrutel oli palju ühiseid konfliktinaabreid. Kontrollisime, kas sellest kirjeldavast seosest saab valikureegli. Hüpotees oli, et ankrute valimine juba valitud ankrute võrgustiku laiendamise järgi vähendab lahendi ja täpse ühesustõendi jaoks vajalike ankrute arvu võrreldes sammu 09 murdarvulisuse järgi valimisega. Mõõtsime eraldi ka avastamise käigus loodud paariveergude arvu ja lõpliku tõendi suurust, nagu sammu 11 otsus ette nägi.

### Metoodika

- **Lauad.** Tdoku 1106 nr 1 algas sammu 08 fikseeritud seisust pärast 28 tingimuslikku välistust. Ülekandevalimi moodustasid Norvigi `top95` read 4, 5, 7, 8 ja 9. Need on faili esimesed viis lauda, kus pärast sammu 04 tugevat propagatsiooni jäi lahtisi lahtreid. Lahtisi lahtreid oli neil vastavalt 43, 49, 58, 56 ja 58. Nende laudade algseis oli tugeva propagatsiooni järel ilma tingimuslike välistusteta. Sammu 08 tingimuslikud LP-d lahendasid kõik viis lõpuni, seega on need lauad eelmise katse rasketest juhtudest kergemad. [Lähteandmed](results/step08/lp_external_top95.json)
- **Võrreldavad valikureeglid.** Kõik variandid kasutasid sammu 09 etteantud vastuseta töövoogu: seeme 0, kaheksast ankrust koosnevad plokid, kuni 32 ankrut ja sama mahtuvusrikkumise eelistus. Referentslahendit kasutati ainult järelkontrolliks.
  1. **`fractionality`** on sammu 09 reegel. See järjestab kandidaate jooksvas LP-punktis väärtuse \(\min(x_a,1-x_a)\) järgi.
  2. **`network`** valib ploki ahnelt. Iga juba valitud ankur \(a\) annab igale temaga kokkusobivale kandidaadile \(b\) kaalu \(4x_a(1-x_a)\,J(N_a,N_b)\). Siin on \(N\) kandidaadi konfliktinaabrite hulk ja \(J\) Jaccardi sarnasus. Järgmiseks valitakse suurima kaalusummaga kandidaat ning tema enda lingid lisatakse summasse.
  3. **`network_hybrid`** korrutab sama kaalusumma kandidaadi enda murdarvulisusega \(\min(x_b,1-x_b)\). See variant lisati pärast põhivõrdluse esimest tulemust ja on seetõttu uuriv. Raportis on see märgitud võtmega `exploratory_after_primary_comparison`.
- **Kontrollid.** Iga leitud täislaua kontrollis skript sõltumatult kinnitatud referentslahendi vastu. Iga duaaltõendi kontrollis `verify_and_select` täpsete murdudega. Kontroll hõlmas duaalset lubatavust, nullsihiväärtust ja täisarvulise lahendi lubatavust. Lõpliku tõendi paaristruktuuri mõõtsime sammu 11 mõõdikutega. Loendasime ka valitud ankruid, mille LP-kaal oli valikuhetkel tolerantsi \(10^{-8}\) piires 0 või 1.

### Tulemused

| Laud | Ankrud F / N / H | Loodud paariveerud F / N / H | Tõendi võrrandid F / N / H |
| --- | --- | --- | --- |
| Tdoku 1106 nr 1 | 24 / 32✗ / 32✗ | 4 583 / 6 021 / 5 982 | 1 326 / – / – |
| `top95` nr 4 | 8 / 16 / 16 | 774 / 1 461 / 1 465 | 128 / 118 / 109 |
| `top95` nr 5 | 8 / 32 / 8 | 1 106 / 4 027 / 1 088 | 164 / 379 / 166 |
| `top95` nr 7 | 8 / 16 / 32✗ | 1 670 / 3 269 / 6 323 | 394 / 328 / – |
| `top95` nr 8 | 8 / 32✗ / 24 | 1 434 / 5 249 / 4 014 | 350 / – / 482 |
| `top95` nr 9 | 16 / 24 / 16 | 3 298 / 4 836 / 3 310 | 162 / 551 / 319 |
| **Kokku** | **72 / 152 / 128** | **12 865 / 24 863 / 22 182** | |

F tähistab `fractionality`, N `network` ja H `network_hybrid`. ✗ tähistab jooksu, mis jõudis 32 ankru piirini ilma täpse ühesustõendita.

- **Edukus.** `fractionality` leidis kõigil kuuel laual õige lahendi ja täpse tõendi. Mõlemad võrgustikureeglid said täpse tõendi neljal laual kuuest. Tdoku nr 1 puhul ei leidnud kumbki võrgustikureegel 32 ankruga isegi täislauda. `top95` nr 8 (`network`) ja nr 7 (`network_hybrid`) puhul leiti õige täislaud, kuid viimases LP-s jäi valede kandidaatide kogukaaluks vastavalt 28 ja 33. Ühtegi valet lahendit ei leitud.
- **Ankrute arv.** Kummalgi võrgustikureeglil polnud üheski laual vähem ankruid kui `fractionality`-l. `network_hybrid` võrdus sellega laudadel nr 5 ja nr 9.
- **Lõpliku tõendi suurus.** Väiksema tõendi andis `network` laudadel nr 4 ja nr 7 (118 vs 128 ja 328 vs 394 võrrandit) ning `network_hybrid` laual nr 4 (109 vs 128). Ülejäänud võrreldavatel laudadel oli tõend suurem, kuni 3,4 korda (nr 9 puhul 551 vs 162).
- **Raisatud ankrud.** `network` valis 152 ankrust 62, mille LP-kaal oli valikuhetkel juba 0 või 1. `network_hybrid` ja `fractionality` ei valinud selliseid kordagi.
- **Mõlemapoolsed paarid.** `network` suurendas lõplikes tõendites mõlema ankru juures esinevate paaride arvu: nr 5 puhul 3 → 77, nr 9 puhul 0 → 59 ja nr 7 puhul 5 → 18. Samal ajal vajasid need jooksud rohkem ankruid.

Kaks järjestikust käivitust kinnitatud sõltuvustega andsid baidi täpsusega sama JSON-i. Sama JSON-i andis ka eraldi käivitus süsteemse NumPy 2.4.6 ja SciPy 1.18.0-ga. Commit'imata töökaustas oli enne seda varasem raport, milles `network_hybrid` jooksud puudusid. See asendati ega jõudnud Giti. [Katseraport koos voorude, valitud ankrute ja duaaltõenditega](results/step12/lp_anchor_network_results.json)

### Interpretatsioon

**Hüpotees lükati selles valimis ümber.** Ankruvõrgustiku laiendamine ei vähendanud ühelgi laual vajalike ankrute arvu. Kokku kulus 2,1 korda rohkem ankruid ja 1,9 korda rohkem paariveerge. Puhta võrgustikureegli peamine nõrkus on mõõdetav: kokkusobivus ja naabrite sarnasus ei arvesta, kas kandidaat on LP-s juba otsustatud. Ligikaudu 41% valitud ankrutest olid sellised. Murdarvulisusega kaalutud uuriv variant kõrvaldas selle vea ega ületanud ikkagi lähtereeglit. Murdarvulisus jääb seega selles võrdluses peamiseks signaaliks.

Sammu 11 seos tuleb nüüd ettevaatlikumalt lugeda. Võrgustikureegel suurendas mõlemapoolsete paaride arvu tõendis, kuid tõendid läksid suuremaks. Mõlemapoolsete paaride rohkus paistab olevat pigem väikese tõendi kõrvalnäht või ankrute hulga tagajärg kui selle põhjus. Tulemus käib ühe seemne, kuue laua ja ühe plokisuuruse kohta. Viis `top95` lauda olid sammu 08 tingimuslike LP-dega juba lahenevad. Seetõttu ei hinda katse valikureegleid kõige raskemate juhtude peal ja üksikute laudade erinevusi tuleb käsitleda kirjeldavana. `network_hybrid` lisati pärast põhivõrdlust ja selle tulemus ei ole iseseisev kinnitav test.

### Otsused

Jätame adaptiivse meetodi vaikevalikuks `fractionality`. Mõlemad võrgustikureeglid jäävad koodi alles korratava negatiivse võrdlusena. Sammu 11 struktuuritunnuseid ei kasuta me edaspidi valiku eelistusena, enne kui mõni katse näitab nende põhjuslikku mõju. Edasistes valikukatsetes nõuame, et iga uus skoor arvestaks kandidaadi jooksvat murdarvulisust, ja käivitame enne järelduste tegemist mitu seemet.

### Lahtised küsimused

- Kas tulemus püsib seemnetega 1–4 ja kõigil `top95` laudadel, kus propagatsioon peatus?
- Miks on `network_hybrid` tõend laual nr 4 väikseim, kuigi ankruid oli kaks korda rohkem? Kas tõendi suurust ja avastamise kulu saab optimeerida eraldi kahe faasina?
- Sammu 09 ja 10 lahtised küsimused jäävad kehtima: täpsem tingimusliku tabeli lubatavuse test, väiksemad lisatavad plokid ja 16 × 16 skaleerumine.

### Reprodutseeritavus

- **Katse Git-commit** `8d7a98b31cf2cbeb1eccdbaa2871f7b71377656c`. Tdoku lähteseis pärineb sammust 08, commit `599b13c135ceae4d8ed39c9a67c5c6a960a4d000`. Struktuurimõõdikud pärinevad sammu 11 commit'ist `38122fdfdedb944566247b6ad9c790e7445f3b52`.
- **Keskkond** Python 3.12.10 Windowsis, NumPy 2.5.5, SciPy 1.18.1 ja SciPy HiGHS kaustast `.deps`, mis vastab failile [requirements.txt](requirements.txt). Kontrolliks kasutatud NumPy 2.4.6 ja SciPy 1.18.0 andsid identse raporti. Kogu jooks kestis umbes 14 sekundit.
- **Seemned** Sihifunktsiooni seeme `0`. Plokk 8 ja ankrupiir 32 on skriptis fikseeritud.
- **Artefaktid** [Katsekood](experiments/lp_anchor_network_experiment.py) · [Valikureeglid adaptiivses meetodis](sudoku_lp/lp_experiment_adaptive_9x9.py) · [Katseraport](results/step12/lp_anchor_network_results.json)

```powershell
python -m pip install -r requirements.txt
python lp_anchor_network_experiment.py --output lp_anchor_network_results.json
```

## 2026-11-28 · 13 · Ühe ankru tegelik mõju ja seda ennustavad tunnused

### Hüpotees

Sammudes 09–12 valiti ankruid kaudsete tunnuste järgi, kas murdarvulisuse või ankrute vahelise seotuse alusel. Siin mõõtsime iga valimata ankru tegelikku mõju relaksatsioonile. Küsimus on, kui palju välistab ankru lisamine praegu lubatud murdarvulisi punkte. Seejärel uurisime, millised pimedad tunnused seda mõju ennustavad. Sama ideed kasutatakse segatäisarvulises optimeerimises: *strong branching* mõõdab iga harunemise tegelikku mõju ja odavad reeglid õpitakse seda ennustama. [Achterberg, Koch ja Martin 2005](https://doi.org/10.1016/j.orl.2004.04.002) · [Khalil jt 2016](https://doi.org/10.1609/aaai.v30i1.10080)

Enne esimest täiskäivitust fikseerisime commit'is `910d2cbb249a839cc4cc6a7064b0abf2712dc824` kaks hüpoteesi.

- **H1.** Ahne oraakel vajab vähem ankruid kui sammu 09 murdarvulisuse reegel vähemalt neljal laual kuuest.
- **H2.** Mõni pime tunnus saavutab hoidevalimil keskmise Spearmani \(\rho\ge0{,}5\) ja ületab seal murdarvulisust.

### Metoodika

- **Lauad ja jaotus.** Kasutasime sammu 12 kuut lauda. Treeningvalim oli Tdoku 1106 nr 1, `top95` nr 4 ja nr 5. Hoidevalim oli `top95` nr 7, 8 ja 9. Algseisud olid samad mis sammus 12.
- **Mõju mõõtmine.** Olekus \(S\) lahendasime LP, mis maksimeerib valede kandidaatide kogukaalu \(W(S)\). Seejärel lisasime iga valimata ankru \(a\) eraldi ja mõõtsime kaks suurust.
  - **Diagnostiline mõju** on \(W(S)-W(S\cup\{a\})\). See kasutab referentslahendit.
  - **Pime liikumismõju** on vähim \(\ell_1\)-kaugus, mille võrra praegune LP-punkt \(x_S\) peab liikuma, et jääda lubatavaks laiendatud mudelis. See suurus ei kasuta referentslahendit, kuid \(x_S\) ise pärineb siin referentsi sihifunktsioonist. Seega on see täielikult pime alles pärast seda, kui algoritm on lahendi ise leidnud.
- **Valikureeglid.** Kõik kolm reeglit lisasid ühe ankru vooru kohta, ülempiiriga 32 ankrut. Peatusime, kui \(W\le10^{-8}\), ja kinnitasime tõendi täpse duaaliga sammu 12 kontrollijaga `verify_and_select`.
  - **Ahne oraakel** valis suurima diagnostilise mõjuga ankru. Viigi korral otsustas liikumismõju, seejärel sammu 09 prioriteet ja lõpuks väiksem indeks. Oraakel ei ole tõeline alampiir, sest ahne valik ei pruugi olla optimaalne.
  - **`fractionality`** kasutas sammu 09 prioriteeti. Kontrollisime laual `top95` nr 4, et see annab sama ankrujada ja samad valede kandidaatide kaalud nagu algne `adaptive(batch=1)`.
  - **Valitud tunnus** oli treeningvalimil kõrgeima keskmise \(\rho\)-ga tunnus.
- **Tunnused.** Kõik tunnused arvutati ainult punktist \(x_S\), LP taandatud kuludest ja kandidaatide graafist:
  - murdarvulisus ja \(x_a\);
  - mahtuvusrikkumine;
  - lokaalne puudujääk \(\sum_G\max(0,x_a-\sum_{b}\min(x_a,x_b))\);
  - taandatud kulu ja selle absoluutväärtus;
  - konfliktiaste ja lahtiste kokkusobivate kandidaatide arv;
  - uute paariveergude arv;
  - murdarvulisuse ja naabrite murdarvulisuse summa korrutis;
  - sammu 12 võrgustikuside.
- **Hindamine.** Arvutasime igas oraakli läbitud olekus Spearmani \(\rho\) tunnuse ja diagnostilise mõju vahel üle kõigi valimata ankrute. Olekud, kus kõigi ankrute mõju oli null, jätsime välja ja loendasime eraldi. Teise mõõdikuna kontrollisime, kas tunnuse järgi esimese kaheksa ankru hulgas on mõni parima mõjuga ankur.

### Tulemused

| Laud | Valim | Oraakel | `fractionality` | Valitud tunnus | Oraakli tõendi võrrandid |
| --- | --- | ---: | ---: | ---: | ---: |
| Tdoku 1106 nr 1 | treening | **6** | 31 | 22 | 696 |
| `top95` nr 4 | treening | **1** | 5 | 2 | 111 |
| `top95` nr 5 | treening | 1 | 1 | 1 | 140 |
| `top95` nr 7 | hoide | **1** | 4 | 3 | 159 |
| `top95` nr 8 | hoide | **1** | 2 | 4 | 168 |
| `top95` nr 9 | hoide | **1** | 4 | 4 | 161 |
| **Kokku, treening / hoide** | | **8 / 3** | 37 / 10 | 25 / 11 | |

Kõik 18 jooksu jõudsid korrektse lahendi ja täpselt kontrollitud ühesustõendini. Ühtegi jooksu ei peatanud 32 ankru piir.

- **Ühest ankrust piisab.** Kõigil viiel `top95` laual on olemas üksik ankur, mis viib valede kandidaatide kaalu otse nulli. Selliseid ankruid oli 104–223 valimata ankru seas vastavalt 13, 4, 2, 12 ja 2. Positiivse mõjuga ankruid oli 22–40 ja ülejäänud ankrute mõju oli null.
- **Tdoku nr 1.** Kahes esimeses olekus oli kõigi 212 ja 211 ankru üksikmõju null. Null oli neis olekutes ka liikumismõju, seega otsustas nende kahe ankru valiku murdarvulisuse viik. Seejärel kasvas positiivse mõjuga ankrute arv järjest: 4, 18, 43 ja 67. Kuuendas olekus viis 58 ankrut 207-st kaalu nulli. Oraakli mudelis oli 1 191 paariveergu ehk 5,6% täismudeli 21 318-st. Lõplik tõend koosnes 696 võrrandist, mis on väiksem kui varasemad 1 326 (samm 09) ja 1 079 (samm 10).
- **Tunnuste korrelatsioon.** Kasutatavaid olekuid oli treeningvalimis 6 ja hoidevalimis 3. Treeningvalimis oli lisaks kaks olekut, kus kõigi ankrute mõju oli null. Valituks osutus murdarvulisuse ja naabrite murdarvulisuse korrutis. Selle keskmine \(\rho\) oli treeningvalimis 0,423 ja hoidevalimis 0,554. Murdarvulisusel olid vastavad väärtused 0,410 ja 0,540. Taandatud kulu ja konfliktiastme korrelatsioon oli negatiivne või null. Mahtuvusrikkumist ei esinenud üheski olekus. Lokaalse puudujäägi \(\rho\) oli alla 0,08.
- **Pime liikumismõju järgis diagnostilist mõju tugevalt.** Keskmine \(\rho\) oli treeningvalimis 0,843 ja hoidevalimis 0,936.
- **Parim ankur esimese kaheksa hulgas.** Murdarvulisuse järgi esimese kaheksa hulgas oli mõni parim ankur treeningvalimis neljas olekus kuuest ja hoidevalimis kõigis kolmes olekus.
- **Aeg.** Oraakel tegi iga valimata ankru jaoks kaks LP-d. Tdoku nr 1 puhul kulus sellele 43 s ja murdarvulisuse reeglile, mis vajas 31 vooru suuremate mudelitega, 41 s. Teistel laudadel kulus oraaklile 0,7–11,7 s.

Korduskäivitus andis peale ajamõõtmiste identse JSON-i. Täiskäivitus kestis umbes 100 sekundit. [Katseraport koos kõigi olekute, ankrute mõjude ja tunnustega](results/step13/lp_anchor_lookahead_results.json)

### Interpretatsioon

**H1 leidis kinnitust.** Oraakel vajas vähem ankruid viiel laual kuuest ja kuuendal tuli viik. Kokku vajas oraakel 11 ankrut, murdarvulisuse reegel aga 47. Seega on ankrute valikus palju arenguruumi. Tdoku nr 1 puhul piisas kuuest hästi valitud ankrust, samal ajal kui sammu 09 töövoog kasutas 24 ja üheankruline murdarvulisuse reegel 31. Tulemus selgitab ka sammu 12 mustrit: kaheksaliikmelises plokis oli juba mõni üksinda lahendav ankur, mistõttu `top95` lauad lahenesid kaheksa ankruga.

**H2 täitus formaalselt, kuid mitte sisuliselt.** Valitud tunnuse hoide-\(\rho\) 0,554 ületas künnise 0,5 ja murdarvulisuse 0,540 ainult 0,014 võrra. Hindamises oli vaid kolm hoideolekut. Suletud tsüklis vajas valitud tunnus hoidevalimil 11 ankrut ja murdarvulisuse reegel 10. Ükski kontrollitud staatiline tunnus ei lähenenud oraaklile.

Kõige tugevam ennustaja oli pime liikumismõju. See ei ole odav tunnus, vaid ise samuti ettevaatav LP. Liikumismõju järgis diagnostilist mõju peaaegu sama hästi, kuid see ei rakendunud kahes Tdoku olekus, kus kõigi ankrute üksikmõju oli null. Sealt edasi on vaja kas ankrupaaride mõju mõõtmist või muud signaali.

Ulatus: kuus lauda, millest viis `top95` lauda olid varasemate sammude järgi kergemad, ja ainult üks seeme. Oraakli olekuid oli kokku 11, neist hoidevalimis 3. Korrelatsioonid kirjeldavad oraakli trajektoori olekuid, mitte suvalisi olekuid.

### Otsused

Ankrute valik on endiselt väärt uurimissuund, sest ahne oraakli ja senise reegli vahe oli umbes neljakordne. Staatilised tunnused jäävad aga nõrgaks, seega ei arenda me neid praegu edasi. Järgmisena kontrollime pimedat ettevaatavat valikut. Selles mõõdetakse iga kandidaadi liikumismõju skautimise sihifunktsiooni punktist, kasutamata referentslahendit ka enne lahendi leidmist. Seda võrdleme oraakli ja murdarvulisuse reegliga.

### Lahtised küsimused

- Kas täiesti pime liikumismõjul põhinev valik säilitab oraakli edu ka skautimisfaasis? Kui suur on ettevaatavate LP-de kulu võrreldes säästetud ankrutega?
- Kuidas murda Tdoku nr 1 kahe nullmõjuga oleku sümmeetria? Võimalikud lahendused on ankrupaaride mõju mõõtmine või teise sihifunktsiooni kasutamine.
- Kas odavam piiratud ettevaatus aitab? Näiteks võiks ettevaatava LP käivitada ainult murdarvulisuse järgi esimese 16 kandidaadi jaoks, sest esimese kaheksa hulgas oli parim ankur seitsmes olekus üheksast.
- Kas tulemus kordub raskematel laudadel, kus tingimuslikud LP-d sammus 08 peatusid, ja 16 × 16 laual?

### Reprodutseeritavus

- **Eelregistreeritud katsekood** on commit'is `910d2cbb249a839cc4cc6a7064b0abf2712dc824`. Tulemused on commit'is `e3831ff502a285d723c73831d980c2dabf8b9bf9`. Lähtelauad pärinevad sammudest 08 ja 12.
- **Keskkond** Python 3.12.10 Windowsis, NumPy 2.5.5, SciPy 1.18.1 ja SciPy HiGHS kaustast `.deps`. [Sõltuvused](requirements.txt)
- **Seemned ja piirid** Uut juhuslikkust ei kasutatud. Kõik reeglid lisavad ühe ankru vooru kohta, ankrute ülempiir on 32 ja ühe LP ajapiir 15 sekundit. Viigid lahendatakse deterministlikult.
- **Artefaktid** [Katsekood](sudoku_lp/lp_anchor_lookahead_experiment.py) · [Katseraport](results/step13/lp_anchor_lookahead_results.json)

```powershell
python -m pip install -r requirements.txt
python lp_anchor_lookahead_experiment.py --output lp_anchor_lookahead_results.json
python lp_anchor_lookahead_experiment.py --only norvig_top95:4 --output smoke.json
```

## 2026-11-28 · 14 · Täiesti pime ettevaatav ankruvalik

### Hüpotees

Sammus 13 vajas ahne oraakel kuuel laual kokku 11 ankrut ja murdarvulisuse reegel 47. Oraakel kasutas referentslahendit. Pime liikumismõju järgis oraakli mõju tugevalt, keskmine \(\rho\) oli 0,84–0,94. Kontrollisime, kas sama eelis säilib täiesti pimedas valikus. Selles kasutatakse skautimisfaasis ainult liikumismõju ning pärast lahendi leidmist valede kandidaatide kaalu languse mõõtmist algoritmi enda leitud lahendi suhtes.

Enne esimest täiskäivitust fikseerisime commit'is `61001482972b913759e941f8f8828830045eda9b` kolm hüpoteesi.

- **H1.** Viie seemne summana vajab `lookahead` vähem ankruid kui `fractionality` vähemalt neljal laual kuuest.
- **H2.** `lookahead` vajab seemnete keskmisena kokku kõige rohkem 22 ankrut, see tähendab kuni kaks korda sammu 13 oraakli kogusummast.
- **H3.** `lookahead_top16` vajab kokku kõige rohkem 1,25 korda nii palju ankruid kui `lookahead`.

Uurivaks osaks võtsime Norvigi `hardest` nr 2 ja 6 ning Tdoku 1106 nr 2. Nende astme 2 küsimus jäi sammudes 08 ja 11 ajapiiri tõttu lahtiseks.

### Metoodika

- **Valikureeglid.** Kõik reeglid lisasid ühe ankru vooru kohta, ülempiiriga 32 ankrut. Skautimise sihifunktsioon oli sama mis `adaptive()` funktsioonis, seemnetega 0–4.
  - **`fractionality`** kasutas sammu 09 prioriteeti.
  - **`lookahead`** hindas igas voorus kõiki valimata ankruid. Skautimisfaasis oli mõju vähim \(\ell_1\)-liikumine, mida jooksev skautimispunkt vajab laiendatud mudelis lubatavaks jäämiseks. Kui LP-punkt muutus täisarvuliseks, mõõdeti valede kandidaatide kaalu langust äsja leitud lahendi suhtes ja viigi korral liikumismõju. Kui kõigi ankrute mõju oli null, otsustas sammu 09 prioriteet.
  - **`lookahead_top16`** tegi sama ainult sammu 09 prioriteedi järgi esimese 16 ankru seas.
- **Referentslahend** oli ainult järelkontrolliks. Skript peatub veaga, kui leitud lahend erineb referentsist. Täpse duaali kontrollis `verify_and_select`.
- **Uuriv osa.** Kolm rasket lauda alustasid sammu 08 seisust pärast tõendatud tingimuslikke välistusi. Kasutasime ainult seemet 0.
- **Tõendite eksport pärast katset.** Katseskript salvestas tõendi olemasolu, kuid mitte duaalkordajaid. Eraldi skript koostas iga raske laua lõppmudeli logitud ankrute põhjal uuesti ja lahendas ühesus-LP. Seejärel ratsionaliseeris see duaali. Kui see ei õnnestunud, kasutas skript sammu 10 \(\ell_1\)-duaali taastamist. Iga tõendi kontrollisime täpsete murdudega. Eksport ei olnud eelregistreeritud osa.

### Tulemused

| Laud | `fractionality`, seemned 0–4 | `lookahead` | `lookahead_top16` |
| --- | --- | --- | --- |
| Tdoku 1106 nr 1 | 32✗, 32✗, 32✗, 32✗, 32✗ | 9, 8, 8, 8, 10 | 13, 8, 17, 15, 11 |
| `top95` nr 4 | 6, 5, 5, 5, 4 | 1, 1, 1, 1, 1 | 1, 1, 1, 1, 1 |
| `top95` nr 5 | 2, 3, 1, 1, 1 | 1, 1, 1, 1, 1 | 1, 2, 1, 1, 1 |
| `top95` nr 7 | 4, 3, 6, 14, 13 | 1, 1, 1, 1, 1 | 1, 1, 1, 1, 3 |
| `top95` nr 8 | 2, 2, 2, 2, 20 | 1, 1, 1, 1, 1 | 1, 1, 1, 1, 2 |
| `top95` nr 9 | 27, 4, 7, 8, 18 | 1, 1, 1, 1, 1 | 1, 1, 1, 2, 4 |
| **Seemnete keskmine kogusumma** | **≥ 65,0** | **13,6** | **19,4** |
| LP-lahendamisi kokku | 380 | 13 823 | 1 741 |
| Seinakellaaeg kokku | 98,9 s | 224,7 s | 65,1 s |

✗ tähistab jooksu, mis jõudis 32 ankru piirini lahendit leidmata. `fractionality` summa on seetõttu alampiir.

- **Põhivalim.** `lookahead` ja `lookahead_top16` leidsid lahendi ning täpse tõendi kõigis 30 jooksus. `fractionality` leidis need 25 jooksus 30-st. Tdoku nr 1 puhul ei leidnud ta lahendit ühegi seemnega.
- **Võrdlus oraakliga.** Kõigil viiel `top95` laual leidis `lookahead` lahendi kõigi viie seemnega ühe ankruga, nagu ka sammu 13 oraakel. Tdoku nr 1 puhul vajas ta 8–10 ankrut, oraakel 6.
- **Tasased voorud.** Tdoku nr 1 puhul oli `lookahead`-il 43 voorust 18 sellised, kus kõigi ankrute mõju oli null.
- **Tõendi suurus.** Tdoku nr 1 tõendites oli 581–823 võrrandit ja 1 582–1 971 loodud paariveergu. Täismudelis on paariveerge 21 318.
- **Üheankrulise murdarvulisuse jada.** `top95` nr 4 seemne 0 jooksus valis `fractionality` järjest sama lahtri kaks kandidaati, `r1c7=5` ja `r1c7=6`, ning seejärel samamoodi `r1c9` ja `r2c1`. Sammu 12 kaheksaliikmelises plokis lahenes Tdoku nr 1 seemnega 0 24 ankruga. Siin ei lahenenud see ühegi seemnega 32 ankruga.

| Uurivad rasked lauad, seeme 0 | `fractionality` | `lookahead` | `lookahead_top16` | `lookahead` paariveerud / täismudel |
| --- | --- | --- | --- | --- |
| Norvig `hardest` nr 2 | 32✗ | 16, tõend taastatud eraldi | 32✗ | 2 897 / 18 710 (15,5%) |
| Norvig `hardest` nr 6 | 32✗ | **15, täpne tõend** | 32✗ | 2 860 / 20 468 (14,0%) |
| Tdoku 1106 nr 2 | 32✗ | **13, täpne tõend** | 32✗ | 2 848 / 26 352 (10,8%) |

- **Rasked lauad.** Täielik `lookahead` leidis kõigil kolmel laual õige lahendi 13–16 ankruga. Iga jooks kestis 116–195 s ja tegi umbes 3 000 LP-d. `fractionality` ja `lookahead_top16` ei leidnud 32 ankruga lahendit üheski jooksus.
- **Eksporditud tõendid.** Norvigi nr 6 ja Tdoku nr 2 ratsionaliseeritud HiGHS-i duaalid olid täpsed, vastavalt 1 473 ja 1 239 mittenullise kordajaga. Norvigi nr 2 puhul jäi valede kandidaatide kaal nulliks, kuid kõigi kolme nimetajapiiri korral oli rikutud 94–187 duaalset veerutingimust. Sammu 10 \(\ell_1\)-taastamine leidis 1 572 toerea pealt täpse 1 436 kordajaga tõendi, millel rikutud tingimusi polnud. Eksport kestis kolm sekundit. [Tõendid ja diagnostika](results/step14/lp_blind_lookahead_proofs.json)

[Põhivalimi raport](results/step14/lp_blind_lookahead_main.json) · [Uuriva osa raport](results/step14/lp_blind_lookahead_exploratory.json)

### Interpretatsioon

**H1 ja H2 leidsid kinnitust, H3 lükati ümber.** Täiesti pime ettevaatav valik oli parem kõigil kuuel laual. See vajas keskmiselt 13,6 ankrut, mis on 1,24 korda sammu 13 oraakli 11 ankrut. Piiratud variant vajas 1,43 korda rohkem ankruid kui täielik `lookahead`, mis ületab künnise 1,25. Samas tegi see 7,9 korda vähem LP-sid ja oli põhivalimil kõige kiirem.

**Uuriv osa vastas sammu 08 lahtisele küsimusele.** Kõigil kolmel raskel laual on nüüd täpne tõend, et astme 2 Sherali–Adamsi relaksatsiooni ankrute alammudeli projektsioon on ainult korrektne lahend. Iga täismudeli punkt rahuldab alammudeli võrrandid, nagu sammus 09 kirjeldatud. Seega on ka täismudeli projektsioon nendel algseisudel ühene. Algseis tuli sammu 08 tõendatud tingimuslikest välistustest, mis kehtivad samuti astme 2 mudelis. Selle sammu järel ei ole meie testitud 9 × 9 laudade seas ühtegi teadaolevat juhtu, kus astme 2 mudel jätaks alles murdarvulise punkti. Norvigi nr 2 tõend saadi pärast eelregistreeritud jooksu eraldi duaali taastamisega, seega on see tõend, mitte eelregistreeritud kriteeriumi täitmine.

Rasketel laudadel ei aidanud murdarvulisuse järgi 16 ankru eelvalik. Kasulikud ankrud ei olnud seal skautimispunktis murdarvulised. Odavam ennustaja peab seega leidma ankruid ka väljaspool murdarvulist tuuma.

Ulatus: põhivalimis oli kuus lauda viie seemnega, raskes osas kolm lauda ühe seemnega. Ajad on ühe Windowsi masina üksikjooksud ja LP-de arv sõltub laua suurusest. Põhivalimi ja raske osa käivitusi ei korratud. Rasked tõendid koostati logitud ankrute põhjal deterministlikult uuesti. Kontroll kasutas sama mudeli koostamise koodi, sõltumatut standardteegi kontrollijat neile tõenditele veel pole.

### Otsused

Teeme `lookahead`-ist adaptiivse meetodi peamise valikureegli. `fractionality` ja `lookahead_top16` jäävad võrdlusteks. Kolme raske laua astme 2 küsimus loetakse täpsete tõenditega suletuks. Järgmine kulukitsaskoht on ettevaatavate LP-de arv, Tdoku nr 1 puhul umbes 1 800 jooksu kohta ja rasketel laudadel umbes 3 000. Seda vähendame soojade käivituste või täpsema eelvalikuga, mitte murdarvulisuse eelvalikuga.

### Lahtised küsimused

- Kas sammu 10 sõltumatu kontrollija saab laiendada nii, et see kontrollib ka kolme raske laua tõendeid algsetest etteantud numbritest alates?
- Kas ettevaatavaid LP-sid saab kiirendada simplex'i baasi taaskasutusega? Iga trial-mudel erineb jooksvast ainult ühe ankru ridade võrra.
- Milline eelvalik leiab rasketel laudadel kasulikud ankrud, mis ei ole skautimispunktis murdarvulised?
- Kas pime ettevaatav valik jõuab 16 × 16 laual tõendini mõistliku ajaga?
- Kas leidub üldse ühene 9 × 9 laud, mille astme 2 relaksatsioon jätab alles murdarvulise punkti?

### Reprodutseeritavus

- **Eelregistreeritud katsekood** on commit'is `61001482972b913759e941f8f8828830045eda9b`. Tulemused, ekspordiskript ja tõendid on commit'is `f115ce56aa0e726067098f9e5fc1907d2a1f0fca`.
- **Keskkond** Python 3.12.10 Windowsis, NumPy 2.5.5, SciPy 1.18.1 ja SciPy HiGHS kaustast `.deps`. [Sõltuvused](requirements.txt)
- **Seemned ja piirid** Põhivalimis seemned 0–4, uurivas osas seeme 0. Ühe ankru voorud, ülempiir 32 ankrut, ühe LP ajapiir 15 s ja ekspordi ühesus-LP ajapiir 60 s. Põhivalimi täisjooks kestis umbes 11 minutit ja uuriv osa umbes 26 minutit.
- **Artefaktid** [Katsekood](experiments/lp_blind_lookahead_experiment.py) · [Tõendite eksport](experiments/export_blind_lookahead_proofs.py) · [Duaali taastamine](sudoku_lp/diagnose_adaptive_duals.py)

```powershell
python -m pip install -r requirements.txt
python lp_blind_lookahead_experiment.py main --output lp_blind_lookahead_main.json
python lp_blind_lookahead_experiment.py exploratory --output lp_blind_lookahead_exploratory.json
python export_blind_lookahead_proofs.py --output lp_blind_lookahead_proofs.json
```

## 2026-11-28 · 15 · Raskete laudade tõendite sõltumatu kontroll

### Hüpotees

Sammu 14 kolme raske laua tõendid kehtivad ka siis, kui neid kontrollib projekti katsekoodist sõltumatu standardteegi kontrollija. Kontrollija peab Sudoku võrrandid ise uuesti koostama ja kontrollima kogu ahelat alates etteantud numbritest. Lisaks peab kontrollija tagasi lükkama tõendid, mida on ühes kohas muudetud. Muidu ei ütleks positiivne tulemus midagi. See samm täidab sammu 14 esimese lahtise küsimuse.

### Metoodika

- **Eksport.** Üldistasime sammu 10 ekspordikoodi funktsiooniks, mis võtab lähteraporti, ankrute loendi, lahendi ja duaali. Ilma lisavõtmeta loob kood vana Tdoku 1106 nr 1 paketi. Lisavõtmega `--lookahead` loob samas vormingus paketid sammu 14 tõendifailist `lp_blind_lookahead_proofs.json`. Eksport arvutab uuesti tugeva propagatsiooni duaaltõendi ja tingimuslike välistuste tõendid. Seejärel kontrollib ta, et saadud domeenid kattuksid sammu 08 arhiveeritud domeenidega.
- **Kontroll.** Paketid kontrollis sammu 10 kontrollija `verify_adaptive_certificate.py`. Kontrollijas muudatusi polnud vaja, sest see loeb faili nime argumendist. Kontrollija töötab käsuga `python -I -S` ja kasutab ainult Pythoni standardteeki. See koostab lahtrite, ridade, veergude ja plokkide võrrandid ise. Seejärel kontrollib see täpsete murdudega propagatsiooni duaali, iga tingimusliku välistuse ranget ülempiiri, lõpliku maatriksi iga kordajat, täisarvulise lahendi ja selle paarikorrutiste lubatavust ning duaalseid võrratusi koos nullsihiväärtusega.
- **Negatiivsed kontrollid.** Skript `check_verifier_tamper.py` kopeerib iga paketi ajutisse kausta ja muudab koopias ühe koha. Muudatusi on seitse:
  1. ühe duaalkordaja suurendamine 1/1000 võrra;
  2. ühe duaalrea eemaldamine;
  3. kahe lahtise lahtri numbrite vahetamine;
  4. ühe vale kandidaadi sihikordaja nullimine;
  5. propagatsiooni duaali muutmine;
  6. ühe tingimusliku tõendi kordaja eemaldamine;
  7. ühe paariveeru maatriksikordaja märgi muutmine.

  Muutmata koopia peab kontrolli läbima ja iga muudetud koopia peab saama tagasi lükatud.

### Tulemused

| Pakett | Võrrandid × veerud | Propagatsiooni välistused | Tingimuslikud välistused | Kontroll | Muudetud koopiad tagasi lükatud |
| --- | ---: | ---: | ---: | --- | ---: |
| Tdoku 1106 nr 1, samm 10 | 5 704 × 4 795 | 290 | 28 | läbis | 7 / 7 |
| Norvig `hardest` nr 2 | 3 744 × 3 096 | 316 | 5 | läbis | 7 / 7 |
| Norvig `hardest` nr 6 | 3 588 × 3 068 | 305 | 8 | läbis | 7 / 7 |
| Tdoku 1106 nr 2 | 3 196 × 3 084 | 288 | 6 | läbis | 7 / 7 |

- **Vana pakett ei muutunud.** Üldistatud eksport lõi Tdoku 1106 nr 1 paketi uuesti baidi täpsusega samana.
- **Tingimuslike välistuste arvud** 5, 8 ja 6 kattuvad sammu 08 tabeliga.
- **Tagasilükkamise põhjused** vastasid muudatustele. Muudetud duaali puhul oli põhjus rikutud veeruvõrratus. Muudetud lahendi puhul ei olnud lahend kehtiv: kas number polnud lubatud domeenis või polnud laud korrektne Sudoku. Muudetud sihivektori ja maatriksi puhul ei klappinud need Sudoku võrranditest arvutatuga. Muudetud eeltöötluse puhul oli põhjus propagatsiooni või tingimusliku tõendi rike.
- **Aeg.** Kõigi kolme raske paketi eksport kestis umbes 6 sekundit. Kõik 32 kontrollijooksu kokku (4 paketti × 8 koopiat) võtsid mõne sekundi.

[Paketi kirjeldus](docs/ADAPTIVE_CERTIFICATE.md) · [Norvig nr 2](certificates/lookahead_norvig_hardest_2_certificate.json) · [Norvig nr 6](certificates/lookahead_norvig_hardest_6_certificate.json) · [Tdoku nr 2](certificates/lookahead_tdoku_1106_2_certificate.json)

### Interpretatsioon

**Hüpotees leidis kinnitust.** Kolme raske laua astme 2 ühesustõendid kehtivad ka sõltumatult koostatud võrrandite suhtes ja kogu eeltöötlusahel on kontrollitud etteantud numbritest alates. Seega ei sõltu sammu 14 järeldus enam katsekoodi mudeli koostamisest ega LP-lahendaja arvulisest täpsusest. Negatiivsed kontrollid näitavad, et kontrollija avastab igas tõendi osas vähemalt ühe muudatuse.

Kontrollija kontrollib tõendite aritmeetikat. Kaks matemaatilist sammu on endiselt tõestatud logis, mitte kontrollikoodis. Esimene on sammu 06 argument: kui kandidaadi ülempiir tavalises LP-s on alla 1, sunnib paarimudel selle kandidaadi nulli. Teine on sammu 09 argument: alammudeli nulloptimum kehtib ka täismudelis. Seitse muudatust on näidisvalim, mitte kõigi võimalike rikete ammendav test.

### Otsused

Sammu 14 kolme raske laua astme 2 tulemus on nüüd sõltumatult kontrollitud. Edaspidi ekspordime iga uue täpse tõendi samas vormingus ja kontrollime selle standardteegi kontrollijaga. Negatiivsed kontrollid jäävad korduvkasutatavaks testiks iga kontrollija muudatuse jaoks.

### Lahtised küsimused

- Kas kontrollija peaks ise kontrollima ka sammu 06 ja 09 matemaatilisi samme? Seda saaks teha näiteks formaalse tõendi abil.
- Sammu 14 ülejäänud lahtised küsimused jäävad kehtima: ettevaatavate LP-de kiirendamine, parem eelvalik, 16 × 16 laud ja võimalik murdarvuline vastunäide astme 2 mudelile.

### Reprodutseeritavus

- **Commit** `21398d4c9515fa6ef2368d675c18e6b9038e783f`. Tõendid pärinevad sammu 14 commit'ist `f115ce56aa0e726067098f9e5fc1907d2a1f0fca`.
- **Keskkond** Eksport kasutas Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1 ja SciPy HiGHS-i kaustast `.deps`. Kontrollija ja negatiivsed kontrollid kasutavad ainult Python 3.12 standardteeki käsuga `python -I -S`.
- **Seemned** Juhuslikkust ei kasutatud.
- **Artefaktid** [Ekspordikood](sudoku_lp/export_adaptive_certificate.py) · [Kontrollija](verifier/verify_adaptive_certificate.py) · [Negatiivsed kontrollid](verifier/check_verifier_tamper.py)

```powershell
python export_adaptive_certificate.py
python export_adaptive_certificate.py --lookahead
python -I -S verify_adaptive_certificate.py lookahead_norvig_hardest_2_certificate.json
python -I -S verify_adaptive_certificate.py lookahead_norvig_hardest_6_certificate.json
python -I -S verify_adaptive_certificate.py lookahead_tdoku_1106_2_certificate.json
python -I -S check_verifier_tamper.py
```

## 2026-11-28 · 16 · Vastunäite otsing 50 raskelt foorumiülesandelt

### Hüpotees

Pärast sammu 14 polnud meie testitud 9 × 9 laudade seas ühtegi juhtu, kus astme 2 Sherali–Adamsi relaksatsioon jätaks alles murdarvulise punkti. Raskeid juhte oli aga vähe. Kontrollisime, kas astme 2 relaksatsioon otsustab ilma otsinguta ka juhuslikult valitud raskeimate tuntud ülesannete puhul. Kui ei, siis tahtsime leida laua, kus pime `lookahead` jääb seisma. Selline laud on vastunäite kandidaat.

Eelregistreeritud hüpotees **H1**: iga valimi laud lõpeb klassis `propagation`, `conditioning` või `lookahead_proof`.

### Metoodika

- **Andmed.** Kasutasime Tdoku repo commit'i `af426180dc53aef89b82868e7b3fdfcf42165654` faili `data.zip`. Selle SHA-256 on `9be0601c721ac4e702e3fe097576f025fcb99b216aabfe9dbea37cac43e6bc4f` ja suurus 73 172 132 baiti. Laadisime faili kasutaja loal alla eraldi kausta väljaspool projekti. Zip-faili lahti ei pakitud: Pythoni `zipfile` luges ainult faili `data/puzzles6_forum_hardest_1106`, mille SHA-256 on `45d0afc5892d6797621d7c00f518df8f1483eceb921416984b8687e16128eb06`. Failis on 375 ülesannet. Kolm esimest kattusid sammu 08 kohaliku failiga ja jäid valimist välja. [Tdoku testkogud](https://github.com/t-dillon/tdoku/blob/master/benchmarks/README.md)
- **Valim.** `Random(20261128).sample` valis numbrite 4–375 seast 50 ülesannet. Valim on failis `tdoku_forum_1106_sample50.txt` ja see loositi enne ühegi laua käivitamist.
- **Töövoog laua kohta.**
  1. Ühesuse kontroll ammendava otsinguga, ainult järelkontrolliks.
  2. Sammu 04 tugev propagatsioon.
  3. Sammu 06 tingimuslikud LP-d.
  4. Kui lahtrid jäid lahtiseks, sammu 14 pime `lookahead` skautimisseemnega 0 ja kuni 48 ankruga.
  5. Kui täpset duaali ei saadud, sammu 10 \(\ell_1\)-taastamine.
- **Tulemusklassid.** `propagation`, `conditioning`, `lookahead_proof`, `lookahead_no_dual` ja `unresolved`. Ainult seismajäänud lauad on vastunäite kandidaadid, need saavad eraldi järelkontrolli ja neid ei loeta vastunäideteks.
- **Kontroll enne käivitust.** Eelregistreeringu commit oli `f8e00b85d4905e0451b58309aef413f05396f8e5`. Proovijooks sammu 14 Tdoku nr 2 peal, mis valimisse ei kuulu, kordas täpselt sama tulemust: 13 ankrut, 2 848 paari ja 1 239 toerida.
- **Muudatus 1** on commit'is `ca566ede3c72aab9506a36259bc9c29e7565a4d7`. Esimene jooks käis järjestikku ja jäi esimese laua (nr 11) juurde 43 minutiks ilma ühegi salvestatud tulemuseta. Peatasime selle ja panime muudatuse kirja enne ühegi tulemuse nägemist. Muudatused olid järgmised:
  - 14 ühelõimelist paralleelset töötajat;
  - edenemise logi iga vooru järel;
  - 1 200-sekundiline ajaeelarve laua kohta;
  - uus klass `unresolved_budget`, mis loetakse H1 vastu, kuid mitte vastunäiteks.

  Enne käivitust kontrollisime, et `run()` vaikeväärtused annavad sammu 14 tulemuse muutmata, ja et 20-sekundiline eelarve peatab Tdoku nr 2 õigesti.
- **Tõendid.** Iga `lookahead_proof` pakiti sammu 15 vormingus ja kontrolliti standardteegi kontrollijaga. Pakettidele tegime ka sammu 15 negatiivsed kontrollid.

### Tulemused

| Klass | Laudu | Märkus |
| --- | ---: | --- |
| `propagation` | 0 | Pärast tugevat propagatsiooni jäi lahti 54–60 lahtrit |
| `conditioning` | 5 | Lauad lahenesid tingimuslike LP-dega 3–8 sekundiga |
| `lookahead_proof` | **15** | 8–20 ankrut, mediaan 13; aega 75–931 s, mediaan 220 s; 1 775–4 812 LP-d |
| `lookahead_no_dual` | 0 | |
| `unresolved` | 0 | Ükski laud ei jõudnud 48 ankru piirini ega lõppenud positiivse valede kandidaatide kaaluga |
| `unresolved_budget` | 30 | Kõik olid 17–22 ankruga veel skautimisfaasis, lahendit polnud leitud |

- **Tõendid.** Kõigi 15 tõendi HiGHS-i duaal ratsionaliseerus otse ja \(\ell_1\)-taastamist polnud vaja. Tõendites oli 472–1 617 toerida. Kõik 15 paketti läbisid standardteegi kontrolli. 105 muudetud koopiast lükati tagasi 104. Ühel laual (nr 174) polnud tingimuslikke välistusi, nii et selle kohta tingimusliku tõendi muutmise test ei kehtinud. Muutmata koopiad läbisid kontrolli. Sammu 10 ja 15 neli varasemat paketti läbisid samuti uuesti.
- **Tingimuslikud LP-d** aitasid vähe. 45 lahtiseks jäänud laua seast 15 ei saanud ühtegi tingimuslikku välistust ja välistuste mediaan oli 1.
- **Laua suurus.** Eelarve otsa saanud laudadel oli lahtisi kandidaate 223–255 ja tõendiga laudadel 200–253. Lahtiste lahtrite arvu poolest need kaks rühma ei erinenud.
- **Aeg.** Kaks pikimat tõendijooksu kestsid 927 ja 931 sekundit. Eelarve otsa saanud laudadel kestis üks voor lõpuks umbes minuti, sest igas voorus hinnati umbes 230 ankrut järjest suurema mudeliga. Kogu paralleelne jooks kestis umbes 60 minutit.

[Laudade tulemused koos ankrute, domeenide ja duaalidega](results/step16/lp_forum_sweep.jsonl) · [Edenemise logi](results/step16/lp_forum_sweep_progress.log) · [Valim](data/tdoku_forum_1106_sample50.txt)

### Interpretatsioon

**H1 ei leidnud eelregistreeritud kujul kinnitust**, sest 30 laual 50-st sai ajaeelarve otsa. Samas **vastunäidet ei leitud**. Ükski laud ei jõudnud ankrupiirini ega jäänud seisma positiivse valede kandidaatide kaaluga. Kõik 30 eelarvelauda katkestati skautimisfaasis keskel. See näitab arvutuskulu piiri, mitte murdarvulist punkti. Tõendini jõudnud lauad vajasid kuni 931 sekundit, nii et 20-minutiline eelarve oli kokkulepitud ajapiir, mitte meetodi loomulik piir.

Täpselt kontrollitud astme 2 ühesustõendeid on raskete foorumilaudade kohta nüüd 15 uut. Neid toetab sõltumatu kontrollija. Koos sammudega 08–15 ei ole ühelgi meie uuritud ühesel 9 × 9 laual veel leitud astme 2 relaksatsiooni murdarvulist punkti. Selle juhuvalimi põhjal ei saa aga öelda, kas 30 eelarvelauda lahenevad. Ülejäänud 325 foorumiülesande kohta tulemus otse ei käi.

Peamine kitsaskoht on ettevaatava valiku hind. Iga voor lahendab umbes 230 LP-d ja nende suurus kasvab ankrute arvuga.

### Otsused

Valimit ja tulemusi enam ümber ei klassifitseeri. 30 eelarvelauda on järelkontrolli nimekiri. Enne järelkontrolli kiirendame ettevaatavat valikut (samm 17), kasutades soojasid käivitusi ja/või voorusiseseid paralleelseid trial-LP-sid. Järelkontrollis käivitame need 30 lauda uuesti oluliselt suurema eelarvega ja paneme kriteeriumid kirja enne käivitust.

### Lahtised küsimused

- Kas 30 eelarvelauda lahenevad pikema eelarvega? Kas mõni neist jääb seisma ankrupiiril, mis teeks sellest tõelise vastunäite kandidaadi?
- Kui palju kiirendavad simplex'i soojad käivitused ja voorusisene paralleelsus ühe vooru 230 trial-LP-d?
- Miks aitavad tingimuslikud LP-d nendel laudadel nii vähe, kui sammu 08 Norvigi `top95` laudadel need tavaliselt lahendasid?

### Reprodutseeritavus

- **Commit'id**
  - `f8e00b85d4905e0451b58309aef413f05396f8e5`: eelregistreering ja valim;
  - `ca566ede3c72aab9506a36259bc9c29e7565a4d7`: muudatus 1;
  - `864be728eb13e973fc779426faba7441a1b4cd4b`: tulemused, edenemise logi ja kontrollija negatiivsete testide parandus.
- **Keskkond** Python 3.12.10 Windowsis, NumPy 2.5.5, SciPy 1.18.1 ja SciPy HiGHS kaustast `.deps`. Masin oli Intel i7-13700K (16 tuuma), kasutusel 14 töötajat. Kontrollija vajab ainult standardteeki. Ajad sõltuvad masinast ja koormusest, seega eelarvelaudade arv võib teises keskkonnas erineda.
- **Seemned** Valimi seeme 20261128 ja skautimise seeme 0.
- **Andmed** `data.zip` ei ole Gitis. Selle URL ja räsid on eespool ning skript kontrollib räsisid enne valimi loosimist. Tõendipaketid (umbes 4,7 MiB) asuvad Giti-välises kaustas `certificates_forum_sample/` ja need luuakse JSONL-failist uuesti käsuga `package`.
- **Artefaktid** [Katsekood](experiments/lp_forum_sweep.py) · [Kontrollija](verifier/verify_adaptive_certificate.py) · [Negatiivsed kontrollid](verifier/check_verifier_tamper.py)

```powershell
python -m pip install -r requirements.txt
python lp_forum_sweep.py sample <tee>\data.zip
python lp_forum_sweep.py run
python lp_forum_sweep.py package
python -I -S check_verifier_tamper.py certificates_forum_sample\forum1106_19_certificate.json
```

## 2026-11-28 · 17 · Soojalt käivitatud ettevaatavad LP-d

### Hüpotees

Sammus 16 sai 30 laual 50-st ajaeelarve otsa. Peamine kulu on pimeda ettevaatava valiku trial-LP-d: igas voorus umbes 230 LP-d, mis kõik lahendati nullist. Iga trial-mudel erineb jooksvast mudelist ainult ühe ankru ridade ja uute paariveergude võrra. Kontrollisime, kas simplex'i optimaalse baasi taaskasutamine trial-LP-de vahel kiirendab valikut nii, et ankrute valik ei muutu.

Enne täiskäivitust fikseerisime commit'is `dda37f072cc8221c82a48393b05accf517b7cc4e` kaks hüpoteesi.

- **H1.** Soe valik annab sama ankrujada ja tulemuse kui sammu 14 arhiveeritud jooksud. Kontrolliks on 30 põhivalimi jooksu ja kolm rasket lauda.
- **H2.** Kolmel raskel laual on külma valiku summaarne seinakellaaeg vähemalt kaks korda suurem kui soojal. Mõlemad käivitatakse uuesti samas protsessis, laud laua järel vaheldumisi.

### Metoodika

- **Teostus.** [`lp_lookahead_warm.py`](experiments/lp_lookahead_warm.py) laadib iga vooru alguses kaks mudelit HiGHS-i, kumbki üks kord.
  - Liikumismudel lahendab \(\min\sum(p+q)\) tingimustel \(x-p+q=x_S\).
  - Pärast lahendi leidmist lisandub valede kandidaatide kaalu mudel.

  Iga trial lisab ühe ankru read ja uued paariveerud, lahendab dual simplex'iga salvestatud optimaalsest baasist, kustutab lisatud read ja veerud ning taastab baasi. Seaded olid `presolve=off`, ühe lõimega simplex ja HiGHS `highspy` 1.16.0. [HiGHS-i juhend mudeli muutmise ja baasi kohta](https://github.com/ERGO-Code/HiGHS/blob/master/docs/src/guide/further.md)
- **Liides.** `run(..., warm=True)` kasutab sooja versiooni. Vaikeväärtusega `warm=False` andis `run()` sammu 14 tulemuse muutmata. Kontroll tehti `top95` nr 4 seemne 0 peal enne eelregistreerimist.
- **Eelkontroll.** Tdoku 1106 nr 2 olekus, kus oli neli ankrut, võrdlesime iga seitsmenda kandidaadi sooja ja külma väärtust. Suurim erinevus oli \(7\times10^{-15}\) ja soe versioon oli umbes neli korda kiirem.
- **Esimene katse ja parandus.** Esimene täiskäivitus läbis põhivalimi, kuid peatus esimesel raskel laual veaga `Time limit reached`. HiGHS mõõdab `time_limit` väärtust ühe `Highs` objekti kumulatiivse tööaja suhtes. Kui ühe vooru trial-LP-d olid kokku kulutanud 15 sekundit, peatus iga järgmine trial. Parandus commit'is `ac10c1ade313e75450b169584b6131f84d041ce8` nihutab ajapiiri enne iga lahendust edasi, nii et see kehtib taas iga lahenduse kohta eraldi. Seejärel käivitasime kogu katse uuesti. [Esimese katse logi](results/step17/lp_warm_benchmark_attempt1.log)

### Tulemused

| Laud | Jooksud | Sama ankrujada | Soe aeg | Võrdlusaeg | Kiirendus |
| --- | ---: | ---: | ---: | ---: | ---: |
| Tdoku 1106 nr 1 | 5 | 5 / 5 | 104,9 s | 197,5 s, arhiivist | 1,88× |
| `top95` nr 4, 5, 7, 8, 9 | 25 | 25 / 25 | 13,5 s | 27,2 s, arhiivist | 2,0× |
| Norvig `hardest` nr 2 | 1 | jah | 184,4 s | 290,6 s, uuesti | 1,58× |
| Norvig `hardest` nr 6 | 1 | jah | 127,0 s | 173,6 s, uuesti | 1,37× |
| Tdoku 1106 nr 2 | 1 | jah | 83,0 s | 207,3 s, uuesti | 2,50× |
| **Rasked lauad kokku** | 3 | 3 / 3 | **394,4 s** | **671,5 s** | **1,70×** |

- **H1.** Kõik 33 sooja jooksu andsid sama ankrujada, sama tõendi olemasolu ja sama lahendi leidmise hetke nagu sammu 14 arhiiv. Ka kolm uuesti tehtud külma jooksu kattusid arhiiviga.
- **LP-de arv.** Soe versioon lahendas iga vooru alguses ühe või kaks lisa-LP-d baasmudelite laadimiseks. Näiteks Norvigi nr 2 puhul oli neid kokku 3 098, külmal versioonil 3 082.
- **Aegade võrreldavus.** Uuesti tehtud külmad jooksud olid sammu 14 omadest aeglasemad, Norvigi nr 2 puhul 291 s vs 195 s. Põhivalimi kiirendus on arvutatud sammu 14 arhiivi aegade suhtes ja on seetõttu vähem kindel kui raskete laudade samas protsessis mõõdetud suhe.

[Katseraport](results/step17/lp_warm_benchmark.json) · [Edenemise logi](results/step17/lp_warm_benchmark_progress.log)

### Interpretatsioon

**H1 leidis kinnitust.** Soe käivitus ei muuda valikut ja on seega korrektne asendus külmale versioonile. **H2 lükati ümber.** Raskete laudade summaarne kiirendus oli 1,70×, mis jääb eelregistreeritud künnisest 2× alla. Kiirendus kõikus laua kaupa 1,37–2,50×. Varajastes olekutes oli see suurem, umbes 4× eelkontrollis. Hilistes voorudes lisab üks ankur sadu ridu, mille järel vajab dual simplex palju iteratsioone. Lisaks võtavad lisamine, kustutamine ja baasi taastamine osa võidust. Profileerimata jääb, milline neist osadest domineerib.

Praktiline mõju: 1,7-kordne kiirendus ei piisa üksi sellele, et sammu 16 eelarvelauad 20 minutiga lahenduksid. Nende skautimine katkes 17–22 ankru juures ja tõendini jõudnud lauad vajasid kuni 20 ankrut.

### Otsused

Kasutame edaspidi `warm=True` vaikimisi, sest valik on identne ja jooks kiirem. Sammu 16 järelkontrolliks on vaja suuremat eelarvet või muud kiirendust. Järgmine kandidaat on voorusisene paralleelsus, mis lühendab ühe laua aega. Kogu läbilaskevõime 30 laua puhul jääb tuumade arvu tõttu samaks. Teine kandidaat on odav eelsõel, mis jätab vahele trial-LP-d, mille liikumismõju on kindlasti null.

### Lahtised küsimused

- Milline osa sooja trial-LP ajast kulub simplex'i iteratsioonidele ja milline mudeli muutmisele?
- Kas osa ankruid saab ilma LP-ta välistada? Varajastes olekutes oli üle poole ankrute mõju null.
- Kui suur eelarve on vaja, et sammu 16 30 lauda jõuaksid tõendini või ankrupiirini?

### Reprodutseeritavus

- **Commit'id**
  - `dda37f072cc8221c82a48393b05accf517b7cc4e`: eelregistreering ja soe teostus;
  - `ac10c1ade313e75450b169584b6131f84d041ce8`: ajapiiri parandus;
  - `3e647cd452f4ea2522e2c3e0e91d64dab50137cf`: tulemused ja mõlema katse logid.
- **Keskkond** Python 3.12.10 Windowsis, NumPy 2.5.5, SciPy 1.18.1 ja `highspy` 1.16.0 kaustast `.deps`. [Sõltuvused](requirements-incremental.txt) Masin oli Intel i7-13700K ja katse töötas üksi ühes protsessis. Ajad sõltuvad masinast ja koormusest.
- **Seemned** Põhivalimis skautimisseemned 0–4, rasketel laudadel seeme 0.
- **Artefaktid** [Soe teostus](experiments/lp_lookahead_warm.py) · [Katsekood](experiments/lp_warm_benchmark.py)

```powershell
python -m pip install -r requirements-incremental.txt
python lp_warm_benchmark.py --output lp_warm_benchmark.json
```

## 2026-11-28 · 18 · Trial-LP-de profiil ja nullmõju eelsõel

### Hüpotees

Sammus 17 kiirendas soe käivitus rasketel laudadel valikut vaid 1,70 korda. Uurisime kahte asja. Esiteks, kuhu sooja trial-LP aeg kulub. Teiseks, kas trial-LP-d, mille mõju on kindlalt null, saab odava ja korrektse eelsõelaga vahele jätta nii, et valik ei muutu.

Pärast uurivat profiili fikseerisime enne täiskäivitust commit'is `b8c0ae22340f6b6ee9f264cd64c43aad111d3503` kaks hüpoteesi.

- **H1.** Valik `warm=True, screen=True` annab sama ankrujada ja tulemuse kui sammu 14 arhiveeritud jooksud. Kontrolliks on 30 põhivalimi jooksu ja kolm rasket lauda.
- **H2.** Kolmel raskel laual on sooja valiku summaarne aeg ilma eelsõelata vähemalt 1,5 korda suurem kui eelsõelaga. Mõlemad käivitatakse uuesti samas protsessis vaheldumisi.

### Metoodika

- **Profiil (uuriv).** Kolme raske laua salvestatud ankrujadadest võtsime iga laua kohta neli skautimisfaasi olekut: 0, umbes kolmandik, umbes kaks kolmandikku ja viimane ankur enne lõppu. Igas olekus mõõtsime iga valimata ankru sooja trial-LP aega nelja osana: rea koostamine, HiGHS-i lisamine, simplex ning kustutamine koos baasi taastamisega. Lisaks loendasime simplex'i iteratsioonid. [Profiili kood](experiments/profile_lookahead_trials.py)
- **Eelsõel.** Hoiame fikseerituna jooksva LP-punkti \(x_S\) ja selle paarimuutujate väärtused \(y^\*\). Seejärel küsime, kas ankru \(a\) korrutisvõrrandid on rahuldatavad ainult tema uute paariveergude abil. Tegu on väikese lubatavus-LP-ga, milles on umbes 300 rida. Kui vastus on jah, jääb punkt \((x_S,y^\*)\) laiendatud mudelis lubatavaks. Siis on vähim liikumine null ja ka valede kandidaatide maksimaalne kaal ei vähene. Selline ankur saab skoori \((0,0)\) ilma trial-LP-ta. Kui vastus on ei, otsustab trial-LP nagu varem. Lubatavuse tolerants oli \(10^{-9}\).
- **Liides.** Uus valik on `run(..., warm=True, screen=True)`. Vaikeväärtustega andis `run()` sammu 14 tulemuse muutmata.

### Tulemused

**Profiil.** Aega mõõdeti nelja oleku kohta laua kohta.

| Laud | Ankruid | Simplex | Muud osad | Iteratsioone trial-LP kohta | Nullmõjuga trial-LP-d | Eelsõel tabas |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Norvig `hardest` nr 2 | 0 / 5 / 10 / 15 | 0,3 / 5,9 / 22,7 / 33,4 s | 0,1–0,2 s | 98 / 406 / 850 / 1 386 | 199 / 103 / 44 / 127 | 199 / 77 / 19 / 116 |
| Norvig `hardest` nr 6 | 0 / 5 / 10 / 14 | 0,5 / 3,2 / 11,8 / 18,2 s | 0,2 s | 107 / 269 / 641 / 768 | 208 / 159 / 138 / 161 | 208 / 98 / 49 / 127 |
| Tdoku 1106 nr 2 | 0 / 4 / 8 / 12 | 0,4 / 2,0 / 6,7 / 32,8 s | 0,2–0,3 s | 80 / 109 / 214 / 1 202 | 236 / 232 / 198 / 149 | 236 / 62 / 39 / 117 |

- **Simplex võtab peaaegu kogu aja.** Rea koostamine, lisamine ja baasi taastamine võtsid kokku umbes 0,2–0,3 s oleku kohta.
- **Eelsõel oli korrektne.** See ei märkinud üheski olekus nulliks ühtegi ankrut, mille trial-LP mõju oli ümardatult positiivne. Samas leidis see 8–100% tegelikest nullmõjudest ja kulutas oleku kohta 0,5–1,2 s.

**Täiskatse.** [Katseraport](results/step18/lp_screen_benchmark.json) · [Edenemise logi](results/step18/lp_screen_benchmark_progress.log)

| Laud | Soe | Soe + eelsõel | Kiirendus | Vahele jäetud trial-LP-d | LP-sid, soe → eelsõelaga |
| --- | ---: | ---: | ---: | ---: | ---: |
| Norvig `hardest` nr 2 | 237,5 s | 199,5 s | 1,19× | 1 117 | 3 098 → 1 981 |
| Norvig `hardest` nr 6 | 124,2 s | 123,1 s | 1,01× | 1 529 | 3 047 → 1 518 |
| Tdoku 1106 nr 2 | 105,2 s | 107,7 s | 0,98× | 1 097 | 3 018 → 1 921 |
| **Kokku** | **466,8 s** | **430,3 s** | **1,08×** | 3 743 | 9 163 → 5 420 |

- **H1.** Kõik 33 eelsõelaga jooksu andsid sama ankrujada ja tulemuse kui sammu 14 arhiiv.
- **H2.** Eelsõel jättis vahele 36–50% trial-LP-dest, kuid summaarne kiirendus oli ainult 1,08×.
- **Põhivalim.** Põhivalimi `top95` laudadel läks eelsõelaga variant sammu 17 sooja jooksuga võrreldes umbes kaks korda aeglasemaks, 1–2 s → 2–7 s. Tdoku nr 1 puhul oli aeg 97,9 s, sammus 17 104,9 s. Need võrdlused põhinevad eri jooksudel.

### Interpretatsioon

**H1 leidis kinnitust ja H2 lükati ümber.** Eelsõel on korrektne ja ei muuda valikut, kuid praktilist kiirendust ei andnud. Kõige tõenäolisem seletus: vahele jäetud nullmõjuga trial-LP-d olid juba odavad. Kui jooksev punkt jääb lubatavaks, vajab dual simplex vähe pöördeid. Seda toetab profiili olek 0, kus kõik 199–236 trial-LP-d olid nullmõjuga ja võtsid kokku vaid 0,3–0,5 s. Kogu kulu on positiivse mõjuga trial-LP-des, mis vajavad tuhandeid iteratsioone. Iteratsioone trial-LP kaupa me eraldi ei salvestanud, seega jääb see seletus kinnitamata. Väikestel laudadel on eelsõela Pythoni ja `linprog`-i püsikulu suurem kui säästetud LP-de hind.

Samme 17 ja 18 kokku võttes ei vähenda aega märkimisväärselt ei soe käivitus ega nullmõju eelsõel. Ühe raske laua kulu määravad positiivse mõjuga trial-LP-d, mida on hilistes voorudes 40–150, ja nende pikad simplex'i jooksud.

### Otsused

`screen=True` jääb valikuliseks ja seda vaikimisi ei kasuta. `warm=True` jääb kasutusele. Edasine kiirendus peab vähendama kas positiivse mõjuga trial-LP-de arvu või nende hinda. Võimalikud suunad on:

- valida ühest ettevaatusvoorust mitu parimat ankrut, mis vähendab voorude arvu, kuid võib suurendada ankrute arvu;
- lahendada trial-LP-d vooru sees paralleelselt;
- kasutada ülempiire, millega saab katkestada trial-LP-d, mis ei saa enam parimat ületada.

### Lahtised küsimused

- Kui palju iteratsioone kulub positiivse ja nullmõjuga trial-LP-dele eraldi? Selle saab mõõta profiili laiendusega.
- Kas iga vooru kaks või neli parimat ankrut säilitavad tõendini jõudmise ja kui palju vähendavad nad voorude arvu?
- Sammu 16 30 eelarvelaua järelkontroll ootab endiselt kiiremat või pikema eelarvega jooksu.

### Reprodutseeritavus

- **Commit'id**
  - `b8c0ae22340f6b6ee9f264cd64c43aad111d3503`: profiil, eelsõel ja eelregistreering;
  - `693a948ecd538e349ff97f6177184916566a6299`: tulemused.
- **Keskkond** Python 3.12.10 Windowsis, NumPy 2.5.5, SciPy 1.18.1 ja `highspy` 1.16.0 kaustast `.deps`. Masin oli Intel i7-13700K ja katse töötas ühes protsessis. Ajad sõltuvad masinast ja koormusest. Sammus 17 kestis Norvigi nr 2 soe jooks 184 s, siin 237 s.
- **Seemned** Põhivalimis skautimisseemned 0–4, rasketel laudadel seeme 0.
- **Artefaktid** [Profiili kood](experiments/profile_lookahead_trials.py) · [Profiil](results/step18/lp_lookahead_profile.json) · [Eelsõel ja soe teostus](experiments/lp_lookahead_warm.py) · [Katsekood](experiments/lp_screen_benchmark.py)

```powershell
python -m pip install -r requirements-incremental.txt
python profile_lookahead_trials.py --output lp_lookahead_profile.json
python lp_screen_benchmark.py --output lp_screen_benchmark.json
```

## 2026-11-28 · 19 · Mitu ettevaatavat ankrut ühes voorus

### Hüpotees

Sammud 17 ja 18 näitasid, et ühe raske laua kulu tuleb positiivse mõjuga trial-LP-dest. Selliseid on igas voorus kümneid ja neid on vaja iga vooru jaoks. Kontrollisime, kas mitme parima ankru lisamine ühes voorus vähendab voorude arvu ja arvutustööd.

Kasutaja tõi välja olulise nüansi: üksikmõjud ei pruugi kirjeldada ühist mõju. Kaks kasulikku ankrut võivad sisaldada sama infot, kaks nõrka aga võivad koos olla tugevad. Seepärast mõõtsime iga mitme ankruga vooru järel valitud ankrute ühise mõju.

Enne täiskäivitust fikseerisime commit'is `9e28ceefc350c1701b063be9fc47fdb1ab9567f2` neli hüpoteesi. Valimid A ja B on kirjeldatud metoodikas.

- **H1.** A+B peale kokku vajab batch2 kõige rohkem 60% ja batch4 kõige rohkem 40% baseline'i voorudest.
- **H2.** Valimis B vajab batch4 vähem simplex'i iteratsioone kui baseline.
- **H3.** batch2 ja batch4 jõuavad täpse tõendini kõigis 33 A+B jooksus.
- **H4.** A+B peale kokku vajab adaptive vähem voore kui baseline ja vähem ankruid kui batch4.

Enne eelregistreerimist tegime ühe koodikontrolli: Tdoku 1106 nr 1, seeme 0.

### Metoodika

- **Variandid.** Kõik kasutasid sooja käivitusega pimedat `lookahead`-i ja ankrupiiri 48.
  - `baseline` lisab vooru kohta ühe parima ankru, nagu sammus 14.
  - `batch2` ja `batch4` lisavad vastavalt kaks ja neli parimat.
  - `adaptive` lisab kuni neli parimat ankrut, mille mõju on vähemalt pool parimast. Kui kõigi mõju on null, lisab see ühe.
- **Ühine mõju.** Iga mitme ankruga vooru järel lahendasime ühe diagnostilise LP. See mõõtis kõigi valitud ankrute koosmõju sama punkti suhtes: skautimisfaasis liikumise ja ühesusfaasis valede kandidaatide kaalu languse. Liigitus:
  - **üleliigne:** ühine mõju ei ületa parimat üksikmõju;
  - **osaline:** ühine mõju on parimast üksikmõjust suurem, kuid alla üksikmõjude summa;
  - **sünergiline:** ühine mõju ületab üksikmõjude summa.

  Diagnostika aeg arvati ajamõõtmistest maha.
- **Valimid.**
  - **A:** kuus põhilauda, seemned 0–4.
  - **B:** kolm rasket lauda, seeme 0.
  - **C (uuriv):** sammu 16 kuus väikseima numbriga eelarvelauda (11, 33, 62, 88, 97 ja 101), seeme 0, eelarve 1 200 s.

  Kõik 156 tööd jooksid 14 ühelõimelises protsessis. Peamine kulumõõt on simplex'i iteratsioonide arv. Seinakellaajad on mõõdetud koormuse all ja seetõttu müraga.
- **Esimene katse katkes.** Ühe sooja trial-LP lahendamine ületas 14-kordse koormuse all sammust 14 päritud 15-sekundilise ajapiiri. Kood käsitles seda kriitilise veana ja peatas kogu benchmark'i. Kuna tulemused kirjutati faili alles lõpus, läks kaotsi umbes 40 minutit arvutust. Alles jäid vaid neli C-valimi kokkuvõtterida. A- ja B-valimi tulemusi selleks hetkeks ei nähtud. [Esimese katse logi](results/step19/lp_batch_benchmark_attempt1.log)
- **Muudatus 1** on commit'ides `3863127f3d37f5cdd5f2075fc6f8ba3bc72e6026` ja `65545236b196d44c42b1deaf84fa258e8f4b891d`:
  - LP ajapiir on 120 s;
  - ühe töö viga salvestatakse tulemusena ja ülejäänud tööd jätkuvad;
  - iga tulemus kirjutatakse kohe JSONL-faili ja jooks saab sealt jätkata.

  Esimene muudatuse commit sisaldas süntaksiviga: reavahetuse escape-jada muutus failis päris reavahetuseks ja käskude ahel jätkus ebaõnnestunud impordikontrollist hoolimata. Teine commit parandas selle. Hüpoteesid, variandid ja valimid jäid samaks.
- **Muudatuse kahe silma vahele jäänud piir.** Ühise mõju diagnostiline LP kasutas teise mooduli 15-sekundilist piiri, mida muudatus ei hõlmanud. C-valimi laual nr 88 katkes seetõttu batch4 töö. See salvestati veana ega peatanud jooksu.

### Tulemused

| A+B, 33 jooksu | Voorud | Ankrud | Simplex'i iteratsioonid | Paariveerud | Täpne tõend | Aeg koormuse all |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| baseline | 112 | 112 | 6,82 mln | 21 353 | 32 / 33 | 762 s |
| batch2 | 82 (73%) | 164 | **5,67 mln** | 30 605 | **33 / 33** | 795 s |
| batch4 | 67 (60%) | 268 | 5,74 mln | 49 113 | 32 / 33 | 1 161 s |
| adaptive | 92 (82%) | 248 | 6,56 mln | 44 881 | 32 / 33 | 1 021 s |

| B, 3 rasket lauda | Voorud | Ankrud | Iteratsioonid | Täpne tõend |
| --- | ---: | ---: | ---: | ---: |
| baseline | 44 | 44 | 4,38 mln | 2 / 3 |
| batch2 | 25 | 50 | **3,10 mln** | 3 / 3 |
| batch4 | 20 | 80 | 3,47 mln | 3 / 3 |
| adaptive | 28 | 80 | 3,75 mln | 2 / 3 |

- **Tõendita jooksud.** Kõik viis tõendita lõppenud A+B jooksu jõudsid lahendini ja nende valede kandidaatide kaal läks arvuliselt nulli. Puudu jäi ainult ratsionaliseeritud duaal. Need jooksud olid:
  - Norvig `hardest` nr 2 baseline'i ja adaptive'iga. Sammus 14 taastati sama laua baseline'i tõend \(\ell_1\)-meetodiga;
  - Tdoku 1106 nr 1 batch4-ga, seemnega 1.
- **Põhivalimi `top95` lauad** lahenesid kõigi variantidega ühe vooruga. Need 25 vooru ei saa väheneda.
- **Ühine mõju mitme ankruga voorudes.** Arvestatud on ainult voorud, kus vähemalt ühe ankru mõju oli positiivne.

| Variant | Üleliigne | Osaline | Sünergiline | Kõigi mõju null |
| --- | ---: | ---: | ---: | ---: |
| batch2 | 66 (49%) | 57 (42%) | 12 (9%) | 33 |
| batch4 | 39 (42%) | 47 (51%) | 6 (7%) | 19 |
| adaptive | 51 (53%) | 45 (46%) | 1 (1%) | 0 |

  Adaptive'i ridadesse kuulub lisaks üks täpselt aditiivne voor.

| C (uuriv), 6 eelarvelauda | Täpne tõend | Null kaal, duaal puudub | Eelarve sai otsa | Viga |
| --- | ---: | ---: | ---: | ---: |
| baseline | 0 | 0 | 6 | 0 |
| batch2 | 0 | 1 (nr 62) | 5 | 0 |
| batch4 | 1 (nr 33) | 0 | 4 | 1 (nr 88, diagnostika) |
| adaptive | 1 (nr 62) | 1 (nr 33) | 4 | 0 |

[Katseraport](results/step19/lp_batch_benchmark.json) · [Tulemused töö kaupa](results/step19/lp_batch_benchmark.jsonl) · [Edenemise logi](results/step19/lp_batch_benchmark_progress.log)

### Interpretatsioon

- **H1 lükati ümber.** Voorud vähenesid batch2 puhul 73%-ni ja batch4 puhul 60%-ni, mitte 60% ja 40% piirini. Osaliselt on see struktuurne, sest 25 `top95` vooru ei saa väheneda. Ka ilma nendeta oli osakaal 66% ja 48%.
- **H2 leidis kinnitust.** Valimis B tegi batch4 21% vähem iteratsioone kui baseline. batch2 tegi isegi 29% vähem.
- **H3 täitus batch2 puhul ja lükati ümber batch4 puhul**, kus üks jooks jäi täpse duaalita. Sama juhtus ka baseline'il.
- **H4 täitus formaalselt.** adaptive vajas vähem voore kui baseline ja vähem ankruid kui batch4, kuid iteratsioonide poolest ei olnud see baseline'ist parem.

**Kasutaja nüanss leidis andmetes selge kinnituse.** Peaaegu pooltes mitme ankruga voorudes oli ühine mõju mitte suurem kui parim üksikmõju: teised ankrud ei lisanud mõõdetavat infot. Sünergiat esines harva (1–9%). Pelgalt nelja parima valimine lisab seega palju üleliigseid seoseid. See suurendab mudelit (batch4 puhul +130% paariveerge), nii et ühe iteratsiooni hind kasvab. Selle tõttu ei olnud batch4 koormuse all mõõdetuna kiirem, kuigi iteratsioone oli vähem.

Parim tasakaal oli batch2-l: 17% vähem iteratsioone (rasketel laudadel 29%) ja täpne tõend kõigil A+B jooksudel. Hinnaks oli umbes 43% suurem mudel. Uurivas osas jõudsid mitme ankru variandid kahel eelarvelaual (nr 33 ja 62) lahendi ja nullkaaluni, millest kaks lõppesid täpse tõendiga. Need kaks lauda pole vastunäited. Baseline ei jõudnud 20 minutiga ühelgi C-laual lahendini.

Ulatus: üks skautimisseeme valimites B ja C, ajad mõõdetud 14-kordse koormuse all ning C-valimis ainult kuus lauda.

### Otsused

- Edasistes katsetes kasutame võrdlusalusena nii baseline'i kui ka batch2.
- batch4 ja adaptive praegusel kujul edasi ei arenda.
- Järgmine samm tuleb kasutaja ettepaneku järgi. Esmalt salvestusjooks, mis talletab iga vooru kõigi ankrute skoorid ja trial-LP-de iteratsioonid. Seejärel analüüs võrguühenduseta: skooride ajaline stabiilsus, laisa ja mitmeastmelise valiku simulatsioon ning odavad tõestatud ülempiirid. Alles siis teeme uue implementatsiooni.
- Üksteist täiendavate ankrute valik on uus hüpotees. Kandidaatideks on sammu 11 võrgustikutunnused, mida saaks kasutada ankrugrupi koostamisel.
- Insenerivõlg. Kõik LP-põhised ajapiirid tuleb ühtlustada või siduda ainult laua eelarvega. Kaks järjestikust katkestust tulid päritud 15-sekundilistest piiridest.

### Lahtised küsimused

- Kas viie nullkaaluga ja duaalita jooksu tõendid on sammu 10 \(\ell_1\)-taastamisega täpsed? Kas C-valimi nr 33 ja 62 lisanduvad seeläbi kinnitatud tõendite hulka?
- Kas üleliigsust saab ette ennustada, näiteks ankrute ühiste konfliktinaabrite või mõju struktuuri järgi?
- Kas üleliigsuse vältimisega valitud kaks ankrut annavad batch2-st parema tulemuse?

### Reprodutseeritavus

- **Commit'id**
  - `9e28ceefc350c1701b063be9fc47fdb1ab9567f2`: eelregistreering ja teostus;
  - `3863127f3d37f5cdd5f2075fc6f8ba3bc72e6026` ja `65545236b196d44c42b1deaf84fa258e8f4b891d`: muudatus 1 ja süntaksiparandus;
  - `718d7e1c2c023b5c8dc996226a02773656881369`: tulemused.
- **Keskkond** Python 3.12.10 Windowsis, NumPy 2.5.5, SciPy 1.18.1 ja `highspy` 1.16.0 kaustast `.deps`. Masin oli Intel i7-13700K, kasutusel 14 töötajat.
- **Seemned** A-valimis skautimisseemned 0–4, B- ja C-valimis seeme 0.
- **Artefaktid** [Katsekood](experiments/lp_batch_benchmark.py) · [Valikureeglid](experiments/lp_blind_lookahead_experiment.py)

```powershell
python -m pip install -r requirements-incremental.txt
python lp_batch_benchmark.py --output lp_batch_benchmark.json
```

## 2026-11-28 · 20 · Ankruskooride ajaline stabiilsus ja piiratud iteratsioonidega hindamine

### Hüpotees

Kasutaja ettepanek oli, et enne uut implementatsiooni tuleb mõista, kui suur osa praegu arvutatavast infost on ankruvalikuks tegelikult vajalik. Kaks kandidaatstrateegiat olid laisk ümberhindamine ja kaheastmeline hindamine piiratud simplex'i iteratsioonidega. Mõlemat sai hinnata olemasolevate valikute põhjal, kui iga vooru kõik skoorid on salvestatud. Senistes jooksudes salvestati ainult valitud ankru skoor. Seetõttu tegime algoritmi muutmata salvestusjooksu ja analüüsisime selle tulemusi võrguühenduseta.

Enne salvestusjooksu fikseerisime commit'is `42ae82d3f64e34aefa4d49c97928f71693fb34ff` kolm otsustusreeglit.

- **H1.** Laisk ümberhindamine tasub implementeerida, kui järjestikuste voorude Spearmani korrelatsiooni mediaan on vähemalt 0,7 ja järgmise vooru parim ankur on eelmise vooru top-20 hulgas vähemalt 90% voorudest.
- **H2.** Kaheastmeline hindamine tasub implementeerida, kui järjestamine 50 iteratsiooni alampiiri järgi koos top-10 täieliku lahendamisega valib parima mõjuga ankru vähemalt 90% voorudest ja säästab vähemalt 50% iteratsioonidest.
- **H3.** Sammu 18 seletus kehtib, kui nullmõjuga trial-LP-de iteratsioonide mediaan on kõige rohkem viiendik positiivse mõjuga trial-LP-de omast.

### Metoodika

- **HiGHS-i eelkontroll.** Kontrollisime, et iteratsioonipiiri järel jätkab `run()` sama baasiga ja jõuab sama lõppväärtuseni. Vaheväärtused olid monotoonselt kasvavad alampiirid, nagu duaal-simplex'ilt minimeerimisülesandes oodata.
- **Salvestusjooks.** Kasutasime muutmata baseline'i ehk pimedat `lookahead`-i: üks ankur vooru kohta, soe käivitus, seeme 0 ja kuni 48 ankrut. Lauad olid kolm rasket lauda ja sammu 19 kuus C-valimi lauda, viimased 1 200-sekundilise eelarvega. LP-põhist ajapiiri ei kasutatud. Iga vooru iga trial-LP kohta salvestati mõju, liikumine, simplex'i iteratsioonid ja duaal-simplex'i sihiväärtus 10, 50 ja 200 kumulatiivse iteratsiooni järel. Üheksa lauda jooksid üheksas paralleelses protsessis. Valiidsustingimus: raskete laudade ankrujadad peavad kattuma sammuga 14.
- **Eelkontrollid.** Valideerimisjooks Tdoku 1106 nr 2 peal andis sama valiku ja ühtegi alampiiri rikkumist ei esinenud. Analüüsikoodi kontrollisime Tdoku 1106 nr 1 peal, mis salvestusvalimisse ei kuulu. Selle väljundit nägime enne künniste fikseerimist, kuid künniseid ei muutnud.
- **Analüüs.** Analüüsisime küsimusi Q1–Q5 ja simulatsioone S1–S2 vastavalt eelregistreeringule. Täielikult nullmõjuga voorud jätsime järjestusstatistikast välja ja loendasime eraldi. Simulatsioonid järgivad salvestatud trajektoori, seega kui strateegia valiks teisiti, ei ole selle järgmised voorud vaadeldavad.

### Tulemused

**Valiidsus.** Kõigi kolme raske laua ankrujadad kattusid sammuga 14. Tdoku nr 2 ja Norvigi nr 6 jõudsid täpse tõendini. Norvigi nr 2 jõudis nagu varemgi nullkaaluni ilma ratsionaliseeritud duaalita. C-valimi lauad jõudsid eelarve lõpuks 23–26 ankrut. Nr 33 leidis seejuures lahendi, ülejäänud jäid skautimisfaasi. Kokku salvestati 128 hinnatud vooru ja 43 217 trial-LP-d. Täielikult nullmõjuga voore oli 67.

| Küsimus | Tulemus |
| --- | --- |
| Q1 järjestikuste voorude korrelatsiooni mediaan (114 paari) | **0,61** |
| Q2 järgmise vooru parim eelmise top-10 / top-20 / top-30 hulgas | 44% / **54%** / 62% |
| Q3 nullmõjuga ankur jõuab järgmise vooru top-10 hulka | 1,9% nullmõjuga ankrutest |
| Q4 korrelatsiooni mediaan, varajased / hilised voorud | 0,35 / 0,66 |
| Q4 top-20 tabavus, varajased / hilised voorud | 44% / 57% |
| Q5 iteratsioonide mediaan, nullmõju / positiivne mõju | **229 / 1 353** |
| Q5 positiivse mõjuga trial-LP-de osa iteratsioonidest | 61%; trial-LP-de arv 9 398 vs 33 819 nullmõjuga |

| Simulatsioon | Sama ankur | Sama mõjuga ankur | Säästetud iteratsioonid |
| --- | ---: | ---: | ---: |
| S1 laisk top-10 | 37% | 44% | 93% |
| S1 laisk top-20 | 46% | 54% | 85% |
| S1 laisk top-30 | 53% | 62% | 78% |
| S2 kaheastmeline, top-5 | 16% | 18% | 91% |
| S2 kaheastmeline, top-10 | 20% | **21%** | 88% |

**Lisaanalüüs, mida eelregistreeringus polnud.** 117 vooru seast, kus nii eelmises kui ka jooksvas voorus oli positiivse mõjuga ankruid:

- **30 vooru (26%):** järgmise vooru parim ankur oli eelmises voorus **nullmõjuga**;
- **70 vooru:** parim pärines eelmise vooru top-30 hulgast;
- **17 vooru:** parim oli eelmises voorus positiivse mõjuga, kuid väljaspool top-30.

Parima ankru eelmise vooru koha mediaan oli 14, kvartiilid 3 ja 58. Positiivse mõjuga trial-LP-dest oli 50 iteratsiooni järel alampiir nullist suurem vaid **6,7%-l** (9 390 trial-LP-st).

[Salvestatud skoorid](results/step20/lp_score_record.jsonl) · [Analüüs](results/step20/lp_score_stability.json)

### Interpretatsioon

**H1 lükati ümber.** Ankrute mõjud ei ole voorust vooru piisavalt stabiilsed. Korrelatsioon tõuseb hilistes voorudes 0,35-lt 0,66-le, kuid järgmise vooru parim on eelmise top-20 hulgas vaid pooltes voorudes. Laisk top-k säästaks palju arvutust, kuid valiks pooltes voorudes teise ankru. Sammu 13 ja 14 tulemuste põhjal on valiku kvaliteet tõendini jõudmise jaoks oluline.

Huvitavaim tähelepanek on lisaanalüüsis. Neljandikus voorudest tuleb järgmine parim ankur eelmise vooru nullmõjuga ankrute seast. Need ankrud muutuvad kasulikuks alles pärast seda, kui teised ankrud on lisatud. See on sünergia ajaline vorm, mida sammu 19 ühekordne ühise mõju mõõtmine ei näinud. Üksikul nullmõjuga ankrul on väike tõenäosus järgmisel ringil top-10 hulka tõusta (1,9%), kuid kuna nullmõjuga ankruid on palju, tuleb sealt sageli järgmine parim.

**H2 lükati selgelt ümber.** Duaal-simplex'i alampiir on 50 iteratsiooni järel peaaegu alati null. Ülesanne on tugevalt degenereerunud ja sihiväärtus hakkab kasvama alles lahendamise lõpus. Kaheastmeline järjestamine oli seetõttu juhusliku valiku lähedal: õige ankur 21% voorudest. Duaal-simplex'i vaheväärtustest ei saa selles ülesandes kasulikku eelinfot ei heuristikana ega kärpimiseks.

**H3 leidis kinnitust.** Nullmõjuga trial-LP-d vajavad mediaanis 5,9 korda vähem iteratsioone, nii et sammu 18 seletus kehtib. Nende suure arvu tõttu moodustavad nad siiski 39% kõigist iteratsioonidest. Sammu 18 eelsõel tabas neist umbes poole, mis on kooskõlas mõõdetud 8% ajavõiduga.

Ulatus: üheksa lauda, üks seeme ja üks valikureegel. Simulatsioonid näitavad ühe sammu kokkulangevust salvestatud trajektooril, mitte strateegia tegelikku lõpptulemust.

### Otsused

Laiska ümberhindamist ega duaalpiiridel põhinevat kaheastmelist hindamist praegusel kujul ei implementeeri. Andmed näitavad, et praeguse valiku jaoks on suur osa arvutatavast infost tõesti vajalik: kasulik ankur võib tulla ka eelmise vooru nullmõjuga ankrute seast.

Edasised suunad:

- **Mõju muutumise ennustamine.** Uurime, mis muudab nullmõjuga ankru järgmisel ringil kasulikuks. Kas see on seotud just lisatud ankruga, näiteks ühiste paaride, ühiste konfliktinaabrite või sama lahtri ja üksuse kaudu? Salvestatud andmed võimaldavad seda kontrollida ilma uute LP-deta.
- **Insenerisammud valikut muutmata.** Need on endiselt ainsad kindlad kiirendused: voorusisene paralleelsus ning ajapiiride ühtlustamine.

### Lahtised küsimused

- Kas järgmise vooru parima ankru tõusu saab ette ennustada selle põhjal, kuidas ta on seotud just lisatud ankruga?
- Kas mõni muu odav signaal ennustab mõju paremini kui duaal-simplex'i vaheväärtus? Kandidaadid on primaal-simplex'i ülempiirid või analüütilised piirid.
- Kas tulemused korduvad teiste seemnete ja batch2 valikuga?

### Reprodutseeritavus

- **Commit'id**
  - `42ae82d3f64e34aefa4d49c97928f71693fb34ff`: eelregistreering, salvestuse teostus ja analüüs;
  - `d6431b36d772014c69abe19c5978eb0baf69dcef`: salvestatud skoorid (2,5 MiB) ja analüüsi tulemus.
- **Keskkond** Python 3.12.10 Windowsis, NumPy 2.5.5, SciPy 1.18.1 ja `highspy` 1.16.0 kaustast `.deps`. Masin oli Intel i7-13700K ja kasutusel 9 paralleelset protsessi.
- **Seemned** Skautimisseeme 0.
- **Artefaktid** [Salvestus ja analüüs](experiments/lp_score_stability.py) · [Soe teostus koos kontrollpunktidega](experiments/lp_lookahead_warm.py)

```powershell
python -m pip install -r requirements-incremental.txt
python lp_score_stability.py record
python lp_score_stability.py analyze
```

## 2026-11-28 · 21 · Ankrute aktiveerumise struktuur

### Hüpotees

Sammu 20 lisaanalüüs näitas, et neljandikus voorudest oli parim ankur eelmises voorus nullmõjuga. Kasutaja sõnastas selle hulgafunktsiooni \(F\) keeles. Ankru marginaalne mõju on \(\Delta(a\mid S)=F(S\cup\{a\})-F(S)\). Sammu 20 andmed viitasid juhtudele, kus \(\Delta(a\mid S)=0\), kuid \(\Delta(a\mid S\cup\{b\})>0\): ühe seose lisamine avab teise tuletusvõime.

Kontrollisime kahte küsimust.

- **A.** Kas aktiveerumist ennustab ankru \(a\) struktuurne seos äsja lisatud ankruga \(b\)?
- **B.** Kas aktiveerumine on mudeli tugevnemise omadus või ainult skautimispunkti liikumise kõrvalmõju? Skautimisfaasis mõõdetakse liikumist jooksva punkti suhtes ja see punkt muutub koos mudeliga.

Commit'is `07d429f62d2a47e926e22c8325332d111fb8a214` fikseerisime kaks hüpoteesi. Enne seda vaatasime ainult sündmuste arvu: 185 skautimisvoorude paari, 32 807 nullmõjuga ankrut ja 2 951 aktiveerumist.

- **H1.** Struktuuriga suunatud ümberhindamine tasub implementeerida, kui mõni suhe \(R\) tabab vähemalt 90% aktiveerumistest ja saadab ümberhindamisele kõige rohkem 50% nullmõjuga ankrutest.
- **H2.** Vähemalt 50% liikumise järgi mõõdetud aktiveerumistest on koosmõjud vähemalt ühe punktist sõltumatu funktsiooni \(F_c\) või \(F_w\) järgi.

### Metoodika

- **Andmed.** Kasutasime sammu 20 salvestatud skoore. Sündmus on ankur \(a\), mille mõju oli skautimisvoorus \(t\) null ja mida hinnati uuesti voorus \(t+1\), pärast ankru \(b\) lisamist. Aktiveerumine tähendab, et mõju voorus \(t+1\) oli positiivne.
- **A-osa.** Uurisime kuut tunnust, mille kasutaja välja pakkus:
  - kokkusobivus ehk ühine paarimuutuja \(y_{ab}\);
  - konfliktinaabrite Jaccardi sarnasus;
  - sama lahter;
  - sama rida, veerg või plokk;
  - kaugus kandidaatide konfliktigraafis;
  - paaride arv juba valitud ankrutega \(S\cup\{b\}\).

  Nullmudel permuteeris aktiveerumise silte iga vooru sees selle vooru nullmõjuga ankrute vahel. Nii on lisatud ankur \(b\) fikseeritud. Kasutasime 2 000 permutatsiooni, seemnega 291130, ja Bonferroni piiri \(0{,}01/6\). Kaetus: iga suhte \(R\) kohta arvutasime tabavuse ja kulu. Tabavus on aktiveerunud ankrute osakaal, millel suhe \(R\) kehtib. Kulu on nullmõjuga ankrute osakaal, millel suhe \(R\) kehtib.
- **B-osa.** Kasutasime kahte punktist sõltumatut monotoonset hulgafunktsiooni.
  - \(F_c(S)\) on fikseeritud skautimissihi \(c\cdot x\) miinimum, seemnega 0. See funktsioon on pime ja kasvab, kui mudel tugevneb.
  - \(F_w(S)\) on valede kandidaatide maksimaalne kaal. See on diagnostiline ja väheneb, kui mudel tugevneb.

  Valisime seemnega 291130 300 aktiveerumist ja 300 kontrolli. Iga juhu kohta arvutasime mõju olekus \(S\) ja olekus \(S\cup\{b\}\), kokku 8 LP-d juhu kohta. Koosmõju tähendab, et mõju oli olekus \(S\) null ja olekus \(S\cup\{b\}\) positiivne.
- **B-osa viga.** Esimene kokkuvõte arvutas \(F_w\) mõju vale märgiga, \(F_w(S\cup a)-F_w(S)\). Selle tõttu oli \(F_w\) järgi iga juht nullmõjuga. Salvestatud LP väärtused olid õiged. Kokkuvõte arvutati samast valimist uuesti õige märgiga \(F_w(S)-F_w(S\cup a)\), ilma uute LP-deta. Algne väljund on alles failis `lp_activation_part_b_raw.json`.

### Tulemused

**A-osa.** [Tulemused](results/step21/lp_activation_part_a.json)

| Tunnus | Aktiveerunud | Nullmudeli keskmine (95% vahemik) | Erinevus |
| --- | ---: | ---: | --- |
| Ühine paarimuutuja | 0,953 | 0,959 (0,953–0,965) | ei |
| Konfliktinaabrite Jaccard | 0,027 | 0,022 (0,021–0,024) | jah |
| Sama lahter | 0,014 | 0,013 (0,010–0,016) | ei |
| Sama rida, veerg või plokk | 0,250 | 0,236 (0,223–0,249) | ei, \(p=0{,}035\) |
| Kaugus konfliktigraafis | 2,88 | 2,92 (2,90–2,94) | jah |
| Paare valitud ankrutega | 13,45 | 13,51 (13,48–13,54) | jah, veidi väiksem |

| Suhe \(R\) | Tabavus | Kulu |
| --- | ---: | ---: |
| Ühine paarimuutuja | 95% | 96% |
| Jaccard > 0 | 29% | 27% |
| Kaugus ≤ 2 | 29% | 27% |
| Sama rida, veerg või plokk | 25% | 25% |
| Sama lahter | 1,4% | 1,4% |
| Vähemalt üks paar valitud ankrutega | 100% | 99,7% |

Paaride arvu juures on oluline segaja. Kõigi nullmõjuga ankrute keskmine oli 9,3, aktiveerunute oma 13,4. Põhjus on selles, et hilisemates voorudes on nii rohkem valitud ankruid kui ka rohkem aktiveerumisi. Vooru sees permuteeriv nullmudel kõrvaldab selle mõju ja jätab järele vaid väikese vastupidise erinevuse.

**B-osa.** [Parandatud kokkuvõte](results/step21/lp_activation_part_b.json) · [Algne väljund](results/step21/lp_activation_part_b_raw.json)

| Juhud, 300 + 300 | \(F_c\): 0 → + | \(F_w\): 0 → 0 | \(F_w\): 0 → + | \(F_w\): + → + | \(F_w\): + → 0 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Aktiveerumised | **300** | 174 (58%) | **40 (13%)** | **81 (27%)** | 5 |
| Kontrollid | 0 | 272 (91%) | 7 (2,3%) | 16 (5%) | 5 |

Kõik 600 juhtu pärinesid kõigilt üheksalt laualt. Negatiivseid mõjusid ei esinenud, mis kinnitab monotoonsust.

### Interpretatsioon

**H1 lükati ümber.** Aktiveerumine ei ole lokaalne. Mõned erinevused on statistiliselt olulised, kuid väga väikesed. Kaetuses on iga suhte tabavus ligikaudu võrdne kuluga, nii et ükski suhe ei suuna ümberhindamist paremini kui juhuslik valik sama suurusega.

**H2 täitus formaalselt, kuid \(F_c\) tulemus on suures osas tautoloogiline.** Juhuslike täisarvuliste kordajatega skautimissihil on optimum peaaegu alati ühene. Siis on liikumine positiivne parajasti siis, kui punkt \(x_S\) muutub lubamatuks ehk siis, kui \(F_c\) kasvab. See tulemus näitab, et liikumisel põhinev aktiveerumine on täpselt \(F_c\) mittesubmodulaarsus. Skautimispunkti liikumine ei ole seega eraldi segaja, vaid \(F_c\) loomulik osa. Samas on \(F_c\) seotud ühe juhusliku sihisuunaga.

**Sõltumatu \(F_w\) muudab pilti.** Valede kandidaatide välistamine on just see, mida tõend lõpuks vajab.

- **13%** aktiveerumistest olid \(F_w\) järgi tõelised koosmõjud, kontrollides 2,3%. Koosmõju on olemas ka tõendi jaoks olulises funktsioonis, kuid see on palju harvem, kui liikumise põhjal paistis.
- **58%** aktiveerumistest ei mõjutanud \(F_w\)-d kummaski olekus. Need ankrud muutsid ainult juhusliku skautimissuuna optimumi.
- **27%** aktiveerunud ankrutest vähendasid valede kandidaatide kaalu **juba enne** ankru \(b\) lisamist, kuigi nende liikumismõju oli null. Liikumise põhjal mõõdetud skoor ei näinud seega nende kasulikkust tõendi jaoks.

Siit järeldub, et sammudes 13–20 mõõdetud ankru kasulikkus sõltub suuresti juhuslikust skautimissuunast \(c\). Osa sammus 20 nähtud ebastabiilsusest ja kehvast ennustatavusest võib tulla sellest, et me ei mõõtnud tõendi jaoks olulist suurust. Pime valik ei saa \(F_w\)-d kasutada, sest see vajab lahendit.

Ulatus: üheksa lauda, üks skautimisseeme ning B-osas 600 juhtu.

### Otsused

Struktuuriga suunatud ümberhindamist ei implementeeri. Kasutaja tähelepanekut toetavad nüüd andmed: väikese tõendi olemasolu ja selle tõhus leidmine on kogu uurimuse keskne probleem. Lisaks näitavad andmed, et praegune valikumõõdik on seotud ühe juhusliku sihisuunaga.

Edasi ei kuhja me uusi ennustajaid. Esmalt mõtleme ümber, mida ankru kasulikkusena mõõta. Küsimus on, milline pime suurus vastab paremini \(F_w\)-le, mitte juhusliku suuna \(F_c\)-le.

### Lahtised küsimused

- Kas mitme sõltumatu skautimissuuna keskmine liikumine või relaksatsiooni laius mitmes suunas läheneb \(F_w\)-le paremini kui ühe suuna liikumine?
- Kui palju ankruid valiks lühema tõendi, kui valikumõõt oleks \(F_w\)? Sammu 13 oraakel kasutas \(F_w\) mõju ja vajas Tdoku nr 1 puhul 6 ankrut, pime valik 8–10.
- Kas \(F_w\) koosmõjud (13%) koonduvad mõne struktuuri ümber, mida liikumisel põhinev valim ei eristanud?

### Reprodutseeritavus

- **Commit'id**
  - `07d429f62d2a47e926e22c8325332d111fb8a214`: eelregistreering;
  - `2531a8069d6e6f1d905827b47a4a521701ab4344`: A-osa, B-osa algne väljund, märgiparandus ja parandatud kokkuvõte.
- **Keskkond** Python 3.12.10 Windowsis, NumPy 2.5.5, SciPy 1.18.1 ja SciPy HiGHS kaustast `.deps`. B-osas kasutati 14 töötajat.
- **Seemned** Permutatsioonid ja valim seemnega 291130, skautimissiht seemnega 0.
- **Artefaktid** [Analüüsikood](experiments/lp_activation_analysis.py) · [Lähteandmed](results/step20/lp_score_record.jsonl)

```powershell
python lp_activation_analysis.py a --output lp_activation_part_a.json
python lp_activation_analysis.py b --output lp_activation_part_b_raw.json
python lp_activation_analysis.py b-summary --input lp_activation_part_b_raw.json --output lp_activation_part_b.json
```

Praegune kood kirjutab ka `b` režiimis parandatud kokkuvõtte. Algne vale märgiga kokkuvõte on alles commit'i failis.

## 2026-11-28 · 22 · Pimedad kasulikkusmõõdikud ja tõendi jaoks oluline mõju

### Hüpotees

Samm 21 näitas, et senine valikuskoor sõltub ühest juhuslikust skautimissuunast. Selle skoori nullmõjuga ankrutest veerand vähendas samas olekus valede kandidaatide kaalu \(F_w\). Kasutaja ettepanekul kontrollisime fikseeritud mudeliolekutes, kas mõni pime mõõdik ennustab tõendi jaoks olulist mõju \(\Delta F_w\) paremini kui senine skoor. Pime mõõdik ei vaja tegelikku lahendit. Selles sammus midagi ei optimeeritud.

Mõõdikud on ühe idee variandid: relaksatsiooni projektsiooni laius suunas \(c\), \(w_c(S)=\max_S c\cdot x-\min_S c\cdot x\).

- **Üks juhuslik suund** annab senise skoori ehk ühe poole laiusest.
- **Vastassuunalised sihid** annavad täieliku laiuse.
- **Mitme suuna keskmine** hindab kumera hulga keskmist laiust. See on monotoonne ja võrdub nulliga parajasti siis, kui projektsioon on üks punkt.
- **Kandidaatide vahemikud** on laiused koordinaatide suundades.
- **\(F_w\)** on üks kindel suund, valede kandidaatide summa.

Commit'is `29ebeb34f22e81939f32713e1222c7b03a85b4dd` fikseerisime otsustusreegli. Mõõdik on paljulubav, kui täidetud on kõik kolm tingimust:

- mediaankorrelatsioon \(\Delta F_w\)-ga on vähemalt 0,5;
- see ületab senise skoori M0 korrelatsiooni;
- mõõdiku top-8 hulgas on \(\Delta F_w\) järgi parim ankur vähemalt 80% olekutest.

### Metoodika

- **Olekud.** Sammu 20 salvestatud trajektooridelt võtsime iga laua kohta kolm skautimisolekut: veerandi, poole ja kolme veerandi kaugusel trajektoori algusest. Kokku 27 olekut, kus oli 3–18 ankrut. Igas olekus lisati iga valimata ankur eraldi, sooja käivitusega ja ilma LP-põhise ajapiirita.
- **Mõõdikud.** Kõik mõõdikud on miinimumülesannete optimumide kasvud ja seega mittenegatiivsed.

| Mõõdik | Kirjeldus |
| --- | --- |
| \(\Delta F_w\) | valede kandidaatide maksimaalse kaalu langus; vajab lahendit, kasutati ainult hindamiseks |
| M0 | sammu 20 salvestatud skoor ehk skautimispunkti liikumine ühes suunas |
| M1 | laiuse vähenemine ühes Gaussi suunas |
| M2 | keskmise laiuse vähenemine kaheksas Gaussi suunas |
| M3 | ühepoolne mõju samades kaheksas suunas |
| M4 | kaheksa positiivse vahemikuga kandidaadi kaaluvahemike summaarne vähenemine |
| M5 | M2 16 optimaalse punkti keskmise paarikauguse vähenemine |

  Suunad ja kandidaadid valiti iga oleku jaoks seemnega \(291131+\text{oleku indeks}\).
- **Hindamine.** Arvutasime igas olekus Spearmani korrelatsiooni ja top-8 tabavuse. Olekud, kus ühegi ankru \(\Delta F_w\) ei olnud positiivne, jäeti välja.
- **Avalikustamine.** Ajakontroll arvutas suurima oleku (indeks 11, 919 s), kuid printis ainult tööaja ja väljade nimed. Väärtused visati ära.
- **Teostus.** 27 olekut jooksid 14 töötajal. Tulemus kirjutati kohe faili ja vigu ei esinenud.

### Tulemused

Neljas olekus 27-st ei olnud ühelgi ankrul positiivset \(\Delta F_w\)-d. Need olid lauad Tdoku nr 2, foorumi nr 101, nr 11 ja nr 97 veerandi kaugusel trajektoori algusest. Hinnati 23 olekut. Positiivse \(\Delta F_w\)-ga ankruid oli olekus 1–148, suurim \(\Delta F_w\) jäi vahemikku 0,05–1,56.

| Mõõdik | Spearmani mediaan | Kvartiilid | Top-8 tabavus | Paljulubav |
| --- | ---: | --- | ---: | --- |
| M0 senine skoor | 0,10 | 0,00–0,19 | 17% | ei |
| M1 laius ühes suunas | 0,14 | 0,03–0,26 | 35% | ei |
| **M2 keskmine laius, 8 suunda** | **0,28** | 0,13–0,36 | 26% | ei |
| M3 ühepoolne, 8 suunda | 0,23 | 0,15–0,37 | 22% | ei |
| M4 kandidaatide vahemikud | 0,00 | 0,00–0,19 | 9% | ei |
| M5 punktide hajuvus | 0,16 | 0,08–0,28 | 26% | ei |

[Kokkuvõte](results/step22/lp_utility_metrics.json) · [Kõik ankrud ja mõõdikud oleku kaupa](results/step22/lp_utility_metrics.jsonl)

### Interpretatsioon

**Ükski pime mõõdik ei täitnud otsustusreeglit.** Senine skoor korreleerub tõendi jaoks olulise mõjuga väga nõrgalt: mediaan 0,10 ja top-8 tabavus 17%. See kinnitab sammu 21 järeldust otsemõõtmisega. Keskmine laius kaheksas suunas on M0-st selgelt parem: korrelatsioon on 2,8 korda suurem ja kõrgeim kõigi mõõdikute seas. Ka see jääb siiski nõrgaks, sest parim ankur on selle top-8 hulgas vaid neljandikus olekutest.

Mõõdikute järjestus vastab geomeetrilisele ootusele: mida rohkem suundi mõõdik keskmistab, seda paremini järgib see konkreetset suunda \(F_w\). Kaheksa juhuslikku suunda on 230-mõõtmelises kandidaadiruumis aga vähe. \(F_w\) on hõre suund, mis koondub valedele kandidaatidele. Juhuslikud Gaussi suunad ei pruugi seda kunagi tabada.

Koordinaatide vahemikud (M4) ei olnud informatiivsed, sest kaheksa juhuslikku kandidaati on vähe ja nende vahemikud muutuvad harva.

Uurimuse jaoks olulisim järeldus: tõendi jaoks kasulik ankur ei ole tuvastatav relaksatsiooni üldise kitsenemise kaudu suvalises suunas. Selleks oleks vaja teada suunda, mida tõend vajab, kuid see suund sõltub lahendist. See täpsustab kasutaja tähelepanekut lühikese tõendi olemasolu ja selle leidmise erinevusest: leidmine on raske osalt seetõttu, et kasulikkus on suunaspetsiifiline.

Ulatus: 23 hinnatud olekut üheksalt laualt, kaheksa suunda ja kaheksa kandidaati oleku kohta ning üks seeme. Suurema suundade arvuga võib M2 korrelatsioon kasvada. Selle kasvu ulatust ei mõõdetud.

### Otsused

Pimedat geomeetrilist kasulikkusmõõdikut kujul, mis asendaks senise skoori, praegu ei võta kasutusele. M2 on parim kandidaat, kuid selle praegune ennustusvõime ei õigusta kaheksakordset kulu.

Järgmise sammuna kaalume kahte suunda:

- **Mõõta, kuidas korrelatsioon sõltub suundade arvust ja jaotusest.** Hõredad suunad, mis koonduvad praegu murdarvulistele kandidaatidele, sarnanevad \(F_w\)-ga rohkem kui Gaussi suunad.
- **Kasutada duaalset infot.** Tõend on duaalne objekt. Võimalik, et kasulikke ankruid tuleb otsida nende panuse järgi duaaltõendisse, mitte primaalse relaksatsiooni kitsenemise järgi.

### Lahtised küsimused

- Kas suundade arvu suurendamine 8-lt näiteks 32 või 64-le viib M2 korrelatsiooni otsustusreegli tasemele?
- Kas murdarvulistele kandidaatidele koondunud hõredad suunad ennustavad \(\Delta F_w\)-d paremini kui Gaussi suunad?
- Kas jooksva LP duaalmuutujad või hinnanguline duaaltõendi tugi ennustavad tõendi jaoks kasulikke ankruid?

### Reprodutseeritavus

- **Commit'id**
  - `29ebeb34f22e81939f32713e1222c7b03a85b4dd`: eelregistreering ja teostus;
  - `53288b29e85a03b2799f1e47c0661ed03ff356ab`: tulemused.
- **Keskkond** Python 3.12.10 Windowsis, NumPy 2.5.5, SciPy 1.18.1 ja `highspy` 1.16.0 kaustast `.deps`. Masin oli Intel i7-13700K ja kasutusel 14 töötajat. Kogu jooks kestis umbes 37 minutit.
- **Seemned** Suunad ja kandidaadid seemnega \(291131+\text{oleku indeks}\). Olekud pärinevad sammu 20 skautimisseemnega 0 trajektooridelt.
- **Artefaktid** [Katsekood](experiments/lp_utility_metrics.py) · [Lähteandmed](results/step20/lp_score_record.jsonl)

```powershell
python -m pip install -r requirements-incremental.txt
python lp_utility_metrics.py --output lp_utility_metrics.json
```

## 2026-11-28 · 23 · Duaaltõendite struktuur

### Hüpotees

Sammud 20–22 uurisid primaalset lahendusruumi: kuidas ankur muudab lubatud punkte ja relaksatsiooni laiust. Ükski pime primaalne mõõdik ei ennustanud piisavalt hästi tõendi jaoks olulist mõju. Kasutaja ettepanekul vaatasime probleemi duaalse poole pealt: milliseid järeldusi piirangute kombinatsioonid võimaldavad. Kasutasime ainult olemasolevaid täpseid duaaltõendeid, mis on salvestatud sammudes 08–16. Lõplikku tõendit kasutasime ainult analüüsi märgendina, mitte pimeda valiku sisendina.

Duaaltõendid ei ole ühesed. Iga väide kehtib salvestatud tõendi või HiGHS-i tagastatud duaali kohta.

Commit'is `2ff1210e8f30e890b9cf9c8c88c6de767d3f8746` fikseerisime kaks hüpoteesi. A-osa on kirjeldav.

- **H2.** Vähemalt ühe duaalse tunnuse vooru-sisese AUC mediaan hilisemate tõendiankrute ennustamisel on vähemalt 0,7.
- **H3.** Vähemalt ühe duaalse tunnuse Spearmani korrelatsiooni mediaan \(\Delta F_w\)-ga on vähemalt 0,5 ja top-8 tabavus vähemalt 80%, nagu sammu 22 reeglis.

### Metoodika

- **Tõendid.** Kasutasime 28 täpset tõendit:
  - viis Tdoku 1106 nr 1 tõendit: täismudel sammust 08 ning sammude 09–10 pime seemnega 0, referentsiga juhitud, graafivalikuga ja taastatud seemnega 3 tõend;
  - viis Norvig `hardest` täismudeli tõendit sammust 11 (nr 3, 7, 8, 10, 11);
  - kolm sammu 14 lookahead-tõendit;
  - 15 sammu 16 foorumitõendit.

  Kontrollisime enne statistikat, et kõigi tõendite reaindeksid sobivad ümber ehitatud mudelitega. Algne loendus 27 oli vale, sest üks Tdoku tõend oli jäänud märkamata. Parandasime selle eelregistreeringus enne commit'i.
- **A-osa** oli kirjeldav. Tugiankur on ankur, millel on vähemalt üks nullist erinev duaalkordaja. Võrdlesime tugiridade koosseisu sama mudeli kõigi ridade koosseisuga. Reatüübid olid baasread ja korrutisread rühma \(G\) liigi järgi: lahter, rida, veerg või plokk. Mõõtsime ka kordajate märke ja nimetajaid, ankrukaalu \(\sum|y|\) koondumist ning Tdoku nr 1 viie tõendi tugiankrute kattuvust.
- **B-osa.**
  - **B3:** kaheksateistkümnel lookahead-trajektooril lahendasime iga skautimisoleku skautimis-LP uuesti, seemnega 0. Iga valimata ankru kohta arvutasime neli tunnust:
    - \(x_a\) taandatud kulu absoluutväärtus;
    - \(a\)-d sisaldavate baasridade duaalide absoluutväärtuste summa;
    - nende valitud ankrute korrutisridade duaalide summa, kus \(a\) esineb partnerina;
    - murdarvulisus.

    Märgend oli, kas \(a\) on laua lõpliku tõendi tugiankur.
  - **B4:** samad tunnused sammu 22 olekutes \(\Delta F_w\) suhtes.

### Tulemused

**A-osa.** [Tulemused](results/step23/lp_dual_structure_a.json)

| Tugiridade osakaal / mudeli ridade osakaal | Mediaan | Vahemik | Tõendeid, kus suhe on üle 1 |
| --- | ---: | --- | ---: |
| Baasread | **2,11** | 1,32–40,4 | 28 / 28 |
| Lahtri korrutisread | **1,09** | 0,88–1,40 | 26 / 28 |
| Rea korrutisread | 0,94 | 0,49–1,07 | 3 / 28 |
| Veeru korrutisread | 0,92 | 0,32–1,03 | 3 / 28 |
| Ploki korrutisread | **0,80** | 0,35–0,90 | **0 / 28** |

- **Ankrute kasutus.** Adaptiivsetes ja lookahead-tõendites kasutati tõendis 380 valitud ankrut 401-st (95%). Kõige rohkem kasutamata ankruid oli graafivaliku tõendis (6/32) ja foorumi nr 325 tõendis (6/12). Täismudeli tõendite tugi hõlmas enamikku ankrutest, näiteks 195/212 ja 175/199. Erandiks oli Norvigi nr 7 (22/91).
- **Kaalu koondumine.** Täismudeli tõendites kandis 20% tugiankrutest mediaanis 89% kogukaalust, adaptiivsetes ja lookahead-tõendites 71%.
- **Kordajate märgid.** Negatiivseid kordajaid oli kõigis tõendites 51–58%.
- **Tdoku nr 1 viie tõendi tugiankrute kattuvus** jäi Jaccardi sarnasuse järgi vahemikku **0,06–0,25**.

**B-osa.** [Tulemused](results/step23/lp_dual_structure_b.json)

| Tunnus | B3 AUC tõendiankrute ennustamisel (257 olekut) | B4 Spearman \(\Delta F_w\)-ga (23 olekut) | B4 top-8 tabavus |
| --- | ---: | ---: | ---: |
| taandatud kulu | 0,41 | −0,01 | 0% |
| baasridade duaal | 0,49 | 0,01 | 13% |
| partnerridade duaal | 0,50 | 0,00 | 4% |
| murdarvulisus (võrdlus) | 0,61 | 0,03 | 4% |

AUC hilisema valiku ennustamisel ilma kasutuse tingimuseta oli peaaegu sama, sest 95% valitud ankrutest kuulus tõendisse.

### Interpretatsioon

**H2 ja H3 lükati ümber.** Skautimis-LP duaalid ei sisalda infot hilisemate tõendiankrute ega tõendi jaoks olulise mõju kohta. Taandatud kulu on isegi vastupidise märgiga (AUC 0,41): ankrud, mille taandatud kulu on null, satuvad tõendisse sagedamini. See on sama nähtus mis sammudes 21–22. Skautimis-LP primaalne lahend ja duaal kirjeldavad ühe juhusliku sihisuuna optimaalsust, tõendile on aga oluline teine suund: valede kandidaatide välistamine.

**A-osa annab esimese korduva algebralise struktuuri.** Kõigis 28 tõendis, kõigil üheksal eri laual ja nelja eri meetodiga leitud tõendites:

- baasread on tugevalt üleesindatud;
- lahtrikorrutised on veidi üleesindatud;
- plokikorrutised on alati alaesindatud.

Lahtrikorrutise rida \(\sum_{b\in G} y_{ab}=x_a\) väljendab järeldust „kui \(a\) kehtib, peab lahter \(G\) võtma mõne \(a\)-ga sobiva väärtuse“. Sudoku inimtehnikate keeles meenutab see lahtrite kaudu kulgevaid sundahelaid. Plokikorrutised on aga tõenäoliselt suures osas kaetud rea- ja veerusuhetega. Võrdlusalus on mudeli enda ridade koosseis, mitte kehtivate tõendite nullmudel. Seega on tulemus kirjeldav ja põhjuslik seletus jääb kontrollimata.

Tdoku nr 1 tõendite väike kattuvus näitab, et sama laua kohta on palju sisuliselt erinevaid väikesi tõendeid. See on kooskõlas kasutaja tähelepanekuga, et ühe tõendi tugi ei kirjelda kõiki kasulikke ankrukombinatsioone. Samuti selgitab see, miks ükski kohalik tunnus ei suuda kindlat tõendit ette ennustada.

Ulatus: 28 tõendit üheksal laual, skautimisseeme 0 ja üks duaal HiGHS-ist iga skautimisoleku kohta.

### Otsused

Skautimis-LP duaale valikusignaalina ei kasuta. Sammude 20–23 ühine järeldus on, et kõik seni pimesi arvutatud primaalsed ja duaalsed signaalid on seotud juhusliku skautimissuunaga. Tõend vajab aga välistamissuunda, mis on teada alles pärast lahendi leidmist. Pärast lahendi leidmist muutub \(F_w\) pimedaks ja tõend järgneb sammude 12–16 põhjal kohe. Seega on lahtine probleem kitsam, kui seni paistis: on vaja pimedat edenemismõõtu **enne** lahendi leidmist, mis kirjeldaks lähenemist täisarvulisele punktile, mitte juhusliku suuna optimumi.

Korduv koosseis (lahtrikorrutised ülekaalus, plokikorrutised alakaalus) jääb uueks hüpoteesiks. Seda saaks kontrollida mudeli ehitamise reeglina: kas ainult lahtri- ja rea- või veerukorrutistega ankrud annavad sama tõendusjõu väiksema mudeliga?

### Lahtised küsimused

- Milline pime mõõt kirjeldab skautimisfaasis lähenemist täisarvulisele punktile? Kandidaadid on murdarvulisuse summa mitme suuna optimumides ja lahtrite entroopia.
- Kas plokikorrutisridade väljajätmine säilitab tõendusjõu ja vähendab mudelit? Kas see tulemus kehtib ka kehtivate tõendite nullmudeli suhtes?
- Kas sama laua eri tõendid jagavad mingit ühist tuuma, näiteks paaride tasemel, mida sammu 11 analüüs juba osaliselt näitas?

### Reprodutseeritavus

- **Commit'id**
  - `2ff1210e8f30e890b9cf9c8c88c6de767d3f8746`: eelregistreering;
  - `33c7a2d53a397950f750eefbd39f7888e48b5e53`: tulemused.
- **Keskkond** Python 3.12.10 Windowsis, NumPy 2.5.5, SciPy 1.18.1 ja SciPy HiGHS kaustast `.deps`. B-osa kestis 41 s.
- **Seemned** Skautimissiht seemnega 0. Muud juhuslikkust ei kasutatud.
- **Artefaktid** [Analüüsikood](experiments/lp_dual_structure.py)

```powershell
python lp_dual_structure.py a --output lp_dual_structure_a.json
python lp_dual_structure.py b --output lp_dual_structure_b.json
```

## 2026-11-29 · 24 · Vähendatud korrutisread ja täisarvulisuse suunas skautimine

Kasutaja pakkus kaks suunda: 24a vähendab mudelit ja 24b muudab skautimise sihti. Mõlemad on eraldi eelregistreeritud.

### 24a · Kas plokikorrutisi on vaja?

**Hüpotees.** Sammu 23 kõigis 28 tõendis olid plokikorrutised alaesindatud ja lahtrikorrutised üleesindatud. Kontrollisime, kas vähendatud reatüübid säilitavad astme 2 mudeli tuletusvõime. Commit'is `67944371f6f9dbf428ee1bcc18e6fc28668f2527` fikseerisime kaks hüpoteesi.

- **H_a1.** \(R_1\) jõuab täpse nullini igal laual, kus \(R_0\) seda teeb või kus samm 15 ühesuse tõestas.
- **H_a2.** Sama kehtib \(R_2\) kohta.

**Metoodika.** Kasutasime täismudelit, kus kõik lahtised kandidaadid on ankrud. Võrdlesime kolme esitust:

- \(R_0\) sisaldab kõiki korrutisridu;
- \(R_1\) on ilma plokikorrutisteta;
- \(R_2\) sisaldab ainult lahtrikorrutisi.

Baasread jäid alati alles. \(R_1\) ja \(R_2\) on \(R_0\) lõdvendused, seega võib nende valede kandidaatide kaal ainult kasvada. Laudu oli üheksa: Tdoku 1106 nr 1 ja nr 2, Norvig `hardest` nr 2, 3, 6, 7, 8, 10 ja 11. LP ajapiir oli 600 s ja töötajaid 14. Kontrolliks: \(R_0\) ridade arv Tdoku nr 1 puhul oli 48 568, täpselt sama mis sammu 09 täismudelis.

**Tulemused.** [Tulemused](results/step24/lp_constraint_kinds.json)

| Laud | \(R_0\) read · kaal · aeg | \(R_1\) read · kaal · aeg | \(R_2\) read · kaal |
| --- | --- | --- | --- |
| Tdoku 1106 nr 1 | 48 568 · 0, täpne · 0,6 s | 36 484 · 0, duaal puudub · 325 s | 12 316 · 51,5 |
| Norvig nr 3 | 30 272 · 0, täpne · 0,2 s | 22 752 · 0, täpne · 0,2 s | 7 712 · 37,0 |
| Norvig nr 7 | 13 988 · 0, täpne · 0,1 s | 10 530 · 0, täpne · 0,1 s | 3 614 · 24,0 |
| Norvig nr 8 | 13 740 · 0, täpne · 0,1 s | 10 340 · 0, täpne · 0,1 s | 3 540 · 22,5 |
| Norvig nr 10 | 26 824 · 0, täpne · 0,2 s | 20 164 · 0, täpne · 0,1 s | 6 844 · 30,0 |
| Norvig nr 11 | 44 804 · 0, täpne · 0,4 s | 33 660 · 0, täpne · 0,3 s | 11 372 · 36,25 |
| Norvig nr 2 | 44 004 · 0, duaal puudub · 38 s | 33 059 · 0, duaal puudub · 104 s | 11 169 · 48,2 |
| Norvig nr 6 | 46 820 · ajapiir | 35 172 · 0, duaal puudub · 329 s | 11 876 · 50,8 |
| Tdoku 1106 nr 2 | 54 040 · ajapiir | 40 588 · ajapiir | 13 684 · 53,0 |

Paariveergude arv oli kõigis kolmes esituses sama, sest iga paar esineb ka teiste reatüüpide ridades.

**Interpretatsioon.**

- **H_a1 täitus arvuliselt kõigil kaheksal lõpuni lahendatud laual ja täpselt viiel neist.** Kolmel laual ei ratsionaliseerunud duaal. Tdoku nr 2 jäi otsustamata. Plokikorrutised ei olnud nendel laudadel tuletuseks vajalikud.
- **\(R_1\) ei toonud arvutuslikku võitu.** Kuigi ridu oli 25% vähem, lahendus kolmel suuremal laual palju aeglasemalt: Tdoku nr 1 puhul 325 s, \(R_0\) puhul 0,6 s. Üleliigsed plokiread näivad simplex'i koondumist soodustavat. Seda me ei profileerinud.
- **H_a2 lükati ümber kõigil üheksal laual.** Ainult lahtrikorrutistega mudel annab Tdoku nr 1 puhul sama väärtuse 51,5 kui tavaline LP ilma korrutisteta (samm 13). Lahtrikorrutiste üleesindatus tõendites ei tähenda, et nad üksi midagi tuletaksid: nad töötavad ainult koos rea- ja veerukorrutistega.

### 24b · Täisarvulisuse suunas skautimine

**Hüpotees.** Kasutaja tähelepanek: kuna iga lahtri kandidaatide summa on 1, kehtib relaksatsioonis \(I(x)=\sum_i x_i(1-x_i)=81-\|x\|^2\). See on null parajasti täisarvulistes punktides. Täisarvulisus tähendab seega ruutnormi maksimumi. Selle lineariseerimine eelmise skautimispunkti juures annab järgmise skautimissihi \(\max 2x^{(t)}\cdot x\). Mittekumera probleemi heuristikana võib see takerduda murdarvulisse punkti.

Commit'is `96aedec47840e782c4b677dc79adda83c3d2931e` fikseerisime kolm hüpoteesi. Valimid A, B ja C on kirjeldatud metoodikas.

- **H1.** Seemnete summana vajab `ids` vähem ankruid kui baseline vähemalt neljal A-valimi laual kuuest.
- **H2.** B-valimis vajab `ids` kokku vähem ankruid.
- **H3.** C-valimis jõuab `ids` täpse tõendi või nullkaaluni rohkematel laudadel kui baseline.

Enne käivitust tegime ainult ühe koodiraja kontrolli `top95` nr 4 peal.

**Metoodika.**

- **Variandid.**
  - `baseline` kasutab igas voorus juhuslikku skautimissuunda.
  - `ids` kasutab 0. voorus juhuslikku suunda ja edaspidi suunda \(-x^{(t-1)}/\|x^{(t-1)}\|\).
  - `ids_mix` lisab sellele 0,2-kordse juhusliku ühikvektori.

  Kõik variandid kasutasid pimedat `lookahead`-i sooja käivitusega, ühe ankru vooru kohta, ankrupiiri 48 ja ilma LP ajapiirita.
- **Valimid** olid samad mis sammus 19:
  - A: kuus põhilauda, seemned 0–4;
  - B: kolm rasket lauda, seeme 0;
  - C: kuus eelarvelauda, 1 200 s eelarvega.

  Kokku oli 117 tööd 14 töötajal.
- **Käivitusviga.** Käivitasin jooksu esmalt tavalise käsu sees `&`-ga, nii et rakendus seda ei jälginud. Kasutaja märkas, et jooksu pole näha. Protsess töötas siiski ja seda ei katkestatud. Lisasin jälgitava ooteülesande, mis lõppes koos lõpliku tulemuste failiga.

**Tulemused.** [Tulemused](results/step24/lp_ids_benchmark.json) · [Edenemise logi](results/step24/lp_ids_benchmark_progress.log)

| Valim | baseline ankruid · tõendeid | `ids` ankruid · tõendeid | `ids_mix` ankruid · tõendeid | Tasased voorud b / ids / mix |
| --- | --- | --- | --- | --- |
| A, 30 jooksu | 68 · 30 | 63 · 30 | 66 · 30 | 18 / 9 / 11 |
| B, 3 lauda | 44 · 2 (+1 nullkaal) | 43 · **3** | 28 · 2 (1 viga) | 7 / 7 / 5 |
| C, 6 lauda | 146 · **0** | 134 · **2** | 129 · **2** | 60 / 33 / 31 |

| C-laud | baseline | `ids` | `ids_mix` |
| --- | --- | --- | --- |
| nr 33 | 26 ankrut, eelarve otsas | **20 ankrut, tõend, 630 s** | **21 ankrut, tõend, 507 s** |
| nr 88 | 23 ankrut, eelarve otsas | **19 ankrut, tõend, 444 s** | **17 ankrut, tõend, 299 s** |
| nr 11, 62, 97, 101 | eelarve otsas | eelarve otsas | eelarve otsas |

- **A-valim.** Viiel `top95` laual vajasid kõik variandid ühe ankru, mis on põrandaväärtus. Tdoku nr 1 puhul vajasid baseline, `ids` ja `ids_mix` seemnete peale kokku vastavalt 43, 38 ja 41 ankrut.
- **B-valim.** Norvigi nr 6 puhul oli tulemus 15 / 13 / 13 ankrut. Norvigi nr 2 puhul jõudis `ids` täpse tõendini 17 ankruga, baseline jõudis 16 ankruga ainult nullkaaluni.
- **Viga.** `ids_mix` tegi Norvigi nr 2 peal vea: HiGHS tagastas soojas trial-LP-s oleku „Unknown“. Tõenäoline põhjus on mittetäisarvulised sihikordajad. Viga salvestati ja ülejäänud tööd jätkusid.
- **Laud nr 88 ei lahenenud varem ühegi variandiga**, ka sammu 19 mitme ankru variantidega mitte.

**Interpretatsioon.**

- **H1 lükati ümber.** `ids` oli parem ainult ühel laual kuuest. Viiel `top95` laual ei saa üheankrulist tulemust parandada. Seda põrandat eelregistreering ei arvestanud, nii et H1 oli sisuliselt testitav ainult Tdoku nr 1 peal, kus `ids` vajas 12% vähem ankruid.
- **H2 täitus napilt**: 43 vs 44 ankrut. Lisaks jõudis `ids` täpse tõendini kõigil kolmel raskel laual.
- **H3 täitus**: kaks tõendit, baseline'il null. Mõlemad lahendatud lauad lahenesid 5–10 minutiga, kuigi baseline ei lahendanud neid 20 minutiga.

Kõige järjepidevam muutus oli **tasaste voorude vähenemine**: A-valimis 18 → 9 ja C-valimis 60 → 33. Täisarvulisuse suund paneb skautimispunkti liikuma nii, et rohkem ankruid annab positiivse mõju. See sobib sammude 21–23 järeldusega, et juhuslik suund on halvasti seotud tõendi eesmärgiga.

Täisarvulisuse suund on esimene muudatus pärast sammu 14, mis lahendas varem lahendamata eelarvelaudu ilma valikureeglit muutmata. Neli C-lauda jäi siiski lahendamata, valim on väike ja kasutasime ühte seemet. B- ja C-valimi tulemusi tuleb käsitleda kirjeldavana.

### Otsused

- `scout_mode="ids"` on edaspidi peamine skautimisrežiim ja juhuslik suund jääb võrdluseks.
- \(R_1\) jääb kehtivaks representatsiooniks, kuid täismudelis arvutuslikku eelist ei andnud. Selle mõju adaptiivses mudelis tuleb eraldi mõõta.
- Insenerivõlg:
  - soe trial-LP vajab varuvarianti, näiteks külma lahenduse, kui HiGHS tagastab oleku „Unknown“;
  - pikad jooksud tuleb alati käivitada jälgitava taustaülesandena.

### Lahtised küsimused

- Kas `ids` koos sammu 19 batch2-ga lahendab rohkem eelarvelaudu? Kas see lahendab sammu 16 30 eelarvelaua järelkontrolli?
- Kas \(R_1\)-ga adaptiivne mudel on soojade trial-LP-dega kiirem või aeglasem kui \(R_0\)? Kas \(R_1\) duaalid saab \(\ell_1\)-meetodiga täpseks taastada?
- Kas täisarvulisuse suund takerdub korduvalt samasse murdarvulisse punkti ja kas `ids_mix` juhuslik komponent aitab sellest välja?

### Reprodutseeritavus

- **Commit'id**
  - 24a: `67944371f6f9dbf428ee1bcc18e6fc28668f2527` (eelregistreering) ja `f895e82eb947ce60de56a9672bd147adc7f2a8ef` (tulemused);
  - 24b: `96aedec47840e782c4b677dc79adda83c3d2931e` (eelregistreering ja `scout_mode`) ja `100c86f79ec70644bcbdd3cdccd5d26f3610de4e` (tulemused).
- **Keskkond** Python 3.12.10 Windowsis, NumPy 2.5.5, SciPy 1.18.1 ja `highspy` 1.16.0 kaustast `.deps`. Masin oli Intel i7-13700K ja kasutusel 14 töötajat.
- **Seemned** A-valimis skautimisseemned 0–4, B- ja C-valimis seeme 0. `ids_mix` juhuslik komponent on sama seemnega skautimissuund.
- **Artefaktid** [24a kood](experiments/lp_constraint_kinds.py) · [24b kood](experiments/lp_ids_benchmark.py) · [Skautimisrežiimid](experiments/lp_blind_lookahead_experiment.py)

```powershell
python -m pip install -r requirements-incremental.txt
python lp_constraint_kinds.py --output lp_constraint_kinds.json
python lp_ids_benchmark.py --output lp_ids_benchmark.json
```

## 2026-11-29 · 25 · Uute tõendite kontroll ja 2 × 2 võrdlus

### 25a · Laudade nr 33 ja 88 tõendite sõltumatu kontroll

Samm 24b salvestas iga jooksu ankrujada, kuid mitte duaali. Neli C-valimi tõendit tuli seetõttu eraldi uuesti ehitada:

- laud nr 33 variantidega `ids` ja `ids_mix`;
- laud nr 88 variantidega `ids` ja `ids_mix`.

Skript koostas iga lõppmudeli ainult ankrujada põhjal, lahendas ühesus-LP ja ratsionaliseeris duaali. Duaali kontrollis ta täpsete murdudega, pakkis tõendi sammu 10 vormingusse ning käivitas standardteegi kontrollija.

| Tõend | Ankruid | Mudel (võrrandid × veerud) | Duaali nullist erinevaid ridu | Standardteegi kontroll |
| --- | ---: | --- | ---: | --- |
| nr 33 `ids` | 20 | 4 792 × 4 678 | 1 278 | läbis |
| nr 33 `ids_mix` | 21 | 5 020 × 4 895 | 1 712 | läbis |
| nr 88 `ids` | 19 | 4 724 × 4 700 | 1 503 | läbis |
| nr 88 `ids_mix` | 17 | 4 252 × 4 264 | 1 797 | läbis |

Kõigi nelja tõendi HiGHS-i duaal ratsionaliseerus otse. Kontrollija kinnitas ka propagatsiooni välistused: 287 välistust laual nr 33 ja 285 laual nr 88. Tingimuslikke välistusi neil laudadel ei olnud. Sammu 15 negatiivsed kontrollid lükkasid laudade nr 33 ja 88 `ids` pakettide puhul tagasi kõik muudetud koopiad.

**Laud nr 88 on seega sõltumatult kinnitatud uus juht, kus astme 2 relaksatsioon otsustab raske Sudoku ühesuse.** Sammudes 16 ja 19 seda lauda lahendada ei õnnestunud. [Tõendid](results/step25/lp_ids_proofs.json) · [Teostus](experiments/export_ids_proofs.py)

### 25b · Insenerivõlg

Sammus 24b tagastas HiGHS soojas trial-LP-s oleku „Unknown“. Nüüd proovib `_Warm._run` sama LP-d korra nullist, kui olek ei ole optimaalne ega ajapiir. Kontrollisime, et `top95` nr 4 ja 9 ankrujadad jäid sammuga 14 identseks.

### 25c · 2 × 2: skautimissuund × ankrute arv voorus

**Hüpotees.** Kontrollisime, kas täisarvulisuse suuna eelised (samm 24b) ja kahe ankru valiku eelised (samm 19) liituvad või segavad üksteist. Kolm lahtrit olid juba olemas samades tingimustes: soe käivitus, ankrupiir 48, 14 töötajat ja samad valimid.

- **juhuslik + 1 ankur:** sammu 24b `baseline`;
- **juhuslik + 2 ankrut:** sammu 19 `batch2`, kus LP ajapiir oli 120 s;
- **täisarvulisus + 1 ankur:** sammu 24b `ids`.

Uuesti käivitasime ainult neljanda lahtri `ids_batch2`: `scout_mode="ids"` ja `batch=2`. Commit'is `1e58e7f49cfd1e7b91cada9a102daf7e138a5f45` fikseerisime kolm hüpoteesi:

- **H1.** `ids_batch2` otsustab vähemalt kolm C-valimi lauda kuuest. Laud on otsustatud, kui jooks lõpeb täpse tõendi või null-kaaluga.
- **H2.** A+B peale vajab see kõige rohkem nii palju simplex'i iteratsioone kui `batch2` (5,67 miljonit) ja kui `ids` (6,63 miljonit).
- **H3.** Täpne tõend kõigis 33 A+B jooksus.

**Tulemused.** Kõik 39 tööd lõppesid vigadeta. [Tulemused](results/step25/lp_ids_batch_benchmark.json) · [Edenemise logi](results/step25/lp_ids_batch_benchmark_progress.log)

| Lahter | A+B iteratsioonid | A+B tõendid | B ankrud | C ankrud | C otsustatud | Otsustatud C-lauad |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| juhuslik + 1 | 6,82 mln | 32 / 33 | 44 | 146 | 0 | – |
| juhuslik + 2 | **5,67 mln** | 33 / 33 | 50 | 172 | 1 | nr 62 (null-kaal) |
| täisarvulisus + 1 | 6,63 mln | 33 / 33 | 43 | 134 | **2** | nr 33, nr 88 (tõendid) |
| täisarvulisus + 2 | 5,86 mln | 33 / 33 | 56 | 178 | **2** | nr 62 (tõend), nr 33 (null-kaal) |

`ids_batch2` vajas rasketel laudadel järgmiselt:

- Norvigi nr 2: 22 ankrut, 320 s;
- Norvigi nr 6: 18 ankrut, 118 s;
- Tdoku nr 2: 16 ankrut, 106 s.

Lauad nr 11, 88, 97 ja 101 jäid 1 200 s jooksul lahendamata, kõik 30–32 ankruga.

**Interpretatsioon.**

- **H1 lükati ümber.** Kombinatsioon otsustas kaks lauda, sama palju kui `ids` üksi, kuid **teised lauad**. Laud nr 88 jäi kahe ankru valikuga lahendamata ja juurde tuli nr 62.
- **H2 lükati ümber.** 5,86 miljonit iteratsiooni on vähem kui `ids` vajas, kuid rohkem kui `batch2`.
- **H3 leidis kinnitust.**

Eelised ei liitu lihtsalt. Sammu 19 järgi on teine ankur sageli üleliigne. Täisarvulisuse suunaga kombineerituna muudab see trajektoori nii, et lahenduvad teised lauad.

Kõigi sammude 19, 24 ja 25 variantide peale kokku on kuuest C-lauast otsustatud kolm: nr 33, 62 ja 88. Nr 11, 97 ja 101 jäid lahendamata kõigi variantidega. See viitab **portfellile**: kui käivitada mitu varianti paralleelselt ja peatada esimese tõendi järel, otsustaks see selles valimis kolm lauda kuuest.

Ulatus: üks seeme ja kuus C-lauda. Varem kogutud lahtrid on mõõdetud eri päevadel, kuid samades tingimustes. Sammu 19 `batch2` kasutas LP ajapiiri 120 s, mis selle jooksu ei katkestanud.

### Otsused

- Ühe ankru ja täisarvulisuse suunaga variant (`ids`) jääb peamiseks.
- Kahe ankru valik ei ole koos täisarvulisuse suunaga parem, mistõttu kombinatsiooni edasi ei arenda.
- Järgmine samm võib olla väikese portfelli (`ids`, `ids_batch2`, `batch2`) järelkontroll sammu 16 ülejäänud 24 eelarvelaual. Iga laud saaks eelarve kõigile variantidele kokku, et kulu jääks võrreldavaks.

### Lahtised küsimused

- Mis eristab laudu nr 11, 97 ja 101, mis ei lahenenud ühegi variandiga? Kas need on tõelised vastunäite kandidaadid või vajavad nad lihtsalt pikemat eelarvet?
- Kas `ids` trajektoor takerdub laual nr 88 kahe ankru korral mõnda murdarvulisse punkti?
- Kas portfelli tulemus kordub teiste seemnetega?

### Reprodutseeritavus

- **Commit'id**
  - `0120decf40f6490175223bb79a9a5fb857f8c51e`: 25a tõendid;
  - `1e58e7f49cfd1e7b91cada9a102daf7e138a5f45`: 25b ja 25c eelregistreering;
  - `64ffd8edebf237b56ecab8e840a18aa55823481b`: 25c tulemused.
- **Keskkond** Python 3.12.10 Windowsis, NumPy 2.5.5, SciPy 1.18.1 ja `highspy` 1.16.0 kaustast `.deps`. Masin oli Intel i7-13700K ja kasutusel 14 töötajat. Tõendipaketid asuvad Gitist väljas kaustas `certificates_forum_sample/` ja need luuakse uuesti käsuga `python export_ids_proofs.py`.
- **Seemned** A-valimis skautimisseemned 0–4, B- ja C-valimis seeme 0.
- **Artefaktid** [Tõendite eksport](experiments/export_ids_proofs.py) · [2 × 2 kood](experiments/lp_ids_batch_benchmark.py)

```powershell
python export_ids_proofs.py
python -I -S verify_adaptive_certificate.py certificates_forum_sample\forum1106_88_ids_certificate.json
python lp_ids_batch_benchmark.py --output lp_ids_batch_benchmark.json
```

## 2026-11-29 · 26 · Variantide portfell sammu 16 ülejäänud eelarvelaudadel

**Hüpotees.** Sammus 25 otsustasid eri variandid C-valimis eri laudu. Kontrollisime, kas sama muster kordub sammu 16 ülejäänud 24 eelarvelaual ja kas kolme variandi portfell on parem kui parim üksik variant. Eelregistreering on commit'is `bfc6773892db414c94a4910f9a747c69ef5d603f`, enne esimest jooksu.

- **H1.** `ids` tõestab 1 200 s jooksul vähemalt 4 lauda 24-st.
- **H2 (mitmekesisus).** Kolme variandi ühend, kus igal variandil on 1 200 s, tõestab vähemalt 2 lauda rohkem kui `ids` üksi.
- **H3 (võrdne kulu).** Portfell, kus igal variandil on 400 s (kokku 1 200 s), tõestab vähemalt sama palju laudu kui `ids` üksi 1 200 s jooksul. C-valimi põhjal oli seis 0 : 2, seega eeldasime, et H3 lükatakse ümber.

Põhimõõdik on täpne ratsionaalne null-duaal („tõestatud“). Teisene mõõdik on „otsustatud“: tõestatud või null-väärkaal.

**Metoodika.**

- **Lauad:** sammu 16 30 eelarvelauast need 24, mis ei kuulunud C-valimisse: nr 103, 141, 162, 177, 187, 196, 197, 203, 205, 214, 218, 219, 221, 239, 251, 257, 274, 284, 311, 318, 339, 343, 360 ja 371. Seeme 0.
- **Variandid:** `ids` (täisarvulisuse suund, üks ankur voorus), `ids_batch2` (sama suund, kaks ankrut) ja `batch2` (juhuslik suund, kaks ankrut).
- **Seaded:** soe käivitus, ankrupiir 48, LP ajapiiri ei olnud, 14 ühelõimelist töötajat ja ühisvõimendi diagnostikat ei kasutatud.
- **Lühem eelarve:** jooksu trajektoor sõltub eelarvest ainult peatumisaja kaudu. Seetõttu loeti 400 s tulemus samast jooksust: kas jooks lõppes 400 s jooksul.
- **Tõendid:** duaal salvestati jooksu ajal. Paketid ehitati siiski uuesti ankrujada põhjal sammu 25 skriptiga, sest sooja mudeli reajärjestus erineb kokkupandud mudeli omast. Skript sai parameetrid `--source` ja `--output`. Vaikimisi käivitus andis sammu 25 faili `lp_ids_proofs.json` baidi haaval sama tulemuse.

**Tulemused.** Kõik 72 tööd lõppesid vigadeta. Kestus oli 1 h 43 min, kell 10:01–11:44. [Tulemused](results/step26/lp_portfolio_benchmark.json) · [Analüüs](results/step26/lp_portfolio_analysis.json) · [Edenemise logi](results/step26/lp_portfolio_benchmark_progress.log)

| Laud | Variant | Aeg | Ankruid | Paarimuutujaid | Iteratsioone | Tulemus |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| nr 219 | `ids` | 94 s | 13 | 2 947 | 0,87 mln | tõend |
| nr 343 | `ids_batch2` | 200 s | 22 | 4 912 | 0,93 mln | tõend |
| nr 274 | `batch2` | 223 s | 22 | 4 876 | 0,91 mln | tõend |
| nr 239 | `batch2` | 953 s | 28 | 5 923 | 2,76 mln | tõend |
| nr 311 | `ids` | 1 044 s | 25 | 5 272 | 4,09 mln | tõend |
| nr 371 | `ids_batch2` | 967 s | 32 | 7 250 | 2,45 mln | null-väärkaal, täpset duaali ei saadud |

Ülejäänud 18 lauda jäid kõigi kolme variandiga lahendamata. Iga selline jooks kasutas kogu 1 200 s eelarve ja jõudis 22–34 ankruni.

| | `ids` | `ids_batch2` | `batch2` | Ühend |
| --- | --- | --- | --- | --- |
| tõestatud 1 200 s jooksul | nr 219, 311 | nr 343 | nr 239, 274 | **5** |
| tõestatud 400 s jooksul | nr 219 | nr 343 | nr 274 | **3** |
| otsustatud 1 200 s jooksul | nr 219, 311 | nr 343, 371 | nr 239, 274 | **6** |

- **H1 lükati ümber:** `ids` tõestas 2 lauda, mitte vähemalt 4.
- **H2 leidis kinnitust:** ühend tõestas 5 lauda, `ids` üksi 2.
- **H3 leidis sellel valimil kinnitust:** võrdse kuluga portfell tõestas 3 lauda, `ids` üksi 2. See oli vastupidine meie C-valimi põhjal tehtud ootusele.

Standardteegi kontrollija kinnitas kõik viis tõendit, ka isoleeritud käivitusega `python -I -S`. Sammu 15 negatiivsed kontrollid lükkasid kõigi viie paketi kõik muudetud koopiad tagasi (PASS). Kõik duaalid ratsionaliseerusid HiGHS-i lahendist otse. [Tõendid](results/step26/lp_portfolio_proofs.json)

Keskmine ankrute arv oli `ids` puhul 24,3, `ids_batch2` puhul 29,2 ja `batch2` puhul 29,8. Kokku tegid variandid vastavalt 88,3, 72,3 ja 66,1 miljonit simplex'i iteratsiooni. Kuna peaaegu kõik jooksud lõppesid eelarve tõttu, näitavad need arvud pigem läbilaskevõimet kui tõhusust.

**Interpretatsioon.**

- **Variandid lahendavad eri laude.** Kõigil 30 eelarvelaual kokku (C-valim ja 24 uut) on tõendeid 8: `ids` nr 33, 88, 219 ja 311, `ids_batch2` nr 62 ja 343 ning `batch2` nr 239 ja 274. Ükski laud ei saanud tõendit kahe variandiga. Seega ei ole üks variant teisest lihtsalt kiirem. Ankruvaliku trajektoor määrab, kas tõend leitakse.
- **Võrdne kulu ei ole kindel võit.** Uuel valimil oli portfell 3 : 2 parem, C-valimis aga 0 : 2 halvem. Mõlemad valimid kokku annavad 3 : 4. Väikeste arvude juures tähendab see, et võrdse kuluga portfell ja `ids` on umbes võrdväärsed. Portfelli selge eelis tuleb siis, kui lisada CPU-aega: 3 × 1 200 s andis 30 laual 8 tõendit, `ids` üksi 4.
- **Lahendatud laudadel kulus vähe ankruid.** Kiired tõendid tekkisid 13–22 ankruga. Lahendamata jooksud jõudsid seevastu 25–34 ankruni ilma tõendita. Ankrute arv ei ole seega tõendi leidmise kitsaskoht. Pigem võtab otsing vale suuna ja ei pöördu sealt tagasi.
- **Ulatus:** üks seeme. Aeg on mõõdetud 14 paralleelse töö koormuse all. Sammu 16 algne jooks oli külm ja kasutas ühte juhuslikku ankrut, seega osa võidust tuleb lihtsalt soojast käivitusest.

### Otsused

- Kõigi kolme variandi tõendid on kasulikud, sest need ei kattu. Praktilise lahendaja jaoks sobib portfell, mis jagab sama eelarve variantide vahel. Lisa-CPU olemasolul tasub käivitada kõik variandid täis eelarvega.
- 18 + 3 = 21 lauda jäid kõigi variantidega lahendamata. Neid ei käsitle vastunäidetena, sest ükski jooks ei näidanud, et SA-2 tõendit ei oleks. Need on otsingu jaoks rasked lauad.

### Lahtised küsimused

- Kas mitme seemnega (sama variant, eri skautimisseeme) saab sama palju mitmekesisust kui eri variantidega? Kui jah, piisab portfelliks ühest variandist mitme seemnega.
- Miks jäi laua nr 371 `ids_batch2` jooksu null-väärkaal täpse duaalita? Kas ℓ1-taastamine leiaks selle?
- Kas 21 lahendamata lauast mõni laheneb pikema eelarve või suurema ankrupiiriga? Või on mõni neist SA-2 jaoks tõeline vastunäide? Seda saaks kontrollida täis SA-2 mudeliga, mis on suur, kuid ühe laua jaoks võib-olla teostatav.

### Reprodutseeritavus

- **Commit'id:** `bfc6773892db414c94a4910f9a747c69ef5d603f` (eelregistreering ja katsekood), `ebee8ab0d3384e5a234c0897177f385076e051f7` (tulemused, analüüs, tõendid ja eksportija parameetrid).
- **Keskkond:** Python 3.12.10 Windowsis, NumPy 2.5.5, SciPy 1.18.1 ja `highspy` 1.16.0 kaustast `.deps` (`PYTHONPATH=.deps`). Masin oli Intel i7-13700K, kasutusel 14 töötajat.
- **Seemned:** skautimisseeme 0.
- **Tõendipaketid:** asuvad Gitist väljas kaustas `certificates_forum_sample/`.
- **Artefaktid:** [Katsekood](experiments/lp_portfolio_benchmark.py) · [Analüüs](experiments/lp_portfolio_analysis.py) · [Tõendite eksport](experiments/export_ids_proofs.py)

```powershell
$env:PYTHONPATH = ".deps"
python lp_portfolio_benchmark.py --output lp_portfolio_benchmark.json
python lp_portfolio_analysis.py
python export_ids_proofs.py --source lp_portfolio_benchmark.json --output lp_portfolio_proofs.json
python -I -S check_verifier_tamper.py certificates_forum_sample\forum1106_219_ids_certificate.json
```

## 2026-11-29 · Kavandatud uurimissuund · Vektoresitused ja sarnasusotsing

See on kavandatud suund, mitte tehtud katse. Ettepaneku tegi kasutaja sammude 26 ja 27 vahel. Praegused jooksud jätkuvad muutmata.

### Küsimus

Kas edukate täpsete tõendite ja ankrute mõju saab kodeerida vektoriteks nii, et nende sarnasus aitab uue Sudoku jaoks kasulikke seoseid ennustada? Sarnasus ei oleks tõend. See oleks odav viis tõendi otsingut suunata, nii et iga vihje kontrollitakse ikka täpse LP ja ratsionaalse duaaliga.

### Kolm võimalikku esitust

1. **Oleku vektor:** LP kandidaatide kaalud, 729 mõõdet. Selle abil saaks võrrelda edukaid ja ebaõnnestunud trajektoore, näiteks restart'i signaali leidmiseks. Teiste laudade lahenditega otse võrrelda pole mõtet, sest numbrite ümbernimetamine muudab vektorit, kuigi probleem jääb samaks.
2. **Ankru mõju vektor:** \(v_a = x_{\text{pärast}} - x_{\text{enne}}\) iga trial-LP järel. Ühe skoori asemel kirjeldab see ankru mõju tervikuna. Suure koosinussarnasusega ankrud on tõenäoliselt üleliigsed, väikese sarnasusega ankrud võivad üksteist täiendada.
3. **Tõendi vektor:** kasutatud piirangute tüübid, kandidaatidevahelised seosed, tõendi graafi struktuur ja duaalkordajate jaotus. Lahendamata laua struktuuri võrreldaks tõendatud laudade omaga, ehk otsitaks sarnaseid tõendeid.

Alustada käsitsi koostatud tunnustest, koosinussarnasusest ja klasterdamisest. Närvivõrku ega õpitud embedding'ut alguses ei kasuta, sest täpseid tõendeid on praegu umbes 13–30.

### Hinnang varasemate sammude põhjal

- **Esitus 2 on kõige odavam ja konkreetsem.** Lookahead lahendab iga kandidaadi trial-LP niikuinii, nii et \(x_{\text{pärast}}\) salvestamine ei maksa peaaegu midagi. Kontrollitav hüpotees: kahe valitud ankru mõjuvektorite koosinussarnasus ennustab, kas teine ankur on üleliigne. Samm 19 näitas, et teine ankur on sageli üleliigne, ja üks võimalik rakendus oleks valida voorus mitmekesine ankrupaar. Kontrolliks on vaja sammu 19 tüüpi ühisvõimendi mõõtmist.
- **Esitus 1 aitaks restart'i küsimuses.** Samm 26 näitas, et variandid lahendavad eri laudu. Kui ebaõnnestunud trajektooride olekud koonduvad varakult (näiteks lõpliku punkti lähedale või murdarvulisuse platoole), saaks katkestamise üle otsustada vektori, mitte ajapiiri põhjal.
- **Esitusega 3 tuleb olla ettevaatlik.**
  - Sama laua eri seemnete tõendite paarid kattusid sammus 11 vähe: Jaccardi sarnasus 0,036–0,159.
  - Sammu 21 lokaalsed struktuuritunnused, mis olid sobitatud kontrollidega, ennustasid ankrute kasulikkust nõrgalt.
  - Laudadevaheline võrdlus nõuab tunnuseid, mis ei muutu numbrite ümbernimetamisel ega laua sümmeetriate korral.
  - Kui juba sama laua tõendid on nii erinevad, pole tõendite sarnasus laudade vahel tõenäoliselt tugev signaal.
  - Hea esimene null-test: kas kahe laua tõendivektorite sarnasus on suurem kui sobitatud juhuslikel kontrollidel?

### Kavandatud järjekord

1. Salvestada lookahead'i trial-LP-de \(x_{\text{pärast}}\) vektorid ühel olemasoleval laudade komplektil ja mõõta, kas koosinussarnasus ennustab ühisvõimendit paremini kui sobitatud juhuslik kontroll.
2. Pärast sammu 27b võrrelda edukate ja ebaõnnestunud trajektooride olekuvektoreid.
3. Kui 1. või 2. näitab signaali, katsetada sümmeetriainvariantseid tõendivektoreid.

## 2026-11-29 · Kavandatud uurimissuund · Täpsustus: vektorotsing ankrute eelsõelana

See on kavandatud suund, mitte tehtud katse. Täpsustab eelmist sissekannet „Vektoresitused ja sarnasusotsing“.

### Eesmärk

Kasutaja täpsustas eesmärki. Vektoreid ei kasutata Sudoku lahendamiseks. Nendega vähendatakse ankrute hulka, mille jaoks tehakse kallis trial-LP. Ülesehitus on kaheastmeline: kõigepealt odav sarnasusotsing, seejärel täpne kontroll.

1. Iga umbes 230 vaba ankru jaoks koostatakse odav tunnusvektor. See kirjeldab ankru ümbrust ja mudeli hetkeseisu ega tohi sõltuda numbrite tähistusest.
2. Leitakse lähimad naabrid varasemate jooksude kasulike ankrute seas, koosinussarnasuse alusel.
3. Täpne lookahead-trial tehakse ainult 10–20 parimale.

Halb eelsõel vähendab ainult edukust ja kiirust. Väljastatud tõendite korrektsust see ei mõjuta, sest iga tõend kontrollitakse endiselt täpselt.

### Mida varasemad sammud ütlevad

- **Ühe tunnuse eelsõel on juba ebaõnnestunud.** Sammus 14 valis `lookahead_top16` trial-LP-d sammu 09 prioriteedi järgi 16 esimese ankru seast. Kergetel laudadel töötas see hästi ja oli 3,5 korda kiirem: 65 s 225 s asemel. Kolmel raskel laual ei leidnud see aga 32 ankruga lahendit, kuigi täielik `lookahead` leidis 13–16 ankruga. Kasulikud ankrud jäid rasketel laudadel prioriteedi järgi esimese 16 hulgast välja. Vektoreelsõel peab seega olema just rasketel laudadel parem kui see prioriteet.
- **Üksikud tunnused ennustasid nõrgalt (sammud 20–22).** Need olid murdarvulisus, graafikaugus, duaalkordajad, eelmise vooru mõjuskoor ja relaksatsiooni laiuse vähenemine. Seni pole kontrollitud, kas nende **ühine** muster sisaldab rohkem infot.
- **Andmed on olemas.** Sammu 20 kirjes (`lp_score_record.jsonl`) on 9 laua 128 vooru ja kokku 43 217 trial-LP-d, iga vooru kõigi kandidaatide mõjuga. Neist saab tagantjärele arvutada tunnused, mis ei sõltu numbrite tähistusest: lahtri domeeni suurus, ühikute kandidaatide arv, murdarvulisus, rearikkumine ning graafikaugus juba valitud ankruteni.
- **Täismudeli tulemus seab piiri (samm 27a).** Laual nr 196 kasutas ka ℓ1-minimaalne duaal 228 ankrut 232-st. Kui lahendamata lauad vajavad peaaegu kogu tõstet, kiirendab eelsõel lahenduvaid laude, kuid lahendamata laude see tõenäoliselt ei lahenda.

### Kavandatud esimene test (ilma uute LP-deta)

- **Andmed:** sammu 20 kirje.
- **Valideerimine:** jäta üks laud välja (*leave-one-board-out*). Vektorid normaliseeritakse ja ennustatakse lähimate naabrite järgi. Masinõpet ei kasutata.
- **Mõõdik:** *recall@k* (k = 10, 20), ehk kas parimate k hulgas on vähemalt üks ankur, mille võimendus on vähemalt pool vooru parimast. Rasked lauad ja nullmõjuga voorud raporteeritakse eraldi.
- **Kontrollid:** juhuslik k-valik ja sammu 09 prioriteedi top-k, mis on sama, mida kasutas `lookahead_top16`.
- **Edasi minna ainult siis**, kui vektorotsing ületab rasketel laudadel selgelt prioriteedi top-k-d. Alles siis tasub kontrollida eelsõela päris lookahead-jooksus.
- **Ettevaatust:** vooru parim võimendus ei tähenda tingimata tõendi jaoks kasulikku ankrut (sammud 22 ja 26). Hiljem tuleks sihtmärgina kasutada ka tõendis tegelikult kasutatud ankruid.

## 2026-11-29 · 27 · Täismudeli piisavus ja varajaste valikute mõju

Kontrollisime kahte eri küsimust. Samm 27a uurib **piisavust**: kas lahendamata laudadel on täpseks tõendiks vajalik info astme 2 tõstes üldse olemas. Samm 27b uurib **leidmist**: kui palju sõltub lookahead-otsingu edu varajastest valikutest. Mõlemad katsed eelregistreeriti enne jooksu. Esmalt tehti 27a ja alles siis 27b, et jooksud ei konkureeriks protsessori pärast.

### 27a · Täismudel 22 lahendamata laual

**Hüpotees.** Eelregistreering on commit'is `9772b860ebfd8a68024f1a8abf5a4d8ff6e9a641`. Enne seda tehti üks proovijooks laual nr 103: mudel 54 060 × 25 759 valmis 0,2 sekundiga, sisepunktimeetod koos crossover'iga lahendas selle 373 sekundiga ja väärkaal oli −1,2·10⁻⁸, duaalsimpleks jõudis 900 s ajapiirini.

- **H1.** Kõigil 22 laual on täismudeli suurim väärkaal arvuliselt ≤ 10⁻⁶.
- **H2.** Nende kõigi kohta saab täpse ratsionaalse duaali, mille standardteegi kontrollija vastu võtab.

**Metoodika.**

- **Lauad:** sammu 16 30 eelarvelauast need 22, millel puudub täpne tõend: nr 11, 97, 101, 103, 141, 162, 177, 187, 196, 197, 203, 205, 214, 218, 221, 251, 257, 284, 318, 339, 360 ja 371.
- **Täismudel:** iga kandidaat on ankur, ehk mudel sisaldab kõiki sammudes 9–26 kasutatud korrutisridu. Seega on täismudeli null alampiir igale adaptiivsele mudelile. Teadaolevat lahendit kasutati ainult diagnostilise sihifunktsioonina.
- **Lahendaja:** HiGHS-i sisepunktimeetod koos crossover'iga, ajapiir 3 600 s laua kohta, 11 ühelõimelist töötajat. Ujukomalahend ja duaal salvestati enne täpse aritmeetika etappi.
- **Täpne etapp:** duaal ratsionaliseeriti otse. Kui see ei õnnestunud, kasutati sammu 10 ℓ1-taastamist.

**Tulemused.** Kõik 22 lauda lahendati, ajapiiri ei saabunud ühelgi. LP aeg oli 104–1 557 s ja kogu jooks kestis 12:12–12:44. [Tulemused](results/step27/lp_full_sa2_check.json) · [Edenemise logi](results/step27/lp_full_sa2_check_progress.log)

- **Suurim väärkaal** oli kõigil laudadel vahemikus −1,7·10⁻⁸ … +8,2·10⁻⁸. Suurim väärtus, 8,2·10⁻⁸, oli laual nr 371. **H1 kehtib arvuliselt.** Ka C-valimi lauad nr 11, 97 ja 101, mida ükski otsinguvariant ei lahendanud, said arvulise nulli. Vastunäite kandidaati ei leitud.
- **Täpset duaali ei saadud ühelgi laual (0/22). H2 lükati ümber.** Täpse aritmeetika etapp lõppes igal laual umbes 33 sekundiga ilma tõendita.

**Uurivad sondid laual nr 196.** Need tehti pärast esimeste tulemuste nägemist ja ei olnud eelregistreeritud. [Sondid](results/step27/lp_full_sa2_probes.json)

| Sond | Tulemus |
| --- | --- |
| HiGHS-i duaali nullist erinevad read | 19 032 rida, mis puudutavad 228 ankrut 232-st |
| Nende 228 ankru mudel, duaalsimpleks (amendment 1, [kood](experiments/lp_full_sa2_reduce.py)) | väärkaal 7,1·10⁻⁹, täpset duaali pole |
| Ankrud duaalmassi järgi, top-k ([kood](experiments/lp_full_sa2_rank_probe.py)) | k = 16: väärkaal 52,5; k = 32: 51,8; k = 64: 48,1; k = 96: 43,5 |
| ℓ1-minimaalne duaal täismudelil, \(b^\top y \ge -10^{-9}\) ([kood](experiments/lp_full_sa2_l1_probe.py)) | 638 s, 18 169 tugirida, 228 ankrut, max \(\lvert y\rvert\) = 84; alammudel jälle ilma täpse duaalita |

HiGHS-i duaali suurimad absoluutväärtused olid umbes 4·10⁵.

**Interpretatsioon.**

- Kõigil 22 laual on täismudeli optimum arvuliselt null. Tulemus on **paljulubav, kuid matemaatiliselt kinnitamata**: arvuline null ilma täpse tõendita ei välista väga väikese positiivse väärkaaluga punkti. Sammus 07 leiti sarnane väärtus, 1,8·10⁻⁹, ja ka toona jäi küsimus lahtiseks.
- Täpne tõend ebaõnnestus, sest **duaal ei ole hõre**. Isegi ℓ1-minimaalne duaal kasutas laual nr 196 18 169 rida ja 228 ankrut. Lahendatud laudade tõendid kasutasid 13–28 ankrut ja umbes 700–2 000 duaalrida. Meie ratsionaliseerimine ümardab iga kordaja eraldi ja nõuab kõigi veerukitsenduste täpset täitmist. Tihedal ja halvasti tingitud duaalil see ei õnnestu.
- **Seletuse kandidaat**, kuid mitte tõestatud väide: kui need lauad on SA-2 järgi otsustatud, vajavad nad peaaegu kogu tõstet, mitte väikest ankruhulka. Siis ei saagi 25–34 ankru juures peatuv otsing tõendit leida. Seda toetab ka top-k sond: 96 ankruga jäi väärkaal veel 43 juurde. Ühe laua sondid ja ℓ1-lahendi mitteunikaalsus ei luba seda veel üldistada.
- **Piisavuse ja leidmise küsimus on lahutatud ainult arvuliselt.** Rangeks lahutuseks on vaja täpset LP-lahendajat või hõredat täpset duaali.

### 27b · Varajaste valikute mõju laual nr 219

**Hüpotees.** Eelregistreering on commit'is `4994be3347149c43b8b55d931c5f9806891a5c84`. Laud nr 219 lahenes sammus 26 `ids` variandiga 94 sekundiga ja 13 ankruga. `ids` režiimis mõjutab seeme ainult esimese skautimis-LP juhuslikku suunda, pärast seda on trajektoor deterministlik. Harud, igaühes 10 jooksu:

- `seeds`: seemned 0–9;
- `first1`: seeme 0 ja juhuslik sunnitud esimene ankur, kümme erinevat ankrut;
- `first3`: seeme 0, sama esimene ankur nagu `first1` jooksul ning kaks juhuslikku lisaankrut, nii et harud on pesastatud.

Hüpoteesid:

- **H1.** Vähemalt 3 uut seemet üheksast ebaõnnestub.
- **H2.** Vähemalt 3 jooksu `first1` harust ebaõnnestub.
- **H3.** `first3` harus ebaõnnestub rohkem jooksusid kui `first1` harus.

Lõplike ankruhulkade kattuvus (Jaccard) lisati analüüsi kasutaja soovil pärast eelregistreeringut, kuid enne tulemuste nägemist. See on kirjeldav mõõdik.

**Metoodika.**

- **Seaded:** soe käivitus, ankrupiir 48, LP ajapiiri ei olnud, 1 200 s eelarve jooksu kohta, 14 töötajat. Funktsioonil `run()` on nüüd parameeter `prefix`, mille vaikeväärtus on tühi. Seeme 0 kordas sammu 26 jooksu: 13 ankrut ja 87 s.
- **Ajamõõtmiste segaja:** 27b esimese umbes 8 minuti jooksul töötas samal ajal üks 27a ℓ1-sondi protsess.

**Tulemused.** Kõik 30 tööd lõppesid vigadeta, kestus 12:44–13:09. [Tulemused](results/step27/lp_early_choice.json) · [Analüüs](results/step27/lp_early_choice_analysis.json)

| Haru | Tõendeid | Ebaõnnestunud | Tõendi ankrud | Tõendi aeg |
| --- | ---: | --- | --- | --- |
| `seeds` | **4 / 10** | seemned 3–8, kõik eelarve tõttu | 13, 17, 22, 23 | 87–911 s |
| `first1` | **10 / 10** | – | 12–22 (mediaan 14) | 82–752 s |
| `first3` | 8 / 10 | jooks 0 (eelarve), jooks 6 (null-väärkaal ilma täpse duaalita) | 15–22 | 160–786 s |

- **H1 leidis kinnitust:** 6 uut seemet üheksast ebaõnnestus.
- **H2 lükati ümber:** `first1` harus ei ebaõnnestunud ükski jooks.
- **H3 leidis kinnitust:** `first3` harus ebaõnnestus 2 jooksu, `first1` harus 0.

**Faasid.** Viis ebaõnnestunud seemet kuuest (4–8) ei leidnud lahendit üldse, ehk jäid skautimisfaasi. Seeme 3 leidis lahendi juba 3 ankruga, kuid ei jõudnud 1 200 s jooksul ühesuse tõendini.

**Lõplike ankruhulkade kattuvus seemne 0 hulgaga** (Jaccardi keskmine):

| Haru | Keskmine kattuvus | Vahemik |
| --- | ---: | --- |
| `seeds` | 0,17 | 0,03–0,30 |
| `first1` | 0,68 | 0,41–0,93 |
| `first3` | 0,43 | 0,16–0,81 |

Edukate jooksude omavaheline keskmine kattuvus oli 0,38, ebaõnnestunute oma 0,08 ning edukate ja ebaõnnestunute vahel 0,14.

**Restart'i esialgne simulatsioon** `seeds` haru ajajaotuse põhjal: oodatav aeg tõendini on 987 s, kui restart tehakse 100 s järel, 1 384 s 300 s järel ja 2 318 s ilma restart'ita (1 200 s järel).

**Interpretatsioon.**

- **Skautimise suund mõjutab otsingut palju rohkem kui esimene ankur.** Kui seemne 0 skautimissuund säilis, taastus otsing juhuslikust esimesest ankrust alati: 10/10 tõendit ja lõplik hulk kattus algsega keskmiselt 0,68 ulatuses. Teine skautimissuund viis hoopis teise trajektoorini, kattuvus keskmiselt 0,17, ja lõppes kuuel juhul kümnest eduta. Kolm sunnitud ankrut häirisid otsingut rohkem kui üks, kuid vähem kui teine seeme.
- **Ebaõnnestumised on peamiselt skautimisfaasis.** Otsing ei leia lahendit, mitte ei jää hätta ühesuse tõestamisega. Edukad trajektoorid jõuavad sarnaste ankruhulkadeni, ebaõnnestunud hajuvad eri suundadesse.
- **Samm 26 tuleb seda arvestades ümber hinnata.** Laua nr 219 94-sekundiline lahendus oli osaliselt õnnelik seeme: kümnest seemnest lahendasid selle 1 200 s jooksul neli ja alla 100 s ainult üks. Seega võib sammu 26 portfellis nähtud mitmekesisus („iga laud lahenes ainult ühe variandiga“) tulla suuresti skautimise juhuslikkusest, mitte variantide endi erinevusest.
- **Restart'i hinnang on ebakindel.** See põhineb nelja edukal jooksul, millest üks oli väga kiire. Lühike restart näib kasulik, kuid seda peab kontrollima päris restart-algoritmiga fikseeritud eelarvega ja mitmel laual.
- **Ulatus:** üks laud, 30 jooksu, aeg mõõdetud 14 paralleelse töö koormuse all.

### Otsused

- Täismudel annab lahendamata laudadel arvulise nulli. Ankrute otsingu optimeerimist ei peata, kuid range lahutuse jaoks on järgmine samm täpne LP-lahendaja (näiteks SoPlexi ratsionaalne režiim või QSopt_ex). Selle allalaadimiseks on vaja kasutaja luba.
- Restart'i ja portfelli edasine võrdlus peab hõlmama ka **seemneid**, mitte ainult variante. Üks variant mitme seemnega võib anda sama mitmekesisuse kui mitu varianti.
- Vektorite suunda (eelmised kaks kavandatud sissekannet) see tulemus ei muuda. Skautimisfaasi tähtsus viitab aga sellele, et olekuvektorid (esitus 1) võiksid tuvastada ebaõnnestuva trajektoori juba varakult.

### Lahtised küsimused

- Kas täpne LP-lahendaja kinnitab täismudeli nulli? Kui see leiab mõnel laual positiivse väärkaaluga ratsionaalse punkti, on see vastunäide.
- Kui väike on lahendamata laual vähim ankruhulk, mille väärkaal on null? Sondid annavad ainult nõrga vihje, et see on suur.
- Kas fikseeritud eelarvega päris restart-algoritm (uus seeme iga T sekundi järel) lahendab rohkem eelarvelaudu kui üks pikk jooks? Kas portfell „üks variant mitme seemnega“ on sama hea kui sammu 26 kolm varianti?
- Miks leidis seeme 3 lahendi juba 3 ankruga, kuid ei tõestanud ühesust 1 200 s jooksul?

### Reprodutseeritavus

- **Commit'id:**
  - `9772b860ebfd8a68024f1a8abf5a4d8ff6e9a641`: 27a eelregistreering;
  - `4994be3347149c43b8b55d931c5f9806891a5c84`: 27b eelregistreering ja `prefix`;
  - `92c9742c9bf394233e03284ea443773963560e5d`: tulemused, sondid ja analüüs.
- **Keskkond:** Python 3.12.10 Windowsis, NumPy 2.5.5, SciPy 1.18.1 ja `highspy` 1.16.0 kaustast `.deps` (`PYTHONPATH=.deps`). Masin oli Intel i7-13700K. Täismudeli lahendid (`*_full_solve.npz`) asuvad Gitist väljas kaustas `certificates_forum_sample/`.
- **Seemned:** 27a ei kasuta juhuslikkust. 27b kasutab skautimisseemneid 0–9 ning sunnitud ankruid `Random(1000).sample` ja `Random(2000 + i)`.
- **Artefaktid:** [Täismudeli kood](experiments/lp_full_sa2_check.py) · [Varajaste valikute kood](experiments/lp_early_choice_experiment.py) · [Analüüs](experiments/lp_early_choice_analysis.py)

```powershell
$env:PYTHONPATH = ".deps"
python lp_full_sa2_check.py --output lp_full_sa2_check.json
python lp_full_sa2_reduce.py --output lp_full_sa2_reduce.json --boards 196
python lp_full_sa2_rank_probe.py 196 16 24 32 48 64 96
python lp_full_sa2_l1_probe.py 196 1e-9
python lp_early_choice_experiment.py --output lp_early_choice.json
python lp_early_choice_analysis.py
```

## 2026-11-29 · 28 · Vektoreelsõel ankrute jaoks (tagasivaateline test)

**Hüpotees.** Kontrollisime kavandatud uurimissuuna esimest testi: kas odav ankruvektor ja lähimad naabrid suudavad valida väikese kandidaatide hulga, milles on peaaegu alati vähemalt üks kasulik ankur? Kui jah, saaks trial-LP-d teha ainult selle hulga jaoks. Eelregistreering on commit'is `bbe80807cf8336fa61cc7ed2dc3d044544dc15be`, enne ühegi tunnuse arvutamist.

- **H1.** kNN recall@20 ≥ sammu 09 prioriteedi recall@20 + 0,10.
- **H2.** kNN recall@20 ≥ 0,90.
- **H3.** kNN paneb vooru parima ankru oma 20 parima hulka sagedamini kui prioriteet.

Eelsõela tasub päris jooksus proovida ainult siis, kui kehtivad nii H1 kui ka H2.

**Metoodika.**

- **Andmed.** Sammu 20 kirje: üheksa rasket lauda, neist kolm B-valimist ja kuus C-valimist. Otsinguks oli muutmata juhusliku skautimisega lookahead seemnega 0, iga vooru kohta on teada iga kasutamata ankru täpne võimendus. Uusi trial-LP-sid ei lahendatud.
- **Vooru punkti taastamine.** Kirje ei salvesta vooru LP punkti, seega ehitati iga skautimisvoor ankrujada põhjal uuesti: sama mudel, seemne 0 skautimiskulu ja sama `solve()`. Kontrolliks arvutati igal laual kolmes voorus valitud ankru liikumine külma LP-ga uuesti. **Kõik 27 kontrolli langesid salvestatud võimendusega kokku 10⁻¹³ täpsusega.**
- **Ankru vektor, 11 tunnust.** Kõik tunnused on arvutatud ainult vooru seisust ja ei sõltu numbrite tähistusest:
  - \(x_a\) ja murdarvulisus;
  - sammu 09 rearikkumise lipp;
  - väikseim partnerite mahutavus miinus \(x_a\);
  - lahtri domeeni suurus ja kolm sorditud ühikusuurust;
  - suurim \(x\) grupikaaslaste seas;
  - murdarvuliste kandidaatide arv neljas grupis;
  - valitud ankrute arv neis gruppides.

  Iga tunnus z-normaliseeriti vooru sees.
- **Ennustus.** Iga laud jäeti kordamööda välja (*leave-one-board-out*). Kandidaadi skoor oli tema 50 lähima naabri (koosinussarnasus) keskmine silt.
- **Silt „kasulik”:** võimendus on vähemalt pool vooru parimast.
- **Võrdlused:** sammu 09 prioriteet, mis on sama järjestus, mida kasutas sammus 14 ebaõnnestunud `lookahead_top16`, ja juhusliku top-k oodatav recall.
- **Amendment 1**, enne ühegi tunnuse või tulemuse nägemist: esimene jooks katkes, sest eelarvelaua viimane voor võib katkeda trial-LP-de keskel ja siis puudub valitud ankur. Sellised voorud jäeti välja. Laua tasemel tekkinud viga salvestatakse nüüd tulemusena, mitte ei katkesta jooksu. Commit `fa98df2f5fe52bc4014e21314670f909fa7fa742`.

**Tulemused.** Analüüsiti 122 vooru. 67 nullmõjuga vooru jäeti välja, samuti katkenud ja ühesusfaasi voorud. Keskmiselt oli vooru kandidaatidest kasulikud **3,8%**, ehk umbes 9 ankrut 230-st. [Tulemused](results/step28/lp_vector_prefilter.json) · [Tunnused](results/step28/lp_vector_prefilter_features.npz)

| recall | kNN | prioriteet | juhuslik |
| --- | ---: | ---: | ---: |
| @10, kõik | **0,50** | 0,20 | 0,29 |
| @20, kõik | **0,61** | 0,39 | 0,47 |
| @20, B (3 lauda, 37 vooru) | 0,49 | 0,57 | 0,53 |
| @20, C (6 lauda, 85 vooru) | **0,67** | 0,32 | 0,44 |
| vooru parim ankur top 20 hulgas, kõik | **0,18** | 0,13 | – |

- **H1 leidis kinnitust:** 0,61 ≥ 0,39 + 0,10.
- **H2 lükati ümber:** 0,61 jäi kaugele alla 0,90.
- **H3 leidis kinnitust:** 0,18 > 0,13.

**Eelregistreerimata uuriv lisa:** recall suurema k korral. [Kõverad](results/step28/lp_vector_prefilter_curve.json) · [Kood](experiments/lp_vector_prefilter_curve.py)

| k | 30 | 40 | 60 | 80 | 120 |
| --- | ---: | ---: | ---: | ---: | ---: |
| kNN | 0,77 | 0,82 | 0,89 | 0,92 | 0,98 |
| prioriteet | 0,52 | 0,56 | 0,72 | 0,80 | 0,89 |
| juhuslik | 0,58 | 0,66 | 0,77 | 0,83 | 0,91 |

**Interpretatsioon.**

- **Prioriteet on rasketel laudadel juhuslikust valikust halvem.** Selle recall@20 oli 0,39, juhusliku valiku oma 0,47, ja C-valimis vastavalt 0,32 ja 0,44. See seletab sammu 14 tulemust: `lookahead_top16` jättis kasulikud ankrud süsteemselt välja, mitte ainult juhuslikult.
- **Tunnuste ühine muster sisaldab infot**, mida ükski tunnus üksi ei andnud (sammud 20–22). C-valimis oli kNN-i recall@20 0,67, prioriteedil 0,32. Siiski on vooru parim ankur kNN-i 20 parima hulgas vaid 18% voorudest.
- **20 ankru eelsõelaks sellest ei piisa.** 90% recall'i saavutamiseks on vaja umbes 60–80 kandidaati 230-st. See säästaks trial-LP-sid umbes 3–4 korda, mitte suurusjärgu võrra.
- **B-valimis ei olnud kNN parem kui juhuslik valik.** Need on lauad, mida lookahead lahendab. Seega ei ole kindel, et eelsõel säilitaks edu just seal, kus see praegu olemas on.
- **Ulatus.** Ainult 9 lauda ja üks seeme. Silt on vooru võimendus, mis ei tähenda tingimata tõendi jaoks kasulikku ankrut (sammud 22 ja 26). Hinnatakse kirjes salvestatud trajektoori: kui eelsõel valiks teisiti, poleks järgmisi voore enam näha. Suurema k kõverad on eelregistreerimata.

### Otsused

- Eelregistreeritud kriteeriumi järgi **päris jooksu eelsõelaga ei tee**, sest H2 ei kehtinud.
- Vektorite suund ei ole suletud: tunnuste ühine muster ennustab C-valimis selgelt paremini kui prioriteet. Kui hiljem kaalutakse eelsõela, peaks see olema „kNN top-60–80” ehk umbes 3-kordne sääst. Enne seda tuleb kontrollida B-valimi probleemi ning kasutada sihtmärgina tõendis tegelikult kasutatud ankruid.
- Sammu 09 prioriteeti ei tohi kasutada eelsõelana.

### Lahtised küsimused

- Kas kNN ennustab paremini, kui sihtmärk on tõendis kasutatud ankur? Selleks on vaja jooksude kirjet koos tõenditega, näiteks sammude 26–27 tõestatud laudadelt.
- Kas mõjuvektorid (\(x_{\text{pärast}} - x_{\text{enne}}\), kavandatud esitus 2) ennustavad paremini kui oleku tunnused?
- Miks ei töötanud kNN B-valimis? Kas põhjus on B-voorude väikeses arvus (37) või selles, et nende laudade kasulikud ankrud erinevad C-laudade omadest?

### Reprodutseeritavus

- **Commit'id:**
  - `bbe80807cf8336fa61cc7ed2dc3d044544dc15be`: eelregistreering;
  - `fa98df2f5fe52bc4014e21314670f909fa7fa742`: amendment 1;
  - `30b94a7afa48926a067bd5d41249fb31a190c4fc`: tunnused, tulemused ja uurivad kõverad.
- **Keskkond:** Python 3.12.10 Windowsis, NumPy 2.5.5, SciPy 1.18.1 ja `highspy` 1.16.0 kaustast `.deps` (`PYTHONPATH=.deps`). Tunnuste arvutamine võttis 9 protsessiga mõne minuti, analüüs mõne sekundi.
- **Seemned:** kirje skautimisseeme 0. Analüüs juhuslikkust ei kasuta.
- **Artefaktid:** [Katsekood](experiments/lp_vector_prefilter.py) · [Sammu 20 kirje](results/step20/lp_score_record.jsonl)

```powershell
$env:PYTHONPATH = ".deps"
python lp_vector_prefilter.py features
python lp_vector_prefilter.py analyze
python lp_vector_prefilter_curve.py
```

## 2026-11-29 · 29 · Täismudeli täpsed tõendid range komplementaarsuse abil

**Hüpotees.** Sammus 27a oli täismudeli väärkaal kõigil 22 laual arvuliselt null, kuid täpset duaali ei saadud ühelgi neist (H2 0/22). Duaalid olid tihedad ja ümardamine rikkus veerutingimusi. Täpse LP-lahendaja (SCIP 10 täpne režiim) ühekordne kasutamine ei õnnestunud: PySCIPOpt 6.3.0 Windowsi pakett, 48,3 MB ja allalaaditud kasutaja loal, oli kompileeritud ilma täpse režiimita („SCIP was compiled without exact solve support“) ning see eemaldati.

Selle asemel ehitasime täpse tõendi ise. Kui tõstetud lahend \(x^*\) on täismudeli ainus optimum, annab Goldmani–Tuckeri range komplementaarsuse teoreem optimaalse duaali \(y\), millel kehtib \(A_T^\top y = c_T\) lahendi toel \(T\) ja kõigil ülejäänud veergudel on rangelt positiivne vahe. Sellist duaali ümardamine ei riku. Ümardamise järel tuleb täpselt taastada ainult võrdused \(T\)-l. Kui need kehtivad täpselt, siis \(b^\top y = (Ax^*)^\top y = c^\top x^* = 0\).

**Metoodika.** [Teostus](sudoku_lp/lp_strict_dual.py) · [Jooks](experiments/lp_full_sa2_exact.py)

1. **Range vahega duaal.** Lahendasime LP: maksimeerida \(\delta\) tingimustel \(A_T^\top y = c_T\), \(A_N^\top y + \delta \le c_N\), \(\lvert y\rvert \le 10^4\), \(\delta \le 1\). Lahendaja oli HiGHS-i sisepunktimeetod ilma crossover'ita, sest sisepunkt sobib siia isegi paremini kui tipp.
2. **Ümardamine.** \(y\) ümardati võrele \(1/2^{32}\).
3. **Võrduste taastamine.** Valisime \(\lvert T\rvert\) rida \(R\) nii, et plokk \(A[R, T]\) oleks pööratav: reapivotiga LU puudutatud ridadel. Seejärel lahendasime täpsete murdudega \(A[R,T]^\top z = c_T - A_T^\top y_{\text{ümar}}\), hõreda elimineerimisega ujukoma-LU pivotijärjekorras.
4. **Täpne kontroll.** Kõik võrdused ja võrratused kontrolliti täisarvudega. Seejärel tulid `verify_and_select`, paketi koostamine ja standardteegi kontrollija.

**Prototüüp laual nr 196,** tehtud enne eelregistreeringut:

- \(\lvert T\rvert = 1\,711\) ja \(A_T\) oli täisastakuga.
- LP crossover'iga: 2 700 s, väikseim vahe 1,0.
- LP ilma crossover'ita: 775 s, väikseim vahe 9,6, võrduste jääk \(5\cdot10^{-11}\).
- Täpne samm võttis 1,8 s.
- Teel tuli parandada üks viga: `scipy.linalg.lu(..., p_indices=True)` tähendab \(A = L[p]U\), mitte \(A[p] = LU\).

**Eelregistreering** on commit'is `3bb3aa9f88cd17d96f25d0b78a003cc29de5ec8d`.

- **H1.** Kõik 22 lauda saavad täpse tõendi, mille standardteegi kontrollija vastu võtab.
- Kui koondunud LP annab \(\delta \le 10^{-9}\), tähendab see, et lahend ei ole ainus optimum, ehk vastunäite kandidaati.
- Seaded: 11 töötajat, ajapiir 3 600 s.

**Amendment 1** (commit `05b4bf3f56f9f082aa0afdb6fba8643bbd3e871f`) tehti siis, kui 11 lauda 22-st oli valmis ja neist 3 jõudnud ajapiirini.

- Skript märkis ajapiiri juhud ekslikult `no_strict_dual: True`. Nende iteraatide võrduste jääk oli umbes \(5\cdot10^4\), ehk LP ei olnud koondunud. Seetõttu ei ütle need ühesuse kohta midagi.
- Klassifikatsioon parandati: vastunäite kandidaadiks loetakse ainult koondunud LP.
- Ajapiirini jõudnud lauad käivitati hiljem uuesti eraldi väljundfaili: 3 töötajat, ajapiir 10 800 s.

**Tulemused.** [Esimene jooks](results/step29/lp_full_sa2_exact.json) · [Kordusjooks](results/step29/lp_full_sa2_exact_rerun.json) · [Edenemine 1](results/step29/lp_full_sa2_exact_progress.log) · [Edenemine 2](results/step29/lp_full_sa2_exact_rerun_progress.log)

| Jooks | Lauad | Tõestatud | Ajapiir | Viga |
| --- | ---: | ---: | ---: | ---: |
| Esimene, 11 töötajat, 3 600 s (14:22–16:21) | 22 | 12 | 10 | 0 |
| Kordusjooks, 3 töötajat, 10 800 s (16:22–19:35) | 10 | 10 | 0 | 0 |
| **Kokku** | **22** | **22** | – | 0 |

- **Kõik 22 lauda tõestatud:** nr 11, 97, 101, 103, 141, 162, 177, 187, 196, 197, 203, 205, 214, 218, 221, 251, 257, 284, 318, 339, 360 ja 371.
- **Vahe-LP-d** koondusid kõik (olek `Optimal`). Väikseim vahe oli 1,65–13,8, väikseim laual nr 221 ja suurim laual nr 284.
- **Tõendi nimetajad** olid kõigil laudadel 10-kohalised.
- **Laua kogukestus** oli 11 töötaja koormuse all 2 065–3 199 s, kordusjooksus 3 töötajaga 2 487–3 825 s.

**Sõltumatud kontrollid.** Kõik 22 paketti läbisid isoleeritud standardteegi kontrollija (`python -I -S`) ja sammu 15 negatiivsed kontrollid. Kõik 22 olid PASS ning muudetud koopiad lükati tagasi kokku 145 korral. Mudelid olid 47 492–59 396 võrrandit ja 23 655–31 008 veergu. [Kontrollija logi](results/step29/lp_full_sa2_exact_standalone.log) · [Negatiivsed kontrollid](results/step29/lp_full_sa2_exact_tamper.log)

**Interpretatsioon.**

- **Kõik sammu 16 30 eelarvelauda on nüüd astme 2 Sherali–Adamsi relaksatsiooniga rangelt otsustatud.** 8 neist said hõreda otsingutõendi (sammud 25 ja 26), 22 täismudeli tõendi. Ka C-valimi lauad nr 11, 97 ja 101, mida ükski otsinguvariant ei lahendanud, said täpse tõendi.
- **Piisavuse ja leidmise küsimus on nüüd rangelt lahutatud.** Nendel laudadel oli tõend kogu aeg olemas, aga otsing ei leidnud seda. Sammu 27a sõnastus „ainult arvuliselt lahutatud“ on sellega ületatud.
- **Täismudel on nende laudade jaoks otsinguta lahendaja.** Kui tõste lubatav hulk sisaldab \(x\)-muutujates ainult ühte punkti, annab suvalise sihifunktsiooniga LP otse lahendi. Hind on üks suur LP, umbes 54 000 × 25 000, ja 15–60 minutit.
- **Meetod on üldine.** Range vahega duaal, ümardamine ja täpne võrduste parandus sobivad igale suurele LP-le, mille optimum on unikaalne ja täisarvuline. Kui väikseim vahe on suur (siin vähemalt 1,65), ei riku ümardamine \(2^{-32}\) täpsusega midagi.
- **Ulatus.** Tulemus kehtib kõigi 30 laua kohta 50-liikmelisest foorumivalimist pärast tõendatud eeltöötlust: tugev propagatsioon ja tõendatud välistused. See ei tõesta, et SA-2 otsustab iga 9 × 9 Sudoku.

### Otsused

- Sammu 27a H2 ebaõnnestumine on ületatud. Täismudeli tõendi saab nüüd alati, kui ühesus kehtib ja range vahega LP koondub.
- Järgmiseks: rühmahõre duaal laual nr 196. Kas sellelt laualt leidub lühike tõend, ehk väike piisav ankruhulk, kui teame, et tõend on olemas?
- Pärast seda tulevad kovariatsioonimaatriksi katsed kokkulepitud järjekorras: stabiilsus, kandidaadi skoor \(s_i\), spektri jälg 27b andmetel ja spektraalne portfell.

### Lahtised küsimused

- Kui väike on nende 22 laua vähim piisav ankruhulk? Kontrollimiseks: rühmahõre duaal ja kustutusfilter ülempiiriks, hädavajalikud ankrud alampiiriks.
- Kas sama meetod lahendab suurema ja raskema valimi, näiteks 17 vihjega või `hardest` tüüpi lauad?
- Kas vahe-LP-d saab kiirendada, näiteks soojendatud käivitusega täismudeli lahendist või väiksema kastiga?

### Reprodutseeritavus

- **Commit'id:** `3bb3aa9f88cd17d96f25d0b78a003cc29de5ec8d` (eelregistreering ja meetod), `05b4bf3f56f9f082aa0afdb6fba8643bbd3e871f` (amendment 1), `71f90519eda8e8f88d9e20f5a9eba238010d105c` (tulemused ja kontrollilogid).
- **Keskkond:** Python 3.12.10 Windowsis, NumPy 2.5.5, SciPy 1.18.1 ja `highspy` 1.16.0 kaustast `.deps` (`PYTHONPATH=.deps`). Masin oli Intel i7-13700K. Paketid `forum1106_*_fullstrict_*` asuvad Gitist väljas kaustas `certificates_forum_sample/` ja luuakse uuesti alloleva käsuga.
- **Seemned:** juhuslikkust ei kasutata.
- **Allikas:** range komplementaarsus, A. J. Goldman ja A. W. Tucker, „Theory of linear programming“ (1956).

```powershell
$env:PYTHONPATH = ".deps"
python lp_full_sa2_exact.py --output lp_full_sa2_exact.json
python lp_full_sa2_exact.py --output lp_full_sa2_exact_rerun.json --boards 101 197 203 205 214 221 257 339 360 371 --workers 3 --time-limit 10800
python -I -S verify_adaptive_certificate.py certificates_forum_sample\forum1106_196_fullstrict_certificate.json
python -I -S check_verifier_tamper.py certificates_forum_sample\forum1106_196_fullstrict_certificate.json
```

## 2026-11-29 · 30 · Lühikese tõendi otsing ja kovariatsiooni stabiilsus

### 30a · Rühmahõre duaal laual nr 196

**Hüpotees.** Laual nr 196 on täismudelis täpne tõend (samm 29), kuid ükski lookahead-variant seda ei leidnud. Kontrollisime, kas sama tõend on saadaval ka väikese ankruhulgaga, mis jääb otsingu 48 ankru piiresse. Eelregistreering on commit'is `7d5ce8d38aeabf8e4eac67c4f677efd00b6d7094`.

- **H1.** Mõni voor leiab hulga, kus on kuni 48 ankrut ja mille mudelil on täpne nulltõend.

**Metoodika.** Kõigi optimaalsete duaalide hulgast minimeerisime ankrupõhiste suuruste kaalutud summat:
\[
\min \sum_a w_a t_a \quad\text{tingimustel}\quad A_T^\top y = c_T,\; A_N^\top y \le c_N,\; \lvert y_r\rvert \le t_{\text{ankur}(r)} .
\]
See on ankrute arvu kumer asendaja. Baasridu ei karistatud. Lahendaja oli HiGHS-i sisepunktimeetod koos crossover'iga. Kaalud olid voorus 0 kõik 1, järgmistes voorudes \(w_a = 1/(t_a + 10^{-3})\). Voore oli kuni kolm. [Kood](experiments/lp_group_sparse_dual.py)

**Amendment 1** (commit `7c46d5b9682f0971ee08b77802a8c4e08a02d928`). Esimeses katses andis voor 0 220 ankrut 2 171 sekundiga. Seejärel hakkas skript ilma ajapiirita kontrollima 220 ankru alammudelit, mis on peaaegu täismudel. Kasutaja palvel jooks peatati. Täiendus:

- alammudeli kontroll jäetakse vahele, kui hulgas on üle 48 ankru, sest H1 käsitleb ainult kuni 48 ankruga hulki;
- iga vooru \(y\) ja \(t\) salvestatakse kohe;
- voor 0 tehti uuesti.

Esimese katse 36 minutit läksid kaduma. [Esimese katse logi](results/step30/lp_group_sparse_dual_196_attempt1.log)

Teel tuli parandada ka üks viga: bashi heredoc muutis `\n` päris reavahetuseks ja skript ei kompileerunud. See parandati enne commit'i.

**Tulemused.** [Tulemused](results/step30/lp_group_sparse_dual_196.json) · [Edenemine](results/step30/lp_group_sparse_dual_196_progress.log)

| Voor | Ankruid \(t_a > 10^{-6}\) | \(t_a > 0{,}1\) | \(t_a > 1\) | LP aeg |
| --- | ---: | ---: | ---: | ---: |
| 0 (\(w = 1\)) | 220 | 212 | 121 | 2 159 s |
| 1 | 172 | 150 | 92 | 1 420 s |
| 2 | 135 | 109 | 81 | 704 s |

Kordusjooksu voor 0 kordas esimese katse tulemust, 220 ankrut. **H1 lükati ümber:** ükski voor ei andnud kuni 48 ankruga hulka.

**Interpretatsioon.**

- Iga vooru \(y\) on täismudeli optimaalne duaal, mis kasutab ainult hulga \(S\) ankrute ridu. Seetõttu on \(S\) **arvuliselt** piisav ankruhulk. Selle laua tõendi suuruse ülempiir on seega umbes **135 ankrut 232-st**. Täpne tõend 135 ankru mudelile tegemata, sest kontroll jäi täienduse järgi vahele.
- Ümberkaalumine vähendas hulka igas voorus umbes 22%, nii et piir ei ole veel stabiliseerunud. Rohkem voore võiks hulka edasi vähendada. Eelregistreeringus oli piiriks kolm vooru.
- Duaali kaal on jaotunud ühtlaselt. Ka voorus 2 on \(t_a > 1\) veel 81 ankrul.
- **Kuidas lugeda:** lühikest tõendit see surrogaat ei leidnud. See ei tõesta, et lühikest tõendit ei ole. Selleks oleks vaja alampiiri, näiteks täismudeli testi iga ankru eemaldamisega (hädavajalikud ankrud).
- Lookahead jõudis sellel laual 23–34 ankruni. Kui tegelik vajadus on kümnetes ankrutes üle 48, ei saanudki otsing praeguse piiriga tõendini jõuda.

### 30b · Kovariatsiooni efektiivne dimensioon (kirjeldav)

**Küsimus**, kirja pandud enne jooksu (commit `b8a20da`): kas vahepealsete relaksatsioonide määramatus on koondunud vähestesse suundadesse ja kas see erineb lühikese tõendiga laua nr 219 ning tõenäoliselt pika tõendiga laua nr 196 vahel?

**Metoodika.** Mõlemal laual järgiti sammu 26 `ids`-jooksu ankrujada. Pärast 0, 5, 10, 15 ja 20 ankrut lahendati mudel 32 juhusliku Gaussi sihifunktsiooniga. Isotroopse müra null-mudel oli 32 Gaussi punkti samas ruumis. [Kood](experiments/lp_covariance_dimension.py) · [Tulemused](results/step30/lp_covariance_dimension.json)

**Tulemused.**

| | Osalussuhe | Top 5 osakaal | Suurim põhinurk 16 vs 16 |
| --- | ---: | ---: | ---: |
| nr 219 (0–10 ankrut) | 16,1 | 46% | 88–90° |
| nr 196 (0–20 ankrut) | 15,7–16,3 | 45–46% | 84–90° |
| isotroopne müra | 27,3 | 26% | 89° |

Laual nr 196 langes koguvariatsioon 20 ankru jooksul 11,9-lt 9,7-le.

**Interpretatsioon.** Määramatus on koondunum kui isotroopses müras, ehk struktuur on olemas. Laudade vahel aga erinevust ei olnud, seega ei ennusta efektiivne dimensioon tõendi pikkust. 16 punktiga valimis on top-5 alamruum ebastabiilne.

### 30c · Kovariatsiooni stabiilsus valimi suuruse järgi (kirjeldav)

**Küsimus**, kirja pandud enne jooksu (commit `9fa1397`): millised kovariatsioonist tuletatud suurused stabiliseeruvad valimi kasvades? Kasutaja tegi ettepaneku mõõta eraldi omavektoreid, alamruumi, kandidaatide skoore ja spektrit. Võrdlesime kahte sõltumatut valimit suurusega n = 16, 32, 64 ja 128. Olekud olid laual nr 219 pärast 0, 5 ja 10 ankrut ning laual nr 196 pärast 0, 10 ja 20 ankrut. Võrdluseks oli isotroopne null-mudel. [Kood](experiments/lp_covariance_stability.py) · [Tulemused](results/step30/lp_covariance_stability.json)

**Tulemused** (vahemikud olekute üle):

| Suurus | n = 16 | n = 128 | Null-mudel |
| --- | --- | --- | --- |
| Kandidaadi dispersioon \(C_{ii}\), Spearman | 0,56–0,68 | **0,88–0,94** | ≈ 0 |
| Spektraalne skoor \(s_i\) (k = 5), Spearman | 0,47–0,65 | 0,75–0,88 | ≈ 0 |
| Top-20 kattuvus, \(C_{ii}\) | 2–8 / 20 | 13–14 / 20 | – |
| Top-10 omaväärtuste suhteline erinevus | 0,09–0,14 | 0,04–0,05 | – |
| Väikseim põhinurk (top 5) | 33–48° | 19–26° | 74–79° |
| Viies põhinurk (top 5) | 83–89° | 65–88° | 86–89° |
| Esimese omavektori \(\lvert\cos\rvert\) | 0,01–0,50 | 0,55–0,74 | – |

**Interpretatsioon.**

- **Kõige stabiilsem on kandidaatide järjestus dispersiooni järgi.** 128 punktiga on Spearmani korrelatsioon kahe valimi vahel 0,88–0,94. Lihtne dispersioon \(C_{ii}\) on stabiilsem kui spektraalne skoor \(s_i\).
- **Spekter on stabiilne juba 16 punktiga.**
- **Suunad stabiliseeruvad aeglaselt.** 128 punktiga on 2–3 esimest suunda üsna kindlad (väikseimad nurgad 19–26°), kuid 4. ja 5. suund jäävad ebastabiilseks. Ka esimese omavektori |cos| jääb vahemikku 0,55–0,74, mis viitab väikesele omaväärtuste vahele.
- Kasutaja ennustus pidas paika: üksikud suunad hüplevad, kuid kandidaatide järjestus on stabiilne. Laual nr 196 on stabiilsus veidi väiksem kui laual nr 219.
- **Ulatus:** kaks lauda, kolm olekut kummalgi. Laual nr 219 on olekud 0 ja 5 peaaegu identsed.

### Otsused

- Lühikese tõendi otsingu tulemus laual nr 196 on, et ülempiir on umbes 135 ankrut (arvuliselt). Tõend tundub olevat pikk, kuid alampiiri meil veel ei ole.
- Kasutaja märkis, et eesmärk on arvutuslik kulu, mitte ankrute arv. Rasketel laudadel on täismudel ühe LP-na (2–25 minutit) praegu kiirem kui lookahead. Järgmiseks kandidaadiks on **kahekordistamine**: ankruid lisatakse odava järjestuse järgi suurustes 32 → 64 → 128 → kõik, iga suuruse kohta üks LP. Järjestuse jaoks sobib kõige stabiilsem odav suurus, kandidaadi dispersioon \(C_{ii}\) 64–128 punktist.
- Adaptiivne kovariatsiooni hindamine, kus järgmised LP-d lahendatakse ±peakomponentide suundades, jääb plaani juhuks, kui suundi on vaja skautimiseks.

### Lahtised küsimused

- Kas rohkemate ümberkaalumise voorudega väheneb laua nr 196 piisav hulk alla 100 ankru? Kas 135 ankru hulgale saab täpse tõendi?
- Milline on hädavajalike ankrute alampiir laual nr 196?
- Kas kahekordistamine \(C_{ii}\) järjestusega lahendab rasked lauad täismudelist kiiremini ja lihtsad lauad lookahead'ist kiiremini?

### Reprodutseeritavus

- **Commit'id:**
  - `7d5ce8d38aeabf8e4eac67c4f677efd00b6d7094`: 30a eelregistreering;
  - `7c46d5b9682f0971ee08b77802a8c4e08a02d928`: 30a amendment 1;
  - `b8a20da` ja `c406e4b`: 30b;
  - `9fa1397` ja `2b1ca23`: 30c;
  - `358f05ed6b2a4b0400c3c85e5fc9298d821a3b80`: 30a tulemused.
- **Keskkond:** Python 3.12.10 Windowsis, NumPy 2.5.5, SciPy 1.18.1 ja `highspy` 1.16.0 kaustast `.deps` (`PYTHONPATH=.deps`). Masin oli Intel i7-13700K. 30b ja 30c jooksid samal ajal 30a-ga, kumbki ühel tuumal.
- **Seemned:** 30b kasutab Gaussi suundi seemnetega 0–31. 30c kasutab seemneid 0–127 ja 1000–1127, null-mudelil seemneks valimi suurus.

```powershell
$env:PYTHONPATH = ".deps"
python lp_group_sparse_dual.py --board 196 --output lp_group_sparse_dual_196.json
python lp_covariance_dimension.py
python lp_covariance_stability.py
```

## 2026-11-29 · Kavandatud uurimissuund · Mitmekesine ankrute valik Schuri täiendiga

See on kavandatud suund, mitte tehtud katse. Ettepaneku tegi kasutaja sammu 31a ajal. Täna uusi katseid ei käivitata. Järgmine katse algab alles siis, kui praegused tööd on lõppenud ja aktiivsed protsessid üle kontrollitud. Paralleelseid raskeid katseid vaikimisi ei käivitata.

### Motivatsioon

- **Samm 30c:** kandidaadi dispersioonist \(C_{ii}\) ja spektraalsest skoorist \(s_i\) saab stabiilse järjestuse, Spearman 0,88–0,94 128 punktiga.
- **Samm 31a**, esialgsed tulemused: stabiilne järjestus ei olnud kasulik. 128 ankruga jõudsid täpse tõendini juhuslik järjestus ja prioriteet, sealhulgas pika tõendiga laual nr 196. \(C_{ii}\) ja \(s_i\) järjestuse korral jäi laudadel nr 219 ja 274 punkt 128 ankru juures murdarvuliseks ning täismudeli skautimis-LP jõudis koormuse all ajapiirini.
- **Võimalik seletus:** suure dispersiooniga kandidaadid on korreleeritud ja kirjeldavad samu vabadusastmeid, nii et nende hulk on suur, kuid liiane. See sobib kokku sammu 19 tähelepanekuga, et ankrute ühismõju on sageli liiane.

**Hüpotees.** Kovariatsiooni diagonaaliväline info võimaldab moodustada mitmekesisema ja tõendi jaoks kasulikuma ankruhulga ilma trial-LP-deta.

### Meetod: ahne Schuri täiend (pivoted Cholesky)

Alguses \(R^{(0)} = C\). Igal sammul valitakse kandidaat suurima jääkdispersiooniga, \(a_t = \arg\max_{i \notin S} R^{(t)}_{ii}\), ja jääkmaatriksit uuendatakse:
\[
R^{(t+1)} = R^{(t)} - \frac{R^{(t)}_{:,a_t} R^{(t)}_{a_t,:}}{R^{(t)}_{a_t a_t}}.
\]

See on ahne kovariatsiooni alammaatriksi determinandi maksimeerimine, ehk mitmekesise hulga valik.

### Piirangud

- SA-2 ankru lisamine ei ole sama mis kandidaadi fikseerimine. Schuri täiend on liiasuse heuristiline hinnang, mitte ankru mõju garantii.
- Korrelatsioon ei tõesta tõendi jaoks liiasust.
- \(m\) punktist arvutatud kovariatsiooni aste on kuni \(m-1\). 128 punkti korral ammendub aste **täpselt kahekordistamise 128 ankru etapil**. Seepärast tuleb enne katset fikseerida kas \(m \ge 256\) punkti või regulariseerimine \(C + \varepsilon I\) koos varureegliga.
- \(C_{ii}\) stabiilsus ei taga Schuri täiendite ega saadud järjestuse stabiilsust.
- Ahne valik ei taga globaalset optimumi.

### Odav diagnostiline kontroll enne lahendamist

Sammu 30c ja 31a LP-punkte ei salvestatud. Need tuleb uuesti arvutada: baasmudelil 128–256 väikest LP-d laua kohta, mis on kerge ühetuumaline töö.

**Võrreldavad järjestused** 16, 32, 64 ja 128 esimese ankru jaoks:

- juhuslik;
- sammu 09 prioriteet;
- \(C_{ii}\);
- \(s_i\);
- pivoted Cholesky;
- **lisakontroll: kihistatud juhuslik valik.** See on juhuslik järjestus, mis jagab ankrud ühtlaselt lahtrite, ridade, veergude ja plokkide vahel. Juhusliku järjestuse edu võib tulla lihtsalt laua ühtlasest katmisest, mitte statistilisest sõltumatusest. See kontroll eristab neid kahte seletust.

**Mõõdikud:**

- keskmine absoluutne paariskorrelatsioon;
- tugevalt korreleeritud paaride osakaal;
- jaotus lahtrite, ridade, veergude ja plokkide vahel;
- kaetud ja allesjäänud dispersioon;
- järjestuse stabiilsus sõltumatute punktivalimite vahel.

### Integratsioon kahekordistamisega

Kui diagnostika annab põhjust jätkata, lisatakse failile `lp_doubling.py` järjestus `cholesky` ning võimalusel ka `stratified`. Ülejäänu jääb samaks: kasvatamine 32 → 64 → 128 → kõik, sama skautimine, lahendamine ja tõendamine. Teadaolevat lahendit, teiste laudade tõendeid ega treeningandmeid ei kasutata.

**Lähtehüpoteesid**, mille täpsed lävendid fikseeritakse eelregistreeringus:

- **H1.** Cholesky vähendab statistilist liiasust võrreldes \(C_{ii}\)-ga.
- **H2.** Cholesky jõuab vähemalt osal laudadel täpse tõendini väiksema ankruhulgaga kui \(C_{ii}\).
- **H3.** Cholesky kogukulu on väiksem või edukus suurem kui juhuslikul järjestusel sama eelarve juures. See on praktiliselt kõige olulisem hüpotees.

**Mõõdikud:**

- kogu arvutusaeg, sealhulgas kovariatsiooni LP-d;
- LP-kutsete arv;
- lahendi leidmise ja täpse tõendi aeg;
- esimene piisav ankruhulk;
- mudeli suurus;
- tõestatud laudade arv;
- ajapiirini jõudnud tööd;
- mälu tipp.

Kõik tõendid kontrollitakse sõltumatu täpse kontrollijaga.

Kahekordistamise katse peaks vältima sammu 31a disainiviga: täismudeli skautimis-LP-l oli koormuse all liiga väike ajapiir. Samuti tuleks kasutada mõõdikuid, mis koormusest ei sõltu, näiteks mudeli suurust ja LP-kutsete arvu.

### Põhimõte

Eesmärk on väikseim arvutuslik kulu korrektse ja täpselt kontrollitava tulemuseni, mitte väikseim ankruhulk. Cholesky peab konkureerima lihtsa juhusliku järjestusega. Kui juhuslik järjestus on sama edukas ja odavam, on ka see väärtuslik tulemus.

### Täiendus: kõigepealt seletuse kontroll (kasutaja rõhutusel)

Enne Cholesky järjestuse ehitamist tuleb kontrollida, kas liiasus üldse seletab \(C_{ii}\) järjestuse ebaõnnestumist. Konkureerivad seletused annavad eri ennustusi:

| Seletus | Ennustus |
| --- | --- |
| a) korrelatsioon ehk liiasus | \(C_{ii}\) top-128 keskmine paaris-\(\lvert\text{corr}\rvert\) on selgelt suurem kui juhusliku 128 hulga oma |
| b) halb katvus | \(C_{ii}\) ankrud koonduvad vähestesse lahtritesse ja ühikutesse, juhuslikud ei koondu |
| c) vaja on madala dispersiooniga ankruid | vastupidine järjestus (väikseim \(C_{ii}\) enne) töötab vähemalt sama hästi kui juhuslik |
| d) juhus | ka teiste seemnetega juhuslik järjestus ebaõnnestub 128 ankru juures |

**Diagnostika järjekord:**

1. Ilma suurte LP-deta: samade hulkade korrelatsioon ja katvus baasmudeli punktidest. See kontrollib seletusi a ja b.
2. 128 ankru mudel neljas variandis: \(C_{ii}\) kõrge, \(C_{ii}\) madal, mitme seemnega juhuslik ja kihistatud juhuslik. Mõõdetakse skautimispunkti täisarvulisust ja väärkaalu. See kontrollib seletusi c ja d.

Cholesky järjestust ehitatakse ainult siis, kui seletus a leiab kinnitust ning seletused c ja d mitte.

## 2026-11-29 · Tõendite ja katsekoodi audit

**Hüpotees.** Projekti põhitulemused peavad olema kontrollitavad algsetest Sudoku vihjetest ja arhiivi artefaktidest. Kontrollime eraldi, kas tõend on matemaatiliselt kehtiv, kas tõend kuulub valimisse ning kas katsekood toetab jõudluse ja heuristikate kohta tehtud järeldusi.

**Metoodika.** Vaatasime üle baasmudeli, teise astme Sherali–Adamsi võrdusega mudeli, ankrupiirangud, tingimusliku eliminatsiooni, täpse duaali koostamise ja kontrolli ning hilisemate katsete valiku-, mõõtmis- ja jätkamisloogika. Forum1106 valimi puhul võrdlesime 50 laua numbrit valikuseemnega ja iga laua vihjeid arhiivitulemusega. Tõendipakettide eraldiseisev kontrollija ehitas maatriksid vihjetest ja kandidaatide domeenidest üles ning kontrollis duaali ratsionaalarvudega ilma LP-lahendajata. Viiel tingimuslikul laual arvutasime eemaldamiste tõendid uuesti ja kontrollisime iga partii ratsionaalset piiri enne domeenide muutmist. Reprodutseerisime sammu 06 ja kordasime varaseid kontrollskripte. Reastasime sammu 20 kandidaadid ka üksnes lõpetatud voorude kaupa ning arvutasime sammu 28 vektoreelsõela tabamuse kõrvale kasulike kandidaatide katvuse. Kontrollisime kõigi 54 projekti juurkausta Pythoni faili süntaksit.

**Tulemused.**

- Forum1106 valimis tõendasime täpselt **50/50 laua ühesuse**. Viis lauda sulgusid tingimusliku eliminatsiooniga, 15 said esimese läbimise hõreda tõendi, kaheksa järelkatse hõreda tõendi ja 22 täismudeli tõendi. Nr 62 originaaljooksul säilis 24 ankru järjestus, kuid duaalkordajaid ei salvestatud. Fikseeritud mudeli lahendamisel saime 1470 nullist erinevat kordajat. Uus tõend läbis eraldiseisva kontrolli ning kordajad on [auditi aruandes](results/audit/audit_forum_certificates.json). Nelja varasema juurkaustas oleva tõendipaketi kontroll läbis samuti.
- Sammu 06 kordus andis salvestatuga identse JSON-i. Kõik 12 varem lahendamata kontroll-lauda määrati täielikult, lisandus 754 kandidaatide välistust ja fikseerus 430 lahtrit. Varased kontrollid kinnitasid 4 × 4 loenduse 13 579 680 üheselt lahenduva vihjekomplekti kohta, 40 baaskatse lauda ning reeglite kontrolli 810 ühikus. Salvestatud 102 242 skautimisvahepunkti hulgas ei olnud ühtegi duaalsihi väärtust, mis oleks lõppoptimumi ületanud üle 1e−7.
- Sammu 29 `no_strict_dual` võib tekkida duaali kordajate vahemiku ±10 000 tõttu ka siis, kui piiranguta mudelil on range duaal olemas. Väikeses analüütiliselt lahenduvas kontroll-LP-s saime selle kordajapiiriga vaheks 0 ning piiriga ±20 000 vaheks 1. Esialgse JSONL-i kõik kümme tolleaegse `no_strict_dual` märgisega kirjet olid ajapiiriga. See varasem staatuseviga on sammus 29 dokumenteeritud. Kümne ajapiiriga laua kordamine samasse väljundisse jätaks jätkamisloogika tõttu kõik kümme käivitamata. Arhiivis tehti kordus eraldi väljundisse ja täpsed tõendid läbisid auditi.
- Sammu 20 järjestusanalüüsis arvestati kuut pooleli jäänud vooru, mille puhul kogu kandidaatide hulka polnud hinnatud. Lõpetatud voorudega muutus S1 top-20 range tabamus 54/117 → 54/111 ja S2 top-10 tabamus viigipiiri arvestades 27/128 → 26/122. Sammu 20 otsus kaheastmelist filtrit mitte jätkata püsib. Sammu 28 kNN top-80 leidis vähemalt ühe kasuliku kandidaadi 91,8% voorudest ja hõlmas voorude aritmeetilise keskmisena 51,0% kõigist kasulikest kandidaatidest. Suurema `k` kõvera skript jätab korduskontrolli `valid` filtri rakendamata. Selle artefakti kõik lauad olid kehtivad. [Arvutusaruanne](results/audit/audit_experiment_diagnostics.json)

**Interpretatsioon.** Täieliku õiguspärase lahendi teostatavus tõendab lahendi olemasolu. Täpselt lubatav duaal piirab valede kandidaatide kogukaalu nulliga ning tõendab ühesust, sest iga teine Sudokut rahuldav lahend annaks teostatava tõste positiivse väärkaaluga. See järeldus kehtib auditeeritud laudade puhul. Nullilise arvulise jäägi, ajapiiri ja piiratud duaalioptimumi põhjal jääb küsimus lahtiseks. Audit ei mõõtnud jõudlust uuesti ega tõesta 9 × 9 üldist piisavust.

**Otsused.** Salvestasime auditi skriptid ja väljundid. Katsekoodi parandused jäid sellest ülevaatusest välja. Nr 196 jätkukatse faile audit ei muutnud. Tootmistulemuste tõlgendamisel on tõendi olek eraldi lahendaja olekust ja heuristikate tabamusmäärast.

**Lahtised küsimused.** Sõltumatu arhiiv peaks sisaldama täielikke tõendipakette või taastatavaid tõendeid kõigi edukate jooksude kohta. Jätkamisloogika vajab katset, kus ajapiiriga töö käivitatakse sama väljundiga uuesti. Teise astme vastunäite jaoks oleks vaja üheselt lahenduvat lauda koos täpse teostatava murdpunktiga, mille väärkaal on positiivne.

**Reprodutseeritavus.** Auditeeritud lähtekoodi seis `d512840`. Kontrollskriptid ja väljundid on commit’is `7395d80a10d5f6f43459256bceab8d4e9348d9a8`. Python 3.12.14, NumPy 2.5.5, SciPy 1.18.1 ja highspy 1.16.0. Forum1106 valimi seeme `20261128`; muud arvutused kasutavad salvestatud või deterministlikke sisendeid. Valimi koosseisu kontrollisime kohalikust artefaktist. Algse TDoku ZIP-arhiivi kontrollsummat seekord uuesti ei arvutanud. Forum1106 olemasolevad tõendipaketid tuleb paigutada kataloogi `certificates_forum_sample`.

```powershell
$env:PYTHONPATH = '.deps'
$env:OPENBLAS_NUM_THREADS = '1'
python -B audit_forum_certificates.py --output audit_forum_certificates.json
python -B audit_experiment_diagnostics.py --output audit_experiment_diagnostics.json
python -B lp_experiment_quadratic_9x9.py
python -B verify_unique_counts.py
python -B verify_lp_9x9.py
python -B verify_lp_rules_9x9.py
Get-ChildItem -File -Filter '*certificate.json' | ForEach-Object {
    python -I -S -B verify_adaptive_certificate.py $_.FullName
}
```

## 2026-11-29 · 31 · Mudeli kahekordistamine ja ümberkaalumise jätk laual nr 196

Mõlemad katsed eelregistreeriti commit'is `e7bdaa2f09262fd822861e184eeb7dee83412868` ja need **jooksid samal ajal**: 10 kahekordistamise töötajat ja üks ümberkaalumise protsess. Seetõttu on ajad mõlemas katses koormuse tõttu umbes 2–3 korda pikemad. Kasutaja märkis seda ja edaspidi raskeid katseid samal ajal ei käivitata. Allpool võrreldakse aegu ainult sama jooksu sees ning lisaks kasutatakse koormusest sõltumatuid suurusi: ankrute arvu, mudeli suurust ja LP-de arvu.

### 31a · Kahekordistamine odava järjestusega

**Hüpotees.** Kasutaja sõnastas eesmärgi pärast sammu 30 ümber: oluline on arvutuslik kulu, mitte väike ankruhulk. Kontrollisime, kas ühekordne odav järjestus ja mudeli geomeetriline kasvatamine (32 → 64 → 128 → kõik) asendavad tuhandeid trial-LP-sid.

- **Järjestused**, kõik arvutatud ilma ankruteta baasmudelil: juhuslik (`Random(0)`), sammu 09 prioriteet seemne 0 skautimispunktis, dispersioon \(C_{ii}\) ja spektraalne skoor \(s_i\). Viimase kahe jaoks lahendati 128 juhusliku sihiga LP-d.
- **Iga suuruse juures:** üks skautimis-LP. Kui punkt oli täisarvuline, järgnes ühesus-LP. Kui väärkaal oli null, ehitati täpne tõend.
- **Lauad:** lühikese tõendiga nr 219, 274 ja 343; pika tõendiga nr 196 ja 218.
- **H1.** Vähemalt kahel lühikese tõendiga laual jõuab \(C_{ii}\) täpse tõendini kuni 128 ankruga ja kiiremini kui juhuslik järjestus ja prioriteet.
- **H2.** Vähemalt ühel pika tõendiga laual jõuab mõni järjestus täpse tõendini kuni 128 ankruga.

[Kood](experiments/lp_doubling.py) · [Tulemused](results/step31/lp_doubling.json) · [Edenemine](results/step31/lp_doubling_progress.log)

**Kaks disainiviga, mis avastati jooksu ajal ja mida eelregistreeringust ei parandatud:**

1. **Nulli lävi oli liiga range.** Väärkaalu loeti nulliks ainult siis, kui see oli \(\le 10^{-9}\). Crossover'iga sisepunktimeetod annab müra suurusjärgus \(10^{-9}\)–\(10^{-8}\). Sammudes 27 ja 29 oli lävi \(10^{-6}\) ning kõik sellised juhud osutusid täpselt nulliks. Selle vea tõttu jäi 128 ankru juures tõend tegemata neljas jooksus: nr 218 ja 274 juhuslik järjestus (\(1{,}1\cdot10^{-9}\) ja \(3{,}3\cdot10^{-9}\)) ning nr 219 prioriteet (\(3\cdot10^{-9}\)). Need jooksud liikusid edasi täismudelile. Kahes jooksus on väärkaal ka täismudelis sama läve tõttu tõendamata.
2. **Täismudeli skautimis-LP ajapiir 3 600 s oli koormuse all liiga väike.** Kaheksa \(C_{ii}\) ja \(s_i\) jooksu jõudsid täismudeli skautimis-LP-s sellesse ajapiiri. Need on salvestatud vigadena ja jooksu ei katkestanud.

**Tulemused 128 ankru juures.** Need on mõlemast veast sõltumatud: kas punkt on täisarvuline ja kui suur on väärkaal.

| Laud | juhuslik | prioriteet | \(C_{ii}\) | \(s_i\) |
| --- | --- | --- | --- | --- |
| nr 219 | 0, **tõend** | \(3\cdot10^{-9}\) (≈ 0) | murdarvuline | murdarvuline |
| nr 274 | \(3\cdot10^{-9}\) (≈ 0) | 0, **tõend** | murdarvuline | murdarvuline |
| nr 343 | **37,2** | 0, **tõend** | murdarvuline | murdarvuline |
| nr 196 | 0, **tõend** | 0, **tõend** | murdarvuline | murdarvuline |
| nr 218 | \(1\cdot10^{-9}\) (≈ 0) | 0, **tõend** | **44,0** | **39,1** |

32 ja 64 ankru juures ei olnud punkt üheski jooksus täisarvuline.

| Järjestus | Arvuliselt piisav 128 ankruga (lävi \(10^{-6}\)) | Täpne tõend 128 ankruga | Ajad, kui tõend tuli 128 ankru juures |
| --- | ---: | ---: | --- |
| prioriteet | **5 / 5** | 4 | 387–853 s |
| juhuslik | 4 / 5 | 2 | 626–884 s |
| \(C_{ii}\) | 0 / 5 | 0 | – |
| \(s_i\) | 0 / 5 | 0 | – |

- **H1 lükati ümber.** \(C_{ii}\) ei leidnud 128 ankru juures ühelgi laual lahendit, nr 218 välja arvatud, kus väärkaal oli 44.
- **H2 leidis kinnitust.** Laual nr 196 tegid tõendi 128 ankruga juhuslik järjestus (626 s) ja prioriteet (853 s). Laual nr 218 tegi seda prioriteet (692 s).
- Täpne tõend 128 ankruga mudelil (29 000–30 000 rida) tuli alati range vahega meetodist. Otse ratsionaliseerimine ei õnnestunud. Tõendi tegemine võttis 250–720 s ja oli suurem osa kogu ajast.

**Interpretatsioon.**

- Laual nr 196, mida ükski lookahead-variant ei lahendanud, andis kahekordistamine **ilma ühegi trial-LP-ta** täpse tõendi 3 + 1 suure LP ja täpse sammuga, ehk 128 ankruga mudelil 29 416 reaga. Täismudelil on 52 216 rida.
- **Sammu 09 prioriteet töötas kõige paremini.** Sammus 28 oli see eelsõelana recall@20 poolest juhuslikust valikust halvem. Need kaks tulemust ei ole vastuolus. Sammus 28 küsiti, kas vooru parim ankur on esimese 20 seas. Siin küsitakse, kas umbes 55% ankrutest moodustab piisava mudeli. Suure hulga piisavuse ja parima ankru leidmise jaoks on vaja erinevaid omadusi.
- **Juhuslik järjestus ei ole alati piisav.** Laual nr 343 oli 128 juhusliku ankruga väärkaal 37,2.
- **Dispersioonipõhine järjestus oli selgelt halvim.** 128 suurima dispersiooniga ankrut ei andnud ühelgi laual lahendit või tõendit, laual nr 218 jäi väärkaal 44 juurde. Põhjus on teadmata. Kavandatud diagnostika peab eristama korrelatsiooni, kehva katvuse, madala dispersiooniga ankrute vajalikkuse ja juhuse. Vt eelmist kavandatud sissekannet.
- **Ulatus:** viis lauda, üks seeme iga järjestuse kohta, ajad koormuse all.

### 31b · Ümberkaalumise jätk laual nr 196

**Metoodika.** Sammu 30a ümberkaalumist jätkati kasutaja palvel vooru 2 kaaludest, voorud 3–5, koos viimase hulga täpse kontrolliga olenemata selle suurusest. Amendment 2 sammu 30a skriptile, sama commit `e7bdaa2`. [Tulemused](results/step31/lp_group_sparse_dual_196_cont.json) · [Edenemine](results/step31/lp_group_sparse_dual_196_cont_progress.log)

**Tulemused.**

| Voor | 0 | 1 | 2 | 3 | 4 | 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ankruid | 220 | 172 | 135 | 109 | 92 | **83** |

Voorude 3–5 LP-d võtsid koormuse all 1 670 s, 2 019 s ja 1 138 s.

Voor 5 andis 83 ankruga mudeli, mõõtudega 19 156 × 14 890. Selle väärkaal oli \(-7\cdot10^{-11}\) ning täpne tõend tuli range vahega meetodist: \(\lvert T\rvert = 808\), väikseim vahe 4,2. Pakett `forum1106_196_groupsparse83_certificate.json` läbis isoleeritud standardteegi kontrollija ja negatiivsed kontrollid (PASS).

**Interpretatsioon.** **83 ankrust piisab laual nr 196 rangelt.** See on ülempiir, mitte väikseima hulga suurus. Kumer asendaja ja ahne ümberkaalumine ei taga optimumi ning väikseim piisav hulk võib olla tunduvalt väiksem (kasutaja parandus). Vähenemine aeglustus voorude kaupa: 22%, 19%, 16%, 10%. Väikseima hulga suuruse kohta saab midagi öelda alles alampiiri põhjal, näiteks hädavajalike ankrute testist.

### Otsused

- Rasketel laudadel on **prioriteediga kahekordistamine** praegu parim kandidaat praktilise lahendaja jaoks: 5/5 lauda olid 128 ankruga arvuliselt piisavad.
- Enne korduskatset tuleb parandada kaks asja: nulli lävi \(10^{-6}\) ja täismudeli LP ajapiir. Kolm läve tõttu tõendamata juhtu saab täpselt tõendada eraldi, ühekaupa, kui midagi muud ei jookse.
- Schuri täiendi järjestuse eel tuleb teha kavandatud diagnostika: miks \(C_{ii}\) ebaõnnestus?

### Lahtised küsimused

- Mis eristab prioriteedi 128 hulka \(C_{ii}\) 128 hulgast: katvus, korrelatsioon või kindlate kandidaatide osakaal?
- Kas 96 ankruga etapp lisaks 64 ja 128 vahele vähendaks kulu?
- Milline on laua nr 196 väikseima piisava hulga alampiir?

### Reprodutseeritavus

- **Commit'id:** `e7bdaa2f09262fd822861e184eeb7dee83412868` (eelregistreering ja amendment 2), `629f857c617c2b972c7ad558e96e4de24e1fe9c1` (tulemused).
- **Keskkond:** Python 3.12.10 Windowsis, NumPy 2.5.5, SciPy 1.18.1 ja `highspy` 1.16.0 kaustast `.deps` (`PYTHONPATH=.deps`). Masin oli Intel i7-13700K.
- **Seemned:** juhuslik järjestus `Random(0)`, skautimine `Random(0)`, kovariatsioonipunktid Gaussi seemnetega 0–127.

```powershell
$env:PYTHONPATH = ".deps"
python lp_doubling.py --output lp_doubling.json
python lp_group_sparse_dual.py --board 196 --output lp_group_sparse_dual_196_cont.json --continue-from lp_group_sparse_dual_196_round2.npz --first-round 3 --rounds 3 --certify-last
python -I -S verify_adaptive_certificate.py certificates_forum_sample\forum1106_196_groupsparse83_certificate.json
```

## 2026-11-29 · Auditi täiendus · Laua nr 196 83 ankru tõend

**Hüpotees.** Sammu 31b lõpus valminud 83 ankru pakett tõendab sama valimilaua ühesust, mida auditi põhiosas kontrollisime täismudeliga.

**Metoodika.** Võrdlesime paketi vihjeid ja lahendit algse Forum1106 jooksuga ning tõendi korrutisridade ankrusilte sammu 31b viimase vooru ankrusiltidega. Käivitasime täpse standardteegi kontrollija isoleeritud režiimis. Suuri LP-sid ega ümberkaalumist uuesti ei käivitanud.

**Tulemused.** Vihjed ja lahend kattusid ning tõendis kasutatud 83 eri ankrut kattusid viimase vooru hulgaga. Kontrollija kinnitas 301 propagatsiooni- ja ühe tingimusliku eemaldamise ning 19 156 võrrandi ja 14 890 muutujaga mudeli ratsionaalse duaaltõendi.

**Interpretatsioon.** 83 on selle laua piisava ankrute arvu kontrollitud ülempiir. Samas katses mõõdetud ajad ja väikseima võimaliku hulga suurus vajavad eraldi tõendusmaterjali.

**Otsused.** Auditi järeldus hõlmab ka sammu 31b viimast tõendit. Algne pakett ja katsetulemused jäid muutmata.

**Lahtised küsimused.** Väikseima piisava hulga suurus ja 83 ankruni viinud valiku üldistatavus teistele laudadele.

**Reprodutseeritavus.** Katsetulemuste commit `629f857c617c2b972c7ad558e96e4de24e1fe9c1`. Python 3.12.14, ainult standardteek ja olemasolev tõendipakett. Kontrollis juhuslikkust ei kasutatud. Kõrvutuse allikad [Forum1106](results/step16/lp_forum_sweep.jsonl) ja [sammu 31b tulemused](results/step31/lp_group_sparse_dual_196_cont.json).

```powershell
python -I -S -B verify_adaptive_certificate.py certificates_forum_sample\forum1106_196_groupsparse83_certificate.json
```

## 2026-11-29 · Parandused · Codexi koodiülevaate neli leidu

Codex vaatas koodi üle ja leidis neli probleemi. Kontrollisime kõiki nelja koodi ja andmete põhjal ning kõik pidasid paika. Ükski varem avaldatud täpne tõend nende tõttu ei muutu. Parandused on commit'is `2e972b2424df4c009810a344f4b4131226d68725`.

1. **Kastiga piiratud range vahega duaal (sammud 29 ja 31).** Kui duaal on piiratud kastiga \(\lvert y\rvert \le 10^4\), tähendab \(\delta = 0\) ainult seda, et kastis ei leidu rangelt komplementaarset duaali. Ühesuse puudumist see ei tõesta. Sammu 29 eelregistreeringu lause „\(\delta \le 0\) → vastunäite kandidaat“ oli seega loogiliselt vale. Kontrollisime seda laua nr 219 13 ankruga tõendimudelil:
   - kast \(10^2\): LP on lubamatu;
   - kast \(10^4\): \(\delta = 0{,}0025\);
   - kast \(10^6\): \(\delta = 1\).

   Vabade muutujatega LP ei sobinud lahenduseks, sest crossover'ita sisepunktimeetod andis samale mudelile vastuse „lubamatu“. **Parandus:** `strict_slack_dual_robust` suurendab kasti järjest (\(10^4\), \(10^6\), \(10^8\)). Kui ka suurim kast ei anna positiivset \(\delta\)-t, märgitakse tulemus kujul `inconclusive_at_bound`, mitte vastunäitena. Täpse sammu ümardusnimetaja väheneb nüüd automaatselt, et suuremad \(y\) väärtused ei tekitaks int64 ületäitumist. Kõigil 22 sammu 29 laual oli \(\delta \approx 1\), seega nende tulemused ei muutu.
2. **Korduskäivitus sama väljundiga jättis ajapiiriga tööd vahele.** Neli skripti lugesid JSONL-faili iga kirje lõpetatuks, ka vea ja ajapiiri. Sammus 29 kasutasime kordusjooksuks eraldi väljundit, nii et tulemusi see ei mõjutanud. **Parandus:** uus abimoodul `lp_resume.py`. Iga skript määrab ise, millal töö on lõpetatud, lõpetamata töid käivitatakse uuesti ja lõppväljundisse jääb iga võtme viimane kirje. Kontroll sammu 29 esimese jooksu peal: 12 tõestatud lauda jäetakse vahele ja 10 ajapiiriga lauda käivitatakse uuesti.
3. **Sammu 20 analüüs luges sisse 6 katkenud vooru.** Kirjes oli trial-LP-dega voore 195, neist 6 katkesid eelarve tõttu enne ankru valimist. Sama vea parandasime sammu 28 jaoks täiendusega, kuid sammu 20 analüüsi see ei jõudnud. **Parandus:** `scored_rounds` jätab need voorud välja. Uus analüüs on failis [lp_score_stability_corrected.json](results/step20/lp_score_stability_corrected.json); algne fail jääb alles. Näited muutustest:
   - S1 top-20 range tabamus 46,2% → 48,6%;
   - S2 (m = 10) range tabamus 19,5% → 20,5%;
   - Q1 mediaan 0,608 → 0,598.

   Kõik kolm otsustusreeglit H1–H3 jäävad samaks. Laiska ja kaheastmelist hindamist ikka kasutusele ei võeta.
4. **Edukas katse salvestas ainult tõendi staatuse.** Näiteks laua nr 62 tõend (samm 25) tuli ankrujadast uuesti ehitada. Sammu 31a `lp_doubling.py` kontrollis tõendeid, aga ei salvestanud neid. Seetõttu on sammu 31a 128 ankru tõendid lauadele nr 196, 218, 274 ja 343 küll kontrollitud (`verify_and_select`), kuid neid ei saa praegu uuesti kontrollida ilma LP-d uuesti lahendamata. **Parandus:** edukas etapp salvestab nüüd duaali ja ankrud ning koostab paketi, mille standardteegi kontroller kohe läbi vaatab. Kontroll: töö laud nr 343 prioriteediga, mis käivitati üksi, salvestas tõendi `forum1106_343_doubling_priority_128_certificate.json` (29 416 × 22 530) ja isoleeritud kontrollija kinnitas selle. **Kõrvaltähelepanek:** see töö võttis üksi joostes 140 s, sammu 31a koormuse all 387 s. See kinnitab, et koormus aeglustab umbes 2,8 korda.

Lisaks märkisime juba sammus 31, et nulli lävi \(10^{-9}\) oli failis `lp_doubling.py` liiga range. Seda ei ole veel parandatud. Lävi tuleb enne järgmist kahekordistamise katset muuta \(10^{-6}\)-ks.

## 2026-11-30 · 32 · Miks dispersioonijärjestus kahekordistamisel ebaõnnestus

**Hüpotees.** Sammus 31a ei andnud \(C_{ii}\) ja \(s_i\) järjestuse esimesed 128 ankrut piisavat mudelit ühelgi viiest lauast, kuigi prioriteet (5/5) ja juhuslik järjestus (4/5) andsid. Enne Schuri täiendi järjestuse ehitamist kontrollisime kasutaja soovil, kas liiasus üldse seletab seda tulemust. Eelregistreering on commit'is `d8449ed`. Enne seda muudeti kahekordistamise nulli lävi \(10^{-6}\)-ks (commit `f457d19`).

| Seletus | Eelregistreeritud kriteerium |
| --- | --- |
| a) korrelatsioon | \(C_{ii}\) hulga keskmine \(\lvert\text{corr}\rvert\) ületab juhusliku seemne 0 hulga oma vähemalt 0,05 võrra vähemalt 4 laual 5-st |
| b) katvus | \(C_{ii}\) hulk katab juhuslikust vähem lahtreid vähemalt 4 laual 5-st |
| c) vaja on madala dispersiooniga ankruid | vastupidine järjestus (väikseim \(C_{ii}\) enne) on piisav vähemalt 3 laual 5-st |
| d) juhus | juhuslik järjestus on piisav vähem kui 70% 25 paarist (laud, seeme) |

**Metoodika.** Lauad olid samad mis sammus 31a: nr 219, 274, 343, 196 ja 218. Baasmudelil arvutati 128 Gaussi sihiga LP-punkti. Järjestused:

- \(C_{ii}\) kõrge ja madal;
- prioriteet;
- juhuslik, seemned 0–4;
- kihistatud juhuslik, seemned 0–2: lahtreid läbitakse juhuslikus tsüklis.

1. osas arvutati iga järjestuse esimese 128 ankru statistika. 2. osas lahendati 128 ankru mudeli skautimis-LP ja, kui punkt oli täisarvuline, ka ühesus-LP. **Piisav** tähendab täisarvulist punkti ja väärkaalu kuni \(10^{-6}\). 2. osa jooksis üksi, 10 töötajaga, kokku 55 tööd ja vigu ei olnud. [Kood](experiments/lp_ordering_diagnostic.py) · [1. osa](results/step32/lp_ordering_diagnostic_stats.json) · [2. osa](results/step32/lp_ordering_diagnostic_solve.json)

**Tulemused, 1. osa** (vahemikud üle viie laua):

| Hulk (128 ankrut) | Keskmine \(\lvert\text{corr}\rvert\) | Lahtreid | Ühikuid |
| --- | --- | --- | --- |
| \(C_{ii}\) kõrge | 0,132–0,147 | 56–57 | 165–173 |
| prioriteet | 0,124–0,140 | 45–56 | 147–167 |
| juhuslik | 0,108–0,127 | 53–60 | 157–173 |
| kihistatud | 0,111–0,132 | 58–60 | 159–173 |
| \(C_{ii}\) madal | 0,094–0,113 | 52–55 | 134–164 |

**Tulemused, 2. osa:**

| Järjestus | Piisav |
| --- | ---: |
| \(C_{ii}\) madal | **5 / 5** |
| prioriteet | 5 / 5 |
| juhuslik | 23 / 25 |
| kihistatud juhuslik | 13 / 15 |
| \(C_{ii}\) kõrge | **0 / 5** |

Ebaõnnestumised väljaspool \(C_{ii}\) kõrget järjestust:

- nr 219, juhuslik seeme 3: punkt jäi murdarvuliseks;
- nr 343, juhuslik seeme 0: väärkaal 37,2;
- nr 343, kihistatud seeme 0: väärkaal 42,2;
- nr 343, kihistatud seeme 2: väärkaal 42,6.

**Hüpoteeside hinnang:**

- **H_a lükati ümber.** \(C_{ii}\) hulk on küll igal laual juhuslikust veidi korreleeritum, kuid vahe on ainult 0,016–0,030.
- **H_b lükati ümber.** \(C_{ii}\) hulk katab juhuslikust vähem lahtreid ainult kahel laual viiest.
- **H_c leidis kinnitust.** Vastupidine järjestus oli piisav kõigil viiel laual.
- **H_d lükati ümber.** Juhuslik järjestus oli piisav 23 juhul 25-st (92%), nii et sammu 31a tulemus polnud juhus.

**Korrelatsioon ja piisavus**, kirjeldav analüüs kõigil 55 hulgal: kui \(C_{ii}\) kõrge järjestus välja jätta, on ebaõnnestunud hulkade keskmine \(\lvert\text{corr}\rvert\) 0,115 ja piisavate oma 0,117. **Korrelatsioon ei ennusta piisavust.**

**Eelregistreerimata uuriv lisa.** Kontrollisime, mitu laua 40 väikseima dispersiooniga kandidaadist on igas hulgas. [Kood](experiments/lp_ordering_lowvar_check.py) · [Tulemused](results/step32/lp_ordering_lowvar_check.json)

- \(C_{ii}\) kõrge: **0** 40-st igal laual;
- \(C_{ii}\) madal: 40;
- prioriteet: ainult **8–13**, kuid see oli piisav 5/5;
- juhuslik ja kihistatud: piisavatel hulkadel 15–27, ebaõnnestunutel 18–19.

**Interpretatsioon.**

- \(C_{ii}\) järjestus ei ebaõnnestunud liiasuse ega kehva katvuse tõttu. Tema 128 ankrut jätavad **täielikult välja** baasrelaksatsiooni madala dispersiooniga kandidaadid, ehk need, mille kaal juhuslikes LP-punktides peaaegu ei muutu. Kui need ankrud puuduvad täielikult, mudel ei piisa. Kui neid on vähemalt mõni (prioriteedis 8–13), mudel piisab. Nende arv ei ennusta aga juhuslike hulkade puhul piisavust: ebaõnnestumised jäävad edukate vahemikku. Ainult madala dispersiooniga ankrute puudumine ei seleta seega kõike.
- Võimalik mehhanism, mida pole kontrollitud: madala dispersiooniga kandidaatide korrutisread seovad stabiilsed suurused ebakindlatega ja kannavad seetõttu tõendis suurt osa infost. Seda saab kontrollida sammude 29–31 tõendite duaalikaalude jaotusega \(C_{ii}\) järgi.
- **Schuri täiendi motivatsioon kadus.** Mitmekesisus ehk väike korrelatsioon ei ennusta piisavust, ja Schuri täiend valiks järjekindlalt suure jääkdispersiooniga kandidaate, ehk sama tüüpi hulga, mis \(C_{ii}\) kõrge järjestusega ebaõnnestus.
- **Ulatus:** viis lauda, üks punktivalim, üks skautimisseeme. Laud nr 343 on ainuke laud, kus juhuslikud hulgad ebaõnnestusid sageli.

### Otsused

- Schuri täiendi (Cholesky) järjestust **ei ehitata**. Kriteerium, mis sai paika pandud enne diagnostikat, ei täitunud.
- Praktiliseks kahekordistamiseks sobivad prioriteet ja \(C_{ii}\) madal järjestus. Kumbki oli siin 5/5.

### Lahtised küsimused

- Kas sammude 29–31 täpsetes tõendites on madala dispersiooniga ankrute ridade duaalikaal ebaproportsionaalselt suur?
- Miks ebaõnnestusid laual nr 343 kolm juhuslikku või kihistatud hulka? Mis puudub neist võrreldes edukate hulkadega?
- Kas \(C_{ii}\) madal järjestus jõuab piisava mudelini juba 64 või 96 ankruga, ehk kas see on prioriteedist odavam?

### Reprodutseeritavus

- **Commit'id:** `f457d19` (lävi \(10^{-6}\)), `d8449ed` (eelregistreering), `61f238c25c3fb6f8754cf4ccc61a0f34b40cc7dc` (tulemused ja uuriv lisa).
- **Keskkond:** Python 3.12.10 Windowsis, NumPy 2.5.5, SciPy 1.18.1 ja `highspy` 1.16.0 kaustast `.deps` (`PYTHONPATH=.deps`). 2. osa jooksis üksi.
- **Seemned:** Gaussi punktide seemned 0–127, juhuslik järjestus 0–4, kihistatud järjestus 0–2, skautimine `Random(0)`.

```powershell
$env:PYTHONPATH = ".deps"
python lp_ordering_diagnostic.py stats
python lp_ordering_diagnostic.py solve
python lp_ordering_lowvar_check.py
```

## 2026-11-30 · 33 · Madala dispersiooniga ankrud: keskmine, duaalid, tugevuskõverad ja uued lauad

**Commit'ide märkus.** Katse tehti öösel ja kasutaja palvel ilma commit'ideta, sest commit vajab nõusolekut ja oleks töö peatanud. Eelregistreeringu tõestuseks on failis `preregistration_hashes.txt` skriptide SHA-256 räsid koos ajatemplitega. Need salvestati enne iga etapi käivitamist. Commit'id ja nende räsid lisatakse hommikul.

**Hüpotees.** Sammus 32 oli väikseima \(C_{ii}\)-ga järjestus 128 ankru juures piisav 5/5 laual ja suurimaga 0/5. Kasutaja küsimus: kas loeb väike dispersioon või keskmine LP kaal? Väikese dispersiooniga kandidaat võib olla peaaegu alati 0, stabiilselt murdarvuline või peaaegu alati 1. Need on tõendi seisukohalt erinevad olukorrad. Kasutaja pakkus, et kõige huvitavam on stabiilselt murdarvuline juhtum.

Eelregistreering (räsi `51dc7e04…`, 00:10:44):

- **H1.** Diagnostiline väärkaal on `var_low` puhul väiksem kui `var_high` puhul igal suurusel vähemalt 4 laual 5-st.
- **H2.** `lowvar_mid` väärkaal 64 ankru juures on väiksem või võrdne nii `lowvar_zero` kui ka `lowvar_one` omaga vähemalt 3 laual 5-st.
- **H3.** Täismudeli tõendites on ankru duaalmassi ja \(C_{ii}\) Spearmani korrelatsioon negatiivne vähemalt 15 laual 22-st.
- **H4.** `var_low` on 128 ankruga piisav vähemalt 8 laual 9 uuest ja `var_high` kuni 3 laual.

**Amendment 1** (räsi `f03cc949…`, 00:21:20) tehti pärast tugevuskõvera etappi ja enne üldistuse etappi. Üldistuse etappi lisati `lowvar_mid` suurustel 96 ja 128 ning `var_low` suurusel 96.

- **H5.** `lowvar_mid` on 96 ankruga piisav vähemalt 7 uuel laual 9-st.
- **H6.** `lowvar_mid` on 96 ankruga piisav vähemalt sama paljudel laudadel kui `var_low`.

**Metoodika.** Baasmudeli 128 Gaussi sihiga LP-punkti on samad mis sammus 32. Neist arvutati keskmine \(\mu_i\) ja dispersioon \(C_{ii}\). Rühmad: „null“ (\(\mu < 0{,}1\)), „üks“ (\(\mu > 0{,}9\)) ja „kesk“ (vahepealne).

Järjestused:

- `var_low` ja `var_high`;
- prioriteet;
- juhuslik, seemned 0–2;
- `lowvar_zero`, `lowvar_mid` ja `lowvar_one`: kõigepealt valitud \(\mu\)-rühm kasvava \(C_{ii}\) järgi, seejärel ülejäänud kasvava \(C_{ii}\) järgi.

Iga mudeli juures lahendati pime skautimis-LP seemnega 0. Tugevuse diagnostikaks arvutati ka suurim väärkaal teadaoleva lahendi suhtes. Seda ei kasutatud kunagi valikuks. **Piisav** tähendab täisarvulist skautimispunkti ja väärkaalu kuni \(10^{-6}\). Rasked etapid jooksid üksteise järel, kumbki üksi 10 töötajaga. [Kood](experiments/lp_lowvar_study.py)

### Tulemused

**Keskmine ja dispersioon** ([lp_lowvar_meanvar.json](results/step33/lp_lowvar_meanvar.json)):

- Baasmudelis ei ole ühtegi kandidaati, mille \(\mu > 0{,}9\). Rühm „üks“ on tühi, seega `lowvar_one` = `var_low`.
- 40 väikseima dispersiooniga kandidaati olid laudadel nr 219, 274 ja 343 kõik rühmas „null“. Laudadel nr 196 ja 218 oli neid rühmas „null“ 34 ja 25.
- \(C_{ii}\) ja \(\mu(1-\mu)\) Spearmani korrelatsioon oli 0,75–0,88.
- Madal dispersioon tähendab baasrelaksatsioonis seega peamiselt „peaaegu alati 0“.

**Duaalikaalud** ([lp_lowvar_duals.json](results/step33/lp_lowvar_duals.json)):

- **H3 leidis kinnitust kõigil 22 laual.** Ankru duaalmassi \(\sum\lvert y_r\rvert\) ja \(C_{ii}\) Spearmani korrelatsioon oli −0,41 … −0,67. Korrelatsioon \(\mu\)-ga oli nõrgem: −0,21 … −0,46. Täismudeli tõend kasutab seega rohkem väikese dispersiooniga ankruid.
- **Rühmahõre duaal laual nr 196:** \(t_a\) ja \(C_{ii}\) Spearmani korrelatsioon oli voorudes 0–5 −0,39 … −0,50. Valitud ankrute keskmine dispersioonipersentiil langes ümberkaalumise käigus 0,49-lt 0,36-le.
- **Lookahead'i hõredad tõendid** (9 tükki) seda nihet ei näita: kasutatud ankrute keskmine persentiil oli 0,40–0,59. Lookahead valib ankruid teistsuguse kriteeriumi järgi.

**Tugevuskõverad, 5 lauda.** 180 tööd, vigu ei olnud. [Tulemused](results/step33/lp_lowvar_curve.json)

Esimene piisav suurus:

| Järjestus | nr 219 | nr 274 | nr 343 | nr 196 | nr 218 |
| --- | ---: | ---: | ---: | ---: | ---: |
| **`lowvar_mid`** | **64** | 96 | **96** | 96 | 96 |
| `var_low` (= `lowvar_one`) | 96 | 96 | 128 | 96 | 96 |
| `lowvar_zero` | 96 | 96 | 128 | 96 | 96 |
| prioriteet | 128 | 128 | 128 | 128 | 96 |
| juhuslik 0 / 1 / 2 | 128 / 128 / 128 | 96 / 96 / 128 | – / 128 / 128 | 128 / 128 / 128 | 128 / 128 / 128 |
| `var_high` | – | – | – | – | – |

- 32 ja 64 ankru juures oli diagnostiline väärkaal kõigil järjestustel peaaegu sama, umbes 48–57. Piisavus tekib järsu hüppena 64 ja 128 ankru vahel.
- `var_high` jäi 128 ankru juures ka diagnostiliselt kaugele: 41–49.
- **H1 lükati ümber.** 32 ja 64 ankru juures ei olnud `var_low` järjekindlalt parem. Näiteks laual nr 219 oli 64 juures `var_low` 53,7 ja `var_high` 52,8. Eelis tekib alles 96 ankru juures.
- **H2 leidis kinnitust 5/5 laual.** 64 ankru juures oli `lowvar_mid` väärkaal 0,0 / 48,6 / 44,7 / 44,7 / 45,3, `lowvar_zero` ja `lowvar_one` oma 53,7 / 54,9–55,0 / 51,0–51,6 / 47,8 / 47,8.

**Üldistus, 9 uut lauda.** 63 tööd, vigu ei olnud. [Tulemused](results/step33/lp_lowvar_generalize.json)

| Järjestus ja suurus | Piisav |
| --- | ---: |
| `var_low` 96 | **9 / 9** |
| `var_low` 128 | 9 / 9 |
| `lowvar_mid` 96 | 8 / 9 (nr 101 ei olnud) |
| `lowvar_mid` 128 | 9 / 9 |
| juhuslik 0, 128 | 9 / 9 |
| prioriteet 128 | 8 / 9 (nr 101 ei olnud) |
| `var_high` 128 | 3 / 9 |

- **H4 leidis kinnitust**: 9/9 ja 3/9.
- **H5 leidis kinnitust**: 8/9.
- **H6 lükati ümber**: uutel laudadel oli `var_low` 96 ankru juures 9/9, `lowvar_mid` 8/9.

### Interpretatsioon

- **Väikese dispersiooniga ankrud annavad tugevama relaksatsiooni kui suure dispersiooniga ankrud.** See kehtib kõigil 14 laual ja seda kinnitavad kolm sõltumatut vaatlust:
  1. piisavus 96–128 ankru juures;
  2. täismudeli tõendite duaalikaalud (22/22 lauda);
  3. rühmahõreda duaali nihe väikese dispersiooni poole.
- **Keskmise küsimus.** Baasrelaksatsioonis puuduvad „peaaegu kindlalt valitud“ kandidaadid. Väike dispersioon tähendab seal enamasti „peaaegu välistatud“. Kasutaja hüpotees stabiilselt murdarvulistest kandidaatidest pidas osaliselt paika:
  - viiel kõverate laual oli `lowvar_mid` kõige kiirem järjestus, ühel laual juba 64 ankruga;
  - uutel laudadel oli `var_low` sama hea või veidi parem.

  Mõlemad kriteeriumid on tugevad. Kumb on parem, see sõltub laudadest, ja nende vahe on väike.
- **Praktiline järeldus.** Odav \(C_{ii}\) baasmudelist (128 väikest LP-d, alla sekundi) koos 96 ankruga mudeliga oli piisav 9/9 uuel ja 4/5 vanal laual. Ilma ühegi trial-LP-ta oli see parem nii juhuslikust järjestusest kui ka prioriteedist.
- **Ulatus.** Kokku 14 lauda samast 50-liikmelisest foorumivalimist, üks punktivalim ja üks skautimisseeme. Täpseid tõendeid selles sammus ei tehtud, piisavus on arvuline: väärkaal kuni \(10^{-6}\). Sammudes 29–32 andsid sellised juhud alati täpse tõendi, kuid siin seda ei kontrollitud.

### Otsused

- Kahekordistamise vaikejärjestuseks sobib `var_low` või `lowvar_mid` ning esimene katse tehakse 96 ankruga. Seda tuleb kontrollida koos täpsete tõenditega ja kogu ajaga, mitte ainult arvulise piisavusega.
- Schuri täiendit ei ehitata (samm 32). See tulemus kinnitab otsust veel kord: tõend vajab väikese dispersiooniga ankruid.

### Lahtised küsimused

- Miks väikese dispersiooniga ankrud aitavad? Võimalik mehhanism: peaaegu välistatud kandidaadi \(a\) korrutisread \(x_a \cdot (\ldots)\) annavad tugevaid ülempiire paarimuutujatele, ja täismudeli duaal kasutab neid. Seda pole kontrollitud.
- Kas 96 ankrut on piir, või piisab paljudel laudadel 80-st? Laual nr 196 oli rühmahõredal duaalil hulk 83 ankrut ja selle keskmine dispersioonipersentiil 0,36.
- Kas tulemus kehtib ka teistes kogudes, näiteks Norvigi `hardest`, `top95` ja Tdoku?

### Reprodutseeritavus

- **Commit'id:** `cfe1c2e4144a49bebc823f0fdca2fceaba684b08` (skript, räsid ja tulemused; commit tehti hommikul kasutaja loal). Eelregistreeringu räsid on failis `preregistration_hashes.txt`. Lõplik skript vastab amendment 1 räsile `f03cc949…`.
- **Keskkond:** Python 3.12.10 Windowsis, NumPy 2.5.5, SciPy 1.18.1 ja `highspy` 1.16.0 kaustast `.deps` (`PYTHONPATH=.deps`). Masin oli Intel i7-13700K. Rasked etapid jooksid üksi.
- **Kestus:** tugevuskõverad umbes 10 minutit seinakella järgi (summaarne tööaeg 5 593 s), üldistus umbes 25 minutit (6 089 s).
- **Seemned:** Gaussi punktid 0–127, juhuslik järjestus 0–2, skautimine `Random(0)`.

```powershell
$env:PYTHONPATH = ".deps"
python lp_lowvar_study.py meanvar
python lp_lowvar_study.py duals
python lp_lowvar_study.py curve
python lp_lowvar_study.py generalize
```

## 2026-11-30 · 34 · Väikese dispersiooniga kahekordistamise ahel koos täpsete tõenditega

**Commit'ide märkus.** Katse tehti öösel ja kasutaja palvel ilma commit'ideta. Eelregistreeringu räsid on failis `preregistration_hashes.txt`:

- põhiregistreering kell 01:15:50 (`lp_lowvar_pipeline.py` räsi `970fbf43…`);
- amendment 1 kell 01:34:34 (räsi `09aa685f…`).

Mõlemad salvestati enne vastava etapi käivitamist. Enne põhiregistreeringut tehti üks proovijooks: laud nr 219 `var_low` järjestusega ja `top95` nr 1.

**Hüpotees.** Sammus 33 oli piisavus ainult arvuline. Siin kontrollisime kogu ahelat koos täpsete tõenditega. [Kood](experiments/lp_lowvar_pipeline.py)

1. Baasmudeli 128 Gaussi sihiga LP-punktist arvutatakse \(C_{ii}\) ja \(\mu\).
2. Järjestus: `var_low` (väikseim dispersioon enne) või `lowvar_mid` (stabiilselt murdarvulised enne).
3. Mudel kasvab 64 → 96 → 128 → kõik ankrud. Igal suurusel lahendatakse pime skautimis-LP. Kui punkt on täisarvuline, järgneb ühesus-LP leitud lahendiga.
4. Kui väärkaal on kuni \(10^{-6}\), järgneb täpne duaal: kõigepealt ratsionaliseerimine, muidu range vahega duaal kasvava kastiga. Seejärel tulevad `verify_and_select`, pakett ja standardteegi kontrollija.

Kogu aja hulka kuuluvad ka 128 punkti LP-d. Tööd jooksid 5 töötajaga ja muud samal ajal ei jooksnud.

Eelregistreeritud hüpoteesid:

- **H1.** `var_low` annab kõigil 30 sammu 16 eelarvelaual täpse tõendi, mille kontrollija vastu võtab.
- **H2.** `var_low` tõestab vähemalt 25 lauda 30-st kuni 96 ankruga.
- **H3.** Norvigi `hardest` (11) ja `top95` (95) kogus saab iga lahendamata jäänud laud pärast propagatsiooni ja tingimustamist täpse tõendi.
- **H4.** Neist vähemalt 80% tõestatakse kuni 96 ankruga.

**Amendment 1**, kirjutatud pärast Norvigi etappi. Norvigi kogudes jäi pärast eeltöötlust lahendamata ainult 2 lauda 106-st, seega oli see etapp nõrk test. Lisandus kaks raskemat kogu sammu 16 Tdoku failist `data.zip`, mille SHA-256 kattus sammu 16 eelregistreeringuga:

- `forum_hardest_1905_11+` (liikme SHA-256 `56236eaf…`);
- `magictour_top1465` (`ca0369f5…`).

Kummastki valiti 30 lauda, `Random(34).sample`. Hüpoteesid:

- **H5.** Iga lahendamata jäänud laud saab täpse tõendi.
- **H6.** Neist vähemalt 80% tõestatakse kuni 96 ankruga.

### Tulemused

**30 eelarvelauda.** 60 tööd, vigu ei olnud, kestus 01:16–01:33. [Tulemused](results/step34/lp_lowvar_pipeline_budget.json) · [Edenemine](results/step34/lp_lowvar_pipeline_budget_progress.log)

| Järjestus | Täpne tõend | 64 | 96 | 128 | Kogu aeg laua kohta | Tõendimudel |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| `var_low` | **30 / 30** | 0 | 28 | 2 (nr 257, 343) | mediaan 74 s, 55–175 s | 20 568–29 932 rida |
| `lowvar_mid` | **30 / 30** | **8** | 20 | 2 (nr 101, 371) | mediaan 74 s, 26–197 s | 14 564–29 932 rida |

Lauad, mille `lowvar_mid` tõestas 64 ankruga: nr 33, 219, 221, 239, 284, 311, 318 ja 360. Kõik tõendid tulid range vahega meetodist, sest otse ratsionaliseerimine ei õnnestunud. Tõendi samm võttis mediaanina 32–35 s. LP-kutseid oli tüüpiliselt 132: 128 punkti, 2 skautimist ja 2 ühesus-LP-d. 22 pika tõendiga laual võttis `var_low` 55–173 s.

- **H1 leidis kinnitust**: 30/30.
- **H2 leidis kinnitust**: 28/30 kuni 96 ankruga.

**Norvigi kogud.** 106 lauda, vigu ei olnud, kestus umbes 2 minutit. [Tulemused](results/step34/lp_lowvar_pipeline_collections.json)

- `top95`: 29 lahendas propagatsioon ja 66 tingimustamine;
- `hardest`: 3 propagatsioon, 6 tingimustamine ja 2 ahel. Need kaks olid sammu 14 juba tuntud lauad nr 2 ja 6. Mõlemad tõestati 64 ankruga, umbes 22 s.
- **H3 ja H4 leidsid formaalselt kinnitust**, kuid valim on ainult 2 lauda.

**Tdoku kogud.** 60 lauda, vigu ei olnud, kestus umbes 4 minutit. [Tulemused](results/step34/lp_lowvar_pipeline_tdoku.json)

- `forum_hardest_1905_11+`: 7 lahendas tingimustamine, **23 tõestas ahel**, neist 7 64 ankruga ja 16 96 ankruga. Mediaan 56 s, maksimum 72 s. Tõendimudelid olid 14 304–22 508 rida.
- `magictour_top1465`: 13 lahendas propagatsioon ja 17 tingimustamine.
- **H5 leidis kinnitust** (23/23) ja **H6 leidis kinnitust** (100% kuni 96 ankruga).

**Sõltumatud kontrollid.** Kõik 85 uut paketti läbisid isoleeritud standardteegi kontrollija (`python -I -S`): 60 eelarvelaualt, 2 Norvigi ja 23 Tdoku laualt. Kolmel paketil, ühel igast kogust, tehti ka sammu 15 negatiivsed kontrollid. Kõik olid PASS ja muudetud koopiad lükati tagasi 21 korral. [Kontrollija logi](results/step34/lp_lowvar_pipeline_standalone.log) · [Negatiivsed kontrollid](results/step34/lp_lowvar_pipeline_tamper.log)

### Interpretatsioon

- **Ahel tõestas kõik 55 lauda, mis jäid pärast eeltöötlust lahendamata**: 30 eelarvelauda, 2 Norvigi lauda ja 23 Tdoku `forum_hardest_1905_11+` lauda. Igal laual tuli täpne tõend, mille kontrollija vastu võttis. Kõik tõestati kuni 128 ankruga ja 53 neist kuni 96 ankruga. Trial-LP-sid ei kasutatud, ja tüüpiline laud nõudis 132 LP-d, enamik neist väikesed punkti-LP-d.
- **Võrdlus varasemate meetoditega.** Lookahead ei lahendanud samm 16 30 eelarvelauda 1 200 s jooksul. Täismudeli tõend võttis neil 35–64 minutit (samm 29, 11 või 3 töötaja koormuse all). Uus ahel võttis 55–175 s 5 töötaja koormuse all. Täpselt võrreldavad need ajad ei ole, sest koormus oli erinev. Suurusjärgu vahe on siiski selge.
- **`lowvar_mid` ja `var_low` on peaaegu võrdsed.** `lowvar_mid` jõuab sagedamini tõendini juba 64 ankru juures (8 lauda 30-st). Kogu aeg on mõlemal sama, mediaan 74 s.
- **Ulatus.** Uued raskemad lauad on ainult ühest Tdoku kogust (23 lauda). Ülejäänud kogude lauad lahenesid eeltöötlusega. Seega ei tõesta tulemus, et SA-2 otsustab iga 9 × 9 Sudoku, kuid ühtki vastunäidet pole jätkuvalt leitud.

### Otsused

- Praktilise lahendaja ahelaks valime `var_low` või `lowvar_mid` järjestusega kahekordistamise, mis algab 64 ankrust, koos range vahega täpse tõendiga. See on hea alus käsurea prototüübile (kasutaja GitHub-i idee).
- Lookahead ja trial-LP-d ei ole praktilise lahendaja jaoks enam vajalikud. Uurimusena on need endiselt väärtuslikud.

### Lahtised küsimused

- Kas üks või kaks vahepealset suurust (näiteks 80) vähendaksid aega veelgi?
- Kas ahel tõestab ka laiema valimi raskeimast kogust, näiteks 200–500 lauda kogust `forum_hardest_1905_11+`?
- Miks aitavad väikese dispersiooniga ankrud? Vt samm 33.

### Reprodutseeritavus

- **Commit'id:** `40d8976db64c1481ceddbc47d03d0640891cb649` (kood, tulemused, logid ja eelregistreeringu räsid). Eelregistreeringu räsid on failis `preregistration_hashes.txt`.
- **Keskkond:** Python 3.12.10 Windowsis, NumPy 2.5.5, SciPy 1.18.1 ja `highspy` 1.16.0 kaustast `.deps` (`PYTHONPATH=.deps`). Masin oli Intel i7-13700K, 5 töötajat. Tdoku andmed olid sammu 16 failis `data.zip`, mis asub Gitist väljas ajutises kaustas.
- **Seemned:** Gaussi punktid 0–127, skautimine `Random(0)`, Tdoku valim `Random(34)`.

```powershell
$env:PYTHONPATH = ".deps"
python lp_lowvar_pipeline.py budget
python lp_lowvar_pipeline.py collections
python lp_lowvar_pipeline.py tdoku --zip <path to data.zip>
```

## 2026-11-30 · 35 · Miks väikese dispersiooniga ankrud aitavad: rollid olemasolevates tõendites

**Hüpotees.** Sammud 32–33 näitasid, et väikese dispersiooniga ankrud kannavad tõendis suurt duaalmassi, aga mitte miks. Kontrollisime kahte konkureerivat mehhanismi. Uusi LP-sid ei lahendatud: kasutasime ainult olemasolevaid täpseid tõendeid. Eelregistreering on commit'is `9ade4e2` ([kood](experiments/lp_mechanism.py)).

Ankru rida \((a, g)\) on \(-x_a + \sum_{i \in g} x_{ai} = 0\). Tõendis \(c\cdot x - y^\top(Ax-b) \ge 0\) on real kaks võimalikku rolli:

- **\(y > 0\), mehhanism M2 (enesevälistus):** \(x_a\) avaldatakse oma paaride kaudu, ja \(a\) välistatakse paaride välistamisega. See vastab tingimustamisele \(a\) peal.
- **\(y < 0\), mehhanism M1 (sammude 32–33 hüpotees):** kasutatakse ülempiiri \(\sum_i x_{ai} \le x_a\). Peaaegu välistatud \(a\) korral piirab see paarimuutujaid tugevalt.

Iga ankru kohta arvutati positiivne mass \(P_a\), negatiivne mass \(N_a\), kogumass \(m_a = P_a + N_a\) ja negatiivne osa \(n_a = N_a/m_a\). M2 teiseks testiks kasutati LP-vaba propagatsioonisondi: seati \(x_a = 1\), rakendati nakked ja peidetud singlid ning loendati eemaldatud kandidaadid (\(\text{reach}_a\)).

Eelregistreeritud hüpoteesid 22 täismudeli tõendil (samm 29), ainult valede kandidaatide ankrutel:

- **H1.** \(\rho(m_a, C_{ii}) < 0\) vähemalt 15 laual 22-st. Kontrollib, et seos pole lihtsalt „vale vs õige kandidaat“.
- **H2.** Sama osakorrelatsioonina, kus lahtri domeeni suurus on arvesse võetud.
- **H3.** Kahepoolne: kui \(\rho(n_a, C_{ii}) < 0\) vähemalt 15/22 laual, toetab see M1-te; kui \(> 0\), toetab M2-te.
- **H4.** \(\text{reach}_a\) ennustab massi paremini kui \(C_{ii}\) vähemalt 15/22 laual. See oleks odavam järjestuse alus.

Replikatsioon oli kirjeldav: laua nr 196 83 ankruga rühmahõre tõend (samm 31b) ja eelarvelaudade 60 ahela tõendit (samm 34). Ette fikseeritud hoiatus: duaal ei ole unikaalne, seega teeme järeldusi ainult siis, kui eri tõenditüübid on kooskõlas.

### Tulemused

[Tulemused](results/step35/lp_mechanism.json). Arvutus võttis umbes minuti, üks protsess.

| Mõõdik, 22 täismudeli tõendit, valed ankrud | Vahemik (mediaan) | Laudu suunas |
| --- | --- | ---: |
| \(\rho(m_a, C_{ii})\) | −0,63 … −0,38 (−0,53) | **22 / 22** negatiivne |
| osakorrelatsioon domeeni suuruse arvestamisega | −0,64 … −0,41 (−0,54) | **22 / 22** negatiivne |
| \(\rho(n_a, C_{ii})\) | −0,83 … −0,61 (−0,74) | **22 / 22** negatiivne |
| \(\rho(m_a, \text{reach}_a)\) | 0,04 … 0,25 (0,16) | 0 / 22 parem kui \(C_{ii}\) |

- **H1, H2 ja H3 (M1) leidsid kinnitust kõigil 22 laual. H4 lükati ümber.**
- Kogu ankrumassist on negatiivne osa igal laual 0,50. See on struktuurne: iga positiivne rida koormab paarimuutujaid ja need tuleb katta partneri negatiivse reaga. Seega ei muutu märkide kogusumma, vaid see, **kes kumba rolli täidab**. Väikese dispersiooniga ankrud on valdavalt piirajad (\(y<0\)), suure dispersiooniga ankrud valdavalt avaldajad (\(y>0\)).
- Baasridade osa duaalmassist oli 0,5%.
- Valede ankrute massi mediaan oli veidi suurem kui õigetel (umbes 0,62 vs 0,56 miljonit; absoluutväärtused tulenevad kastist ja pole tähenduslikud).
- Propagatsioonisond ei leidnud ühtegi vastuolu, nagu eeldatud: LP-tingimustamine oli need kandidaadid juba eemaldanud. \(\text{reach}_a\) korreleerub tugevalt \(C_{ii}\)-ga (−0,62 … −0,41), aga massiga nõrgalt.
- **Replikatsioon.** Rühmahõre tõend (nr 196, 68 valet ankrut): \(\rho(n_a, C_{ii}) = -0{,}28\), \(\rho(m_a, C_{ii}) = -0{,}43\). Ahela tõendid: \(\rho(n_a, C_{ii}) < 0\) 56 paketil 60-st (mediaan −0,35); erandid olid 4 `lowvar_mid` paketti (nr 205, 239, 318, 33). \(\rho(m_a, C_{ii}) < 0\) 47/60. Ahela ankruhulgad on juba väikese dispersiooni järgi valitud, seega on seal \(C_{ii}\) vahemik kitsas.

### Interpretatsioon

- **Mehhanism M1 sobib andmetega, M2 mitte.** Tõend kasutab peaaegu välistatud kandidaatide ridu peamiselt ülempiirina \(\sum_i x_{ai} \le x_a\): need ankrud „maksavad“ paarimuutujate eest. Ebakindlad, suure dispersiooniga kandidaadid avaldatakse paaride kaudu ja välistatakse nende kaudu. Lühidalt: ebakindlaid kandidaate tõestatakse vääraks, kasutades kindlate kandidaatide paaride piiranguid. Ilma väikese dispersiooniga ankruteta puuduvad need piirid, mis seletab sammu 32 \(C_{ii}\) kõrge järjestuse ebaõnnestumist.
- Seos ei ole valede ja õigete kandidaatide ega domeeni suuruse segav mõju.
- Propagatsioon ei asenda \(C_{ii}\)-d. Minu varasem oletus, et M2 kaudu saaks 128 punkti-LP asemel tasuta järjestuse, ei leidnud kinnitust.
- **Ulatus.** Tegemist on rollide jaotusega konkreetsetes duaalides, mitte põhjusliku tõestusega. Kolm erinevat tõenditüüpi (range vahega täismudel, rühmahõre, ahela alamhulgad) näitavad sama suunda, kuid ükski neist ei ole „kanooniline“ duaal. Põhjuslik test oleks ablatsioon: eemaldada väikese dispersiooniga ankrutelt ainult üks reatüüp. See nõuab LP-sid.

### Otsused

- Sammude 32–33 lahtine küsimus „miks“ on vastatud mehhanismi tasemel: väikese dispersiooniga ankrud on paaride ülempiirid.
- Propagatsioonipõhist järjestust ei arendata.

### Lahtised küsimused

- Kas tõend vajab väikese dispersiooniga ankrutelt kõiki gruppe või ainult neid, kus partneriks on suure dispersiooniga kandidaadid? Kui viimast, saaks ridu ka ankru sees valida ja mudelit veel vähendada.
- Kas vahepealne suurus (näiteks 80) annaks ahelas kiiruse?

### Reprodutseeritavus

- **Commit'id:** `9ade4e2ab424bf68b49de9f32ab9226197ecfd9f` (eelregistreering ja kood), `b81dd97c3318af4ba7d4cce563715eea0bf307f0` (tulemused).
- **Andmed:** tõendipaketid kaustas `certificates_forum_sample/` (Gitist väljas, sammud 29, 31b, 34) ja baasmudeli punktid `lp_lowvar_points_*.npz` (samm 33, Gaussi seemned 0–127).
- **Keskkond:** Python 3.12.10 Windowsis, NumPy 2.5.5, SciPy 1.18.1. Juhuarve ei kasutatud.

```powershell
$env:PYTHONPATH = ".deps"
python lp_mechanism.py
```

## 2026-11-30 · 36 · Ridade ablatsioon väikese dispersiooniga ankrutes

**Hüpotees.** Samm 35 näitas korrelatsiooni kaudu, et väikese dispersiooniga ankrute read täidavad tõendis paaride piiraja rolli. Täpsustatud oletus oli: piiramine on vajalik eelkõige neis ridades, kus partner on ebakindel. Seda kontrollisime põhjuslikult, eemaldades ridu ja lahendades mudeli uuesti. Kui oletus peab paika, saab ridu valida ka ankru sees. Eelregistreering on commit'is `a788706` ([kood](experiments/lp_row_ablation.py)).

**Metoodika.**

- Lauad ja mudel: 30 eelarvelauda, `var_low` järjestus ja see ankrute arv, millega samm 34 laua tõestas (96 või 128).
- Iga ankrurea \((a, g)\) skoor \(h\) on suurim \(C_{ii}\) rea partnerite seas.
- Eemaldati 1/3 ankruridadest, grupiridu ei eemaldatud.
- Variandid:
  - `full`;
  - `drop_stable` (väikseima \(h\)-ga read);
  - `drop_uncertain` (suurima \(h\)-ga read);
  - juhuslik, seemned 0–2.
- **Piisav** tähendab nagu sammudes 32–34: täisarvuline skautimispunkt ja väärkaal kuni \(10^{-6}\). Täpseid tõendeid ei ehitatud.
- Hüpoteesid:
  - **H1:** `drop_stable` piisav ≥ 24/30;
  - **H2:** `drop_uncertain` piisav ≤ 10/30;
  - **H3:** juhuslikud jäävad nende kahe vahele.
- Jooks: 180 tööd, 5 töötajat, muud samal ajal ei jooksnud, vigu ei olnud.

### Tulemused

[Tulemused](results/step36/lp_row_ablation.json) · [Edenemine](results/step36/lp_row_ablation_progress.log)

| Variant | Täisarvuline punkt | Piisav | Veerge (mediaan) | Aeg (mediaan) |
| --- | ---: | ---: | ---: | ---: |
| `full` | 30 | **30 / 30** | 17 636 | 35 s |
| `drop_stable` | 0 | **0 / 30** | 16 316 | 8 s |
| `drop_uncertain` | 17 | **14 / 30** | 14 884 | 24 s |
| juhuslik 0 / 1 / 2 | 4 / 3 / 5 | 3 / 2 / 3 | umbes 17 470 | 8 s |

- **H1 ja H2 lükati ümber, tulemus oli vastupidine.** H3 lükati ümber, kuigi juhuslikud jäid kahe variandi vahele, sest järjestus oli ennustatule vastupidine.
- `drop_uncertain` piisas 14 laual: nr 62, 162, 177, 205, 218, 219, 221, 257, 284, 311, 318, 339, 343 ja 360.
- Ajad sisaldavad ka ebaõnnestunud mudeleid, kus teist LP-d ei lahendatud, nii et neid ei saa otse võrrelda.

**Eelregistreerimata uuriv lisa** kolmel laual (nr 196, 219, 343):

- „Stabiilsete“ ridade partneritest on ankrud ise 45–68%, „ebakindlate“ ridade partneritest 34–38%.
- Partnerite arv rea kohta on sarnane, 3,5–4,5.

### Interpretatsioon

- **Mudelile on hädavajalikud just need read, kus väikese dispersiooniga ankrul on stabiilsed partnerid.** Kui eemaldada kolmandik neist, ei jää mudel piisavaks ühelgi laual. See on juhuslikust eemaldamisest selgelt halvem. Ebakindlate partneritega ridadest saab kolmandiku ära jätta pooltel laudadel, ja see on juhuslikust selgelt parem.
- **Sammu 35 täpsustatud M1 („piiratakse ebakindlate partneritega paare“) ei pea paika.** Sammu 35 põhitulemus (väikese dispersiooniga ankrud on piirajad) on korrelatsiooniline ja sellega vastuolus ei ole. Tõend vajab aga eelkõige seoseid stabiilsete kandidaatide vahel.
- **Segav tegur.** Stabiilsete ridade partnerid on sagedamini ise ankrud. Sellisel paaril \(x_{ai}\) on kaks rida, mõlemalt otsalt, ja SA-2 järjepidevus seob need omavahel. See ablatsioon ei suuda eristada, kas loeb partneri stabiilsus või see, et partner on ise ankur ja paar on suletud. Seletus „suletud paaride plokk stabiilsete kandidaatide vahel“ on praegu uuriv oletus.
- **Praktiline järeldus.** Valides ridu ankru sees, saab mudelit vähendada ainult osal laudadest (14/30). Universaalse reegli jaoks sellest ei piisa.

### Otsused

- Ridade valimist \(h\) järgi ahelasse ei lisata.
- Sammu 35 tõlgendus on nüüd kitsam: rolli jaotus on olemas, kuid põhjuslikult olulised on stabiilsete kandidaatide omavahelised read.

### Lahtised küsimused

- Eristav katse: eemaldada sama arv ridu, mille partnerid on ankrud, versus ridu, mille partnerid ei ole ankrud, ja hoida partneri \(C_{ii}\) jaotus võrdne.
- Kas `drop_uncertain` mudel annab neil 14 laual ka täpse tõendi, ja kas see on kiirem?

### Reprodutseeritavus

- **Commit'id:** `a78870622e47b2225e32e0bf8d5fa533c01a9118` (eelregistreering ja kood), `7da562cdae4543fc9baa167d4b0fe93b752c413b` (tulemused).
- **Keskkond:** Python 3.12.10 Windowsis, NumPy 2.5.5, SciPy 1.18.1 ja `highspy` 1.16.0 kaustast `.deps`. Kasutati 5 töötajat.
- **Seemned:** Gaussi punktid 0–127 (vahemälu `lp_lowvar_points_*.npz`), skautimine `Random(0)`, juhuslik ridade valik `Random(0..2)`.

```powershell
$env:PYTHONPATH = ".deps"
python lp_row_ablation.py
```

## 2026-11-30 · 37 · Aragón Artacho, Borweini ja Tami „Nasty“ Sudoku

**Hüpotees.** Kasutaja tõi testiks laua, mille ta tuvastas kui Aragón Artacho, Borweini ja Tami Douglas–Rachfordi artikli „Nasty“ Sudoku [1]. Artiklis oli see nende meetodile raske, ja autorid seostavad raskust paljude „peaaegu lahenditega“. Küsimus: kas sammu 34 ahel jõuab sellel laual täpse tõendini? Kui ei, oleks see esimene kandidaat vastunäiteks. Katse ei olnud eelregistreeritud, see on üksik demonstratsioon.

**Metoodika.**

- Laud võeti kasutaja pildilt ja kasutaja kinnitas, et see on õigesti sisestatud. Artikli ruudustikuga seda ei kõrvutatud.
- Laud on `7....9.5..1.....3...23..7....45...7.8.....2.......64...9..1.....8..6......54....7`, antud numbreid on 22.
- Kasutati sama koodi mis sammu 34 Norvigi ja Tdoku etapis (`collection_job`), järjestused `var_low` ja `lowvar_mid`.
- Lisaks proovisime varianti ilma vasaku ülanurga 7-ta, mida on uuritud ka artiklis [1]. [Kood](experiments/lp_user_puzzle.py)

### Tulemused

[Tulemused](results/step37/lp_user_puzzle.json) · [Logi](results/step37/lp_user_puzzle.log) · [Isoleeritud kontroll](results/step37/lp_user_puzzle_standalone.log)

- **Ühesus.** Lahendusi otsiv loendur leidis täpselt ühe lahendi: `743829156518647932962351748624598371879134265351276489496715823287963514135482697`.
- **Eeltöötlus.** Propagatsioon eemaldas 301 kandidaati ja tingimustamine veel 3. Lahtiseks jäi 59 lahtrit ja 227 kandidaati.
- `var_low`: 64 ankru juures oli punkt murdarvuline, 96 ankru juures saadi **täpne tõend**. Mudel oli 22 508 × 16 485. Kokku 54 s ja 132 LP-d.
- `lowvar_mid`: **täpne tõend juba 64 ankruga**. Mudel oli 15 084 × 12 060. Kokku 46 s.
- Mõlemad paketid läbisid isoleeritud standardteegi kontrolli (`python -I -S`).
- **Ilma vasaku ülanurga 7-ta** on laual täpselt 5 lahendit, seega pole see korrektne Sudoku. Ühesuse tõendit sel juhul olla ei saa ja ahel ei käivitunud.

### Interpretatsioon

- Douglas–Rachfordi jaoks raske laud on SA-2 ahelale tavaline. See on sama kiire kui sammu 34 Tdoku `forum_hardest` lauad (mediaan 56 s), ja `lowvar_mid` piisas juba väikseimal suurusel.
- See ei ole meetodite võrdlus: DR otsib lahendit projektsioonidega, meie tõestame relaksatsiooni piisavust. „Peaaegu lahendid“ ei takista SA-2 relaksatsiooni.
- Laud ei olnud ka propagatsiooni ja tingimustamise jaoks lihtne, sest 59 lahtrit jäi lahtiseks.

### Otsused

- „Nasty“ laud lisatakse demonäidiste hulka, näiteks tulevase käsurea prototüübi jaoks.

### Lahtised küsimused

- Kas laud on täpselt sama mis artikli ruudustik? Seda tuleks võrrelda artikli joonisega.

### Allikad

1. F. J. Aragón Artacho, J. M. Borwein, M. K. Tam. *Recent Results on Douglas–Rachford Methods for Combinatorial Optimization Problems.* arXiv:1305.2657 (2013). https://arxiv.org/abs/1305.2657

### Reprodutseeritavus

- **Commit:** `b86666e4b51a1e4d804a54c09cf751400f578b8d` (kood, tulemused ja logid). Tõendipaketid `user_nasty_pipeline_*` asuvad Gitist väljas kaustas `certificates_forum_sample/`.
- **Keskkond:** sama mis sammus 36, üks protsess.
- **Seemned:** Gaussi punktid 0–127, skautimine `Random(0)`.

```powershell
$env:PYTHONPATH = ".deps"
python lp_user_puzzle.py
```

## 2026-11-30 · 38 · Partneri stabiilsus või suletud paarid: sobitatud ridade ablatsioon

**Hüpotees.** Sammus 36 olid hädavajalikud read, mille partnerid on stabiilsed. Uuriv lisa näitas aga, et nende ridade partnerid on sagedamini ise ankrud, ehk paarid on „suletud“. Kumb omadus loeb? Eraldasime need sobitatud eemaldamisega. Eelregistreering on commit'is `42800e3` ([kood](experiments/lp_row_closure.py)).

**Metoodika.**

- Mudelid olid samad mis sammus 36: 30 eelarvelauda, `var_low`, sammu 34 tõestatud suurus.
- Iga ankrurea kohta arvutati kaks näitajat:
  - \(h\): partnerite suurim \(C_{ii}\);
  - \(s\): ankrute osa partnerite seas.
- Read jagati ühe näitaja järgi 10 kihti. Igas kihis eemaldati kolmandik ridu teise näitaja järgi:
  - `closed_hmatched` ja `open_hmatched`: kihid \(h\) järgi, eemaldati suurima või väikseima \(s\)-ga read;
  - `stable_smatched` ja `uncertain_smatched`: kihid \(s\) järgi, eemaldati väikseima või suurima \(h\)-ga read.
- Hüpoteesid:
  - **H1:** `open` on piisav vähemalt 8 laual rohkem kui `closed`;
  - **H2:** `uncertain` on piisav vähemalt 8 laual rohkem kui `stable`.
- Jooks: 120 tööd, 5 töötajat, vigu ei olnud.

### Tulemused

[Tulemused](results/step38/lp_row_closure.json) · [Edenemine](results/step38/lp_row_closure_progress.log)

| Variant | Eemaldatud ridade keskmine \(s\) | Eemaldatud ridade keskmine \(h\) | Täisarvuline | Piisav |
| --- | ---: | ---: | ---: | ---: |
| kõik read (võrdlus) | 0,36 | 0,084 | – | – |
| `closed_hmatched` | **0,61** | 0,083 | 0 | **0 / 30** |
| `open_hmatched` | **0,11** | 0,084 | 4 | **2 / 30** (nr 257, 343) |
| `stable_smatched` | 0,38 | **0,066** | 0 | **0 / 30** |
| `uncertain_smatched` | 0,36 | **0,103** | 17 | **15 / 30** |

- Sobitamine õnnestus: sobitatud näitaja erines kogu hulgast vähe.
- **H1 lükati ümber** (vahe 2). **H2 leidis kinnitust** (vahe 15).
- `uncertain_smatched` piisas peaaegu samadel laudadel kui sammu 36 `drop_uncertain`.

### Interpretatsioon

- **Loeb partneri stabiilsus, mitte paaride suletus.**
  - Kui \(h\) on fikseeritud, ei ole vahet, kas eemaldada suletud või avatud paaridega read. Mõlemal juhul on tulemus sama halb kui juhusliku eemaldamise korral sammus 36 (2–3/30), kuigi \(s\) kontrast oli väga suur (0,61 vs 0,11).
  - Kui \(s\) on fikseeritud, tekitab juba väike \(h\) kontrast (0,066 vs 0,103) vahe 0/30 vs 15/30.
- Sammu 36 uuriva lisa segav tegur seega tulemust ei seleta.
- Mudelile on hädavajalikud read, mis seovad väikese dispersiooniga ankru teiste stabiilsete kandidaatidega. Sammu 35 rollijaotus (stabiilsed ankrud on paaride piirajad) jääb kehtima, kuid põhjuslikult olulised on piirangud stabiilsete kandidaatide vahel. Võimalik seletus, mida pole kontrollitud: tõend „kinnitab“ stabiilsete, peaaegu välistatud kandidaatide ploki kõigepealt omavahel, ja alles see piirab ebakindlaid kandidaate.
- **Praktiliselt:** ebakindlate partneritega ridadest saab kolmandiku ära jätta ainult umbes pooltel laudadel. See ei ole universaalne reegel.

### Otsused

- Mehhanismi uurimine on selles etapis piisav. Edasi liigume mitme lahendiga laudade juurde (vt allpool).

### Lahtised küsimused

- Kas stabiilsete kandidaatide omavaheline plokk on väiksem kui 96 ankrut? See tähendab: kas piisaks näiteks 64 ankrust, kui hoida kõik stabiilsete partneritega read ja jätta osa teisi välja?

### Reprodutseeritavus

- **Commit'id:** `42800e36aabd797d80e5f766eafc9aefb17e856d` (eelregistreering ja kood), `bf942c2ed16e816291e388c553df911ee2d47544` (tulemused).
- **Keskkond:** sama mis sammus 36. Kasutati 5 töötajat.
- **Märkus:** sammudes 35–38 kontrollisin enne käivitamist jooksvaid protsesse nimega `python.exe`, kuid protsess on `python3.12.exe`. Kontroll ei töötanud, aga töid ei kuhjunud, sest käivitasin need ükshaaval.
- **Seemned:** Gaussi punktid 0–127, skautimine `Random(0)`, viikide murdmine `Random(0)`.

```powershell
$env:PYTHONPATH = ".deps"
python lp_row_closure.py
```

## Kavandatud suund · Mitme lahendiga lauad ilma diskreetse hargnemiseta (kirjutatud 2026-11-30, pole veel tehtud)

**Motivatsioon (kasutaja).** Lahendaja peab hakkama saama ka mitme lahendiga laudadega. Nasty laud ilma vasaku ülanurga 7-ta on sellise laua näide: sellel on 5 lahendit (samm 37). Seal tuli lahendite arv tagasivõtmisega loendurist, mitte SA-2-st. Eesmärk on eristada tulemusi UNIQUE, MULTIPLE(k), UNSAT ja UNKNOWN.

Põhiküsimus: **kas suudame kõik lahendid leida ja nende arvu tõestada ilma ühegi diskreetse hargnemiseta?**

**Meetod.** \(P\) on relaksatsioon projitseerituna kandidaatidele ja \(S\) on leitud lahendite hulk.

1. **Leidmine.** Juhusliku sihiga LP-d lõpetavad tippudes. Täisarvuline tipp on lahend. Kui on leitud \(k\) lahendit, otsime LP-ga suunda, kus \(P\) ulatub \(\mathrm{conv}(S_k)\)-st välja. Tulemus on kas uus tipp või tõend, et sellist suunda ei ole.
2. **Arvu tõestamine**, ehk tõestus, et \(P \subseteq \mathrm{conv}(S)\). Kasutaja täpsustuse järgi on järjekord oluline:
   - (a) tugi: üks LP tõestab, et lahendite ühendist väljaspool ei ole kaalu;
   - (b) **afiinne kate**: iga \(\mathrm{aff}(S)\) võrrandi kohta tõestatakse maksimum ja miinimum, välja arvatud need võrrandid, mis tulenevad grupivõrranditest. Ilma selleta võiks \(P\) ulatuda \(\mathrm{aff}(S)\)-st välja suunas, mida tahkude kontroll ei näe;
   - (c) iga tahk \(\mathrm{aff}(S)\) sees, üks LP tahu kohta.

   Iga LP saab täpse duaali. Kui \(P \subseteq \mathrm{conv}(S)\), on \(P\) iga täisarvuline punkt üks \(S\) elementidest, seega on lahendeid täpselt \(|S|\).
3. **Murdarvuline tipp** tähendab ainult seda, et kumera katte taastamine selle mudeliga ei õnnestunud. See ei tähenda, et lahendite arvu ei saa SA-2 abil tõestada (kasutaja täpsustus). \(P\) täisarvuliste punktide hulk võib ikkagi olla täpselt \(S\).
4. **Kovariatsioon diagnostikana** (mitte tõendina). Kui lahendeid on 5, siis:
   - astak üle nelja, kui see on arvuliselt usaldusväärne, viitab relaksatsiooni lisavabadustele;
   - madal astak viitab omavahel seotud erinevustele.

   Kui punktid on tippudes, on kõige otsesem näitaja eristuvate tippude loend. Peakomponente saab kasutada järgmise tipu otsingusuundadena.

**Kavandatud esimene katse.** Nasty laud ilma vasaku ülanurga 7-ta. Lisaks mõned Nasty variandid, kust on eemaldatud üks antud number. Tagasivõtmisega loendurit kasutatakse ainult võrdluseks, mitte tõendis.

## 2026-11-30 · Kirjanduse eelotsing ja uudsuse hinnang

**Hüpotees.** Uudsus võib olla selles, kuidas baasmudeli juhuslike LP-optimumide põhjal valitakse SA-2 ankrud ja kui sageli selline osaline mudel annab täpse tõendi. Kontrollisime ka, kas Sudoku täismudel, osaline tõste ja mitme lahendi kumera katte tõend on varem kirjeldatud.

**Metoodika.** Otsisime Sudoku LP, Sherali–Adamsi, osalise RLT, hulgapartitsioneerimise, juhuslike sihifunktsioonide ja lahendite loendamise märksõnadega. Järgisime lähimate artiklite viiteid ning võrdlesime mudelit, valikusignaali, eesmärki ja tõendi väljundit. Vaatasime üle sammude 33–38 tulemused ja poolelioleva sammu 39 koodi. Analüüs kasutab sihitud veebi- ja kirjandusotsingut, mille tulemuste põhjal ei saa tuvastada esmaavaldajat.

**Tulemused.**

- **Kõige lähem eelkäija on Sherali ja Lee (1996).** Sudoku kandidaadimudel on hulgapartitsioneerimise ülesanne \(Ax=\mathbf{1},\ x\in\{0,1\}^n\). Artikli §3 spetsialiseerib RLT samale ülesandeklassile, sealhulgas ühisest võrrandist tulenevatele nullkorrutistele. §5 soovitab osalist tõstet suure mudeli vältimiseks. Valikusignaal on ühes baasmudeli optimaalses tipupunktis murdarvuliseks jäänud muutujad ja eesmärk see punkt välistada. Projekti `var_low` järjestab kandidaadid 128 juhusliku sihifunktsiooniga LP optimumidest mõõdetud dispersiooni järgi, väikseim enne. Selle konkreetse valikureegli eelkäijat otsing ei leidnud. Ka hilisem RLT lõigete genereerimine kasutab sageli parajasti nähtava punkti rikkumisi. [Sherali ja Lee 1996](https://doi.org/10.1016/0166-218X(95)00060-5) · [Balas, Ceria ja Cornuéjols 1993](https://doi.org/10.1007/BF01581273) · [Bestuzheva, Gleixner ja Achterberg 2024](https://arxiv.org/abs/2211.13545)
- **Sudoku LP ja ühesus on varasem uurimissuund.** Provan (2009) tõestab teatud reeglitega lahenduvate laudade puhul baasmudeli ühesuse. Dukes ja Nimegeers (2024) uurivad baasmudeli spektrit ja suuremate hõredate Sudoku ülesannete murdarvulist täiendamist. Williams (2026, eeltrükk) võrdleb lahendi leidmist ja ühesuse tõendamist MILP-i ja CP-SAT-iga. Läbivaadatud tööd ei anna projektiga kattuvat raske 9 × 9 valimi SA-2 täpsuse eksperimenti. Algne SA-hierarhia ja täpse ratsionaalse LP lahendamise põhimõtted on varasemad. [Provan 2009](https://doi.org/10.4169/193009709X460822) · [Dukes ja Nimegeers 2024](https://arxiv.org/abs/2310.15279) · [Williams 2026](https://arxiv.org/html/2610.37411v1) · [Sherali ja Adams 1990](https://doi.org/10.1137/0403036) · [Gleixner, Steffy ja Wolter 2016](https://doi.org/10.1287/ijoc.2016.0692)
- **Dispersioonisignaali eristus.** Juhuslike lineaarsete sihtide kaudu tippude leidmine on tuntud. Isotroopse Gaussi korral kaalub valim tippe nende normaalkoonuste nurkade järgi. Meie skoor eelistab kandidaate, mis neis optimumides vähe muutuvad. Sammu 33 järgi on need sageli nullilähedased ning dispersioon ja \(\mu(1-\mu)\) olid viiel uuritud laual korrelatsioonis 0,75–0,88. Sammus 34 said 55 lauda täpse tõendi kuni 128 ankruga, neist 23 olid eeltöötluse järel lahtised lauad teisest Tdoku kogust. Kaks järjestust andsid algsel 30 eelarvelaual mõlemad 30/30. 85 paketti sisaldavad sama laua kordusi eri järjestustega. [Damle ja Sun 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC6393938/) · [Sammu 33 artefakt](results/step33/lp_lowvar_meanvar.json) · [Sammu 34 kontrollilogi](results/step34/lp_lowvar_pipeline_standalone.log)
- **Mitme lahendi puhul on kumera katte kontroll standardne polüeedrigeomeetria.** Uudsuse kandidaat on empiiriline leid, et konkreetsetel mitme lahendiga Sudoku laudadel võib juba osalise või täieliku SA-2 kandidaadiprojektsioon olla täpselt lahendite kumer kate. Sammu 39 vahearuandes oli vaatamise hetkel 8/17 lõpetatud lauda, kõigil jooksu järgi täpsed kontrollid. Praegune aruanne talletab duaali diagnostika ega talleta duaalkordajaid korduskontrolliks. Eeltöötluse eemaldamised vajavad samuti koos väljundiga kontrollitavaid tõendeid. Samm 39 oli pooleli ja selle lõpptulemust selles sissekandes ei hinnatud. [Avis ja Fukuda 1992](https://doi.org/10.1007/BF02293050) · [Sammu 39 kood](experiments/lp_multi_solution.py)

**Interpretatsioon.** Kõige paremini piiritletud võimalik panus on mitme juhusliku baasmudeli optimumi põhjal arvutatud madala dispersiooni kasutamine osalise RLT ankrute valikuks koos kontrollitava täpsuse mõõtmisega. Hõreda tõste idee ise on otseselt kaetud varasema tööga. Üksikutel laudadel tõestatud täpsus on kinnitav eksperimentaalne tulemus. Universaalne 9 × 9 väide ja meetodi ülekantavus teistele hulgapartitsioneerimise ülesannetele on lahtised. Sammu 38 ablatsioon toetab stabiilsete partneritega ridade rolli uuritud mudelites. Tõendi täpsem mehhanism vajab eraldi kontrolli.

**Otsused.** Käsitleda Sherali ja Lee tööd otsese eelkäijana. Väite sõnastus artikli jaoks võiks keskenduda valikureeglile ja täpselt kontrollitud Sudoku tulemustele. Eristada ühesuse katseid ja lahendite hulga katseid ning esitada mõlema puhul kasutatud tõendi kontrollitavus.

**Lahtised küsimused.** Võrrelda samal fikseeritud uuel valimil ja võrdse ankrueelarvega `var_low` järjestust ühe baasmudeli tipu murdarvulisuse, juhusliku valiku ning üksnes keskmise \(\mu\) järgi järjestamisega. Hoida tõendi õnnestumine ja aeg eraldi mõõdikutena. Laiendada viiteotsingut varasemate hulgapartitsioneerimise tööde järgnevatele tsitaatidele. Kontrollida sammu 39 lõplike tõendite taasesitatavust väljaspool lahendajat.

**Reprodutseeritavus.** Võrdluse lähtekoodi seis `66bf842aabfc89526eebbcd307e9db72e241d43f`. Märksõnade, allikate ja võrdluste [register](docs/related_work_sources.json) on commit’is `a276415f60030e5ee9edb99886a53fa547cbae81`. Uusi LP-sid ei käivitatud ning käivituskäske, paketiversioone ja uusi juhuseemneid eelotsingul polnud.

## 2026-11-30 · 39 · Mitme lahendiga lauad: kõigi lahendite leidmine ja arvu tõestamine ilma hargnemiseta

**Hüpotees.** Kas SA-2 projektsioon kandidaatidele \(P\) võrdub mitme lahendiga laudadel lahendite kumera kattega \(\mathrm{conv}(S)\)? Kui jah, saab kõik lahendid leida juhusliku sihiga LP-de tippudest. Nende arvu saab tõestada täpsete duaalidega, ilma diskreetse hargnemiseta. Eelregistreering on commit'is `316a2af` ([kood](experiments/lp_multi_solution.py)) ja kavandatud suund on kirjas eespool.

- **H1:** vähemalt 12/17 lauda jõuab mingil mudeli suurusel arvulise võrduseni \(P = \mathrm{conv}(S)\), kus \(|S|\) on võrdlusarv.
- **H2:** vähemalt 10/17 laual saab iga lõppkontroll täpse tõendi.
- **H3:** (kontrollkatse, rikkumist ei oodata) ükski tõestatud arv ei erine võrdlusarvust.

**Metoodika.**

- **Lauad:** 17 lauda.
  - Nasty ilma vasaku ülanurga 7-ta (samm 37).
  - 16 forum1106 eelarvelauda, millest on eemaldatud üks antud number.
  - Võrdlusarv tuli tagasivõtmisega loendurist ja seda kasutati ainult võrdluseks.
- **Mudelid:** `var_low` ankrud suurustega 64, 96, 128, 192 ja kõik.
- **Iga suuruse kohta:**
  1. 16 juhusliku sihiga LP-d (IPM koos crossoveriga annab tipu).
  2. Kui mõni tipp on murdarvuline, minnakse järgmise suuruse juurde.
  3. Kui kõik tipud on täisarvulised, otsitakse uusi tippe kumera katte välissuundades. Seda tehakse kuni 50 korda.
  4. Seejärel kontrollitakse kasutaja nõutud järjekorras:
     - (a) tugi;
     - (b) \(\mathrm{aff}(S)\) võrrandid, mis ei tulene grupivõrranditest, igaüks min ja max kaudu;
     - (c) iga \(\mathrm{conv}(S)\) tahk \(\mathrm{aff}(S)\) sees.
- **Tõend:** iga kontroll saab täpse tahu tõendi.
  - Range lõtvusega duaal arvutatakse kastides 1e4 → 1e6 → 1e8.
  - Tõend ümardatakse ja parandatakse täpselt ratsionaalarvudes.
  - Tugi \(T\) on optimaalse tahu astak-üks tõstete ühend.
  - Kontrollitakse täpselt \(A^\top y \le c\) ja \(b^\top y = 0\).
- **Parameetrid:** 5 töötajat, laua ajapiirang 5400 s (kehtib ainult leidmise faasis), LP ajapiirang 3600 s.
- **Muudatus 1** (`5b1bd26`):
  - Esimeses jooksus tabas HiGHS-i viga „Solve error“ Gaussi sihtide LP-sid 3 laual 5-st.
  - Seepärast on sihid nüüd täisarvulised, \(\mathrm{rint}(1000\,g)\).
  - IPM-i vea korral kasutatakse duaalset simpleksit.
  - Esimese jooksu failid on säilitatud nimedega `lp_multi_solution_run1*`. Kõik 17 lauda jooksutati uuesti.
- **Peatamine:**
  - Jooks peatati kokkuleppel umbes 6 h 10 min järel.
  - Laud nr 339−62 jäi lõpetamata ja selle kohta kirjet ei ole.
  - Peatamise tõttu `main()` kokkuvõtet ei kirjutanud. [Kokkuvõtte skript](experiments/lp_multi_solution_summarize.py) arvutab sama koodiga JSONL-ist faili `lp_multi_solution.json`.

### Tulemused

[Tulemused](results/step39/lp_multi_solution.json) · [Edenemine](results/step39/lp_multi_solution_progress.log)

| Laud | Tulemus | Arv / võrdlus | Ankrud | dim aff(S) | Jääkvõrrandid | Tahud | Täpsed tõendid | Aeg (s) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 187−64 | **COUNT(3) tõestatud** | 3 / 3 | 96 | 2 | 0 | 3 | 4 / 4 | 628 |
| Nasty − 7 | **COUNT(5) tõestatud** | 5 / 5 | 96 | 4 | 0 | 5 | 6 / 6 | 968 |
| 218−41 | **COUNT(4) tõestatud** | 4 / 4 | 96 | 3 | 0 | 4 | 5 / 5 | 912 |
| 284−4 | **COUNT(4) tõestatud** | 4 / 4 | 96 | 3 | 0 | 4 | 5 / 5 | 728 |
| 311−56 | **COUNT(2) tõestatud** | 2 / 2 | 96 | 1 | 0 | 2 | 3 / 3 | 602 |
| 101−20 | **COUNT(2) tõestatud** | 2 / 2 | 128 | 1 | 0 | 2 | 3 / 3 | 2001 |
| 97−37 | **COUNT(4) tõestatud** | 4 / 4 | 128 | 3 | 0 | 4 | 5 / 5 | 2044 |
| 318−34 | **COUNT(3) tõestatud** | 3 / 3 | 128 | 2 | 0 | 3 | 4 / 4 | 1850 |
| 318−54 | **COUNT(5) tõestatud** | 5 / 5 | 128 | 4 | 1 | 5 | 8 / 8 | 2764 |
| 343−42 | **COUNT(3) tõestatud** | 3 / 3 | 192 | 2 | 0 | 3 | 4 / 4 | 10752 |
| 343−68 | **COUNT(5) tõestatud** | 5 / 5 | 192 | 4 | 0 | 5 | 6 / 6 | 10696 |
| 371−28 | **COUNT(5) tõestatud** | 5 / 5 | 192 | 4 | 0 | 5 | 6 / 6 | 12173 |
| 197−0 | **COUNT(8) tõestatud** | 8 / 8 | 192 | 6 | 0 | 8 | 9 / 9 | 18521 |
| 284−45 | ainult arvuline | 8 / 8 | 128 | 7 | 3 | 8 | 4 / 15 | 5585 |
| 257−68 | ajapiirang | – / 4 | 192 | – | – | – | – | 5735 |
| 219−59 | viga: simpleks jõudis ajapiiranguni | – / 7 | 64 | – | – | – | – | 7792 |
| 339−62 | lõpetamata (peatatud) | – / ? | – | – | – | – | – | – |

- **Kokku:**
  - 13 lauda 17-st sai täpselt tõestatud arvu;
  - 14 lauda jõudis arvulise kumera katteni õige arvuga;
  - **ükski arv ei olnud vale**.
- **H1 leidis kinnitust** (14 ≥ 12), **H2 leidis kinnitust** (13 ≥ 10), **H3 leidis kinnitust**. Lõpetamata laud ei saa H1 ega H2 tulemust muuta.
- **Tõestatud dimensioonid:** igal tõestatud laual oli \(\dim \mathrm{aff}(S) = |S| - 1\) ja tahkude arv oli \(|S|\). See tähendab, et leitud lahendid on afiinselt sõltumatud ja \(\mathrm{conv}(S)\) on simpleks.
  - Ainsana oli laual 318−54 üks jääkvõrrand, mis ei tulene grupivõrranditest. Selle min ja max said täpse tõendi.
- **Nr 284−45:**
  - Laual on 8 lahendit, \(\dim = 7\), 3 jääkvõrrandit ja 8 tahku. Täpse tõendi said ainult 4 tahku 8-st.
  - Tugi ja kõik 6 afiinset kontrolli lõppesid tulemusega „no strict-slack dual“, s.t \(\delta = 0\) ka kastis 1e8.
- **IPM-i vead:** IPM-i vigu oli 4, kõik laudadel Nasty − 7, 218−41 ja 101−20. Kõigil neil juhtudel õnnestus simpleksiga jätkata.
- **Ajapiirangud:**
  - Nr 219−59: simpleks jõudis 64 ankru juures LP ajapiiranguni (3600 s).
  - Nr 257−68: 192 ankru juures saadi kätte 4 lahendit, kuid laua ajapiirang lõpetas töö.
- **Aeg sõltub eelkõige mudeli suurusest:**

  | Ankrud | Aeg (s) |
  | ---: | --- |
  | 96 | 600–970 |
  | 128 | 1850–2760 |
  | 192 | 10 700–18 500 |

  Teisena mõjutab aega lahendite arv, sest iga tahk on eraldi LP. Näiteks oli 192 ankru juures 8 lahendiga laua aeg 18 521 s, 5 lahendiga laudadel aga 10 696–12 173 s.
  - Sertifitseerimise faasil ei ole laua ajapiirangut. Laua 197−0 aeg 18 521 s on seetõttu üle laua ajapiirangu 5400 s.

### Interpretatsioon

- **Põhiküsimuse vastus on enamikul laudadel jah.**
  - Kõik lahendid leiti ilma ühegi diskreetse hargnemiseta.
  - Nende arv tõestati ilma ühegi diskreetse hargnemiseta. Tõestus kehtib 13 laual, sh Nasty − 7 COUNT(5).
  - Osalise SA-2 projektsioon oli nendel laudadel täpselt lahendite kumer kate (simpleks).
- **Tõestatud geomeetria on üllatavalt lihtne.**
  - Iga tõestatud laua lahendid olid afiinselt sõltumatud.
  - Pole kontrollitud, kas see on Sudoku eripära (erinevused moodustavad sõltumatud tsüklid) või valiku nihe: keerulisema geomeetriaga lauad võisid ebaõnnestuda.
  - Nr 284−45 (8 lahendit, \(\dim = 7\), aga 3 jääkvõrrandit) viitab, et esineb ka keerulisemat struktuuri.
- **Nr 284−45, kontrollimata hüpotees.**
  - Hüpotees: projektsioon võib olla täpne, kuid tõstetud ruumis on segapaaridel \(x_{ab}\) (kus \(a\) ja \(b\) on eri lahendites) vabadust.
  - Siis on optimaalse tahu tegelik tugi suurem kui astak-üks tõstete ühend. Range lõtvusega duaal sellel toel puudub (\(\delta = 0\)), kuigi kontrollitav väide ise võib olla tõene.
  - See on põhjendatud seletus, mitte veel kontrollitud tulemus. Kontrolliplaan on lahtistes küsimustes.
- **Tõendi ulatus.**
  - Kõik täpsed kontrollid tehti protsessi sees ratsionaalarvudes. Duaalkordajaid ei ole veel eksporditud ega sõltumatult kontrollitud, nagu oli sammu 34 ühesustõendite puhul.
  - Eeltöötluse eemaldused vajavad samuti kontrollitavat tõendit.
  - Seepärast on tulemus praegu „täpselt kontrollitud jooksu ajal“, mitte veel „sõltumatult taaskontrollitav tõend“.

### Otsused

- Meetod töötab. Samm 41 keskendub selle kontrollitavusele ja kiirusele, mitte uuele ideele.
- Teadaolevad vead, mis parandatakse sammus 41:
  - sertifitseerimise faasil puudub laua ajapiirang;
  - kui rikkumine on ainult müra, võidakse \(S\)-i lisada täisarvuline tipu duplikaat. Sel jooksul see tulemusi ei mõjutanud.

### Lahtised küsimused

- **Nr 284−45 tõstetud tugi** (kasutaja kontrolliplaan):
  1. Leida IPM-iga (ilma crossoverita) optimaalse tahu sisepunkt.
  2. Võrrelda selle tuge astak-üks tõstete ühendiga.
  3. Leida täiendavad positiivsed paarimuutujad.
  4. Kinnitada iga täiendava paari positiivsus täpselt: maksimeerida \(x_{ab}\) tingimustel \(Az = b\), \(z \ge 0\), \(c^\top z = 0\), ratsionaliseerida tipp ja kontrollida see täpselt tunnistajana.
  5. Konstrueerida range lõtvusega tõend uuesti laiendatud toega.
- **Duaalkordajate eksport:** eksportida COUNT-tõendite duaalkordajad ja laiendada sõltumatut kontrollijat mitme lahendi tõenditele.
- **Lõpetamata lauad:** nr 219−59, 257−68 ja 339−62 tuleb kiirendatud versiooniga uuesti läbi jooksutada.
- **Afiinne sõltumatus:** kas see kehtib laiemalt või ainult nendel laudadel, kus meetod õnnestus?

### Reprodutseeritavus

- **Commit'id:**
  - `316a2af9d7501ccc9d36d6da9ef94a54ec14359e`: eelregistreering ja kood;
  - `5b1bd263e294bf5c6b89179ed999d007ef17ba22`: muudatus 1 ja esimese jooksu failid;
  - `52bc9165d4104829ae35c8b9dd75f6480321dd57`: tulemused ja kokkuvõtte skript.
- **Keskkond:** Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0 (highspy, `.deps`), i7-13700K. Kasutati 5 töötajat.
- **Seemned:** Gaussi baaspunktid 0–127 (`var_low`); proovisihid `np.random.default_rng(0..15)` (samad igal laual ja suurusel).

```powershell
$env:PYTHONPATH = ".deps"
python lp_multi_solution.py
python lp_multi_solution_summarize.py
```

## Kavandatud suunad · Sammud 40–45 (kirjutatud 2026-11-30, pole veel tehtud)

Kava pakkus kasutaja kirjanduse eelotsingu põhjal. Minu kommentaarid on kirjas iga sammu juures.

- **40 · Dispersioon, keskmine, maksimum ja murdarvulisus.** Fikseeritud uuel valimil ja võrdse ankrueelarvega võrreldakse järgmisi järjestusi: `random`, `fractional_single`, `mean_low`, `var_low`, `max_low`, `zero_frequency` ja `lowvar_mid`. Tõendi õnnestumine ja aeg on eraldi mõõdikud.
  - Kommentaar: tuleb mõõta, kui palju järjestused kattuvad. Kui `var_low`, `mean_low` ja `zero_frequency` valivad suures osas samad ankrud, ei saa nende mõju eristada.
- **41 · Geomeetria juhitud mitme lahendi meetod.**
  - Eksportida COUNT-tõendid ja laiendada sõltumatut kontrollijat.
  - Lisada sertifitseerimise faasile laua ajapiirang.
  - Kontrollida nr 284−45 tõstetud tuge.
  - Alustada ühest skautlahendist ja lõpetada esimese murdarvulise punkti juures.
- **42 · Grupiankrud** (Sherali ja Adams 1998).
  - Kommentaar: kasulik ainult koos agregeeritud paarimuutujatega, sest muidu on mudel sama mis praegu.
- **43 · Projitseeritud SA-2 lõiked** (Sherali, Lee ja Kim 2005).
  - Kommentaar: sammudes 7–8 olid üksiku ankru lõiked nõrgemad, seega tuleb mõõta, mitu ringi on vaja.
- **44 · Redutseerimise tingimused** (Sherali, Smith ja Adams 2000).
- **45 · Teised hulgapartitsioneerimise ülesanded.**
- **Täistekstid:** täistekstide allalaadimiseks küsitakse luba eraldi, koos failinime, allika ja suurusega.
- **Allikad:** Sherali ja Adams (1998); Sherali, Lee ja Kim (2005); Sherali ja Lee (1996); Avis ja Fukuda (1992); Emiris jt (kumera katte oraakliga konstrueerimine); Sherali, Smith ja Adams (2000). Viited on [registris](docs/related_work_sources.json).

## 2026-11-30 · Repo korrastus, 1. osa: andmed, tulemused ja tõendid eraldi kaustadesse

**Hüpotees.** Kõik ~270 faili asusid juurkaustas. Kas saame andmed, tulemused ja tõendipaketid eraldi kaustadesse tõsta nii, et ükski senine tulemus ega tõend ei muutu ja kõik skriptid töötavad edasi? Tegu on infrastruktuurisammuga, mitte uurimiskatsega. Kasutaja palus korrastust pärast sammu 39 jooksu.

**Metoodika.**

- **Uus paigutus.**
  - `data/`: sisendlauad ja 9 × 9 kontrollvalim.
  - `results/stepNN/`: katsete väljundid.
    - Iga fail läks selle sammu kausta, mis teda logis esimesena mainib. Logist puuduvad seotud failid (`*.jsonl`, `*_progress.log`, `*_run.log`, voorude `*.npz`) läksid põhifailiga samasse kausta.
    - `lp_lowvar_points_*.npz` kuuluvad sammu 33 alla.
  - `results/audit/`: auditi failid.
  - `certificates/`: Gitis jälgitavad tõendipaketid. Genereeritud foorumipaketid liikusid kausta `certificates/forum_sample/`, mis jääb Gitist välja.
  - `docs/`: `ADAPTIVE_CERTIFICATE.md`, `related_work_sources.json` ja `preregistration_hashes.txt`.
  - Failinimed ei muutunud.
  - Kood (`*.py`) jäi selles osas juurkausta.
- **Teed.** [paths.py](sudoku_lp/paths.py) funktsioon `artifact(nimi)` leiab faili nime järgi.
  - Nimi peab olema üheselt määratud, vastasel juhul tekib viga.
  - Uued, veel olemata failid lähevad kausta `results/unsorted/`, mis on Gitist väljas.
  - Skriptides asendati `ROOT / "nimi"`, `Path(__file__).with_name(...)` ja käsurea `--output`/`--source` tüüp funktsiooniga `artifact`.
  - Iseseisvad kontrollijad ei impordi projektist midagi, ka mitte `paths.py`-d. Nende vaikimisi teed on kirjutatud otse.
- **Lingid.** README, logi ja `docs/ADAPTIVE_CERTIFICATE.md` Markdowni lingid suunati uutesse asukohtadesse. Kontrollskript leidis 0 katkist linki.
  - Varasemate sissekannete tekst ja käsud jäid muutmata. Need kirjeldavad toonast paigutust (vt reprodutseeritavus).
- **Kontrollid.**
  1. Iga moodul imporditi.
  2. Kõik paketid kontrolliti iseseisva kontrollijaga ja jooksutati võltsimistest.
  3. Kerged korduskatsed: `lp_mechanism.py` (samm 35) ja Nasty tõestus (samm 37) samade sisenditega.

### Tulemused

- 203 faili tõsteti `git mv` abil. Git tuvastas 202 faili ümbernimetamise 100% sarnasusega. Ainsana muutus `ADAPTIVE_CERTIFICATE.md`, kus muudeti ainult lingid ja käskude failiteed.
- Kõik moodulid importisid. Erand on kaks käsurea argumentidega proovi (`lp_full_sa2_l1_probe.py`, `lp_full_sa2_rank_probe.py`), mis käivitavad koodi juba importimisel ja nõuavad laua numbrit. Need käitusid samamoodi ka enne muudatust.
- **Tõendid:** 139/139 paketti läbisid iseseisva kontrolli: 4 jälgitavat paketti kaustas `certificates/` ja 135 paketti kaustas `certificates/forum_sample/`. Vaikimisi pakett läbis kontrolli eraldi. Võltsimistest lükkas tagasi iga moonutuse.
- **Korduskatsed:**
  - `lp_mechanism.py` andis 15 sekundiga baidi täpsusega sama faili `lp_mechanism.json`.
  - Nasty tõestuse tulemus oli ajamõõtmisi arvestamata identne: `var_low` tõestas 96 ankru juures (132 LP-d), `lowvar_mid` 64 ankru juures (131 LP-d), mõlemal täpne tõend. Tulemusfaili üle ei kirjutatud, võrdlus tehti mälus.

### Interpretatsioon

- Korrastus ei muutnud ühtegi tulemust ega tõendit. Kontrollitud korduskatsed andsid samad väljundid.
- Pikki katseid (näiteks samm 39) uuesti ei jooksutatud. Nende puhul kinnitab korrektsust ainult importimine ja teekaart. See on teadlik piirang.

### Otsused

- Uued katsed (alates sammust 40) kirjutavad väljundid otse kausta `paths.step_dir(N)`.
- 2. osas tõstetakse kood kaustadesse `sudoku_lp/`, `verifier/` ja `experiments/`.

### Lahtised küsimused

- Kas varasemate sammude käsud tuleks README-s koondada ühte uude reprodutseerimise tabelisse? Praegu kehtivad need toonase paigutuse kohta.

### Reprodutseeritavus

- **Commit'id:**
  - `8b98407cd2fce3e1bab356eaed0b8e51ce6010f5`: korrastus.
  - Viimane commit vana paigutusega on `827b225`. Varasemate sissekannete käsud kehtivad selle või varasema commit'i peal. Uue paigutuse korral leiab samad failid nime järgi funktsiooniga `paths.artifact`.
- **Keskkond:** Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Uusi juhuseemneid ei kasutatud.

```powershell
$env:PYTHONPATH = ".deps"
python -I -S verify_adaptive_certificate.py certificates/forum_sample/user_nasty_pipeline_lowvar_mid_64_certificate.json
python -I -S check_verifier_tamper.py
python lp_mechanism.py
```

## 2026-11-30 · Repo korrastus, 2. osa: kood kaustadesse `sudoku_lp/`, `verifier/` ja `experiments/`

**Hüpotees.** Kas pärast 1. osa saab ka koodi juurkaustast välja tõsta nii, et tulemused ja tõendid jäävad samaks? Tegu on infrastruktuurisammuga, mitte uurimiskatsega.

**Metoodika.**

- **Paigutus.**
  - `sudoku_lp/`: paketina sõltuvuste suhtes suletud ühine tuum, s.t ükski tuumamoodul ei impordi katseid. Tuumas on 13 moodulit:
    - kandidaadimudel (`lp_experiment*`, `lp_experiment_adaptive_9x9`, `lp_benchmark_external`);
    - eeltöötlus (`lp_experiment_rules_9x9`, `lp_experiment_quadratic_9x9`);
    - ankrute read (`lp_anchor_lookahead_experiment`, `analyze_adaptive_structure`);
    - täpsed duaalid (`lp_strict_dual`, `diagnose_adaptive_duals`);
    - tõendi eksport (`export_adaptive_certificate`);
    - `lp_resume` ja `paths`.
  - `verifier/`: standardteegi kontrollija ja võltsimistest, mis töötavad endiselt käsuga `python -I -S`.
  - `experiments/`: ülejäänud 51 skripti.
- **Erinevus kokkulepitud kavast.** Kavas olid `sudoku_lp` moodulid nimetatud sisu järgi (model, preprocessing, …). Jätsin moodulite nimed samaks, sest need on ühtlasi sammude 2–13 katseskriptid ja logi viitab neile nende nimedega. Ümbernimetamine oleks katkestanud seose logiga ja muutnud koodi, mis taasesitab varasemaid tulemusi.
- **Importimine.**
  - Tuumamooduleid imporditakse kujul `sudoku_lp.<moodul>`.
  - Kontrollijat imporditakse kujul `verifier.verify_adaptive_certificate`. Erand on võltsimistest, mis impordib kontrollija oma kaustast, et töötada käsuga `-I`.
  - Katsed impordivad teineteist endiselt nime järgi. Skripti kaust on `sys.path`-is esimene ja protsessikogumi töötajad saavad sama tee.
  - `paths.ROOT` ja teised `__file__` põhised teed nihutati ühe kausta võrra sügavamale.
  - Käivitus toimub juurkaustast: `$env:PYTHONPATH = ".deps;."`.
- **Kontrollid.**
  - Iga moodul imporditi oma kaustast.
  - Kõik paketid kontrolliti kontrollijaga uuest asukohast ja jooksutati võltsimistest.
  - `lp_mechanism.py` jooksutati uuesti.
  - Nasty tõestus tehti `ProcessPoolExecutor`-i kaudu, et kontrollida töö serialiseerimist uues paigutuses.
  - README, logi ja `docs/ADAPTIVE_CERTIFICATE.md` lingid ja käsud uuendati ning kontrolliti katkiste linkide suhtes.

### Tulemused

- **Liigutatud failid:** 66 faili 13 + 2 + 51 kaupa. Git tuvastas kõik ümbernimetamisena. 62 failis muutusid ainult impordiread või `__file__` teed.
- **Importimine:** kõik moodulid importisid. Erand on samad kaks käsurea argumentidega proovi kui 1. osas. Neil on sama `IndexError`.
  - Leiti ja parandati üks import, millele järgnes kommentaar ja mida automaatne asendus ei tabanud (`lp_vector_prefilter.py`).
- **Tõendid:** 139/139 paketti läbisid kontrolli. Vaikimisi pakett läbis kontrolli eraldi. Võltsimistest lükkas tagasi kõik 28 moonutust ja võttis vastu muutmata paketid.
- **Korduskatsed:**
  - `lp_mechanism.json` oli baidi täpsusega sama.
  - Nasty tulemus oli protsessikogumi kaudu ajamõõtmisi arvestamata identne: `var_low` 96 ankru juures 132 LP-ga, `lowvar_mid` 64 ankru juures 131 LP-ga, mõlemal täpne tõend.
- **Lingid:** katkisi linke oli 0. Uuendati README-s 16, logis 77 ja `docs/ADAPTIVE_CERTIFICATE.md`-s 4 linki.

### Interpretatsioon

- Kood ja andmed on nüüd eraldatud ning tulemused ja tõendid ei muutunud.
- Pikki mitme töötajaga jookse (näiteks samm 39) uuesti ei tehtud. Protsessikogumi toimimine on kontrollitud Nasty peal.

### Otsused

- Uued sammud kirjutatakse kausta `experiments/` ja nende väljundid kausta `paths.step_dir(N)`.
- Logi uutes sissekannetes kasutatakse käske kujul `python experiments/<skript>.py`.

### Lahtised küsimused

- Kas tuumamoodulitele tasub hiljem anda sisulised nimed, nii et vanad nimed jääksid ühilduvusmoodulitena alles? Seda tasub teha alles siis, kui tuumakood stabiliseerub, näiteks pärast sammu 41.

### Reprodutseeritavus

- **Commit:** `9ffee67549f2a26ef496d931c3af12de7b310304` (2. osa). 1. osa on commit'ides `8b98407` ja `e1c9b45`.
- **Keskkond:** Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Uusi juhuseemneid ei kasutatud.

```powershell
$env:PYTHONPATH = ".deps;."
python -I -S verifier/verify_adaptive_certificate.py certificates/forum_sample/user_nasty_pipeline_lowvar_mid_64_certificate.json
python -I -S verifier/check_verifier_tamper.py
python experiments/lp_mechanism.py
python experiments/lp_user_puzzle.py nasty
```

## 2026-11-30 · Sammu 39 täiendus · Kas hilisemad lauad olid aeglasemad töötajate kulumise tõttu?

**Hüpotees.** Kasutaja tähelepanek: sammus 39 lõppesid esimesed lauad umbes 10 minutiga, hilisemad aga tundidega. Kas töötajaprotsessid aeglustusid korduvkasutusel, näiteks mälu kogunemise tõttu, või olid hilisemad lauad lihtsalt raskemad? Viide: samm 39, tulemused commit'is `52bc916`.

**Metoodika.**

- Eraldi ajamõõtmisi sammude kaupa kirjetes ei ole. Seepärast taastasin töötajate ajakava:
  - `ProcessPoolExecutor` võtab tööd esitamise järjekorras;
  - järjekord tuleb funktsioonist `boards()`: kõigepealt Nasty, seejärel `BOARD_REMOVALS` laua numbri järgi;
  - simulatsioonis on 5 töötajat ja iga töö kestus on kirjelt.
- Taastatud lõpetamisjärjekord pidi kattuma failiga `lp_multi_solution_progress.log`.
- Lisaks:
  - otsisin koodist globaalseid vahemälusid (`lru_cache`, globaalsed muutujad);
  - võtsin jooksu lõpus mõõdetud töötajate mälu (`tasklist`, 16:40).

### Tulemused

- Taastatud lõpetamisjärjekord kattus edenemislogiga kõigi 16 laua puhul.
- **Kõige aeglasem laud, nr 197−0 (5,1 h, 192 ankrut, 8 lahendit), alustas kohe jooksu alguses värske töötajaga.**
- **Korduvkasutatud töötaja ei aeglustunud.**
  - Näide: töötaja 2 tegi järjest lauad 101−20, 284−4, 311−56, 318−34, 318−54 ja 343−68.
  - Tema 96 ankru lauad kestsid 0,20 h ja 0,17 h. Värsketel töötajatel kestsid 96 ankru lauad 0,17–0,27 h.
- **Kestus sõltus suurusest, mitte järjekorrast:**

  | Suurus | Kestus |
  | ---: | --- |
  | 96 ankrut | 0,17–0,27 h |
  | 128 ankrut | 0,51–0,77 h (284−45: 1,55 h) |
  | 192 ankrut | 2,97–5,14 h |

  192 ankrut vajanud lauad (343−42, 343−68, 371−28 ja ilmselt 339−62) olid numbrijärjestuse tõttu nimekirja lõpus. Seepärast nad ka algasid ja lõppesid hiljem.
- **Mälu:** jooksu lõpus oli 4 vaba töötajat, igaüks 78–80 MB. Aktiivne töötaja (339−62, 192 ankru mudel) kasutas 677 MB. Mälu vabanes pärast iga tööd.
- **Vahemälud:** koodis on ainult `paths`-i failiindeks, mis on väike ega kasva.
- **Parandus:** nr 339−62 alustas 2,02 h pärast jooksu algust ja jooksis peatamiseni umbes 4,2 h. Varem ütlesin vestluses „umbes 6 h“, kuid 6 h 10 min oli kogu jooksu, mitte selle laua kestus. README on parandatud.

### Interpretatsioon

- Andmed ei näita töötajate kulumist ega mälu kogunemist. Hilisemate laudade pikem aeg tuleneb sellest, et nimekirja lõpus olid juhuslikult suured, 192 ankrut vajavad lauad.
- Järeldus põhineb ajakava taastamisel ja ühel mälumõõtmisel. Eraldi LP-de aegu ei ole, sest neid ei salvestatud.

### Otsused

- Sammus 41 salvestatakse iga suuruse ja kontrolli aeg eraldi. Lisaks pannakse lauad järjekorda eeldatava raskuse järgi suurimast väiksemani, et pikad tööd ei jääks lõppu.

### Lahtised küsimused

- Kas 192 ankru LP-de aeg tuleb IPM-ist või tõendi range lõtvusega LP-st? Sammu 41 ajamõõtmised näitavad seda.

### Reprodutseeritavus

- Andmed on commit'is `52bc9165d4104829ae35c8b9dd75f6480321dd57`. Ajakava taastati mõne reaga Pythonis (5 töötajat, esitamise järjekord `boards()`, kestused failist `lp_multi_solution.jsonl`). Uusi LP-sid ei jooksutatud.

## 2026-11-30 · 40 · Dispersioon, keskmine, maksimum, nullide sagedus, ühe punkti murdarvulisus ja juhuslik valik

**Hüpotees.** Selgub, kas `var_low` töötab tänu dispersioonile või piisab lihtsamast signaalist.
- Võrdluseks on keskmine, maksimum ja nullide sagedus.
- Lisaks võrdleme ühe LP-punkti murdarvulisusega. Osalise RLT klassikaline valik on kõige murdarvulisemad muutujad ([Sherali ja Lee 1996](https://doi.org/10.1016/0166-218X(95)00060-5)).
- Kava tuli kasutaja kirjanduse eelotsingust (vt sammude 40–45 kava).
- Eelregistreering on commit'is `33871d4` ([kood](experiments/lp_ordering_compare.py)).

Põhimõõdik on P96, s.t mitu lahtist lauda saab tõendi kuni 96 ankruga:
- **H1:** `var_low` ≥ `mean_low` + 3;
- **H2:** `var_low` ≥ `zero_frequency` + 3;
- **H3:** `var_low` ≥ `fractional_single` + 5;
- **H4:** `var_low` ≥ parim juhuslik järjestus + 5.

Otsustusreegel: kui H1 ja H2 mõlemad ebaõnnestuvad, piisab lihtsamast signaalist. Siis tuleks kirjutada „peaaegu nullkandidaadid“, mitte „väike dispersioon“.

**Metoodika.**

- **Valim:** 40 uut lauda Tdoku `forum_hardest_1905_11+` kogust.
  - Read valiti `Random(40).sample` abil ridadest, mida samm 34 ei kasutanud. Kattuvus sammuga 34 on 0.
  - `data.zip` ja kogu räsi kontrolliti.
  - Eeltöötlus oli sama mis sammus 34.
- **Baaspunktid:** iga lahtise laua kohta 128 baasmudeli punkti (Gaussi seemned 0–127). Neist arvutati üheksa järjestust:
  - väärtuspõhised: `var_low`, `mean_low`, `max_low`, `zero_frequency` (osa punkte, kus \(x_i \le 10^{-6}\)) ja `lowvar_mid`;
  - `fractional_single`: \(\lvert x_i-0{,}5\rvert\) seemne 0 punktis;
  - juhuslikud: `random_0..2`.
- **Viigid:** kõigis järjestustes murti viigid sama juhusliku permutatsiooniga (`default_rng(1000)`).
- **Võrdne eelarve:** iga järjestus sai 64, 96 ja 128 ankrut. Kõigi kandidaatide etappi ei olnud.
- **Tõend:** samm 34 test. Iga tõend leiti range lõtvusega duaaliga, pakendati ja kontrolliti standardteegi kontrollijaga.
- **Jooks:** 5 töötajat, muud ei jooksnud.
- **Suitsutest:** enne eelregistreeringut tehti see valimist väljas, sammu 34 real 1814. See on eelregistreeringus kirjas ja tulemustesse ei kuulu.

### Tulemused

[Tulemused](results/step40/lp_ordering_compare.json) · [Edenemine](results/step40/lp_ordering_compare_progress.log)

- **Valim:** 40 lauast lahendas 10 tingimustamine ja 30 läks võrdlusse. Vigu oli 0.
- **Paketid:** valmis 269 paketti ja igaüks läbis jooksu ajal iseseisva kontrolli.
- **Tõendita etapid:** igal etapil, kus väärkaal oli kuni \(10^{-6}\), leiti täpne tõend. Kõik 12 täisarvulist, kuid tõendita etappi olid mudelid, kus tegelik väärkaal oli 33–47.
- **Arvutusaeg:** kokku 7,4 protsessoritundi.

| Järjestus | P64 | P96 | P128 | Mediaanaeg (s) | Jaccard `var_low`-ga, k = 64 / 96 / 128 |
| --- | ---: | ---: | ---: | ---: | --- |
| `var_low` | 13 | **30** | 30 | 61 | – |
| `max_low` | **20** | **30** | 30 | **30** | 0,61 / 0,62 / 0,61 |
| `lowvar_mid` | **20** | 29 | 30 | **30** | 0,34 / 0,50 / 0,60 |
| `mean_low` | 3 | **30** | 30 | 84 | 0,74 / 0,68 / 0,68 |
| `zero_frequency` | 3 | 28 | 30 | 93 | 0,66 / 0,61 / 0,63 |
| `fractional_single` | 2 | 16 | 30 | 122 | 0,08 / 0,19 / 0,34 |
| `random_0` / `1` / `2` | 3 / 2 / 3 | 20 / 23 / 21 | 30 / 29 / 30 | 80–89 | 0,17 / 0,27–0,28 / 0,40 |

- **Hüpoteesid:**
  - **H1 lükati ümber** (30 vs 30).
  - **H2 lükati ümber** (30 vs 28).
  - **H3 leidis kinnitust** (30 vs 16).
  - **H4 leidis kinnitust** (30 vs 23).
- **P96 jäi lae vastu.** Kolm väärtuspõhist järjestust tõestasid 96 ankruga kõik 30 lauda. Samm 34 viitas sellele ette: seal oli `var_low` kõigil 23 laual piisav juba 96 ankruga. Eelregistreerimisel ma seda lage ei arvestanud.
- **Kõrvalmõõdik P64 eristab järjestusi selgelt.** Paariviisilised võrdlused 64 ankru juures:
  - `var_low` vs `mean_low`: 10 võitu, 0 kaotust;
  - `var_low` vs `zero_frequency`: 10 võitu, 0 kaotust;
  - `max_low` vs `var_low`: 8 võitu, 1 kaotus;
  - `lowvar_mid` vs `var_low`: 8 võitu, 1 kaotus;
  - `max_low` vs `lowvar_mid`: 3 võitu, 3 kaotust.
- **Muud näitajad:**
  - Võrdseid skoore oli mediaanina: `max_low` 172, `zero_frequency` 125, `fractional_single` 216, `var_low` 7, `mean_low` 4 (kandidaate keskmiselt 222).
  - Spearmani korrelatsioon \(C_{ii}\)-ga: \(\mu\) 0,77, max 0,74, nullide sagedus 0,67, ühe punkti murdarvulisus −0,26.
  - 128 punkti arvutamine võttis mediaanina 0,9 s.

### Interpretatsioon

- **Eelregistreeritud otsustusreegel käivitus formaalselt, kuid ma ei rakenda seda.** H1 ja H2 ebaõnnestusid ainult seetõttu, et põhimõõdik jäi lae vastu. Reegli eeldus, et lihtsam signaal töötab sama hästi, kehtib ainult 96 ankru juures, kus kõik väärtuspõhised järjestused on niikuinii piisavad.
  - Väiksema eelarve juures on vastupidi: keskmine ja nullide sagedus jäävad juhusliku valiku tasemele (3/30), dispersioon aga mitte (13/30).
  - See on kõrvalmõõdiku põhjal tehtud järeldus. Kinnitamiseks on vaja uut eelregistreeritud katset, kus põhimõõdik on P64.
- **Ainult nullilähedus ei seleta tulemust.** `mean_low` ja `zero_frequency` valivad samuti peamiselt peaaegu alati nulli olevaid kandidaate (Jaccard `var_low`-ga 0,61–0,74). Neist ei piisa siiski 64 ankru juures. Oluline on, millised nullilähedased kandidaadid jõuavad esimese 64 hulka.
- **Maksimum on dispersioonist parem.** `max_low` ja `lowvar_mid` tõestasid 64 ankru juures 20/30 lauda ja nende mediaanaeg oli poole lühem (30 s vs 61 s).
  - `max_low` eelistab kandidaate, mis üheski optimumis suureks ei lähe.
  - Seletuse kohta on ainult hüpotees, mida pole kontrollitud: `zero_frequency` paneb kõik alati nulli olevad kandidaadid juhuslikku järjekorda. `var_low` ja `max_low` eristavad ka harva ja vähesel määral nullist erinevaid kandidaate. Kuna `max_low`-l oli 172 võrdset skoori, on osa selle järjestusest samuti juhuslik.
- **Ühe punkti murdarvulisus on halvem kui juhuslik valik** (P96 16 vs 20–23). Sammu 31a järgi oli kõige ebakindlamate valik samuti halb. Klassikaline osalise RLT valik ei sobi siin ankrute järjestamiseks.
- **Ulatus:** 30 lauda ühest kogust, üks viikide murdmise permutatsioon ja üks skautimisseeme.

### Otsused

- Artiklis ei kirjutata „piisab nullilähedastest kandidaatidest“. Kõrvalmõõdik näitab, et mitme punkti statistika (dispersioon või maksimum) on oluline.
- Järgmine samm on kinnitav katse:
  - põhimõõdik P64;
  - uus valim;
  - võrreldakse `max_low`, `lowvar_mid` ja `var_low`;
  - mitu viikide murdmise seemet;
  - lisaks `max_low` ilma juhusliku viikide murdmiseta (viigid `var_low` järgi).

  Selle katse koht kava järjekorras (enne või pärast sammu 41) tuleb kasutajaga kokku leppida.

### Lahtised küsimused

- Kas `max_low` eelis püsib uuel valimil, P64 põhimõõdikuna?
- Milline osa `max_low` järjestusest tuleb viikide juhuslikust murdmisest?
- Miks jääb `zero_frequency` 64 ankru juures alla, kuigi ta valib samuti nullilähedasi kandidaate? Kontrollida tuleks, kas määrav on 128-st punktist väheste nullist erinevate väärtuste suurus.

### Reprodutseeritavus

- **Commit'id:**
  - `33871d43164b62712cf474452c9a188547b84237`: eelregistreering ja kood;
  - `547ffc725bb76d6ab44e341f19809ccc2a11b379`: tulemused.
- **Paketid:** kaust `certificates/forum_sample/step40/`, Gitist väljas.
- **Keskkond:** Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0, i7-13700K, 5 töötajat.
- **Seemned:**
  - valim `Random(40)`, välja jäeti sammu 34 `Random(34)` read;
  - baaspunktid `default_rng(0..127)`;
  - viigid `default_rng(1000)`;
  - juhuslikud järjestused `default_rng(0..2)`;
  - skautimine `Random(0)`.
- **Andmed:** sammu 16 `data.zip` (SHA-256 `9be0601c…`) asub Gitist väljas.

```powershell
$env:PYTHONPATH = ".deps;."
python experiments/lp_ordering_compare.py --zip <tee>\data.zip
```

## 2026-11-30 · 40b · Kinnitav katse 64 ankru juures: `max_low`, `lowvar_mid` ja `var_low`

**Hüpotees.** Sammu 40 põhimõõdik jäi lae vastu. Kõrvalmõõdik P64 viitas sellele, et `max_low` ja `lowvar_mid` on `var_low`-st paremad: mõlemad 20/30 vs 13/30, paarides 8 võitu ja 1 kaotus. Kasutaja valis järgmiseks kinnitava katse, kus P64 on põhimõõdik. Eelregistreering on commit'is `371576c` ([kood](experiments/lp_ordering_confirm.py)). Kontrollisime, kas tulemus kordub uuel valimil, kui `var_low`-ga võrreldakse paariviisiliselt, kasutades täpset ühepoolset märgitesti (p < 0,05):

- **H1:** `max_low_t0` on parem;
- **H2:** `lowvar_mid` on parem;
- **H3:** `max_low` kõigi kolme viigimurdmisega (t0, t1, t2) on parem;
- **H4:** `max_var` (maksimum, viigid dispersiooni järgi) on parem.

Otsustusreegel: kui H1 ja H3 kehtivad, saab vaikejärjestuseks `max_low`. Muidu jäävad `var_low` ja `lowvar_mid`.

**Metoodika.**

- **Valim:** 60 uut `forum_hardest_1905_11+` lauda.
  - Read valiti `Random(41)` abil. Ridu, mida kasutasid samm 34 ja samm 40, ei kasutatud. Kattuvus mõlemaga on 0.
  - Eeltöötlus oli sama mis sammus 34.
- **Baaspunktid:** samad 128 punkti nagu sammudes 33–40.
- **Järjestused:** `var_low`, `lowvar_mid`, `max_low_t0..t2` (viigid `default_rng(1000..1002)`), `max_var` ja `random_0`.
- **Tõend:** sammu 40 `prove()` funktsioon muutmata kujul, suurused 64 ja 96.
- **Jooks:** 5 töötajat.
- **Suitsutest:** enne eelregistreeringut tehti valimist väljas, sammu 40 real 3890. See kordas sammu 40 tulemust. Paketid kustutati.
- **Kõrvaline koormus:** umbes 20:20-st kuni jooksu lõpuni (21:03) jooksis masinas kasutaja mäng (Worms). See mõjutas ainult aegu. Kõik LP-d jäid kaugele alla 3600 s piiri ja tõendid kontrolliti täpselt.

### Tulemused

[Tulemused](results/step40/lp_ordering_confirm.json) · [Edenemine](results/step40/lp_ordering_confirm_progress.log)

- **Valim:** 60 lauast 12 lahendas eeltöötlus (tingimustamine) ja 48 läks võrdlusse. Vigu oli 0.
- **Paketid:** valmis 320 paketti, igaüks läbis jooksu ajal kontrolli.
- **Tõendita etapid:** igas etapis, kus väärkaal oli kuni \(10^{-6}\), leiti täpne tõend.
- **Arvutusaeg:** 6,6 protsessoritundi.

| Järjestus | P64 (48-st) | P96 | Paaris vs `var_low` (võidud / kaotused) | p (ühepoolne) |
| --- | ---: | ---: | --- | ---: |
| `lowvar_mid` | **24** | 48 | **15 / 3** | **0,004** |
| `max_low_t2` | 19 | 48 | 9 / 2 | 0,033 |
| `max_low_t0` | 18 | 47 | 8 / 2 | 0,055 |
| `max_var` | 18 | 48 | 8 / 2 | 0,055 |
| `max_low_t1` | 17 | 48 | 7 / 2 | 0,090 |
| `var_low` | 12 | 48 | – | – |
| `random_0` | 2 | 33 | – | – |

- **Hüpoteesid:**
  - **H2 leidis kinnitust** (p = 0,004).
  - **H1 lükati ümber** (p = 0,055).
  - **H3 lükati ümber**: t1 korral p = 0,090.
  - **H4 lükati ümber** (p = 0,055).
- **Kirjeldavad tulemused:**
  - `max_low_t0` vs `lowvar_mid`: 4 võitu, 10 kaotust.
  - Viigimurdmine ei muutnud `max_low` esimest 64 ankrut: t0 ja t1 ankruhulkade Jaccardi mediaan oli 1,0.
  - Ühelgi laual ei olnud kandidaati, mille maksimum oleks kuni \(10^{-6}\). Võrdsed maksimumid on kõrgematel väärtustel.
  - Jaccard 64 ankru juures `var_low`-ga: `max_low` 0,62, `lowvar_mid` 0,27, juhuslik 0,16.
- **Ajad:** mediaanaeg järjestuse kohta oli 79–91 s, sammus 40 oli see 30–122 s. Ajad ei ole võrreldavad, sest osa jooksust toimus kõrvalise koormuse all ja valim oli erinev.

### Interpretatsioon

- **`lowvar_mid` on `var_low`-st usaldusväärselt parem.** Seda näitab nüüd kolm sõltumatut valimit:
  - samm 33: 64 juures 5/5 laual parem või võrdne;
  - samm 40: 20 vs 13;
  - samm 40b: 24 vs 12, p = 0,004.

  `lowvar_mid` valib kõigepealt väikese dispersiooniga kandidaadid, mille keskmine on 0,1 ja 0,9 vahel. Selle ankrute hulk kattub `var_low`-ga vähe (Jaccard 0,27), kuid täiendab seda. Sammu 33 algne kasutaja mõte, et kõige huvitavamad on stabiilselt murdarvulised kandidaadid, sai sellega kinnitust.
- **`max_low` eelis on tõenäoliselt olemas, kuid väiksem kui sammus 40 paistis.** Kõik neli `max` varianti olid suunalt paremad (17–19 vs 12), kuid kolm neljast jäi p = 0,05 piirist üle. Sammu 40 tulemus oli osaliselt valimi juhus (regressioon keskmisele). Pärast ühe hüpoteesi kinnitamist ma eeltingimusi ei muuda.
- **Viigimurdmine ei seleta `max_low`-d**, sest esimesed 64 ankrut ei sõltunud sellest.
- **Ulatus:** üks kogu (`forum_hardest_1905_11+`), üks skautimisseeme ja 9 × 9 lauad.

### Otsused

- Eelregistreeritud reegli järgi jääb `max_low` vaikejärjestuseks võtmata.
- Toru vaikejärjestuseks saab `lowvar_mid` (H2 kinnitus koos sammudega 33 ja 40). `var_low` jääb võrdluseks, sest sellega on tõestatud kõik varasemad tulemused.
- README-s kirjeldatakse valikureeglit edaspidi nii: „väike dispersioon ja stabiilselt murdarvulised kandidaadid ees“.

### Lahtised küsimused

- Kas `lowvar_mid` ja `max_low` kombinatsioon (stabiilselt murdarvulised kandidaadid ees, seejärel väikseim maksimum) on veel parem? Seda tuleks katsetada eraldi eelregistreeringuga.
- Miks aitavad stabiilselt murdarvulised ankrud? Sammu 35 rollijaotuse järgi on väikese dispersiooniga ankrud piirajad. Murdarvulised ankrud võivad olla kohad, kus tõend vajab laiendamist (M2).

### Reprodutseeritavus

- **Commit'id:**
  - `371576c929fe5af780a3a8bc12cd39dba5858432`: eelregistreering ja kood;
  - `8e052d1de7fd214b08e1d4a0c95fc92f5b65504c`: tulemused.
- **Paketid:** kaust `certificates/forum_sample/step40b/`, Gitist väljas.
- **Keskkond:** sama mis sammus 40. Alates umbes 20:20-st jooksis paralleelselt mäng.
- **Seemned:**
  - valim `Random(41)`, välja jäeti sammude 34 ja 40 valimid;
  - baaspunktid `default_rng(0..127)`;
  - viigid `default_rng(1000..1002)`;
  - juhuslik järjestus `default_rng(0)`;
  - skautimine `Random(0)`.

```powershell
$env:PYTHONPATH = ".deps;."
python experiments/lp_ordering_confirm.py --zip <tee>\data.zip
```

## 2026-11-30 · 40c · Seotud kandidaadipaarid ja ankrueelarve

**Hüpotees.** Kasutaja tõi Kryptos K4 kõrvaluuringust kaks ideed. Esiteks tasub otsida kandidaatidevahelisi seoseid, mis on määratud, kuigi kumbki kandidaat eraldi pole määratud. Teiseks võivad mõned ankrud olla teiste kaudu tuletatavad (K2 „neljas ankur“). Meie tõstmises lisab ankur `a` ainult read „`x_a` × grupi võrrand“. Seetõttu ei tee seos `x_a + x_b = 1` ankru `a` ridu ankru `b` ridade lineaarkombinatsiooniks ja liiasus jääb empiiriliseks küsimuseks ([kood](sudoku_lp/lp_experiment_adaptive_9x9.py)). Sellisel seosel on aga otsene mõju järjestustele: kui `x_a ± x_b` on baaspolütoobil konstantne, on `C_aa = C_bb` täpselt. Siis paneb `var_low` paari kõrvuti, `max_low` aga võtab komplementaarsest paarist ühe. Kontrollisime, kas `max_low` eelis sammudes 40 ja 40b tuleb osalt sellest, et `var_low` kulutab eelarvet seotud paaridele. Eelregistreering on commit'is `59a673c` ([kood](experiments/lp_anchor_relations.py)).

- **Mõõdik W64:** mitu järjestuse esimesest 64 ankrust on konstantsed või seotud mõne varasema ankruga.
- **H1 (eeldus):** W64(`var_low`) > W64(`max_low`), märgitest, p < 0,05.
- **H2 (mehhanism):** laudadel, kus `var_low` tõestab 64 ankruga, on W64(`var_low`) väiksem kui teistel (Mann–Whitney, ühepoolne, p < 0,05).

Otsustusreegel:

- H1 ja H2 kehtivad → eelregistreerida järjestus, mis jätab seotud ankrud vahele (40d);
- ainult H1 kehtib → paarid on olemas, kuid tulemust ei seleta; jätkata ankrute ablatsiooniga (40c (c));
- H1 ei kehti → paaride seletus lükatakse ümber.

**Metoodika.**

- **Andmed:** sammu 40 30 ja sammu 40b 48 lahtist lauda, kokku 78, koos salvestatud tõendisuurustega. Uut valimit ega uusi tõendeid ei tehtud.
- **Taastamine:** iga laua eeltöötlus, 128 baaspunkti ja järjestused arvutati uuesti nende sammude koodiga. Arvutatud diagnostika pidi võrduma salvestatuga.
- **Seosed, täpselt:** grupivõrrandite 0/1 maatriksi `A` redutseeritud astmekuju arvutati ratsionaalarvudes ja sellest nullruumi baas `N`.
  - `x_a − x_b` on konstantne ⇔ `N[a] = N[b]`.
  - `x_a + x_b` on konstantne ⇔ `N[a] = −N[b]`.
  - `x_a` on konstantne ⇔ `N[a] = 0`.
  - Summaseos on „lokaalne“, kui `{a, b}` on ise grupp (üksuses on alles kaks kandidaati), muidu „tuletatud“.
- **Suitsutest:** enne eelregistreeringut tehti valimist väljas, sammu 34 real 1814.
  - Täpne ja numbriline aste olid mõlemad 153.
  - Kõik 22 seost on reaväljas ja 128 punktil konstantsed.
  - 600 juhuslikku sidumata paari reaväljas ei ole.

### Tulemused

[Tulemused](results/step40/lp_anchor_relations.json)

- **Taastamine:** kõik 78 lauda taastati täpselt. Kahel laual (40: rida 48306, 40b: rida 9838) oli üks kandidaat, mille maksimum oli kuni \(10^{-6}\). Seal võivad olla ka seosed, mida see meetod ei näe.
- **Seosed:**
  - lokaalseid summaseoseid oli 1089, neid oli kõigil 78 laual;
  - tuletatud summaseoseid oli 40, neid oli 16 laual;
  - vaheseoseid `x_a = x_b` oli 443, neid oli 76 laual;
  - konstantseid kandidaate polnud.
  - Konstandid olid alati `sum = 1` või `diff = 0`.
- **Keskmine W64 järjestuste kaupa:**

  | Järjestus | W64 |
  | --- | ---: |
  | `fractional_single` | 5,3 |
  | `lowvar_mid` | 3,2 |
  | juhuslik | 1,6–1,7 |
  | `var_low` | 1,45 |
  | `max_low` (samm 40) | 1,23 |
  | `mean_low`, `zero_frequency` | 0,7 |
  | `max_low_t0..t2`, `max_var` (samm 40b) | 0,56–0,58 |

- **H1 leidis kinnitust:** `var_low` kulutas seotud paaridele rohkem ankruid kui `max_low` 32 laual ja vähem 8 laual, p = 9·10⁻⁵.
- **H2 lükati ümber, ja vastupidises suunas:**

  | Järjestus | Laud tõestati 64 ankruga | Ei tõestatud | p („väiksem“) |
  | --- | --- | --- | ---: |
  | `var_low` | 2,44 (n = 25) | 0,98 (n = 53) | 0,99 |
  | `lowvar_mid` | 3,75 | 2,50 | 0,98 |
  | `max_low` | 1,16 | 0,50 | 0,99 |

- **Kõrvalanalüüs (eelregistreerimata, uuriv):**
  - W64(`var_low`) Spearman kandidaatide arvuga: −0,16.
  - Laudadel, mille `var_low` tõestas, oli lokaalseid summaseoseid keskmiselt 15,6, teistel 13,2 (Mann–Whitney „suurem“ p = 0,02).
  - `lowvar_mid` puhul seda vahet ei olnud (14,1 vs 13,8).
- **Arvutusaeg:** umbes 4 minutit, üks protsess. Täpne algebra võttis laua kohta umbes 0,02 s.

### Interpretatsioon

- **Seotud paarid on olemas ja `var_low` võtab neid rohkem kui `max_low`.** Need on peamiselt kahe kandidaadiga üksused ja nende ahelad. Tuletatud, mittelokaalseid summaseoseid on harva (40 seost 78 laua peale).
- **Paarid ei seleta `max_low` eelist.** Kui seotud ankrud oleksid raisatud eelarve, peaks neid tõestatud laudadel olema vähem. Kõigis kolmes järjestuses on neid aga rohkem. Ka parim järjestus `lowvar_mid` kulutab neile kõige rohkem (3,2). Seega ei ole „seotud ankrud on raisk“ tõene, vähemalt mitte selle mõõdiku järgi.
- **Vastupidist suunda ei saa siiski lugeda põhjuseks.** Kõrvalanalüüs viitab segavale tegurile: rohkemate kahe kandidaadiga üksustega lauad näivad `var_low` jaoks kergemad olevat. Kas paaride mõlema liikme ankurdamine ise aitab, näiteks kahe kandidaadi juhtumi täieliku tükeldusena, jääb lahtiseks.
- **Ulatus:** arvestati ainult paariseoseid kujul `x_a ± x_b = c`. Üldisemaid lineaarseid sõltuvusi ja ankrute ridade tegelikku liiasust tõstetud mudelis ei mõõdetud.

### Otsused

- Eelregistreeritud reegli järgi (H1 kehtib, H2 ei kehti) samm 40d jääb ära, s.t paaride vahelejätmisega järjestust ei katsetata. Andmed viitavad pigem sellele, et see teeks olukorra halvemaks.
- Kasutaja idee 2 jätkub otse: ankrute ablatsioon (40c (c)). Olemasolevatest 64 ankru tõenditest eemaldatakse ankruid ahnelt ja vaadatakse, milline on minimaalne piisav hulk ja millised ankrud osutuvad liiaseks. Tegemist on LP-tööga, seega eraldi eelregistreering.

### Lahtised küsimused

- Kas seotud paari mõlema liikme ankurdamine aitab tõendit (paari tükeldus) või on see ainult laua struktuuri tunnus? Kontrollida saab ablatsiooniga.
- Milline osa 64 ankrust on tõendi jaoks tegelikult vajalik ja kas see on seletatav algebraliselt?
- Kas lokaalsete summaseoste arv ennustab vajalikku ankrute arvu (kasutaja punkt 4)? Kõrvalanalüüsi p = 0,02 on uuriv ja vajab kinnitamist uutel laudadel.

### Reprodutseeritavus

- **Commit'id:**
  - `59a673cabb77705786364a5d815822877a4dfa04`: eelregistreering ja kood;
  - `cc9ded44058f7b82db0c8ac3a628024e1a25cc6d`: tulemused.
- **Keskkond:** sama mis sammus 40. Paralleelselt muud ei jooksnud.
- **Seemned:** sammude 40 ja 40b seemned, baaspunktid `default_rng(0..127)`. Uut juhuslikkust ei ole.
- **Kõrvalanalüüs:** tehti tulemuste JSON-ist mõne reaga Pythonis (`scipy.stats.mannwhitneyu`).

```powershell
$env:PYTHONPATH = ".deps;."
python experiments/lp_anchor_relations.py
```

## 2026-12-01 · 40c (c) · Ankrute ablatsioon: kui palju 64 ankrust tõend tegelikult vajab?

**Hüpotees.** Kasutaja punkt 2 Kryptose K2 katsest: seal oli neljas ankur teiste kaudu algebraliselt taastatav. Kas `lowvar_mid` 64 ankru tõenditest saab ankruid eemaldada ilma tõendit kaotamata ja kas eemaldatavad ankrud on just sammu 40c seotud paaride liikmed? Eelregistreering on commit'is `cb8fb05` ([kood](experiments/lp_anchor_ablation.py)), veaparandus commit'is `39c2c11` (vt allpool).

- **H1:** eemaldatud ankrute mediaan on ≥ 8.
- **H1b** (lisatud pärast suitsutesti, mis eemaldas 40, enne valimi tulemusi): alles jäänud hulga mediaan on ≤ 32.
- **H2:** seotud ja sidumata ankrute eemaldamise määr erineb (kahepoolne märgitest, p < 0,05), suund raporteeritakse.
- **H3:** iga lõplik hulk saab kontrollitud täpse tõendi.

Otsustusreegel: H1 → ankrueelarves on varu ja järgmised sammud vaatavad, mis on alles jäänud hulgal ühist. H2 seotud ankrute kasuks → K2 pilt kehtib ja paaride vahelejätmisega järjestus väärib eraldi eelregistreeritud katset. H2 vastupidi → seotud ankrud kannavad tõendit.

**Metoodika.**

- **Andmed:** sammude 40 ja 40b lauad, mille `lowvar_mid` tõestas 64 ankruga (20 + 24 = 44). Eeltöötlus, baaspunktid ja järjestus arvutati uuesti ning salvestatud diagnostika pidi taastuma.
- **Ablatsioon:** algul 64 esimest ankrut. Kontroll on sammude 34–40 ühesus-LP: väärkaal ≤ \(10^{-6}\). Ankruid prooviti eemaldada pöördjärjekorras (64. ankur esimesena) üks kord läbi. Kui kontroll kehtis ka ilma ankruta, jäeti see välja. Tulemus on minimaalne ainult selle järjekorra suhtes, mitte tõeline miinimum.
- **Tõend:** lõplik hulk tõestati sammu 40 `prove()`-ga täpselt ja kontrolliti standardteegi kontrollijaga.
- **Seotud ankur:** ankur, mille sammu 40c klassis on veel mõni algse 64 hulga ankur.
- **Jooks:** 5 töötajat, muud ei jooksnud.
- **Viga ja parandus:** esimeses jooksus katkesid 15 sammu 40 lauda kohe taastamiskontrolli tõttu. Põhjus: `job()` muutis lõpliku tõendi jaoks `step40.SIZES` väärtust ja sama töötaja järgmise sammu 40 laua diagnostika arvutati vale suurustega. Kontroll töötas õigesti, ükski laud ei läinud valesti läbi. Parandus (`39c2c11`) taastab iga töö alguses `SIZES = (64, 96, 128)`. Jätkamisloogika jooksutas uuesti ainult need 15 lauda. Analüüs ei muutunud.
- **Suitsutest:** valimist väljas, sammu 34 real 1814: 64-st jäi alles 24, kõik 4 seotud paari eemaldati, täpne tõend kontrolliti.

### Tulemused

[Tulemused](results/step40/lp_anchor_ablation.json) · [Edenemine](results/step40/lp_anchor_ablation_progress.log)

- **Valim:** 44/44 lauda, vigu 0, kontrolli-LP vigu 0. Kontrolli mediaanaeg oli 2,6 s, laua kohta 2–14 min.
- **H3 leidis kinnitust:** iga lõpliku hulga täpne tõend kontrolliti.
- **H1 leidis kinnitust:** eemaldati mediaanina 19,5 ankrut (vahemik 6–51).
- **H1b lükati ümber:** alles jäi mediaanina 44,5 ankrut. Jaotus on kahetipuline: 11 laual piisas 13–25 ankrust, 22 laual jäi alles 45–58.
- **H2 leidis kinnitust, seotud ankrute kasuks:**
  - seotud ankrutest eemaldati keskmiselt 65 %, sidumata ankrutest 37 %;
  - laudade kaupa oli seotud ankrute määr suurem 34 ja väiksem 7 laual, p = 2,5·10⁻⁵;
  - kõigi ankrute peale kokku: seotud 69 % (n = 292), sidumata 34 % (n = 2524).
- **Järjekorra mõju kontroll** (kirjeldav): pöördjärjekord eelistab eemaldada järjestuse lõpust. Seotud ankrute keskmine koht oli 34,2, sidumata ankrutel 31,2. Seotud ankrute eemaldamise määr oli kõrgem igas järjestuse veerandis:

  | Kohad | Seotud | Sidumata |
  | --- | ---: | ---: |
  | 0–15 | 0,63 | 0,17 |
  | 16–31 | 0,55 | 0,21 |
  | 32–47 | 0,74 | 0,32 |
  | 48–63 | 0,83 | 0,68 |

- **Paaride kaupa** (215 paari, mille mõlemad liikmed olid algses hulgas): mõlemad eemaldati 118, üks eemaldati 85, kumbagi ei eemaldatud 12 korral.
- **Eemaldatud vs alles jäänud** (kirjeldav): μ 0,24 vs 0,19, \(C_{ii}\) 0,048 vs 0,043. Kõik 64 ankrut olid kõigil laudadel μ vahemikus [0,1; 0,9].
- **Uuriv kõrvalvaade** (37 lauda, enne korduse lõppu, eelregistreerimata): alles jäänud ankrute arv langes lokaalsete summaseoste arvuga (Spearman −0,39, p = 0,02) ja järjestuste arvuga, mis laua 64 ankruga tõestasid (−0,48, p = 0,002). Laua suurusega seos puudus. Seda kontrollib samm 40d uutel laudadel.

### Interpretatsioon

- **Ankrueelarves on varu, kuid harva väga suur.** Pooltel laudadel piisab umbes 45 ankrust 64-st. Väike osa laudu tuleb toime 13–25 ankruga. Need on lauad, mida peaaegu kõik järjestused tõestavad.
- **Seotud ankrud on sagedamini liiased.** See on K2 pildi suund: kui kahe kandidaadi väärtused on lineaarselt seotud, kannab teine ankur vähem uut infot. Pilt pole siiski puhas „üks paarist on tuletatav“: sagedamini eemaldati paari mõlemad liikmed (118 vs 85). Seotud ankrud on seega pigem üldiselt vähem vajalikud, mitte ainult teineteise koopiad.
- **Vastuolu sammuga 40c näib lahenevat.** Sammus 40c oli tõestatud laudadel rohkem seotud ankruid. Kui seotud ankrud on enamasti liiased ja rikkad kahe kandidaadiga üksuste poolest lauad on kerged, sobivad mõlemad tulemused kokku: seotud ankrud on kerge laua tunnus, mitte tõendi põhjus.
- **Ulatus:** üks pöördjärjekord, üks järjestus (`lowvar_mid`), üks kogu. Tõeline minimaalne hulk võib olla väiksem.

### Otsused

- Eelregistreeritud reegli järgi:
  - H1 → järgmised sammud vaatavad, mis on alles jäänud hulgal ühist (seos grupiankrute sammuga 42);
  - H2 seotud ankrute kasuks → paaride vahelejätmisega järjestus väärib eraldi eelregistreeritud katset. See tühistab sammu 40c otsuse jätta 40d ära. Selle katse nimi on nüüd 40e, sest 40d on juba ennustajate kinnitus.
- Seotud ankrute eemaldamine üksi ei vabasta palju: keskmiselt 3,2 ankrut 64-st (samm 40c). Suurema võidu annaks alles jäänud hulga struktuuri mõistmine.

### Lahtised küsimused

- Milline on tõeline minimaalne hulk? Kas teine eemaldamisjärjekord (näiteks juhuslik) annab väiksema?
- Mis on 13–25 ankruga piisavatel hulkadel ühist (paiknemine laual, üksused, rollid sammu 35 mõttes)?
- Kas paaride vahelejätmisega `lowvar_mid` tõestab 64 ankruga rohkem laudu (40e)?

### Reprodutseeritavus

- **Commit'id:**
  - `cb8fb05636cd8db2b185fb777b64c7de11ed3172`: eelregistreering ja kood;
  - `39c2c11c5474cccda81dbb80451103770fbba4ed`: veaparandus (`SIZES` taastamine);
  - `a08a548b813c6e2daa20b94962d364ae9efcdcf0`: tulemused.
- **Paketid:** kaust `certificates/forum_sample/step40c/`, Gitist väljas.
- **Seemned:** sammude 40 ja 40b seemned, uut juhuslikkust ei ole.

```powershell
$env:PYTHONPATH = ".deps;."
python experiments/lp_anchor_ablation.py
```

## 2026-12-01 · Öine järjekord: eelregistreeringud ja hoiuvalimi lukustus

Kolm katset (40d, 41a, 41b) eelregistreeriti enne jooksu. Skriptide SHA-256 ja kellaaeg (2026-12-01T00:44:20+02:00) on failis `docs/preregistration_hashes.txt`. Git-commit tehti alles hommikul, sest öösel järelevalveta commit'e ei tehtud. Enne commit'i `43e131cb1f775f1d10591fd267e73d3d565ceb2e` arvutati räsid uuesti ja kõik kattusid, seega skripte ja hoiuvalimit pärast jooksu ei muudetud.

**Hoiuvalim:** fail `data/holdout_forum_hardest_1905.json`, 100 rida kogust `puzzles4_forum_hardest_1905` (seeme 2026). Välja on jäetud kõik `puzzles5` mõistatused. Hoiuvalimit ei vaadata enne lõppväiteid.

## 2026-12-01 · 40d · Kas sammu 40c (c) ennustajad kehtivad uutel laudadel?

**Hüpotees.** Sammu 40c (c) uuriv kõrvalvaade leidis, et alles jäänud ankrute arv on väiksem laudadel, kus on rohkem lokaalseid summaseoseid (Spearman −0,39) ja kus rohkem järjestusi tõestab 64 ankruga (−0,48). Need tulemused leiti pärast andmete nägemist, seega kontrollime neid uutel laudadel. Kood: [lp_predictor_confirm.py](experiments/lp_predictor_confirm.py), eelregistreering `43e131cb1f775f1d10591fd267e73d3d565ceb2e`.

- **H1:** Spearman(lokaalsed summaseosed, alles jäänud) < 0.
- **H2:** Spearman(64 ankruga tõestavate järjestuste arv, alles jäänud) < 0.
- **H3:** laudadel, mille `lowvar_mid` tõestab 64 ankruga, on lokaalseid summaseoseid rohkem (Mann–Whitney, ühepoolne).

**Metoodika.**

- **Andmed:** 60 rida kogust `forum_hardest_1905`, valitud seemnega `Random(42)`. Sammude 34, 40 ja 40b read on välja jäetud.
- **Igal laual:**
  - `var_low`, `lowvar_mid` ja `max_low_t0` tõestuskatse 64 ankruga;
  - sammu 40c paariseosed;
  - kui `lowvar_mid` tõestas, siis sammu 40c (c) ablatsioon ja lõpliku hulga täpne tõend.
- **Jooks:** 5 töötajat, 00:44–02:39.
- **Suitsutest:** valimist väljas, sammu 34 real 1814: alles jäi 24, tõend kontrollitud.

### Tulemused

[Tulemused](results/step40/lp_predictor_confirm.json)

- **Valim:** 60 lauda, vigu 0. 13 lauda lahenes tingimuslikul eeltöötlusel, analüüsiti 47.
- **Tõestas 64 ankruga** (47-st):

  | Järjestus | Tõestatud |
  | --- | ---: |
  | `var_low` | 15 |
  | `lowvar_mid` | 24 |
  | `max_low_t0` | 20 |

  Paarikaupa:
  - `lowvar_mid` vs `var_low`: 10 lauda ainult esimesel, 1 ainult teisel, p = 0,006;
  - `lowvar_mid` vs `max_low_t0`: 7 vs 3, p = 0,17.

  See on sõltumatu kordus sammu 40b valikule.
- **Ablatsioon** (24 lauda):
  - alles jäi 10–57 ankrut, mediaan 38;
  - 22 lõplikku hulka said täpse tõendi;
  - 2 hulka (read 18078 ja 27729, alles 25 ja 37) jäid ilma täpse tõendita: range lõtkuga duaal andis oleku `Unknown` ja ratsionaliseerimine ebaõnnestus.

  Ka need kaks hulka läbisid numbrilise kontrolli. Rida 27729 vajas ablatsiooniks 5572 s.
- **H1 lükati ümber:** ρ = −0,02, p = 0,46 (n = 24).
- **H2 leidis kinnitust:** ρ = −0,41, p = 0,022 (n = 24).
- **H3 lükati ümber:**
  - `lowvar_mid` tõestatud laudadel oli lokaalseid summaseoseid keskmiselt 13,75, ülejäänutel 13,57, p = 0,60;
  - `var_low` jaotuses (kirjeldav) 13,8 vs 13,6.

### Interpretatsioon

- **Lokaalsete summaseoste arv ei ennusta midagi.** Sammu 40c (c) seos (−0,39) ja sammu 40c `var_low` erinevus (15,6 vs 13,2) ei kordunud. Need olid tõenäoliselt juhus või sõltusid valimist. Seega tuleb maha võtta ka sammu 40c (c) tõlgendus „kahe kandidaadiga üksuste poolest rikkad lauad on kerged“.
- **Kordub ainult üldine „kerguse“ tunnus:** lauad, mida tõestab rohkem järjestusi, vajavad vähem ankruid. See on peaaegu tautoloogiline (mõlemad mõõdavad laua kergust) ega selgita põhjust.
- **`lowvar_mid` eelis `var_low` ees kordus uutel laudadel** (24 vs 15). Vaikimisi järjestuse valik püsib.
- **Kaks lõplikku hulka jäid ilma täpse tõendita.** Põhjus on tõendi koostamine piiri lähedal, mitte vale tulemus. Siiski ei tohi neid lugeda tõestatuks.

### Otsused

- Paariseosed kui lihtne ennustaja langevad ära. Sammu 40e (paaride vahelejätmisega järjestus) põhjendus jääb alles sammu 40c (c) H2 põhjal: seotud ankrud on sagedamini liiased. Kasu on siiski väike, keskmiselt 3,2 ankrut.
- Ablatsiooni kaks täpse tõendita hulka märgitakse eraldi. Need lähevad hiljem tõendi ehitajasse uuesti suurema kastiga.

### Lahtised küsimused

- Mis ennustab laua kergust peale tautoloogiliste tunnuste?
- Miks andis range lõtkuga duaal ridadel 18078 ja 27729 oleku `Unknown`?

### Reprodutseeritavus

- **Commit'id:** `43e131cb1f775f1d10591fd267e73d3d565ceb2e` (eelregistreering, kood), `e68228ec6e6c1362047ca30e42cadc514c50505f` (tulemused).
- **Seeme:** `Random(42)` valimi jaoks, muud juhuslikkust pole.
- **Paketid:** `certificates/forum_sample/step40d/`, Gitist väljas.

```powershell
$env:PYTHONPATH = ".deps;."
python experiments/lp_predictor_confirm.py
```

## 2026-12-01 · 41a · Sammu 39 kolm lõpetamata lauda ajamõõtmisega

**Hüpotees.** Sammu 39 kolm lauda jäid lõpetamata aja või LP piirangu tõttu. Kas 5 h eelarve lauale (sertifikaadid kaasa arvatud) ja varajane peatus esimese murdarvulise valimipunkti juures toovad nad lõpuni? Kood: [lp_multi_solution_timed.py](experiments/lp_multi_solution_timed.py).

- **H1:** vähemalt 2 lauda 3-st jõuavad numbrilise kuju P = conv(S) ja võrdluse arvuni.
- **H2:** ükski tõestatud arv ei erine võrdluse arvust.

**Metoodika.** Meetod on sama mis sammus 39 (`var_low`, suurused 64, 96, 128, 192, kõik). Lisatud:

- iga LP aja mõõtmine;
- varajane peatus;
- tipu duplikaadi parandus;
- 5 h eelarve;
- 3 töötajat; samal ajal jooksis 41b ühe protsessiga.

Kestus 02:39–05:33.

### Tulemused

[Tulemused](results/step41/lp_multi_solution_timed.json) · [Edenemine](results/step41/lp_multi_solution_timed_progress.log)

| Laud | Tulemus | Aeg | 192 ankrut: valim / kontroll | Sertifikaadid |
| --- | --- | ---: | --- | --- |
| #339−62 | **COUNT(6) tõestatud**, võrdlus 6 | 10406 s | 1550 s / 2152 s (11 LP, aeglaseim 759 s) | 11/11, duaalid 6255 s |
| #257−68 | **COUNT(4) tõestatud**, võrdlus 4 | 7877 s | 2617 s / 2171 s (5 LP, aeglaseim 1454 s) | 5/5, duaalid 2690 s |
| #219−59 | viga: simpleksi varulahendus jõudis 3600 s LP piirini | 7549 s | – | – |

- **H1 leidis kinnitust** (2/3).
- **H2 leidis kinnitust:** erinevaid arve ei olnud.
- **Laud #219−59:** 64 ankrut oli murdarvuline 4 s-ga. Järgmisel suurusel ebaõnnestus IPM ja simpleksi varulahendus katkes 3600 s piiril. See on sama koht, kus samm 39 peatus.
- **Duplikaattippe** ei tulnud ette.
- **Aja jaotus:**
  - 64–128 ankrut võttis kokku alla 6 min;
  - 192 ankru juures jagunes aeg umbes võrdselt valimi-LP-de, kontroll-LP-de ja range lõtkuga duaalide vahel;
  - #339−62 puhul olid sertifikaadid (6255 s) suurim osa.

### Interpretatsioon

- **Kahe sammus 39 lõpetamata laua arv on nüüd täpselt tõestatud.** Sammu 39 piirang oli ajapiir, mitte meetod.
- **Kitsaskoht on 192 ankru juures** kahes kohas: aeglaseimad üksikud kontroll-LP-d (kuni 24 min) ja range lõtkuga duaalid (keskmiselt 9–10 min). Vastus sammu 39 lisa lahtisele küsimusele: kumbki ei domineeri üksi.
- **#219−59 numbriline probleem on reprodutseeritav.** Seda ei lahenda ainult suurem eelarve.

### Otsused

- Mitme lahendusega laudade COUNT-tõendite eksport ja kontrollija laiendamine muutub kiireloomulisemaks: nüüd on 2 lisalauda, mida eksportida.
- Laua #219−59 jaoks proovida järjestust `lowvar_mid` (eraldi eelregistreeritud) või LP eelskaleerimist. Mitte jooksutada sama asja pikema piiriga.

### Lahtised küsimused

- Miks ebaõnnestub IPM laual #219−59 juba 96 ankru juures?
- Kas „kõigepealt kahanda, siis sertifitseeri“ variant lühendaks 192 ankru kontroll-LP-sid?

### Reprodutseeritavus

- **Commit'id:** `43e131cb1f775f1d10591fd267e73d3d565ceb2e`, `e68228ec6e6c1362047ca30e42cadc514c50505f`.
- **Seemned:** valimi seemned 0–15 nagu sammus 39.

```powershell
$env:PYTHONPATH = ".deps;."
python experiments/lp_multi_solution_timed.py
```

## 2026-12-01 · 41b · #284−45: puuduv sertifikaat on tõstetud toe probleem

**Hüpotees.** Sammus 39 jõudis laud #284−45 (8 lahendust) 128 ankruga numbrilise kuju P = conv(S) juurde, kuid 11 kontrolli 15-st ei saanud range lõtkuga duaali. Minu oletus oli, et tõstetud ruumis on optimaalsel tahul positiivsed ka segapaaride muutujad, st paarid, mille kandidaadid on eri lahendustest. Sel juhul on tegelik tugi suurem kui T. Kasutaja viiesammuline plaan: sisepunkt, lisatugi, täpsed tunnistajad ja laiendatud toega duaal. Kood: [lp_lifted_support.py](experiments/lp_lifted_support.py).

- **H1:** iga ebaõnnestuva kontrolli sisepunkti tugi on suurem kui T ja iga proovitud täpne tunnistaja läbib kontrolli.
- **H2:** laiendatud toega saab iga kontroll täpse sertifikaadi, seega COUNT(8) on tõestatud.

**Metoodika.**

- Sammu 39 mudel, 128 ankrut.
- HiGHS IPM ilma crossover'ita.
- Kontrolli kohta kuni 10 täpset tunnistajat (tipp, mis maksimeerib z_j tahul, kontrollitud ratsionaalarvudega).
- Laiendatud toega range lõtkuga duaal ja sammu 39 `face_certificate`.
- Ajapiir 4 h; jooks 02:39–05:39.

### Tulemused

[Tulemused](results/step41/lp_lifted_support.json)

- **Kuju jõuti uuesti:** 897 s; 8 lahendust, dim 7, 3 jääkvõrrandit, 8 tahku. Kontrolle oli 15: tugi, 6 afiinset, 8 tahku.
- **Sammu 39 sertifikaat kehtis 4 tahul.** Ülejäänud 11 kontrollil oli delta 0 nagu sammus 39.
- **Kõigil 11 ebaõnnestunud kontrollil:**
  - sisepunkti tugi oli suurem kui T, 4 lisaveergu (ühel tahul 6), kõik segapaarid;
  - lisakandidaate polnud;
  - ükski T veerg polnud sisepunktis null.
- **Tunnistajad:** 46-st läbis 45. Väärtus oli igal juhul 1/4. Üks (tahk 13, veerg 20414) jäi kontrollimata, sest LP katkes iteratsioonipiiril (olek 1). Seepärast lükkub H1 vormiliselt ümber.
- **Laiendatud toega duaal:** iga 11 kontrolli delta ≈ 1 ja iga täpne sertifikaat kehtis. Kolmel juhul oli sisepunkti olek `Unknown`. Sertifikaadi kehtivus ei sõltu sellest, kas laiendatud tugi on täpselt õige.
- **H2 leidis kinnitust:** COUNT(8) on laual #284−45 nüüd täpselt tõestatud.
- **Aeg:** kontrolli kohta 100–650 s, tahk 13 4045 s, kokku 10768 s.

### Interpretatsioon

- **Sammu 39 lahtine küsimus on lahendatud.** Projektsioon oli täpne. Range duaali puudumise põhjustasid segapaaride muutujad, mis optimaalsel tahul on positiivsed väärtusega 1/4. Rank-one tõstetud tugi alahindab tegelikku tuge.
- **Mitme lahendusega laudade sertifitseerimisel tuleb tugi võtta sisepunktist,** mitte lahenduste rank-one tõstetest. Kuna sertifikaat kontrollitakse täpselt, ei tee liiga suur tugi tõendit valeks.
- **H1 vormiline ümberlükkamine on tehniline** (üks LP iteratsioonipiir). Sisuliselt toetavad seda 45 tunnistajat 45-st.

### Otsused

- Sammu 39 sertifitseerimine täiendatakse: kui T peal duaali ei leidu, proovitakse sisepunkti toega. See muudatus eelregistreeritakse ja kontrollitakse enne laiendamist kõigil sammu 39 ja 41a laudadel.
- COUNT-sertifikaatide eksport peab hõlmama ka laiendatud toe.

### Lahtised küsimused

- Kas väärtus 1/4 on struktuurne (näiteks kahe lahenduspaari keskmine)?
- Kas sisepunkti tugi leiab kiiremini kontrollid, mida sammus 39 ei tõestatud?

### Reprodutseeritavus

- **Commit'id:** `43e131cb1f775f1d10591fd267e73d3d565ceb2e`, `e68228ec6e6c1362047ca30e42cadc514c50505f`.
- **Juhuslikkus:** puudub (valimi seemned 0–15 nagu sammus 39).

```powershell
$env:PYTHONPATH = ".deps;."
python experiments/lp_lifted_support.py
```

## 2026-12-01 · Demo · Sudoku labori kontroll kolmel arhiivilaual

### Hüpotees

Samal laual etappide vahetamine teeb nähtavaks, millal piisab Sudoku reeglitest, millal aitab baas-LP ja millal vajame paarisseoseid. Ankruringid ja mudelite suurused peaksid olema jälgitavad ka ilma lahendajat käivitamata.

### Metoodika

[Sudoku laboris](demo/index.html) arvutatakse üksikkandidaadid, lukustunud kandidaadid ja üksusesisesed täissobitused brauseris. Arhiivilaua tugevate reeglite kandidaatide maski kontrollitakse iga lahtri kaupa sammu 4 või sertifikaadi vastu. LP ja SA-2 tulemused tulevad katsete failidest. Andmeeksport käivitab [sõltumatu täpse kontrollija](verifier/verify_adaptive_certificate.py) ning loendab maatriksist uuesti duaali toetatud paariveerud. MRV-tagurdusotsing rakendab igas sõlmes üksikkandidaate, peatub teise lahendi juures ja võtab kuni 5000 sõlme.

### Tulemused

- Sammu 4 laud 12 jätab pärast tugevaid reegleid 49 lahtrit ja 175 kandidaati. Arhiivi baas-LP eemaldab 94 kandidaati ning fikseerib kõik lahtrid.
- Sammu 4 laud 1 jõuab juba tugevate reeglitega 81 kandidaadini ehk ühe kandidaadini igas lahtris.
- Tdoku 1106 laual 1 jääb pärast tugevaid reegleid lahti 58 lahtrit. Tingimusliku LP tõend eemaldab 28 kandidaati. Adaptiivne SA-2 fikseerib ülejäänud laua täpse duaaltõendiga. Täismudelis on 21 318 paarismuutujat, adaptiivses mudelis 4583 ja duaali toes 1742. Tõendis on 1326 nullist erineva kordajaga võrrandit.
- Brauserikontroll läbis etappide vahetamise, ankruringide ja mudelimõõdiku valimise, klaviatuuriga lahtri valimise ning vigase ja tühja sisendlaua käitumise. Kontrolliti 1440 ja 390 piksli laiust vaadet.

### Interpretatsioon

Demo näitab konkreetsete katsete deduktsioone. Baas-LP tulemuste numbriline päritolu ja Tdoku täpne tõend on kasutajaliideses märgitud. Kasutaja enda laual töötavad reeglid ja MRV kohe brauseris. Sõlmede arv mõõdab konkreetse otsingu tööd. LP etappidel kasutame arhiivi tulemusi.

### Otsused

Valisime kohaliku staatilise lehe ja kolm arhiivinäidet, mis annavad eri meetoditele nähtavalt erinevad rollid. Demo kuvab iga etapi järel lahtrite ja kandidaatide arvu, mudeli suuruse ning ankrute asukohad.

### Lahtised küsimused

Kui kasutaja tahab näha LP-d ja SA-2 ka oma laual, on vaja valida, kuidas käivitada olemasolevad lahendajad ning edastada nende vahetulemused ja tõendid brauserisse.

### Reprodutseeritavus

Demo commit 29c7a32d83aaa64311584e82635213f6bd70c89e. Andmete taastamiseks käivita repo juures python -B demo/build_data.py (Python 3.12.10, standardteek). Seejärel ava demo/index.html Chrome'is. Kasutajaliidest kontrolliti Node 20.13.1 ja Playwrightiga. Demo arvutused ei kasuta juhuarve. Arhiivi adaptiivse jooksu seeme on 0.

## 2026-12-01 · Demo · SA-2 korrutisvõrrandi seosegraaf

### Hüpotees

Ühe ankru ja ühe Sudoku rühma koos vaatamine aitab näha, millise seose SA-2 baas-LP-le lisab.

### Metoodika

Andmeeksport jooksutab samamoodi nagu esimeses demos täpse kontrollija. Eksport loeb kontrollitud maatriksist iga ankru võrrandi paariveerud ja lisab sertifikaadi ratsionaalse duaalkordaja. Iga graafis nähtav haru vastab ühele selle võrrandi paarismuutujale. Võrrandi valikut piirab valitud ankruring. Duaali toe filtrit saab sisse ja välja lülitada.

### Tulemused

Graaf kuvab 24 ankru 5472 korrutisvõrrandit. Neist 1180 on lõplikus duaaltõendis nullist erineva kordajaga. Näidise vaikevaade on maatriksi rida 2514. Ankur on rea 1 veeru 5 kandidaat 3. Rea 1 veeru 2 neli ühilduvat kandidaati on 2, 4, 5 ja 7. Võrrandi duaalkordaja on −535994/3. Chrome’is kontrolliti ankru- ja rühmavalikut, nullkordajaga võrrandi kuvamist, ankruringide vahetust, kandidaadi leidmist laual ning paigutust 1440 ja 390 piksli laiusega.

### Interpretatsioon

Harud näitavad kohaliku võrrandi tingimuslikku seost. Paarismuutujate summa võrdub ankru kaaluga. Iga üksiku haru väärtuse otsustamiseks on vaja ülejäänud süsteemi. Kuvatud kordaja on lõplikust tõendist ka siis, kui valitud on varasem ankruring.

### Otsused

Ühe valitud võrrandiga vaade hoiab seosed loetavad. Samalt lehelt saab liikuda kandidaadi juurde tingimusliku LP järel lauale.

### Lahtised küsimused

Mitme ankru vahel jagatud paarismuutujate seosed on järgmise võimaliku graafivaate teema.

### Reprodutseeritavus

Demo commit 09068eeb576ef3ba82505463c99354f4cbb251c0. Käsk python -B demo/build_data.py (Python 3.12.10, standardteek). Korduskäivitus andis baiditäpselt sama demo/data.js. Ava demo/index.html ning vali „Raske laud · SA-2 tõend“. Brauserikontroll Chrome’i ja Playwrightiga (Node 20.13.1). Uusi juhuarve ei kasutatud.

## 2026-12-01 · Demo · LP-relaksatsiooni mõõdetud geomeetria

### Hüpotees

Samadele telgedele projitseeritud kandidaadiruum näitab piirangute mõju ka siis, kui lahtiste lahtrite arv ei muutu. Tõendatud lõppkujund on ühel laual punkt ja teisel lahendite kumer kate.

### Metoodika

Kasutasime sammu 10 Tdoku laua 1 sertifikaati ning sammu 42 COUNT(3) laua forum1106_187_minus_64 paketti. Mõlema puhul alustasime sertifikaadis säilitatud LP eelastmest. Hoidsime projektsioonimuutujad paigal ja lisasime lõpliku sertifikaadi ankrute prefikseid. Kuues vaheetapis maksimeerisime 32 kindla seemnega Gaussi sihifunktsiooni ja 64 ühtlaselt jaotatud suunda. Kordasime sihifunktsioone sama laua kõigis vaheetappides. Ühe lahendiga laua PCA sobitasime ühisele LP-punktide kogumile. Kolme lahendiga laua teljed moodustavad lahendite afiinses tasandis ortonormaalse baasi. Mõlemal juhul kasutasime sama laua kõigis ringides samu telgi, alguspunkti ja ekraanimõõtkava.

Seesmise hulknurga saime leitud teostatavate punktide kumerast kattest. Välispiiri saime lõigates läbi 64 optimeeritud pooltasandiga, lisades suunatugedele 10⁻⁷ numbrilise varu. Vaheetappide LP-punktide võrduse jääk, mittenegatiivsus ja projektsioonisuundade kahanemine kontrolliti tolerantsiga 10⁻⁷. Mõlemad täpsed lõppkujud tulid eraldi kontrollitud sertifikaatidest.

### Tulemused

- Tdoku laual 1 olid 0, 8 ja 16 ankru pindalavahemikud vastavalt 32,41–32,71, 32,11–32,45 ja 30,30–30,56. 24 ankruga on kandidaadiruumi projektsioon täpselt üks punkt.
- Kolme lahendiga laual kattusid 0, 8 ja 24 ankru mõõdetud projektsioonid arvutustäpsuse piires. Pindalavahemik oli kõigil 30,01–30,47. 96 ankruga tõendab sertifikaat täpselt kolme lahendi kumerat katet. Projektsioonis on see pindalaga ligikaudu 25,41 kolmnurk. 64 ankruga täielik suunaskaneerimine jäi pooleli ja seda etappi joonisele ei lisatud.
- Sõltumatu andmekontroll arvutas kandidaatvektoritest projektsioonid uuesti, võrdles hulknurkade pindalasid, vaatas suunatugede pesastumist ja kontrollis mõlema lähtepaketi SHA-256 räsi. Chrome’is kontrolliti liugurit, lauavalikut ja joonise ümberjoonistamist töölaua- ja mobiililaiusel.

### Interpretatsioon

Varajased liftid võivad valitud tasandil paista peaaegu samad. Eriti kolme lahendiga laual on teljed valitud täpsete lahendite tasandis, seega võivad teistes suundades toimunud muutused olla nähtamatud. Arvulised sise- ja välispiirid kirjeldavad seda projektsiooni. Täpsed sertifikaadid kehtivad kogu kandidaatmuutujate projektsioonile.

### Otsused

[Geomeetriavaade](demo/index.html#geometry) kuvab andmetest arvutatud kujud neljal ankrutasemel kummalgi laual. Üksikute tasemete piirjooned saab korraga sisse lülitada. [Kandidaatvektorid ja teljed](demo/geometry-points.npz) on eraldi failis. Kolme lahendiga laua [kontrollitud sertifikaat](demo/triangle-proof.zip) on koos maatriksitega arhiveeritud, et demo saaks taastada ka puhtast repost.

### Lahtised küsimused

Kas täiendav projektsioonisuund, mis on lahendite afiinsest tasandist väljas, eristab kolme lahendiga laua vaheetappe?

### Reprodutseeritavus

Katse commit db3c336a16101c2b2ded5affa934eecf7b9126b5. Paigalda requirements-incremental.txt ja käivita python -B demo/build_geometry.py. Kohaliku .deps kasutamisel lisa see PYTHONPATH-i. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Seeme 26012026. Vaheetappides 576 sihifunktsiooni optimeerimist. Ava demo/index.html ja vali geomeetriavaates laud.

## 2026-12-01 · Demo · Ühe ankru samm ja täpne üleminek 19-lt 20-le

### Hüpotees

Nelja ankruringiga mõõtmine võib järsud muutused peita. Vaatame mõlemal demonstratsioonilaual projektsiooni iga ankru lisamise järel ning kontrollime ühe lahendiga laua punktiks kahanemist kogu kandidaadiruumis.

### Metoodika

Säilitasime eelmise geomeetriavaate telgede määramise, 64 nurka ja lõpptõendite ankrujärjekorrad. Ühe lahendiga laual optimeerisime kõigil 24 mitteterminaalsel tasemel 64 projektsioonisuunda. PCA aluse 0, 8 ja 16 ankruga ringides kasutasime 32 juhuslikku sihti ning uutes ringides kaheksat sama sihti. Kolme lahendiga laual hoidsime 0, 8, 24 ja 96 ankruga alusmõõtmised. Võrdsete suunapiiridega vahemikus pärandasime rangema ringi teostatava punkti ja lõdvema ringi suunapiiri. Muutuvate piiride puhul optimeerisime suuna keskmises ringis ja kordasime loendust mõlemas pooles. Nähtav sisemine kumer kate sisaldab ka rangemate ringide punkte, sest need jäävad vähemate ankrutega teostatavaks. Esitusnäpp vahetab valmis mõõtekaadreid, kujud on interpoleerimata.

19 ja 20 ankru juures maksimeerisime eraldi teadaolevast lahendist erinevate kandidaatide kogukaalu. 19 ankru punkt ratsionaliseeriti ja kontrolliti täpselt kõigi LP võrrandite suhtes. 20 ankru nullipiirile taastati ratsionaalne duaaltõend ja kontrolliti seda standardteegi verifieriga.

### Tulemused

- [Geomeetriavaates](demo/index.html#geometry) on nüüd ühe lahendiga laual 25 ja kolme lahendiga laual 97 kaadrit. Iga liigutus lisab ühe ankru.
- Esimesel laual vähenes sisemise katte pindala 17. ankru juures ligikaudu 30,30-lt 17,69-le. 19 ankruga leidus täpselt teostatav murdarvuline punkt, mille valede kandidaatide mass on 1636/35. [20 ankru sertifikaat](certificates/geometry_20_certificate.json) tõendab nullmassi kogu kandidaadiruumis. Ankrute pesastuvus välistab sama järjekorra varasema kokkuvarisemise.
- Kolme lahendiga laual tehti lisaks 193 suunaoptimeerimist. Kõik vajalikud suunad saadi lõpuks mõõdetud või võrdsete piiridega vahemikust. Suurim kuvatud sisemise katte pindala muutus oli 78. ankru juures ligikaudu 0,71 ruutühikut. 96 ankru kolmnurk on endiselt täpselt tõendatud.
- Sõltumatu andmekontroll võrdles kõiki kaadreid [kandidaatvektoritega](demo/geometry-points.npz), kontrollis baasvõrrandite jääke ning sise- ja välispiire. Chrome'is kontrolliti mõlemal laual liugurit, klaviatuuri, esitust ja mobiilipaigutust.

### Interpretatsioon

20 ankrut on selle kindla järjestuse esimene piisav prefiks. Teistsuguse ankrukomplekti võimalik vähim suurus jääb lahtiseks. Kolme lahendiga laua mõõdetud piiride kokkulangevus mõnel vahemikul käib 64 suuna ja valitud tasandi kohta.

### Otsused

Mõlemal laual kasutatakse sama ühe ankru sammuga juhtimist. Vaheetapis võib korraga näha algset, eelmist ja aktiivset kuju. 20 ankru täpne tõend on demo kaudu avatav.

### Lahtised küsimused

Kui sageli toimub ühese lahendiga laudadel viimane kitsenemine ühe ankru lisamisel ning kui palju sõltub lävi ankrujärjekorrast?

### Reprodutseeritavus

Katse commit b4210ab85f2f45ec91e33efc56063be3c2f4b99f. Käsud python -B demo/build_geometry.py ja python -B demo/certify_geometry_jump.py --verify-only. Kolme lahendiga laua mõõtmisi saab olemasolevatest alusandmetest korrata lipuga --densify-triangle. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1 ja HiGHS 1.16.0. Juhuarvuseeme 26012026.

## 2026-12-01 · 42a · Lahendite arvu tõendid standardteegi kontrollijale (formaat 2)

### Hüpotees

Eelregistreering on commit'is `ba0d726`. Sammudes 39 ja 41 tõestatud 16 mitme lahendiga laua tõend \(P=\mathrm{conv}(S)\) eksporditakse iseseisvaks paketiks. Laiendatud standardteegi kontrollija järeldab paketist ise, et lahendeid on täpselt \(k\).

- **H1.** Kõik 16 lauda saavad paketi ja kontrollija kinnitab igaühe puhul võrdlusarvu.
- **H2.** Võltsingukontrollid lükkavad tagasi iga muudetud koopia ja formaadi 1 paketid läbivad kontrolli endiselt.
- Eelregistreeringu ulatuspiirang: kontrollija toetab ainult simplekskatteid, s.t. afiinselt sõltumatuid lahendeid.

### Metoodika

- **Eksport.** [`export_count_certificates.py`](experiments/export_count_certificates.py) taastab iga laua mudeli: eeltöötlus, `var_low` järjestus ja sama ankrute arv mis tõestuses. Seejärel arvutab see sammu 39 kontrollid `hull_checks`: tugi, afiinsete jääkvõrrandite min ja max ning tahud. Iga kontrolli duaal taastatakse täpselt, esmalt tõstetud toel ja vajaduse korral sisepunkti toel (samm 41b). Viis töötajat, raskemad lauad ees, laua ajapiiranguta.
- **Kontroll.** `python -I -S verifier/verify_adaptive_certificate.py <pakett>` igal paketil. Kontrollija argument on kirjeldatud failis [ADAPTIVE_CERTIFICATE.md](docs/ADAPTIVE_CERTIFICATE.md):
  - (a) tugi;
  - (b) rühmaridade ja kahepoolsete võrduste astak \(|U|-(k-1)\);
  - (c) iga lahendi jaoks eraldav tahk.
- **Võltsingud.** `check_verifier_tamper.py` igal formaadi 2 paketil ja ilma argumendita kõigil formaadi 1 pakettidel.
- Ekspordi ajal jooksis lühikest aega paralleelselt Codexi demomõõtmine (`b4210ab`). See võis seinakellaaegu veidi pikendada, tulemusi mitte.

### Tulemused

**Eksport: 16/16 paketti, lahendite arv võrdub igal laual võrdlusarvuga** ([kokkuvõte](results/step42/count_certificates.json), [edenemislogi](results/step42/count_certificates_progress.log)). Pakettide kogumaht on umbes 162 MB ja need asuvad Gitist väljas kaustas `certificates/forum_sample/count/`.

| Laud | Ankrud | \(k\) | \(\lvert U\rvert\) | Jääkvõrrandid | Kontrollid | Sisepunkti tugi | Eksport | Kontroll |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 343−42 | 192 | 3 | 87 | 0 | 4 | 0 | 4 927 s | kinnitatud, 2,9 s |
| 257−68 | 192 | 4 | 112 | 0 | 5 | 0 | 5 497 s | kinnitatud, 3,6 s |
| 101−20 | 128 | 2 | 95 | 0 | 3 | 0 | 491 s | kinnitatud, 1,7 s |
| 371−28 | 192 | 5 | 88 | 0 | 6 | 0 | 6 971 s | kinnitatud, 4,1 s |
| 343−68 | 192 | 5 | 115 | 0 | 6 | 0 | 7 000 s | kinnitatud, 4,0 s |
| 97−37 | 128 | 4 | 91 | 0 | 5 | 0 | 1 017 s | kinnitatud, 2,2 s |
| 318−34 | 128 | 3 | 99 | 0 | 4 | 0 | 461 s | kinnitatud, 2,0 s |
| 187−64 | 96 | 3 | 111 | 0 | 4 | 0 | 151 s | kinnitatud, 1,6 s |
| Nasty − 7 | 96 | 5 | 98 | 0 | 6 | 0 | 249 s | kinnitatud, 2,0 s |
| 218−41 | 96 | 4 | 123 | 0 | 5 | 0 | 284 s | kinnitatud, 1,9 s |
| 318−54 | 128 | 5 | 133 | 1 | 8 | 0 | 1 236 s | kinnitatud, 3,4 s |
| 284−4 | 96 | 4 | 94 | 0 | 5 | 0 | 196 s | kinnitatud, 1,7 s |
| 311−56 | 96 | 2 | 63 | 0 | 3 | 0 | 90 s | kinnitatud, 1,2 s |
| **197−0** | 192 | 8 | 128 | 0 | 9 | 0 | 12 606 s | **tagasi lükatud** |
| 284−45 | 128 | 8 | 135 | 3 | 15 | 11 | 5 855 s | kinnitatud, 5,4 s |
| 339−62 | 192 | 6 | 95 | 2 | 11 | 0 | 9 738 s | kinnitatud, 6,5 s |

- **Kontroll** ([väljund](results/step42/verify_count.txt)): 15/16 paketti kinnitati võrdlusarvuga. Kolmel laual (318−54, 339−62, 284−45) kasutati esimest korda haru (b) koos jääkvõrranditega. #284−45 pakett, kus 11 kontrolli duaal on sisepunkti toel, kinnitati samuti.
- **#197−0 lükati tagasi** veaga „Solutions are not affinely independent (only simplex hulls are supported)“. Selle laua 8 lahendi afiinne kate on 6-mõõtmeline, mitte 7-mõõtmeline. \(\mathrm{conv}(S)\) on 8 tipu ja 8 tahuga 6-mõõtmeline hulktahukas, mitte simpleks. Sammu 39 tabel näitas sama: dimensioon 6, 8 tahku.
- **Võltsingud** ([formaat 2](results/step42/tamper_count.txt), [formaat 1](results/step42/tamper_format1.txt)): 15 kinnitatud paketil lükati tagasi kõik 142 rakendatavat muudetud koopiat. Ühe suuna võrratuse eemaldamine (`drop_affine_side`) oli rakendatav ainult kolmel jääkvõrranditega laual ja lükati igal neist tagasi. Formaadi 1 paketid (sh demo `geometry_20`) läbisid kontrolli ja kõik nende 35 võltsingut lükati tagasi.

**H1 lükati formaalselt ümber (15/16). H2 leidis kinnitust.**

**Parandus sammu 39 logile.** Sammu 39 tulemustes väitsin, et igal tõestatud laual oli \(\dim\mathrm{aff}(S)=|S|-1\) ja \(\mathrm{conv}(S)\) oli simpleks. See oli vale: sama sammu tabelis on #197−0 dimensioon 6 ja \(|S|=8\). Ka hilisemad kokkuvõtted, mille kohaselt „kõik on simpleksid“, on selle laua osas valed. Sammu 39 COUNT(8) tõestus ise jääb kehtima, sest see kasutas tahkude loendit, mitte simpleksi eeldust. Selle loendi täielikkus tuli aga ujukomaarvutusest ega ole iseseisvalt kontrollitud.

### Interpretatsioon

Mitme lahendiga laudade lahendite arv on nüüd kontrollitav ainult Pythoni standardteegiga 15 laual. Kontrollija ei usalda ühtegi silti ega LP-lahendajat. Täpsed duaalid kontrollitakse murdarvudega ja katte argument järeldatakse lahenditest endist. Kontroll võtab 1–7 sekundit, eksport kuni 3,5 tundi.

#197−0 tagasilükkamine on eelregistreeritud ulatuspiiri õige rakendamine, mitte vale tõend. Pakett sisaldab kõiki 8 tahku. Puudu on kontrollija argument, mis tõestaks, et need tahud koos afiinse kattega määravad täpselt \(\mathrm{conv}(S)\), kui see pole simpleks.

### Otsused

- Tulemused commit'iti; pakette Gitti ei lisata.
- Simpleksi ulatuspiiri ei muudeta tagantjärele selle katse sees. Mittesimpleksi juht on eraldi samm.
- Väidet „kõik tõestatud lauad on simpleksid“ enam ei kasutata.

### Lahtised küsimused

- **Kavandatud samm 42b (mitte alustatud).** Kontrollija leiab ise täpselt kõik \(\mathrm{conv}(S)\) tahud: iga \(\dim\)-elemendilise afiinselt sõltumatu lahendite alamhulga hüpertasand afiinses kattes on tahk, kui kõik lahendid jäävad selle ühele poole. Iga sellise tahu jaoks nõuab kontrollija võrratust, mis on tahu lahenditel võrdus ja ülejäänutel range. Simpleksi juht on selle erijuht. #197−0 puhul on alamhulki \(\binom{8}{6}=28\).
- #219−59 jääb endiselt tõestamata.

### Reprodutseeritavus

- Tulemuste commit `0249e7723d4d4e500bf88110e54c4389d9fe4d92`, eelregistreering ja kood `ba0d726`.
- Eksport kaustast `experiments` (`PYTHONPATH="../.deps;.."`): `python export_count_certificates.py`.
- Kontroll ja võltsingud repo juurest: `sh results/step42/run_verify_tamper.sh`.
- Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Juhuarvuseemneid ei kasutatud.

## 2026-12-01 · Demo · Lugemisjuhend alustajale

### Hüpotees

Kandidaadi lihtne näide aitab mõista, mida baas-LP lubab, mida SA-2 piirab ja mida duaaltõend kinnitab.

### Metoodika

Kirjeldasime 2 ja 7 vahel jaotatud kaalu, ankru korrutisvõrrandit ning valede kandidaatide kogukaalu ülempiiri. Juhend viitab eelnevalt kontrollitud üleminekule 19 ankrult 20-le ning seletab graafiku täppe, seesmist katet ja numbrilist välispiiri.

### Tulemused

[Uus lugemisjuhend](demo/guide.html) on kättesaadav labori päisest, graafiku juurest ja tõendipaneelist. Chrome'i kontroll läbis otselingid, tagasiliikumise ja 390 piksli laiuse vaate. Uut lahenduseksperimenti ei tehtud.

### Interpretatsioon

Juhend kõrvutab samas vaates nähtava projektsiooni ja kogu kandidaadiruumis kehtiva tõendi. Arusaadavust lugejatega eraldi ei testitud.

### Otsused

Pikem selgitus on oma lehel. Katses saab liikuda otse vastava mõiste juurde.

### Lahtised küsimused

Milline mõiste vajab algaja lugeja tagasiside põhjal veel näidet?

### Reprodutseeritavus

Juhendi commit 4d27b03ce3c78eaf45b97060332fcfeafbf0d950. Ava demo/guide.html brauseris. Linke kontrolliti Chrome'is Playwrighti ja Node 20.13.1 abil. Juhuarve ei kasutatud.

## 2026-12-01 · 42b · Kontrollija leiab mittesimpleksi tahud ise

Jätkab sammu 42a, kus kontrollija lükkas #197−0 tagasi, sest selle lahendite kumer kate pole simpleks.

### Hüpotees

Eelregistreering on commit'is `37d9226` (räsid failis `docs/preregistration_hashes.txt`).

- **H1.** Kui kontrollija leiab \(\mathrm{conv}(S)\) tahud ise täpselt, kinnitab ta #197−0 puhul täpselt 8 lahendit ja 8 tahku. Paketti ega eksporti ei muudeta.
- **H2.** Ülejäänud 15 paketti ja kõik formaadi 1 paketid läbivad kontrolli endiselt. Kõik rakendatavad võltsingud lükatakse tagasi kõigil 16 paketil, sh tahu eemaldamine #197−0 puhul.

### Metoodika

- **Kontrollija muudatus** ([kood](verifier/verify_adaptive_certificate.py), kirjeldus failis [ADAPTIVE_CERTIFICATE.md](docs/ADAPTIVE_CERTIFICATE.md)). Simpleksi tingimus asendati üldise sammuga:
  - \(\mathrm{aff}(S)\) kujutatakse afiinselt ruumi \(\mathbb R^d\) suunavektorite pöördveergude abil;
  - kõik \(d\)-elemendilised afiinselt sõltumatud lahendite alamhulgad vaadatakse läbi;
  - alamhulga hüpertasand on tahk, kui kõik lahendid jäävad selle ühele poole.
  
  Iga tahu jaoks nõutakse kontrollitud võrratust, mis on tahu lahenditel võrdus ja ülejäänutel range. Afiinse katte tingimuseks sai astak \(|U|-d\), varem \(|U|-(k-1)\). Simpleksi puhul on see sama tingimus mis sammus 42a.
- **Suitsutest enne eelregistreeringut.**
  - Tahkude loendus anti testkujunditele, mis olid kõrgemamõõtmelisse ruumi sisse pandud: punkt, lõik, kolmnurk, ruut, ruut keskpunktiga, kuup, oktaeeder, kolm kollineaarset punkti ja 4-simpleks. Kõik andsid õige dimensiooni ja tahkude arvu (näiteks kuup 6 tahku, igaühes 4 tippu, ja oktaeeder 8 tahku).
  - Neli valimivälist paketti sammu 42a suitsutestist kinnitati uuesti.
  - Ühe neist võltsingud lükati tagasi.
  - #197−0 ja teisi katse pakette enne eelregistreeringut ei käivitatud.
- **Käivitus.** Sama skript mis sammus 42a, väljundfailid järelliitega `_42b`.

### Tulemused

- **H1 leidis kinnitust.** #197−0: „exactly 8 solutions (6-dimensional polytope with 8 facets)“, kontroll kestis 5,7 s ([väljund](results/step42/verify_count_42b.txt)). Kontrollija leitud tahud:
  - 4 tahku 6 tipuga: lahendid {1–6}, {1,3,4,5,6,8}, {2–7} ja {3–8};
  - 4 tahku 7 tipuga: lahendid {1,2,3,4,5,7,8}, {1,2,3,4,6,7,8}, {1,2,3,5,6,7,8} ja {1,2,4,5,6,7,8}.
  
  Igaühe jaoks leidus paketis eksporditud tahuvõrratus.
- **H2 leidis kinnitust.**
  - Ülejäänud 15 paketti kinnitati simpleksina sama arvuga, 1,2–7,9 s.
  - Formaadi 1 paketid läbisid kontrolli ja kõik nende 35 võltsingut lükati tagasi ([väljund](results/step42/tamper_format1_42b.txt)).
  - COUNT-pakettidel lükati tagasi kõik 151 rakendatavat võltsingut ([väljund](results/step42/tamper_count_42b.txt)).
  - #197−0 puhul oli rakendatavaid võltsinguid 9. Tahu eemaldamise järel teatas kontrollija „No inequality certifies the facet through solutions [1, 2, 3, 4, 5, 6]“. Lahendi eemaldamise järel tekkis uus tahk, mida ükski võrratus ei kinnitanud.
- **Kõik 16 mitme lahendiga laua lahendite arvu tõestust on nüüd kontrollitavad ainult Pythoni standardteegiga.**

### Interpretatsioon

#197−0 näitab, et osaline SA-2 projektsioon võib olla täpselt \(\mathrm{conv}(S)\) ka siis, kui kate pole simpleks. Sel laual on 4 tahku isegi mittesimpleksilised (7 tippu 6-mõõtmelises ruumis). Sammu 39 COUNT(8) tõestuse tahkude loendi täielikkus tuli ujukomaarvutusest. Nüüd on see täpselt ja iseseisvalt kontrollitud.

Meetodi piir: alamhulkade arv \(\binom{k}{d}\) kasvab kiiresti. Praegu on see kuni 28, aga suure lahendite arvuga laudadel võib see piirata kontrollija sobivust. Lisaks peab LP projektsioon olema täpselt \(\mathrm{conv}(S)\).

### Otsused

- Kontrollija üldine tahusamm jääb formaadi 2 osaks.
- Lauad #219−59 ja tõestamata mitme lahendiga lauad jäävad edasiste sammude teemaks.
- Lahendite arvu tõendite ekspordi ja kontrollija töö loetakse lõpetatuks.

### Lahtised küsimused

- Kui sageli on lahendid afiinselt sõltumatud suuremas mitme lahendiga laudade valimis? Seni on selline 15 laua 16-st.
- Sertifitseerija vaikimisi sisepunkti toe varulahendus ja #219−59 diagnoos on endiselt kavandatud, mitte alustatud.

### Reprodutseeritavus

- Tulemuste commit `d6331bc58a296e3047fc12333d92efe7ade16bf2`, eelregistreering ja kontrollija kood `37d9226`. Paketid on samad mis sammus 42a (`ba0d726` eksportija, kaustas `certificates/forum_sample/count/`, Gitist väljas).
- Repo juurest: `sh results/step42/run_verify_tamper_42b.sh`.
- Python 3.12.10, ainult standardteek (`python -I -S`). Juhuarvuseemneid ei kasutatud.

## 2026-12-01 · Repo · Commit'ide e-posti ümberkirjutus enne avaldamist

See on infrastruktuurisamm, mitte katse. Enne repo avaldamist GitHubis palus kasutaja asendada kõigi commit'ide autori ja commit'ija isikliku e-posti GitHubi `noreply`-aadressiga.

- **Tehtud.** `git filter-branch --env-filter` muutis kõigis 174 commit'is ainult autori ja commit'ija e-posti. Failide sisu, kuupäevad ja sõnumid jäid samaks. Iga vana ja uue commit'i puu (tree) räsi kontrolliti ja need on kõik võrdsed. Faile ei muudetud, seega kehtivad kõik eelregistreeringute SHA-256 räsid failis `docs/preregistration_hashes.txt` edasi.
- **Mõju viidetele.** Commit'ide räsid muutusid. Selles logis, skriptide docstringides ja dokumentides enne seda sissekannet viidatud commit'id on vanad räsid. Neid tagantjärele ei muudetud. Vastavustabel vana → uus on failis [docs/commit_hash_map.tsv](docs/commit_hash_map.tsv).
- **Varukoopia.** Enne ümberkirjutust tehti kogu repost bundle väljaspool repot. Lisaks jäid kohalikku repot viited `refs/original/`.
- **Edaspidi.** Selle repo `user.email` on nüüd `noreply`-aadress. Alates sellest sissekandest viitab logi uutele räsidele.

## 2026-12-01 · 41d · #219−59: viga ei kordunud, `lowvar_mid` tõestab COUNT(7)

### Hüpotees

Eelregistreering on commit'is `c4adbc6`, enne e-posti ümberkirjutust `cde9279`. Laud #219−59 (7 lahendit) oli 17 mitme lahendiga lauast ainus, millel ei olnud lahendite arvu tõestatud. Sammudes 39 ja 41a (`var_low`) oli 64 ankru mudel murdarvuline. 96 ankru juures lõppes üks LP HiGHS-i IPM-i veaga ja duaalsimpleksi varulahendus jõudis 3600 s piirini. Ei salvestatud, milline LP see oli.

- **H1.** Viga on taasesitatav: mõni 96 ankru valimi-LP lõpeb uuesti lahendaja vea või ajapiiriga.
- **H2.** Vähemalt üks lahendaja seadistus lahendab selle LP 1800 s jooksul.
- **H3.** `lowvar_mid`-järjestusega jõuab torujuhe 5 h jooksul katteni \(|S|=7\) ja standardteegi kontrollija kinnitab paketi.

### Metoodika

[`lp_219_diagnosis.py`](experiments/lp_219_diagnosis.py), samm 41d.

- **A.** `var_low`, 96 ankrut. Sammu 39 valimi-LP-d seemnetega 0–15 (scipy `highs-ipm` crossover'iga, piir 3600 s). Lõpetada esimese vea juures. Kui viga ei tule, kasutab osa B kõige aeglasemat LP-d.
- **B.** Kuus HiGHS-i seadistust sellel LP-l, piir 1800 s:
  - IPM crossover'iga ja ilma;
  - IPM ilma presolve'ita;
  - duaalne ja primaalne simpleks;
  - PDLP.
- **C.** Täielik loendustorujuhe `lowvar_mid`-järjestusega:
  - suurused 64, 96, 128, 192 ja kõik ankrud;
  - 16 valimi-LP-d;
  - kattekontrollid sammu 41a duplikaadireegliga;
  - eksport sammu 42a eksportijaga (vajadusel sisepunkti toega);
  - kontroll sammu 42b standardteegi kontrollijaga.
- A ja C jooksid paralleelselt, B pärast A-d. Suitsutest tehti laual #284−4 (kirjas docstringis).

### Tulemused

- **H1 lükati ümber.** Kõik 16 valimi-LP-d lahenesid optimaalselt ja täisarvuliselt 17–22 sekundiga. Sammude 39 ja 41a viga 96 ankru valimi-LP-des ei kordunud.
- **H2 ei olnud rakendatav,** sest vigast LP-d ei leitud. Kõige aeglasem LP (seeme 1) lahenes viie seadistusega kuuest:

  | Seadistus | Aeg |
  | --- | ---: |
  | IPM ilma crossover'ita | 15 s |
  | PDLP | 16 s |
  | IPM crossover'iga | 28 s |
  | IPM ilma presolve'ita | 39 s |
  | duaalsimpleks | 132 s |
  | primaalsimpleks | ajapiir 1800 s |

- **H3 leidis kinnitust.** `lowvar_mid` jõudis kumera katteni juba **64 ankruga**:
  - LP-sid kokku 29: 16 valimi- ja 13 kontroll-LP-d;
  - aeg 233 s;
  - valim andis 6 lahendit, kontrollid lisasid seitsmenda.
  
  Eksportimiseks kulus 108 s ja kõigi 7 kontrolli duaalid tulid tõstetud toelt. Kontrollija kinnitas: „exactly 7 solutions (4-dimensional polytope with 6 facets)“ 1,7 sekundiga. Kogu laua aeg oli **343 s**. Varem ebaõnnestus sama laud kahel korral ja ühel korral kulus 2,1 h.
- **Teine mittesimpleks.** 7 lahendit asuvad 4-mõõtmelises afiinses ruumis ja kattel on 6 tahku. Sammu 42b kontrollija laiendus oli siin kohe vajalik.
- **Kõik 17 mitme lahendiga lauda on nüüd tõestatud.** Kõik 17 paketti on standardteegi kontrollijaga kinnitatud; #219−59 pakett on kaustas `certificates/forum_sample/count/` (Gitist väljas).

### Interpretatsioon

`var_low` järjestusega jääb ebaselgeks, kus ja miks sammu 41a viga tekkis. 96 ankru valimi-LP-d on korras, nii et viga oli kas kattekontrollides 96 ankru juures või suuremal mudelil. 41a kirje läks vea tõttu kaotsi.

`lowvar_mid`-järjestus muudab selle küsimuse praktiliselt tähtsusetuks, sest laud lahenes 64 ankruga ja alla 6 minuti. Suitsutestis vajas #284−4 samuti 64 ankrut `var_low` 96 asemel. Kaks lauda on aga liiga vähe, et väita, nagu oleks `lowvar_mid` mitme lahendiga laudadel üldiselt parem.

### Otsused

- Vaikimisi järjestus mitme lahendiga laudadel võiks olla `lowvar_mid`. Seda tuleb enne kontrollida eelregistreeritud võrdlusega kõigil 17 laual.
- Sertifitseerimise sisepunkti toe varulahendus on eksportija kaudu juba vaikimisi kasutusel: torujuhe proovib seda, kui tõstetud tugi ei piisa. Siin seda vaja ei läinud.
- Sama `var_low`-jooksu pikema piiriga ei korrata.

### Lahtised küsimused

- **Kavandatud (pole tehtud): `lowvar_mid` vs `var_low` kõigil 17 mitme lahendiga laual.** Mõõdikud oleksid tõestuse suurus, aeg ja dimensioon. `var_low` tulemused on sammudest 39 ja 41 juba olemas.
- Kus täpselt ebaõnnestus sammu 41a `var_low`-jooks? See vajaks iga LP salvestamist enne lahendamist. Ainult selle pärast korduskatset ei kavandata.

### Reprodutseeritavus

- Tulemuste commit `a8fcab012b2d68d6b57c619903f194044962fb59`, eelregistreering ja kood `c4adbc6`.
- Kaustast `experiments` (`PYTHONPATH="../.deps;.."`): `python lp_219_diagnosis.py`.
- Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0 (highspy). Seemned 0–15 valimi sihifunktsioonidele ja 0–127 baaspunktidele.

## 2026-12-01 · 41e · `lowvar_mid` vs `var_low` 17 mitme lahendiga laual: H1 kinnitust, H2 ümber lükatud

### Hüpotees

Eelregistreering on commit'is `559cdee`. Hüpoteesid ja võrdlusalus on skripti [`lp_multi_solution_lowvar_mid.py`](experiments/lp_multi_solution_lowvar_mid.py) docstringis ja failis `docs/preregistration_hashes.txt`. Sammus 41d tõestas `lowvar_mid` laua #219−59 64 ankruga ja suitsutestis laua #284−4 64 ankruga (`var_low` vajas 96). Kontrollime, kas see eelis kehtib kõigil 17 laual.

- **H1 (peamine).** `lowvar_mid` jõuab kattele väiksema ankrute arvuga sagedamini kui vastupidi. Kasutame ühepoolset märgitesti 17 laual, viigid jäävad välja, nõue \(p<0{,}05\). Lisaks raporteerime tulemuse 15 laual, mida varem ei nähtud.
- **H2.** Iga laud saab eelarve piires viiteloendusega võrdse arvu, mille kinnitab standardteegi kontrollija.
- **H3.** Ükski kontrollitud arv ei erine viiteloendusest. Erinevust ei oodatud, aga see kontrolliti.
- Ankrute arvu loetakse eelregistreeringu järgi ainult **kontrollitud** tulemuse korral. Muul juhul on laua tulemus \(\infty\) ja see läheb `var_low` kasuks.

### Metoodika

- Sammu 41d torujuhe (`lp_219_diagnosis.part_c`) igal laual:
  - eeltöötlus, `lowvar_mid` järjestus 128 baaspunktist;
  - suurused 64, 96, 128, 192 ja kõik ankrud;
  - 16 täisarvulist Gaussi valimi-LP-d iga suuruse kohta;
  - kattekontrollid;
  - eksport (42a eksportija, tõstetud tugi ja sisepunkti varulahendus);
  - 42b kontrollija.
- Laua eelarve 5 h, 5 töötajat, suurima `var_low` suurusega lauad enne.
- Võrdlusalus (`var_low`, sammud 39 ja 41a) on skripti fikseeritud: viis lauda 96, viis lauda 128, kuus lauda 192 ankrut. #219−59 ei jõudnud kattele kunagi.
- Ajad on ainult suunaandvad. Viimase laua (#197−0) viimased umbes 30 minutit jooksid samal ajal kasutaja muu koormusega.

### Tulemused

**Analüüsiviga ja parandus.** Algne aruanne loendas kontrollituks iga tulemuse, mille `outcome` lõppes sõnaga „verified“. Sinna kuulus ka „hull reached, **not** verified“, nii et algne aruanne näitas 17/17 ja \(p=0{,}00049\). See aruanne on alles failis `results/step41/lp_multi_solution_lowvar_mid_as_run.json`. Parandatud predikaat on `outcome.startswith("COUNT(")`. Aruanne arvutati muutmata JSONL-ist uuesti (`6e093b9`). Allpool on parandatud arvud.

| Laud | `var_low` | `lowvar_mid` | Tulemus | Dim / tahud | Aeg |
| --- | ---: | ---: | --- | --- | ---: |
| #219−59 | — | **64** | COUNT(7) ✔ | 4 / 6 | 392 s |
| #197−0 | 192 | 192 | COUNT(8) ✔ | 6 / 8 | 14 669 s |
| #257−68 | 192 | **96** | COUNT(4) ✔ | 3 / 4 | 878 s |
| #339−62 | 192 | **128** | COUNT(6) ✔ | 5 / 6 | 3 276 s |
| #343−42 | 192 | **96** | COUNT(3) ✔ | 2 / 3 | 683 s |
| #343−68 | 192 | **96** | COUNT(5) ✔ | 4 / 5 | 789 s |
| #371−28 | 192 | **96** | COUNT(5) ✔ | 4 / 5 | 748 s |
| #101−20 | 128 | 128 | COUNT(2) ✔ | 1 / 2 | 918 s |
| #284−45 | 128 | (96) | kate, **kontrollimata** | 7 / 8 | 1 583 s |
| #318−34 | 128 | **64** | COUNT(3) ✔ | 2 / 3 | 222 s |
| #318−54 | 128 | 128 | COUNT(5) ✔ | 4 / 5 | 2 985 s |
| #97−37 | 128 | 128 | COUNT(4) ✔ | 3 / 4 | 2 189 s |
| #187−64 | 96 | **64** | COUNT(3) ✔ | 2 / 3 | 229 s |
| #218−41 | 96 | 96 | COUNT(4) ✔ | 3 / 4 | 704 s |
| #284−4 | 96 | **64** | COUNT(4) ✔ | 3 / 4 | 199 s |
| #311−56 | 96 | **64** | COUNT(2) ✔ | 1 / 2 | 173 s |
| nasty−7 | 96 | (96) | kate, **kontrollimata** | 4 / 5 | 943 s |

- **H1 leidis kinnitust.** Kõigil 17 laual tuli `lowvar_mid` kasuks 10, `var_low` kasuks 2 ja viike oli 5, ühepoolne \(p=0{,}0193\). Varem nägemata 15 laual oli seis 8 : 2 ja viike 5, \(p=0{,}055\). See alamhulk ei ole iseseisvalt oluline, kuid seda raporteeriti ainult lisana.
- **H2 lükati ümber.** Kontrollitud loendus tuli 15 laual 17-st. Laudadel #284−45 ja nasty−7 jõudis `lowvar_mid` numbriliselt kattele 96 ankruga, kuid eksport katkes veaga `No exact dual for a facet check`. Torujuhe peatub katte leidmisel ega proovi suuremat mudelit, seega neil laudadel tõendit ei tekkinud. Mõlemal laual tõestas `var_low` sama arvu varem (42a paketid).
- **H3 peab.** Kõik 15 kontrollitud arvu võrduvad viiteloendusega ja ühtki vale arvu pole.
- Kahest `var_low` „võidust“ on #284−45 tegelikult numbriliselt väiksem (96 vs 128). Eelregistreeritud reegli järgi läheb see siiski kaotusena kirja, sest tõendit pole.
- Katte dimensioonid ja tahkude arvud on samad mis `var_low`-ga, nagu S-i omadustelt oodatud. Sisepunkti tuge ei vajanud ükski kontrollitud laud.
- #197−0 jäi 192 ankru juurde. Laua aeg oli 4,1 h, millest eksport võttis 9 706 s. `var_low` vajas sammus 39 sellele lauale 5,1 h (teise koormuse all).

### Interpretatsioon

- `lowvar_mid` on mitme lahendiga laudadel ankrute arvu poolest selgelt parem järjestus. Ühelgi laual ei vajanud see numbriliselt rohkem ankruid. Väiksem mudel tähendab enamasti ka mitu korda lühemat aega (192 → 96: umbes 11–13 min vs tunnid).
- Uus nõrk koht on täpne duaal. Kahel laual on numbriline kate olemas, aga ühe tahukontrolli range-vaba duaali ei õnnestunud täpseks ratsionaalarvuks teha. See on ekspordi ja duaali probleem, mitte loenduse probleem: arvud on õiged ja `var_low` paketid tõendavad need.
- Eksport ei salvestanud vea korral kontrollide kirjeid (`check_records` kirjutatakse alles pärast tsüklit). Seetõttu ei ole teada, kas tõstetud tugi, sisepunkti tugi või mõlemad ebaõnnestusid.

### Otsused

- Mitme lahendiga laudade vaikimisi järjestuseks saab `lowvar_mid`. Kui täpset duaali ei leita, liigutakse järgmise suuruse juurde, mitte ei peatuta.
- 42a/42b `var_low` paketid jäävad ametlikeks tõenditeks laudadele #284−45 ja nasty−7.
- Eksportija peab vea korral salvestama ka kontrollide kirjed. See parandus tehakse koos auditiparandustega.

### Lahtised küsimused

- **Kavandatud (pole tehtud):** #284−45 ja nasty−7 täpse duaali diagnoos 96 ankru juures. Kas viga on tõstetud toes, sisepunkti toes või ratsionaalses parandamises? Kas 128 ankrut aitaks?
- Kas `lowvar_mid` eelis kehtib ka suurematel valimitel (andmestiku ülejäänud mitme lahendiga lauad)?

### Reprodutseeritavus

- Tulemuste commit `6e093b9`, eelregistreering `559cdee`.
- Analüüsi parandus on samas commit'is: muudetud on predikaat `lp_multi_solution_lowvar_mid.py` ridadel 77 ja 120 ning algne aruanne on `_as_run.json`. Eelregistreeritud räsi viitab parandamata versioonile.
- Kaustast `experiments` (`PYTHONPATH="../.deps;.."`): `python lp_multi_solution_lowvar_mid.py`. Lõpetatud JSONL-i korral arvutab sama käsk ainult aruande uuesti.
- Paketid `certificates/forum_sample/count/<laud>_lowvar_mid_count_*` on Gitist väljas.
- Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Seemned 0–15 valimi sihifunktsioonidele ja 0–127 baaspunktidele.

## 2026-12-01 · 42c · Tingimuslikud välistused tõstetud LP sisse: ümardust pole enam vaja

### Hüpotees

Eelregistreering on commit'is `f827656`. Hüpoteesid on skripti [`lifted_conditioning.py`](experiments/lifted_conditioning.py) docstringis ja räsid failis `docs/preregistration_hashes.txt`.

**Taust: väline audit (2026-12-01).** Tingimuslik läbimine tõendab põhi-LP-s \(x_t\le u<1\) ja eemaldab kandidaadi \(t\), kuna \(x_t\in\{0,1\}\). See on täisarvuline ümardus (Chvátal–Gomory samm). Maatriks \(M\) koostatakse seejärel kitsendatud domeenidel. Seega kontrollis kontrollija ahelat „põhi-LP + ümardus + tõstetud LP ⇒ arv“, mitte seda, et tõstetud LP üksi otsustab.

**Konditsioneerimise lemma (paberil).** Olgu \(z\) täis-SA-2 punkt, milles \(x_t>0\).
- Vektor \(w=y_{t,\cdot}/x_t\) rahuldab kõiki grupivõrrandeid, sest \(t\) ankrureast tuleb \(\sum_{i\in g}y_{t,i}=x_t\).
- \(w\ge 0\), \(w_t=1\) ja varem välistatud kandidaatidel on \(w\) null.
- Seega on \(w\) ringi põhi-LP punkt, mille koordinaat \(t\) on 1. See on vastuolus piiriga \(u<1\).
- Duaali \(y\) kaudu otse: \((1+\sum y)\,x_t\le 0\) ehk \(x_t=0\).

Lemma kehtib igas tõstetud LP-s, mis sisaldab \(t\) ankruridu kõigi gruppide üle.

- **H1 (peamine).** Kõik 9 tingimuslike välistustega lauda saavad tõstetud paketi, mille kontrollija võtab vastu viiteloendusega. Tõstetud paketis on tugevad domeenid, tühjad tingimuslikud läbimised ja lisaankrud iga sihi jaoks.
- **H2.** Iga rakendatav võltsing iga tõstetud paketi peal lükatakse tagasi.
- **Kirjeldav, suunda ei registreeritud:** kontrollvariant ilma sihtridadeta. Kas sihtread olid vajalikud?

### Metoodika

- **Lauad.** Kõik eksporditud paketid, milles on tingimuslikke välistusi (mõõdetud pakettidest enne eelregistreeringut):
  - 5 vormingu 1 paketti: adaptive, geometry_20 ja kolm lookahead-paketti;
  - 4 COUNT-lauda 41e `lowvar_mid` pakettidest: #187−64, #218−41, #343−68, #97−37.
- Ülejäänud 13 COUNT-laual tingimuslikke välistusi **ei ole**. Nende paketid tõendavad juba ilma ümarduseta.
- **Tõstetud mudel.**
  - Domeenid: tugeva propagatsiooni omad. Tugev duaal jääb samaks, sest see on puhas LP-argument.
  - Ankrud: paketi ankrud pluss iga tingimuslik siht.
  - Kontrollid: `hull_checks` (unikaalsetel laudadel COUNT(1) ehk üks tugikontroll).
  - Täpsed duaalid nagu 42a eksportijas.
  - Vorming 2, `"conditional_passes": []`.
- **Kontrollija** on 42b oma ja muutmata. Tühjade läbimiste korral ehitab ta \(M\) tugevatel domeenidel, nii et ahelas pole ühtki ümardust.
- **Kontrollvariant:** samad ankrud ilma sihtideta. Võltsingud tehti `check_verifier_tamper.py` abil.
- 5 töötajat. Suitsutest: Nasty COUNT(1) 96 ankruga ja 3 sihiga, katsevälises kaustas. Tõstetud ja kontrollvariant läbisid mõlemad.

### Tulemused

| Laud | Sihte | Ankrud | Read × veerud | Kontrollvariant |
| --- | ---: | ---: | --- | --- |
| adaptive (Tdoku 1106 nr 1) | 28 | 24 → 52 | 12 088 × 10 785 | ✗ |
| geometry_20 (sama laud) | 28 | 20 → 48 | 11 176 × 10 062 | ✗ |
| Norvig `hardest` nr 2 | 5 | 16 → 21 | 4 844 × 4 039 | ✗ |
| Norvig `hardest` nr 6 | 8 | 15 → 23 | 5 380 × 4 656 | ✗ |
| Tdoku 1106 nr 2 | 6 | 13 → 19 | 4 564 × 4 446 | ✗ |
| #187−64, COUNT(3) | 1 | 64 → 65 | 15 316 × 13 333 | ✔ |
| #218−41, COUNT(4) | 2 | 96 → 98 | 22 972 × 17 451 | ✔ |
| #343−68, COUNT(5) | 1 | 96 → 97 | 22 740 × 19 521 | ✔ |
| #97−37, COUNT(4) | 2 | 128 → 130 | 30 396 × 22 217 | ✔ |

- **H1 leidis kinnitust.** Kontrollija võttis vastu kõik 9 tõstetud paketti viiteloendusega, väljund „0 conditional eliminations“. Kõik duaalid tulid tõstetud toelt ja sisepunkti tuge ei vajatud. Kontroll võttis 0,2–2,6 s.
- **H2 leidis kinnitust.** Kõik rakendatavad võltsingud lükati tagasi ja muutmata koopiad läbisid.
- **Kontrollvariant:**
  - 4 COUNT-laual (64–128 ankrut) õnnestus ka ilma sihtridadeta. Seal ei teinud ümardus tegelikult tööd.
  - Kõigil 5 vormingu 1 paketil kontrollvariant ebaõnnestus: duaali LP oli `Infeasible`.
  - Järelanalüüs, mida ei eelregistreeritud ([`lifted_conditioning_control_bound.py`](experiments/lifted_conditioning_control_bound.py)): ilma sihtridadeta lubab kontroll-LP valedel kandidaatidel kogukaalu **43,6–52,5**. Sihtide suurim kaal optimumis on 0,05–0,57. Need mudelid olid kaugel tihedast. Ümardus tegi neis päriselt tööd ja sihtide ankrureadad asendavad selle täielikult.
- Viis vormingu 1 lähtepaketist tõstetud vormingu 2 paketti on kokku 4,3 MB ja asuvad kaustas `certificates/lifted/` (Gitis). Neli mitme lahendiga COUNT-paketti on kaustas `certificates/forum_sample/count/*_lifted_*` (Gitist väljas).

### Interpretatsioon

- Auditi punkt 1 on nüüd lahendatud **masinkontrolliga**, mitte ainult sõnastusega. Kõigil 21 eksporditud laual (22 paketti, sest adaptive ja geometry_20 on sama laud) on pakett, mille ahelas on ainult LP-duaalid:
  - 13 COUNT-lauda ilma tingimuslike välistusteta;
  - 9 tõstetud paketti.
  Ahel on: tugev propagatsioon (põhi-LP duaal) ja üks hõre SA-2 tõste tugevatel domeenidel.
- Väide on täpselt järgmine. **Hõre SA-2 relaksatsioon ankruhulgaga \(A\cup T\) tugeva propagatsiooni domeenidel** on lahenditega kooskõlas ja tõendab arvu. Selle read on tõelised SA-2 read, mis on rakendatud kõigile lahenditele.
- Täis-SA-2 algsetel domeenidel tuleneb sellest paberargumendiga. Tugevalt välistatud kandidaadi \(e\) puhul annab \(e\) ankrurida \(a\) lahtri grupi üle \(y_{a,e}\le x_e=0\). Seda sammu ei ole eraldi masinkontrollitud.
- Ülejäänud unikaalsete laudade puhul, millel on täpne konditsioneerimisjärgne tõend, kannab lemma sama järelduse paberil üle algsele mudelile. Ligikaudu 220 on kogu katsetatud unikaalsete laudade hulk.
- Kontrollvariant näitab, et sihtridade „hind“ on väike. Ankruid tuleb juurde 1–28, ridu kuni 2,2 korda rohkem ja need on endiselt väikesed LP-d. Seda tasub kasutada vaikimisi ekspordis.

### Otsused

- Tõstetud paketid on vormingu 1 laudade avaldatud põhitõendid. Vanad paketid jäävad alles ajaloo ja võrdluse jaoks.
- README väide sõnastatakse täpselt nii, nagu interpretatsioonis kirjas: masinkontrollitud on hõre SA-2 tugevatel domeenidel, paberil on tugevate välistuste tõste ja eksportimata lauad.
- Konditsioneerimise lemma lisatakse dokumenti `docs/ADAPTIVE_CERTIFICATE.md`.

### Lahtised küsimused

- **Kavandatud (pole tehtud):** täismasinkontroll algsetel domeenidel. Tugevalt välistatud kandidaatide paariveerud tuleb siis nulli suruda. Üks rida iga paari \((e, \text{ankru lahter})\) kohta, kokku kuni sadu ridu.
- Kas eksportija vaikimisi variant peaks ankurdama sihid kohe (42c moodi)?

### Reprodutseeritavus

- Tulemuste commit `fd9bc56`, eelregistreering ja kood `f827656`.
- Kaustast `experiments` (`PYTHONPATH="../.deps;.."`):
  - `python lifted_conditioning.py`;
  - järelanalüüs `python lifted_conditioning_control_bound.py`.
- Kontroll: `python -I -S verifier/verify_adaptive_certificate.py certificates/lifted/adaptive_lifted_certificate.json`.
- Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Juhuslikkust pole: mudel on ankrute järgi deterministlik.

## 2026-12-01 · Audit · Välise auditi parandused: kontrollija vead, väite ulatus ja koodikvaliteet

### Hüpotees

Kaks välist auditit (Claude'i veebiversioon, 2026-12-01) leidsid, et kontrollija loogika on korrektne: vastu võetud pakett tõendab ainulisuse või täpse lahendite arvu. Lisaks tõid auditid välja kitsaskohad.

- Tingimuslik samm on ümardus. See lahendati sammus 42c.
- Vigane sisend võis kontrollija kokku jooksutada ega lõppenud `ValueError`-iga. Võltsingurakend püüdis ainult `ValueError`-it.
- `export_count_certificates.py` docstring oli vananenud ja `highspy` puudus sõltuvuste hulgast.
- Ajalimiidid on seinakellaajas ja „murdtipp“ on numbriline väide.
- `exact_zero_dual` sõltub nimetajaheuristikast.
- `run_size` ei kontrollinud ümardatud punkte grupivõrranditega.

Eesmärk oli parandada need nii, et ükski senine tõend ei muutuks kehtetuks.

### Metoodika

- **Kontrollija.** `check_schema` kontrollib enne igasugust arvutamist iga välja tüübi:
  - täisarvud, aga mitte `bool`;
  - ratsionaalarvud kujul `p` või `p/q`, kus \(q>0\);
  - paarid `[a, b]` tingimusega \(a<b\);
  - failinimed ilma kaustata;
  - puuduvad väljad ja puuduv maatriksifail.
  
  Väljumiskood on 0 VALID, 1 INVALID (iga `ValueError`) ja 2 ERROR (muu erind ehk kontrollija viga; pakett jääb siis otsustamata).
- **Võltsingurakend.** Rakendil on kolm olekut ja ainult INVALID loetakse tagasilükkamiseks. Uued võltsingud: `unsorted_pair`, `zero_denominator_dual`, `float_anchor`, `missing_field` ja `missing_matrix_file`. Rakendit proovisime ka vana kontrollijaga.
- **Tugev duaal.** Uus funktsioon `zero_dual_certificate` (`sudoku_lp/lp_strict_dual.py`) proovib esmalt ratsionaliseeritud marginaale. Kui need ei sobi, kasutab see strict-slack duaali nullkuluga veergudel. Lahendus ümardatakse diaadilisele võrgule ja parandatakse täpselt sõltumatutel veergudel, nagu 42a eksportijas. Funktsiooni kasutavad mõlemad eksportijad. Varulahenduse proovimiseks andsime sisse nullmarginaalid.
- **Ümardatud punktid.** `rounded_point` asub `lp_multi_solution.py`-s ja seda kasutab ka `_timed` variant. Ümardatud LP-punkt peab rahuldama iga grupivõrrandi, muidu tekib `RuntimeError`.
- **Muud parandused.**
  - Eksportija salvestab ebaõnnestunud duaali korral `check_records`.
  - Docstring kirjeldab nüüd 42b kontrollijat.
  - `requirements.txt` sisaldab `highspy==1.16.0`.
  - Eelarve antakse `lp_219_diagnosis`-es parameetrina; monkeypatch on eemaldatud.
- **Koodikvaliteet.**
  - Eemaldasime 63 kasutamata importi ja 2 kasutamata muutujat. `ROOT` re-eksport kadus, nii et `lp_lowvar_pipeline` võtab `ROOT`-i nüüd moodulist `sudoku_lp.paths`.
  - Lisasime `.gitattributes` (LF), `pyproject.toml` (`pip install -e .`) ja GitHub Actionsi töövoo `verify.yml`. Selles on kontrollija ja võltsingud jälgitavatel pakettidel, pyflakes ning Nasty COUNT(1) ekspordi suitsutest.
  - README sai platvormiülesed käivitusjuhised ja jaotise „What is exact and what is measured“.
- **Kordusotsus.** Uue kontrollijaga kontrolliti kõik 898 kohalikku paketti. Võltsingud tehti 16 paketil: 10 jälgitavat, 4 tõstetud COUNT-paketti, #197−0 ja #219−59.

### Tulemused

- Kõik **898/898** paketti olid VALID.
- Võltsingukontroll läbis kõigil **16/16** paketil: 194 rakendatavat võltsingut lükati tagasi INVALID-ina ja ERROR-eid oli 0.
- Vana kontrollija andis viiel uuel võltsingul ERROR-i (`KeyError`, `ZeroDivisionError`, `TypeError`, `KeyError`, `FileNotFoundError`). Uus lükkab need kõik tagasi INVALID-ina.
- Jõuga käivitatud strict-slack varulahendus andis 324 kordajaga tugeva duaali, mille kontrollija võttis vastu. Esimene katse ebaõnnestus, sest põhi-LP tihedad veerud on sõltuvad (`choose_rows`). See parandati sõltumatute veergude valikuga.
- `rounded_point` andis #311−56 laual 64 ankru juures mõlemas torujuhtmes 2 lahendit, nagu varem.
- pyflakes oli kõigil jälgitavatel Pythoni failidel puhas. Kõik moodulid impordivad. Kolm skripti teevad tööd juba impordi ajal, nagu ka varem.
- Kontrollitud audititähelepanekud koodis:
  - lookahead-i `solve` viskab LP vea korral erindi, adaptive teeb `break` ja salvestab staatuse;
  - ajapiir on 15 s LP kohta;
  - tulemustes on 17 LP-staatust 1 (ajapiir) sammudes 8, 11 ja 24;
  - lõplik torujuhe (samm 34 ja hiljem) kasutas strict-slack varulahendust juba enne auditit.

### Interpretatsioon

Ükski parandus ei muutnud ühegi tõendi kehtivust. Muutus see, kuidas vigasele sisendile reageeritakse, ja see, et ümardusvabad paketid (42c) on nüüd avaldatud põhitõendid. Ajaloolised määrad (sertifitseeritud protsendid, ankrute arvud) jäävad mõõtmisteks, mis sõltuvad masinast, koormusest ja varasemate sammude nimetajaheuristikast. README ütleb seda nüüd otse. CI-d ja `pip install -e .` ei saanud kohapeal käivitada; need jooksevad esimese GitHubi pushi järel.

### Otsused

- Edaspidi lisatakse uued katsed nii, et jagatud kood läheb `sudoku_lp/`-sse. Olemasolevaid faile ei tõsteta ümber, sest logi käsud ja eelregistreeringu räsid viitavad praegustele teedele.
- Eelregistreeringu räsid kehtivad koristuse-eelsete versioonide kohta: commit'id kuni `4a3c440`; koristus `8ed09ae`.

### Lahtised küsimused

- Kas CI läheb GitHubis esimesel korral läbi (Linux, `pip install -e .`, HiGHS-i versioon)?
- Kas multi-solution torujuhe peaks salvestama täpsed murdarvulised tunnistajad (`exact_witness`) väidetele „murdtipp k ankru juures“?

### Reprodutseeritavus

- Commit'id:
  - `4cd8b6b` (kontrollija, rakend, eksportijad, varulahendus, `rounded_point`, README);
  - `8ed09ae` (impordid ja eelarveparameeter);
  - `e9ac4f4` (CI, `.gitattributes`);
  - `13ffc60` (`pyproject.toml`, juhised);
  - `f73bf23` (kordusotsuse väljund).
- Kordusotsus repo juurest: `sh results/step42/run_audit_reverify.sh`. Väljund on failides `results/step42/audit_verify_all.txt` ja `audit_tamper.txt`.
- Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0, pyflakes 4.0.3. Juhuslikkust pole.

## 2026-12-01 · Repo · Ingliskeelne logi ja selle kooskõla kontroll

See on infrastruktuurisamm, mitte katse. Kasutaja soovil on logi nüüd ka inglise keeles, sest repo läheb avalikuks.

- **Tehtud.** Fail `RESEARCH_LOG.en.md` tõlgib kõik 71 sissekannet. Pealkirjad, tabelid, arvud, lingid, koodiplokid ja commit'ide räsid on samad; arvud on inglise kujul (`1,419` ja `32.5`). Eestikeelne logi jääb kanooniliseks.
- **Kontroll.** [`check_log_translation.py`](docs/check_log_translation.py) võrdleb faile sissekande kaupa: kuupäevad, alapealkirjade ja tabeliridade arv, räsid, lingid, koodiplokid ja arvude hulk. Esimesel jooksul leidis see 20 erinevust. Need olid kontrollija vormingureeglite puudused (LaTeX-i koma, hulgad, tuhandete eraldaja) ja neli kohta, kus tõlge lisas arvu (näiteks „degree-2“ sõnade „teise astme“ asemel). Need parandati, ja nüüd on erinevusi 0. Kontroll jookseb ka CI-s.
- **Reegel.** AGENTS.md nõuab nüüd, et iga uus sissekanne läheb mõlemasse faili samas commit'is ja kontroll annab 0 erinevust.
- **Reprodutseeritavus.** Commit `98c0c9f`. Repo juurest: `python docs/check_log_translation.py` (ainult standardteek).

## 2026-12-01 · Pushieelne ülevaatus ja regressioonikontroll

### Hüpotees

Vigased tõendipaketid peavad andma INVALID-i ja õiged paketid peavad läbima. Täpne duaaliabi peab kontrollima ka üldise parema poole kordajaid. Samm 42c peab kasutama eelmise mudeli kontrollitud tõendeid.

### Metoodika

Rekonstrueerisime nõutud paariveerud ja lisasime nende puudumise kontrolli. Katsed hõlmasid vigast failinime, puuduvat paketti ja täielikult etteantud laudu mõlemas vormingus. Kiire duaali varulahendust sundisime sünteetilistel LP-del ning arhiivi adaptiivse laua eeltöötlusel. Võrdlesime sammu 42c väidete sõnastust mõlemas logis. Käivitasime uue COUNT-paketi ja tõstetud paketi ekspordi eraldi ajutistesse kaustadesse.

### Tulemused

Kõik 898 kohalikku paketti läbisid täpse kontrolli. Gitiga kaasas olnud 10 paketil lükati tagasi 130 rikutud koopiat ja ERROR-e oli 0. Mõlemad täisetteantud kontroll-lauad läbisid. Kolm duaali regressioonitesti läbisid. Arhiivilaua sunnitud strict-slack haru andis 324 ratsionaalset kordajat. Nasty COUNT(1) suitsutest läbis, samuti Norvigi #2 tõstetud uusekspordi kontroll ja rikketest. Kümne paketi CI sertifikaadikäsk töötas kohaliku Git Bashiga. Pyflakes, YAML-i kontroll ja eraldatud Windowsi koopia redigeeritav paigaldus läbisid.

### Interpretatsioon

Puuduv paariveerg oli varem ERROR-i allikas. Kiire duaalitee käsitles mitte-nullist parema poole väärtusi nagu ühtesid ning võis seetõttu muul kui 0/1 paremal poolel vale piiri tõendada. Tugeva duaali nullist erinevate kaalude valik võib jääda ebatäielikuks, kui vaikimisi nullkuluga veerud ei kirjelda optimaalse tahu tuge. Katses leidus sellisele mudelile täpne duaal etteantud õige toega. 42c ümardusvabadus puudutab täisarvulise välistuse sammu. Proovikordajate ratsionaliseerimine on lubatud, sest pakett kontrollitakse täpselt.

### Otsused

42c eksport kasutab kontrollitud lähtepaketi eeltöötluse tõendit ja sihte. Täpsustasime lemmast varasemate ringide induktsiooni ja vormingu tähendust mõlemas logis. CI leiab pakette Giti faililoendist ja proovib mõlemat eksporti.

### Lahtised küsimused

GitHub Actionsi majutatud jooks tuleb esimesel pushil kinnitada. Ülejäänud ingliskeelsete sissekannete sisuline audit jääb lahtiseks.

### Reprodutseeritavus

Katse commit e3b60b0e5df6d1b8fd09e6cfd8f97c529796548c. Käivita python -m unittest discover -s tests, python -I -S verifier/check_verifier_tamper.py ja python docs/check_log_translation.py. Ekspordi käsud on failis .github/workflows/verify.yml. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0, Pyflakes 4.0.3 ja setuptools 77.0.3. Uusi juhuarvuseemneid ei lisatud.

## 2026-12-01 · Repo · Esimene CI jooks: `verifier` puudus paigaldatud pakettide hulgast

- **Viga.** GitHub Actionsi esimeses jooksus kukkus `export-smoke` töö veaga `ModuleNotFoundError: No module named 'verifier'`. `pip install -e .` paigaldas ainult paketi `sudoku_lp`, kuid `lp_full_sa2_check.py` impordib kontrollija. Kohapeal varjas viga `PYTHONPATH`, mis sisaldab repo juurkausta.
- **Parandus.** `pyproject.toml` paigaldab nüüd paketid `sudoku_lp` ja `verifier`. Kontrolliti puhtas venv'is (`pip install -e . --no-deps --no-build-isolation`), kus `PYTHONPATH` sisaldas ainult `.deps`-i: ühiktestid, Nasty COUNT(1) eksport koos kontrolliga ja Norvigi #2 tõstetud eksport läbisid.
- Tõendeid ega tulemusi see ei mõjuta. GitHubi korduv jooks tuleb pärast pushi üle vaadata.

## 2026-12-01 · Repo · Värske klooni kontroll: kiirstardi viga, README ebakõlad ja lemma lünk

Väline kontroll (Claude'i veebiversioon) kloonis avaliku repo. Kõik 10 jälgitavat paketti olid VALID ja võltsingud PASS. Leitud probleemid ja parandused:

- **Viga: README kiirstart ei töötanud värskes kloonis.** `python experiments/lp_user_puzzle.py nasty` tõestas laua, kuid paketi kirjutamine kukkus, sest Gitist väljas olevat kausta `certificates/forum_sample/` kloonis pole. Viga salvestati tulemusena `pipeline_open`, mis näeb välja nagu „meetod ei tõestanud“. Parandus: `export()` loob kausta ise ja erind `pipeline()` sees annab tulemuse `pipeline_error`. CI-s polnud seda näha, sest suitsutest kirjutas kausta `$RUNNER_TEMP`; nüüd jookseb CI-s ka README kiirstart. Värskes kloonis: mõlemad järjestused `pipeline_proof` (96 ja 64 ankrut), kontrollija VALID.
- **README: ümardus.** Lause „no integer rounding step is used“ kehtis ainult kausta `certificates/lifted/` ja mitme lahendiga pakettide kohta. Teised paketid, ka need, mida pipeline kirjutab, sisaldavad tingimuslikke välistusi. Sõnastus parandati.
- **README: lauad.** „~220, of which 55“ ei klappinud tulemuste tabeliga (SA-2 vajas 71 lauda). Tabelisse lisati sammude 40–40b 100 uut lauda (22 eeltöötlusega, 78 SA-2-ga); kokku umbes 320 lauda, millest 149 vajas SA-2.
- **README: 898 paketti.** Väide polnud avalikust repost kontrollitav. Uus fail `docs/package_manifest.tsv` annab kõigi 898 kontrollitud paketi SHA-256 (JSON ja mõlemad maatriksid). README ütleb, et CI kontrollib jälgitavaid pakette ja teised tuleb uuesti genereerida.
- **Lemma lünk.** Summa võetakse üle kõigi 324 grupi, kuid kindlate lahtrite grupid on \(M\)-ist välja jäetud. Tõestusse lisati: kindla kandidaadi \(f\) jaoks \(w_f=x_t\), sest \(y_{t,f}=x_t x_f=x_t\); kontrollija kontrollib duaali ka kindlate kandidaatide veergudel.
- **Demo** on nüüd inglise keeles.

Tulemusi ega tõendeid see ei muuda.

## 2026-12-01 · Repo · Parandus: mitme lahendiga paketid ja ümardus README-s

Eelmise sissekande README parandus oli ebatäpne. Lause „the multi-solution packages are chains of exact LP duals only“ ei kehti paketi tasemel. `export_count_certificates.py` kirjutab endiselt `conditional_passes`, ja nelja laua COUNT-pakettides (#187−64, #218−41, #343−68, #97−37; nii `var_low` kui ka `lowvar_mid` paketis) on 1–2 tingimuslikku välistust. Ümardusvabad on ainult nende laudade `*_lifted_*` paketid (samm 42c). README ütleb nüüd: ümardusvaba on iga pakett, mille `conditional_passes` on tühi; see kehtib kausta `certificates/lifted/`, nelja `*_lifted_*` paketi ja 13 laua mitme lahendiga pakettide kohta. Leidis väline kontroll.

## 2026-12-02 · Samm 43 · Mudel, torujuhe ja kontrollija n × n laudadele

### Hüpotees

Mudelis on 9 × 9 laud kõvasti sisse kirjutatud (81 lahtrit, 324 rühma, sümbolid 1–9). Kui geomeetria tuleb laua suurusest, siis saab sama torujuhet ja sama kontrollijat kasutada 16 × 16 laudadel, ilma et 9 × 9 tulemused muutuksid.

### Metoodika

- **Geomeetria.** Uus moodul [`board.py`](sudoku_lp/board.py) annab n × n laua ühikud, naabrid, baasmaatriksi read, märgendid, sümbolid `1-9A-P` ja bitimaskiga lahendiotsingu. `BOARD9` kordab mooduli `lp_experiment_9x9` konstante.
- **Torujuhe ja eksport.** `collection_job` valib laua vihjete arvu järgi. Ühesuse eelkontroll jääb ainult 9 × 9 lauale, sest 16 × 16 laual ei lõpetanud tavaline otsing 100 sekundiga. Muudel suurustel saab viiteks esimene täisarvuline skautpunkt ja ühesust tõendab sertifikaat. `export()` kirjutab välja `size` ainult siis, kui laud pole 9 × 9.
- **Kontrollija.** [`verify_adaptive_certificate.py`](verifier/verify_adaptive_certificate.py) loeb välja `size` (vaikimisi 9; lubatud 4, 9, 16 ja 25) ja tuletab sellest rühmade paigutuse, sümbolid ning maatriksi mõõtmed. Kontrollija kasutab endiselt ainult standardteeki.
- **Kontrollkatsed.** Kõik 898 kohalikku paketti kontrolliti uue kontrollijaga ja võltsingud tehti samadele 16 paketile mis auditi ajal. Nasty-laud jooksis uuesti mõlema järjestusega. Uus test [`test_board.py`](tests/test_board.py) võrdleb 9 × 9 geomeetriat vanade konstantidega ning kontrollija rühmi maatriksi ridadega suurustel 4, 9 ja 16.
- **16 × 16 laud.** Andmestiku Scaled Sudoku Instances laud `scaled_16x16_000001` (94 vihjet) jooksis torujuhtme kaudu muutmata.

### Tulemused

| Kontroll | Tulemus |
|---|---|
| Kohalikud paketid | 898 / 898 VALID |
| Võltsingud (16 paketti) | lõppkood 0, 226 INVALID |
| Nasty `var_low` | 96 ankrut, 132 LP-d, pakett baithaaval sama |
| Nasty `lowvar_mid` | 64 ankrut, 131 LP-d, pakett baithaaval sama |
| `scaled_16x16_000001` | 148 lahtist lahtrit → 0 pärast tingimuslikke LP-sid, 26 s |

Võltsinguid on 32 rohkem kui auditi ajal (194), sest testikomplektis on paketi kohta kaks uut juhtumit: `missing_pair_column` ja `unsafe_matrix_name`. Auditi väljundist ei kadunud ühtegi rida. Artefaktid on kaustas [`results/step43`](results/step43).

### Interpretatsioon

Üldistus ei muutnud 9 × 9 tulemusi. 16 × 16 laud lahenes juba tingimuslike LP-dega, nii et 16 × 16 SA-2 eksport ja kontrollija pole päris laual veel läbi proovitud. Neid kontrollib praegu ainult ühiktest.

### Otsused

- 9 × 9 paketid jäävad samaks; teiste suuruste paketid kannavad välja `size`.
- Raskemad 16 × 16 lauad tehakse olemasolevast lauast vihjete eemaldamisega, uusi andmeid alla laadimata.

### Lahtised küsimused

- **Käimas:** [`harder_16x16.py`](experiments/harder_16x16.py) eemaldab vihjeid juhuslikus järjekorras (seeme 43). Eemaldus jääb kehtima, kui propagatsioon ja tingimuslikud LP-d lahendavad laua endiselt üheselt. Tulemuseks on laud, mida ükski edasine eemaldus tingimuslike LP-dega ei lahenda.
- **Kavandatud:** selle laua ühe vihje võrra väiksemad variandid lähevad SA-2 torujuhtmesse. Kui sertifikaat tekib, on see esimene 16 × 16 SA-2 tõend; kui ei teki, jääb lahtiseks, kas laual on mitu lahendit.

### Reprodutseeritavus

Katse commit 0de52be. Käivita repo juurest `sh results/step43/run_regression.sh`, `python experiments/lp_user_puzzle.py --out results/step43/nasty_regression.json nasty`, `python experiments/lp_user_puzzle.py --out results/step43/scaled16.json scaled16` ja `python -m unittest discover -s tests`. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Juhuarvuseeme 43 (`harder_16x16.py`).

## 2026-12-02 · Samm 43b · 16 × 16: vihjete eemaldamine ja esimene SA-2 jooks

Jätk sammule 43 (seal „käimas“ ja „kavandatud“).

### Hüpotees

Laualt `scaled_16x16_000001` vihjeid eemaldades saab ühese lahendiga laua, mida tingimuslikud LP-d ei lahenda. Sellisel laual peaks SA-2 torujuhe andma täpse tõendi.

### Metoodika

- **Eemaldamine.** [`harder_16x16.py`](experiments/harder_16x16.py) proovis kõik 94 vihjet juhuslikus järjekorras (seeme 43). Eemaldus jääb kehtima, kui propagatsioon ja tingimuslikud LP-d lahendavad laua.
- **SA-2.** Variant, kus pärast tingimuslikke LP-sid jäi kõige vähem lahtiseid lahtreid (eemaldatud r7c15=E), läks torujuhtmesse `lp_user_puzzle.py` mõlema järjestusega.
- **Sõltumatu kontroll.** Uus skript [`count_solutions_milp.py`](experiments/count_solutions_milp.py) loendab lahendeid täisarvulise programmeerimisega (HiGHS MIP ja välistavad lõiked), SA-2-st sõltumatult. Kontrollisime algset lauda, SA-2 varianti (kuni 10 lahendit) ja kõiki 94 ühe vihje võrra väiksemat varianti (kuni 2 lahendit).

### Tulemused

| Kontroll | Tulemus |
|---|---|
| Eemaldamine, 94 katset | 0 jäi kehtima; lahtiseid lahtreid 116–155, 67 min |
| r7c15=E eemaldatud, `var_low` | 128 ankrut: täisarvuline skautpunkt, valede kandidaatide mass 86; kõik 413 kandidaati (190 444 rida): murdosaline, 41 min |
| r7c15=E eemaldatud, `lowvar_mid` | täielik tõste: LP ajapiir 3600 s |
| MILP, algne laud | 1 lahend, 2 s |
| MILP, r7c15=E eemaldatud | ≥ 10 lahendit, 10 s |
| MILP, kõik 94 varianti | igaühel ≥ 2 lahendit, 87 s |

Artefaktid on kaustas [`results/step43`](results/step43). Fail `harder16_seed43_minimal.sdk.txt` on algne laud, sest ühtegi vihjet ei eemaldatud.

### Interpretatsioon

Hüpotees ei pidanud. Algne laud on minimaalne: iga vihje eemaldamisel tekib mitu lahendit. Seega ei saa sellest lauast eemaldamisega raskemat ühese lahendiga lauda. SA-2 jooksu murdosaline punkt oli mitme lahendiga laual ega ole vastunäide ühese lahendiga laudade kohta käivale väitele. Jooks näitas ka mahtu: täielik 16 × 16 tõste võttis 41 minutit ja teise järjestusega ületas ajapiiri.

### Otsused

- Raskemaid ühese lahendiga 16 × 16 laudu tuleb otsida mujalt: kas genereerida või võtta teisi andmestiku laudu.
- Kõigepealt kontrollib lahendite arvu MILP ja alles siis lähevad lauad SA-2 torujuhtmesse.

### Lahtised küsimused

- **Kavandatud:** ühese lahendiga lauad, mida tingimuslikud LP-d ei lahenda. Valikud on lahendusruudustikust vihjete eemaldamine MILP ühesuskontrolliga või teised Scaled Sudoku Instances lauad (allalaadimiseks on vaja luba).
- Kas täielik 16 × 16 tõste mahub ühe tunni LP piiri sisse, kui lahtiseid kandidaate on 400 või rohkem?

### Reprodutseeritavus

Katse commit 06d809f. Repo juurest: `python experiments/harder_16x16.py --seed 43`, `python experiments/lp_user_puzzle.py --out results/step43/scaled16_minus_r7c15.json results/step43/scaled16_minus_r7c15.sdk.txt`, `python experiments/count_solutions_milp.py results/step43/scaled16_minus_r7c15.sdk.txt --limit 10` ja `python experiments/count_solutions_milp.py data/scaled_16x16_000001.sdk.txt --children`. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Juhuarvuseeme 43; skautpunkti seeme 0.

## 2026-12-02 · Samm 43c · 16 × 16: kas murdosaline skautpunkt on lahendite kumeras kattes?

Parandab sammu 43b tõlgendust. Küsimuse tõstatas kaasautor: murdosaline punkt mitme lahendiga laual võib olla lahendite kumer kombinatsioon. Vastunäide oleks ainult punkt, mis jääb lahendite kumerast kattest väljapoole.

### Hüpotees

Sammu 43b täieliku tõste murdosaline skautpunkt (var_low, kõik 413 ankrut) kuulub lahendite hulga S kumerasse kattesse. Kui LP väärtus sihifunktsiooniga c on väiksem kui c·x miinimum üle S, on punkt kattest väljas ja SA-2 pole sellel laual täpne.

### Metoodika

- **Laud ja eeltöötlus:** sama, mis sammus 43b (`scaled16_minus_r7c15`; 116 lahtist lahtrit, 413 kandidaati).
- **Kõik lahendid:** MILP koos välistavate lõigetega ilma ülempiirita. See on ainult katse liigitamiseks, mitte tõestuse osa.
- **Skaut-LP:** var_low järjestus 128 baaspunktist, täielik tõste (190 444 × 83 301) ja sama skautkulu c (seeme 0) nagu torujuhtmes, HiGHS IPM koos crossoveriga.
- **Võrdlus:** LP väärtus vs c·x täpne miinimum üle S. Kui S on täielik, arvutatakse ka punkti L1-kaugus kumerast kattest (LP kaalude üle). Skript [`hull_check_16x16.py`](experiments/hull_check_16x16.py) commititi enne jooksu.

### Tulemused

| Suurus | Väärtus |
|---|---|
| Lahendeid (täielik loend) | 548, 6 min |
| Skaut-LP väärtus | −1381,9999995 |
| c·x miinimum üle S | −1382 (saavutab üks lahend) |
| Vahe | \(4{,}7\cdot10^{-7}\) |
| L1-kaugus kattest | 0 (\(-1{,}2\cdot10^{-7}\)) |
| Suurim kõrvalekalle täisarvust | \(1{,}007\cdot10^{-8}\) |
| Skaut-LP aeg | 1710 s |

Artefaktid: [`hull_check.jsonl`](results/step43/hull_check.jsonl) ja punkt `hull_check_point.npy`.

### Interpretatsioon

Punkt ei ole kattest väljas: LP väärtus võrdub numbrilise täpsuse piires miinimumiga üle S ja punkt on see üks lahend, mis miinimumi saavutab. Selle punkti suurim kõrvalekalle täisarvust on \(1{,}007\cdot10^{-8}\), aga torujuhtme täisarvulisuse lävi on \(10^{-8}\). Seega oli sammu 43b „murdosaline“ punkt tõenäoliselt ümardusviga suure LP ümber, mitte tõeliselt murdosaline. Sammu 43b punkti ei salvestatud, nii et seda ei saa otse kontrollida. Sellel laual vastunäidet ei leitud. See ei tõesta, et SA-2 projektsioon on S kumer kate; see näitab vaid, et selle sihifunktsiooni optimum on kattes.

### Otsused

- Sammu 43b sõna „murdosaline“ tuleb lugeda nii: lävi \(10^{-8}\) ületati, punkt võib olla täisarvuline numbrilise vea piires.
- 16 × 16 jooksudel salvestatakse edaspidi skautpunkti suurim kõrvalekalle täisarvust. Läve muudetakse ainult eelnevalt registreeritud otsusega, sest see on osa torujuhtmest.

### Lahtised küsimused

- Kas suurema tõste numbriline täpsus vajab teistsugust läve (näiteks \(10^{-6}\) koos täpse kontrolliga), et ühese lahendiga 16 × 16 laudu mitte valesti „lahtiseks“ jätta?
- SA-2 täpsus mitme lahendiga 16 × 16 laudadel (COUNT): 548 lahendiga laud on selleks liiga suur; vaja on 2–3 lahendiga laudu.

### Reprodutseeritavus

Katse commit 48b2c6e (skript enne jooksu), tulemused f868ad4. Repo juurest: `python experiments/hull_check_16x16.py`. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Skautpunkti seeme 0, baaspunktide seemned 0–127.

## 2026-12-02 · Samm 44 · Eelregistreering: raskeimad Scaled Sudoku 16 × 16 lauad

Kirjutatud enne ühegi tulemuse nägemist. Jätkab sammu 43b otsust otsida ühese lahendiga 16 × 16 laudu mujalt.

### Hüpotees

- **H1.** Kõigil valitud laudadel on avaldatud lahend korrektne ja MILP leiab täpselt ühe lahendi.
- **H2.** Vähemalt üks valitud laud jääb pärast propagatsiooni ja tingimuslikke LP-sid lahtiseks.
- Lahtiste lahtrite arvud ja ajad on kirjeldavad.

### Metoodika

- **Andmed.** [Scaled Sudoku Instances](https://github.com/zayenz/scaled-sudoku-instances/tree/a8596ccaa29587c821c1ccf29225a66a7b4d5a13) commit a8596cc (MIT), kaust `base/16x16`: 10 000 minimaalset ühese lahendiga lauda. Andmestiku raskusklassid: DomBS 6579, DomDS 1885, UNSOLVED 1514, BndDS 12, BndBS 6, Dom 4. Senine laud `puzzle-000001` on klassis DomBS.
- **Valik.** Klassi UNSOLVED (ükski andmestiku propagatsioon ei lahenda ilma otsinguta) 30 esimest lauda failitee järjekorras. Meie meetodiga valikut ei tehta.
- **Sõelumine.** [`scaled16_screen.py`](experiments/scaled16_screen.py): avaldatud lahendi kontroll, MILP lahendite arv (kuni 2, ainult liigitamiseks), lahtised lahtrid pärast propagatsiooni ja tingimuslikke LP-sid.
- **Edasi (samm 44b).** Lahtiseks jäänud lauad lähevad SA-2 torujuhtmesse muutmata kujul: järjestused var_low ja lowvar_mid, ankrute sammud 64, 96, 128 ja kõik, täisarvulisuse lävi \(10^{-8}\). Lisaks salvestatakse skautpunkti suurim kõrvalekalle täisarvust. Läve ei muudeta.

### Tulemused

Veel pole.

### Interpretatsioon

Veel pole.

### Otsused

- Andmed on väljaspool repot (`C:\stuff\scaled-sudoku-instances`, hõre kloon kaustast `base/16x16`); repo viitab commitile.

### Lahtised küsimused

- **Kavandatud:** sõelumine (30 lauda), siis SA-2 lahtistel laudadel.

### Reprodutseeritavus

Skript commititakse enne jooksu; räsi tuleb tulemuste sissekandesse. Andmed: `git clone --filter=blob:none --sparse https://github.com/zayenz/scaled-sudoku-instances.git`, `git sparse-checkout set base/16x16`, `git checkout a8596ccaa29587c821c1ccf29225a66a7b4d5a13`. Käivitus: `python experiments/scaled16_screen.py PATH --count 30`. Juhuarvuseemneid ei kasutata.

## 2026-12-02 · Samm 44 · Tulemused: sõelumine ja SA-2 jooksu algus

Sammu 44 eelregistreeringu tulemused (commit 396590f).

### Hüpotees

Sama mis eelregistreeringus: H1 (avaldatud lahend korrektne ja üks lahend) ja H2 (vähemalt üks laud jääb pärast tingimuslikke LP-sid lahtiseks).

### Metoodika

Nagu eelregistreeringus. 30 lauda klassist UNSOLVED, `chunk-0001` failid `puzzle-000004` … `puzzle-000172`. Lahtiseks jäänud lauad läksid SA-2 torujuhtmesse kandidaatide arvu kasvavas järjekorras ([`sa2_order.txt`](results/step44/sa2_order.txt)). Torujuhe salvestab nüüd iga etapi skautpunkti suurima kõrvalekalde täisarvust (`max_deviation`); otsustes seda ei kasutata.

### Tulemused

| Mõõdik | Tulemus |
|---|---|
| Avaldatud lahend korrektne | 30 / 30 |
| MILP: täpselt üks lahend | 30 / 30 |
| Lahtised lahtrid pärast propagatsiooni | 118–153 |
| Lahendatud tingimuslike LP-dega | 20 / 30 |
| Lahtiseks jäänud | 10 / 30 |
| Lahtiseid lahtreid lahtistel laudadel | 116–149 |
| Kandidaate lahtistel laudadel | 450–647 |
| Tingimuslike LP-de aeg laua kohta | 13–66 s |

Lahtised lauad: `puzzle-000146` (450 kandidaati), `000158` (479), `000063` (491), `000004` (567), `000100` (574), `000087` (599), `000085` (617), `000143` (617), `000141` (634), `000079` (647). Andmed: [`scaled16_screen.jsonl`](results/step44/scaled16_screen.jsonl).

### Interpretatsioon

H1 ja H2 kehtivad. Kaks kolmandikku andmestiku raskeimast klassist lahenevad juba tingimuslike LP-dega; ülejäänud kümme on esimesed ühese lahendiga 16 × 16 lauad, kus on vaja SA-2 tõstet. Kõigil neist on kandidaate rohkem kui sammu 43c laual (413), kus täielik tõste võttis 29–41 minutit.

### Otsused

- SA-2 torujuhe jookseb kõigil kümnel laual järjest, ühes protsessis (samm 44b).

### Lahtised küsimused

- **Käimas:** samm 44b. Mitmel laual tuleb tõend ankrute etappidel 64–128 ja kas täielik tõste mahub ühe tunni LP piiri sisse?

### Reprodutseeritavus

Sõelumise commit 396590f. Käivitus: `python experiments/scaled16_screen.py C:\stuff\scaled-sudoku-instances --count 30`. SA-2 jooks: `python experiments/lp_user_puzzle.py --out results/step44/sa2.json` ja failis `sa2_order.txt` olevad lauad. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Juhuarvuseemneid ei lisatud.

## 2026-12-02 · Kavandatud uurimissuund · Väikseima piisava ankruhulga leidmine

See on kavandatud suund, mitte tehtud katse. Ettepaneku tegi kasutaja sammu 44b jooksu ajal: pärast 16 × 16 katseid minna tagasi ankrute valiku juurde ja töötada välja meetod, mis leiab tõendi jaoks väikseima vajaliku ankruhulga. Samm 44b jookseb muutmata kujul lõpuni.

### Eesmärk

Leida ankrute hulk \(S\), mille korral hõreda tõste ühesus-LP väärkaal on null, ja seda võimalikult väikese \(|S|\)-ga. Lõpptulemuseks on reegel, mis valib sellise hulga ilma täielikku tõstet lahendamata. Väikseimad hulgad, mis leitakse kallite meetoditega, on selle reegli hindamise andmed.

### Mida varasemad sammud ütlevad

- **Ridade ℓ1-duaal ei ole ankrute mõttes hõre (samm 27a).** Laual nr 196 kasutas ℓ1-minimaalne duaal 228 ankrut 232-st.
- **Ankrugruppide ümberkaalumine vähendab hulka (sammud 30a ja 31b).** Laual nr 196 vähenes hulk viie vooruga 220-lt 83-le ja 83 ankru tõend kontrolliti. Vähenemine aeglustus ja iga voor oli täismudeli LP (1 138–2 019 s koormuse all). 83 on ülempiir, mitte miinimum.
- **Ablatsioon (samm 40c (c)).** 44 laual, kus `lowvar_mid` tõestas 64 ankruga, jäi pärast eemaldamist pöördjärjekorras alles mediaanina 44,5 ankrut. Jaotus oli kahetipuline: 13–25 ja 45–58. Teisi järjekordi ei proovitud.
- **Alampiiri pole ühelgi laual.** Kõik senised arvud on ülempiirid.

### Kavandatud osad

1. **Ülempiirid.** Ühel laudade komplektil võrreldakse ankrugruppide ümberkaalumist, ablatsiooni mitmes järjekorras ja nende kombinatsiooni (ümberkaalumine, siis allesjäänud hulga ablatsioon).
2. **Alampiirid.** Hädavajalik ankur on selline, ilma milleta ei piisa ka kõigist ülejäänud ankrutest. Iga piisav hulk sisaldab kõiki hädavajalikke ankruid, nii et nende arv on alampiir. Täpse miinimumi võiks anda segatäisarvuline mudel ankrute binaarmuutujatega duaalil. Enne seda tuleb kaasuurijaga kokku leppida, sest MILP-i on seni lubatud ainult liigitamiseks. Siin valiks see ankruid, tõend oleks endiselt valitud hulga LP duaal.
3. **Ennustav reegel.** Kas väikseimate hulkade struktuuri (paiknemine, üksused, rollid sammu 35 mõttes, sammu 40c seotud paarid) saab ennustada ilma täieliku tõsteta? Reegel eelregistreeritakse ja seda hinnatakse uutel laudadel.
4. **GPU kiirendina.** Ümberkaalumise voorud on täieliku tõste LP-d, 16 × 16 laudadel üle tunni (samm 44b). Esimest järku meetod (PDLP) GPU-l võiks need lahendada ligikaudu. Ligikaudsest duaalist piisab ankrute valimiseks, sest tõend tehakse valitud hulgal CPU-l täpselt ja kontrollija jääb samaks. GPU tulemus ei ole tõendusahela osa.

### Kavandatud järjekord

1. Kerge kontroll ilma uute LP-deta: mitu ankrut 96-st kasutab laua `puzzle-000146` täpse tõendi duaal (samm 44b).
2. 9 × 9 võrdlus sammu 40c (c) 44 laual: ümberkaalumine, juhuslikud ablatsioonijärjekorrad ja hädavajalike ankrute alampiir.
3. GPU teostatavus: ühe 9 × 9 täieliku tõste LP lahendamine GPU PDLP-ga ning täpsuse ja aja võrdlus HiGHS-iga. Allalaadimiseks küsitakse luba eraldi.
4. 16 × 16 lauad, mida samm 44b ei tõestanud: GPU-ga valitud ankrud ja täpne tõend CPU-l.

### Piirangud

- Iga katse eelregistreeritakse. Heuristikat ei häälestata laua kaupa.
- Ankrute lisamine peaks tõstet ainult tugevdama. See monotoonsus tuleb enne alampiiride kasutamist kontrollida.
- Duaal ei ole ühene, seega annab üks duaal ühe piisava hulga, mitte tingimata väikseima.
- PDLP täpsus on ligikaudu \(10^{-4}\)–\(10^{-8}\). Duaali toe lävi mõjutab valikut ja tuleb fikseerida enne katset.

## 2026-12-03 · Samm 44b · SA-2 kümnel lahtisel 16 × 16 laual: üks tõend, ülejäänud ajapiiril

Sammu 44 eelregistreeringu teine osa (commit 396590f) ja sammu 44 tulemuste sissekande jätk. Jooks peatati kasutaja palvel pärast umbes 20 tundi; kolm lauda jäid jooksmata.

### Hüpotees

Eelregistreeringus oli see osa kirjeldav: kas SA-2 torujuhe tõestab lahtiseks jäänud lauad ja millisel ankrute etapil. Lisaks salvestati iga etapi `max_deviation`.

### Metoodika

- **Lauad:** sammu 44 kümme lahtist lauda kandidaatide arvu kasvavas järjekorras ([`sa2_order.txt`](results/step44/sa2_order.txt)).
- **Torujuhe:** muutmata, commit 4326544. Järjestused var_low ja lowvar_mid, etapid 64, 96, 128 ja kõik kandidaadid, skautimis-LP seemnega 0, täisarvulisuse lävi \(10^{-8}\), ühe LP ajapiir 3 600 s. Üks protsess, muid raskeid töid samal ajal ei jooksnud.
- **Kontroll:** tõendipaketid kontrolliti standardteegi kontrollijaga (`python -I -S`) ja lahendit võrreldi andmestiku `solution_grid`-iga.
- **Kõrvalekalle eelregistreeringust:** jooks peatati 2026-12-03 kell 08:44 kasutaja palvel. Laua `000085` lowvar_mid jäi pooleli (täielik tõste oli jooksnud umbes 2 tundi) ning laudu `000143`, `000141` ja `000079` ei jooksutatud. Faili `sa2.json` ei kirjutatud, sest see kirjutatakse jooksu lõpus; tulemused on failides [`sa2_stdout.txt`](results/step44/sa2_stdout.txt) ja [`sa2.progress.jsonl`](results/step44/sa2.progress.jsonl).

### Tulemused

| Laud | Kandidaate | var_low | lowvar_mid |
|---|---:|---|---|
| `000146` | 450 | tõend 128 ankruga, 371 s | tõend 96 ankruga, 305 s |
| `000158` | 479 | 128 ankru LP ajapiiril, 3 777 s | 96 ankru LP: HiGHS „Solve error“, 479 s |
| `000063` | 491 | täielik tõste ajapiiril, 3 737 s | täielik tõste ajapiiril, 3 726 s |
| `000004` | 567 | täielik tõste ajapiiril, 3 819 s | täielik tõste ajapiiril, 3 806 s |
| `000100` | 574 | täielik tõste ajapiiril, 3 793 s | täielik tõste ajapiiril, 10 600 s |
| `000087` | 599 | täielik tõste ajapiiril, 3 898 s | täielik tõste ajapiiril, 21 096 s |
| `000085` | 617 | täielik tõste ajapiiril, 3 817 s | peatatud |
| `000143`, `000141`, `000079` | 617–647 | jooksmata | jooksmata |

- **`000146`:** mõlemad paketid on kehtivad (VALID): 59 344 × 48 321 (var_low) ja 44 624 × 37 963 (lowvar_mid), kummaski 1 997 propagatsiooni- ja 39 tingimuslikku välistust. Mõlema lahend langeb kokku avaldatud lahendiga.
- **Murdosalised etapid:** kõik 64–128 ankru etapid, mis lõppesid, olid peale `000146` tõendite murdosalised. `max_deviation` oli 0,486–0,500; ainus erand oli `000146` var_low 96 ankruga (0,333).
- **Sparse etappide LP ajad:** 11–223 s.
- **Täielik tõste:** ükski täieliku tõste LP ei lõppenud; seega pole ühelgi laual teada, kas täielik tõste annab täisarvulise punkti.
- **Ajapiiri ületamine:** kahel lowvar_mid jooksul (`000100` ja `000087`) teatas HiGHS ajapiirist alles 2,9 ja 5,9 tunni järel. Samal ajal kasutas protsess ühte tuuma ja 11,5 GB mälu.

### Interpretatsioon

- Kümnest lahtisest lauast tõestas torujuhe ühe. Kuuel ülejäänud laual, millel jooks algas, ei andnud ükski lõppenud 64–128 ankru etapp täisarvulist punkti ja täielik tõste (491–617 kandidaati) ei mahu CPU HiGHS-i sisepunktimeetodiga ühe tunni sisse.
- See ei ole vastunäide meetodile: murdosalist täieliku tõste punkti ei nähtud. Tulemus näitab arvutusliku piiri, mitte relaksatsiooni nõrkust.
- Ajapiiri ületamise põhjus on kinnitamata. Hüpotees: ajapiiri ei kontrollita mõnes HiGHS-i faasis (näiteks crossover'is). Täielik tõste on mõlemas järjestuses sama mudel teises reajärjekorras, nii et erinevus tuleb tõenäoliselt numbrikast, mitte mudelist.
- Ulatus: üks andmestik, üks lahendaja, üks seeme.

### Otsused

- Jooks peatati; seda ei jätkata samal kujul.
- Järgmine suund on kavandatud ankrute valik (kavandatud sissekanne „Väikseima piisava ankruhulga leidmine“, 2026-12-02) ja GPU kiirendina.
- `000146` paketid jäävad Gitist välja jäetud kausta `certificates/forum_sample/`.

### Lahtised küsimused

- Kas täielik tõste tõestab laudu `000063`–`000085`, kui LP saab lõpuni joosta (ilma ajapiirita või GPU abil)? Eraldi eelregistreeritud katse.
- Miks ületas HiGHS ajapiiri ja miks andis `000158` lowvar_mid 96 ankru juures „Solve error“? Kontrollida HiGHS-i logiga.
- Kas `000146` pakett läheb jälgitavate pakettide hulka ja CI kontrolli?

### Reprodutseeritavus

Koodi commit 4326544ab549f0ad92479a4e0398f1735dbfd19a. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0, Intel i7-13700K. Skautimise seeme 0, muid juhuarvuseemneid ei kasutatud. Andmed: Scaled Sudoku Instances commit a8596cc.

```powershell
$env:PYTHONPATH = ".deps;."
python experiments/lp_user_puzzle.py --out results/step44/sa2.json (Get-Content results/step44/sa2_order.txt)
python -I -S verifier/verify_adaptive_certificate.py certificates/forum_sample/user_puzzle-000146.sdk_pipeline_lowvar_mid_96_certificate.json
```

## 2026-12-03 · Samm 45a · Kas `000146` tõendi duaal näitab vajalikke ankruid?

Kavandatud suuna „Väikseima piisava ankruhulga leidmine“ (2026-12-02) esimene samm. Uusi LP-sid ei lahendatud.

### Hüpotees

Kui sammu 44b täpse tõendi duaalis on ankruid, mille kõigi ridade kordaja on null, ei ole neid ankruid tõendis vaja. Nende arv oleks väikseima piisava hulga esimene ülempiir.

### Metoodika

Loeti laua `puzzle-000146` kaks paketti (lowvar_mid 96 ja var_low 128 ankruga) ja loendati duaali nullist erinevad kordajad ning ankrud, millel on vähemalt üks nullist erinev kordaja.

### Tulemused

| Pakett | Ridu | Nullist erinev duaal | Ankruid | Duaalis kasutatud ankruid |
|---|---:|---:|---:|---:|
| lowvar_mid 96 | 44 624 | 44 624 | 96 | 96 |
| var_low 128 | 59 344 | 59 344 | 128 | 128 |

### Interpretatsioon

Mõlema paketi duaalis on kõik kordajad nullist erinevad. See tuleneb meetodist: range vahega duaal (samm 29) otsib sisepunkti, mitte hõredat duaali. Seetõttu ei ütle olemasolev tõend midagi selle kohta, milliseid ankruid on vaja. Hüpotees jäi kontrollimata, mitte ei lükatud ümber.

### Otsused

- Vajalike ankrute leidmiseks on vaja hõredat duaali (sammu 30a ankrugruppide ümberkaalumine, [`lp_group_sparse_dual.py`](experiments/lp_group_sparse_dual.py)) või ablatsiooni (samm 40c (c), [`lp_anchor_ablation.py`](experiments/lp_anchor_ablation.py)). Mõlemad vajavad uusi LP-sid ja eelregistreeringut.

### Lahtised küsimused

- **Kavandatud:** ümberkaalumine ja ablatsioon laua `000146` 96 ankru mudelil ning sammu 40c (c) 44 laual.

### Reprodutseeritavus

Paketid tulevad koodist commit'is 4326544ab549f0ad92479a4e0398f1735dbfd19a (samm 44b). Loendus: [`count_dual_anchors.py`](experiments/count_dual_anchors.py), commit deda5f726737fdd5725d29b3e707119bd531370d, Python 3.12.10, ainult standardteek. Juhuarvuseemneid ei kasutatud.

```powershell
python experiments/count_dual_anchors.py certificates/forum_sample/user_puzzle-000146.sdk_pipeline_lowvar_mid_96_certificate.json certificates/forum_sample/user_puzzle-000146.sdk_pipeline_var_low_128_certificate.json
```

## 2026-12-03 · Samm 45b · Ankrugruppide ümberkaalumine ja ablatsioon laual `000146`: meetod ei skaleeru 16 × 16 peale, vähemalt hetkel

Jätkab sammu 45a otsust. Katse jõudis ainult suitsutestini; eelregistreeringut ei commititud ja täisjooksu ei tehtud. Siin on kirjas, mida suitsutest ja sellele järgnenud diagnostika näitasid.

### Hüpotees

Sammu 30a ankrugruppide ümberkaalumine (`group_sparse_dual`) ja sammu 40c (c) ablatsioon leiavad laua `puzzle-000146` 96 lowvar_mid ankrust väiksema hulga, mille väärkaal on endiselt null. Kavandatud hüpoteesid: H1 alla 96 ankru, H1b kuni 64 ankrut, H2 ablatsioon eemaldab pärast ümberkaalumist veel ankruid, H3 lõpliku hulga tõend läbib kontrollija.

### Metoodika

- **Mudel:** eeltöötlus, 128 baaspunkti ja lowvar_mid järjestus arvutati uuesti nagu torujuhtmes; 96 ankru sildid pidid kattuma sammu 44b omadega.
- **Suitsutest:** üks ümberkaalumise voor (kaalud 1) ja kaks ablatsioonisammu, ilma tõendita. HiGHS IPM nagu torujuhtmes.
- **Diagnostika pärast suitsutesti:** sammu 44b range vahega duaal arvutati uuesti ja kontrolliti hõreda duaali kitsenduste vastu; seejärel lahendati `group_sparse_dual` uuesti IPM-iga ilma presolve'ita ja simpleksmeetodiga (ajapiir 3600 s).

### Tulemused

| Samm | Tulemus | Aeg |
|---|---|---:|
| Ümberehitus, 96 ankru väärkaal | sildid kattuvad, väärkaal \(-1{,}3 \cdot 10^{-12}\) | 57 s |
| Osa A voor 0, IPM | „Infeasible“, valitud 0 ankrut | 91 s |
| Ablatsiooni 1. samm (95 ankrut), IPM | ei lõppenud, peatati | üle 2 h |
| Range vahega duaal | Optimal, \(\delta = 1\); võrdusjääk \(3{,}3 \cdot 10^{-8}\), võrratused rahuldatud | 149 s |
| `group_sparse_dual`, IPM ilma presolve'ita | „Infeasible“ | 97 s |
| `group_sparse_dual`, simpleks | ajapiir | 3600 s |

Mudel: 44 624 rida, 37 963 veergu, 2 130 tihedat veergu. Väljundid: [`anchor_minimal_000146_smoke.jsonl`](results/step45/anchor_minimal_000146_smoke.jsonl), [`group_sparse_diag_000146.txt`](results/step45/group_sparse_diag_000146.txt).

### Interpretatsioon

- Hõreda duaali ülesanne on lubatav, sest range vahega duaal rahuldab selle kitsendusi (\(t_a\) on piiramata). HiGHS-i „Infeasible“ on seega numbriline tõrge, mitte ülesande omadus.
- Ablatsioon üksikute LP-dega on 16 × 16 laual praegusel kujul liiga aeglane: esimene 95 ankru LP ei lõppenud kahe tunniga, kuigi 96 ankru LP lahenes 57 sekundiga. 96 sammu võtaks päevi.
- Järeldus ulatub ainult sellele lauale ja nendele HiGHS-i seadistustele. H1–H3 jäid kontrollimata, mitte ei lükatud ümber.

### Otsused

- 16 × 16 ankrute minimeerimine pannakse ootele. Järgmisena jätkatakse 9 × 9 laudadega (sammu 40c (c) 44 lauda), kus LP-d on kiired ja meetodit saab edasi arendada.

### Lahtised küsimused

- Kas `group_sparse_dual` lahendub, kui \(y\)-le lisada piir nagu range vahega meetodis (\(|y| \le 10^4\)), võrdusi veidi lõdvendada või anda alguspunktiks range vahega duaal?
- Miks 95 ankru LP on nii palju aeglasem kui 96 ankru oma? Tõenäoliselt on väärkaal seal nullist erinev ja IPM koondub halvasti, kuid see on kontrollimata.
- Ablatsioonile LP-põhine ajapiir, mille ületamisel ankur jääb hulka (konservatiivne).

### Reprodutseeritavus

Kood ja väljundid: commit 9565844c103e364b83a0706f1b8c0037b4a9f9a6 ([`anchor_minimal_000146.py`](experiments/anchor_minimal_000146.py), [`group_sparse_diag_000146.py`](experiments/group_sparse_diag_000146.py)). Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Andmed: Scaled Sudoku Instances commit a8596cc. Baaspunktide seemned 0–127 nagu torujuhtmes, uusi juhuarvuseemneid ei ole. Diagnostikaskriptis on korpuse tee kõvakodeeritud.

```powershell
$env:PYTHONPATH = ".deps;."
python experiments/anchor_minimal_000146.py C:\stuff\scaled-sudoku-instances --smoke
python experiments/group_sparse_diag_000146.py
```

## 2026-12-03 · Samm 46 · Eelregistreering: väikseim piisav ankruhulk 9 × 9 laudadel ülem- ja alampiiriga

Kirjutatud enne jooksu. Jätkab sammu 45b otsust (16 × 16 on liiga aeglane) ja sammu 40c (c) lahtisi küsimusi. Kood: [`lp_anchor_minimal_9x9.py`](experiments/lp_anchor_minimal_9x9.py).

### Hüpotees

- **H1.** Ümberkaalumine ja sellele järgnev ablatsioon annavad väiksema hulga kui sammu 40c (c) ablatsioon üksi: \(U < K_{40}\) rohkematel laudadel kui \(U > K_{40}\) (täpne kahepoolne märgitest erinevatel laudadel, p < 0,05). Suund raporteeritakse.
- **H2** (kirjeldav). Alampiir \(L\), lõhe \(U - L\), nende laudade arv, kus \(U = L\) (miinimum 64 ankru hulgas tõestatud), osa A hulkade suurused voorude kaupa.
- **H3.** Iga lõplik hulk saab kontrollitud täpse tõendi.

Otsustusreegel: H1 → ümberkaalumine ja ablatsioon asendavad 9 × 9 laudadel lihtsa ablatsiooni; H1 ei kehti → lihtne ablatsioon jääb. Kui \(U = L\) paljudel laudadel, uurib järgmine samm, mis on asendamatutel ankrutel ühist; kui lõhe on suur, otsitakse paremaid alampiire.

### Metoodika

- **Andmed:** sammu 40c (c) 44 lauda (sammud 40 ja 40b, lowvar_mid tõestas 64 ankruga). Eeltöötlus, baaspunktid ja järjestus arvutatakse uuesti nagu sammus 40c (c) ning salvestatud diagnostika peab kattuma. Kogum \(P\) on esimesed 64 lowvar_mid ankrut.
- **Kontroll:** hulga \(S\) mudeli ühesus-LP (HiGHS IPM); \(S\) piisab, kui väärkaal on \(\le 10^{-6}\).
- **Osa A, ümberkaalumine:** sammu 30a meetod muutmata kujul \(P\) mudelil, ajapiir 3600 s. Voorus 0 on kaalud 1, edasi \(w_a = 1/(t_a + 10^{-3})\). 6 vooru; varem peatub ainult siis, kui LP ei anna lahendit. (Esimeses suitsutestis peatus osa A reegli „hulk ei vähene“ tõttu juba voorus 0, sest voor 0 jättis kõik 64 ankrut alles; see reegel eemaldati enne commit'i.) Hulk \(S_r\) on ankrud, mille \(t_a > 10^{-6}\); iga \(S_r\) kontrollitakse. A on väikseim läbinud \(S_r\) (kui ükski ei läbi, siis \(P\)).
- **Osa B, ablatsioon:** hulgast A eemaldatakse ankruid ükshaaval lowvar_mid pöördjärjekorras nagu sammus 40c (c). LP viga tähendab „ei eemaldata“. \(U = \lvert B\rvert\) on ülempiir.
- **Osa C, asendamatud ankrud:** iga \(a \in P\) korral kontrollitakse \(P \setminus \{a\}\). Kui väärkaal on \(> 10^{-6}\), on \(a\) asendamatu: see on igas piisavas \(P\) alamhulgas, sest vähemate ankrutega lõdvendus on nõrgem. LP viga tähendab „teadmata“, mitte asendamatu. \(L\) = asendamatute arv on \(P\) väikseima piisava alamhulga alampiir (mitte kõigi kandidaatide oma). Kontrollitakse, et iga asendamatu ankur on hulgas B.
- **Lõpp:** B tõestatakse täpselt sammu 40 funktsiooniga `prove()` suurusel \(\lvert B\rvert\) ja kontrollitakse standardteegi kontrollijaga.
- **Võrdlus:** \(K_{40}\) on sama laua järelejäänud hulga suurus failis `results/step40/lp_anchor_ablation.json`.
- **Jooks:** 5 töötajat, muid raskeid töid samal ajal ei jookse.
- **Suitsutest enne commit'i, valimist väljas:** sammu 34 rida 1814. Osa A 6 vooru: 64 → 62 → 44 → 35 → 30 → 27 ankrut, kõik läbisid kontrolli; ablatsioon jõudis 11 ankruni; asendamatuid ankruid 0; 11 ankru hulga täpne tõend (ratsionaliseerimine) läbis kontrollija; 445 s. Esimeses versioonis (ilma ümberkaalumiseta) jõudis ablatsioon 64-st 24 ankruni. Paketid kustutati. Väljund: [`lp_anchor_minimal_9x9_smoke.json`](results/step46/lp_anchor_minimal_9x9_smoke.json).

### Tulemused

Veel pole.

### Interpretatsioon

Veel pole. \(L\) on alampiir ainult 64 ankru kogumi sees.

### Otsused

Veel pole.

### Lahtised küsimused

- **Kavandatud:** ablatsioon juhuslike järjekordadega; sama meetod 16 × 16 laudadel pärast sammu 45b numbriliste probleemide lahendamist.

### Reprodutseeritavus

Kood: commit ceeb7dcf97abed0fba1598304d73f4a3b28fadd9. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Seemned nagu sammudes 40 ja 40b, uut juhuslikkust ei ole. Suitsutest kasutab sammu 16 faili `data.zip` (Tdoku, SHA-256 `9be0601c…`).

```powershell
$env:PYTHONPATH = ".deps;.;experiments"
python experiments/lp_anchor_minimal_9x9.py
python experiments/lp_anchor_minimal_9x9.py --smoke --zip <path>\data.zip
```

## 2026-12-03 · Samm 46 · Tulemused: ümberkaalumine ja ablatsioon annavad väiksema hulga, üksikute ankrute alampiir on enamasti null

Eelregistreering: sama päeva sissekanne „Samm 46 · Eelregistreering“, kood commit'is ceeb7dc.

### Hüpotees

H1: \(U < K_{40}\) rohkematel laudadel kui \(U > K_{40}\). H2 kirjeldav: \(L\), \(U - L\), osa A voorud. H3: iga lõplik hulk saab kontrollitud täpse tõendi.

### Metoodika

Nagu eelregistreeringus. **Kõrvalekalle ja parandus:** esimeses jooksus katkesid sammu 40 15 lauda kohe ülesehituse kontrolli tõttu („Stored diagnostics not reproduced“). Põhjus oli sama mis sammus 40c (c): `prove()` muudab töötajas väärtust `step40.SIZES` ja sama töötaja järgmise sammu 40 laua diagnostika arvutati valede suurustega. Kontroll töötas õigesti, ükski laud ei läinud valesti läbi. Parandus (commit 9d96b32) taastab `SIZES = (64, 96, 128)` iga töö alguses; jätkamisloogika arvutas uuesti ainult need 15 lauda. Esimese jooksu 29 tulemust jäid muutmata. 5 töötajat, muid raskeid töid samal ajal ei jooksnud.

### Tulemused

[Tulemused](results/step46/lp_anchor_minimal_9x9.json) · [Edenemine](results/step46/lp_anchor_minimal_9x9_progress.log)

- **Valim:** 44/44 lauda, 0 viga, 0 kontroll-LP viga.
- **H1 kinnitus:** \(U < K_{40}\) 31 laual, \(U > K_{40}\) 1 laual (rida 42055: 21 vs 20), võrdne 12 laual; p = \(1{,}5 \cdot 10^{-8}\). Mediaan \(U\) = 38,5 (vahemik 8–56), \(K_{40}\) mediaan 44,5. Vahe \(K_{40} - U\) mediaan 4,5, suurim 29 (rida 36300: 14 vs 43).
- **H3 kinnitus:** kõik 44 lõplikku hulka said täpse tõendi (13 ratsionaliseerimisega, 31 range vahega meetodiga) ja kõik 44 paketti läbisid eraldi käivitatud standardteegi kontrollija (`python -I -S`).
- **Osa A:**

  | Voor | 0 | 1 | 2 | 3 | 4 | 5 |
  |---|---:|---:|---:|---:|---:|---:|
  | Laudu | 39 | 39 | 39 | 38 | 38 | 38 |
  | Hulga mediaan | 64 | 61 | 55 | 50,5 | 45 | 44,5 |

  Kõik leitud hulgad läbisid kontrolli. Viiel laual andis HiGHS juba voorus 0 oleku „Infeasible“ (read 21807, 26719, 28545, 30212, 47461), nendel jäi A = 64; real 39918 juhtus see voorus 3. Osa A mediaan 46,5. Ükski \(t_a\) väljaspool 64 ankrut polnud nullist erinev.
- **H2, alampiir:** \(L > 0\) 20 laual, \(L = 0\) 24 laual; mediaan 0, suurim 35 (rida 26719, \(U\) = 54). Lõhe \(U - L\) mediaan 26,5, väikseim 8 (rida 3890: \(U = 8\), \(L = 0\)). \(U = L\) ei olnud ühelgi laual. Kõik asendamatud ankrud olid hulgas B (vastuolusid 0).
- **Ajad:** laua mediaan 692 s, kokku 11,3 töötajatundi; osade A, B ja C mediaanid 109 s, 109 s ja 447 s. Ümberkaalumise LP mediaan 14 s, pikim 950 s.

### Interpretatsioon

- **Ümberkaalumine enne ablatsiooni aitab selgelt.** Ablatsiooni tulemus sõltub alghulgast: väiksemast ja „hõredamast“ alghulgast jõuab sama pöördjärjekorras ablatsioon väiksema lõpphulgani. Suurim võit on lihtsatel laudadel (14 vs 43, 20 vs 42, 8 vs 23); raskematel laudadel, kus A jääb 64 lähedale, on tulemus enamasti sama.
- **Üksikute ankrute eemaldamise alampiir on nõrk.** Pooltel laudadel on iga ankur 64 hulgas asendatav mõne teisega, nii et \(L = 0\). See ei tähenda, et vähe ankruid piisaks, vaid et asendatavus on grupiti: näiteks kaks teineteist asendavat ankrut, millest üks peab olemas olema (kasutaja näide A, B, C). Tugevam alampiir vajab grupiteavet.
- **HiGHS-i „Infeasible“ hõreda duaali ülesandes** esines ka 9 × 9 laudadel, ja just raskematel laudadel (suur \(L\)). Sammus 45b näidati, et selline ülesanne on lubatav, seega on see numbriline tõrge.
- **Ulatus:** üks järjestus (lowvar_mid), 64 ankru kogum, üks ablatsioonijärjekord. \(U\) on endiselt ülempiir ja \(L\) kehtib ainult 64 ankru kogumi sees.

### Otsused

- Eelregistreeritud reegli järgi: H1 → ümberkaalumine ja ablatsioon asendavad 9 × 9 laudadel lihtsa ablatsiooni ankrute minimeerimise meetodina.
- Lõhe on suur (mediaan 26,5), seega otsitakse paremaid alampiire. Kasutaja ettepanek: uurida ankrute gruppe ja asendatavust.

### Lahtised küsimused

- **Kavandatud:** alampiir juba lahendatud LP-dest. Iga ebaõnnestunud kontroll (hulk F ei piisa) annab monotoonsuse tõttu reegli „piisav hulk sisaldab vähemalt üht ankrut väljaspool F-i“; nende reeglite katmisülesanne annab alampiiri ilma uute LP-deta. Täpne lahendamine täisarvuülesandena vajab enne kolleegiga kokkulepet.
- **Kavandatud:** asendajagrupid: iga \(a \in B\) ja iga \(x \notin B\) korral kontroll \(B - \{a\} + \{x\}\), alustades lühikese B-ga laudadest (read 3890, 17497, 20541).
- Miks annab HiGHS hõreda duaali ülesandes „Infeasible“ ja kas piir \(\lvert y\rvert\)-le või range vahega alguspunkt aitab?

### Reprodutseeritavus

Kood: commit ceeb7dcf97abed0fba1598304d73f4a3b28fadd9 (eelregistreering), parandus 9d96b32ba177891b409e62353dca1ce78ab3044d, tulemused 86e2bf7db1eacac89b72035ed84585e7b0ccd0a0. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Seemned nagu sammudes 40 ja 40b. Paketid: `certificates/forum_sample/step46/`, väljaspool Giti.

```powershell
$env:PYTHONPATH = ".deps;.;experiments"
python experiments/lp_anchor_minimal_9x9.py
python -I -S verifier/verify_adaptive_certificate.py certificates/forum_sample/step46/<pakett>_certificate.json
```

## 2026-12-03 · Samm 47 · Eelregistreering: alampiir lõikumatutest asendajagruppidest

Kirjutatud enne jooksu. Jätkab sammu 46 lahtist küsimust ja kasutaja ettepanekut uurida ankrute gruppe. Kood: [`lp_anchor_groups_9x9.py`](experiments/lp_anchor_groups_9x9.py).

### Hüpotees

**Eelanalüüs ilma uute LP-deta.** Sammu 46 ebaõnnestunud kontrollidest saadud katmisreeglid annavad igal 44 laual alampiiri täpselt \(L + 1\). Väike ebaõnnestunud hulk F ütleb ainult, et piisavas hulgas on mõni ankur väljaspool F-i, ja peaaegu iga ankur on väljaspool F-i. Tugeva reegli annab suur ebaõnnestunud hulk \(P \setminus G\) väikese grupiga G: siis peab iga piisav hulk sisaldama vähemalt üht G ankrut (kasutaja näide: A ja B asendavad teineteist, kumbki pole asendamatu, aga üks neist on vajalik). Lõikumatud sellised grupid annavad alampiiri ilma täisarvuülesandeta: \(\lvert S\rvert \ge\) gruppide arv.

- **H1.** \(LB - L\) mediaan on vähemalt 5.
- **H2.** Lõhe \(U - LB\) mediaan on kuni 13 (pool sammu 46 mediaanist 26,5).
- **H3.** Igal laual lõikub iga grupp sammu 46 hulgaga B (0 vastuolu).
- Kirjeldavad: \(LB\), \(U - LB\), lauad, kus \(LB = U\) (miinimum kogumis \(P\) numbriliselt näidatud), gruppide suurused, kas grupi ankrud on samas lahtris, reas, veerus või kastis, LP-de arv ja ajad, kontrollid ebaselges vahemikus \((10^{-6}, 10^{-4}]\).

Otsustusreegel: H1 ja H2 → grupi eemaldamine on ankrute minimeerimise alampiiri meetod ja järgmine samm uurib gruppide struktuuri; H1 ilma H2-ta → alampiir vajab teist ideed; H1 ei kehti → asendajagrupid ei ole nõrga alampiiri põhjus.

### Metoodika

- **Andmed:** sammu 46 44 lauda; kogum \(P\) (64 lowvar_mid ankrut) ehitatakse uuesti nagu sammus 46 ja salvestatud diagnostika peab kattuma. Sammu 46 hulk B peab olema \(P\) sees.
- **Kontroll:** nagu sammus 46. Monotoonsus: kui \(S \subseteq T\) ja \(S\) piisab, siis piisab ka \(T\). Hulk **ebaõnnestub** ainult siis, kui väärkaal on \(> 10^{-4}\) (varu numbrilise müra vastu); väärkaal vahemikus \((10^{-6}, 10^{-4}]\) või LP viga tähendab „ebaõnnestumine pole näidatud“ ja läheb kirja. Grupp kirjutatakse üles ainult näidatud ebaõnnestumise põhjal.
- **Grupid:** alguses sammu 46 asendamatud ankrud üksikgruppidena (kui seal oli väärkaal \(\le 10^{-4}\), kontrollitakse uuesti). R on ülejäänud ankrud lowvar_mid pöördjärjekorras. Korduvalt: (1) kui \(P \setminus R\) ei ebaõnnestu, lõpp; (2) kahendotsinguga lühim eesliide \(\{r_1, \dots, r_k\}\), mille eemaldamine ebaõnnestub; (3) kahandamine: iga eesliite liige peale \(r_k\) jäetakse välja, kui ilma selleta eemaldamine ikka ebaõnnestub; (4) grupp G kirja, \(R \leftarrow R \setminus G\). \(LB\) = gruppide arv.
- **Numbriline ja sertifitseeritud alampiir** (kolleegi täpsustus): \(LB\) on numbriline, sest põhineb LP lahendaja tulemusel ja konservatiivsel lävel. Sertifitseeritud alampiir vajab iga grupi jaoks täpset tunnistajat: ratsionaalset punkti \(P \setminus G\) mudelis, kus \(Ax = b\), \(x \ge 0\) ja väärkaal on positiivne. See tehakse tagantjärele salvestatud gruppidest sammus 47b. Iga eemaldamine tehakse kogu kogumist \(P\), mitte juba vähendatud hulgast; kõigi kandidaatide suhtes vajalikkust ei kontrollita.
- **Jooks:** 5 töötajat, muid raskeid töid samal ajal ei jookse.
- **Suitsutest enne commit'i, valimist väljas:** sammu 34 rida 1814 (sammu 46 suitsutesti laud). 4 gruppi suurusega 5, 6, 10 ja 12 ankrut, \(LB = 4\) (\(L = 0\), \(U = 11\)); ükski grupp ei jäänud ühte lahtrisse, ritta, veergu ega kasti; ebaõnnestumiste väärkaal 37–40; 141 LP-d, 605 s. Teine suitsutest proovis täpset tunnistajat LP punkti ratsionaliseerimisega (nimetajad kuni 100 000): ühelgi grupil ei õnnestunud, sest väärkaalu maksimeeriv tipp on keeruline (umbes 3 900 erinevat nullist erinevat väärtust). See osa eemaldati enne commit'i ja viidi sammu 47b.

### Tulemused

Veel pole.

### Interpretatsioon

Veel pole. \(LB\) kehtib ainult kogumi \(P\) sees ja ebaõnnestumised on numbrilised (ebapiisavuse täpset tõendit ei ole).

### Otsused

Veel pole.

### Lahtised küsimused

- **Kavandatud (47b):** sertifitseeritud alampiir. Iga salvestatud grupi jaoks punkt, mis on rohkem sisepunktis (näiteks tipu ja juhuslike tippude kumer kombinatsioon), ratsionaliseerimine ja jäägi täpne parandus nagu duaali puhul funktsioonis `exact_certificate`.
- **Kavandatud (kolleegi küsimus):** kas baas-LP juhuslike optimumide kovariatsioon ennustab asendatavate ankrute gruppe, kui grupid ei jää samasse lahtrisse, ritta, veergu ega kasti?

### Reprodutseeritavus

Kood: commit 630731d38a6db0926691c0681518ddde54eedca4. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Seemned nagu sammudes 40 ja 40b, uut juhuslikkust ei ole.

```powershell
$env:PYTHONPATH = ".deps;.;experiments"
python experiments/lp_anchor_groups_9x9.py
python experiments/lp_anchor_groups_9x9.py --smoke --zip <path>\data.zip
```

## 2026-12-03 · Samm 47 · Tulemused: asendajagrupid tõstavad alampiiri, aga lõhe jääb suureks

Eelregistreering: sama päeva sissekanne „Samm 47 · Eelregistreering“, kood commit'is 630731d.

### Hüpotees

H1: \(LB - L\) mediaan vähemalt 5. H2: \(U - LB\) mediaan kuni 13. H3: iga grupp lõikub sammu 46 hulgaga B.

### Metoodika

Nagu eelregistreeringus, kõrvalekaldeid ei olnud. 5 töötajat, muid raskeid töid samal ajal ei jooksnud.

### Tulemused

[Tulemused](results/step47/lp_anchor_groups_9x9.json) · [Edenemine](results/step47/lp_anchor_groups_9x9_progress.log)

- **Valim:** 44/44 lauda, 0 viga, 0 kontroll-LP viga, 0 kontrolli ebaselges vahemikus. Väikseim ebaõnnestunud eemaldamise väärkaal oli 11,5, seega kõik ebaõnnestumised on künnisest \(10^{-4}\) kaugel.
- **H1 kinnitus:** \(LB - L\) mediaan 8 (vahemik 2–19), vähemalt 5 34 laual. \(LB\) mediaan 10 (vahemik 2–44), sammu 46 \(L\) mediaan 0.
- **H2 ei kinnitunud:** \(U - LB\) mediaan 19 (vahemik 5–40; sammus 46 \(U - L\) mediaan 26,5), kuni 13 15 laual. \(LB = U\) ei olnud ühelgi laual; väikseim lõhe 5 (read 3890: 3 vs 8, 1216: 20 vs 25, 17497: 4 vs 9). \(LB / U\) mediaan 0,31.
- **H3 kinnitus:** 0 vastuolu, iga grupp lõikub hulgaga B.
- **Grupid:** kokku 566, neist 186 üksikgruppi (sammu 46 asendamatud ankrud) ja 380 mitmeliikmelist gruppi. Mitmeliikmeliste suuruste mediaan 4:

  | Suurus | 2 | 3 | 4 | 5 | 6 | 7 | 8–10 | 11–22 |
  |---|---:|---:|---:|---:|---:|---:|---:|---:|
  | Gruppe | 99 | 71 | 45 | 43 | 37 | 18 | 28 | 39 |

  Ainult 36 mitmeliikmelist gruppi 380-st on kõik samas lahtris (3), reas (18), veerus (15) või kastis (15) (üks grupp võib olla mitmes loendis).
- **Kulu:** LP-sid laua kohta mediaan 151,5 (vahemik 69–249); laua aja mediaan 1306 s, pikim 3746 s, kokku 17,1 töötajatundi.

### Interpretatsioon

- **Asendajagrupid on nõrga alampiiri peamine põhjus.** Üksikute ankrute eemaldamine ei näe gruppe, mille liikmed teineteist asendavad; gruppide eemaldamine tõstab alampiiri mediaanis 0-lt 10-le.
- **Lõhe jääb suureks.** Lõikumatud grupid annavad mediaanis kolmandiku \(U\)-st. Ei ole teada, kas lõhe tuleb nõrgast alampiirist (lõikumatute gruppide nõue, üks otsingujärjekord) või liiga suurest ülempiirist (ablatsioon pole minimaalne). Mõlemat tuleb eraldi kontrollida.
- **Grupid ei ole enamasti geomeetrilised.** Üle 90 % mitmeliikmelistest gruppidest ei ole samas lahtris, reas, veerus ega kastis, nii et lihtne reegel „üks ankur igast reast/kastist“ asendatavust ei kirjelda.
- **Ulatus:** \(LB\) kehtib ainult 64 ankru kogumi \(P\) sees ja on numbriline (täpset ebapiisavuse tõendit ei ole).

### Otsused

- Eelregistreeritud reegli järgi: H1 ilma H2-ta → alampiir vajab teist ideed. Grupi eemaldamine jääb alampiiri osaks, aga lõikumatute gruppide loendus üksi ei sulge lõhet.
- Järgmise sammu valik arutatakse kasutaja ja kolleegiga; uut katset ei ole alustatud.

### Lahtised küsimused

- **Kavandatud:** lõikuvad grupid mitmest otsingujärjekorrast, kokku pandud murdosalise katmise LP-ga (\(\min \sum x_a\), \(\sum_{a \in G} x_a \ge 1\), \(0 \le x \le 1\)); see on kehtiv alampiir ja tavaline LP. Täpne täisarvuline katmine vajab enne kolleegiga kokkulepet.
- **Kavandatud (47b):** ebaõnnestumiste täpne tõend: täpne murdosaline punkt mudelis \(P \setminus G\), mille väärkaal on positiivne (sisemisema punkti ratsionaliseerimine ja jäägi täpne parandamine).
- Kas ülempiiri saab vähendada, näiteks ablatsiooniga teises järjekorras või gruppide teadmisel?
- Kas juhuslike baas-LP optimumide kovariatsioon ennustab asendajagruppe (kolleegi ettepanek)?

### Reprodutseeritavus

Kood: commit 630731d38a6db0926691c0681518ddde54eedca4 (eelregistreering), tulemused 3de496a05a9e54b8a9e2b7869908e3fa4fa4f0a3. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Seemned nagu sammudes 40 ja 40b, uut juhuslikkust ei ole.

```powershell
$env:PYTHONPATH = ".deps;.;experiments"
python experiments/lp_anchor_groups_9x9.py
```

## 2026-12-03 · Samm 48 · Eelregistreering: mis on asendajagruppidel ühist (uuriv analüüs)

Kirjutatud enne jooksu. Kolleegi ettepanek pärast sammu 47: gruppide leidmine võttis laua kohta mediaanis 152 SA-2 LP-d ja 22 minutit, seega ei ole see valikumeetod. Sammude 46 ja 47 tulemusi käsitletakse treeningandmetena: kas grupi liikmetel on ühiseid omadusi, mida saab lugeda odavatest baasmudeli andmetest? Kood: [`lp_group_structure_9x9.py`](experiments/lp_group_structure_9x9.py).

### Hüpotees

Uuriv analüüs, kinnitavaid hüpoteese ei ole. Küsimused (kolleegi tabel):

| Omadus | Küsimus | Tunnused |
|---|---|---|
| Kovariatsioon | Kas grupi liikmed on tugevamalt seotud kui juhuslikud kandidaadid? | `cov_mean`, `abs_corr_mean` |
| Korrelatsiooni märk | Kas asendatavus käib positiivse või negatiivse korrelatsiooniga? | `corr_mean`, `neg_corr_share` |
| Dispersioon | Kas grupi liikmed on sarnase stabiilsusega? | `var_spread`, `var_mean` |
| LP maksimum | Kas grupi liikmetel on sarnased maksimaalsed väärtused? | `lpmax_spread`, `lpmax_mean` |
| Seosegraaf | Kas grupi liikmed on seotud kaudselt, teiste kandidaatide kaudu? | `graph_distance`, `adjacent_share`, `relation_share` |
| Kontrollvalim | Kas omadused eristavad tegelikke gruppe sama suurusega juhuslikest gruppidest samal laual? | N1, N2 |

Lisaks asukoht: `mu_mean`. **Kandidaatsignaal:** tunnus, mille korral p < 0,05/24 nii N1 kui ka N2 all ja samas suunas. Kandidaatsignaalid on hüpoteesid uuele eelregistreeritud sammule värsketel laudadel; signaali puudumine → neid gruppe odavad baasmudeli tunnused ei kirjelda.

### Metoodika

- **Andmed:** sammu 47 44 lauda ja grupid (380 mitmeliikmelist, 186 üksikgruppi). Igal laual ehitatakse uuesti sammu 40 eeltöötlus, 128 baasmudeli punkti (Gaussi sihifunktsioonid, seemned 0–127) ja järjestused; salvestatud diagnostika peab kattuma ja iga salvestatud grupi märgend peab vastama oma järjekohale uuesti ehitatud kogumis \(P\). SA-2 LP-sid ei lahendata.
- **Ankru andmed \(P\)-s:** keskmine \(\mu_a\), dispersioon \(C_{aa}\) 128 punkti üle, baasmudeli LP maksimum \(\max x_a\) (üks HiGHS IPM LP ankru kohta).
- **Paaride andmed:** kovariatsioon \(C_{ab}\) ja korrelatsioon \(R_{ab}\) 128 punkti üle; kaugus kandidaatide graafis (kõik avatud kandidaadid, kaks kandidaati on naabrid, kui nad on koos ühes baasmudeli grupivõrrandis: sama lahter või sama number samas reas, veerus või kastis); täpne afiinne seos (\(x_a - x_b\) või \(x_a + x_b\) on baasvõrranditel konstantne, sammu 40c klassid).
- **Grupi tunnused** (grupi sees olevate paaride või liikmete üle): `cov_mean`, `corr_mean`, `abs_corr_mean`, `neg_corr_share`; `var_spread` = \(\log_{10}(C_{aa} + 10^{-12})\) standardhälve; `lpmax_spread`; `graph_distance` (keskmine kaugus), `adjacent_share`, `relation_share`; `var_mean`, `lpmax_mean`, `mu_mean`.
- **Kontrollvalimid** (iga tegeliku grupi kohta sama laud, sama suurus, 1000 juhuslikku hulka, seeme `default_rng([48, rida])`): N1 – juhuslikud alamhulgad \(P\)-st; N2 – juhuslikud alamhulgad grupi väikseima ja suurima järjekoha vahelt. Sammu 47 otsing võtab grupid pöördjärjekorra eesliidetest, seega on grupi liikmed lowvar_mid järjestuses ehk dispersioonis lähestikku; N2 eemaldab selle artefakti. Grupid, mille järjekohtade aknas teisi alamhulki pole, jäetakse N2-st välja ja loendatakse.
- **Statistik:** iga grupi ja tunnuse kohta tegeliku väärtuse keskmise järgu protsentiil nullvalimi seas; laua kohta protsentiilide keskmine; 44 laua üle kahepoolne Wilcoxoni märgistatud astakute test (laua keskmine − 0,5). 12 tunnust × 2 nullvalimit = 24 testi. Kirjeldavalt ka gruppide protsentiilide mediaan, osa alla 0,05 ja üle 0,95, paaride graafikauguste jaotus tegelikes gruppides ja N1-s ning üksikgruppide (sammu 46 asendamatud ankrud) \(C_{aa}\), LP maksimumi ja \(\mu_a\) protsentiil 64 ankru seas.
- **Jooks:** 5 töötajat, kerge töö (umbes 5 s laua kohta).
- **Suitsutest enne commit'i, valimist väljas:** sammu 34 rida 1814 sammu 47 suitsutesti 4 grupiga (suurused 5, 12, 10, 6), 5,3 s. Ilmnes kaks asja. (1) `var_spread` protsentiil oli N1 all 0,015, aga N2 all 0,68: sarnane dispersioon tuleb otsingujärjekorrast, mitte grupist; seepärast nõutakse signaalilt mõlemat nullvalimit. (2) Kõigi 64 ankru baasmudeli LP maksimum oli 1 (vahemik 1,0–1,0), nii et LP maksimumi tunnused ei erista seal midagi. Tunnused jäävad registreeritult sisse; kui see kordub, on vastus küsimusele „LP maksimum“ negatiivne baasmudeli tasemel.

### Tulemused

Veel pole.

### Interpretatsioon

Veel pole. Uuriv analüüs: ükski tulemus ei ole kinnitav ja kandidaatsignaalid tuleb kontrollida värsketel laudadel.

### Otsused

Veel pole.

### Lahtised küsimused

- **Kavandatud (47b):** ebaõnnestumiste täpne tõend.
- **Kavandatud:** lõikuvad grupid mitmest otsingujärjekorrast ja murdosalise katmise LP.

### Reprodutseeritavus

Kood: commit f47c67db1eefa30e453c32de0201ce261adb45d7. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Baaspunktide seemned nagu sammus 40 (0–127, viigiseeme 1000); kontrollvalimi seeme `default_rng([48, rida])`.

```powershell
$env:PYTHONPATH = ".deps;.;experiments"
python experiments/lp_group_structure_9x9.py
python experiments/lp_group_structure_9x9.py --smoke --zip <path>\data.zip
```

## 2026-12-03 · Samm 48 · Tulemused: nõrgad, aga järjekindlad signaalid – suurem absoluutne korrelatsioon ja lühem graafikaugus

Eelregistreering: sama päeva sissekanne „Samm 48 · Eelregistreering“, kood commit'is f47c67d.

### Hüpotees

Uuriv analüüs; kandidaatsignaal on tunnus, mille korral p < 0,05/24 nii N1 kui ka N2 all ja samas suunas.

### Metoodika

Nagu eelregistreeringus, kõrvalekaldeid ei olnud. 44 lauda, 5 töötajat, kokku 313 s (laua mediaan 7,1 s).

### Tulemused

[Tulemused](results/step48/lp_group_structure_9x9.json)

- **Valim:** 44/44 lauda, 0 viga; 380 mitmeliikmelist gruppi (N2-s 306, 74 grupil polnud järjekohtade aknas teisi alamhulki), 186 üksikgruppi.
- **Kandidaatsignaalid:** `abs_corr_mean` ja `graph_distance`.

  | Tunnus | Nullvalim | Laua keskmise mediaan | Laudu > 0,5 | p | Gruppe < 0,05 / > 0,95 |
  |---|---|---:|---:|---:|---|
  | `abs_corr_mean` | N1 | 0,618 | 38 | \(3{,}6 \cdot 10^{-9}\) | 3,9 % / 19,2 % |
  | `abs_corr_mean` | N2 | 0,576 | 33 | \(4{,}3 \cdot 10^{-5}\) | 5,2 % / 7,8 % |
  | `graph_distance` | N1 | 0,411 | 10 | \(6{,}8 \cdot 10^{-6}\) | 6,8 % / 2,6 % |
  | `graph_distance` | N2 | 0,422 | 8 | \(5{,}9 \cdot 10^{-6}\) | 8,2 % / 1,6 % |

  Tegelike gruppide `abs_corr_mean` mediaan on 0,13 ja `graph_distance` mediaan 2,82. Paaride graafikauguste jaotus (1/2/3/4/5): tegelikes gruppides 6,3 %/26,5 %/48,1 %/19,1 %/0,1 %, N1-s 5,7 %/24,2 %/49,2 %/20,7 %/0,2 %.
- **Ainult ühe nullvalimi all:** `relation_share` N1 p = \(1{,}8 \cdot 10^{-7}\), N2 p = 0,0033; `corr_mean` N2 p = 0,00094, N1 p = 0,021; `cov_mean` N2 p = 0,0012, N1 p = 0,026. Märk: `neg_corr_share` p = 0,49 (N1) ja 0,37 (N2).
- **Vastupidise suunaga N1 ja N2 all (järjekorra artefakt):** `var_spread` laua keskmise mediaan N1 all 0,055, N2 all 0,79; `var_mean` 0,61 ja 0,30; `mu_mean` 0,55 (p = 0,0016) ja 0,47 (p = 0,0091).
- **LP maksimum:** kõigi 44 laua kõigi 64 ankru baasmudeli LP maksimum on 1 (väikseim \(1 - 9 \cdot 10^{-16}\)); `lpmax_spread` ja `lpmax_mean` protsentiil 0,5, N2 p = 0,021 tuleneb ümardusmürast.
- **Üksikgrupid:** asendamatute ankrute protsentiil 64 ankru seas: \(C_{aa}\) mediaan 0,43, \(\mu_a\) 0,51, LP maksimum 0,5.
- **Täpsed seosed:** \(P\) sees on laua kohta mediaanis 4 täpse afiinse seosega paari.

### Interpretatsioon

- **Grupi liikmed on veidi tugevamini seotud ja graafis veidi lähemal kui juhuslikud ankrud.** Mõlemad signaalid püsivad ka järjekorraga sobitatud nullvalimi N2 all. Mõju on aga väike: tegelike gruppide absoluutse korrelatsiooni mediaan on 0,13 ja graafikauguste jaotus erineb juhuslikust mõne protsendipunkti võrra. Nendest tunnustest üksi gruppe ära ei tunne.
- **Korrelatsiooni märk ei eristu.** Asendatavus ei käi süstemaatiliselt positiivse ega negatiivse korrelatsiooniga; signaal on absoluutväärtuses.
- **Dispersioon ja keskmine on otsingu artefaktid.** N1 all näivad grupid sarnase stabiilsusega, N2 all on nad akna sees hoopis hajusamad. See kinnitab, et N2 oli vajalik.
- **LP maksimum on baasmudelis informatiivne pole:** lowvar_mid kogumi iga ankur saab baasmudelis väärtuse 1. Sisukas maksimum oleks alles SA-2 mudelis.
- **Ulatus:** uuriv analüüs 44 laual, kus grupid leiti ühe otsingujärjekorraga. Kandidaatsignaalid on hüpoteesid, mitte tulemused.

### Otsused

- Eelregistreeringu järgi: `abs_corr_mean` ja `graph_distance` on hüpoteesid uuele sammule värsketel laudadel. Mõju suurus on väike, seega eraldi valikumeetodiks need tõenäoliselt ei sobi.
- LP maksimum baasmudelis jäetakse kõrvale.

### Lahtised küsimused

- **Kasutaja ettepanek:** Mahalanobise kaugus. Paarikaupa korrelatsioon ei arvesta, et kaks ankrut võivad olla seotud kolmandate kaudu; täppismaatriksi (kovariatsiooni pöördmaatriksi) põhine osakorrelatsioon või Mahalanobise kaugus mõõdaks otsest seost. Probleem: baaspunktid asuvad afiinses alamruumis \(A x = 1\) ja punkte on 128, seega on kovariatsioon singulaarne; vaja on pseudopöördmaatriksit alamruumis või kahandamist (nt Ledoit–Wolf).
- **Kavandatud (47b):** ebaõnnestumiste täpne tõend.
- **Kavandatud:** lõikuvad grupid mitmest otsingujärjekorrast ja murdosalise katmise LP.
- Kas SA-2 mudeli (mitte baasmudeli) duaalsed või primaalsed andmed eristavad gruppe paremini?

### Reprodutseeritavus

Kood: commit f47c67db1eefa30e453c32de0201ce261adb45d7 (eelregistreering), tulemused c3cd2a3d4dc127d8e49fcf0147c8cbab9de4c2b3. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Seemned: baaspunktid 0–127, viigiseeme 1000, kontrollvalim `default_rng([48, rida])`.

```powershell
$env:PYTHONPATH = ".deps;.;experiments"
python experiments/lp_group_structure_9x9.py
```

## 2026-12-03 · Samm 48b · Eelregistreering: osakorrelatsioon, Mahalanobise kaugus ja grupi ühine struktuur (uuriv analüüs)

Kirjutatud enne jooksu. Jätkab sammu 48 (viide: „Samm 48 · Tulemused“) kasutaja ja kolleegi ettepanekul. Kood: [`lp_group_joint_9x9.py`](experiments/lp_group_joint_9x9.py).

### Hüpotees

Uuriv analüüs, kinnitavaid hüpoteese ei ole. Küsimused:

| Meetod | Mida uurime? | Tunnus |
|---|---|---|
| Absoluutne Pearsoni korrelatsioon | kandidaatide üldine paarikaupa sõltuvus (sammu 48 võrdlus) | `abs_corr_mean` |
| Regulariseeritud osakorrelatsioon | lineaarne seos pärast teiste kandidaatide mõju arvestamist | `partial_pool_abs_mean`, `partial_all_abs_mean` |
| Mahalanobise kaugus | kandidaatide sarnasus mitmemõõtmelises tunnusruumis | `mahalanobis_mean` |
| Grupp tervikuna | omaväärtused, efektiivne dimensioon, summa dispersioon, (peaaegu) konstantne lineaarkombinatsioon | `eig_min_ratio`, `exact_dim`, `near_min_ratio`, `eff_dim_ratio`, `sum_var_ratio` |

Mahalanobise kaugus ja osakorrelatsioon kasutavad mõlemad pöördkovariatsiooni, aga ei ole sama asi; osakorrelatsiooni ei loeta põhjuslikuks seoseks. Kolleegi eriküsimus: kas pärast regulariseerimist on grupi liikmete signaal tugevam kui sammu 48 absoluutse korrelatsiooni oma (mediaan 0,13)? Osakorrelatsioonid on üldiselt väiksemad, seega võrreldakse protsentiile nullvalimi suhtes, mitte toorväärtusi. **Kandidaatsignaal:** p < 0,05/18 nii N1 kui ka N2 all ja samas suunas.

### Metoodika

- **Andmed, kogum, grupid, baaspunktid, nullvalimid N1 ja N2 ning statistik** nagu sammus 48 (salvestatud diagnostika ja gruppide märgendid peavad kattuma); 1000 juhuslikku hulka grupi kohta, seeme `default_rng([4802, rida])`. 380 mitmeliikmelist gruppi; üksikgruppe ei analüüsita.
- **Osakorrelatsioon:** standardiseeritud baaspunktide korrelatsioonimaatriksi Ledoit–Wolfi kahandamine (sihtmaatriks ühikmaatriks), pöördmaatriks, \(-P_{ab}/\sqrt{P_{aa}P_{bb}}\). Kaks varianti: kogumi \(P\) 64 ankrut ja kõik laua avatud kandidaadid. Baaspunktid asuvad alamruumis \(A x = 1\) ja neid on 128, seega on valimi kovariatsioon singulaarne; kahandamine teeb selle pööratavaks. Oma teostus (sklearn ei ole projekti sõltuvus); kontrollitud sklearn 1.9.0 `ledoit_wolf` vastu juhuslikel andmetel: suurim erinevus \(5 \cdot 10^{-16}\).
- **Mahalanobise kaugus** liikmete paaride vahel tunnusruumis (\(\mu_a\), \(\log_{10}\) dispersioon, punktide osa \(\le 10^{-6}\), maksimum punktide üle, aste kandidaatide graafis, avatud kandidaatide arv tema lahtris); tunnuste kovariatsioon kõigi avatud kandidaatide üle, pseudopöördmaatriks.
- **Grupp tervikuna** (grupi 128 × s punktiplokk): `eig_min_ratio` = väikseim omaväärtus / jälg; `exact_dim` = liikmete lineaarkombinatsioonide arv, mis on baasvõrranditel täpselt konstantsed (s miinus liikmete täpsete nullruumi ridade astak, sammu 40c algebra); `near_min_ratio` = väikseim omaväärtus pärast täpseid ((`exact_dim` + 1)-s väikseim) / jälg, ehk peaaegu, aga mitte struktuurselt konstantne kombinatsioon; `eff_dim_ratio` = osalussuhe \((\sum\lambda)^2/\sum\lambda^2\) jagatud s-ga; `sum_var_ratio` = liikmete summa dispersioon / dispersioonide summa (< 1: liikmed kompenseerivad üksteist).
- **Kirjeldavad:** tegelike väärtuste mediaanid, osa gruppe, kus `exact_dim` > 0 (ja N1 hulkade keskmine osa), kahandustegurite mediaanid, mõne grupi kõige stabiilsema mittestruktuurse kombinatsiooni kaalud.
- **Jooks:** 5 töötajat, kerge töö.
- **Suitsutest enne commit'i, valimist väljas:** sammu 34 rida 1814 sammu 47 suitsutesti 4 grupiga, 4,4 s. Kahandustegur 0,29 (\(P\)) ja 0,31 (kõik kandidaadid). Ühel grupil (12 liiget) oli `exact_dim` = 1 ja selle väikseim omaväärtus \(3 \cdot 10^{-17}\) jälje suhtes, seega klapib täpne algebra punktidega; teistel gruppidel `exact_dim` = 0.

### Tulemused

Veel pole.

### Interpretatsioon

Veel pole. Uuriv analüüs; kandidaatsignaalid tuleb kontrollida värsketel laudadel.

### Otsused

Veel pole.

### Lahtised küsimused

- **Kavandatud (47b):** ebaõnnestumiste täpne tõend.
- **Kavandatud:** lõikuvad grupid mitmest otsingujärjekorrast ja murdosalise katmise LP.

### Reprodutseeritavus

Kood: commit f1257c16940bb06b8c78b9c9e5c4328345ead69a. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Seemned: baaspunktid 0–127, viigiseeme 1000, kontrollvalim `default_rng([4802, rida])`.

```powershell
$env:PYTHONPATH = ".deps;.;experiments"
python experiments/lp_group_joint_9x9.py
python experiments/lp_group_joint_9x9.py --smoke --zip <path>\data.zip
```

## 2026-12-03 · Samm 48b · Tulemused: osakorrelatsioon annab veidi tugevama signaali, stabiilne kombinatsioon on, kui see esineb, täpne

Eelregistreering: sama päeva sissekanne „Samm 48b · Eelregistreering“, kood commit'is f1257c1.

### Hüpotees

Uuriv analüüs; kandidaatsignaal on tunnus, mille korral p < 0,05/18 nii N1 kui ka N2 all ja samas suunas.

### Metoodika

Nagu eelregistreeringus, kõrvalekaldeid ei olnud. 44 lauda, 5 töötajat, kokku 55 s (laua mediaan 5,6 s).

### Tulemused

[Tulemused](results/step48/lp_group_joint_9x9.json)

- **Valim:** 44/44 lauda, 0 viga, 380 mitmeliikmelist gruppi (N2-s 306). Kahandusteguri mediaan 0,29 (\(P\)) ja 0,28 (kõik kandidaadid).
- **Kandidaatsignaalid:** `abs_corr_mean`, `partial_pool_abs_mean`, `partial_all_abs_mean`, `eig_min_ratio`.

  | Tunnus | Tegelik mediaan | N1: laua kesk. mediaan / p | N2: laua kesk. mediaan / p | Gruppe > 0,95 (N1 / N2) |
  |---|---:|---|---|---|
  | `abs_corr_mean` | 0,130 | 0,622 / \(2{,}5 \cdot 10^{-9}\) | 0,579 / \(2{,}6 \cdot 10^{-5}\) | 18,9 % / 7,2 % |
  | `partial_pool_abs_mean` | 0,055 | 0,640 / \(2{,}5 \cdot 10^{-8}\) | 0,594 / \(3{,}6 \cdot 10^{-7}\) | 18,4 % / 15,4 % |
  | `partial_all_abs_mean` | 0,024 | 0,612 / \(3{,}7 \cdot 10^{-8}\) | 0,610 / \(1{,}7 \cdot 10^{-9}\) | 12,9 % / 13,1 % |
  | `eig_min_ratio` | 0,143 | 0,439 / 0,0025 | 0,436 / 0,0001 | 10,0 % / 3,9 % |

- **Ainult ühe nullvalimi all:** `exact_dim` N1 p = \(5{,}1 \cdot 10^{-7}\), N2 p = 0,0041; `mahalanobis_mean` N1 0,425, p = \(6{,}4 \cdot 10^{-6}\), N2 p = 0,053; `eff_dim_ratio` N2 0,402, p = \(1{,}2 \cdot 10^{-6}\), N1 p = 0,0079; `sum_var_ratio` N2 p = 0,00092, N1 p = 0,019. Ei eristu: `near_min_ratio` (N1 p = 0,68, N2 p = 0,016).
- **Täpselt konstantsed kombinatsioonid:** `exact_dim` > 0 14,0 % tegelikest gruppidest (53 gruppi, suuruse mediaan 8), N1 hulkades keskmiselt 4,3 %. Gruppides, kus `exact_dim` = 0, on `eig_min_ratio` N1 protsentiili mediaan 0,569.
- **Tegelike väärtuste mediaanid:** `mahalanobis_mean` 3,04, `eff_dim_ratio` 0,91, `sum_var_ratio` 1,005, `near_min_ratio` 0,158.

### Interpretatsioon

- **Regulariseeritud osakorrelatsioon annab veidi tugevama ja järjekorrast vähem sõltuva signaali kui Pearsoni korrelatsioon.** Toorväärtused on väiksemad (mediaan 0,055 ja 0,024 vs 0,13), aga suhtes juhuslike gruppidega on osakorrelatsioon N2 all selgemini kõrgem: grupi protsentiili mediaan 0,66 ja 0,63 vs 0,58, üle 0,95 13–15 % vs 7 % gruppidest. Erinevus on mõõdukas, mitte kvalitatiivne.
- **Kolleegi küsimus stabiilse lineaarkombinatsiooni kohta:** jah, aga see on täpne, mitte ligikaudne. Baasvõrranditest tulenev täpselt konstantne kombinatsioon esineb tegelikes gruppides umbes kolm korda sagedamini kui juhuslikes (14 % vs 4,3 %) ja just see annab `eig_min_ratio` signaali; ilma täpse kombinatsioonita gruppides väikseim omaväärtus juhuslikust väiksem ei ole ja ligikaudset, mittestruktuurset stabiilset kombinatsiooni (`near_min_ratio`) ei leitud. N2 all jääb `exact_dim` piirist napilt üle (p = 0,0041), seega pole see eelregistreeritud mõttes kandidaatsignaal.
- **Mahalanobise kaugus tunnusruumis** eristab ainult N1 all, seega on see suures osas otsingujärjekorra artefakt (tunnused sisaldavad dispersiooni).
- **Grupi ühine struktuur:** N2 all on gruppide efektiivne dimensioon väiksem ja summa dispersioon suurem kui juhuslikes hulkades akna sees, kuid N1 all mitte piisavalt; liikmed kipuvad liikuma koos, mitte üksteist kompenseerima.
- **Ulatus:** uuriv analüüs, 44 lauda, grupid ühest otsingujärjekorrast; kõik signaalid on hüpoteesid.

### Otsused

- Uued hüpoteesid värsketele laudadele: osakorrelatsioon (eriti kõigi kandidaatide kahandatud täppismaatriksist) ja täpselt konstantsete kombinatsioonide esinemine grupis.
- Kõik signaalid on nõrgad kuni mõõdukad: ükski neist ei tuvasta gruppe üksi. Kui eesmärk on valida terve grupp korraga, tuleb ilmselt tunnuseid kombineerida või kasutada SA-2 mudeli enda (näiteks duaalset) informatsiooni.

### Lahtised küsimused

- Kas täpselt konstantsed kombinatsioonid (baasvõrrandite reavektorid grupi toel) on asendatavuse põhjus? Kontroll: kas grupid, kus `exact_dim` > 0, on need, mille liikmed paiknevad samas grupivõrrandis või selle lähedal.
- Kas tunnuste kombinatsioon (osakorrelatsioon + graafikaugus + täpne kombinatsioon) ennustab gruppe paremini kui iga tunnus eraldi? See vajab eelregistreeritud mudelit ja värskeid laudu.
- **Kavandatud (47b):** ebaõnnestumiste täpne tõend.
- **Kavandatud:** lõikuvad grupid mitmest otsingujärjekorrast ja murdosalise katmise LP.

### Reprodutseeritavus

Kood: commit f1257c16940bb06b8c78b9c9e5c4328345ead69a (eelregistreering), tulemused d203078dedf4eb4f0ae59c09c401c437626386bd. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Seemned: baaspunktid 0–127, viigiseeme 1000, kontrollvalim `default_rng([4802, rida])`.

```powershell
$env:PYTHONPATH = ".deps;.;experiments"
python experiments/lp_group_joint_9x9.py
```

## 2026-12-03 · Samm 48c · Eelregistreering: kust tulevad gruppide täpselt konstantsed kombinatsioonid (uuriv analüüs)

Kirjutatud enne jooksu. Jätkab sammu 48b (viide: „Samm 48b · Tulemused“): 14 % gruppidest sisaldab baasvõrranditel täpselt konstantset kombinatsiooni, juhuslikes hulkades 4,3 %. Kasutaja nõusolek: „Jah, kontrolli“. Kood: [`lp_group_exact_9x9.py`](experiments/lp_group_exact_9x9.py).

### Hüpotees

Uuriv analüüs. Küsimus: kas need kombinatsioonid on lokaalsed – terve baasmudeli grupivõrrand (ühe lahtri või ühe numbri kõik avatud kandidaadid reas, veerus või kastis) grupi sees või täpne paariseos \(x_a \pm x_b\) = konst (samm 40c) – või tuletatud mitmest võrrandist? Selge vastus „enamasti seletatud“ annaks mehhanismi, mida kontrollida värsketel laudadel.

### Metoodika

- **Andmed, kogum, grupid ja baasmudel** nagu sammudes 48 ja 48b (diagnostika ja gruppide märgendid peavad kattuma); 380 mitmeliikmelist gruppi.
- **Grupi kohta:** `exact_dim` nagu sammus 48b; `full` = baasvõrrandid, mille kõik avatud kandidaadid on grupis; `pairs` = täpsed paariseosed grupis (sama sammu 40c klass, summa või vahe); `local_dim` = täisvõrrandite indikaatorvektorite ja paarivektorite (\(e_a + e_b\) või \(e_a - e_b\)) astak grupi koordinaatides. Need on täpselt konstantsed kombinatsioonid, seega `local_dim` ≤ `exact_dim` (kontrollitakse; rikkumine on viga).
- **Klass** gruppidele, kus `exact_dim` > 0: „seletatud“ (`local_dim` = `exact_dim`), „osaliselt“ (0 < `local_dim` < `exact_dim`), „tuletatud“ (`local_dim` = 0).
- **Võrdlus:** N1 ja N2 nagu sammus 48, 1000 juhuslikku hulka grupi kohta, seeme `default_rng([4803, rida])`; osad: `exact_dim` > 0, sisaldab täisvõrrandit, sisaldab täpset paariseost. Laua kohta tegelik osa miinus nullvalimi keskmine osa, kahepoolne Wilcoxoni test laudade üle (kirjeldav). Lisaks täisvõrrandite suurused ja liigid (lahter või ühiku number) ning mitu gruppi on täpselt üks täisvõrrand.
- **Jooks:** 5 töötajat, kerge töö.
- **Suitsutest enne commit'i, valimist väljas:** sammu 34 rida 1814 sammu 47 suitsutesti 4 grupiga, 2,9 s. Ainus täpse kombinatsiooniga grupp (12 liiget, `exact_dim` = 1) on „seletatud“ ühe täpse paariseosega; täisvõrrandeid gruppides ei olnud.

### Tulemused

Veel pole.

### Interpretatsioon

Veel pole.

### Otsused

Veel pole.

### Lahtised küsimused

- **Kavandatud (47b):** ebaõnnestumiste täpne tõend.
- **Kavandatud:** lõikuvad grupid mitmest otsingujärjekorrast ja murdosalise katmise LP.

### Reprodutseeritavus

Kood: commit e91474e50cd2a26824a49b56b3475401e547684c. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Seemned: baaspunktid 0–127, viigiseeme 1000, kontrollvalim `default_rng([4803, rida])`.

```powershell
$env:PYTHONPATH = ".deps;.;experiments"
python experiments/lp_group_exact_9x9.py
python experiments/lp_group_exact_9x9.py --smoke --zip <path>\data.zip
```

## 2026-12-03 · Samm 48c · Tulemused: täpsed kombinatsioonid on peaaegu alati täpsed paariseosed ja nende rohkus tuleb suuresti järjestusest

Eelregistreering: sama päeva sissekanne „Samm 48c · Eelregistreering“, kood commit'is e91474e.

### Hüpotees

Uuriv analüüs: kas gruppide täpselt konstantsed kombinatsioonid on lokaalsed (täisvõrrand või täpne paariseos) või tuletatud?

### Metoodika

Nagu eelregistreeringus, kõrvalekaldeid ei olnud. 44 lauda, 5 töötajat, kokku 44 s (laua mediaan 4,5 s).

### Tulemused

[Tulemused](results/step48/lp_group_exact_9x9.json)

- **Valim:** 44/44 lauda, 0 viga, 380 mitmeliikmelist gruppi; neist 53-l `exact_dim` > 0 (`exact_dim` 1: 35, 2: 13, 3: 3, 4: 1, 5: 1). Kontroll `local_dim` ≤ `exact_dim` ei andnud ühtegi rikkumist.
- **Klassid:** „seletatud“ 52, „osaliselt“ 1, „tuletatud“ 0. 40 grupis on ainult täpsed paariseosed (mediaan 1 paar grupi kohta), 13 grupis ka täisvõrrand.
- **Täisvõrrandid:** 23, neist 22 kahe kandidaadiga ühiku-numbri võrrandit (need on ühtlasi summaseosed \(x_a + x_b = 1\)) ja 1 kolme kandidaadiga lahtrivõrrand. Ükski grupp ei ole täpselt üks täisvõrrand.
- **Võrdlus nullvalimitega:**

  | Osa | Tegelik | N1 | p (N1) | Tegelik (N2 grupid) | N2 | p (N2) |
  |---|---:|---:|---:|---:|---:|---:|
  | `exact_dim` > 0 | 13,9 % | 4,3 % | \(4{,}8 \cdot 10^{-7}\) | 16,0 % | 13,2 % | 0,012 |
  | täpne paariseos | 13,9 % | 3,8 % | \(1{,}8 \cdot 10^{-7}\) | 16,0 % | 13,0 % | 0,0099 |
  | täisvõrrand | 3,4 % | 2,4 % | 0,36 | 4,2 % | 8,1 % | 0,00097 |

  Laudu, kus tegelik osa on suurem / väiksem: `exact_dim` N1 34/9, N2 26/15; paariseos N1 34/7, N2 26/14; täisvõrrand N1 11/31, N2 8/30.

### Interpretatsioon

- **Täpsed kombinatsioonid on lokaalsed:** peaaegu kõik on seletatud täpsete paariseostega \(x_a \pm x_b\) = konst; mitme võrrandi kaudu tuletatud kombinatsioone ei leitud. Täisvõrrandid on haruldased ja peaaegu kõik on ise paariseosed.
- **Rohkus tuleb suuresti järjestusest.** Täpse seosega paaril on sama dispersioon (\(C_{aa} = C_{bb}\), samm 40c), seega asetab lowvar_mid nad kõrvuti ja sammu 47 pöördjärjekorras otsing haarab nad samasse eesliitesse. Järjekorraga sobitatud N2 all jääb paariseoste ülekaal väikeseks (16,0 % vs 13,0 %, p = 0,0099) ja täisvõrrandeid on gruppides hoopis vähem kui juhuslikes hulkades akna sees.
- **Seega ei ole täpsed kombinatsioonid tõenäoliselt asendatavuse peamine põhjus.** Need seletavad 14 % gruppidest ja sellestki suur osa on otsingu kõrvalmõju. Ülejäänud 86 % gruppidest ei sisalda baasmudeli tasemel täpset seost; nende asendatavus tuleb SA-2 mudeli enda struktuurist.
- **Ulatus:** uuriv analüüs, 44 lauda, grupid ühest otsingujärjekorrast.

### Otsused

- Sammu 48b hüpotees „täpsed kombinatsioonid grupis“ jäetakse värskete laudade kontrolliks kõrvale, sest see on suures osas järjestuse artefakt. Osakorrelatsioon (samm 48b) ja graafikaugus (samm 48) jäävad hüpoteesideks.
- Sammude 48–48c kokkuvõte: odavad baasmudeli tunnused eristavad asendajagruppe juhuslikest järjekindlalt, aga nõrgalt. Grupivalikumeetod vajab tõenäoliselt SA-2 mudeli enda informatsiooni.

### Lahtised küsimused

- Kas SA-2 mudeli informatsioon (nt duaalmuutujad ankrute ridadel kogumi \(P\) uniqueness-LP-s) eristab gruppe tugevamalt kui baasmudeli tunnused?
- Kas grupid on stabiilsed, kui otsing teha teises järjekorras (samm 47 kasutas ühte)? See on ka lõikuvate gruppide eeldus.
- **Kavandatud (47b):** ebaõnnestumiste täpne tõend.
- **Kavandatud:** lõikuvad grupid mitmest otsingujärjekorrast ja murdosalise katmise LP.

### Reprodutseeritavus

Kood: commit e91474e50cd2a26824a49b56b3475401e547684c (eelregistreering), tulemused db974f3f1d2ecfb7cc4d349b599083c7bc12d468. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Seemned: baaspunktid 0–127, viigiseeme 1000, kontrollvalim `default_rng([4803, rida])`.

```powershell
$env:PYTHONPATH = ".deps;.;experiments"
python experiments/lp_group_exact_9x9.py
```

## 2026-12-03 · Samm 49 · Otsingujärjekorra suitsutest ja ankrute miinimumi suuna lõpetamine

Sisaldab sammu 49 suitsutesti (põhijooksu ei tehtud), parandust sammu 48c interpretatsioonile ja sammude 46–48c kokkuvõtet koos otsusega see suund lõpetada. Kood: [`lp_group_orders_9x9.py`](experiments/lp_group_orders_9x9.py).

### Hüpotees

Kolleegi küsimus pärast sammu 48c: kas sammu 47 grupid on laua omadus või otsingualgoritmi tulemus? Kui grupid muutuvad järjestusega tugevalt, aga alampiir jääb sarnaseks, ei ole selgelt piiritletud asendajagruppe. Siis moodustavad vajalikud grupid hüpergraafi: tipud on ankrud, hüperservad vajalikud grupid ja piisav hulk peab lõikuma iga hüperservaga.

### Metoodika

- **Kavandatud põhijooks (tegemata):** sammu 47 44 lauda LB järgi järjestatuna, kvantiilidel 0,1/0,3/0,5/0,7/0,9 olevad lauad (sammu 40b rida 9838, sammu 40 read 8520, 40633, 18523, sammu 40b rida 28545). Järjestused: sammu 47 pöördjärjestus (salvestatud grupid), lowvar_mid edasi ja kolm juhuslikku permutatsiooni (`default_rng(4900 + s)`, s = 0, 1, 2). Otsing nagu sammus 47. Kirjeldavad näitajad: LB järjestuste kaupa, parim Jaccard gruppide vahel, koos esinevad paarid, hüperservade ühend ja selle murdosaline katmise alampiir (tavaline LP). Lugemisreegel: grupid „stabiilsed“, kui keskmine parim Jaccard on vähemalt 0,8; LB „sarnane“, kui (max − min)/mediaan on kuni 0,2.
- **Suitsutest, valimist väljas:** sammu 34 rida 1814, järjestus lowvar_mid edasi, võrreldud sammu 47 suitsutesti gruppidega (pöördjärjestus).

### Tulemused

[Suitsutest](results/step49/lp_group_orders_9x9_smoke.json)

- 96 LP-d, 818 s, 0 viga, 0 kontrolli ebaselges vahemikus.
- LB mõlemas järjestuses 4; gruppide suurused 5, 12, 10, 6 (pöördjärjestus) ja 7, 7, 10, 11 (edasi).
- Ükski grupp ei kordu; keskmine parim Jaccard 0,33. Hüperservi kokku 8, mitmes hüperservas on 25 ankrut. Murdosaline katmine 8 hüperserva üle annab 4,0, ehk sama kui kumbki järjestus eraldi. Kõik hüperservad lõikuvad sammu 46 hulgaga B. Lugemisreegli järgi: grupid pole stabiilsed, LB on sarnane.
- **Parandus sammu 48c interpretatsioonile (kolleegi märkus):** sellest, et 86 % gruppidest ei sisalda baasmudelis täpset lineaarset seost, ei järeldu, et nende asendatavus tuleb ainult SA-2 mudeli struktuurist. Baasmudelis võib olla keerulisemaid, näiteks võrratustega väljendatavaid sõltuvusi, mida me ei mõõtnud. Õige sõnastus: täpsed lineaarsed seosed asendatavust ei seleta.

### Interpretatsioon

- **Suitsutest viitab, et grupid ei ole stabiilne objekt.** Sama alampiir tuleb täiesti erinevatest gruppidest. See sobib hüpergraafi vaatega, kuid on üks laud väljaspool valimit ega ole tulemus.
- **Sammude 46–48c kokkuvõte:**
  - Samm 46 on praktiline tulemus: väiksemad ankruhulgad (mediaan 38,5 vs 44,5) koos täpse tõendiga.
  - Samm 47 tõstis alampiiri mediaanis 0-lt 10-le (numbriliselt, kogumi \(P\) sees). Lõhe ülempiiriga jäi suureks (mediaan 19).
  - Sammudes 48–48c proovisime umbes 20 odavat baasmudeli tunnust. Signaalid on nõrgad (protsentiil 0,58–0,66) ja osa neist osutus otsingujärjekorra artefaktiks. Valikumeetodit nendest ei tule.
- **Põhimõtteline põhjus:** väikseima piisava ankruhulga leidmine on katmisülesanne, kus iga kontroll on SA-2 LP. Kui odavad tunnused struktuuri peaaegu ei näe, jääb täpne miinimum kalliks. Algne eesmärk oli 16 × 16 arvutuskoormus, kus kitsaskoht on ühe LP lahendamise aeg (samm 45b), mitte ankrute arv. 9 × 9 laudadel on võit umbes 15 % vähem ankruid.
- Sammud 48–48c hakkasid meenutama mustrit, kus nõrgast signaalist sünnib järjest uusi seletusi, aga praktiline eesmärk ei liigu edasi. N2 kontrollvalim hoidis ära vale teooria täpsete lineaarsete seoste rollist; see oli metoodiliselt väärtuslik.

### Otsused

- **Ankrute miinimumi ja asendajagruppide uurimise suund lõpetatakse.** Sammu 49 põhijooksu ei tehta; 47b (sertifitseerimine), lõikuvate gruppide katmise LP ja sammude 48–48c kandidaatsignaalide kontroll värsketel laudadel jäävad tegemata.
- Praktiliseks tulemuseks jääb sammu 46 meetod (ümberkaalumine ja ablatsioon) 9 × 9 laudadel.
- **Reegel edaspidi:** iga uus katse peab enne käivitamist ütlema, milline tulemus paneb meid lõpetama, ja selle tulemus peab olema praktiline (näiteks „heuristika X tõestab värsketel laudadel sama eelarvega rohkem laudu kui lowvar_mid, muidu stop“). Puhtalt kirjeldav uurimine seda tingimust ei täida.

### Lahtised küsimused

- 16 × 16 laudade juurde tullakse tagasi ainult konkreetse hüpoteesiga, mis puudutab ühe LP lahendamise aega.
- Hüpergraafi vaade jääb kontrollimata hüpoteesiks (üks suitsutesti laud).

### Reprodutseeritavus

Kood ja suitsutest: commit ec2e092d3bbec0fbe51dd2fa0a0bbfd200734244. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Seemned: baaspunktid 0–127, viigiseeme 1000, juhuslikud järjestused `default_rng(4900 + s)`.

```powershell
$env:PYTHONPATH = ".deps;.;experiments"
python experiments/lp_group_orders_9x9.py --smoke --zip <path>\data.zip
```

## 2026-12-03 · Lõppväited enne hold-out valimi avamist

Projekt lõpetatakse (vt „Samm 49 · Otsingujärjekorra suitsutest ja ankrute miinimumi suuna lõpetamine“). Enne seda tehakse lukustatud hold-out valimil (`data/holdout_forum_hardest_1905.json`, lukustatud 2026-12-01 commit'is 76116d2) üks kinnitav jooks. Väited on kirjas failis [`docs/FINAL_CLAIMS.md`](docs/FINAL_CLAIMS.md).

### Hüpotees

Lõplik torujuhe (README jaotis 4, järjestus lowvar_mid) annab lahtistel hold-out laudadel järgmised tulemused:

- **V1:** täpne, kontrollija aktsepteeritud tõend igale lahtisele lauale, 0 ebaõnnestumist;
- **V2:** vähemalt 90 % lahtistest laudadest saab tõendi kuni 96 ankruga;
- **V3:** vähemalt 35 % saab tõendi 64 ankruga;
- **V4:** laua aja mediaan on kuni 120 s.

Kui lahtiseid laudu on alla 20, ei loeta V2–V4 kinnitatuks ega ümberlükatuks.

### Metoodika

Väited ja lävendid on valitud arendusvalimite põhjal (sammud 40, 40b, 40d), enne kui hold-out faili sisu on kordagi vaadatud; vaadatud on ainult faili SHA-256 (klapib lukustatud väärtusega). Torujuhe ja lävendid pärast avamist ei muutu. Jooksu skript commit'itakse enne jooksu eraldi ja selle SHA-256 lisatakse faili `docs/preregistration_hashes.txt`.

### Tulemused

Veel pole; jooksu pole tehtud.

### Interpretatsioon

Veel pole.

### Otsused

Väited on kasutajaga kokku lepitud („Sobivad, commit'i“). Järgmine samm: hold-out jooksu skript, selle commit ja seejärel jooks.

### Lahtised küsimused

- Hold-out laudade raskus on teadmata: need on kogust `puzzles4`, millest `puzzles5` (11+) lauad on välja jäetud, seega võib suur osa laudu laheneda juba eeltöötlusega.

### Reprodutseeritavus

Väited: commit 49679f745f8c8ea9c32da3eeeaa2e4c8f6cae3be; SHA-256 failis `docs/preregistration_hashes.txt`.

## 2026-12-04 · Lõpptest: lukustatud hold-out valim kinnitab kõik neli lõppväidet

Väited: sissekanne „Lõppväited enne hold-out valimi avamist“ ja fail [`docs/FINAL_CLAIMS.md`](docs/FINAL_CLAIMS.md) (commit 49679f7). Kood: [`lp_holdout_final.py`](experiments/lp_holdout_final.py).

### Hüpotees

Lahtisel laual on täpselt üks lahend ja propageerimine ega tingimustamine seda ei lahenda. Lõplik lowvar_mid torujuhe annab lahtistel hold-out laudadel:

- **V1:** täpse, eraldi kontrollija aktsepteeritud tõendi igale lahtisele lauale (0 ebaõnnestumist);
- **V2:** vähemalt 90 % tõestatud kuni 96 ankruga;
- **V3:** vähemalt 35 % tõestatud 64 ankruga;
- **V4:** laua aja mediaan kuni 120 s.

V2–V4 kehtivad ainult siis, kui lahtiseid laudu on vähemalt 20.

### Metoodika

- **Kontrollid enne jooksu:** hold-out faili SHA-256 klapib lukustatud väärtusega `aa307d35…`. Klapivad ka data.zip ja liikme `data/puzzles4_forum_hardest_1905` räsid ning hold-out faili salvestatud valitud mõistatuste räsi (retsept: mõistatused reavahetusega ühendatud). Faili sisu (väljad) vaadati alles pärast väidete commit'i.
- **Torujuhe:** README jaotise 4 torujuhe muutmata kujul (`lp_lowvar_pipeline.collection_job` ja `pipeline`): suurused 64, 96, 128, siis kõik kandidaadid. Üks täpsustus: `lp_lowvar_pipeline.make_order` lahendab võrdsed väärtused indeksi järgi, väidetes ja arendusnumbrites (sammud 40, 40b) aga kasutati sammu 40 lowvar_mid järjestust viigiseemnega 1000. Seepärast kasutab skript sammu 40 järjestusfunktsiooni. See on kirjas skripti docstringis, mis on commit'itud ja räsitud enne jooksu.
- **Kontrollija:** iga pakett kontrolliti pärast jooksu uuesti eraldi protsessis: `python -I -S verifier/verify_adaptive_certificate.py`, väljumiskood 0 = VALID.
- **Jooks:** 5 töötajat, muid raskeid töid samal ajal ei jooksnud; i7-13700K; 2026-12-04, umbes 45 minutit.
- **Suitsutest enne commit'i, valimist väljas:** sammu 34 rida 1814 kogust `puzzles5` (hold-out'i ei saa kuuluda). Tõestati 64 ankruga, eraldi kontrollija VALID, 22 s.

### Tulemused

[Tulemused](results/final/lp_holdout_final.json) · [Edenemine](results/final/lp_holdout_final_progress.log)

- **Valim:** 100 lauda, 0 viga, kõigil täpselt üks lahend. Propageerimine lahendas 0 lauda, tingimustamine 17 lauda (mediaan 4,4 s). Lahtiseid laudu jäi 83 (kandidaatide mediaan 217).

  | Väide | Lävend | Tulemus | Otsus |
  |---|---|---|---|
  | V1 | 0 ebaõnnestumist | 83/83 tõendit, kõik eraldi kontrollija järgi VALID | **kinnitatud** |
  | V2 | ≥ 90 % kuni 96 ankruga | 83/83 = 100 % | **kinnitatud** |
  | V3 | ≥ 35 % 64 ankruga | 70/83 = 84 % | **kinnitatud** |
  | V4 | mediaan ≤ 120 s | 25,8 s | **kinnitatud** |

- **Tõestamissuurused:** 64 ankrut 70 laual, 96 ankrut 13 laual; 128 ankrut ega kõiki kandidaate ei olnud vaja ühelgi laual.
- **Tõendimeetod:** range vahega meetod 82 laual, ratsionaliseerimine 1 laual.
- **Kulu:** LP-de mediaan 131; laua aeg 5,7–93 s, 90. protsentiil 61,5 s; kokku 0,75 töötajatundi.
- **Paketid:** `certificates/forum_sample/holdout/`, väljaspool Giti.

### Interpretatsioon

- Lõplik torujuhe töötas valimil, mida arenduse ajal kunagi ei nähtud, täpselt nii nagu ette öeldud. Ükski laud ei jäänud tõendita ja kõik tõendid on kontrollitud täpses aritmeetikas.
- Hold-out lauad olid arendusvalimitest kergemad: 64 ankruga tõestati 84 %, arenduses 54 %. Põhjus on tõenäoliselt see, et hold-out'ist on välja jäetud `puzzles5` (11+) lauad. V3 lävend oli valitud konservatiivne, nii et see tulemus ei sõltu sellest erinevusest.
- **Ulatus:** 9 × 9 lauad ühest kogust, üks masin. Ajad on mõõtmised ja tõestamissuurus on ülempiir.

### Otsused

- Lõppväited V1–V4 on kinnitatud; README jaotis 5 sai hold-out rea ja lühikese lõiguga.
- Sellega on projekti kinnitav osa lõpetatud.

### Lahtised küsimused

Kinnitavaid küsimusi ei jäänud. Võimalik edasine töö (ilma lubadusteta) on README jaotises 8.

### Reprodutseeritavus

Väited: commit 49679f745f8c8ea9c32da3eeeaa2e4c8f6cae3be. Skript ja suitsutest: b50d293b601d5d180a73654fd5e4619545a31a53 (SHA-256 `40782c55…` failis `docs/preregistration_hashes.txt`). Tulemused: bf122130c48d281cdefaf4fff6dd0666499df562. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Seemned: baaspunktid 0–127, viigiseeme 1000, hold-out `Random(2026)`.

```powershell
$env:PYTHONPATH = ".deps;.;experiments"
python experiments/lp_holdout_final.py --zip <path>\data.zip
```
