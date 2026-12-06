# Piano della risimulazione (dataset v3) — notti di simulazione e passi finali

*Scritto il 03/12/2026. Decisioni D64–D90 in `report/registro_decisioni.md`; dettagli tecnici in `report/note_tecniche/fase6_note_tecniche.md`.*

## 1. A che punto siamo

Tutto è pronto tranne le simulazioni in massa:

| Passo | Stato |
|---|---|
| Modello v3 (difetto con carico di Hertz, due configurazioni di carico) | fatto, verificato (cancello 1 superato, D81, D85) |
| Parametri come struttura, intervalli con fonti | fatto (D78, D80) |
| Piani del dataset (pilota 14, principale 7000, test 1050) | scritti in `dati/dataset_v3/piano_*.csv`, **da non riscrivere** |
| Prova pilota (14 prove, un processo) | fatta il 03/12: 14/14, 0 errori, 34–58 s a prova (media 44 s); simulazione riproducibile bit per bit |
| Catena di acquisizione e feature (12 kHz, fondo HUST) | fatto (D79, D86, D90) |
| Feature dei dati reali (CWRU 0 hp, UNSW Test 1–3) | fatte |
| Dimensioni UNSW nel tempo (digitalizzate) | fatte (D77), 36 punti |
| Pipeline Python (rilevamento, lunghezza, classi, CWRU, UNSW, RUL, criteri) | scritta e provata sul pilota (`ML/v3/`) |
| Test cieco CWRU 1–3 hp | script pronti, **mai lanciati** (`costruisci_feature_cwru_cieco_v3.m`, `ML/v3/test_cieco_cwru.py`) |
| **Simulazioni principale + test (8050 prove)** | **da fare: le lancia l'utente di notte** |

## 2. Quante notti servono (rifatto il 03/12 dopo il blocco del PC)

> **03/12, 22:05–22:34: primo lancio con 10 processi fallito.** La RAM si è esaurita: evento di Windows "memoria virtuale insufficiente" alle 22:11, PC bloccato, spegnimento forzato. Nessuna prova salvata, nessun file rotto. Causa: la stima di 2,5 GB a processo veniva dal modello vecchio e non era stata misurata sul v3.

**Misure fatte dopo il blocco**
- Una simulazione v3 occupa **circa 3,2 GB**.
- Con il PC a riposo sono già usati circa 13 dei 31,4 GB di RAM.
- **Prova con 4 processi in parallelo** (12 simulazioni, nessun file salvato): la RAM libera non scende sotto **6,5 GB**.
- Tempi: **21–36 s a prova**; la prima di ogni processo dura 63–79 s, perché compila il modello.

**Quindi**
- Si usano **4 processi** (al massimo 4–5 su questo PC).
- Produzione: circa 450 prove all'ora, cioè **circa 3400 prove in 7,5 ore**.
- Totale da fare: 7000 (principale) + 1050 (test) = **8050 prove** → **3 notti** (la terza parziale).
- Spazio su disco: 1,43 MB a prova → circa **11,5 GB** (liberi 328 GB).

**Protezioni aggiunte**
- `genera_dataset_v3` non inizia una prova se la RAM libera è sotto 4 GB: aspetta, e dopo 10 minuti quel processo si chiude.
- `notte_v3.ps1` lancia al massimo tanti processi quanti ne stanno nella RAM libera del momento (3,2 GB ciascuno più 4 GB per il sistema).
- I processi partono a 20 s di distanza l'uno dall'altro.

## 3. Prima di ogni notte (2 minuti)

1. PC **collegato alla corrente**.
2. **Sospensione disattivata** mentre è collegato (Impostazioni → Sistema → Alimentazione → "Sospendi dopo: Mai"). Se il PC va in sospensione, le simulazioni si fermano: non si perde niente, ma si perde la notte.
3. **Aggiornamenti di Windows in pausa** per una settimana (Impostazioni → Windows Update → Sospendi): un riavvio notturno chiude i processi.
4. Niente altro di pesante aperto (giochi, altre simulazioni).

