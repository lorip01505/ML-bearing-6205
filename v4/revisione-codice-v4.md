# Revisione del codice e dei risultati della v4

Revisione svolta da Codex, con un secondo agente indipendente in sola lettura.

**Oggetto:** cercare errori nel codice di v4 che possano falsare i risultati, verificando la coerenza con `LEGGIMI.md` e `CRITERI.md`.

**Vincoli rispettati durante la revisione:** nessun file modificato; nessuna apertura o enumerazione delle cartelle UNSW “Multiple speeds”, dei dati KAIST 2023 o di NOVIC+. Questo documento è stato creato successivamente, su richiesta, per condividere la revisione. Non contiene correzioni al codice.

I percorsi collegati sono relativi alla cartella `v4`. I numeri di riga indicano il codice esaminato e possono cambiare dopo eventuali modifiche.

## Valutazione complessiva

**La v4 non è ancora pronta per aprire l’esame finale.** I principali risultati a 6 Hz tornano, ma sono presenti problemi nel codice che possono compromettere la valutazione finale o rendere ambigue le misure dei difetti lunghi.

I rilievi seguenti distinguono gli errori riprodotti dai limiti il cui impatto resta da quantificare. Non dimostrano che tutti i risultati esistenti siano falsi.

## 1. Priorità alta — L’esame può essere promosso senza le 51 registrazioni previste

**Riferimenti:** [ml/esame_finale.py](ml/esame_finale.py), funzione `momenti()`, righe 45–73; funzione `pagella()`, righe 96–104.

Il criterio richiede **51 registrazioni valutate**, ma il codice calcola il voto su quelle ricevute senza verificarne completezza, unicità e validità numerica.

Il revisore indipendente ha riprodotto questi casi in memoria:

- Una sola registrazione, con errore zero: **esame promosso**.
- Due registrazioni, una corretta e una con errore mancante (`NaN`): **esame promosso**, perché la media ignora il valore mancante.

C’è anche un problema collegato: `svolgi()`, alla riga 81 dello stesso file, prende come fondo la prima registrazione disponibile, **senza controllare che abbia ruolo `rumore`**.

Se manca il fondo iniziale di una velocità, una registrazione destinata al voto può diventare anche il fondo usato per generare l’allenamento. Questo comportamento è stato riprodotto con dati artificiali: una registrazione con ruolo `voto` è stata scelta come fondo e poi valutata.

**Conseguenza:** prima dell’apertura servono controlli obbligatori sui 9 fondi, sulle 51 registrazioni, sulla separazione dei ruoli e sui valori finiti. Non sono emerse prove che questa contaminazione sia già avvenuta nei risultati presenti.

La protezione che registra l’apertura prima di leggere i segnali è invece presente, alle righe 123–125. Il problema riguarda l’integrità del campione valutato, non l’assenza di quella protezione.

## 2. Problema concreto — Il riconoscimento del segno può confondere i difetti lunghi

**Riferimento:** [misure/inseguimento.py](misure/inseguimento.py), righe 72 e 93.

Il codice decide quale verso del segnale rappresenta il difetto usando la sua **asimmetria statistica**. Per alcuni difetti lunghi ammessi dal simulatore, questa asimmetria cambia segno: l’algoritmo può quindi misurare lo spazio fra i cali anziché il calo.

Il problema è stato verificato separatamente dal coordinatore e dal revisore. Quest’ultimo lo ha riprodotto anche attraverso la funzione completa `misura_calo()`, con segnali artificiali periodici:

| Lunghezza vera | Larghezza estratta | Profondità estratta |
|---|---:|---:|
| 8,6 mm | 8,428 mm | 10,462 µm |
| 9,3 mm | 8,424 mm | 10,433 µm |

**Due difetti diversi di 0,7 mm producono quasi gli stessi due ingressi del ML.**

Condizioni della prova: `Macchina(10500)`, larghezza del difetto 4 mm, profondità 0,075 mm, parametro delle estremità 1; segnali periodici di 4 secondi, campionati a 6.000 Hz, con albero a 5,8 giri/s, costruiti dai profili filtrati del modello.

Il problema compare anche con parametri interni agli intervalli, non soltanto ai loro estremi. Per esempio, con lunghezza 9,2 mm ed estremità 0,95, la larghezza fisica al 20% è circa 9,017 mm, mentre dopo l’inversione diventa circa 8,554 mm.

