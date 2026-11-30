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
2. `conditional_passes` tõendab 28 ülejäänud välistust. Iga tõend kontrollitakse selle ringi alguse domeenidel. Kui kandidaadi LP ülempiir on rangelt alla 1, sunnib tema paariveeru normaliseerimise argument paarimudelis kandidaadi nulli. Sümmeetria ja mittenegatiivsus sunnivad nulli ka kõik teda sisaldavad paarid, mis õigustab järgmise ringi kitsamaid domeene.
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
