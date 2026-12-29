# Diagnostica predittiva di un cuscinetto a rotolamento SKF 6205

**Versione definitiva · 28 dicembre 2026** · [Guida v4](v4/LEGGIMI.md) · [Report di consegna, §10](report/report_progetto_meccatronica.md#10-v4-lunghezza-e-allarme) · [Spiegazione per l’esame](report/spiegazioni_da_zero.md) · [Rilevatore v3.2](ML/v3/LEGGIMI.md)

Il sistema mantiene il **rilevatore sano/difetto della v3.2** in `ML/v3/`. La **v4** in `v4/` diventa il riferimento per la lunghezza e l’allarme su supporto flottante, a bassa velocità e con carico e giri noti (D107–D110). Il sistema segnala allarme per una stima **superiore a 3,5 mm**. A 3,5 mm esatti si resta sotto soglia (D100). Il RUL resta fuori dagli obiettivi (D96). Questa adozione non equivale a una validazione completa del sistema su macchine nuove.

- Modello fisico, dataset e feature MATLAB — Lorenzo
- Pipeline ML e revisione — Sirio e Lorenzo

## Risultati e limiti della v4

A 6 Hz, **difetti da 2 mm in su: errore medio 0,24 mm** su 24 misure; massimo 0,745 mm. Allarmi riconosciuti: 17/17; falsi allarmi: 1/18. La verifica a 6 Hz ha guidato alcune scelte e non è cieca.

**Esame finale: errore medio 0,259 mm su 51 registrazioni, soglia 0,25 mm: NON passato.** Allarmi riconosciuti: 33/33; falsi allarmi: 2/18. Il margine copre 42/51 misure invece del 90 % previsto. Sono 17 momenti a tre velocità, sugli stessi tre cuscinetti: non 51 prove indipendenti.

Fonti: [riassunto](v4/risultati/riassunto.json), [esame finale](v4/risultati/esame_finale.json), [criteri](v4/CRITERI.md). Il confronto con la v3.2 usa il righello corretto: errore medio 1,16 mm contro 0,24 mm. La distinzione dal dato storico è spiegata nelle [note di Fase 7](report/note_tecniche/fase7_note_tecniche.md).

### Riferimento storico v3.2

Il rilevatore resta attuale; le righe di lunghezza e allarme qui sotto conservano i risultati storici con il vecchio righello. Non sono il confronto diretto con la v4.

| Compito | Test simulato | Verifica su banco reale |
|---|---|---|
| Rilevamento | Accuratezza bilanciata 96,9% su 1.050 prove | CWRU 0–3 hp, 4/4 sani e 16/16 difetti da 0,007″ o 0,021″. D87 esclude 0,014″ dal criterio. UNSW, 326/326 registrazioni con difetto. |
| Allarme D100 | 202/216 nel test dedicato alla lunghezza, di cui 57/68 allarmi veri riconosciuti | UNSW, 31/36 confronti corretti, con 14/17 allarmi riconosciuti e 2 falsi allarmi su 19 casi sotto soglia |
| Lunghezza | Errore assoluto medio (MAE) 0,44 mm su 216 difetti selezionati | UNSW, MAE 1,399 mm su 23 misure da 2 mm in su. **Obiettivo D87 di 1 mm non raggiunto**. Sopra 3,5 mm il MAE è 1,71 mm. |

Le etichette di addestramento sono simulate. Il rilevatore usa anche rumore registrato su sani HUST. Su 517 prove con fondo HUST l’accuratezza bilanciata scende dal 96,2% al 75,3% escludendo dall’allenamento la sorgente in prova. Le misure sopra valutano compiti separati. La prestazione complessiva sui tre stati resta da validare su sani e guasti indipendenti. [Analisi della v3.2](report/analisi_v32/analisi_v3_2_17-12-2026.md) · [Limiti](report/limiti_del_modello.md)

## Come orientarsi

| Attività | Percorso e confini |
|---|---|
| Capire il modello | [Parametri v3](modello/parametri_v3.m) → [costruzione](modello/build_modello_v3.m) → `modello/modello_v3.slx`. [Simulazione](script/v3/simula_prova_v3.m) e [profilo del difetto](script/comuni/profilo_difetto.m). |
| Seguire il segnale | [Acquisizione](script/comuni/acquisizione.m) → [feature a 12 kHz](script/v3/estrai_feature_v3.m) → [tabelle simulate](script/v3/costruisci_tabella_v3.m). Le [tabelle reali](script/v3/costruisci_feature_reali_v3.m) servono alla verifica. |
| Riprodurre il rilevatore e il riferimento storico v3.2 | [Otto CSV richiesti](ML/v3/LEGGIMI.md#ingressi) → [lettura](ML/v3/dati.py) → [addestramento](ML/v3/esegui_v3.py) → [metriche salvate](ML/v3/risultati/principale_test/metriche.json). |
| Misurare lunghezza e allarme con la v4 | [Guida](v4/LEGGIMI.md), [criteri](v4/CRITERI.md), [scelte](v4/SCELTE.md), [note di Fase 7](report/note_tecniche/fase7_note_tecniche.md). |
| Raccontare il progetto | [Sito](sito/README.md): film in 3D, banco prova in 3D da esplorare, laboratorio, scheda tecnica PDF e post per LinkedIn. Legge i file della v4 senza modificarli. |
| Capire le prove separate | [Protocollo](ML/v3/verifica/PROTOCOLLO.md), `script/verifiche/verifica_v32/`, `script/esperimenti/prova_colpo/` e `ML/v3/verifica/`. I risultati esplorativi D101–D105 restano distinti dalla v3.2. [U16](report/upgrade_futuri/U16_tempi_difetto.md) · [U17](report/upgrade_futuri/U17_contatto_distribuito.md). |
| Ricostruire una scelta | [Registro](report/registro_decisioni.md) per motivi e alternative, [note Fase 6](report/note_tecniche/fase6_note_tecniche.md) per metodi e verifiche, [diario](report/diario_modifiche.md) per cronologia. |
| Consultare lo storico | `ML/storico/classification.ipynb`, `script/storico/estrai_feature.m` e `script/verifiche/verifica_regressione_feature.m` riguardano dati-v2. I [piani](planning/) documentano le fasi originali. |

### Dove lavorare

- [v4](v4/LEGGIMI.md) per lunghezza e allarme; [script v3](script/v3/) per il rilevatore e il riferimento storico, [funzioni comuni](script/comuni/) per acquisizione e calcoli condivisi. Il comando `setup_progetto` include anche [verifiche](script/verifiche/) e [storico](script/storico/). Il vecchio comando notturno inoltra gli argomenti allo script in `script/v3/`.
- Per le prove separate eseguire dalla radice `setup_progetto` e aggiungere solo la cartella necessaria con `addpath('script/esperimenti')`, `addpath('script/esperimenti/prova_colpo')` o `addpath('script/verifiche/verifica_v32')`. Eseguire le prove che scrivono file in una copia.
- [Analisi v3.2](report/analisi_v32/), [guide](report/guide/) e [appunti storici](report/storico/) sono separati dai cinque documenti principali di `report/`. I piani originali e i commenti storici in `modello/` possono citare il vecchio percorso di uno script. Cercarlo per nome nelle sottocartelle di `script/`.
- Le verifiche Python sono divise per [precarico](ML/v3/verifica/precarico/), [contatto](ML/v3/verifica/contatto/), [lunghezza](ML/v3/verifica/lunghezza/) e [rumore](ML/v3/verifica/rumore/). Per un pacchetto già estratto usare i comandi del suo `LEGGIMI.md`.

## Verificare senza sovrascrivere

Per la v4: `python -B v4/ml/controlli.py`. Non ripetere `esame_finale.py --apri`. Il codice è congelato insieme a `v4/fisica/tabella_contatto.npz` e `v4/riferimento/dimensioni_corrette.csv`; la [replica salvata](v4/risultati/replica_esame.json) documenta l’identità delle tabelle alla precisione del CSV dopo V23. Conservare `_cache/v4/codice_dell_esame` fuori da Git. NOVIC+ e KAIST restano chiusi.


Dalla radice, con Python 3.13 (`py` in alternativa a `python` su Windows). I primi due comandi usano solo la libreria standard.

```powershell
python strumenti/verifica_v32.py            # conteggi e confronto UNSW dai risultati in Git
python strumenti/verifica_v32.py --dati     # anche identità degli otto CSV locali
python strumenti/verifica_v32.py --replica  # anche addestramento e confronto di sette CSV/JSON
python strumenti/verifica_v32.py --matlab   # anche feature da 14 MAT, una prova per fascia e gruppo
```

- `--replica` e `--matlab` includono `--dati` e lavorano in cartelle temporanee separate sotto `_cache/`. Si possono combinare. Gli esiti scientifici negativi già documentati, come D87, restano visibili anche quando la replica riesce.
- La replica Python usa le [versioni di riferimento](ML/v3/verifica/requirements.txt). Con un ambiente dedicato attivo, installarle con `python -m pip install -r ML/v3/verifica/requirements.txt`. Il confronto dei sette file normalizza i fine riga. Non confronta il modello binario.
- Per `--matlab` servono MATLAB R2025b nel PATH, Simulink, Signal Processing Toolbox, i MAT del campione e i tre fondi HUST. Il confronto riguarda le celle dei CSV riestratti. Per simulare serve anche Simscape Multibody.
- In una sessione MATLAB ordinaria, eseguire `setup_progetto` dalla radice. Per consultare l’avanzamento usare `stato_dataset_v3({'principale','test'},4)`. Aggiungere i percorsi delle singole prove solo quando servono.

**Prima di spostare uno script.** Gli script MATLAB trovano i dati tramite [radice_progetto](script/radice_progetto.m). La funzione resta in `script/` e controlla che il chiamante appartenga alla stessa copia. Le cartelle delle prove restano separate. Se cambia il percorso di uno script, aggiornare anche il comando che lo richiama e i percorsi espliciti del setup e delle copie di prova. Il [controllo Python](ML/v3/percorsi_v32.py) distingue le tabelle della v3.2 da quelle sperimentali con lo stesso nome.

Per verificare i percorsi senza avviare le simulazioni usare dalla radice, con le dipendenze della v3.2, i due comandi seguenti. Il test MATLAB usa una sessione dedicata e una copia in `_cache/`.

```powershell
python -B -m unittest strumenti.test_percorsi_v32 strumenti.test_verifica_v32
matlab -batch "setup_progetto; addpath('strumenti'); test_setup_progetto"
```

## Dati e collaborazione

`dati/` resta fuori da Git. Per la v3.2 servono le [otto tabelle di riferimento](ML/v3/ingressi_v32.sha256) nella relativa struttura di cartelle. La release `dati-v3` del 06/12 precede le correzioni D97–D99. Il pacchetto interno D101 `dati/verifica_v32/revisione_v32.zip` contiene gli ingressi della v3.2 insieme a quelli di una prova separata. [Guida alla replica](ML/v3/LEGGIMI.md#uso)

| Versione storica | Data | Contenuto |
|---|---|---|
| `dati-v1` | 27/09/2026 | 180 prove fisse, CWRU e pilota |
| `dati-v2` | 20/10/2026 | 280 prove principali, 200 di test e 19 feature |
| `dati-v3` | 06/12/2026 | Tabelle iniziali v3, CWRU, UNSW, piani e log (D64–D95) |

## Come lavoriamo

- Su `main` si conserva il riferimento. Per una variante usare una copia o un worktree con uscite separate. Annotare input, parametri, criterio deciso prima della prova, risultato e limiti. **NOVIC+ rimane riservato al modello finale** (D101).
- Registrare i cambiamenti nel diario e le scelte tecniche nel registro.

## Controlli Git locali

Il [pre-commit](strumenti/controlli_locali.py) controlla la versione preparata per Git nella cartella di lavoro principale. Se trova un errore, ferma il commit e indica cosa correggere. Ripreparare i file corretti e riprovare. Le modifiche lasciate fuori dal commit restano escluse.

| Modifica | Verifiche |
|---|---|
| Ogni commit con modifiche | Nomi riservati, soglia di 5 MB, possibili credenziali, percorsi personali nel codice, sintassi Python e JSON, link locali interessati, coerenza scientifica della v3.2 e confronto dei riepiloghi v4 con i JSON |
| Codice Python | Test applicabili presenti nell'indice. Per la pipeline ufficiale e i risultati anche replica con gli otto CSV locali |
| MATLAB e Simulink | Controllo della sintassi MATLAB e dei percorsi. Secondo i file modificati, confronto su 14 MAT v3 o regressione sulle 1.120 prove v2. Per SLX si verifica l'integrità dell'archivio |
| Verifiche separate e generazione del pacchetto | Creazione del pacchetto in copia per controllare la disponibilità dei file |

La verifica accetta un obiettivo mancato riportato correttamente. Riconosce solo alcune formulazioni dei riepiloghi. I link verso dati locali e archivi sono esclusi. Non rileva ogni segreto, non simula il modello e non sostituisce il controllo indipendente.

**Installazione per una nuova copia fidata** · Dalla radice usare Python 3.13 con Mistune 3 (`python -m pip install "mistune>=3,<4"` se assente). Eseguire una volta `python strumenti/installa_controlli.py`. L'installazione usa l'interprete scelto, lascia intatti gli hook diversi già presenti e non attiva altri worktree o PC.

| Comando | Uso |
|---|---|
| `git hook run pre-commit` | Prova il controllo installato senza creare un commit |
| `python strumenti/controlli_locali.py --completo` | Tutte le prove tecniche sull'indice, anche senza modifiche preparate |
| `python -B -m unittest discover -s strumenti -p "test_*.py"` | Test degli strumenti, inclusi gli hook in repository temporanei |

Le prove tecniche eseguono codice locale in copie temporanee. Usare solo codice fidato. Per il controllo completo servono le [dipendenze ML](ML/v3/verifica/requirements.txt), MATLAB R2025b, i dati v2, i campioni v3 e i CSV del pacchetto di revisione. Se manca un requisito della prova richiesta, il controllo si ferma. [Limiti e casi verificati](report/note_tecniche/fase6_note_tecniche.md#95-controlli-git-locali).