## 4. Il comando della notte (uguale tutte le notti)

In MATLAB, dalla cartella del progetto:

```matlab
setup_progetto; lancia_notte_v3({'principale','test'}, 4, 7.5)
```

- Apre 4 processi MATLAB minimizzati ("v3 worker 1…4"), a 20 s di distanza. Si può chiudere il MATLAB da cui si è lanciato.
- Ogni processo fa prima le prove del principale, poi quelle del test, **saltando quelle già fatte**: la seconda notte riparte da dove era arrivata la prima.
- Con `7.5` i processi, dopo 7,5 ore, non iniziano prove nuove e si chiudono da soli. Con `Inf` (o senza il terzo argomento) vanno avanti fino alla fine. Il lancio automatico (§4bis) usa `Inf` dal 04/12.
- Una prova interrotta a metà non lascia file rotti (salvataggio con nome temporaneo e poi rinomina).

**Controllo dopo 15–20 minuti** (facoltativo ma consigliato la prima notte):

```matlab
setup_progetto; stato_dataset_v3({'principale','test'}, 4)
```

Deve dire "errori nei log: 0" e un tempo medio per prova. In Gestione attività la memoria deve restare sotto il 90 %. Se la supera, chiudere i processi "v3 worker" e rilanciare con 3 al posto di 4.

### Prompt per Claude Code, se si preferisce farlo lanciare a Claude

> Lancia le simulazioni della notte del dataset v3, come scritto in `planning/piano_risimulazione.md` §4: esegui in MATLAB dal terminale `setup_progetto; lancia_notte_v3({'principale','test'}, 4, 7.5)`. Te lo chiedo io esplicitamente: è il lancio previsto. Dopo circa 15 minuti esegui `stato_dataset_v3({'principale','test'}, 4)` e dimmi tempo medio per prova, errori e ore che mancano. Non fare altro: niente modifiche al codice, niente commit.

### Prompt del mattino

> Controlla le simulazioni della notte: `stato_dataset_v3({'principale','test'}, 4)` in MATLAB. Dimmi quante prove sono fatte, quanti errori ci sono (se ci sono, leggi le righe ERRORE nei log `dati/dataset_v3/log_*_worker*.txt` e dimmi la causa) e quante notti servono ancora. Se sono finite tutte e due i gruppi, segui `planning/piano_risimulazione.md` §5.

## 4bis. Lancio automatico alle 23 (attività pianificata, dal 03/12/2026)

Al posto del comando a mano c'è un'attività dell'Utilità di pianificazione di Windows: **"Simulazioni v3 (progetto diagnostica)"**. Parte **ogni sera alle 23:00 fino all'8/12/2026** ed esegue `script/notte_v3.ps1`.

**Cosa fa lo script**
- Se il PC è in sospensione lo **risveglia**. Il PC usa la sospensione classica (S3) e, collegato alla corrente, ha i timer di riattivazione attivi: non è stata cambiata nessuna impostazione di sistema.
- **Non parte** se il PC va a batteria, se tutte le prove sono già fatte o se ci sono già simulazioni in corso.
- Tiene il PC sveglio finché lavorano i processi MATLAB, senza cambiare le impostazioni di risparmio energia.
- Lancia `lancia_notte_v3({'principale','test'}, 4, Inf)` e aspetta che i processi finiscano. **Dal 04/12 non c'è limite di tempo** (scelta dell'utente): le simulazioni continuano anche dopo il mattino, finché tutte le prove sono fatte. È stato tolto anche il limite di 9 ore dell'attività pianificata. Prima notte (03/12): limite di 7,5 ore, fine alle 6:31.
- Scrive l'avanzamento nel log e lascia che il PC torni in sospensione.
- Log: `dati/dataset_v3/log_notte.txt`. La mattina basta leggere le ultime righe.

**Condizioni perché funzioni**
- PC **collegato alla corrente**: a batteria i timer di riattivazione sono spenti e lo script non parte.
- Utente **connesso a Windows**: va bene in sospensione o con lo schermo bloccato, non dopo "Esci" o un riavvio senza accesso. Un PC spento non si accende.
- Aggiornamenti di Windows in pausa, per evitare riavvii notturni.
- Se il coperchio è chiuso, le prese d'aria devono restare libere: 4 processi scaldano.

