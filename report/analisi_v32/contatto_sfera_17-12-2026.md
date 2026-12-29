# Quanto appoggio rimane alla sfera quando attraversa il difetto?

17 dicembre 2026 · D105 · Studio meccanico separato dalla v3.2

**Risultato principale.** A parità di lunghezza, profondità e avvicinamento delle piste, il materiale rimasto ai lati della cavità può cambiare molto il carico della sfera. La v3.2 riceve solo lunghezza e profondità. Nelle prove qui sotto risponde in modo simile a un solco che occupa tutta la fascia di contatto. Il foro circolare iniziale del banco ha una geometria diversa. È un’ipotesi concreta da verificare per spiegare parte dello scarto sui difetti piccoli.

**Limite.** Le percentuali sono confronti fra modelli elastici. Non abbiamo misurato la forza su una singola sfera e non abbiamo dimostrato un miglioramento dell’errore in millimetri. Nessun parametro ufficiale adottato, nessuna nuova integrazione Simulink, nessuna taratura dell’AI. Usate le [tracce della verifica D104](passaggio_sfera_17-12-2026.md) e la tesi pubblica di Zhang.

![Foro circolare e solco con la stessa lunghezza](../figure/v32_contatto.png)

## 1. Il punto debole della rappresentazione attuale

Nel [profilo v3](../../script/comuni/profilo_difetto.m) la profondità disponibile sotto la sfera dipende dalla distanza dai due bordi lungo la pista e dal fondo. Nel [modello meccanico](../../modello/build_modello_v3.m) questo spazio riduce il carico secondo D81. Si tiene conto del raggio della sfera nel senso del rotolamento. **Mancano la larghezza trasversale, la posizione laterale e la distribuzione di pressione nell’impronta.** Anche il fattore casuale D82 modifica l’intero profilo longitudinale, senza descrivere la geometria laterale.

La [variante di §8.17](../../script/esperimenti/prova_colpo/profilo_difetto_arrotondato.m) tratta come piatta una porzione della sfera lunga quanto l’impronta sana nel verso del moto. È una prima approssimazione. Non ricalcola quanta pressione possano sostenere le porzioni integre quando la superficie di appoggio cambia. Un caso in cui ottiene un valore vicino a un foro non basta a confermarla.

### Verifica sulla pista sana

Ho usato le dimensioni, il modulo elastico e le ipotesi sulle gole del [calcolo Hertz del progetto](../../script/esperimenti/rigidezza_hertz_6205.m). Acciaio con E = 208 GPa e ν = 0,3. Diametro sfera 7,94004 mm, primitivo 39,0398 mm. Le conformità 0,52 e 0,53 sono valori tipici assunti nel progetto. Manca una misura delle gole della specifica unità sperimentale.

