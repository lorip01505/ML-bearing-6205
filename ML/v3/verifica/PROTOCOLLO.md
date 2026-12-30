# Confronto separato della v3.2 · 17/12/2026

Lorenzo ha chiesto di mantenere separati precarico e metriche e di riservare NOVIC+ al modello finale. Il modello ufficiale e i suoi risultati restano il riferimento. Le varianti sotto sono esperimenti diagnostici, senza adozione automatica. Protocollo scritto prima di calcolare le prestazioni delle varianti. Il test simulato è già stato visto nell’analisi precedente.

## A. Rilevamento

1. Ricostruire la sorgente dai semi dei MAT con l’ordine di fondo_reale_v3. Confermare gli ID contro i piani. Il rumore bianco usa un seme per prova.
2. Solo sul principale, escludere N500, N502 e N504 a turno dal training e valutare su tutte le righe della sorgente esclusa. Confrontare i due classificatori esistenti, con le 16 feature e con le sole cinque legate alla periodicità (tre armoniche relative, SES e dispersione degli intervalli, gruppo 1 di estrai_feature_v3). L’ipotesi da verificare è che ridurre la dipendenza dalla forma del fondo aiuti la specificità. Nessuna modifica di soglia o iperparametri.
3. Riportare sensibilità, specificità, accuratezza bilanciata e conteggi per fonte e aggregati. Per il confronto congiunto aggiungere al riferimento la variante con accuratezza bilanciata aggregata più alta sui fondi esclusi del principale. Se coincide con il riferimento, usare il solo riferimento. È un confronto esplorativo per capire il trasferimento. La scelta vede le tre sorgenti nel loro complesso. Nessuna di queste tre è un banco indipendente mai studiato.
4. Sul test con fondo HUST escludere dal fit del relativo classificatore tutte le righe della stessa sorgente. Sul bianco usare il principale intero, tenendo i risultati separati. I modelli per sorgente servono alla misura della robustezza. In servizio non si conosce l’identità del rumore.

## B. Lunghezza e tre uscite

- Usare la statica del §5 dell’analisi del 17/12 sui parametri salvati nel MAT. Conservare cfg = 1, F_ratio ≥ 0,85, difetto positivo e L ≤ 8,2 mm per la regressione. Valutare l’effetto dell’aggiunta di prove separando la variazione del training da quella del test. Modello boosting_l1 v3.2 e parametri fissi.
- Sullo stesso segnale misto confrontare addestramento del regressore su fondo bianco e su misto. Nella variante mista escludere anche dal regressore la sorgente in prova. Nessun uso del vero L per decidere l’uscita. I valori veri servono alla selezione del dominio di valutazione e al calcolo delle metriche.
- Matrice con righe vere e colonne previste nell’ordine sano, difetto sotto soglia, allarme. Rilevatore negativo → sano. Altrimenti allarme solo per stima > 3,5 mm (D100). Includere i sani compatibili con il montaggio. Esporre anche le prestazioni sugli allarmi veri e il costo in falsi allarmi. Niente nuova valutazione delle varianti su UNSW o CWRU.

## C. Riferimenti e controllo esterno

- Per la sola verifica dei risultati storici ripristinare il criterio D87 di 1 mm su L ≥ 2 mm in un riepilogo separato e ricalcolare la mediana delle 1.422 prove. Il pacchetto di riferimento deve riprodurre gli output storici, incluso il nome errato del limite 1,2 nel JSON di origine.
- [NOVIC+ su Zenodo](https://zenodo.org/records/15743425), subset C a velocità costante. Verificato solo l’indice test_npy_name_4s_clf_subsetC.npy, MD5 443e0a26a60e42cd84bc6c6e8a1858c1. 67 segmenti normal fra 334, ciascuno di 4 s a 25,6 kHz. Non sono 67 macchine indipendenti. Nessuna vibrazione scaricata. I canali 0–3 sono accelerometri su A e B, 7–8 velocità prima e dopo il riduttore.
- Prima della prova stabilire con documentazione del banco quale velocità appartiene al supporto, geometria interna, canale e orientamento. Congelare hash di modello, estrattore, indice, aggregazione e criterio di validità prima di leggere i segnali. Proposta da approvare: tutti i segmenti sani in dominio, due finestre contigue da 2 s, mediana dei punteggi per segmento e soglia 0,5 come CWRU, con falsi positivi anche per finestra. Dichiarare ogni esclusione e la dipendenza tra segmenti. Nessuna taratura sul risultato.

## D. Approfondimenti dopo il confronto primario

Lorenzo ha precisato che la riduzione di un tipo di errore a scapito degli altri non è una soluzione. Gli approfondimenti seguenti sono esplorativi e non cambiano la selezione iniziale.

1. Regressione a parità di ID fra bianco e misto, compreso il filtro sul precarico. Per ogni sorgente esclusa dal misto si eliminano gli stessi ID dal bianco.
2. Solo sul principale, esclusione dei gruppi forma, evento e spostamento, uno alla volta, a classificatore invariato.
3. Solo sul principale, tre armoniche BPFO nello spettro diretto e nello spettro dell’inviluppo quadratico del segnale a banda intera. Le sei misure usano la finestra di D97 (±5 righe) e un riferimento locale tra i punti medi degli ordini adiacenti, escluso il picco. Quest’ultima delimitazione è una scelta sperimentale, motivata dalla distanza fra le armoniche. Confronti per aggiunta ai 16 ingressi e per sostituzione del gruppo forma. Registrare anche i singoli casi gravi recuperati e quelli nuovi persi. Nessun aggiornamento del modello ufficiale e nessuna nuova previsione sui banchi reali.
4. Dopo aver visto questi risultati, per tutti gli otto guasti gravi persi dal riferimento o dalla variante per aggiunta, isolare la risposta del boosting originale con sorgente esclusa. Confrontare HUST, rumore bianco a pari sigma nominale, segnale senza fondo e solo fondo. Sono verifiche diagnostiche su errori selezionati a posteriori.

## E. Controparti sane e approfondimenti esplorativi D102

Estensione del 17 dicembre autorizzata dopo D101. Riprendere gli otto ID del punto D.4, simulare solo lo stato sano con L = 0 conservando i parametri del MAT e applicare i medesimi fondi ai due stati. Escludere la sorgente della macchina in prova dall’addestramento del boosting a 16 ingressi. Riutilizzare lo stesso fit in ogni condizione della coppia. Contare entrambe le classi e la correttezza congiunta.

Sono controlli esplorativi successivi alla scelta dei casi la sostituzione del segnale con l’incremento, il confronto a pari RMS, le fasi casuali, il controllo nella banda effettiva e l’estensione ai 3.522 ID HUST del principale. Per l’estensione mantenere il modello con esclusione del file di origine anche sul bianco di confronto. Annotare i nuovi errori per ID. Nessuna selezione di un modello sui segnali modificati. [Esiti, limiti e procedura di replica](https://github.com/lorip01505/ML-bearing-6205/blob/archivio-completo/report/analisi_v32/coppie_rumore_v32_17-12-2026.md).
