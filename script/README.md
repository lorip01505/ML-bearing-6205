# Script MATLAB

Gli script che generano i dati simulati, estraggono le feature e fanno le verifiche. Prima di usarli, in MATLAB, dalla cartella principale del progetto: `setup_progetto`.

| Cartella | Che cosa contiene |
|---|---|
| `comuni/` | Le funzioni di base. `acquisizione.m`: la catena di acquisizione, uguale per simulato e reale. `profilo_difetto.m`: il «vuoto» che la sfera trova sul difetto. `lunghezza_da_spostamento.m`: la stima fisica della lunghezza dallo spostamento |
| `v3/` | Il dataset della v3. Piani: `crea_piani_v3.m`, `piano_dataset_v3.m`. Simulazioni: `simula_prova_v3.m`, `genera_dataset_v3.m`, `lancia_notte_v3.m`, `stato_dataset_v3.m`. Feature: `estrai_feature_v3.m`, `costruisci_tabella_v3.m`, `costruisci_feature_reali_v3.m`, `costruisci_feature_cwru_cieco_v3.m`. Fondo di misura HUST: `fondo_reale_v3.m`. Figure: `figure_v3.py` |
| `verifiche/` | I controlli del modello e delle feature: albero rigido, passo di integrazione, confronto con il banco UNSW, feature che non cambiano. In `verifiche/verifica_v32/` ci sono le verifiche separate della v3.2 (D101–D105) |
| `esperimenti/` | Prove esplorative: panoramica delle registrazioni UNSW, rigidezza di Hertz del 6205, rigidezza della biella di carico, risonanze dei banchi reali, prova del colpo (`prova_colpo/`) |
| `storico/` | Gli script della v1 e della v2. Alcune verifiche li usano ancora, per questo restano sul percorso di MATLAB |
| `radice_progetto.m` | Trova la cartella principale del progetto: così ogni script trova i dati da qualsiasi cartella venga lanciato |

Altri due file in `v3/`:

- `notte_v3.ps1` lancia una notte di simulazioni da PowerShell: non parte se il PC va a batteria, tiene il PC sveglio e scrive l'avanzamento in un registro.
- `digitalizza_unsw.py` legge le dimensioni del difetto dai grafici dell'articolo di Zhang et al. Il risultato è già nella release `dati-v3.2` (`dati/unsw/dimensioni_misurate.csv`).

I codici come D79 nei commenti rimandano al [registro delle decisioni](../report/decisioni.md). I comandi per rifare tutto sono in [report/riprodurre.md](../report/riprodurre.md).
