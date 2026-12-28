# Prova: e se il ML imparasse da buche copiate dalle foto?

*27/12/2026, rifatta il 28 con le correzioni della revisione. Prova separata: la v4 non la usa.*

## In breve

La tesi di S. Zhuang mostra al microscopio le buche di sette prove, a ogni fermo. Ho disegnato **1900 buche come quelle**, ho calcolato quanto carico fanno perdere alla sfera e ho riallenato il ML. Tutto il resto è uguale alla v4.

| 24 misure da 2 mm in su, UNSW a 6 Hz | v4 | Buche copiate |
|---|---:|---:|
| Errore medio | **0,24 mm** | 0,30 mm |
| Errore più grande | **0,75 mm** | 1,01 mm |
| Difetti oltre 3,5 mm visti | 17 su 17 | 17 su 17 |
| Falsi allarmi | 1 su 18 | **0 su 18** |

Peggiora, quindi **non** l'ho adottata. Però aiuta a capire da dove viene l'errore.

## Che cosa insegnano le foto

1. **La buca nasce accanto al foro e lo abbraccia di lato.** Nella striscia fotografata sembra staccata, poco più in là arriva fino in fondo al foro.
2. **È a mezzaluna.** Alle estremità della larghezza il bordo resta indietro fino a 1,1 mm.
3. **Prima si allarga, poi si allunga.** Conferma la scelta V4: fra 620 e 640 mila giri passa da 1,8 ad almeno 3,9 mm di larghezza, e la lunghezza solo da 1,5 a 1,8.
4. **A fine prova la pista accanto è più bassa** di 10–28 µm per 0,4–1,1 mm. La sfera la sente, il microscopio non la conta.

## Che cosa è andato storto

Avevo dato a **tutte** le buche la fascia bassa misurata a fine prova. Nelle mappe 3D delle prime buche quella fascia quasi non c'è: assente su 3 lati su 6, circa 10–15 µm sugli altri **[M, lettura approssimata]**. Per questo le buche piccole simulate sembravano troppo lunghe e quelle vere, fra 2 e 3,5 mm, venivano stimate troppo corte (fino a −1,01 mm).

La correzione naturale è una fascia che cresce con la buca. **Non l'ho provata**: non ho dati nuovi per verificarla. A forza di provare sulle stesse 24 misure finirei per tenere la versione che viene meglio per caso.

## Regola fissata prima di misurare

1. Gli intervalli vengono **solo dalle prove che non sono nostre**: foro irregolare, quadrato, triangolare e tondo da 320 µm. I cuscinetti 1 e 3 servono solo a controllare che ci stiano dentro.
2. Parte rotta = metallo mancante, scuro e ruvido, collegato alla prima buca o al foro.
3. Scala: altezza della striscia scritta nella tesi (0,85 mm; 0,48 mm per il foro irregolare).
4. Intervalli dal minimo al massimo letto, arrotondati verso l'esterno.
5. Un solo lancio, e il risultato si tiene com'è.

## Intervalli usati

**[M]** misura · **[C]** calcolo · **[F]** fonte · **[I]** ipotesi

| Che cosa | Intervallo | Da dove |
|---|---|---|
| Foro di partenza | largo 0,3–1,2 mm, profondo 0,08–0,15 | **[F]** Tab. 3.2 e 3.3 |
| Pista sbeccata davanti al foro | 0–0,3 mm | **[M]** fino a 0,28 |
| Ponte sano fra foro e prima buca | 0–0,25 mm | **[M]** foto fino a 0,17, Tab. 6.4 fino a 0,21 |
| Prima buca | lunga 0,8–1,3 mm, profonda 100–250 µm, larga 1,2–3 | **[M]** 0,81–1,24 mm e 230–246 µm · **[I]** larghezza |
| Quanto abbraccia il foro, sopra e sotto | da niente a tutto | **[M]** foto intera a 620 mila giri |
| Lunghezza a cui supera il foro anche davanti | 1,5–6,1 mm | **[M]** |
| Da lì in poi, parte della crescita che va davanti | 25–65 % | **[M]** 28–63 % |
| Fondo davanti e dietro, come se fossero piatti | 20–100 e 60–100 µm | **[M][C]** calchi |
| Larghezza rispetto alla lunghezza | da 1 a 2,5 volte, poi ferma fra 3,3 e 6 mm | **[M]** 1,1 e almeno 2,1 · **[I]** dove si ferma |
| Arretramento del bordo alle estremità | 0,05–1,10 mm, esponente 1,5–3 | **[M]** contorni interi |
| Ondulazione del bordo | 0,02–0,5 mm ogni 0,3–1,5 mm | **[M]** 46 bordi: ritardo mediano 0,045 mm simulato, 0,053 vero |
| Fascia attorno | larga 0,35–1,15 mm, bassa 10–30 µm | **[M]** calchi di fine prova |

I calchi hanno due letture. Il raggio della pista disegnato dall'autore è 21,6 mm, quello vero 23,5: o lo stampo si piega o la pista è davvero incurvata. La misura non decide, quindi valgono tutte e due.

## Trasparenza

Prima del lancio ho corretto gli intervalli due volte, ricalcolando ogni volta le buche: la fascia era troppo stretta e l'arretramento era letto nel punto sbagliato. I valori nuovi vengono solo dalle prove non nostre, ma l'idea di ricontrollare mi è venuta sapendo già com'erano le misure vere a 6 Hz. Quindi nemmeno questa prova è cieca.

## Rifarla

```powershell
python -B v4/prova_buche_vere/forme_vere.py         # le 1900 buche, circa 25 minuti (il risultato c'è già)
python -B v4/prova_buche_vere/controllo_forme.py    # le buche disegnate somigliano alle foto?
python -B v4/prova_buche_vere/prova.py              # allenamento e voto, un paio di minuti
```

Letture dalla tesi, in `v4/riferimento/`: `foto_zhuang.csv` e `fronti_zhuang.csv` (pixel delle strisce), `contorni_zhuang.csv` (foto intere), `profili_zhuang.csv` (calchi di fine prova).
