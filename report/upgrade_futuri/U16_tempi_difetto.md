# U16 · Misurare separatamente ingresso e uscita

**Avanzamento v4, 28/12/2026.** La stima v4 segue il ritmo delle sfere con il tachimetro, fa la media dei passaggi e misura larghezza al 20% e profondità del calo. La larghezza del calo medio usa due attraversamenti dello stesso livello. Resta aperto il riconoscimento separato dell’ingresso fisico e dell’impulso di uscita sul singolo passaggio previsto da U16. Per i difetti da 2 a 3 mm vedi [U19](U19_difetti_piccoli.md). Vedi [scelte V5, V9 e V11](../../v4/SCELTE.md).

**Avanzamento D104, 17/12/2026.** [Controllo meccanico](../analisi_v32/passaggio_sfera_17-12-2026.md) completato sulla macchina di riferimento e sul caso più rapido. I file passo1_L*.mat e passo2_L*.mat conservano t, h, q, u e ay al passo del solutore. Utilizzare gli eventi interi dopo l’avvio e tenere separati i valori imposti dai risultati ricostruiti. Rimane il confronto degli eventi individuati dal sensore con il riferimento, poi la verifica sperimentale. Il massimo assoluto della vibrazione può cambiare bordo anche senza rumore.

**Cosa.** Verificare se la durata fra risposta lenta all’ingresso e impulso di uscita segue la lunghezza meglio della larghezza a metà prominenza.

**Perché è rimandato.** [D103](../analisi_v32/bande_lunghezza_17-12-2026.md) evidenzia errori sistematici e un nuovo falso allarme se si adotta la sola banda larga. Va controllata l’identificazione degli eventi prima di cambiare il metodo.

**Cosa cambierebbe.** Una misura fisica indipendente dal punteggio di rilevamento, con indicazione dei passaggi non risolti.

**Come si farebbe.** Ricostruire i tempi dal profilo e dai parametri delle simulazioni conservate. Confrontare i due eventi con la risposta del supporto e, se disponibile, la perdita di carico. Controllare i ritardi introdotti dall’elaborazione, l’orientamento e l’ambiguità oltre mezzo passo. Valutare una serie mirata per carico e velocità UNSW solo se mancano i riferimenti necessari.

**Come si verifica.** Per singolo passaggio e singola macchina registrare errore sui tempi, errore in mm, copertura, falsi allarmi e allarmi mancati. Separare le sorgenti. Per dichiarare la precisione servono misure indipendenti di lunghezza.

**Costi e rischi.** Prima analisi sui MAT disponibili. Costo delle eventuali nuove simulazioni da dimensionare dopo aver verificato i segnali salvati. Il rischio è accoppiare due colpi di passaggi diversi o scambiare la risonanza per l’uscita.