Con 10,5 kN sul cuscinetto, gioco nullo e distribuzione di carico D11, la sfera di riferimento porta Q₀ = 5.099 N. Ho risolto il contatto ellittico con integrali ellittici completi e l’ho confrontato con i valori approssimati del progetto. Per la teoria si vedano [Hamrock e Brewe, NASA](https://ntrs.nasa.gov/citations/19820034913) e il [capitolo sul contatto normale senza adesione](https://link.springer.com/chapter/10.1007/978-3-662-58709-6_2).

| Grandezza | Progetto | Calcolo con integrali ellittici |
|---|---:|---:|
| Lunghezza impronta nella direzione del moto | 0,653 mm | 0,652 mm |
| Larghezza trasversale impronta | circa 3,73 mm | 3,731 mm |
| Avvicinamento totale delle piste | 69,73 µm | 70,07 µm |
| Contributi interno ed esterno al totale ricalcolato | — | 34,13 + 35,94 µm |

Quindi l’impronta elastica può essere molto più larga di un foro da 0,5 o 1 mm. Il buon accordo fra i due calcoli sul sano verifica le formule a parità di ipotesi. La validità delle ipotesi su gioco, materiale, carico e geometria reale rimane separata.

## 2. Che cosa suggerisce la letteratura

| Lavoro | Indicazione per il progetto |
|---|---|
| [Moazen Ahmadi et al., 2015](https://www.sciencedirect.com/science/article/abs/pii/S0888327014002337) e [studio sperimentale del percorso, 2016](https://www.sciencedirect.com/science/article/pii/S0022460X15009931) | Conservare la dimensione finita dell’elemento volvente e controllare il rapporto tra traiettoria, carico e istanti osservati. |
| [Larizza et al., topografia e inclinazione dei bordi](https://journals.sagepub.com/doi/10.1177/1475921720963950) | Il profilo misurato consente di descrivere bordi diversi in ingresso e uscita. I risultati sono riferiti alle loro prove e non forniscono gli angoli del nostro 6205. |
| [Contatto istantaneo con difetti locali, MSSP 2023](https://www.sciencedirect.com/science/article/pii/S0888327023005083) | Ricalcolare il contatto nelle varie posizioni durante il passaggio è una direzione utile per descrivere come il carico si scarica e si ripristina. |
| [Kogan et al., interazione sfera–sfaldamento](https://link.springer.com/article/10.1007/s11071-016-3037-1) | Quando il contatto è intermittente, la traiettoria libera e la ripresa del contatto richiedono un modello dinamico. La sola frequenza propria della sfera a contatto chiuso, stimata in §8.17, non esclude il ruolo dell’inerzia durante una fase libera. |
| [Confronto fra semispazio e FEM su impronte troncate](https://www.mdpi.com/2075-4442/10/6/107) | La geometria dello spigolo e la deformazione plastica rendono delicato il calcolo locale. Per piccoli angoli i metodi concordano meglio. I picchi di pressione a spigolo vivo non sono una misura attendibile nel prototipo. |

### Dati UNSW e corrispondenza delle prove

La [tesi di H. Zhang, 2021](https://doi.org/10.26190/unsworks/1601), tabella 3-4 e figura 3-5(c), identifica come **prova 3 della tesi** il caso con foro iniziale da 1 mm, 10,5 kN, circa 350 mila cicli e sfaldamento finale di 6,7 mm. Questi dati corrispondono alla **prova 1 dell’articolo** [Zhang et al., MSSP 166, 108466](https://www.sciencedirect.com/science/article/abs/pii/S0888327021008116), figure 2–3 e descrizione delle prove. Non va attribuito al Test 3 della tabella v3.2. L’articolo specifica una profondità iniziale da elettroerosione di 0,1 mm. La stima efficace di 50 µm riguarda lo sfaldamento cresciuto e non descrive ogni cavità iniziale.

Ho digitalizzato la sola curva pubblicata nella [tesi di H. Zhang](https://doi.org/10.26190/unsworks/1601) (copia locale, non inclusa nella repository), pagina PDF 67, a partire dal raster della figura. È una profondità **media in una striscia** dopo sottrazione della curvatura. Le tacche degli assi forniscono circa 9 µm per pixel in direzione longitudinale e 1,08 µm per pixel in profondità. Su 813 colonne le due letture del tratto blu (baricentro e massimo cromatico) differiscono in media di 0,35 µm e al massimo di 4,25 µm. Il massimo letto è circa 153 µm. Questi scarti riguardano il metodo di lettura, non l’incertezza del calco o dello strumento. L’asse del grafico include anche margini di pista. Non coincide con la lunghezza esatta del difetto.

Attribuzione dei dati derivati — Hengcheng Zhang, *Tracking the severity of naturally developed spalls in rolling element bearings*, 2021, [DOI 10.26190/unsworks/1601](https://doi.org/10.26190/unsworks/1601), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Ho digitalizzato la curva, convertito le unità e svolto calcoli esplorativi. Non è stato redistribuito l’articolo editoriale.

## 3. Prototipo di calcolo distribuito

Ho realizzato un [calcolo numerico separato](../../ML/v3/verifica/contatto/contatto.py). La pista esterna è discretizzata su una griglia bidimensionale. Ogni cella può spingere e deformare le altre. Le celle che si separano trasmettono forza nulla. La pista interna resta integra e cede elasticamente in serie. La soluzione è quasi statica, senza massa della sfera, attrito, smorzamento locale, lubrificazione, deformazione plastica o urto di rientro. In questa versione manca la retroazione della nuova forza sulla macchina.

Il metodo usa la soluzione di Boussinesq integrata su celle rettangolari e un problema di minimizzazione vincolata, secondo l’impostazione dei [metodi di ottimizzazione per il contatto normale senza attrito](https://cse.lab.imtlucca.it/~bemporad/publications/papers/ijss-qpnnls.pdf). L’accoppiamento con la cedevolezza interna e le prove di sensibilità sono implementazioni esplorative del progetto.

- Per ogni posizione del centro, la separazione iniziale è g = x²/(2Rx) + y²/(2Ry) + profondità locale. La superficie sana è approssimata localmente da un paraboloide.
- La forza di ogni cella fᵢ è vincolata a essere positiva o nulla. La somma Q dà la risultante. A è la matrice di cedevolezza del semispazio, calcolata per convoluzione con riempimento di zeri. Il modulo ridotto è E* = E/[2(1−ν²)]. La deformazione interna è cᵢ Q^(2/3).
- A un avvicinamento totale imposto δ si minimizza ½ fᵀAf + (g−δ)ᵀf + ⅗ cᵢ Q^(5/3). Il gradiente è il gioco residuo. Nelle celle caricate deve annullarsi e in quelle scariche deve essere non negativo. I controlli scartano residui oltre 10⁻⁶ mm e contatti sul confine della griglia. La tolleranza è numerica.
- Il confronto centrale mantiene δ pari all’avvicinamento sano del carico indicato. La perdita vale 100·(1−Q/Q_sano) alla stessa δ. È la variazione su una sfera, non una perdita percentuale del carico esterno applicato al banco.

### Controlli di calcolo

Griglie di 60×80, 120×160 e 240×320 celle, lato longitudinale 40, 20 e 10 µm, trasversale 80, 40 e 20 µm. Prova indipendente sfera su piano con soluzione analitica di Hertz, errore sulla forza 0,015%. Pista sana a 10,5 kN, differenza sulla forza inferiore allo 0,02% alle tre risoluzioni. Se l’intera superficie viene abbassata di 50 µm, la frazione di carico rimanente è circa 15,33%, in accordo con (1−50/70,07)^(3/2).

**Limite sugli spigoli.** Per il foro da 1 mm a 10,5 kN, il massimo di pressione a bordo vivo passa da circa 11 a 17 e poi 27 GPa infittendo la griglia. È un segnale di concentrazione locale non risolta. Quei numeri non vanno usati per stimare danno, snervamento o durata. La risultante varia molto meno, ma la convergenza di una risultante in un modello semplificato non prova l’accuratezza del modello reale.

## 4. Quanto conta la larghezza

Ho confrontato una cavità circolare centrata e un solco che attraversa tutta l’impronta. La profondità massima è sempre 0,10 mm in questa tabella. A parità di lunghezza il modello attuale tratta le due forme allo stesso modo. Il bordo vivo è un gradino ideale. Per controllare la sensibilità ho usato anche una forma continua con profondità D·max(0,1−ρ²)², dove ρ è la distanza dal centro divisa per il raggio nel foro e la sola distanza longitudinale divisa per la semilunghezza nel solco. La seconda forma è una scelta matematica per il confronto, senza rivendicare la misura di un raggio di raccordo.

**Perdita di carico al centro, in percentuale del carico della sfera integra.** Griglia più fine.

| Carico sul cuscinetto | Lunghezza | Foro vivo | Solco vivo | Foro raccordato | Solco raccordato |
|---|---:|---:|---:|---:|---:|
| 10,5 kN | 0,5 mm | 0,81% | 14,14% | 0,70% | 12,47% |
| 10,5 kN | 1,0 mm | 5,99% | 51,33% | 5,07% | 43,76% |
| 7 kN | 0,5 mm | 1,22% | 18,36% | 1,07% | 16,40% |
| 7 kN | 1,0 mm | 8,04% | 64,49% | 6,99% | 56,61% |

In tutti i 24 confronti appaiati per carico, bordo, lunghezza e griglia il solco riduce maggiormente la risultante. Lo scarto massimo fra griglia intermedia e fine è 1,15 punti percentuali. Sono controlli numerici sugli stessi scenari, non 24 misure indipendenti.

Con il foro da 1 mm e profondità 0,1 mm a 10,5 kN, D81 alla compressione statica nominale prevede una perdita del 50,74% per entrambe le forme. La precedente variante piatta prevede il 6,72% per entrambe. Il calcolo distribuito a bordo vivo dà 5,99% e 51,33%. **Scegliere una delle due vecchie formule in base alla sola lunghezza rischia di favorire una geometria a spese dell’altra.** Nei due esempi a bordo vivo il fondo del foro è scarico, mentre la sfera continua a trasmettere forza attraverso la pista rimasta integra.

### Controllo con il movimento già calcolato in D104

Ho mantenuto il moto relativo già salvato al passo di 5 µs per un passaggio da 1 e uno da 2 mm. Per ciascuna posizione ho sommato il movimento rispetto all’equilibrio alla compressione sana del prototipo. Ho ricalcolato il rapporto fra risultante difettosa e integra allo stesso spostamento. Si usa qui la profondità di 50 µm di D104. La forma circolare è ipotetica e permette di isolare la larghezza. Punti ogni 0,04 mm, griglia intermedia.

| L imposta | Massima perdita relativa D81 rispetto a Q_lin | Solco esteso | Foro circolare |
|---|---:|---:|---:|
| 1 mm | 41,78% | 45,77% | 5,00% |
| 2 mm | 70,45% | 70,24% | 17,91% |

È un ricalcolo della legge di contatto lungo una traiettoria preesistente. Se la nuova forza venisse applicata in Simulink, anche il moto relativo cambierebbe. Le percentuali non si convertono direttamente in ampiezza della vibrazione e non sono una previsione dell’errore in mm.

## 5. Che cosa cambia usando il profilo pubblicato

![Profilo della tesi e due ipotesi per la larghezza](../figure/v32_profilo_contatto.png)

Ho fatto scorrere sulla pista il profilo ricostruito dalla figura della tesi. Il grafico non fornisce la topografia completa attraverso tutta l’impronta. Per evidenziare quanto conti il dato mancante ho confrontato due ipotesi, mantenendo la sezione longitudinale centrale identica.

1. **Profilo esteso trasversalmente.** La profondità letta è ripetuta lungo tutta la direzione laterale. Alla compressione sana di 10,5 kN la risultante arriva a zero in due zone del grafico. Quattro posizioni campionate sulla griglia intermedia, vicino a 3,7 e 5,9 mm. Lo scarto massimo tra le due risoluzioni della scansione è 0,56 punti percentuali sulle posizioni comuni e quello fra i due metodi di lettura della curva è 0,55 punti sulla griglia più grossolana.
2. **Profilo stretto con fianchi raccordati.** Profondità moltiplicata trasversalmente per max(0,1−(2y/W)²)². W = 1 mm è un esempio basato sul diametro iniziale del foro. **La larghezza finale non è nota da questa sezione.** Il carico minimo risulta circa il 93,4% di quello sano. Lo scarto fra griglie è inferiore a 0,12 punti percentuali.

Questi scenari non sono una forchetta di confidenza. Un carico nullo nel modello quasi statico indica che alla distanza imposta le superfici non si sostengono più. La durata del distacco e l’urto al rientro richiedono un’equazione del moto. Non è dimostrato che ci sia stato un distacco sul banco. Anche l’orientamento della curva nel verso reale del moto va stabilito prima di interpretare i tempi.

## 6. Come proseguire senza rifare tutte le simulazioni

**La prima scelta da discutere riguarda la geometria disponibile.** Per le prove iniziali con foro da elettroerosione si hanno diametro e profondità nominali. Per lo sfaldamento cresciuto servono contorno trasversale, profondità e posizione rispetto alla traccia delle sfere. La tesi mostra una mappa parziale e una sezione media. Non ho trovato nel progetto la serie completa delle mappe numeriche per le 36 misure. Una sezione non identifica la superficie. In mancanza di queste mappe conviene mantenere scenari distinti e dichiarare l’incertezza della stima.

Proposta per [U17](../upgrade_futuri/U17_contatto_distribuito.md), da valutare prima di cambiare il modello ufficiale.

1. Verificare su banco virtuale il caso iniziale circolare e il confronto con un solco, mantenendo anche il riferimento v3.2. Precalcolare per posizione e compressione una tabella della differenza fra forza sana e difettosa. Mantenere coerente la parte già contenuta nella rigidezza globale. Controllare equilibrio, segno, limite per difetto nullo, energia e assenza di doppio conteggio della cedevolezza interna.
2. Se il contatto rimane chiuso, verificare la tabella con retroazione nella copia dinamica. Se si apre, modellare separatamente i due contatti unilaterali e il moto della sfera durante il distacco. Per urto, smorzamento e plastificazione occorrono dati o un confronto sperimentale indipendente. Una verifica FEM locale su geometria nota è più difendibile dei picchi sui gradini ideali.
3. Controllare prima le forze e le tempistiche. Poi confrontare la vibrazione sul supporto, il carico della cella e la lunghezza, anche nei casi che peggiorano. Tenere separati i dati usati per sviluppare il modello. Nessun uso di NOVIC+ per ricostruire il danno. Queste prove non sostituiscono la verifica del rilevatore finale sui sani.

## 7. Replica

Dalla radice del progetto usare i MAT D104, la tesi pubblica già presente e Python con NumPy, pandas, SciPy, PyMuPDF e Matplotlib. Il [solutore](../../ML/v3/verifica/contatto/contatto.py) è importato dagli script. I controlli usano gli ingressi salvati di D104, senza modifiche alla pipeline ML.

```powershell
python -B ML/v3/verifica/contatto/profilo_zhang.py
python -B ML/v3/verifica/contatto/prova_contatto.py
python -B ML/v3/verifica/contatto/forme_contatto.py
python -B ML/v3/verifica/contatto/moto_contatto.py
python -B ML/v3/verifica/contatto/verifica_contatto.py
python -B ML/v3/verifica/contatto/figura_contatto.py
```

[File numerici locali](../../dati/verifica_v32/contatto/) · [Controlli di riferimento](../../dati/verifica_v32/contatto/controlli.csv) · [Confronti di forma](../../dati/verifica_v32/contatto/forme.csv) · [Movimento D104](../../dati/verifica_v32/contatto/moto_D104.csv) · [Profilo digitalizzato](../../dati/verifica_v32/contatto/profilo_zhang.csv). I dati locali sono separati dalle tabelle e dai risultati ufficiali.