**Conseguenza:** la larghezza può diventare non monotona rispetto alla lunghezza del difetto, rendendo ambigua la stima dei casi lunghi.

**Limite della conclusione:** non è stato quantificato quanto pesi sul MAE complessivo. Non è possibile attribuirgli automaticamente gli errori UNSW osservati. Serve gestire l’ambiguità del segno, verificando anche la polarità del sensore reale; non basta eliminare indiscriminatamente la correzione del segno.

## 3. Problema numerico — Alcune prove simulate escono dalla tabella di contatto

**Riferimento:** [fisica/modello_rapido.py](fisica/modello_rapido.py), funzione `quota_persa()`, righe 60–67.

La lunghezza usata nel contatto è:

`lunghezza del difetto + 2 × bordo`

La tabella copre **0,5–9,5 mm**, ma gli intervalli del generatore permettono di uscire da questo campo. Ricostruendo i parametri dei 3.000 casi di allenamento sono emersi:

- **3 casi** sotto 0,5 mm;
- **74 casi** sopra 9,5 mm;
- un intervallo effettivo di circa **0,455–10,052 mm**.

Il codice tronca silenziosamente la richiesta al limite della tabella; per le lunghezze superiori riscala inoltre le distanze usando la lunghezza richiesta. Si ottiene quindi un’approssimazione della geometria fuori tabella, senza una verifica esplicita.

**Conseguenza:** una parte dell’allenamento usa casi non coperti direttamente dal calcolo tabulato. L’effetto finale sulle stime resta da misurare: non sarebbe corretto dichiarare per questo falsi tutti i risultati.

## 4. Conclusione scientifica troppo forte — Lo 0,21 mm non è un limite minimo dimostrato

**Riferimento:** [ml/limite.py](ml/limite.py), funzione `pavimento()`, righe 40–43.

La funzione cerca soltanto la **migliore correzione costante della larghezza al 20%**. Il risultato ricalcolato è circa **0,212 mm**, quindi il numero torna.

Questo però non dimostra che:

- nessun altro stimatore possa scendere sotto 0,2 mm;
- tutta la parte restante dell’errore venga dal microscopio;
- altre informazioni del segnale siano inutili.

La formulazione difendibile è:

> Una correzione costante della sola larghezza lascia circa 0,21 mm di errore su questi dati.

Anche gli **0,04 mm di ripetibilità** richiedono cautela: sono la mediana dello scarto da una retta in 28 finestre selezionate di cinque registrazioni. Il ricalcolo dà circa 0,0445 mm. Non equivalgono automaticamente all’accuratezza sulla crescita reale del difetto.

## 5. Risultati principali confermati

La verifica è stata ricostruita unendo le stime delle singole registrazioni alle dimensioni di riferimento, senza prendere per buono soltanto il JSON.

**Fonti locali:** [stima_nel_tempo.csv](risultati/stima_nel_tempo.csv), [dimensioni_corrette.csv](riferimento/dimensioni_corrette.csv), [verifica_unsw.csv](risultati/verifica_unsw.csv), [collaudo_esame.csv](risultati/collaudo_esame.csv) e relativi riepiloghi JSON.

| Verifica | Risultato | Esito rispetto ai criteri |
|---|---:|---|
| Errore medio, 24 misure ≥ 2 mm | **0,24521 mm** | Supera 0,2 mm: obiettivo mancato |
| Errore massimo | **0,72772 mm** | Supera 0,5 mm: obiettivo mancato |
| Misure entro 0,5 mm | **20/24** | Quattro oltre il limite |
| Difetti oltre 3,5 mm rilevati | **17/17** | Obiettivo raggiunto sul campione |
| Falsi allarmi | **1/18** | Al limite ammesso |
| Copertura del margine | **20/24 = 83,3%** | Inferiore al 90% dichiarato |
| Collaudo dell’esame a 6 Hz | **Circa 0,292 mm**, 17 voti | Supera 0,25 mm: obiettivo mancato |

La prova interna riporta **0,265 mm**, quindi manca anch’essa l’obiettivo. Questo valore è stato verificato nel riepilogo, **non rigenerando integralmente tutte le prove interne**.

Tornano anche i ritardi degli allarmi: **−2.502, +33.892 e +10.746 giri**. Sono calcolati con la mediana causale di tre stime e con il superamento reale interpolato fra misure al microscopio: vanno descritti come tali.

Il codice usa correttamente la soglia stretta **> 3,5 mm**, il MAE sui difetti **≥ 2 mm** e il bias come **stima meno misura**.

