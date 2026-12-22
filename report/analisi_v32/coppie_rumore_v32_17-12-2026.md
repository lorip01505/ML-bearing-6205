# Il rilevatore distingue il guasto dal fondo di vibrazione?

**17 dicembre 2026 · D102 · Verifica sperimentale separata dalla v3.2**
[Contesto e confronto precedente](valutazione_correzioni_v32_17-12-2026.md) · [Procedura](../../ML/v3/verifica/PROTOCOLLO.md) · [Scheda U06](../upgrade_futuri/U06_robustezza_rumore.md)

**Risposta breve.** Con il fondo HUST originale il rilevatore separa correttamente sano e guasto in **una sola delle otto coppie difficili**. Cinque guasti passano per sani. In due casi il modello dà la risposta «guasto» già sulla macchina sana. Il risultato precedente di 8 guasti riconosciuti su 8 senza fondo era incompleto. Ora sappiamo che anche tutti e otto i sani senza fondo ricevono la risposta «guasto».

Le otto macchine sono state selezionate fra gli errori. Queste frazioni descrivono i casi problematici. Per quantificare la sensibilità al fondo su un gruppo più ampio si veda il §3. Tutti i risultati riguardano il **primo stadio di rilevamento**. Non misurano la qualità della stima in mm o dell’allarme finale.

![Spettri dei tre file HUST e decisioni per ciascuna coppia](../figure/v32_coppie_fondo.png)

## 1. Otto nuove simulazioni, un solo parametro fisico cambiato

Dal gruppo principale della [verifica D101](valutazione_correzioni_v32_17-12-2026.md) sono stati ripresi tutti gli otto difetti oltre 3,5 mm sfuggiti al boosting originale oppure alla variante con sei misure aggiuntive di periodicità. Cinque erano stati mancati dal riferimento e tre ulteriori dalla variante. Nessuno degli otto usa N500. Nelle misure seguenti viene valutato sempre il boosting con i 16 ingressi originali.

Per ogni guasto già disponibile è stata simulata la macchina corrispondente con **L = 0**. Stessi parametri salvati nel MAT, carico, montaggio, precarico storico, profondità nominale inattiva, velocità e semi. In questo modo le due configurazioni con supporto flottante mantengono lo stesso precarico della prova di origine. Ricostruire oggi i parametri dai valori predefiniti avrebbe potuto introdurre una seconda differenza. Nessuna nuova integrazione per i guasti.

- **Controlli fisici superati su 8/8.** Ogni registrazione dura 2 s a 100 kHz, con 200.000 campioni. Accelerazioni finite, nessun passaggio sul difetto, perdita di forza di contatto dovuta al difetto nulla. Somma dei tempi di calcolo salvati nelle prove pari a 335,84 s.
- **Stessa acquisizione.** Canale verticale, 12 kHz, guadagno D94 sopra 14,6 volte la frequenza di passaggio delle sfere sulla pista esterna (BPFO). Ogni coppia riceve esattamente lo stesso tratto di fondo con lo stesso guadagno. Lo scarto relativo nella ricostruzione della differenza guasto meno sano è inferiore a 2 × 10⁻¹⁵.
- **Stesso classificatore entro ciascun confronto.** Per ogni file HUST si riaddestra il boosting di riferimento sul principale escludendo tutte le righe con quella sorgente, compresa la macchina in esame. Lo stesso modello valuta tutte le condizioni della coppia. Le feature e le decisioni dei casi storici sono state ricontrollate. Nessuna modifica al modello ufficiale e nessun impiego dei segnali NOVIC+.

| Fondo | Coppie separate correttamente | Entrambi sani | Entrambi guasti | Invertiti | Falsi positivi sui sani | Guasti persi |
|---|---:|---:|---:|---:|---:|---:|
| Nessuno | 0 | 0 | 8 | 0 | 8/8 | 0/8 |
| Bianco, sigma del piano | 4 | 4 | 0 | 0 | 0/8 | 4/8 |
| HUST originale | 1 | 5 | 2 | 0 | 2/8 | 5/8 |
| Bianco con lo stesso RMS effettivo di HUST | 4 | 4 | 0 | 0 | 0/8 | 4/8 |
| HUST con il solo incremento da difetto | 1 | 5 | 2 | 0 | 2/8 | 5/8 |

