# Tdoku 1106 nr 1 kontrollitav LP-tõend

Paketis on ülesande etteantud numbrid, kõik domeenivälistuste tõendid, lõpliku LP maatriks ning täisarvuline lahend ja ratsionaalne duaaltõend. Kontrollija taastab Sudoku võrrandid iseseisvalt ja võrdleb neid eksporditud maatriksiga. Käivitamiseks piisab Pythoni standardteegist.

```powershell
python -I -S verifier/verify_adaptive_certificate.py
```

- [Matrix Market maatriks](../certificates/adaptive_certificate.mtx) sisaldab 5 704 rida ja 4 795 veergu. Esimesed 212 veergu on kandidaadid, ülejäänud 4 583 on paarid. Maatriksifaili koordinaadid algavad ühest.
- [Algne Matrix Market maatriks](../certificates/adaptive_base_matrix.mtx) sisaldab 324 summavõrrandit vahetult pärast etteantud numbrite fikseerimist. Kandidaadiveerud on lahtri ja seejärel sümboli järjekorras. Paremal pool on kõigil ridadel 1.
- [Tõendi andmed](../certificates/adaptive_certificate.json) sisaldavad `givens`, `solution`, maatriksi veergude ja ridade kirjeldust, paremat poolt `rhs`, minimeeritavat sihivektorit `objective` ja duaalkordajaid `dual`. JSON-is algavad kõik indeksid nullist, ka lahtrid ja sümbolid. Lauastringides kasutatakse sümboleid 1–9 ja tühikut märgitakse punktiga.
- [Standardteegi kontrollija](../verifier/verify_adaptive_certificate.py) kontrollib võrrandeid täpsete täis- ja murdarvudega. [Ekspordikood](../sudoku_lp/export_adaptive_certificate.py) taasesitab failid projekti katsetarkvara abil.

## Võrrandite koostamine

Kandidaat on paar `[cell, digit]`, kus `cell = 9 * row + column`. Iga kandidaat kuulub nelja algsesse summavõrrandisse. Nende nullist algavad indeksid on `cell`, `81 + 9 * row + digit`, `162 + 9 * column + digit` ja `243 + 9 * box + digit`, kus `box = 3 * (row // 3) + column // 3`. Kõigi nelja võrrandipere paremal pool on 1.

`projection_columns` annab kandidaadiveergude järjekorra. Iga `pair_columns` element `[a,b]` viitab kahele kandidaadiveerule ja määrab ühe uue veeru pärast kandidaadiveerge. Eri kandidaadid on kokkusobivad, kui neil puudub ühine summavõrrand.

Iga `rows` element on `[anchor, group]`. Nullväärtusega `anchor` tähistab algset summavõrrandit, mille veerukordajad on vastavas rühmas 1. Täisarvulise `anchor` väärtuse puhul on selle kandidaadi kordaja −1 ja kõik vastava rühma kokkusobivad paariveerud saavad kordaja 1. Selle rea parem pool on 0. Kõik veerud on mittenegatiivsed. Kindlate lahtritega võrrandid on pärast konstantide asendamist eemaldatud. Kontrollija kontrollib, et ükski eemaldatud võrrand ei sisaldaks samal ajal lahtise lahtri kandidaati.

## Mida kontrollitakse

