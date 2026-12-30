# Strumenti

Controlli automatici sui risultati e sul codice.

| File | Che cosa fa | Comando |
|---|---|---|
| `verifica_v32.py` | Ricalcola i numeri della v3.2 dai risultati salvati e controlla che tornino. Senza opzioni non servono dati. Con `--dati` controlla anche le 8 tabelle d'ingresso, con `--replica` rifà il machine learning in una copia, con `--matlab` ricalcola in MATLAB le feature di 14 simulazioni | `python strumenti/verifica_v32.py` |
| `test_verifica_v32.py` | Prova che `verifica_v32.py` si accorga dei risultati alterati | `python -B -m unittest strumenti.test_verifica_v32` |
| `test_percorsi_v32.py` | Prova che gli script della v3.2 usino i percorsi giusti, in una copia minima con tabelle finte | `python -B -m unittest strumenti.test_percorsi_v32` |
| `test_setup_progetto.m` | Prova che ogni script MATLAB trovi la cartella giusta del progetto | `matlab -batch "setup_progetto; addpath('strumenti'); test_setup_progetto"` |

I controlli della v4 sono nella sua cartella: `python -B v4/ml/controlli.py`. Vedi [report/riprodurre.md](../report/riprodurre.md#3-ricontrollare-la-v4).