**Perché il pulito è insidioso.** Sui sani simulati senza fondo l’ampiezza efficace (RMS) dopo acquisizione è appena 2,14 × 10⁻⁹ – 1,86 × 10⁻⁶ m/s². Il rilevatore usa misure relative e non riceve l’ampiezza assoluta. La misura in dB sull’inviluppo quadratico dei sani puliti cade fra −292,1 e −156,8 dB. Nell’intero principale con fondo il minimo è −4,77 dB. La curtosi dei sani puliti è circa 1,49–1,51 contro 2,91–4,40 nei sani del principale. È una prova fuori dall’intervallo di addestramento. L’origine fisica o numerica delle minime oscillazioni residue resta da verificare. Non si può concludere da questa prova che ogni sano reale verrà respinto.

## 2. Che cosa cambia la diagnosi

### Energia disponibile e banda effettivamente ascoltata

Indichiamo con h e g i segnali simulati sano e guasto dopo acquisizione e attenuazione, con r il ritaglio HUST e con Δ = g − h la variazione fra i due stati. Il rapporto usato qui è 20 log₁₀(RMS(Δ) / RMS(r)). Valori negativi indicano che la variazione ha ampiezza efficace inferiore al fondo. È una scomposizione accessibile al simulatore. Su una macchina in servizio questi tre segnali non sono di norma disponibili separatamente.

La banda scelta dal kurtogramma è identica su sano, guasto e solo fondo HUST in ciascuna delle otto coppie. Per misurare il rapporto nella banda ho applicato separatamente a Δ e a r lo stesso filtro Butterworth di ordine 4, avanti e indietro, di [estrai_feature_v3](../../script/v3/estrai_feature_v3.m). Le due colonne dei punteggi riportano l’uscita del boosting, senza interpretarla come probabilità calibrata.

| ID principale | rpm | L mm | Fonte | Δ/fondo totale dB | Banda Hz | Δ/fondo in banda dB | Punteggio sano → guasto | Coppie distinte con fasi casuali |
|---|---:|---:|---|---:|---|---:|---|---:|
| f5_0744 | 315 | 5,50 | N504 | −16,42 | 4000–5760 | −28,63 | 0,887 → 0,923 | 2/8 |
| f6_0309 | 326 | 8,02 | N502 | −28,60 | 4500–5760 | −24,03 | 0,336 → 0,421 | 0/8 |
| f6_0380 | 365 | 6,15 | N502 | −12,66 | 4500–5760 | −24,27 | 0,244 → 0,164 | 7/8 |
| f6_0172 | 370 | 7,90 | N502 | −29,33 | 4500–5760 | −22,39 | 0,048 → 0,035 | 0/8 |
| f6_0495 | 401 | 6,36 | N502 | −7,22 | 4500–5760 | −18,08 | 0,226 → 0,445 | 4/8 |
| f6_0370 | 479 | 8,69 | N504 | −7,36 | 4500–5760 | −18,77 | 0,739 → 0,851 | 8/8 |
| f5_0225 | 532 | 4,47 | N504 | −26,35 | 4000–5760 | −20,55 | 0,350 → 0,538 | 0/8 |
| f6_0420 | 765 | 8,78 | N504 | +8,35 | 4500–5760 | −16,34 | 0,018 → 0,047 | 8/8 |

Il caso a **765 rpm** perde circa 24,7 dB passando dal segnale complessivo alla banda di analisi. Il solo RMS complessivo può quindi essere fuorviante. In due casi, a 365 e 370 rpm, il punteggio diminuisce aggiungendo il difetto. **Nessuna singola soglia crescente applicata a questi punteggi può separare tutte le coppie.** Anche per lo stesso modello con N504 il sano a 315 rpm ottiene 0,887 e il guasto a 765 rpm appena 0,047.

### Le righe di rotazione sono visibili anche nella misura usata dal modello?

