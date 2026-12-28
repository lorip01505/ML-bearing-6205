# Limiti noti del modello — spiegati da zero

*Scritto il 03/11/2026. Elenco di tutto ciò che il nostro modello (fisico e di ML) **non** rappresenta o rappresenta in modo semplificato. Per ognuno: cosa vuol dire, perché succede, che conseguenze ha, cosa si potrebbe fare e come dirlo all'esame. I numeri vengono dai documenti del progetto (fonte tra parentesi).*

> **Perché questo file è importante.** Ogni modello è una semplificazione. All'esame non è un problema che il modello abbia dei limiti: lo è non saperli. Un limite dichiarato, spiegato e misurato è un punto a favore.

---

## Parole che servono

- **Segnale di vibrazione**: l'accelerazione misurata sul supporto del cuscinetto, istante per istante (20 000 valori al secondo).
- **Colpo**: quando una sfera passa sul difetto dà una piccola "martellata". La struttura risponde vibrando alle sue frequenze proprie (2–3,4 kHz nel nostro modello) e poi si smorza, come una campana colpita.
- **BPFO**: quante volte al secondo una sfera passa sul difetto dell'anello esterno; a 1800 rpm vale 107,5 Hz, cioè un colpo ogni 9,3 ms.
- **1×**: la frequenza di rotazione dell'albero, cioè un giro (a 1800 rpm sono 30 giri al secondo, 30 Hz).
- **Inviluppo**: la curva che segue "l'altezza" delle oscillazioni. Ogni colpo diventa una gobba, così si vede il ritmo dei colpi.
- **Spettro**: il grafico che dice quanta energia c'è a ogni frequenza. Un picco a una frequenza vuol dire "qui c'è qualcosa che si ripete con questo ritmo".

---

## L1. Il segnale simulato è più "pulito" di quello reale

