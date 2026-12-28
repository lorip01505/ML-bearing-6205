# U17 · Contatto distribuito e dinamica della sfera

**Avanzamento v4, 28/12/2026.** La stima della lunghezza usa la forza ricavata dall’appoggio residuo della sfera. La buca ha larghezza trasversale e profondità proprie. Il modello rapido calcola l’equilibrio delle forze e ha un confronto con Simscape alle velocità studiate. Resta da verificare la dinamica della singola sfera quando il contatto si apre e si richiude, nella prova separata di U17. Per il profilo dei bordi vedi [U18](U18_bordo_consumato.md). Vedi [scelte V3, V4, V6 e V20](../../v4/SCELTE.md).

**Cosa.** Accoppiare alla macchina di prova la risposta del [contatto distribuito D105](../analisi_v32/contatto_sfera_17-12-2026.md) per un foro circolare e un solco con uguale estensione longitudinale. Conservare il riferimento D81.

**Perché è rimandato.** La sezione media della tesi non determina la forma trasversale nelle 36 misure. La correzione locale può modificare anche lo spostamento delle piste. Nello scenario con carico nullo occorre verificare la dinamica della sfera.

**Cosa cambierebbe.** Calcolo della forza a partire dalla superficie di appoggio residua, con confronto a geometria e carico noti prima di ogni modifica al dataset.

**Come si farebbe.** Precalcolare la risultante in funzione di posizione e compressione, verificare la compatibilità con il cuscinetto integro e implementare una copia dinamica. Quando si perde il contatto, valutare un modello di sfera con inerzia e contatti separati sulle due piste. Documentare la geometria del bordo prima di stimare pressioni locali o parametri d’urto.

**Come si verifica.** Equilibrio statico, forza nulla a contatto aperto, caso sano, convergenza di griglia e passo, bilancio energetico. Poi confrontare tempi, forza, vibrazione e singoli errori in mm. Usare geometrie indipendenti per verificare il trasferimento e dichiarare eventuali casi senza misura.

**Costi e rischi.** Si può iniziare con le prove D104 e pochi casi controllati. Tempi completi da misurare sul prototipo accoppiato. Rischi di doppio conteggio della cedevolezza, pressioni spurie agli spigoli e taratura su un solo profilo. Nessuna rigenerazione del dataset autorizzata da questa scheda.
