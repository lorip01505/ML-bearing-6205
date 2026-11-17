# Piano finale del progetto — cosa avremo e come chiuderlo

*Piano iniziale del 13/10/2026, aggiornato il 10/11/2026 dopo la decisione D59. Il RUL/LSTM è stato rimosso; la Fase 4 ora confronta i modelli sul simulato e verifica il trasferimento zero-shot della rete al CWRU. La verifica rifatta il 17/11/2026 con le feature CWRU corrette riconosce sano/guasto su tutti i 7 record (5 per il motivo giusto), ma sottostima la severità dei difetti grandi (note tecniche Fase 4 §7–§8).*

---

## 1. Cosa avremo concretamente alla fine

| # | Prodotto | Di chi | Stato al 13/10/2026 |
|---|---|---|---|
| 1 | **Modello fisico** Simscape del sistema (albero, cuscinetti, supporti), sano e con difetto sull'anello esterno, costruito da script e con ogni numero giustificato: il "banco prova virtuale" | utente | fatto (Fasi 1–2) |
| 2 | **Generatore di dati**: prove a velocità e severità a piacere, con rumore (oggi 180 prove) | utente | fatto (Fase 2) |
| 3 | **Catena di diagnosi e trasferimento**: segnale → feature → regressione della severità/classificazione → verifica rete simulato/reale | feature: fatto (Fase 3); ML e test CWRU preliminare: eseguiti (Fase 4) | in corso; zero-shot CWRU: sano/guasto 7/7 (5 per il motivo giusto), severità dei difetti grandi sottostimata |
| 4 | **Risultati misurati**: metriche su velocità/severità mai viste e sul CWRU, con limiti espliciti | entrambi | Fasi 4–5 |
| 5 | **Documentazione d'esame**: report, registro decisioni, spiegazioni da zero, figure | entrambi | aggiornata fase per fase |

In una frase: il progetto è una **dimostrazione di metodo**. Un modello fisico permette di generare dati di guasto senza rompere cuscinetti veri, e da quei dati un algoritmo impara a riconoscere il guasto.

## 2. Che cosa si può generalizzare ad altri cuscinetti

Il progetto ha tre strati, che si trasferiscono a un'altra macchina in modo molto diverso.

| Strato | Si generalizza? | Perché |
|---|---|---|
| **1. Fisica del cuscinetto** (BPFO, BPFI, BSF, FTF) | **Sì, completamente** | Dipende solo dalla geometria (numero di sfere, diametri, angolo di contatto) e dalla velocità |
| **2. Analisi del segnale** (inviluppo, feature) | **Sì, con accortezze** | È lo stesso metodo degli strumenti industriali. Serve conoscere velocità, frequenza di campionamento e una banda di risonanza: su una macchina sconosciuta conviene sceglierla in automatico (kurtogramma, upgrade U04). Verificato sui dati reali CWRU: BPFO trovata nel 130 e nel 234 |
| **3. Classificatore addestrato** | **No, così com'è** | Ha imparato sul *nostro* sistema simulato (risonanze, masse, rumore). Misurato: a parità di difetto l'ampiezza relativa a BPFO del CWRU è circa 10 volte più bassa di quella del modello (note tecniche Fase 3 §4.3). Su un'altra macchina va riaddestrato |

## 3. Tre possibili versioni di "strumento per tutti"

### A. Strumento di diagnosi senza ML — **consigliato come prodotto finale espandibile**

- **Ingressi**: geometria del cuscinetto (o modello dal catalogo), velocità, frequenza di campionamento, file con il segnale misurato.
- **Uscite**:
  1. frequenze caratteristiche calcolate;
  2. spettro d'inviluppo con BPFO, BPFI, BSF e FTF evidenziate;
  3. indicazione del tipo "riga forte a BPFO, X volte sopra il fondo → probabile difetto sull'anello esterno";
  4. valori delle feature.
- **Perché funziona per tutti**: si basa sulla fisica e sul confronto con il livello del rumore, non su un addestramento.
- **Riusa**: `estrai_feature.m`, le formule di `params_feature.m`, i controlli BPFI/BSF di `verifica_feature.m`.
- **Forma**: dashboard (vedi §6, scelta 1).
- **Misura dal vivo** (facoltativa, 19/10/2026): con l'ESP32 dell'utente come scheda di acquisizione, oppure con un Raspberry Pi come dispositivo autonomo. Opzioni, componenti e conti nell'upgrade **U13** (D48, rimandato).

### B. Procedura completa da adattare al proprio sistema — **da offrire come guida documentata**

Tutto è costruito da script e i parametri stanno nei file `params_*.m`, quindi chiunque può:

1. inserire i parametri del proprio sistema (cuscinetto, albero, masse e rigidezze dei supporti, carico, velocità);
2. rigenerare i modelli (`build_*.m`) e il dataset (`genera_dataset.m`);
3. ricalcolare le feature (`costruisci_tabella_feature.m`);
4. riaddestrare il classificatore con il banco di prova della Fase 4.

**Limiti da dichiarare**:
- servono dati che spesso non si conoscono (rigidezze, masse, smorzamento dei supporti);
- ci vogliono ore di simulazione: 180 prove da circa 25 s sono più di un'ora in serie, meno con i processi paralleli;
- il risultato va verificato su qualche misura vera;
- valgono le semplificazioni del modello: albero rigido, rumore bianco, nessuna modulazione a 1× (U01–U03).

È un lavoro, non un pulsante: si consegna come file `.md` "Come adattare il progetto al tuo cuscinetto", con l'elenco dei parametri da cambiare e l'ordine degli script.