**Provato il 03/12**
- Modalità prova (`-Prova`, nessuna simulazione): log, controllo batteria, conteggio delle prove mancanti (8050) e PC tenuto sveglio funzionano.
- Riconoscimento dei processi MATLAB dal loro comando: funziona.
- Il lancio vero e la riattivazione dalla sospensione si vedranno la prima notte.

**Gestione**
- Per saltare una notte: Utilità di pianificazione → attività → *Disabilita*.
- Per toglierla del tutto: `Unregister-ScheduledTask -TaskName 'Simulazioni v3 (progetto diagnostica)'`.
- Dopo l'8/12 non parte più da sola.

## 5. Dopo l'ultima notte (di giorno, circa 1 ora)

> **Fatto il 06/12/2026** (note tecniche Fase 6 §8): passi 1–6 completati. Simulazioni 8050/8050 con 0 errori; correzioni dichiarate D92–D95; test cieco 15/15. Criteri: 1 e 2 ✔, 3 e 4 ✘ (report §9.8). Resta il passo 7 (revisione del collega).

1. **Controllo**: `stato_dataset_v3({'principale','test'}, 4)` → 7000/7000 e 1050/1050, 0 errori. Prove con errore: rilanciare la notte (si rifanno solo quelle) o, se l'errore si ripete, guardare il log.
2. **Tabelle delle feature** (circa 40 minuti, un processo):
   `setup_progetto; costruisci_tabella_v3('principale'); costruisci_tabella_v3('test')`
3. **Pipeline**: `py ML/v3/esegui_v3.py` → `ML/v3/risultati/principale_test/` (metriche.json, tabelle, modello congelato). Le scelte del modello si fanno solo con la validazione incrociata sul principale; il test si guarda una volta.
4. **Lettura dei risultati contro i criteri D87 e D91** (escono in `metriche.json` → `criteri_D87`), senza cambiare niente dopo averli visti. Se qualcosa va cambiato, si dice nel report che il test è stato usato.
5. **Test cieco CWRU 1–3 hp, una sola volta**: `costruisci_feature_cwru_cieco_v3` in MATLAB, poi `py ML/v3/test_cieco_cwru.py`.
6. Documentazione dei risultati: note tecniche Fase 6 §8, report, diario, spiegazioni, `STATO_PROGETTO.md`.
7. Il collega rivede `ML/v3/` (guida: `ML/v3/LEGGIMI.md`).

## 6. Cancelli e cosa fare se un risultato non va

| Controllo | Atteso | Se no |
|---|---|---|
| Errori di simulazione | 0 (pilota: 0 su 14) | leggere il log; se è un caso limite dei parametri, segnarlo e andare avanti (le prove mancanti si contano) |
| Rilevamento sul test (D87.1) | balanced accuracy ≥ 95 % | riportare; guardare in che fascia sbaglia (attesa la 0,05–0,5 mm con fondo alto e g basso) |
| CWRU (D87.2) | sani tutti sani; 130/234/135/238 difetto | riportare; il test cieco si fa comunque con il sistema così com'è |
| UNSW, lunghezza (D87.3) | MAE ≤ 1 mm sopra 2 mm | riportare; confronto con la stima fisica (`L_fisica`) |
| RUL (D91) | RUL vero nell'intervallo previsto 5–95 % in almeno 6 casi su 9 | con le misure vere 6/9, appena sufficiente: con la rete può non bastare. Si riporta com'è, con l'errore relativo e il ±20 % come informazione (note tecniche Fase 6 §6.5) |

## 7. Cosa NON fare

- Non riscrivere i piani (`crea_piani_v3`): cambierebbero le macchine sorteggiate.
- Non guardare i record CWRU a 1–3 hp prima del passo 5.5.
- Non scegliere modelli o soglie guardando il gruppo test o i dati reali.