Sui tre originali da 10 s ho stimato il periodogramma con finestra Hann, media rimossa e risoluzione di 0,1 Hz. La quota è calcolata sui cinque bin centrati sul bin più vicino all’ordine indicato, divisi per la potenza fra 0 escluso e 6 kHz incluso. È una misura descrittiva locale, sensibile alla finestra. L’ordine indica un multiplo della frequenza dell’albero. La vicinanza da sola non identifica l’organo che ha generato la riga.

| File | Potenza di prova | Rotazione misurata | rpm | Massimo entro 6 kHz | Ordine vicino | Quota locale |
|---|---:|---:|---:|---:|---:|---:|
| N500 | 0 W | 24,93 Hz | 1495,8 | 249,5 Hz | 10× | 5,96% |
| N502 | 200 W | 24,22 Hz | 1453,2 | 96,9 Hz | 4× | 28,77% |
| N504 | 400 W | 22,99 Hz | 1379,4 | 92,0 Hz | 4× | 14,04% |

Le macchine simulate qui girano a **315–765 rpm**. Il fondo conserva la velocità del banco HUST. Un picco a 96,9 Hz nello spettro diretto non attraversa in modo significativo un filtro a 4.500–5.760 Hz. Per questo ho verificato separatamente lo **spettro dell’inviluppo al quadrato** (SES) nella banda effettiva, usando il solo fondo e replicando il calcolo di D97.

Su finestre di 2 s la distanza fra righe è 0,5 Hz. Il codice somma la riga più vicina alla BPFO e le cinque per lato, quindi **11 righe**. In quattro casi su otto il massimo locale del solo fondo coincide, alla risoluzione disponibile, con il bin dell’ordine 1 o 2 del banco.

| ID | BPFO attesa | Massimo locale nel fondo | Ordine del banco | Quota dell’energia sulle 11 righe |
|---|---:|---:|---|---:|
| f6_0172 | 22,11 Hz | 24 Hz | 1 × 24,22 Hz | 54,1% |
| f6_0380 | 21,81 Hz | 24 Hz | 1 × 24,22 Hz | 51,3% |
| f6_0495 | 23,96 Hz | 24 Hz | 1 × 24,22 Hz | 52,5% |
| f6_0420 | 45,71 Hz | 46 Hz | 2 × 22,99 Hz | 75,8% |

Tutti e quattro i guasti sfuggono al rilevatore con HUST. Sul caso a 401 rpm la misura SES vale già 18,77 dB sul sano e scende a 18,29 dB sul guasto. È evidenza che il fondo contribuisce alla misura. Gli otto casi selezionati non dimostrano che quella riga causi da sola l’errore di classificazione, né autorizzano a cancellarla con un filtro.

### Controlli sulla somma e sulla fase

1. **Somma delle due macchine.** Confrontati (h + r, g + r) e (r, r + Δ). Cambiano **0 decisioni su 16**. Qui h è fra 117 e 167 dB sotto r. Togliere questo termine ha un effetto trascurabile sui casi osservati. Rimangono da giustificare la velocità diversa dei due banchi, il livello imposto e il percorso meccanico fino al sensore.
2. **Livello.** Il bianco del piano e quello portato esattamente all’RMS del ritaglio HUST danno le stesse 16 decisioni. La lieve differenza fra RMS nominale e reale dei ritagli non spiega il confronto con HUST.
3. **Struttura temporale.** Otto rotazioni casuali delle fasi FFT per fondo, costruite con gli otto semi di fondo già archiviati, stesso fondo modificato ai due membri. Errore relativo massimo sul modulo FFT inferiore a 4 × 10⁻¹⁶. Delle 64 ripetizioni, 29 distinguono correttamente, 24 danno due sani, 9 due guasti e 2 invertono le etichette. Sono ripetizioni dipendenti su otto macchine, scelte per diagnosi. A 765 rpm si passa da un guasto perso a 8/8 coppie distinte. A 532 rpm si perde l’unica coppia prima corretta in tutte le ripetizioni. **Anche conservando lo spettro di potenza si possono sia recuperare sia perdere guasti.** La trasformazione è uno strumento per indagare il fondo, che richiede di conoscerlo separatamente.

## 3. Verifica sui 3.522 casi HUST già disponibili nel principale