### C. La rete simulata applicata a una macchina reale — **non trasferibile senza verifica**

Il baseline MLP è stato applicato zero-shot al CWRU (rifatto il 17/11/2026 con le feature corrette): sano/guasto giusto in 7 record su 7 (per il difetto da 0,36 mm, che non mostra la BPFO, per il motivo sbagliato: L12), classe giusta in 5 su 7 (balanced accuracy 66,7 %); i due difetti grandi sono stimati come lievi. Non va presentato come un classificatore trasferibile per la severità. Il metodo di analisi si applica al reale, ma il modello allenato sul simulato richiede ulteriore studio e un test reale indipendente.

## 4. Il messaggio per l'esame

> Il modello fisico genera dati utili per lo sviluppo ML, ma una buona prestazione sul simulato non garantisce il trasferimento: la baseline MLP sul CWRU ha balanced accuracy 33,3 %. Servono dati reali indipendenti per verificare l'adattamento.

È una conclusione forte e onesta, e risponde in anticipo alla domanda "ma funziona sul mio cuscinetto?".

## 5. Altre attività emerse e ancora da decidere

### 5.1 Ampliamento della Fase 3 (proposte del 13/10/2026)

> **13/10/2026, sera: rimandati tutti** per scelta dell'utente; diventano gli upgrade **U05–U11** (`report/upgrade_futuri/`). Il punto 6 era già U04.

1. **Feature meno dipendenti dalla velocità**: è il punto debole misurato; gli errori stanno tutti alla velocità mai vista. *Priorità alta.*
2. **Robustezza al rumore**: feature ricalcolate con rumore ×2, ×4, ×8, senza nuove simulazioni. *Priorità alta, costo minimo.*
3. **Feature reali CWRU a finestre di 2 s**: estrazione completata; aggregazione per record usata nella prima verifica zero-shot.
4. **Selezione delle feature** (mRMR, ReliefF o Diagnostic Feature Designer): da 19 a poche.
5. Velocità nota con incertezza dell'1–2 %: frequenza esatta contro picco in finestra (metodo del collega). *Fase 5.*
6. Banda adattiva con il kurtogramma (U04). *Fase 5.*
7. Confronto più ampio con il CWRU: tutti i file dell'anello esterno, 4 carichi. *File scaricati il 17/11/2026 (`dati/cwru_esteso/`), da tenere come test cieco (A09).*
8. Figure per il report: correlazione fra feature, proiezione PCA.

### 5.2 Ambiente di lavoro per il ML (cartella `ML/`)

1. Tabella delle feature numerata (`v1`, `v2`…), con la scheda delle colonne.
2. Split *leave-one-speed-out* fissati in un file, uguali per tutti.
3. Banco di prova unico: accuratezza per velocità, matrice di confusione, errore sulla severità, con 10 inizializzazioni.
4. Modello di riferimento da battere: bagged trees, 93,3 % a 3000 rpm dopo la correzione D45 (prima 95,6 %; note tecniche Fase 3 §10). *Dal 27/10/2026 il riferimento è la ridge del collega (RMSE 0,027, note tecniche Fase 4 §3.4).*
5. Lettura in MATLAB e in Python.
6. Registro dei record reali e dei relativi gruppi di adattamento/test, senza leakage fra record.

Il RUL e l'LSTM per RUL non fanno piu' parte del progetto (D59). Per l'adattamento di dominio non si deve usare il CWRU gia' esaminato come test cieco: serve un gruppo reale indipendente: i record CWRU a 1–3 hp, scaricati il 17/11/2026 e mai guardati (A09), oppure un altro dataset.

## 6. Scelte aperte (da decidere con il collega)

| # | Scelta | Opzioni | Note |
|---|---|---|---|
| 1 | Forma della dashboard (versione A) | **App MATLAB** (App Designer) / **pagina web** | MATLAB: naturale per l'esame e riusa il codice così com'è, ma serve MATLAB per usarla (per distribuirla senza MATLAB servirebbe MATLAB Compiler, licenza da verificare). Web: la apre chiunque, ma l'analisi va riscritta in JavaScript e la parte di ML è difficile da includere |
| 2 | Quando farla | dopo la Fase 4 / in Fase 5 | Dopo la Fase 4 potrebbe mostrare anche il classificatore *del nostro sistema*, dichiarato come tale |
| 3 | Guida della versione B | sì / no | Costo basso: è soprattutto documentazione |
| 4 | Ampliamento della Fase 3 (§5.1) | quali punti | Proposta: 1 e 2 subito; il punto 3 è stato sostituito dalla verifica CWRU zero-shot |
| 5 | Ambiente ML (§5.2) | linguaggio (MATLAB / Python / entrambi); quali punti; prima o dopo il §5.1 punto 1 | Se il §5.1 punto 1 si fa prima, la tabella consegnata è già quella migliorata |

## 7. Ordine proposto per chiudere

1. Chiudere la Fase 3 (revisione dell'utente, consegna al collega, eventuale ampliamento del §5.1).
2. Preparare l'ambiente ML (§5.2) e passarlo al collega.
3. Fase 4: confronto ridge/Random Forest/MLP e verifica sim-to-real; baseline zero-shot già eseguita (sano/guasto si trasferisce, la severità dei difetti grandi no). Per l'adattamento: messa a punto sui record a 0 hp, verifica una sola volta sui record a 1–3 hp (A09).
4. Fase 5: robustezza (rumore, U02–U04, velocità incerta, CWRU).
5. Prodotto finale: dashboard (versione A) e guida per adattare il progetto (versione B).
6. Report finale con il messaggio del §4 e la presentazione.
