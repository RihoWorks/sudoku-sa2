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