Ho rielaborato le acquisizioni di 523 sani e 2.999 guasti, di cui 1.122 oltre 3,5 mm. Nessuna nuova simulazione. Tutti i 16 ingressi con HUST originale coincidono con la tabella di partenza e tutte le decisioni coincidono con D101. Lo stesso modello con file escluso valuta anche le due modifiche per ogni ID. Il bianco è presente nell’addestramento su altre macchine. Il confronto misura la sensibilità del sistema al cambio del fondo e non è una gara fra tre metodi di addestramento.

A parità di ampiezza efficace ho sostituito il fondo, lasciando intatta la componente simulata. Una sola realizzazione a fasi casuali per ID, con il seme della prova, e un bianco scalato all’RMS del ritaglio. Lo spettro del fondo è conservato solo nella prova sulle fasi. Il controllo MATLAB verifica errore relativo inferiore a 10⁻¹² sul modulo FFT in tale prova e sull’RMS per entrambe.

| Fondo | Sani segnalati guasti su 523 | Guasti persi su 2.999 | Gravi persi su 1.122 | Gravi recuperati rispetto a HUST | Nuovi gravi persi |
|---|---:|---:|---:|---:|---:|
| HUST originale | 252 | 32 | 5 | — | — |
| Stesso spettro, fasi casuali | 27 | 66 | 11 | 3 | 9 |
| Bianco a pari RMS | 3 | 89 | 16 | 3 | 14 |

**Il totale nasconde i nuovi errori.** Variando le fasi si correggono 241 falsi positivi, ma se ne introducono 16. Si recuperano 13 guasti e se ne perdono 47 prima riconosciuti. Con il bianco si correggono 249 falsi positivi senza introdurne altri, ma si perdono 69 guasti prima riconosciuti e se ne recuperano 12. I gravi sono già inclusi nei guasti.

| Sorgente di partenza | Sani / guasti | Falsi positivi | Guasti persi | Di cui gravi |
|---|---|---|---|---|
| N500 | 182 / 1.003 | 182 → 4 → 1 | 1 → 35 → 39 | 0 → 6 → 6 |
| N502 | 189 / 994 | 19 → 17 → 0 | 22 → 17 → 29 | 4 → 2 → 3 |
| N504 | 152 / 1.002 | 51 → 6 → 2 | 9 → 14 → 21 | 1 → 3 → 7 |

L’ordine nelle celle è HUST originale → fasi casuali → bianco. Su N500 la mediana della curtosi dei sani scende da 4,311 a 2,982 cambiando le fasi. L’impulsività è una spiegazione plausibile, ma cambiano contemporaneamente più misure. Non è isolato l’effetto della sola curtosi. Su N502 persino il miglioramento di entrambi i conteggi aggregati con fasi casuali nasconde 13 falsi positivi e 4 guasti persi nuovi.

**Limite di validità.** I 3.522 ID condividono tre soli file reali, con ritagli che possono sovrapporsi. Sono casi simulati del principale, distinti dai 517 casi del test di D101. Tre file dello stesso banco non misurano la variabilità fra macchine reali indipendenti. Il bianco e i surrogati cambiano artificialmente il problema di ingresso. Nessuna di queste operazioni costituisce una correzione validata.

## 4. Che cosa dice la letteratura e come si applica al 6205

### Una registrazione sana contiene anche la macchina

