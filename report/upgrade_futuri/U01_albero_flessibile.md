# U01 — Albero flessibile

*Scheda creata il 27/09/2026. Stato: **rimandato**. Decisione collegata: D13 in `report/registro_decisioni.md`.*

## 1. Cosa

Sostituire nel modello `modello_sano.slx` il corpo **rigido** dell'albero (blocco *Cylindrical Solid*) con una **trave flessibile** (blocco *Flexible Cylindrical Beam* di Simscape Multibody), in modo che l'albero possa piegarsi e abbia i suoi modi di flessione.

## 2. Perché è stato considerato

Ogni albero reale si flette, e ogni modo di flessione è una risonanza in più che gli impulsi del guasto possono eccitare. Con la **geometria iniziale** (albero 250 mm, cuscinetti a 200 mm) l'ipotesi di albero rigido era sbagliata:

| Geometria | Modello rigido, 1° modo | Trave flessibile (FE), 1° modo | Errore |
|---|---|---|---|
| 250 / 200 mm (iniziale) | 1698 Hz | **1071 Hz** | **−37 %** |
| 140 / 100 mm (**adottata**) | 2269 Hz | 2169 Hz | −4,4 % |

*(k_rad = 5,48·10⁷ N/m, D = 25 mm, supporti rigidi; calcolo in `script/verifiche/verifica_albero_rigido.m`, figura `report/figure/verifica_albero_rigido.png`. Con i supporti con massa, aggiunti dopo, l'appoggio dell'albero è più cedevole: la verifica fatta con supporti rigidi resta dalla parte della sicurezza.)*

## 3. Perché è rimandato (scelta del 27/09/2026)

Si è scelto invece di **rendere l'albero davvero rigido** accorciandolo (opzione B): con 140/100 mm l'errore del modello rigido scende sotto il 5 %, quindi l'ipotesi è **verificata** e non solo dichiarata. Motivi:

1. **Obiettivo del progetto.** Il metodo diagnostico (Fasi 2–3) ha bisogno di *una* risonanza eccitata dagli impulsi, non della forma modale esatta dell'albero.
2. **Tempo di calcolo.** La trave flessibile aggiunge gradi di libertà ad alta frequenza, quindi passi di integrazione più piccoli. Il dataset della Fase 2 richiede centinaia di simulazioni: oggi una prova dura ~9 s (2,2 s simulati, supporti con massa), con la trave potrebbe durare molto di più (da misurare).
3. **Complessità e rischio.** Collegare cuscinetti, sbilanciamento, carico e sensore a punti di una trave flessibile, e scegliere discretizzazione e smorzamento della trave, introduce nuove fonti di errore da verificare.
4. **Modello semplice e verificabile.** Con l'albero rigido ogni risultato si controlla a mano con formule chiuse (fatto per f_n, beccheggio, 1×, abbassamento statico).

## 4. Cosa cambierebbe

- **Frequenze proprie**: più basse e più numerose (modi di flessione accoppiati alle molle dei cuscinetti).
- **Segnale di guasto (Fase 2)**: gli impulsi ecciterebbero più risonanze, quindi lo spettro sarebbe più ricco e più simile a una macchina reale.
- **Geometria libera**: si potrebbe tornare a un albero lungo (es. 250 mm) senza introdurre errori.
- **Segnale sano a 1×**: praticamente invariato, perché 30 Hz è molto sotto qualsiasi modo di flessione.

## 5. Come si farebbe

1. **Verificare il blocco**: *Flexible Cylindrical Beam* è presente in MATLAB R2025b (`sm_lib/Body Elements/Flexible Bodies/Beams`, verificato il 27/09/2026).
2. In `build_modello_sano.m`, sostituire il *Cylindrical Solid* "Albero" con la trave:
   - stessa sezione (D_shaft) e materiale (E = 208 GPa, ρ = 7850 kg/m³);
   - numero di elementi/modi da scegliere con uno studio di convergenza;
   - smorzamento strutturale della trave (tipico per acciaio: ζ ≈ 0,5–2 %).
3. **Collegare i frame**: la trave ha frame alle estremità. Per attaccare cuscinetti, massa di sbilanciamento e carico nei punti giusti serve dividere l'albero in tratti (una trave per ogni tratto) oppure usare i frame intermedi, se il blocco li offre.
4. Aggiungere i parametri in `params_modello_sano.m` (modulo E, smorzamento della trave, numero di elementi).

## 6. Come si verificherebbe

- **Confronto con il FE di riferimento**: `script/verifiche/verifica_albero_rigido.m` calcola già le frequenze della trave su molle. Il modello Simscape con la trave flessibile deve riprodurle (es. 2169 e 2824 Hz per la geometria attuale, 1071 e 2308 Hz per quella 250/200 mm).
- **Stesse verifiche del modello rigido**: abbassamento statico (ora da includere anche la freccia dell'albero), ampiezza a 1×, assenza di picchi a BPFO nel sano.
- **Tempo di calcolo** di una prova da 1,2 s, da confrontare con i ~9 s attuali.

## 7. Costi e rischi

| Aspetto | Valutazione |
|---|---|
| Lavoro stimato | 1–2 giorni (modifica, convergenza, verifiche) |
| Tempo di simulazione | Probabilmente molto più alto: va misurato prima di decidere |
| Rischio | Medio: più parametri incerti (smorzamento della trave, discretizzazione) |
| Beneficio per il progetto | Basso per la classificazione dei guasti; utile se si vuole un modello più realistico o confrontare le risonanze con il CWRU |

**Quando conviene riprenderlo**: se nelle Fasi 3–5 il confronto con i dati reali CWRU mostra che servono più risonanze, oppure a fine progetto come estensione.
