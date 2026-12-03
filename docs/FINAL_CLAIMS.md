# Lõppväited enne hold-out valimi avamist / Final claims before opening the hold-out

**Olek: kokku lepitud 2026-12-03 (kasutaja: „Sobivad, commit'i“).** Kirjutatud enne, kui hold-out faili sisu on kordagi vaadatud. Selle faili SHA-256 on failis `docs/preregistration_hashes.txt`. Hold-out jooksu skript commit'itakse eraldi enne jooksu; ka selle SHA-256 lisatakse sinna. Väiteid ega lävendeid pärast seda ei muudeta.

**Status: agreed on 2026-12-03 (the user: "Sobivad, commit'i").** Written before the content of the hold-out file was ever looked at. The SHA-256 of this file is in `docs/preregistration_hashes.txt`. The hold-out run script is committed separately before the run; its SHA-256 is added there too. The claims and thresholds are not changed after that.

## Eesti keeles (kanooniline)

### Valim

- **Fail:** `data/holdout_forum_hardest_1905.json` (SHA-256 `aa307d35…a3220d1`, lukustatud commit'is 76116d2 2026-12-01). Selles on 100 rida kogust `puzzles4_forum_hardest_1905` (Tdoku data.zip, seeme 2026); kõik `puzzles5_forum_hardest_1905_11+` mõistatused on välja jäetud. Arendusvalimid olid `puzzles5` kogust, seega võivad hold-out lauad olla keskmiselt kergemad.
- Enne jooksu kontrollitakse faili SHA-256. Kui see ei klapi, jooksu ei tehta.

### Torujuhe (muutmata kujul)

README jaotise 4 lõplik torujuhe, järjestus `lowvar_mid`:
1. Kontroll, et mõistatusel on täpselt üks lahend. See on ainult viide ja tõendi osaks ei ole.
2. Tugev propageerimine ja sammu 6 tingimustamine.
3. Kui lahtreid jääb lahtiseks: 128 baas-LP punkti (seemned 0–127), lowvar_mid järjestus (viigiseeme 1000).
4. SA-2 mudel esimese 64, 96 ja 128 ankruga ning siis kõigi kandidaatidega. Igal suurusel luure-LP, seejärel ainsuse LP; täpne duaal, pakett ja standardteegi kontrollija (`python -I -S verifier/verify_adaptive_certificate.py`).
5. Iga LP: HiGHS IPM koos crossoveriga, piirang 3600 s. 5 töötajat, muid raskeid töid samal ajal ei jookse. Masin i7-13700K.

Torujuhe ega lävendid ei muutu pärast hold-out'i avamist.

### Väited (kinnitavad)

Väidete arvutamisel on „lahtine laud“ selline laud, millel on täpselt üks lahend ja mida propageerimine ega tingimustamine ei lahenda.

- **V1 (täpsus, peamine väide).** Iga lahtine laud saab torujuhtmelt täpse, kontrollija aktsepteeritud tõendi mõnel suurusel kuni kõigi kandidaatideni, ja tõendi lahend on mõistatuse teadaolev lahend. Väide kehtib ainult siis, kui ebaõnnestumisi on 0. Ühtki lauda, kus tõend jääb saamata, ei jäeta välja: see loetakse vastunäiteks või torujuhtme veaks ja seda kirjeldatakse eraldi.
- **V2 (eelarve).** Vähemalt 90 % lahtistest laudadest saab tõendi kuni 96 ankruga. Arendusvalimites oli see 77 laual 78-st (sammud 40 ja 40b).
- **V3 (64 ankrut).** Vähemalt 35 % lahtistest laudadest saab tõendi 64 ankruga. Arendusvalimites oli see 68 laual 125-st ehk 54 % (sammud 40, 40b ja 40d); lävend on tahtlikult konservatiivne.
- **V4 (aeg).** Lahtise laua torujuhtme aja mediaan, sealhulgas 128 punkti ja tõend, on kuni 120 s. Arendusvalimites oli mediaan 36 s ja 90. protsentiil 105 s (ilma 128 punktita).

**Võimsuse tingimus:** kui lahtiseid laudu on vähem kui 20, esitatakse V2–V4 tulemused, kuid neid ei loeta kinnitatuks ega ümberlükatuks. V1 kehtib iga valimi suuruse korral.

### Kirjeldavad tulemused (ilma väideteta)

Propageerimise ja tingimustamisega lahendatud laudade arv; laudade arv, millel on rohkem kui üks lahend; tõestamissuuruste jaotus (64, 96, 128 ja kõik kandidaadid); ajad, LP-de arv ja tõendimeetod (ratsionaliseerimine või range vahe).

### Mida ei väideta

- Midagi 16 × 16 laudade kohta.
- Midagi ankrute miinimumi, sammu 46 meetodi ega sammude 47–49 kohta.
- Mitme lahendiga laudade kohta; kui neid leidub, kirjeldatakse neid eraldi.
- Seda, et tõestamissuurus oleks minimaalne: see on ülempiir.

## In English (translation)

### Sample

- **File:** `data/holdout_forum_hardest_1905.json` (SHA-256 `aa307d35…a3220d1`, locked in commit 76116d2 on 2026-12-01). It contains 100 lines from the collection `puzzles4_forum_hardest_1905` (Tdoku data.zip, seed 2026); all `puzzles5_forum_hardest_1905_11+` puzzles are excluded. The development samples came from `puzzles5`, so the hold-out boards may be easier on average.
- The SHA-256 of the file is checked before the run. If it does not match, the run is not done.

### Pipeline (unchanged)

The final pipeline of README section 4, ordering `lowvar_mid`:
1. A check that the puzzle has exactly one solution. This is a reference only and not part of the proof.
2. Strong propagation and the step 6 conditioning.
3. If cells stay open: 128 base-LP points (seeds 0–127), the lowvar_mid ordering (tie seed 1000).
4. The SA-2 model with the first 64, 96 and 128 anchors and then with all candidates. At each size the scouting LP, then the uniqueness LP; exact dual, package and the standard-library verifier (`python -I -S verifier/verify_adaptive_certificate.py`).
5. Every LP: HiGHS IPM with crossover, limit 3600 s. 5 workers, no other heavy jobs at the same time. Machine i7-13700K.

Neither the pipeline nor the thresholds change after the hold-out is opened.

### Claims (confirmatory)

For the claims, an "open board" is a board that has exactly one solution and is not solved by propagation or conditioning.

- **V1 (exactness, main claim).** Every open board gets an exact, verifier-accepted certificate from the pipeline at some size up to all candidates, and the certificate's solution is the known solution of the puzzle. The claim holds only if there are 0 failures. No board without a certificate is left out: it counts as a counterexample or a pipeline error and is described separately.
- **V2 (budget).** At least 90 % of the open boards get a certificate with at most 96 anchors. In the development samples this held on 77 of 78 boards (steps 40 and 40b).
- **V3 (64 anchors).** At least 35 % of the open boards get a certificate with 64 anchors. In the development samples this held on 68 of 125 boards, i.e. 54 % (steps 40, 40b and 40d); the threshold is deliberately conservative.
- **V4 (time).** The median pipeline time of an open board, including the 128 points and the certificate, is at most 120 s. In the development samples the median was 36 s and the 90th percentile 105 s (without the 128 points).

**Power condition:** if there are fewer than 20 open boards, the results of V2–V4 are reported but not counted as confirmed or refuted. V1 holds for any sample size.

### Descriptive results (no claims)

The number of boards solved by propagation and conditioning; the number of boards with more than one solution; the distribution of proof sizes (64, 96, 128 and all candidates); times, LP counts and the certificate method (rationalization or strict slack).

### What is not claimed

- Anything about 16 × 16 boards.
- Anything about the anchor minimum, the step 46 method or steps 47–49.
- Boards with several solutions; if there are any, they are described separately.
- That the proof size is minimal: it is an upper bound.
