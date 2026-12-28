# Come correggere la v3.2 senza spostare gli errori

**Valutazione separata del 17 dicembre 2026** · [Protocollo iniziale](../../ML/v3/verifica/PROTOCOLLO.md) · [Analisi di partenza](analisi_v3_2_17-12-2026.md)

## 1. Risultato utile per decidere

La separazione delle sorgenti di rumore e il calcolo statico del precarico sono verificabili e riproducibili. Servono per misurare correttamente il problema. Cambiare classificatore o fondo del regressore cambia anche il tipo di errori. Nessuna delle due sostituzioni iniziali soddisfa la richiesta di Lorenzo di risolverli senza trasferirli sui guasti.

| Intervento | Che cosa migliora | Che cosa peggiora | Valutazione |
|---|---|---|---|
| Separazione per sorgente | Misura il comportamento su un fondo assente dal fit | Mostra il limite nascosto dal test con fondi condivisi | Da mantenere come verifica aggiuntiva |
| Logistica al posto del boosting | 32 falsi positivi in meno sui 71 sani HUST simulati | 24 guasti in più persi, di cui 10 sopra 3,5 mm | Scambio sfavorevole per l’obiettivo espresso |
| Regressore su fondo misto con rilevatore boosting | 33 → 7 falsi allarmi su 190 casi senza allarme | 15 → 17 allarmi mancati su 76 | Utile per studiare il fondo, insufficiente per sostituire la v3.2 |
| Precarico calcolato dai parametri del MAT | 112 prove recuperate senza risimulare | MAE quasi invariato e tre falsi allarmi in più a parità di test bianco | Correzione del filtro da distinguere dalla scelta del regressore |
| Criterio e mediana | Riferimenti coerenti con D87 e v3.2 nella copia | Nessuna variazione delle predizioni | Verificati |

Le proposte sono **separate dalla v3.2**. Le varianti non sono state valutate su CWRU, UNSW o NOVIC+. Il pacchetto di revisione replica anche i risultati già noti della sola v3.2. Non è stato pubblicato.

## 2. Come abbiamo separato le sorgenti

MATLAB ha letto l’identificativo, i parametri e i semi salvati nei 7.000 MAT del principale e nei 1.050 del test, controllandoli contro piani e CSV. Sono stati ricostruiti N500, N502 e N504 con lo stesso ordine del generatore del progetto. Ogni prova conserva il proprio fondo originale.

Nel principale sono presenti 3.522 righe HUST e 3.478 con rumore bianco. Per ogni registrazione HUST è stato addestrato un modello che la esclude interamente. Sulle righe bianche del test si usa il principale completo, dato che il bianco è generato con semi distinti. I risultati aggregano predizioni ottenute con più fit. Sono una misura di robustezza. Le tre registrazioni provengono dallo stesso insieme già studiato e il test simulato era già stato consultato. Non è una convalida cieca esterna.

### Scelta esplorativa sul solo principale

Accuratezza bilanciata aggregata sulle tre sorgenti escluse a turno, con le impostazioni già presenti nella pipeline.

| Rilevatore | 16 ingressi | 5 ingressi legati alla periodicità |
|---|---:|---:|
| Boosting | 75,37% | 93,73% |
| Logistica | 95,12% | 94,50% |

La logistica con tutti gli ingressi vinceva sul criterio aggregato. Il confronto successivo spiega perché quel criterio da solo non basta.

### Confronto sui 517 casi HUST del test simulato

| Misura | Boosting | Logistica |
|---|---:|---:|
| Sani classificati come difettosi | 34/71 | 2/71 |
| Difettosi classificati come sani | 7/446 | 31/446 |
| Di cui difetti > 3,5 mm classificati come sani | 3/163 | 13/163 |
| Accuratezza bilanciata | 75,27% | 95,12% |

Su **tutti** i 1.050 ID, comprendendo il bianco, la logistica arriva al 96,17% bilanciato con 57 guasti persi e il boosting all’87,06% con 29 guasti persi. Il confronto prova per prova è decisivo. Fra 338 difetti oltre 3,5 mm la logistica perde tutti e 10 quelli già persi dal boosting e altri 11. Dieci di questi ultimi cadono nel sottoinsieme HUST. Sono errori del primo stadio, prima di calcolare la lunghezza, anche su montaggi privi di stima in mm.

### Dove si genera l’errore

