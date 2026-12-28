# Note tecniche · Fase 7 · Stima v4

*28/12/2026 · Lunghezza dello sfaldamento sull'anello esterno e allarme per stima > 3,5 mm.*

Decisioni D107–D110 nel [registro](../registro_decisioni.md). La v4 sostituisce la parte 2 di D98 e D99. Il rilevatore sano/difetto resta in `ML/v3/` v3.2. La regola di allarme di D100 usa una soglia stretta. A 3,5 mm esatti il caso è sotto soglia.

## 1. Metodo e controlli

1. **Segnale.** Dal tachimetro si ricava la fase di rotazione. Si allineano alla BPFO i passaggi delle sfere e si calcola il calo medio di spostamento del supporto. La media riduce il contributo del motore che segue un'altra frequenza. Dal calo si ricavano larghezza (mm) al 20 % della profondità e profondità (µm).
2. **Simulazione.** La forza persa dalla sfera dipende dalla porzione di contatto occupata dal difetto. Si variano lunghezza, larghezza trasversale, geometria e bordo. Il calcolo rapido usa l'equilibrio delle forze. Nei nove casi a circa 6 Hz, i massimi scarti ricavati dal CSV rispetto a Simscape sono 0,01 mm per la larghezza e circa 0,3 % per la profondità. Nei sei casi alle velocità dell'esame, sono 0,06 mm e circa 3,1 %. [Confronto a 6 Hz](../../v4/risultati/confronto_simscape.csv) · [Confronto a 12–20 Hz](../../v4/risultati/confronto_velocita.csv).
3. **Regressione.** Si combinano le stime di tre modelli, addestrati su esempi simulati a partire da carico e giri del banco. Il fondo si ricava dalla prima registrazione togliendone la firma del difetto. Il margine si tara su simulazioni separate. Le lunghezze al microscopio servono per valutare la regressione. Alcune scelte del metodo a 6 Hz, tra cui il livello di lettura della larghezza, il limite per i cali bassi e la selezione della variante, hanno usato gli esiti di quelle misure. [Scelte V7–V13 e V16](../../v4/SCELTE.md).

La prova interna comprende 731 difetti simulati da 2 mm in su, con MAE **0,255 mm** e massimo **0,656 mm**. Il criterio interno del MAE ≤ 0,20 mm è mancato. [Riepilogo](../../v4/risultati/riassunto.json) · [Criteri fissati](../../v4/CRITERI.md).

## 2. Riferimento ottico

Per il **cuscinetto 3**, la serie corretta è la B (D108). I nomi delle registrazioni permettono di risalire al contatore di giri del banco. L'abbinamento delle misure ottiche al fermo usa la registrazione immediatamente precedente allo smontaggio. Il contatore reale è distinto dal giro programmato riportato nel grafico.

| Serie per il cuscinetto 3 | Coincidenze con i fermi | Distanza mediana dal fermo programmato |
|---|---:|---:|
| Serie A, riferimento storico | 4/11 | 8.482 giri |
| Serie B, riferimento v4 | 13/13 | 203 giri |

Per la serie B la distanza massima è **488 giri**. Le due tesi UNSW di Zhang e Zhuang riportano 10 misure in comune per il cuscinetto 3, con differenza media di **0,0235 mm**. La corrispondenza ai fermi e alle misure di Zhuang sostiene l'identificazione della serie. La coincidenza tra tesi può riflettere l'uso delle stesse misure. Il cuscinetto 2 manca nel confronto tra tesi. [Abbinamento ai fermi](../../v4/riferimento/prova_fermi.csv) · [Confronto delle tesi](../../v4/riferimento/due_tesi.csv) · [Riferimento corretto](../../v4/riferimento/dimensioni_corrette.csv).

## 3. Risultati a 6 Hz

Per confrontare le versioni si usano i 35 punti di `verifica_unsw.csv` e la colonna `L_rete` del CSV v3.2, abbinata per cuscinetto e contatore reale più vicino. La stessa lunghezza di riferimento si usa per entrambe. Il MAE si calcola sui 24 punti da 2 mm in su. L'allarme usa tutti i 35 punti (17 sopra soglia e 18 sotto o alla soglia).

| Versione e riferimento | MAE da 2 mm in su | Allarmi corretti | Falsi allarmi |
|---|---:|---:|---:|
| v3.2, storico D77 (23 misure per il MAE) | 1,399 mm | 14/17 | 2/19 |
| v3.2, riferimento corretto (24 misure per il MAE) | 1,16 mm | 16/17 | 1/18 |
| v4, riferimento corretto (24 misure per il MAE) | 0,24 mm | 17/17 | 1/18 |

Fonti del ricalcolo. [v3.2 con riferimento D77](../../ML/v3/risultati/principale_test/unsw_confronto_misure.csv) · [Stime v3.2 per registrazione](../../ML/v3/risultati/principale_test/unsw_per_registrazione.csv) · [Stime e riferimento v4](../../v4/risultati/verifica_unsw.csv).

