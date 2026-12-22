# U03 — Modulazione periodica a 1× dell'ampiezza dei colpi (A02)

*Valutato il 27/09/2026 durante la Fase 2, deciso il 06/10/2026 — **non incluso nel dataset**, rimandato alla Fase 5 come prova di robustezza.*

## Cosa

Far variare l'ampiezza dei colpi del guasto in modo **periodico a una volta per giro dell'albero** (1×f_r), oltre alla variazione casuale già presente (σ = 13,7 %, D33). Il parametro esiste già ed è spento:

- `modello/params_guasto.m`: `m_1x = 0;`
- `script/storico/genera_impulsi_guasto.m`, riga 60: `A_k = F_nom*(1 + amp_std*z).*(1 + m_1x*cos(2*pi*fr*t_k));`

Attivarlo significa porre `m_1x = 0.217`, il valore **misurato** sul file CWRU `130.mat`.

## Da dove viene il numero

Sul CWRU `130.mat` (difetto 0,007" sull'anello esterno a ore 6, 1796 rpm) le altezze dei picchi dell'inviluppo variano del **20,5 %**. Una regressione delle altezze su coseno e seno della fase dell'albero scompone quella dispersione in:

- una **componente periodica a 1×** pari al **21,7 %** (correlazione 0,72 con la fase dell'albero; aggiungendo anche il 2× si ottiene 10,2 %);
- un **residuo casuale del 13,7 %**, quello adottato con D33.

Dettagli del metodo e tabella completa: `report/note_tecniche/fase2_note_tecniche.md` §3.

## Perché è rimandato (decisione D39, 06/10/2026)

1. **Nel modello manca la causa fisica.** Una modulazione a 1× nasce da qualcosa che gira con l'albero e cambia il carico sul difetto: disallineamento, albero storto, accoppiamento, carico rotante del banco. Il nostro modello non contiene nessuna di queste cose; lo sbilanciamento ISO G2.5 (D07) fa variare il carico sul cuscinetto solo dello **0,2 %**, non del 21,7 %. Attivare `m_1x` significherebbe imporre a mano un numero per somigliare al banco CWRU, cioè tarare sul risultato — contro la regola del progetto ("nessun numero senza una formula, una fonte o una misura **coerente con il modello**").
2. **Argomento di teoria.** La modulazione a 1× è la firma classica del difetto sull'anello **interno**, che ruotando attraversa la zona di carico. Il difetto sull'anello **esterno** con carico stazionario resta sempre nello stesso punto della zona di carico e non è modulato. Il 21,7 % osservato sul CWRU è quindi attribuibile a un difetto di montaggio del loro banco, non al guasto che il modello rappresenta.
3. **Costo.** Il dataset dovrebbe essere rigenerato interamente (180 prove, ~25 min con 2 processi), insieme alla prova pilota, alle tabelle di §8 delle note tecniche e alla figura `report/figure/dataset_rms_severita.png`.

## Cosa cambierebbe se fosse incluso

- Nell'inviluppo del segnale comparirebbero **bande laterali a ±f_r attorno a BPFO** e alle sue armoniche: una firma spettrale in più, che i dati CWRU hanno e i nostri segnali oggi non hanno.
- La dispersione totale delle altezze dei colpi passerebbe da 13,7 % a circa 20,5 %, cioè al valore misurato sul CWRU.
- Rms e kurtosis cambierebbero poco (la modulazione non aggiunge energia media), ma le feature di inviluppo e le feature spettrali del collega ne sarebbero sensibili.

## Come si farebbe

**Opzione A — fenomenologica (mezz'ora + rigenerazione).**
1. `m_1x = 0.217` in `modello/params_guasto.m`.
2. Rigenerare il dataset con `script/storico/genera_dataset.m` (gli stessi seed danno le stesse prove più la modulazione).
3. Rifare `script/storico/prova_pilota_guasto.m`, le tabelle §8 delle note tecniche e la figura.
4. Dichiarare nel report che è un **effetto di banco riprodotto fenomenologicamente**, non derivato dalla fisica del modello.

**Opzione B — con la causa fisica (mezza giornata).**
1. Aggiungere al modello un carico radiale **rotante** con l'albero (o un disallineamento), cioè una forza la cui direzione gira a f_r.
2. Tararne l'ampiezza fino a ottenere ~21,7 % di variazione dell'ampiezza dei colpi (il legame passa dalla curva di Stribeck: la forza sul difetto a ore 6 varia con il carico risultante in quella direzione).
3. Registrare come nuova decisione, verificare che non cambi i modi propri né il comportamento del sano.
4. In questo caso la modulazione **nasce** dalla fisica e non è più un parametro imposto.

**Opzione C — prova di robustezza, quella prevista per la Fase 5 (consigliata).**
1. Tenere il dataset principale senza modulazione.
2. Generare 10–20 prove extra con `m_1x = 0.217` (seed diversi, per esempio +900000), salvate in `dati/dataset_robustezza/`.
3. Darle al collega come **set di test mai visto**: il classificatore addestrato sul dataset senza modulazione le riconosce ancora? È esattamente la domanda che conta per la validazione sul CWRU.

## Come si verifica

- Sul treno di impulsi: `imp.A_k` deve mostrare, in una regressione su cos/sin di 2π·f_r·t, un'ampiezza relativa di 0,217 ± qualche punto percentuale.
- Nello spettro d'inviluppo di una prova: comparsa di righe a BPFO ± f_r con ampiezza circa `m_1x/2` rispetto alla riga a BPFO.
- Rms invariato entro pochi punti percentuali rispetto alla prova corrispondente senza modulazione (la modulazione redistribuisce, non aggiunge, energia).
- Con l'opzione B: verificare che `acc_y` del modello **sano** resti invariato e che i modi propri non si spostino.

## Costi e rischi

- Opzione A: ~30 min di lavoro + ~25 min di simulazioni + rifacimento di tabelle e figure. Rischio: parametro senza giustificazione fisica nel modello, difficile da difendere all'esame.
- Opzione B: ~mezza giornata, nuova decisione e nuove verifiche. Rischio: il carico rotante cambia anche il comportamento del sano (1× più marcato), quindi andrebbe rifatta anche la baseline della Fase 1.
- Opzione C: ~30 min, **nessuna modifica al dataset principale**. Rischio: nessuno; se il classificatore cade su quelle prove, è un risultato utile da riportare in Fase 5.

## Collegamenti

- Decisione che lo rimanda: **D39** (`report/registro_decisioni.md`); decisione aperta **A02**, chiusa il 06/10/2026.
- Misure di partenza: `report/note_tecniche/fase2_note_tecniche.md` §3; `report/spiegazioni_da_zero.md` §O.
- Decisione sulla variabilità casuale adottata: **D33**.