Nel principale i sani con fondo N500 hanno curtosi fra 4,121 e 4,403. Il massimo tra i sani con gli altri fondi è 3,502. Un rilevatore che impara ad associare un segnale impulsivo al guasto incontra qui sani al di fuori dell’intervallo visto. Nei modelli addestrati escludendo N500 vengono classificati come guasti 182/182 sani N500 del principale e 21/21 del test.

Dopo il primo confronto ho tolto separatamente gruppi di feature dal boosting sul **solo principale**, con 523 sani, 2.999 difetti, di cui 1.122 gravi, tutti con fondo HUST escluso dal rispettivo fit.

| Ingressi | Falsi positivi | Guasti mancati | Di cui gravi |
|---|---:|---:|---:|
| Tutti | 252 | 32 | 5 |
| Senza curtosi, fattore di cresta, asimmetria e curtosi spettrale | 46 | 113 | 47 |
| Senza le tre feature dell’evento medio | 241 | 29 | 6 |
| Senza le tre feature dello spostamento | 250 | 32 | 6 |

La forma del segnale trasporta insieme informazioni sulla sorgente e sul guasto. Togliendo l’intero gruppo si riducono molti falsi positivi e si perde informazione utile. Il confronto non attribuisce l’errore alla sola curtosi.

## 3. Precarico e regressione

[La procedura MATLAB](../../script/verifiche/verifica_v32/prepara_verifica_v32.m) usa il valore effettivo di F_house salvato in ogni MAT, i pesi e la cedevolezza dei supporti e del cuscinetto. La derivazione e il riscontro Simscape sono nel [§5 dell’analisi](analisi_v3_2_17-12-2026.md). Per ogni cfg = 1 è stato anche controllato il residuo dell’equilibrio. Il controllo algebrico non sostituisce una misura della forza dinamica.

| Gruppo | Righe originarie per la lunghezza | Con la statica | Nuove con fondo già bianco | Nuove ricalcolate su bianco |
|---|---:|---:|---:|---:|
| Principale | 1.422 | 1.519 | 50 | 47 |
| Test | 216 | 231 | 9 | 6 |

Nessuna riga precedente è stata esclusa. Tra i casi cfg = 1 il rapporto statico è sotto 0,80 in 1.398/3.495 casi del principale e 208/518 del test. Il filtro conserva D98 a 0,85. L’indice per cfg = 0 rimane 1 per convenzione e non entra nella regressione.

| Addestramento | Test bianco | MAE in mm | Falsi allarmi | Allarmi mancati |
|---|---|---:|---:|---:|
| Storico | 216 storici | 0,443 | 3/148 | 11/68 |
| Corretto | 216 storici | 0,434 | 6/148 | 11/68 |
| Storico | 231 corretti | 0,465 | 3/155 | 13/76 |
| Corretto | 231 corretti | 0,461 | 6/155 | 13/76 |

Il criterio di selezione del campione è stato corretto nella copia. La correzione non cambia il carico a cui sono state eseguite le simulazioni né rende automaticamente migliore il modello. In particolare il confronto diretto fra 0,443 e 0,461 confonderebbe la modifica del training con quella del test.

## 4. Le tre uscite sulla stessa misura

Per la stima congiunta il dominio della copia comprende 35 sani, 155 difetti sotto soglia e 76 oltre soglia, per un totale di 266 macchine con supporto flottante. Il precedente controllo di 203/249 usava un altro filtro e sorgenti condivise. Il confronto corretto tra varianti è interno alla tabella seguente.

| Rilevatore | Fondo usato per addestrare il regressore | Esatti su 266 | Sani scambiati per guasti su 35 | Falsi allarmi su 190 | Allarmi persi su 76 |
|---|---|---:|---:|---:|---:|
| Boosting | Bianco | 211 | 7 | 33 | 15 |
| Boosting | Misto | 231 | 7 | 7 | 17 |
| Logistica | Bianco | 212 | 0 | 23 | 20 |
| Logistica | Misto | 231 | 0 | 5 | 19 |

Due combinazioni fanno 231/266 ma sbagliano casi diversi. Con il boosting e il fondo misto, 17 casi gravi risultano sotto soglia e nessuno sano. Con logistica e misto, 14 casi gravi risultano sotto soglia e **5 sani**. Le colonne dei sani scambiati per guasti e dei falsi allarmi possono sovrapporsi.