Il valore v4 ricavato dal CSV è **0,23996 mm** di MAE, con massimo **0,745 mm**. Si contano **21/24** punti entro 0,5 mm. Sotto 2 mm, su 11 misure, il MAE è 0,294 mm. A 6 Hz l'unico falso allarme riguarda un difetto misurato a **3,4 mm** e stimato a **3,531 mm**.

## 4. Esame e replica

I criteri scritti prima dell'apertura richiedevano **9 registrazioni di fondo** e **51 stime valutabili** su 17 momenti replicati a 12, 15 e 20 Hz. Si considerano i punti con riferimento ≥ 2 mm ed entro 5.500 giri dal fermo. Il CSV dell'esame contiene anche 9 registrazioni escluse. Le registrazioni valutabili appartengono agli stessi tre cuscinetti della verifica a 6 Hz. [Protocollo](../../v4/CRITERI.md) · [CSV dell'esame](../../v4/risultati/esame_finale.csv).

Il tentativo delle 05:21 si è fermato prima di generare una stima. Il lettore del tachimetro perdeva alcuni impulsi alle velocità più alte. Per correggerlo (V22) è stato letto il solo canale tachimetrico dei file aperti per l'esame. Dopo la correzione, l'apertura delle 05:46 ha completato le 51 stime. Dal CSV il MAE è **0,259207 mm**, riportato come **0,259 mm**, e il massimo è **0,7129 mm**. Il limite di 0,25 mm è superato. I due falsi allarmi sono entrambi a 12 Hz, su lunghezze vere di 3,4 e 3,5 mm. Per cuscinetto, il MAE è **0,174**, **0,390** e **0,227 mm**. [Esito ufficiale](../../v4/risultati/esame_finale.json).

| Esecuzione | Impronta registrata | Esito |
|---|---|---|
| Esame | `28373cfcd0080254` | 0,259 mm, **non passato** |
| Replica dopo V23 | `3c0d0eb590b07129` | 69 registrazioni rielaborate, 51 stime valutabili confermate, stesso verdetto |

V23 corregge la chiamata a Windows che abbassa la priorità del processo. La modifica è estranea al calcolo numerico. La replica riporta tabelle uguali e differenza massima di **0,0 mm alla precisione del confronto nei CSV a quattro cifre significative**. L'esito ufficiale resta quello dell'esame. Le registrazioni dell'esame sono ora già viste. [V23](../../v4/SCELTE.md#correzioni-dopo-la-revisione-del-codice) · [Risultato della replica](../../v4/risultati/replica_esame.json).

## 5. Incertezza del bordo

Nella prova simulata di sensibilità si fissa un gruppo di parametri alla volta e si ripete la stima sui difetti da 2 mm in su. Il MAE passa da **0,247 mm** con tutti i gruppi incerti a **0,242 mm** con la macchina nota, **0,235 mm** con la forma nota e **0,063 mm** con il bordo noto. [Tabella della sensibilità](../../v4/risultati/limite.csv).

Il modello rappresenta il bordo consumato come variazione della lunghezza efficace, con intervallo da **−0,06 a +0,43 mm per lato** tratto dalle letture di nove foto e dall'ipotesi di forma descritta nella v4. Se la stessa variazione per lato è uniforme in quell'intervallo, la stima al centro produce un errore assoluto medio di un quarto dell'ampiezza. Convertendo alla lunghezza complessiva si ottiene `2 × 0,49 / 4 = 0,245 mm`. È un controllo d'ordine di grandezza legato a quella parametrizzazione. [Foto e letture del bordo](../../v4/risultati/bordo_dalle_foto.csv) · [Ipotesi e conto](../../v4/SCELTE.md#da-dove-viene-lerrore-che-resta).

Il campione di confronto tra le due tesi comprende 25 coppie, con differenza assoluta media **0,13 mm** e massimo **0,80 mm** su una prova diversa dalle tre qui valutate. Questa differenza descrive il confronto tra riferimenti e non quantifica da sola l'incertezza di ogni misura ottica. [Confronto delle tesi](../../v4/riferimento/due_tesi.csv).

## 6. Verifiche della documentazione

- [x] Ricalcolati gli errori e gli allarmi a 6 Hz sugli stessi punti per entrambe le versioni. Conservato a parte il risultato storico della v3.2.
- [x] Controllati il campione dell’esame, la soglia e il verdetto. Verificata la corrispondenza dell’impronta corrente alla replica salvata.
- [x] Verificati i collegamenti locali e confrontate le tre figure del report con i PNG originali, identici byte per byte.
- [x] Estesi i controlli ai riepiloghi v4 del README e del report e al verdetto d’esame nei JSON. Aggiunta la copia dei JSON dall’indice. Superati i test mirati del passo 3.
- [x] Passo 4 verificato: sette controlli v4 superati, verifica v3.2 coerente, 67 test degli strumenti superati fuori dal sandbox, impronta replica `True`, pre-commit su 99 percorsi in un indice temporaneo e aggiornamento del grafo riusciti. Il sandbox Windows aveva bloccato l’avvio della shell Git in due test della suite.