1. `strong_dual` tõendab, et 290 tugeva propagatsiooni eemaldatud kandidaadi kogukaal saab algses LP-s olla ainult null.
2. `conditional_passes` tõendab 28 ülejäänud välistust. Iga tõend kontrollitakse selle ringi alguse domeenidel: duaal annab põhi-LP-s \(x_t\le u<1\). Kontrollija järeldab sellest \(x_t=0\) täisarvulisuse abil, st see samm on **ümardus**. Tõstetud LP-s kehtib sama järeldus ilma ümarduseta ainult siis, kui seal on \(t\) ankrureadad kõigi gruppide üle (vt [konditsioneerimise lemma](#conditioning-lemma)). Selle paketi \(M\) ei sisalda \(t\)-d; ümardusvaba versioon on [`certificates/lifted/adaptive_lifted_certificate.json`](../certificates/lifted/adaptive_lifted_certificate.json) (samm 42c).
3. Lõpliku maatriksi \(M\) jaoks kontrollitakse, et Sudoku lahendist moodustatud binaarne punkt ja selle paarikorrutised rahuldavad võrrandit \(Mz=b\). Duaaltõendi puhul kontrollitakse \(M^\mathsf T y\le c\) ja \(b^\mathsf T y=0\). Siht \(c^\mathsf Tz\) on lahendist erinevate kandidaadikaalude summa vastandmärgiga. Kuna selle miinimum on täpselt null, peab nullis olema iga vale kandidaadi kaal ja iga lahtri ainus allesjäänud kaal on 1.

## Sammu 14 rasked lauad

Sama vorminguga paketid on olemas ka kolme raske laua kohta, mille täpsed astme 2 tõendid leidis sammu 14 pime ettevaatav valik. Iga pakett on eraldi failikolmik: `lookahead_<andmestik>_<rida>_certificate.json`, `..._certificate.mtx` ja `..._base_matrix.mtx`.

| Laud | Võrrandid × veerud | Propagatsiooni välistused | Tingimuslikud välistused |
| --- | ---: | ---: | ---: |
| Norvig `hardest` nr 2 | 3 744 × 3 096 | 316 | 5 |
| Norvig `hardest` nr 6 | 3 588 × 3 068 | 305 | 8 |
| Tdoku 1106 nr 2 | 3 196 × 3 084 | 288 | 6 |

```powershell
python -I -S verifier/verify_adaptive_certificate.py certificates/lookahead_norvig_hardest_2_certificate.json
python -I -S verifier/verify_adaptive_certificate.py certificates/lookahead_norvig_hardest_6_certificate.json
python -I -S verifier/verify_adaptive_certificate.py certificates/lookahead_tdoku_1106_2_certificate.json
python -I -S verifier/check_verifier_tamper.py
```

[Negatiivsed kontrollid](../verifier/check_verifier_tamper.py) muudavad paketi koopias ühe koha ja nõuavad, et kontrollija selle tagasi lükkaks. [Ekspordikood](../sudoku_lp/export_adaptive_certificate.py) taasesitab paketid käsuga `python sudoku_lp/export_adaptive_certificate.py --lookahead`.

## Lahendite arvu tõend (formaat 2, samm 42a)

Mitme lahendiga laua pakett (`format_version: 2`, `claim: "count"`) tõendab, et etteantud numbritel on **täpselt** `len(solutions)` Sudoku lahendit. Eeltöötluse väljad, `projection_columns`, `pair_columns`, `rows`, `rhs` ja mõlemad maatriksifailid on samad nagu formaadis 1. Lisaks on paketis:

- `solutions`: lahendite lauastringid;
- `checks`: võrratused \(c\cdot x\ge\beta\) kandidaatidel. Igal võrratusel on hõre kordajate loend `cost` (`[veerg, täisarv]`), `beta` ja duaal `dual`. Välja `kind` kontrollija ei usalda, see on lugeja jaoks.

Kontrollija sammud:

1. Eeltöötlus ja maatriks kontrollitakse nagu formaadis 1. Iga lahend peab olema eri Sudoku lahend etteantud numbritele ja selle astaku 1 tõste peab rahuldama \(Mz=b\).
2. Iga võrratuse puhul kontrollitakse \(M^\mathsf T y\le(c,0)\) ja \(b^\mathsf T y\ge\beta\). Siis kehtib \(c\cdot x\ge\beta\) kogu projektsioonil \(P\). See projektsioon sisaldab kõiki lahendeid.
3. Kontrollija järeldab ise, et \(P\subseteq\operatorname{conv}(S)\):
   - **(a) Tugi.** Kui leidub võrratus, mille kordaja on −1 igal kandidaadil väljaspool lahendite tugede ühendit \(U\) ja 0 sees ning \(\beta=0\), siis on väljaspool \(U\) iga \(x=0\).
   - **(b) Afiinne kate.** Olgu \(d=\dim\operatorname{aff}(S)\). \(M\) rühmaread koos mõlemas suunas kehtivate võrratustega peavad \(U\) peal olema astakuga \(\lvert U\rvert-d\). Kuna lahendid rahuldavad neid võrrandeid, on süsteemi lahendihulk siis täpselt \(\operatorname{aff}(S)\) ja \(P\subseteq\operatorname{aff}(S)\).
   - **(c) Tahud.** Kontrollija leiab \(\operatorname{conv}(S)\) tahud ise täpsete murdarvudega (samm 42b). Ta kujutab \(\operatorname{aff}(S)\) afiinselt ruumi \(\mathbb R^d\) ja vaatab läbi kõik \(d\)-elemendilised afiinselt sõltumatud lahendite alamhulgad. Alamhulga hüpertasand on tahk, kui kõik lahendid jäävad selle ühele poole. \(d\)-mõõtmelise hulktahuka iga tahk sisaldab \(d\) afiinselt sõltumatut tippu, seega leitakse kõik tahud. Iga tahu \(F\) jaoks peab leiduma kontrollitud võrratus, mis on \(F\) lahenditel võrdus ja ülejäänutel range. \(\operatorname{aff}(S)\) peal on see võrratus tahu enda võrratuse positiivne kordne, seega kehtib tahu võrratus kogu \(P\)-l ja \(P\subseteq\operatorname{conv}(S)\). Simpleksi juhul \(d=k-1\) on tahke \(k\) ja igaüks jätab välja ühe lahendi; see on sammu 42a tingimus.
4. Iga 0/1-punkt hulgas \(\operatorname{conv}(S)\) on üks punktidest \(S\), sest 0/1-punktid on kuubi tipud. Seega pole teisi lahendeid. Alamhulkade arv on \(\binom{k}{d}\); praegustel laudadel on see kuni 28.

```powershell
python -I -S verifier/verify_adaptive_certificate.py certificates/forum_sample/count/forum1106_284_minus_45_count_certificate.json
python -I -S verifier/check_verifier_tamper.py certificates/forum_sample/count/forum1106_284_minus_45_count_certificate.json
```

Kaust `certificates/forum_sample/` on Gitist välja jäetud (paketid on kokku umbes 162 MB), seega tuleb paketid kloonitud repos esmalt ise eksportida. Paketid tehakse käsuga `python experiments/export_count_certificates.py` (käivitatakse kaustast `experiments`; vt README jaotist 9 sõltuvuste ja `PYTHONPATH`-i kohta). Võltsingukontrollid formaadile 2: duaali muutmine, \(\beta\) tõstmine, lahendi eemaldamine, kordamine või muutmine ning tugi-, tahu- või ühe suuna võrratuse eemaldamine.

<a id="conditioning-lemma"></a>
## Konditsioneerimise lemma ja ümardusvabad paketid (samm 42c)

**Lemma.** Olgu tõstetud LP-s kõik põhi-LP grupivõrrandid ja kandidaadi \(t\) ankrureadad \(\sum_{i\in g} y_{t,i}=x_t\) kõigi gruppide \(g\) üle, kus \(t\notin g\). Olgu \(z\ge 0\) selle LP punkt ja olgu ringi alguse põhi-LP duaal \(y\) selline, et \(\sum_{g\ni c} y_g\le -[c=t]\) iga veeru \(c\) korral ja \(\sum_g y_g>-1\). Siis \(x_t=0\).

*Tõestus.* Vektori \(w=(y_{t,c})_c\) (kus \(w_t=x_t\) ja \(y_{t,c}=0\), kui \(c\) jagab \(t\)-ga gruppi) grupisummad on kõik \(x_t\). Seega \(\sum_g y_g x_t=\sum_c w_c\sum_{g\ni c}y_g\le -w_t=-x_t\), st \((1+\sum_g y_g)\,x_t\le 0\) ja \(x_t=0\). Varasemate ringide välistatud kandidaatidel on \(w\) null, sest nende enda ankrureadadest tuleb \(y_{e,t}\le x_e=0\). Seetõttu kehtib ringi duaal ka nendel veergudel. Lõpuks annab \(x_t=0\) koos \(t\) ankruridadega nulli igale \(t\)-d sisaldavale paariveerule. ∎

Täis-SA-2-s on need read alati olemas, nii et iga tingimuslik välistus kehtib täis-SA-2-s ilma ümarduseta.

**Ümardusvabad paketid.** Sammus 42c ehitati kõik tingimuslikke välistusi kasutanud paketid ümber nii, et \(M\) on tugeva propagatsiooni domeenidel ja iga tingimuslik siht on lisaankur. Paketis on `"conditional_passes": []` ja vorming 2 (`claim: "count"`, unikaalsetel laudadel `len(solutions) == 1`). Kontrollija ehitab siis \(M\) tugevatel domeenidel ja tõendusahelas on ainult LP-duaalid.

```powershell
python -I -S verifier/verify_adaptive_certificate.py certificates/lifted/adaptive_lifted_certificate.json
python -I -S verifier/verify_adaptive_certificate.py certificates/lifted/lookahead_norvig_hardest_2_lifted_certificate.json
python -I -S verifier/check_verifier_tamper.py certificates/lifted/adaptive_lifted_certificate.json
```

Tugevalt välistatud kandidaadid on veergudest välja jäetud. Põhi-LP duaal tõendab, et need on igas põhi-LP punktis nullid. Täis-SA-2-s on null ka nende paariveerud: kandidaadi \(e\) ankrurida ankru \(a\) lahtri grupi üle annab \(y_{a,e}\le x_e=0\). Seda viimast sammu kontrollija eraldi ei kontrolli; see on ainus paberil jääv osa väitest „täis-SA-2 otsustab“.
