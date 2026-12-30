# ML v3.2 — guida alla pipeline (senza RUL, D96–D100)

**Aggiornamento 28/12/2026 — Il rilevatore sano/difetto resta il riferimento. La parte lunghezza e allarme di questa guida è storica, superata dalla [v4](../../v4/LEGGIMI.md) (D107). D100 e la soglia stretta di 3,5 mm restano. Codice e risultati v3.2 sono conservati per la riproducibilità.**

Pipeline Python del dataset v3 dopo la pulizia del **09/12/2026** e l'aggiornamento del **17/12/2026** (decisioni D96–D100 in `report/decisioni.md`; dettagli in [note tecniche della Fase 6](https://github.com/lorip01505/ML-bearing-6205/blob/archivio-completo/report/note_tecniche/fase6_note_tecniche.md) §8–§9). Il RUL è stato rimosso dagli obiettivi (D96, non obbligatorio): la versione che lo conteneva resta nella storia Git, al commit [`b1641f6`](https://github.com/lorip01505/ML-bearing-6205/tree/b1641f6bdc163b0b496a7a6bb30fc439a432a32c/ML/v3).

## Cosa fa

I due modelli hanno compiti separati. Le etichette di addestramento vengono dalle simulazioni. Il rilevatore usa anche il fondo di misura registrato su sani HUST. CWRU e UNSW servono alla verifica.

1. **Rilevatore (`sano` / `difetto presente`)**
   - Allenato su `feature_principale.csv` (`7.000` prove, `cfg 0+1`, `0,05–9 mm`, fondo misto HUST/bianco D92).
   - Scelta in CV stratificata 5-fold tra regressione logistica e `HistGradientBoostingClassifier`.
   - Verificato su `feature_test.csv` (`1.050` prove), **CWRU** (`0 hp` e `1–3 hp`) e **UNSW** (`326` registrazioni).
2. **Regressore lunghezza (`L_mm`) + uscita a soglia (`sotto soglia` / `allarme` a `3,5 mm`)** (D98, D99, D100)
   - Allenato su `feature_principale_lunghezza.csv`: solo montaggio a supporto flottante (`cfg = 1`, dove il calo di spostamento esiste fisicamente), precarico valido (`F_ratio ≥ 0,85` rispetto al bug D97), `L ∈ (0 ; 8,2] mm` (D99: anche i difetti piccoli; sotto `passo_sfere / 2`), fondo bianco (evita il rumore a bassa frequenza HUST; scelta fatta dopo aver visto UNSW).
   - Bersaglio **lineare `L_mm`** (niente `ln(L)`), scelta in CV 5-fold (MAE in mm) tra `HistGradientBoostingRegressor` (L2 e L1), `RandomForestRegressor` e `MLPRegressor`.
   - Verificato su `feature_test_lunghezza.csv` e sulle **36 misure ottiche reali UNSW** (con mediana mobile causale su 5 registrazioni: uscita a soglia, MAE sopra `3,5 mm` e per `L ≥ 2 mm`). La lunghezza in mm sul reale è solo indicativa (`report/limiti.md` §L13quater); le tre classi di D68 restano in `metriche.json` solo come informazione.

## Ingressi

Le tabelle le scrive MATLAB con la stessa catena per simulato e reale (`script/comuni/acquisizione.m`, `script/v3/estrai_feature_v3.m`, correzioni D97):

| File | Contenuto |
|---|---|
| `dati/dataset_v3/feature_principale.csv`, `feature_test.csv` | tutte le prove (`7.000` + `1.050`), fondo misto (per il rilevatore) |
| `dati/dataset_v3/feature_principale_lunghezza.csv`, `feature_test_lunghezza.csv` | solo `cfg = 1`, `F_ratio ≥ 0,85`, `0–8,2 mm`, fondo bianco (per la lunghezza, D98, D99: `1.422` + `216` prove) |
| `dati/cwru/feature_v3_cwru.csv` | CWRU `0 hp` + sani `97–100` (finestre da 2 s) |
| `dati/cwru_esteso/feature_v3_cwru_cieco.csv` | CWRU `1–3 hp` (`L_mm` corretto in mm, D97) |
| `dati/unsw/feature_v3_unsw.csv` + `dimensioni_misurate.csv` | UNSW Test 1–3 (`1.956` finestre) + 36 misure ottiche |

**16 ingressi totali**, compreso `rpm`. L’elenco è in [dati.FEATURE](dati.py) (D86 e correzioni D97). I nomi e le impronte SHA-256 degli otto CSV sono in [ingressi_v32.sha256](ingressi_v32.sha256).

**Due selezioni diverse.** Il riferimento D99 usa il calcolo storico di `F_ratio` e comprende 1.422 + 216 difetti. La [verifica separata D101](verifica/PROTOCOLLO.md) usa la reazione statica e seleziona 1.519 + 231 difetti. I CSV di lunghezza in `dati/verifica_v32/` hanno gli stessi nomi di quelli in `dati/dataset_v3/`. Tenerli nelle rispettive cartelle.

## Verifiche separate

