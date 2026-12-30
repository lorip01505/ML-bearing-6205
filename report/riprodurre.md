# Rifare le prove

Come ricontrollare i numeri del progetto, dal controllo più veloce alla rigenerazione completa. Tutti i comandi si lanciano dalla **cartella principale** della repository.

## Prima di iniziare

- **Python 3.13** con le librerie: `python -m pip install -r requirements.txt`.
- **MATLAB R2025b** con Simulink, Simscape Multibody e Signal Processing Toolbox: serve solo per i modelli e per rigenerare i dati simulati. All'inizio di ogni sessione: `setup_progetto`.
- **Dati**: che cosa scaricare e dove metterlo è in [dati/README.md](../dati/README.md).

| Che cosa vuoi fare | Che cosa serve | Sezione |
|---|---|---|
| Ricontrollare i numeri della v3.2 | Solo la repository | [1](#1-ricontrollo-veloce-senza-dati) |
| Rifare il machine learning della v3.2 | Release `dati-v3.2` | [2](#2-rilevatore-v32) |
| Ricontrollare la v4 | Registrazioni UNSW | [3](#3-ricontrollare-la-v4) |
| Rifare la v4 da capo | Registrazioni UNSW, MATLAB per Simscape | [4](#4-rifare-la-v4-da-capo) |
| Rigenerare i dati simulati | MATLAB, circa 3 notti di calcolo | [5](#5-rigenerare-i-dati-simulati) |
| Provare il codice | Solo la repository | [6](#6-test-del-codice) |

## 1. Ricontrollo veloce, senza dati

```powershell
python strumenti/verifica_v32.py
```

Ricalcola i numeri della v3.2 dai risultati già salvati nella repository e controlla che siano coerenti con il riepilogo. Non serve scaricare niente.

Con le tabelle della release `dati-v3.2` in `dati/`:

```powershell
python strumenti/verifica_v32.py --dati      # controlla anche le impronte SHA-256 delle 8 tabelle
python strumenti/verifica_v32.py --replica   # rifà addestramento e verifica in una copia e confronta i risultati
```

`--matlab` ricalcola in una copia le feature di 14 simulazioni: servono MATLAB e i file `.mat` delle simulazioni, che non sono pubblicati (vedi la sezione 5).

## 2. Rilevatore v3.2

Con le tabelle della release `dati-v3.2` in `dati/`:

```powershell
python ML/v3/esegui_v3.py         # allena e valuta: test simulato, CWRU a 0 hp e UNSW
python ML/v3/test_cieco_cwru.py   # rilevatore sui record CWRU da 1 a 3 hp
python script/v3/figure_v3.py     # rifà le 4 figure della v3 in report/figure/
```

⚠️ Questi comandi sovrascrivono i risultati in `ML/v3/risultati/` e le figure: meglio lanciarli in una copia della repository. I record CWRU da 1 a 3 hp erano il test cieco e sono già stati valutati: rifarlo non è più una prova cieca.

Dettagli sulla pipeline: [ML/v3/LEGGIMI.md](../ML/v3/LEGGIMI.md).

## 3. Ricontrollare la v4

Con le registrazioni UNSW in `dati/unsw/estratti/`:

```powershell
python -B v4/ml/controlli.py        # i controlli nati dalle revisioni del codice, circa 2 minuti
python -B v4/ml/replica_esame.py    # rifà le stime dell'esame finale e le confronta, circa 20 minuti
```

`controlli.py` deve finire con «Tutti e sette a posto». `replica_esame.py` scrive `v4/risultati/replica_esame.json`: le stime devono essere uguali a quelle dell'esame.

⚠️ `python -B v4/ml/esame_finale.py --apri` è già stato lanciato il 28/12/2026 e **non si ripete**: l'esame cieco si fa una volta sola. Le regole sono in [v4/CRITERI.md](../v4/CRITERI.md).

L'impronta del codice della v4 è `3c0d0eb590b07129` ed è scritta in `v4/risultati/replica_esame.json`. Se cambia anche un solo file `.py` della cartella `v4/`, la replica va rifatta.

## 4. Rifare la v4 da capo

L'elenco completo dei comandi, nell'ordine giusto e con i tempi, è nella [guida della v4](../v4/LEGGIMI.md#rifare-tutto). In tutto ci vuole circa un'ora.

Due script rileggono i grafici di un articolo e di una tesi: `v4/riferimento/leggi_grafico.py` e `v4/riferimento/leggi_profilo.py`. I PDF non sono nella repository: si scaricano dalle fonti indicate in [TERZE-PARTI.md](../TERZE-PARTI.md) e vanno messi in `report/documentazione/`, con il nome indicato lì. I valori letti sono già salvati in `v4/riferimento/`, quindi questi due passi si possono saltare.

**Simscape.** Serve circa 1 minuto a prova e 2–3 GB di memoria libera. Prima si ricrea la tabella di contatto per MATLAB, che Git non conserva:

```powershell
python -B -c "import numpy as np; from scipy.io import savemat; a = np.load('v4/fisica/tabella_contatto.npz'); savemat('v4/fisica/tabella_contatto.mat', {k: np.asarray(a[k], float) for k in a.files}, do_compression=True)"
matlab -batch "setup_progetto; addpath('v4/simscape'); prova_simscape; prova_velocita"
python -B v4/simscape/confronta.py
```

## 5. Rigenerare i dati simulati

Solo per chi vuole rifare tutto da zero, in una copia dedicata. Sono 8.050 simulazioni, circa 11 GB.

I piani delle simulazioni (`dati/dataset_v3/piano_*.csv`) sono nella release `dati-v3.2`: contengono parametri e semi di ogni prova, quindi le simulazioni si rifanno identiche. Non serve lanciare `crea_piani_v3`, che scrive piani nuovi.

```matlab
setup_progetto
lancia_notte_v3({'principale','test'}, 4, 7.5)   % 4 processi MATLAB in parallelo, circa 3 GB di memoria l'uno
stato_dataset_v3({'principale','test'}, 4)       % quante prove sono fatte e quante ore mancano
```

I processi si fermano dopo 7,5 ore. Rilanciando lo stesso comando ripartono dalle prove mancanti: con 4 processi servono circa 3 notti.

Poi si ricostruiscono le tabelle delle feature, con la stessa catena per simulato e reale:

```matlab
costruisci_tabella_v3('principale')
costruisci_tabella_v3('test')
costruisci_tabella_v3('principale', 'lunghezza')
costruisci_tabella_v3('test', 'lunghezza')
costruisci_feature_reali_v3                       % CWRU a 0 hp e UNSW: servono i dati grezzi
```

Il test cieco CWRU (`costruisci_feature_cwru_cieco_v3`) è già stato fatto: lo script si rifiuta di rifarlo se la tabella esiste già.

## 6. Test del codice

```powershell
python -B -m unittest strumenti.test_percorsi_v32 strumenti.test_verifica_v32
matlab -batch "setup_progetto; addpath('strumenti'); test_setup_progetto"
```

I test Python lavorano su copie temporanee e non hanno bisogno dei dati. Il test MATLAB controlla che ogni script trovi la cartella giusta del progetto, anche quando sul percorso di MATLAB c'è un'altra copia.
