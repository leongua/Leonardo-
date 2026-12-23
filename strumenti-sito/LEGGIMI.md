# Sito in più lingue

La pagina di Leonardo (`INSTALLAZIONE/index.html`, italiano) ha otto copie tradotte nella stessa cartella:
`en.html`, `fr.html`, `es.html`, `de.html`, `pt.html`, `zh.html`, `sq.html`, `ru.html`, con un selettore di lingua nel menu.
Questa cartella non è pubblicata (Vercel pubblica solo `INSTALLAZIONE/`).

Le copie tradotte non si modificano a mano. Dopo una modifica a `index.html`:

1. `python3 -I strumenti-sito/i18n.py estrai` riscrive `traduzioni/segmenti.json` (i testi italiani, a pezzi).
2. Aggiorna i `traduzioni/tr_<lingua>.json`: stesse chiavi di `segmenti.json`, valori tradotti, tag HTML identici
   (regole in `ISTRUZIONI.md`, che si può dare così com'è a un modello per tradurre). Se cambiano solo pochi testi,
   basta tradurre le chiavi nuove o cambiate (confronta con `git diff traduzioni/segmenti.json`).
3. `python3 -I strumenti-sito/i18n.py ricostruisci` rifà le otto pagine e rimette il selettore anche in `index.html`.

Attenzione: le chiavi `s<numero>` seguono l'ordine dei testi nella pagina, quindi aggiungere o togliere un blocco
sposta i numeri successivi; in quel caso conviene ritradurre tutto il file.
