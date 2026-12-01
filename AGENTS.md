# Sudoku uurimuse tööjuhis

Pärast iga sisulist uurimissammu lisa enne kasutajale tulemuse esitamist eestikeelne kuupäevaga sissekanne faili `RESEARCH_LOG.md`. Lisa uued sissekanded lõppu. Pane korduskatsed, parandused ja muutunud otsused kirja uue sissekandena ning viita varasemale sammule.

Kasuta iga eksperimendi puhul järgmisi jaotisi.

- **Hüpotees** – mida ja miks kontrollime.
- **Metoodika** – andmed, algoritmid, parameetrid ja kontrollkatsed.
- **Tulemused** – arvud, viited artefaktidele, negatiivsed tulemused ja kinnitamata hüpoteesid.
- **Interpretatsioon** – mida tulemus näitab ja kui kaugele see järeldus ulatub.
- **Otsused** – mille põhjal jätkame või muudame suunda.
- **Lahtised küsimused** – veel kontrollimata küsimused ja plaanitud katsed.
- **Reprodutseeritavus** – katset sisaldava Git-commit’i räsi, käivituskäsud, sõltuvuste versioonid ja kasutatud juhuarvuseemned.

Salvesta katsekood ja olulised artefaktid Git-commit’i ning viita selle räsile logis. Salvesta logi sissekanne Giti pärast katse räsi lisamist. Viita ka kasutatud allikatele ja hoia kavandatud katsed lõpetatud katsetest eraldi.

Logi on kahes keeles. Eestikeelne `RESEARCH_LOG.md` on kanooniline, `RESEARCH_LOG.en.md` on selle ingliskeelne tõlge. Lisa iga uus sissekanne mõlemasse faili samas commit'is, samade pealkirjade, tabelite, arvude, linkide ja räsidega (inglise failis on jaotiste pealkirjad inglise keeles ning arvud kujul 1,419 ja 32.5). Enne commit'i käivita `python docs/check_log_translation.py`; see peab andma „0 differences“.