[Thuan e Hong, BMC Research Notes 16, 138 (2023)](https://link.springer.com/article/10.1186/s13104-023-06400-4) descrivono un motore a induzione con inverter, un albero a gradini, un freno e un accelerometro verticale. Nei MAT il campo **data** è la vibrazione, **fs** la frequenza dell’albero in Hz. Il campionamento è 51.200 Hz. Le tre potenze sono condizioni del banco. Non si può convertire direttamente 200 W o 400 W nel carico radiale in newton del modello. [Dataset HUST, Mendeley Data, versione 3](https://data.mendeley.com/datasets/cbv7jyx4p9/3).

Il codice locale usa correttamente i 51,2 kHz per il ricampionamento, scarta gli estremi e normalizza l’intera registrazione. Il ritaglio da 2 s può avere RMS diverso da quello nominale. L’ampiezza in m/s² viene imposta dal progetto con sigma. **Non disponiamo di una misura separata del rumore elettronico del sensore**. Chiamare HUST “vibrazione di fondo di un banco in funzione” è più preciso.

### Quando è ragionevole sommare segnali

[Kahr et al., Sensors 22, 2490 (2022)](https://www.mdpi.com/1424-8220/22/7/2490) combinano simulazioni multibody e segnali sani misurati. Discutono l’influenza di supporto, trasduttore e scala di ampiezza. [Zhou et al., Machines 14, 602 (2026)](https://www.mdpi.com/2075-1702/14/6/602) sovrappongono a misure sane una risposta impulsiva sintetica legata alla geometria e alla velocità. Questi lavori motivano un confronto di sintesi ibrida. Non convalidano automaticamente qualsiasi accoppiamento di velocità, guadagno, supporto e sorgente.

Nel nostro caso conviene distinguere tre usi del fondo.

| Scopo | Costruzione | Limite da rispettare |
|---|---|---|
| Prova di robustezza a interferenza esterna | Aggiungere la stessa registrazione a sano e guasto, come qui | Risultato condizionato all’interferenza scelta. Non implica che sia il rumore tipico del sensore. |
| Sintesi di una macchina reale con dati sani | Usare la sua registrazione sana e aggiungere la variazione simulata fra guasto e sano | Verificare che velocità, trasmissione al sensore, orientamento e scala siano compatibili. Il contatto è non lineare. La differenza fra due simulazioni non è una forza trasferibile senza verifica. |
| Rumore strumentale | Misurare separatamente il fondo della catena di acquisizione e documentarne spettro e unità | Una prova a fermo può contenere ambiente e disturbi elettrici e non rappresenta tutte le sorgenti durante la rotazione. |

### Perché possono fallire le feature

[Randall e Antoni, Mechanical Systems and Signal Processing 25 (2011)](https://doi.org/10.1016/j.ymssp.2010.07.017) distinguono i contributi deterministici di altri organi dalla risposta quasi periodica dei cuscinetti. Spiegano la separazione delle sorgenti e l’analisi dell’inviluppo. [Peeters, Guillaume e Helsen (2017)](https://doi.org/10.1016/j.ymssp.2016.12.036) confrontano due trattamenti cepstrali per ridurre le componenti deterministiche. L’elaborazione selettiva e lo sbiancamento completo hanno effetti diversi. Sopprimere indiscriminatamente righe spettrali vicine alla BPFO potrebbe togliere anche il segnale cercato.

[Hebda-Sobkowicz, Zimroz e Wyłomańska, Applied Sciences 10, 2657 (2020)](https://www.mdpi.com/2076-3417/10/8/2657) mostrano casi in cui impulsi estranei al guasto fanno scegliere al kurtogramma una banda fuorviante. Nel progetto la banda viene scelta prima di calcolare le armoniche BPFO. Un errore a monte può quindi influire su più feature contemporaneamente. Il fatto che due segnali scelgano la stessa banda non dimostra, da solo, che quella banda sia sbagliata.

### Come separare le cause senza addestrare sul test

Il controllo a fasi casuali segue il principio dei [surrogati di Fourier di Schreiber e Schmitz](https://www.pks.mpg.de/tisean/TISEAN_2.1/docs/surropaper/node9.html). Si conserva il modulo di ogni coefficiente FFT del fondo e se ne cambia la fase, rispettando la simmetria necessaria per tornare a un segnale reale. Restano potenza e periodogramma. Cambiano la disposizione temporale degli eventi, le relazioni di fase e potenzialmente la distribuzione delle ampiezze. Non si conservano necessariamente la curtosi o l’inviluppo.

[Wheat et al., IEEE Access (2024)](https://doi.org/10.1109/ACCESS.2024.3497716) mostrano la dipendenza dei risultati dalla divisione delle registrazioni. Qui una coppia è un controllo diagnostico e la sorgente della prova è esclusa dal relativo fit. Cambiare il solo punto di taglio nello stesso file non rende indipendente il banco. I fondi a fasi modificate non costituiscono nuove macchine o nuove misure reali.


## 5. Che cosa consiglierei di fare adesso

1. **Controllare la scelta della banda sul principale.** Confrontare quella attuale con una misura su più bande, motivate dalle risonanze e dalla risposta del sensore. Misurare in ciascuna la periodicità alla BPFO e alle armoniche, il contributo del solo fondo e la stabilità fra parti della finestra. Per il confronto diagnostico si dispone di Δ e r. La versione destinata al campo deve funzionare dalla sola misura più gli ingressi già disponibili. Evitare di scegliere a posteriori la banda che separa meglio questi otto esempi.
2. **Caratterizzare il sano a bassissima ampiezza.** Verificare quanto cambiano i residui con tolleranza del solutore, condizioni iniziali, eccitazioni del modello e acquisizione. Per definire quando una misura è utilizzabile servono rumore strumentale, sensibilità, fondo scala e montaggio reali. Qui non è stata imposta una soglia di ampiezza. Scambiare una misura inutilizzabile per «sano» potrebbe nascondere un guasto.
3. **Separare fondo di macchina e disturbo strumentale.** Documentare prima se si vuole rappresentare un 6205 sullo stesso banco oppure una macchina interferente indipendente. Per la prima ipotesi servono misure di sviluppo con velocità e percorso di trasmissione compatibili. Per la seconda, riportare esplicitamente giri e rapporto di ampiezza di entrambe le sorgenti. Le tre registrazioni HUST restano utili per misurare la robustezza. Per generalizzare servono altre registrazioni indipendenti di sviluppo.
4. **Verificare il costo di ogni correzione.** Prima di promuovere una variante elencare, per file e per ID, sani recuperati, nuovi falsi positivi, difetti recuperati e nuovi mancati, anche sopra 3,5 mm. Ricontrollare poi l’intera catena a tre uscite. Concordare il criterio di accettazione prima della prova indipendente. I test già analizzati in D101 non tornano ciechi. **NOVIC+ resta riservato al modello finale** e serve a verificare i sani. Non misura i guasti mancati.

Questi passi sono proposte da discutere. Il confronto non introduce un nuovo modello, una nuova soglia, una nuova legge del rumore o una correzione del segnale ufficiale.

## 6. Riproduzione

Dalla radice del progetto, con i MAT originali e i risultati intermedi di D101 (in particolare audit_principale, risposta_casi, casi_principale ed esiti_periodicita). In MATLAB eseguire nell’ordine seguente. Il primo comando di simulazione riusa le controparti sane già presenti e le verifica.

```matlab
setup_progetto
addpath('script/verifiche/verifica_v32')
simula_coppie_v32
estrai_coppie_v32
verifica_bande_v32
controlli_fondi_v32
```

Per le decisioni e la figura, nell’ambiente Python della v3 con NumPy, pandas, SciPy, scikit-learn e Matplotlib, usare i seguenti comandi.

```powershell
python -B ML/v3/verifica/rumore/coppie.py
python -B ML/v3/verifica/rumore/controlli_fondi.py
python -B ML/v3/verifica/rumore/spettri_coppie.py
```

Gli output numerici restano nella [cartella locale della verifica](../../dati/verifica_v32/coppie/), esterna alle tabelle ufficiali. I file grandi non sono inclusi nella storia Git. Il pacchetto di revisione D101 rimane una fotografia della fase precedente.

| Dati | File |
|---|---|
| Controparti sane e quattro componenti a 12 kHz | sani/*.mat, segnali_12k.mat |
| Parametri fisici, rapporti di ampiezza, spettri | verifica_fisica.csv, bande.csv, spettri_hust.csv |
| 208 righe, due stati × 13 condizioni × 8 macchine | feature_coppie.csv, predizioni.csv |
| Esiti per coppia e per condizione | esiti_coppie.csv, riepilogo.csv |
| Tre condizioni per i 3.522 ID | controlli_principale.csv, decisioni_principale.csv, effetto_fondi_principale.csv |

Codice isolato in [script/verifiche/verifica_v32](../../script/verifiche/verifica_v32/) e [ML/v3/verifica](../../ML/v3/verifica/). Dati originali di vibrazione HUST di Thuan e Hong, [Mendeley Data v3](https://data.mendeley.com/datasets/cbv7jyx4p9/3), licenza CC BY 4.0. In figura sono riportati spettri derivati e risultati di calcolo.
