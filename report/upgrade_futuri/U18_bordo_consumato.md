# U18 · Misurare il bordo consumato

**Cosa.** Misurare la fascia usurata attorno al difetto lungo la direzione di rotolamento e di traverso alla pista. Distinguere il bordo iniziale, quello finale e la parte dove manca materiale.

**Perché è rimandato.** Le foto già analizzate danno un intervallo plausibile per il bordo ma manca il profilo dei due bordi per le prove usate nella stima. Nel simulato, con il bordo noto, il MAE scende da 0,247 a 0,063 mm. Il calcolo tratta il bordo come un allungamento della buca, quindi il calo da solo non distingue i due contributi in quel modello. Vedi le [letture dalle foto](../../v4/risultati/bordo_dalle_foto.csv) e il [confronto simulato](../../v4/risultati/limite.csv).

**Cosa cambierebbe.** Una misura del profilo renderebbe verificabile quanto il bordo contribuisce alla lunghezza letta al microscopio e al tratto su cui la sfera perde appoggio. Potrebbe migliorare le ipotesi usate nel simulatore.

**Come si farebbe.** A ogni fermo programmato, acquisire profili con scala e orientamento noti su più tracce attraverso la pista. Registrare carico e giri. Abbinare il profilo all’ultima registrazione prima dello smontaggio. Separare le letture della parte rotta e della fascia consumata e riportare la loro incertezza.

**Come si verifica.** Sulle stesse geometrie, confrontare simulazioni con e senza il profilo del bordo e misurare larghezza e profondità dei cali. Confrontare errore in mm e allarmi con la v4 sugli stessi casi. Tenere nuovi cuscinetti da parte per il controllo finale. Riportare quanto cambia il risultato ripetendo la misura del bordo.

**Costi e rischi.** Servono accesso a un banco e strumentazione per misurare i profili. Il costo dipende da quanti fermi e quante tracce sono necessari. Una pulizia o uno smontaggio possono cambiare il bordo dopo la registrazione. Scala, allineamento e ripetibilità vanno documentati.