## 6. Incongruenze nelle dichiarazioni e nei criteri

### Microscopio usato solo per il voto finale

La formulazione è troppo assoluta. [SCELTE.md](SCELTE.md) dichiara che le misure a 6 Hz hanno guidato la soglia del 20%, il limite sui cali piccoli e la scelta fra varianti.

L’allenamento supervisionato usa etichette simulate; lo sviluppo del metodo ha comunque usato i risultati reali. Lo **0,245 mm resta una verifica esplorativa**, non una prova cieca. La documentazione riconosce già parte di questo limite, ma la regola generale va letta con questa precisazione.

### Uso dei giri nell’esame finale

L’allenamento usa un intervallo pari al **93–100% della velocità nominale**, non la velocità misurata di ogni registrazione. Quest’ultima viene estratta dopo l’allenamento.

È una differenza rispetto alla formulazione dei criteri. L’intervallo potrebbe comunque coprire adeguatamente le velocità reali: l’effetto sui dati sigillati non è verificabile ora.

### Prova KAIST sano/difetto

La prova KAIST sano/difetto **non è implementata nello script finale esaminato**. Lo script riguarda UNSW e la lunghezza. La parte KAIST richiede ancora un protocollo e un percorso dedicati.

## 7. Controlli eseguiti

Sono stati esaminati i **22 file Python e i quattro script MATLAB** di v4.

| Controllo | Esito e portata |
|---|---|
| Sintassi dei 22 file Python | Nessun errore |
| Sei segnali originali ammessi a 6 Hz | Misure replicate entro gli arrotondamenti |
| Nove prove simulate | Rigenerate, coerenti con i CSV salvati |
| Parametri dei 3.000 casi di allenamento | Ricostruiti per verificare i limiti della tabella; non tutte le tracce sono state rigenerate |
| Lettura del grafico originale | **39 punti riletti**, coincidenti con quelli salvati |
| Abbinamento ai fermi | Ricostruite le **35 misure utilizzate** |
| Errori, allarmi e copertura a 6 Hz | Coerenti con le tabelle e i riepiloghi |
| Confronti Simscape | Riepiloghi numerici coerenti con i CSV, senza rilanciare MATLAB |
| Impronta del codice | Coincide con quella del collaudo salvato |
| Integrità del voto finale | Riprodotte promozioni improprie con campione incompleto o valori mancanti |
| Separazione fra fondo e voto | Riprodotto l’uso di una registrazione da valutare come fondo |
| Segno nei difetti lunghi | Problema riprodotto da entrambi gli agenti, anche nella funzione completa di estrazione |

Sono stati anche riaddestrati i tre stimatori dai CSV di allenamento: le predizioni differiscono dalle salvate fino a circa **0,029 mm**. I CSV sono arrotondati; questa verifica non costituisce una replica identica dell’intera pipeline e non isola da sola la causa di tutti gli scarti.

## 8. Revisione indipendente e limiti

Il coordinatore ha esaminato la pipeline, i modelli fisici, la generazione delle prove, le conclusioni scientifiche e la coerenza dei risultati, eseguendo i ricalcoli e le repliche campionarie descritti sopra.

Il **secondo agente indipendente**, con contesto separato e in sola lettura, ha controllato il voto finale, la separazione dei fondi, i risultati aggregati e il problema del segno. Ha riprodotto i casi limite con dati artificiali in memoria.

**Non sono stati eseguiti:**

- l’esame sui dati sigillati;
- una replica completa di tutte le simulazioni, dell’allenamento e della prova interna;
- nuove simulazioni MATLAB/Simscape;
- una verifica integrale di tutte le digitalizzazioni e di tutte le affermazioni tratte dalle pubblicazioni.

La coincidenza dei risultati salvati e delle repliche campionarie non certifica l’assenza di altri errori. I problemi potenziali dell’esame non dimostrano che i risultati a 6 Hz siano già contaminati.

## 9. Raccomandazione

**Mantenere chiuso l’esame finale.** Prima vanno sistemati i controlli del campione e dei fondi, poi verificati il segno dei difetti lunghi e i casi fuori tabella.

I risultati a 6 Hz possono restare come **risultati esplorativi confermati nei controlli descritti**, con gli obiettivi mancati e i limiti indicati in questa revisione. La conclusione sul presunto limite minimo di 0,21 mm deve essere ridimensionata.

Nessuna correzione è stata applicata durante questa revisione.