**Controllo supplementare.** Il confronto iniziale cambiava anche il numero di ID disponibili per il regressore. Ho ripetuto la prova del solo regressore abbinando esattamente gli ID di addestramento. Sui 124 difetti del test con sorgente HUST esclusa il MAE scende da 1,168 a 0,748 mm e i falsi allarmi da 23 a 4. Gli allarmi persi crescono da 8 a 10 su 42. Sui 231 difetti complessivi il MAE scende da 0,866 a 0,655 mm, con 26 → 6 falsi allarmi e 15 → 17 omissioni. Anche a parità di esempi il compromesso rimane.

## 5. Tentativo di aggiungere informazione fisica

Per valutare una soluzione che aggiunga informazione ho ricalcolato sei misure sul principale, senza esaminare le relative prestazioni sul test. L’idea è cercare il ritmo del passaggio delle sfere anche quando il kurtogramma seleziona una banda dominata dal fondo. Per ciascuna delle prime tre armoniche BPFO considero lo spettro dell’accelerazione e quello dell’inviluppo quadratico a banda intera. Confronto la potenza media del picco entro ±5 righe, come nel codice D97, con la mediana delle righe circostanti fra i punti medi con gli ordini adiacenti. Quest’ultima scelta è un’ipotesi sperimentale, senza soglia ottimizzata. [Estrazione MATLAB](../../script/verifiche/verifica_v32/verifica_periodicita_v32.m) · [Confronto Python](../../ML/v3/verifica/precarico/periodicita.py).

Sui 3.522 casi HUST del **solo principale**, escludendo una sorgente alla volta, i risultati sono i seguenti.

| Ingressi del boosting | Falsi positivi | Guasti mancati | Di cui gravi | Gravi recuperati | Nuovi gravi persi |
|---|---:|---:|---:|---:|---:|
| Riferimento | 252 | 32 | 5 | — | — |
| Aggiunta delle sei misure | 235 | 26 | 4 | 4 | 3 |
| Sostituzione delle quattro misure di forma con le sei nuove | 48 | 84 | 25 | 4 | 24 |

La prima variante migliora i totali ma continua a sbagliare i 182 sani N500. Inoltre, fra i casi gravi, recupera quattro guasti e ne perde tre nuovi su N504. Fra i sani corregge 32 errori e ne introduce 15. **Non la promuoverei a modello finale.**

### Prova mirata sugli otto casi gravi

Ho selezionato tutti i difetti > 3,5 mm persi dal riferimento o dalla variante per aggiunta. Per ciascuno ho tenuto fisso il classificatore di riferimento con la relativa sorgente esclusa e ricostruito la stessa prova con quattro ingressi diversi. Le 16 feature e l’esito originale HUST sono stati verificati prima del confronto. «Pulito» significa dopo attenuazione D94, senza fondo aggiunto. «Solo fondo» è la differenza tra segnale HUST e pulito. È un controllo diagnostico, non una nuova misura di un cuscinetto sano.

| ID sul principale | Giri/min | L reale simulata | Rapporto RMS segnale/fondo in dB | Pulito | Bianco | HUST | Solo fondo HUST |
|---|---:|---:|---:|---|---|---|---|
| f6_0172 | 370 | 7,90 mm | −29,3 | Guasto | Sano | Sano | Sano |
| f6_0309 | 326 | 8,02 mm | −28,6 | Guasto | Sano | Sano | Sano |
| f6_0380 | 365 | 6,15 mm | −12,7 | Guasto | Guasto | Sano | Sano |
| f6_0495 | 401 | 6,36 mm | −7,2 | Guasto | Guasto | Sano | Sano |
| f5_0225 | 532 | 4,47 mm | −26,4 | Guasto | Sano | Guasto | Sano |
| f5_0744 | 315 | 5,50 mm | −16,4 | Guasto | Sano | Guasto | Guasto |
| f6_0370 | 479 | 8,69 mm | −7,4 | Guasto | Guasto | Guasto | Guasto |
| f6_0420 | 765 | 8,78 mm | +8,4 | Guasto | Guasto | Sano | Sano |

Il rapporto è 20 log10(RMS del segnale pulito / RMS del fondo aggiunto). Include tutta la risposta meccanica in banda e non isola il solo difetto. L’ampiezza nominale sigma è la stessa per i due fondi, ma il singolo tratto HUST può differire dalla media della registrazione.

**Tre osservazioni utili.**