### Cosa abbiamo misurato
Con lo stesso difetto (0,18 mm sull'anello esterno, a ore 6, ~1800 rpm), modello e banco reale CWRU (file 130.mat) danno:

| Grandezza | Modello | CWRU reale | Cosa vuol dire |
|---|---|---|---|
| rms (intensità media della vibrazione) | 5,52 m/s² | 6,56 m/s² | Simili (−16 %): **l'energia totale è giusta** |
| kurtosis | 17 | 7,7 | Il modello è **più "a picchi"** |
| ampiezza relativa a BPFO nell'inviluppo | ~0,9 | circa 10 volte più bassa | Nel modello **quasi tutto** il segnale in banda è fatto dai colpi |

*(note tecniche Fase 2 §6; report §7; note tecniche Fase 3 §4.3)*

### Cos'è la kurtosis
È un numero che dice **quanto un segnale è fatto di picchi isolati** rispetto a un "fruscio" uniforme:
- un rumore casuale qualsiasi (gaussiano) ha kurtosis **3**;
- se nel segnale ci sono colpi forti separati da tratti calmi, la kurtosis **sale**.

Esempio a parole: una pioggia fitta e regolare ha kurtosis bassa; qualche grosso chicco di grandine in un silenzio quasi totale ce l'ha altissima. Il nostro modello somiglia più alla grandine: colpi netti, e fra un colpo e l'altro quasi niente. Il segnale vero ha colpi meno netti, "annegati" in altra vibrazione.

### Cos'è l'ampiezza relativa a BPFO
È la feature `env_bpfo_1x_rel`: dice **che frazione** del segnale filtrato pulsa esattamente al ritmo dei colpi.
- Nel modello vale circa 0,9 per qualunque guasto: quasi tutta la vibrazione in banda viene dal difetto.
- Nel CWRU è circa dieci volte più bassa: il difetto c'è e si vede (la riga a BPFO è la più alta), ma è **una parte** del segnale, non quasi tutto.

### Perché succede
Il nostro modello contiene **solo** tre cose: i colpi del difetto, lo sbilanciamento (piccolissimo) e un rumore bianco aggiunto dopo. Una macchina vera ha in più:
1. **altre sorgenti di vibrazione**: motore, giunto, l'altro cuscinetto, il carico del banco, il telaio;
2. **un percorso più complicato** fra il difetto e il sensore: più pezzi, più giunzioni, più smorzamento. La "campanellata" di ogni colpo si allunga e si sovrappone alla successiva, e i picchi diventano meno netti;
3. **la modulazione a 1×** (vedi L4), che rende i colpi irregolari;
4. **un difetto vero non è una semi-sinusoide perfetta**: la sfera "entra" nel difetto e poi "esce" urtando il bordo, e la forma del colpo cambia da passaggio a passaggio.

### Che conseguenze ha
- Per **il nostro dataset**: il guasto si vede molto bene, anche troppo. Il caso più debole (s = 0,1) è sotto il rumore nel segnale grezzo, eppure l'inviluppo lo separa dai sani di almeno 14 volte. Su una macchina vera sarebbe probabilmente più difficile.
- Per **il classificatore**: le feature di una macchina vera cadono in valori che **non ha mai visto** durante l'allenamento (vedi L2).
- **Non** vuol dire che il modello sia sbagliato: l'energia (rms) torna entro il 16 % **senza aver tarato nessun parametro**, e la riga a BPFO compare dove deve. Vuol dire che è **semplificato**.

### Cosa si potrebbe fare
Aggiungere ciò che manca: fondo reale (U02), modulazione (U03), una risposta della struttura più smorzata. Poi misurare se la kurtosis si avvicina a 7,7. Va detto però che tarare il modello per far tornare la kurtosis rischia di diventare "aggiustare i numeri finché tornano", cosa che finora abbiamo sempre evitato.

### Come dirlo all'esame
> "Il modello riproduce l'energia della vibrazione reale entro il 16 % senza taratura, ma è più impulsivo: kurtosis 17 contro 7,7. Contiene solo il difetto, mentre il banco reale contiene anche le altre sorgenti della macchina. Per questo il guasto simulato è più facile da riconoscere di quello reale."

---

## L2. Il classificatore non funziona così com'è su una macchina vera

### Cosa vuol dire
Il modello di ML ha imparato a riconoscere il guasto **sul nostro sistema simulato**: le sue risonanze, le sue masse, il suo livello di rumore, la sua posizione del sensore. Se gli diamo il segnale di un'altra macchina, anche con lo stesso cuscinetto, le feature hanno valori diversi e il modello può sbagliare senza accorgersene.

**Esempio.** Una persona impara a riconoscere se un'auto ha un problema al motore ascoltando sempre la stessa auto. Su un'altra auto i rumori "normali" sono diversi: potrebbe scambiare un rumore normale per un guasto, o non sentire un guasto vero. Ha imparato **quell'auto**, non "i motori".

### Che cosa invece si trasferisce
Il progetto ha tre strati *(piano finale §2)*:

| Strato | Si trasferisce a un'altra macchina? | Perché |
|---|---|---|
| Frequenze di guasto (BPFO, BPFI, BSF) | **Sì** | Dipendono solo dalla geometria del cuscinetto e dalla velocità |
| Metodo di analisi (filtro, inviluppo, feature) | **Sì, con accortezze** | È lo stesso degli strumenti industriali; va scelta la banda giusta per la nuova macchina (U04). Verificato: sul CWRU trova la BPFO nei file 130 e 234 |
| Rete addestrata sul simulato | **In parte** | Nel test zero-shot MLP sul CWRU (rifatto il 17/11/2026) riconosce sano/guasto in 7 record su 7 (per il difetto da 0,36 mm, che non mostra la BPFO, per il motivo sbagliato: L12) e stima bene il difetto piccolo (130: 0,42 contro 0,33), ma sottostima molto i due difetti grandi (197: 0,07 contro 0,67; 234: 0,44 contro 1): classe giusta 5 su 7 |

### Perché succede
Si chiama **cambio di dominio** (*domain shift*): i dati di allenamento (il "dominio sorgente", il simulato) e quelli d'uso (il "dominio destinazione", la macchina vera) hanno distribuzioni diverse. Ogni modello di ML funziona bene solo su dati simili a quelli su cui è stato allenato.

La verifica è stata eseguita il 10/11/2026 su 7 record CWRU e rifatta il 17/11/2026, dopo aver trovato che lo script calcolava le feature CWRU con una frequenza di campionamento sbagliata (20 kHz invece di 12 kHz per i guasti e 48 kHz per i sani; note tecniche Fase 4 §8). Con le feature corrette, aggregando 32 finestre da 2 s per record, la rete MLP allenata solo sul simulato ha accuracy 71,4 % (5 su 7), balanced accuracy 66,7 % e MAE di severità 0,180 (prima della correzione: 57,1 %, 33,3 % e 0,296). Sano contro guasto è giusto in tutti e 7 i record, ma per il difetto da 0,36 mm (197), che non mostra la BPFO, la risposta "guasto" viene da uno spettro diverso dal simulato e non dal difetto (L12). L'errore resta sulla **severità dei difetti grandi**, e ha una causa fisica: nel CWRU l'rms del segnale vale 6,5 / 1,0 / 5,7 m/s² per i difetti di 0,007" / 0,014" / 0,021", cioè **non cresce** con la larghezza del difetto, mentre nel modello cresce (5,5 / 16 / 20 m/s² a 1800 rpm), perché l'ampiezza del colpo è proporzionale alla severità (D31). Il modello quindi lega la severità soprattutto all'ampiezza della vibrazione, e sul banco reale questo legame non c'è. È una verifica preliminare con un solo record per condizione di guasto, non una stima generale delle prestazioni. Il CWRU 197 non mostra BPFO con la catena corrente e resta incluso come caso difficile.

### Cosa si potrebbe fare
Ci sono diversi modi per avvicinare i due domini. Sono descritti nell'upgrade **U14** (`upgrade_futuri/U14_classificatore_trasferibile.md`): feature normalizzate rispetto al sano della stessa macchina, dati simulati con parametri variati a caso, adattamento di dominio, riallenamento con pochi dati veri. La verifica naturale è il CWRU: ha lo stesso cuscinetto e difetti di 0,18 / 0,36 / 0,53 mm, cioè proprio s = 0,33 / 0,67 / 1 della nostra scala.

### Come dirlo all'esame
> "Il metodo e la catena di analisi sono generali; il classificatore va riaddestrato per ogni macchina, e il modello fisico serve proprio a generare i dati per farlo." *(piano finale §4)*

---

## L3. Rumore bianco al posto del fondo reale

### Cosa vuol dire
Al segnale simulato aggiungiamo un **rumore bianco gaussiano** con σ = 0,652 m/s² (D36):
- **gaussiano**: ogni valore è casuale, con la classica "curva a campana";
- **bianco**: ha la **stessa energia a tutte le frequenze**, come la luce bianca contiene tutti i colori. Il suo spettro è piatto.

Il livello (0,652 m/s²) è giusto: è l'rms misurato sul CWRU con cuscinetto sano. La **forma** invece no: il fondo vero non è piatto. Contiene picchi a frequenze precise (giri del motore e loro multipli, rete elettrica, altri componenti del banco). Si dice **colorato**.

### Perché l'abbiamo fatto
Il fondo vero del CWRU ha kurtosis 2,76–2,96, cioè quasi 3: si comporta **come** un rumore gaussiano. Il rumore bianco è quindi una buona prima approssimazione e non dipende da un banco particolare. *(note tecniche Fase 2 §5)*

### Che conseguenze ha
Nello spettro d'inviluppo del modello il fondo è piatto, quindi la riga a BPFO spicca da sola. In una macchina vera ci sono altre righe che possono confondere o nascondere quella del guasto. Il nostro problema è quindi **più facile** del reale.

### Effetto misurato sul CWRU (26/11/2026)
Il rumore bianco divide l'energia fra le bande sempre allo stesso modo: nei sani simulati le frazioni in 1–2 / 2–3 / 3–4 / 4–5,5 kHz valgono circa 0,22 / 0,22 / 0,22 / 0,33. Nei sani CWRU il fondo è colorato: 0,14 / 0,15 / 0,10 / 0,61. Così, con l'uscita `non classificabile` (D61), **tutti i sani reali risultano lontani da ogni sano simulato** e il sistema non dice mai "sano" su una macchina vera (note tecniche Fase 4 §10). Il fondo colorato (U02) è la correzione fisica.

**Corretto il 26/11/2026 (D63)**: il rumore bianco è stato sostituito da un fondo registrato su cuscinetti 6205 sani di un altro banco (dataset HUST), senza nuove simulazioni. I sani CWRU ora sono riconosciuti come sani (note tecniche Fase 4 §12).

### Cosa si potrebbe fare
Upgrade **U02**: al posto del rumore bianco si somma un pezzo di **registrazione vera** del CWRU sano. Non serve rifare le simulazioni, perché il rumore si aggiunge dopo (D27). Poi si vede di quanto peggiorano le feature e il classificatore.

---

## L4. Niente modulazione a 1×

### Cosa vuol dire, in parole semplici
**Modulazione** vuol dire che **l'intensità dei colpi cambia in modo regolare**. "A 1×" vuol dire che lo fa **con il ritmo dei giri dell'albero**: in un giro i colpi sono un po' più forti, poi più deboli, poi di nuovo forti al giro dopo, e così via.

Immagina di battere su un tavolo sempre allo stesso ritmo, ma mentre qualcuno lo fa oscillare lentamente: quando il tavolo ti viene incontro il colpo è più forte, quando si allontana è più debole. Il ritmo dei colpi è lo stesso (BPFO), ma la loro forza "ondeggia" a un ritmo più lento (1×).

### Cosa abbiamo visto nel CWRU
Nel file 130.mat i picchi dei colpi variano del 20,5 %. Di questo, una parte **regolare a ogni giro** (modulazione a 1× del 21,7 %), il resto casuale (13,7 %, che invece abbiamo messo nel modello, D33). Nello spettro d'inviluppo del CWRU, accanto alla riga a BPFO, si vede una riga a circa 30 Hz (1×). Nel nostro modello no. *(note tecniche Fase 2 §3; report §6.2)*

### Perché non l'abbiamo messa (D39)
1. **Nel nostro modello manca la causa.** La forza dei colpi cambia a ogni giro solo se qualcosa che gira con l'albero cambia il carico sul difetto: albero storto, disallineamento, un carico rotante del banco. Il nostro sbilanciamento (G2.5) fa variare il carico solo dello 0,2 %. Mettere 21,7 % a mano vorrebbe dire copiare un numero per somigliare al CWRU, cioè tarare sul risultato.
2. **La teoria dice che per il nostro difetto non dovrebbe esserci.** Il difetto è sull'anello **esterno**, che sta fermo, nel punto in cui il carico preme sempre allo stesso modo: i colpi dovrebbero essere tutti simili. La modulazione a 1× è invece la "firma" tipica di un difetto sull'anello **interno**, che girando entra ed esce dalla zona caricata. Il 21,7 % del CWRU è probabilmente dovuto al loro banco (montaggio, disallineamento).
3. **Costo**: avrebbe richiesto di rifare tutte le prove senza un motivo difendibile.

### Che conseguenze ha
I nostri colpi sono più regolari di quelli reali, e questo contribuisce a L1 (modello più pulito). Un classificatore allenato senza modulazione potrebbe confondersi su una macchina reale che ce l'ha.

### Cosa si potrebbe fare
Upgrade **U03**: in Fase 5 si generano alcune prove **extra** con la modulazione (per esempio con il 21,7 % misurato) e si vede se il classificatore regge. È una **prova di robustezza**, non una modifica del dataset principale.

---

## L5. Altre semplificazioni del modello fisico

Sono verificate o dichiarate; vanno solo sapute. *(report §4.3, note tecniche Fase 1)*

| Semplificazione | In parole semplici | Quanto conta |
|---|---|---|
| **Albero rigido** | L'albero non si flette | Verificato con un modello agli elementi finiti: errore 4,4 % sul primo modo (D13). Albero flessibile in U01 |
| **Cuscinetto = molla lineare costante** | Il cuscinetto è una molla che non cambia mai | In realtà la rigidezza cambia un po' a seconda di dove sono le sfere: anche un cuscinetto sano produce una piccola vibrazione al ritmo del passaggio delle sfere. Nel nostro sano non c'è |
| **Nessun gioco nel cuscinetto** | Le sfere sono sempre a contatto | Coerente con le formule usate (Hertz, Stribeck, gioco nullo); con gioco il carico si concentra su meno sfere |
| **Valori assiali di comodo** | Molla lungo l'asse senza fonte | Verificata ininfluente (D38) |
| **Rigidezza del montaggio scelta** | 5·10⁸ N/m senza fonte diretta | Scelta di progetto dichiarata, plausibile rispetto ai bulloni (D17) |
| **Supporti = corpi rigidi su molle** | Il supporto non si deforma | Le deformazioni del supporto e del telaio sono trascurate |
| **Motore ideale** | Velocità perfettamente costante | Nella realtà la velocità oscilla un po' e va misurata (U09) |
| **Colpo = semi-sinusoide** | Ogni passaggio è una "gobba" di forza pulita | Un difetto vero dà un'"entrata" e un'"uscita" della sfera, con forma variabile |
| **Un solo difetto, solo anello esterno, a ore 6** | Niente difetti su anello interno, sfere, gabbia | Il classificatore non sa riconoscere altri tipi di difetto |
| **Un solo carico (150 N)** | Il carico non cambia mai | Con un carico diverso cambiano rigidezza e forza dei colpi: non verificato |

---

## L6. A 1500 rpm l'rms non cresce sempre con la severità

### Cosa succede
A 1500 rpm il difetto più grande (s = 1) dà un rms **più basso** di s = 0,83. Sembra un errore, ma non lo è. *(report §6.3; note tecniche Fase 2 §8)*

### Perché
A bassa velocità il colpo del difetto grande dura di più (363 µs), un tempo simile al periodo di vibrazione della struttura (0,3–0,5 ms). Un colpo "lento" eccita poco le frequenze alte (3,3 kHz), che sono quelle che dominano il segnale. Esempio: spingere un'altalena con una spinta lunga e morbida invece che con un colpetto secco. Lo stesso succede nei dati veri: nel CWRU il difetto da 0,014" dà un segnale più debole di quello da 0,007".

### Conseguenze
Per stimare la severità l'rms da solo **non basta**: servono anche le feature che dicono **dove** sta l'energia (frazioni di banda) e quanto pulsa l'inviluppo. È anche il motivo per cui distinguere lieve da grave è la parte difficile.

---

## L7. I limiti del dataset

| Limite | Spiegazione | Conseguenza |
|---|---|---|
| **Solo 4 velocità di allenamento** (1500, 1800, 2000, 3000 rpm) | Il modello impara su poche velocità | Errori più alti agli estremi: 3000 rpm nella validazione, 4000 rpm nel test. Feature meno dipendenti dalla velocità in U05 |
| **I sani sono 4 simulazioni** | Ogni velocità ha una sola simulazione sana con 15 rumori diversi | Poca varietà fra i sani: in un sistema vero ogni cuscinetto sano è un po' diverso |
| **Un solo livello di rumore** | σ = 0,652 m/s² sempre uguale | Non sappiamo quanto regge il modello con più rumore (U06) |
| **Velocità costante in ogni prova** | Nessuna accelerazione o variazione | Le macchine vere cambiano velocità |
| **Classi a soglia 0,5** | "Lieve" e "grave" sono una convenzione (D34) | Vicino a 0,5 la classe è incerta: per questo c'è la fascia `lieve/grave` (D55) |

---

## L8. I limiti dei risultati del ML

1. **Le prestazioni sul simulato non predicono quelle sul reale.** Sul simulato la ridge ha RMSE 0,027 e MLP/RF hanno buone metriche; sul CWRU zero-shot la MLP riconosce tutti i guasti ma sottostima i due difetti grandi, con balanced accuracy 0,667 (L2, valori rifatti il 17/11/2026).
2. **La fascia δ è ricavata dalla validazione.** È calcolata sugli stessi dati su cui si misura, quindi il risultato della validazione è un po' ottimista. I gruppi di test, mai usati per scegliere δ, danno però lo stesso esito. *(note tecniche Fase 4 §3.7)*
3. **CWRU ancora troppo piccolo per generalizzare.** Sono 7 record, con un solo record per condizione di guasto; le finestre all'interno di un record non sono prove indipendenti. Il 17/11/2026 sono stati scaricati altri 21 record CWRU dello stesso difetto (1–3 hp a 12 kHz, 0–3 hp a 48 kHz) da tenere come test cieco (`dati/cwru_esteso/`, decisione aperta A09).
4. **Il confronto sul simulato non elegge un modello universalmente migliore.** MLP ha RMSE medio 0,0317 contro 0,0272 della ridge; RF ha RMSE 0,0670 ma accuracy media 100 % nella validazione. Le metriche dipendono dall'obiettivo e dal dominio.

---

## L9. Il RUL è stato rimosso dagli obiettivi (D59)

> *Superato il 03/12/2026: il RUL è di nuovo un obiettivo (D75), sulle vite reali UNSW. Vedi L13.*

Il RUL era nell'obiettivo iniziale D02, ma è stato rimosso il 10/11/2026. Non si svilupperanno sequenze di degrado né una LSTM per predire il tempo residuo: nelle condizioni del progetto non ci sono dati reali run-to-failure adeguati e verificabili.

`script/storico/costruisci_sequenze.m` resta codice storico non usato. La Fase 4 verifica invece la stima di severità/classificazione e il trasferimento della rete dal simulato al CWRU; il limite emerso è descritto in L2.

*Aggiornamento dell'11/11/2026.* I motivi del blocco, la prova dello script delle sequenze e il confronto di tre strade (legge di crescita + sequenze simulate; dataset reali; indicatore di salute + modello di degrado) sono in `report/note_tecniche/fase4_note_tecniche.md` §5. Spiegazione semplice in `report/spiegazioni_da_zero.md` §R.

---

## L10. CWRU 197.mat non mostra la BPFO

Uno dei tre file CWRU con difetto sull'anello esterno (0,014") non mostra la riga a BPFO nell'inviluppo: i colpi sono quasi coperti dal fondo. Non è un limite del nostro modello, ma del confronto con il reale: dei tre difetti CWRU solo due confermano il metodo. Resta da verificare in Smith & Randall (2015), lo studio di riferimento sul CWRU, se quel file è noto come poco diagnosticabile.

---

## L11. Il carico di 150 N: è il minimo ammesso, non un carico tipico

*Aggiunto il 03/11/2026 su domanda dell'utente ("perché una forza così bassa? abbiamo sbagliato?").*

### Da dove viene
D10 (27/09): il carico è stato scelto per **non stare sotto il minimo**. Con il solo peso dell'albero (circa 2,6 N per cuscinetto) le sfere strisciano invece di rotolare. La regola SKF è *"minimum loads of 0,01 C should be imposed on ball bearings"* (catalogo p. 106): per il 6205, 148 N. Si è preso **esattamente il minimo**, 150 N. La classe "leggera" del catalogo (P ≤ 0,05·C, p. 148) arriva fino a 740 N; sopra c'è la classe normale (fino a 0,1·C = 1480 N).

### È un errore?
**Non è un errore di fisica**: il modello è coerente con quel carico (rigidezza di Hertz, carico sulla sfera e forza del colpo sono tutti calcolati a 150 N, con l'abbassamento statico verificato). Ma ci sono **tre debolezze vere**:
1. **Non abbiamo mai definito un'applicazione**, cioè quale macchina stiamo simulando. Il carico doveva venire da lì (peso del rotore, tiro di una cinghia, giunto…). Invece è stato preso il limite inferiore di una regola.
2. **Una frase dei nostri documenti non ha fonte**: *"tipica di un piccolo motore con giunto come il banco CWRU"* (`cuscinetto_SKF6205.md` §2.4). Il CWRU non pubblica il carico radiale sui suoi cuscinetti, e nel catalogo non ho trovato una frase che dica che i piccoli motori lavorano a 0,01·C. È una supposizione da correggere.
3. **Un solo carico nel dataset** (già in L5/L7): non sappiamo come cambiano feature e diagnosi con un carico diverso.

### Che cosa cambia con un carico più alto (calcolo del 03/11/2026)

| Carico | P/C | Rigidezza di Hertz (∝ F^⅓) | Forza del colpo (Q_max ∝ F) | L10 a 1800 rpm (ISO 281) |
|---|---|---|---|---|
| **150 N (nostro)** | 0,01 | ×1 | ×1 | ~8,9·10⁶ h (~1000 anni) |
| 740 N (limite della classe leggera) | 0,05 | ×1,70 | ×4,9 (+14 dB) | ~74 000 h (~8 anni di funzionamento continuo) |
| 1480 N (limite della classe normale) | 0,10 | ×2,14 | ×9,9 (+20 dB) | ~9 300 h (~1 anno) |

Cosa dicono questi numeri:
- **Per la diagnosi, 150 N è il caso più difficile**: il colpo è proporzionale al carico (D31), quindi con il carico minimo i colpi sono i più deboli rispetto al rumore. Con un carico più alto il guasto si vedrebbe meglio. Le nostre prestazioni sono quindi, da questo punto di vista, prudenti.
- **Il confronto con il CWRU è coerente con un carico leggero**: con 150 N l'rms del modello è a −16 % dal CWRU. Con 740 N i colpi sarebbero circa 5 volte più forti e l'rms andrebbe ben oltre il valore reale. Non è una prova (sull'rms pesano anche supporti, smorzamento e percorso), ma va nella direzione giusta.
- **I "1000 anni" dipendono dall'aver scelto il carico minimo.** Con un carico da progetto normale (0,05–0,1·C) la durata di base è di **anni**, come nelle macchine vere. Anche così è troppo lunga per una prova di laboratorio: per questo **tutti** i dataset di vita sono accelerati (vedi la correzione nel `report/storico/proposta_sim_to_real.md` §1).
- Il catalogo ricorda anche che la durata reale dipende **"not only on load and bearing size, but also on … lubrication, degree of contamination, proper mounting"** (p. 89): nelle macchine con carico leggero il cuscinetto si guasta di solito per lubrificazione, contaminazione o montaggio, non per fatica pura.

### Cosa si potrebbe fare
- **(a) Tenere 150 N** e correggere la motivazione: "carico minimo ammesso dal costruttore, caso più sfavorevole per la diagnosi", togliendo la frase senza fonte sul CWRU.
- **(b) Aggiungere il carico come variabile**: un gruppo di verifica `test_carico` (per esempio a 0,05·C e 0,1·C), come `test_velocita`, ricalcolando rigidezza e Q_max con le formule già presenti. Verifica se la diagnosi regge a carichi diversi; serve anche alla proposta sim-to-real, perché il carico del CWRU non è noto.
- **(c) Cambiare il carico principale** e rigenerare tutto: costoso, e senza un'applicazione definita non avrebbe una fonte migliore di 150 N.

Decisione A08 chiusa con **D57** (03/11/2026): opzioni (a) + (b). Gruppi `test_carico_740N` e `test_carico_1480N`, con tutti i 13 livelli alle 4 velocità di allenamento.

### Risultato della verifica (03/11/2026, note tecniche Fase 4 §4)
- **Il guasto si riconosce ancora**: nessun sano sbagliato.
- **La severità no**: viene sovrastimata quasi in proporzione al carico (s = 1 stimato 2,7 a 740 N e 4,3 a 1480 N). Il motivo è semplice: **colpi più forti si hanno sia con un difetto più largo sia con un carico più alto**, e dalla sola vibrazione le due cose non si distinguono. Il modello ha visto un solo carico, quindi dà tutta la colpa al difetto.
- Togliere le feature di ampiezza non basta, perché il carico cambia anche la rigidezza e quindi le frequenze proprie.
- **Rimedio misurato**: un'uscita "non so", basata su quanto un segnale è lontano da quelli di allenamento, riconosce l'80 % delle prove a carico diverso e non dà più risposte sbagliate "sicure".
- **Come dirlo all'esame**: "il modello stima la severità solo al carico su cui è allenato; in un'applicazione il carico va conosciuto o incluso nell'addestramento, e il sistema dichiara quando un segnale è fuori dalla sua esperienza".

---

## L12. Sul cuscinetto vero la severità non si stima (oltre il difetto più piccolo)

*Misurato il 17/11/2026 sui record CWRU a 0 hp (note tecniche Fase 4 §8–§9, D59, D60).*

### Cosa abbiamo misurato
La rete MLP allenata solo sul modello, applicata ai record CWRU a 0 hp (un sano e tre difetti, ognuno registrato due volte: a 12 e a 48 kHz):
- **riconosce il guasto** quando la BPFO c'è: i difetti da 0,18 mm e 0,53 mm sono sempre guasti, il sano è sano;
- **stima bene solo il difetto piccolo**: 0,18 mm (s = 0,33) stimato 0,42 e 0,55;
- **sottostima il difetto grande**: 0,53 mm (s = 1) stimato 0,44 e 0,66, cioè "lieve";
- sul difetto da 0,36 mm dà risposte che non dipendono dal difetto (0,07 e 0,69).

### Perché: tre cause diverse
1. **Nel modello più difetto vuol dire più vibrazione; sul banco vero no.** Nel modello la forza del colpo è proporzionale alla larghezza del difetto (D31): passando da 0,18 a 0,53 mm l'rms cresce da 5,5 a 20 m/s². Nel CWRU il difetto da 0,53 mm vibra **meno** di quello da 0,18 mm (rms 5,7 contro 6,5 a 12 kHz). La rete ha imparato un legame che sul banco reale non c'è. È una semplificazione del **modello del colpo**: nella realtà la forza dipende da come la sfera entra ed esce dal difetto (profondità, bordi, forma), non solo dalla larghezza.
2. **Lo stesso difetto, misurato due volte, dà segnali diversi.** Il difetto da 0,18 mm ha rms 6,5 in una registrazione e 12,2 nell'altra; quello da 0,53 mm ha il 36 % dell'energia fra 2 e 3 kHz in una e il 68 % nell'altra. Due registrazioni dello stesso difetto differiscono fra loro quanto due difetti diversi. Con dati così, **nessun modello** potrebbe stimare la severità con precisione: è un limite dei dati reali di riferimento, non solo del nostro modello. Il sito CWRU non dice se le due serie vengono da prove separate o da catene di misura diverse.
3. **Il difetto da 0,36 mm non si vede.** In nessuna delle due registrazioni ci sono i colpi alla BPFO (già visto per il 197 in L10; il 201 a 48 kHz conferma). Per quei record la rete risponde "guasto" solo perché lo spettro è diverso da tutto ciò che ha visto in allenamento, non perché riconosce il difetto. La rete **non ha un'uscita "non so"**: su dati che non somigliano all'allenamento risponde comunque.

### Cosa abbiamo provato: togliere l'ampiezza (D60)
Se il problema è "più vibrazione = difetto più largo", si può allenare la rete senza le feature di ampiezza, costringendola a usare la forma del segnale. **Non funziona**: sul simulato l'errore triplica, sul CWRU la severità non migliora e il sano viene classificato lieve. La forma dello spettro, sul banco reale, cambia da una registrazione all'altra (causa 2), quindi si trasferisce **peggio** dell'ampiezza alla BPFO, che invece è coerente fra le due registrazioni (2,7 e 4,0 m/s² per 0,18 mm; 3,1 e 3,2 per 0,53 mm).

### Che conseguenze ha
- Il sistema allenato sul modello serve, su una macchina vera, per **rilevare** il guasto, non per **misurarne la grandezza**.
- Il risultato sano/guasto del CWRU va dichiarato con onestà: 5 record riconosciuti per il motivo giusto (la BPFO), 2 (il difetto da 0,36 mm) "giusti" per un motivo sbagliato.

### Cosa si potrebbe fare
- **Uscita `non classificabile`** basata sulla distanza dai dati di allenamento (Mahalanobis, D61): **fatta il 26/11/2026**. Sul CWRU tace giustamente sul difetto da 0,36 mm (197, 201) e risponde sui difetti con la BPFO visibile, ma rende non classificabili anche tutti i sani reali, per il rumore bianco del modello (L3). Non corregge la severità.
- **Rivedere il modello del colpo** (D31), con una legge fra geometria del difetto e forza che abbia una fonte: upgrade **U15**, rimandato. Non si può tarare sul CWRU (tre difetti, non in ordine, e variabili fra registrazioni).
- Verificare su un secondo dataset reale con la dimensione del difetto misurata (L2, U14).

### Come dirlo all'esame
> "La rete allenata sul modello riconosce il guasto sul cuscinetto reale quando il difetto produce colpi alla BPFO, ma non ne stima la grandezza oltre il difetto più piccolo. Le cause sono tre: nel modello la forza del colpo cresce con la larghezza del difetto, mentre sul banco reale no; due registrazioni dello stesso difetto reale differiscono tanto quanto difetti diversi; il difetto intermedio del CWRU non produce colpi visibili. Abbiamo verificato che togliere le feature di ampiezza peggiora il risultato, perché sul reale la forma dello spettro è ancora meno stabile dell'ampiezza alla BPFO."

---

## L13. I limiti del modello v3 (risimulazione, 03/12/2026)

Il modello del difetto v3 (D81) calcola la forza persa dalla sfera che entra nel vuoto, invece di imporre un colpo. Risolve i limiti L1, L5, L8 e L12 per quanto riguarda la forma del segnale e la scala (fino a 9 mm, tante macchine diverse). Ne restano altri, dichiarati:

- **Sfera senza massa propria**: la forza persa segue subito la geometria; manca l'urto della sfera sul bordo di uscita, quindi l'evento di uscita è più netto del vero.
- **Spigoli del difetto vivi** (profilo circolare troncato): nel reale gli spigoli si arrotondano con l'uso.
- **Ampiezza**: nelle condizioni del banco UNSW il modello vibra 7–25 volte più forte, con kurtosis 11–22 contro 4–10 (note tecniche Fase 6 §3.3). Per questo la rete non usa ampiezze assolute (D86) e il segnale simulato si attenua a caso di 1–10 volte prima del fondo (D90). Non è una taratura: è una copertura dell'incertezza.
- **Stima fisica della lunghezza** (D84): sui dati veri segue la crescita ma la sottostima (0,8–2,1 mm sopra 2 mm) e non funziona sotto ~1,5 mm.
- **RUL**: con 3 sole vite reali, che crescono a velocità diverse di circa 2 volte, anche con le dimensioni misurate la stima centrale del RUL sta entro il 20 % solo in 2 casi su 9 (errore relativo mediano 43 %); l'intervallo previsto al 90 % contiene il valore vero in 6 casi su 9. Il RUL dà un'idea di quanto manca, non il valore esatto (criterio D91). Il limite è nei dati, non nella rete.

### L13bis. Risultati finali del 06/12/2026 (note tecniche Fase 6 §8)

**Cosa funziona**
- Rilevamento del difetto sul simulato mai visto: 96,8 %.
- CWRU a 0 hp: sani 4/4, difetti con BPFO 4/4.
- **Test cieco CWRU a 1–3 hp, carichi mai visti: 15/15** (difetti 12/12, sani 3/3).

**Limiti trovati, in ordine di importanza**

1. **Il RUL dalla vibrazione non si raggiunge con i dati disponibili** (0/9 con la lunghezza della rete, 1/9 con la stima fisica, 0/9 con un indicatore di salute scelto dai dati, D95).
   - Il metodo di previsione funziona: 6/9 con le dimensioni misurate.
   - Il problema è la misura del difetto dalla vibrazione. Sui 3 cuscinetti UNSW le stime **scendono** nella prima metà della crescita vera e superano il livello iniziale solo oltre ~4 mm (andamento "a U", figura `v3_unsw_indicatore_U.png`). La crescita diventa visibile solo nell'ultima parte della vita.
   - Il motivo fisico: sotto ~1–1,5 mm il calo di spostamento dura troppo poco per la banda di misura, e la stima resta ferma al suo valore minimo (~3 mm su UNSW).
2. **La lunghezza in mm è imprecisa.**
   - Sul simulato l'errore è ~30 % sopra 1 mm; le stime si schiacciano verso il centro (piccoli sovrastimati, grandi sottostimati).
   - Su UNSW l'errore medio sopra 2 mm è 2,7 mm.
   - Sui difetti CWRU (0,18–0,53 mm) la stima è 0,6–3 mm.
3. **La stima fisica della lunghezza dipende dal montaggio** (note tecniche Fase 6 §8.7).
   - Funziona se il carico passa dal supporto (montaggio tipo UNSW, cfg 1).
   - Se il carico è sull'albero e il supporto è fisso (tipo CWRU, cfg 0) il supporto non si abbassa quando la sfera si scarica, per equilibrio: la lunghezza non si può misurare così. Non è un errore del modello, è fisica, e vale anche per le macchine vere.
4. **Correzioni fatte dopo aver visto i dati reali** (D92–D95), dichiarate, un tentativo ciascuna:
   - fondo misto HUST/bianco (D92), perché il fondo HUST è "a colpi" e i sani reali no;
   - inizio della crescita relativo (D93);
   - attenuazione solo sopra la banda del calo (D94), perché il calo del modello era già realistico (0,9–2 volte UNSW) mentre l'eccesso di vibrazione sta nelle alte frequenze;
   - indicatore di salute (D95).

   Il test cieco è stato fatto dopo tutte le correzioni ed è rimasto pulito.
5. **Il difetto da 0,014" del CWRU** non si riconosce, né a 0 hp né a 1–3 hp (8 record). È coerente con la letteratura (Smith & Randall 2015).

### L13ter. Aggiornamento v3.1 del 09/12/2026 (senza RUL, D96–D98)

*Parzialmente superato da L13quater (17/12/2026): i numeri UNSW qui sotto sono della v3.1.*

Dopo l'audit del 09/12/2026 il **RUL è stato rimosso dagli obiettivi** (D96, non obbligatorio), sono stati corretti i bug di codice (D97: `Montaggio B` in `cfg = 1`, `ses_bpfo_db`, unità `cwru_cieco`, `cv_intervallo`) e sono stati separati rilevatore e regressore di lunghezza (`cfg = 1`, `1–8,2 mm`, fondo bianco, bersaglio lineare `L_mm`, D98).

**Cosa funziona adesso**
- **Rilevamento `sano`/`difetto`:** `96,9 %` sul simulato; CWRU `0 hp` `4/4` sani e `4/4` guasti; CWRU `1–3 hp` `15/15` sui record che contano (`12/12` difetti + `3/3` sani non ciechi) + `1/6` su `0,014"`; UNSW `326/326`.
- **Lunghezza in mm e classi di severità su UNSW (`L ≥ 2 mm`):** `MAE = 1,23 mm` (**Test 1 `0,98 mm`, Test 2 `0,71 mm`, Test 3 `2,00 mm`**), correlazione `ρ = 0,90`, batte la formula fisica pura (`1,57 mm`); classi `in crescita` `8/8` (`100 %`) e `avanzato` `14/17` (`82 %`); **allarme `3,5 mm`: `14/17`**.

**Limiti onesti che restano**
1. **Sotto `~2 mm` la lunghezza in mm non è stimabile** su macchine sconosciute (né su CWRU `0,18–0,53 mm`, né nella fase iniziale UNSW `< 1,5 mm`, dove `L_spost_mm` resta al valore minimo di banda `~2,7–3,5 mm` e genera i `5/19` falsi allarmi `3,5 mm`). Sotto `2 mm` il sistema rileva comunque subito la presenza del difetto.
2. **La stima in mm richiede un montaggio in cui il supporto può muoversi sotto carico (`cfg = 1`, tipo UNSW)**: su carcassa fissa (`cfg = 0`, tipo CWRU) il calo di spostamento non esiste per equilibrio.
3. **Trasparenza sui test reali**: i sani CWRU `98–100` non erano ciechi (già nella verifica `0 hp`) e le correzioni D96–D98 seguono l'analisi dei bug su v3, quindi la verifica UNSW è una verifica post-correzione e non un test cieco intatto.
4. **CWRU `0,014"` (`197–204`)**: resta quasi del tutto invisibile (`1/6` a 1–3 hp), coerentemente con Smith & Randall (2015).

**Come dirlo all'esame:** *"Il modello fisico Simscape basta per allenare un sistema di ML completamente zero-shot che (1) riconosce in modo affidabile la presenza del guasto su cuscinetti reali mai visti (CWRU e UNSW) e (2) segue la crescita dello sfaldamento in millimetri e l'allarme a 3,5 mm sopra i 2 mm su prove reali UNSW (MAE 1,23 mm, correlazione 0,90), migliorando la sola misura fisica. Sotto 2 mm e su montaggi a carcassa fissa la lunghezza non è separabile nel tempo a 12 kHz, quindi lì il sistema resta un rilevatore di guasto."*

### L13quater. Aggiornamento v3.2 del 17/12/2026 (D99–D100): cosa resta davvero

L'analisi del 17/12 (note tecniche Fase 6 §8.11–§8.12) ha corretto alcune affermazioni di L13ter.

**Cosa funziona**
- **Rilevamento `sano`/`difetto`:** invariato (sopra).
- **Soglia di allarme a 3,5 mm (D100):** uscita giusta in **31/36** misure UNSW (17/19 sotto soglia, 14/17 in allarme) e nel 94 % del test simulato.

**Limiti onesti che restano**
1. **Sotto ~1,5 mm la dimensione non si misura sul reale.** Anche allenando il regressore sui difetti piccoli (D99) le 11 misure UNSW `< 1,5 mm` sono stimate 1,9–7,3 mm. Spiegazione semplice: a 345 rpm un difetto di 0,66 mm fa scendere la sfera di al più 11 µm per 2 ms, meno di quanto durano le vibrazioni lasciate dal colpo (2–4 ms); nei dati UNSW la firma alla BPFO di questi difetti è circa 10 volte più debole che nel simulato. Per questo le classi `iniziale` e `in crescita` sono unite in `sotto soglia` (D100).
2. **La lunghezza in mm sul reale è solo indicativa.** Sopra 3,5 mm le stime UNSW restano fra 2,1 e 4,8 mm anche per difetti fino a 8,6 mm (errore medio 1,71 mm, sempre per difetto; sul simulato 0,69 mm). Causa probabile: il modello vibra 7–25 volte più del banco reale, con colpi più secchi (spigoli vivi del difetto, sfera senza massa, formula linearizzata del carico che supera `Q_max` fino a 2,5 volte).
3. **"Batte la stima fisica" vale poco:** sopra 2 mm la rete (1,40 mm) fa meglio della stima fisica (1,57 mm) e di una stima costante a 3,85 mm (1,61 mm) di poco; il suo punto forte è l'ordine dei difetti (ρ = 0,84), non la scala.
4. **Scelte fatte dopo aver visto UNSW:** fondo solo bianco per la lunghezza (D98, vale 0,2–0,3 mm; D94 lo aveva scartato), dominio `0–8,2 mm` (D99, un solo tentativo, peggiora l'errore sopra 2 mm da 1,23 a 1,40 mm ma riduce i falsi allarmi da 5 a 2). Vanno dichiarate.
5. **Specificità su sani reali mai visti non testata** (i sani CWRU 98–100 erano già noti, UNSW non ha sani). Il sano 97 è al limite (`p = 0,45`).

**Come dirlo all'esame:** *"Il modello fisico basta per allenare, solo su dati simulati, un sistema che riconosce la presenza del guasto su cuscinetti reali mai visti (CWRU e UNSW) e che sul banco UNSW dice correttamente se il difetto ha superato la soglia di allarme di 3,5 mm in 31 casi su 36. La lunghezza in millimetri sul reale è solo indicativa: sotto circa 1,5 mm il segnale è troppo piccolo per misurarla, e sopra la soglia il modello, più impulsivo del reale, porta a sottostimarla. Migliorare il modello del colpo è il passo successivo."*

## L14. Lunghezza e allarme con la v4

La v4 stima la lunghezza del difetto sull’anello esterno di un **6205 a supporto flottante**, a bassa velocità e con carico e giri noti. L’allarme scatta per una stima **> 3,5 mm** (D100). Per rilevare sano/difetto si usa ancora [`ML/v3/`](../ML/v3/LEGGIMI.md), versione v3.2. Vedi [ambito e criteri v4](../v4/CRITERI.md).

### Che cosa ha mostrato la prova

- **A 6 Hz, su dati già visti**, il MAE è 0,240 mm su 24 misure da 2 mm in su, con massimo 0,745 mm. Entrambi superano gli obiettivi di precisione, 0,2 e 0,5 mm. Sulle 11 misure sotto 2 mm il MAE è 0,294 mm. Su tutte le 35 misure ci sono 17/17 allarmi corretti e 1/18 falsi allarmi. Vedi il [riepilogo](../v4/risultati/riassunto.json) e la [tabella delle misure](../v4/risultati/verifica_unsw.csv).
- **A 12, 15 e 20 Hz l’esame non è passato.** Il MAE è 0,259 mm contro il limite prestabilito di 0,25 mm, con 33/33 allarmi corretti e 2/18 falsi allarmi. Il valore vero di uno dei due falsi allarmi è 3,5 mm esatti, quindi rientra tra i casi sotto soglia. Le 51 righe con voto sono 17 momenti × 3 velocità sui **medesimi tre cuscinetti**, con errori potenzialmente correlati. La prova verifica il cambio di velocità sullo stesso banco. Per verificare il trasferimento servono altri cuscinetti e altri banchi. Vedi il [CSV](../v4/risultati/esame_finale.csv) e il [voto](../v4/risultati/esame_finale.json).
- **Il margine copre meno del 90% previsto.** Contiene il riferimento in 20/24 misure a 6 Hz e in 42/51 registrazioni d’esame. Sono frequenze osservate su questi campioni. Vedi i [risultati a 6 Hz](../v4/risultati/riassunto.json) e [all’esame](../v4/risultati/esame_finale.json).

### Dove si concentra l’errore

- **Difetti da circa 2 a 3 mm.** Nei tre momenti con riferimenti da 2,4 a 3 mm sui cuscinetti 2 e 3, le nove stime a 12, 15 e 20 Hz sottostimano la misura ottica di 0,40–0,71 mm. Lo scarto compare anche a 6 Hz. Il foro di partenza e le ammaccature potrebbero entrare nella misura ottica e togliere poco appoggio alla sfera. È un’ipotesi da verificare. Vedi le [stime d’esame](../v4/risultati/esame_finale.csv), le [stime a 6 Hz](../v4/risultati/verifica_unsw.csv) e la [scheda U19](upgrade_futuri/U19_difetti_piccoli.md).
- **Bordo consumato.** Nel calcolo il bordo incerto allunga il tratto di perdita di appoggio. Nella stessa verifica simulata il MAE passa da 0,247 a 0,063 mm quando il bordo è noto. Il confronto quantifica l’effetto dell’ipotesi adottata nel simulatore. Per capire quanto vale sul banco occorre misurare il profilo dei bordi nelle stesse prove in cui si misura il calo. Vedi l’[analisi di sensibilità](../v4/risultati/limite.csv) e la [scheda U18](upgrade_futuri/U18_bordo_consumato.md).
- **Riferimento ottico.** Le lunghezze vengono da letture digitalizzate. Sul cuscinetto 3 la serie B coincide con 13/13 fermi contro 4/11 per la serie usata prima. L’abbinamento corregge il riferimento temporale. Rimane l’incertezza su quali tratti contare nella zona danneggiata. Due tesi sulle stesse buche differiscono in media di 0,13 mm su 25 confronti, con un massimo di 0,80 mm su un’altra prova. Queste letture riguardano le stesse buche e possono avere la stessa origine. Vedi il [confronto con i fermi](../v4/riferimento/prova_fermi.csv), le [due tesi a confronto](../v4/riferimento/due_tesi.csv) e le [scelte V1, V2 e V15](../v4/SCELTE.md).

Per un altro esame servono dati nuovi. La replica dopo V23 ha confermato le stesse stime alla precisione del CSV, quattro cifre significative. L’esito resta quello dell’esame originale. Vedi il [protocollo](../v4/CRITERI.md) e il [riepilogo della replica](../v4/risultati/replica_esame.json).

## Riepilogo: limite → upgrade

| Limite | Upgrade che lo affronterebbe | Stato |
|---|---|---|
| L1 modello più pulito | D81, D90, D92, D94 (v3) | in parte compensato (feature senza ampiezze assolute D86 + attenuazione `g`) |
| L2 e L13quater, trasferimento del rilevatore | v3.2 in `ML/v3/` | Rilevamento verificato su difetti CWRU e UNSW. Rimane aperta la verifica su sani reali mai visti |
| L3 rumore bianco | D63, D72, **D92** (fondo misto HUST/bianco) | affrontato in v3 |
| L4 niente modulazione a 1× | U03 | rimandato |
| L5 albero rigido / velocità esatta | U01, U09 | rimandati |
| L9 RUL | **D96** | **rimosso definitivamente dagli obiettivi** (non obbligatorio; archiviato) |
| L11 un solo carico (v2) | **D80, D85** (`150–10.500 N` in v3) | superato in v3 |
| L12/L13ter, stima storica su CWRU a supporto fisso | Limite fisico della v3.2 | La v4 si applica al supporto flottante a bassa velocità |
| L14, stima e allarme sul supporto flottante | v4, regola D100 | Esame di precisione mancato (0,259 mm contro 0,25). Allarme su 33/33 oltre soglia, 2/18 falsi allarmi |
| L14, appoggio della sfera sul bordo consumato | [U18](upgrade_futuri/U18_bordo_consumato.md) | Effetto mostrato nel simulato. Misure sui bordi del banco da acquisire |
| L14, difetti da 2 a 3 mm sottostimati e margine poco coprente | [U19](upgrade_futuri/U19_difetti_piccoli.md) | Verificare la geometria dei difetti piccoli e rivalutare errore e copertura su dati nuovi |