| Cartella | Contenuto |
|---|---|
| [precarico](verifica/precarico/) | Confronto tra selezioni, diagnosi dei casi e periodicità |
| [contatto](verifica/contatto/) | Passaggio della sfera e contatto locale |
| [lunghezza](verifica/lunghezza/) | Calibrazione e bande di errore |
| [rumore](verifica/rumore/) | Fondi, coppie e spettri |

Eseguire gli script dalla radice usando il percorso completo. Il [protocollo](verifica/PROTOCOLLO.md) e il [generatore del pacchetto](verifica/pacchetto.py) restano in `ML/v3/verifica/`. Il notebook v2 della Fase 4 (`ML/storico/classification.ipynb`) è nella storia Git, al tag `archivio-completo`.

## Uso

Prima di scrivere risultati, l’addestramento standard `principale test` controlla tutti e sette gli ingressi che utilizza, compresi CWRU e UNSW. Il comando CWRU separato verifica l’ottavo prima di caricare il modello. I [percorsi della v3.2](percorsi_v32.py) e le [impronte di riferimento](ingressi_v32.sha256) devono accompagnare gli script anche nelle copie autonome. Se un CSV manca o cambia anche solo nei fine riga, verificare la sua provenienza. Conservare separati eventuali nuovi dati. I gruppi personalizzati devono avere nomi distinti, senza percorsi, e non hanno impronte di riferimento.

**Verifica consigliata dalla radice del progetto.** Con le [dipendenze di riferimento](verifica/requirements.txt) e gli otto CSV, `python strumenti/verifica_v32.py --replica` ripete l’addestramento e la verifica CWRU in copia, poi confronta sette CSV/JSON con i file salvati. Per controllare solo gli ingressi e il riepilogo UNSW usare `--dati`.

Chi dispone del pacchetto interno D101 può estrarlo in una cartella vuota e seguire il suo `LEGGIMI.md`. Per usare il controllo dalla copia Git senza dati, copiare dall’estrazione solo gli otto CSV elencati sopra, conservando i percorsi. Il pacchetto fotografa il protocollo fino a D101. Per le prove successive consultare la [versione aggiornata](verifica/PROTOCOLLO.md).

**Rigenerazione esplicita.** I comandi qui sotto sovrascrivono modello, risultati o figure nelle rispettive cartelle. Eseguirli in una copia dedicata. Il nome dello script CWRU è storico e la riesecuzione usa record già esaminati.

```powershell
py ML/v3/esegui_v3.py         # allena e valuta su principale -> test, CWRU 0 hp e UNSW
py ML/v3/test_cieco_cwru.py   # valuta il rilevatore sui record CWRU 1-3 hp
py script/v3/figure_v3.py        # rigenera le 4 figure in report/figure/
```

Uscite in `ML/v3/risultati/principale_test/`: `metriche.json`, `errore_per_fascia_test.csv`, `cwru_per_record.csv`, `unsw_per_registrazione.csv`, `unsw_confronto_misure.csv`, `modello_finale.joblib`; e `ML/v3/risultati/test_cieco_cwru.csv` + `test_cieco_cwru_sintesi.json`.

Per ricostruire le tabelle dalle registrazioni e dai MAT originali, in una copia con i dati completi, eseguire prima del ML i comandi seguenti. Le 36 misure ottiche in `dati/unsw/dimensioni_misurate.csv` sono un ingresso separato.

```matlab
setup_progetto
costruisci_feature_reali_v3
costruisci_feature_cwru_cieco_v3
costruisci_tabella_v3('principale')
costruisci_tabella_v3('test')
costruisci_tabella_v3('principale', 'lunghezza')
costruisci_tabella_v3('test', 'lunghezza')
```

## Note di trasparenza scientifica

- **Correzioni post-audit (D96–D98):** la separazione dei compiti e le correzioni dei bug sono state introdotte dopo aver ispezionato i primi risultati della v3; pertanto le verifiche su **UNSW** e sui **sani CWRU `98–100`** (già presenti nella verifica `0 hp`) sono verifiche **post-correzione** e non test ciechi intatti.
- **Limiti noti.** D87 esclude i difetti CWRU da 0,014″ dal criterio di successo. Su UNSW il MAE per L ≥ 2 mm è 1,399 mm su 23 misure. Il limite D87 di 1,00 mm rimane superato. Il codice e il JSON storici riportano 1,2 mm per quel controllo. Entrambi i limiti danno esito negativo. Vedere [analisi v3.2](https://github.com/lorip01505/ML-bearing-6205/blob/archivio-completo/report/analisi_v32/analisi_v3_2_17-12-2026.md) e [registro D87](../../report/decisioni.md).
- **Verifica indipendente.** NOVIC+ è riservato al modello finale (D101). Nessuno dei comandi qui sopra richiede i suoi segnali.
- **Versione precedente (con RUL):** nella storia Git, al commit [`b1641f6`](https://github.com/lorip01505/ML-bearing-6205/tree/b1641f6bdc163b0b496a7a6bb30fc439a432a32c/ML/v3) del 6 dicembre 2026.