1. Il classificatore riconosce tutti gli otto segnali puliti. In due casi vicini a −29 dB entrambi i fondi fanno perdere il guasto. Per questi due esempi il rapporto segnale/fondo è critico.
2. Su f6_0420 il guasto viene perso con HUST persino a +8,4 dB e viene rilevato con rumore bianco. L’ampiezza complessiva non basta a spiegare gli errori.
3. Su f5_0744 e f6_0370 il rilevatore dice «guasto» anche togliendo interamente il segnale meccanico. Quindi due dei tre casi che sembravano peggiorati con le nuove misure erano già ambigui. Il riferimento dava la risposta corretta anche con il solo fondo. Questo non prova che ignorasse il difetto, ma impedisce di attribuirgli con certezza la diagnosi fisica.

Sono otto casi scelti perché problematici. Non si può estrapolare una percentuale di successo all’intero dataset. [Controllo MATLAB](../../script/verifiche/verifica_v32/verifica_casi_v32.m) · [Verifica delle risposte](../../ML/v3/verifica/precarico/casi.py).

## 6. Stato dei cinque punti e decisioni aperte

1. **Fondi.** La separazione è operativa nella verifica. Per correggere la causa proporrei come prova successiva coppie simulato sano/difettoso con condizioni e fondo identici e più registrazioni indipendenti di sviluppo. Le sole tre registrazioni attuali non permettono di sapere se l’effetto N500 si ripeta altrove. Uno sfondo sottratto esattamente è utilizzabile nel controllo del simulatore, non è disponibile al sistema su una macchina reale.
2. **Sani esterni.** Lorenzo ha riservato [NOVIC+](https://zenodo.org/records/15743425) al modello finale. Verificato solo l’indice ufficiale con il checksum indicato da Zenodo, senza scaricare i segnali. Dei 334 segmenti di test del subset C, 67 hanno etichetta normal. Prima di procedere restano da documentare geometria, asse e velocità dell’albero associato al sensore. Il catalogo distingue i giri prima e dopo il riduttore. Un valore scelto per ipotesi falserebbe la BPFO. [Articolo associato dagli autori](https://www.sciencedirect.com/science/article/pii/S0888327025014876).
3. **Tre uscite.** Valutazione realizzata con matrice e tracciabilità per singolo ID. Il rilevatore decide per primo. La lunghezza si usa per l’allarme solo dopo esito positivo. La soglia è strettamente maggiore di 3,5 mm. Le matrici misurano il comportamento entro il dominio fisico selezionato, non la capacità di identificare da soli un montaggio idoneo.
4. **Precarico.** Correzione calcolata sui MAT reali della simulazione e confrontata nella copia. Prima di adottarla conviene controllare in Simscape altri casi sani vicini a 0,85 per verificare la statica con diverse rigidezze. La scelta di sostituire le tabelle ufficiali rimane aperta.
5. **Criteri e consegna.** Nella copia fa fede controlli.json. La v3.2 ha MAE 1,399 mm su 23 misure UNSW con L ≥ 2 mm. D87 chiede al massimo 1,00 mm. La mediana dei 1.422 esempi è 1,934 mm e il suo MAE sugli stessi punti è 3,084 mm. La replica storica conserva il vecchio JSON con la soglia 1,2 mm per confronto. I file ufficiali non sono stati sovrascritti.

### Riproducibilità

Il [pacchetto locale](../../dati/verifica_v32/revisione_v32.zip) si estrae in una cartella vuota. Include tabelle, script Python, script MATLAB per ricostruire gli ingressi nel progetto completo, versioni delle dipendenze, [istruzioni](../../ML/v3/verifica/PACCHETTO.md), [protocollo](../../ML/v3/verifica/PROTOCOLLO.md) e hash SHA-256. La cartella dati è esclusa da Git. Il pacchetto è per revisione interna, senza l’articolo Zhang e senza segnali NOVIC+. Per una futura pubblicazione resta da eliminare l’articolo dalla storia Git a cura di Lorenzo.

Nella copia locale i risultati per fonte, le matrici e gli esiti per singola prova sono in [dati/verifica_v32](../../dati/verifica_v32/). I comandi per rigenerare gli ingressi della verifica dai MAT, prima di eseguire i relativi confronti Python, sono i seguenti.

~~~matlab
setup_progetto
addpath('script/verifiche/verifica_v32')
prepara_verifica_v32
verifica_periodicita_v32
% A questo punto eseguire confronto.py e periodicita.py per generare esiti_periodicita.csv.
% Solo dopo, nella medesima sessione MATLAB
verifica_casi_v32
% Infine eseguire casi.py in Python.
~~~

La valutazione usa le simulazioni già registrate. Nessuna nuova campagna di simulazione, modifica del modello ufficiale, taratura sui banchi reali o pubblicazione.
