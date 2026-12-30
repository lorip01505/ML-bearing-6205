# Cronologia delle versioni

Le date sono quelle del lavoro. I codici come D64 rimandano al [registro delle decisioni](report/decisioni.md). Il diario completo, giorno per giorno, è nella [storia della repository](https://github.com/lorip01505/ML-bearing-6205/blob/archivio-completo/report/diario_modifiche.md).

## Pubblicazione · 29–30/12/2026

- Sito del progetto su [bearing.lorenzopirini.com](https://bearing.lorenzopirini.com): racconto in 3D, banco prova da esplorare, laboratorio con ogni registrazione e scheda tecnica in PDF, in italiano e in inglese. Il sito ha una repository sua.
- Repository riordinata per chi la scarica: documenti per i lettori in `report/`, un README in ogni cartella, istruzioni per i dati, elenco delle fonti di terzi. Il materiale di lavoro resta nella storia, al tag `archivio-completo`.

## v4 · dicembre 2026, definitiva il 28/12 — Lunghezza del difetto e allarme

- La lunghezza si stima dalla larghezza del «calo» medio della vibrazione al passaggio delle sfere, con un modello fisico del contatto sfera–pista che tiene conto della larghezza del difetto, confrontato con Simscape (D107–D110).
- Righello corretto: per il cuscinetto 3 valgono le misure prese a macchina ferma (serie B), confermate dalla tesi di Zhuang.
- Verifica a 6 Hz: errore medio 0,24 mm sui difetti da 2 mm in su; allarmi 17/17, falsi allarmi 1/18.
- Esame cieco a 12, 15 e 20 Hz, aperto una sola volta: errore medio 0,259 mm su 51 registrazioni, soglia 0,25 mm, **non passato**. Allarmi 33/33, falsi allarmi 2/18.
- Due revisioni indipendenti del codice. Dopo l'esame, una correzione che non tocca i calcoli (V23): rifatto con il codice di oggi, l'esame dà le stesse stime.

## v3.2 · 09–22/12/2026 — Rilevatore e controlli

- Revisione completa: la vita residua (RUL) esce dagli obiettivi (D96), corretto un errore nelle feature (D97), separata la versione 3.1 (D98).
- Uscita a soglia: allarme sopra 3,5 mm (D100).
- Rilevatore sano/difetto: accuratezza bilanciata 96,9 % su 1.050 prove simulate; CWRU 0–3 hp 4/4 sani e 16/16 difetti; UNSW 326/326 registrazioni con difetto.
- Verifiche separate su contatto, passaggio della sfera, bande di frequenza e rumore di fondo (D101–D105).
- Riproducibilità: percorsi MATLAB e impronte delle otto tabelle d'ingresso.

## v3 · 26/11–06/12/2026 — Risimulazione

- Analisi dei limiti del machine learning precedente e piano per rifare le simulazioni da capo.
- Nuovo modello fisico v3 (D64) e 8.050 simulazioni senza errori (04–06/12).
- Registrazioni reali UNSW e CWRU trattate con la stessa catena del simulato; test cieco sui record CWRU 1–3 hp.
- Release `dati-v3` (06/12).

## v2 · 06/10–26/11/2026 — Feature e primo machine learning

- 19 feature estratte dalle vibrazioni (Fase 3, D40–D45).
- Dataset `dati-v2` con nuovi livelli di severità e gruppi di verifica (20/10, D50–D51).
- Machine learning in Python (D49): regressione ridge, random forest e rete MLP.
- Prima prova su cuscinetti veri del CWRU senza riallenamento (10–17/11, D59–D60).
- Uscita «non classificabile» (D61) e fondo di misura registrato al posto del rumore bianco (D63).

## v1 · 20/09–06/10/2026 — Modello fisico

- Fase 0: scelta del cuscinetto SKF 6205 e del difetto sulla pista esterna (D01–D04).
- Fase 1: modello Simscape del sistema sano, con rigidezza di Hertz, carico di esercizio, albero rigido verificato, supporti con massa e prove da 1500 a 3000 rpm.
- Fase 2: modello del guasto con impulsi alla frequenza di passaggio sulla pista esterna (BPFO), prova pilota confrontata con il CWRU e primo dataset (`dati-v1`).
