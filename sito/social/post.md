# Post LinkedIn · bozza

Testo pronto da copiare, in inglese e in italiano. Pubblica tu, quando vuoi.

- Immagine: `social/linkedin-en.png` per il post in inglese, `social/linkedin-it.png` per quello in italiano (1080 × 1350).
- Link nel testo: https://bearing.lorenzopirini.com. Se il sottodominio sarà un altro, cambia `SITE_URL` in `sito/vite.config.ts` e rilancia `npm run social`.
- Quando incolli il testo su LinkedIn, scrivi @Sirio Trentin e scegli il suo profilo dalla lista, così viene taggato.
- I numeri arrivano dai file della v4: non vanno corretti a mano.

## English

How long is the damage inside a ball bearing, without opening the machine?

With Sirio Trentin I built a model that reads the length of a spall in the outer race of a 6205 bearing from vibration alone. It never saw a real length during training: it learned only from 3,000 simulated pits, from a physical model of the ball–race contact checked against Simscape.

On three bearings run to failure at UNSW Sydney:
• blind test on 51 recordings never opened before: 0.259 mm mean error. The bar we set in advance was 0.25 mm, so it did not pass, by 9 µm. We wrote that down too.
• every pit over 3.5 mm flagged (33 of 33), with false alarms on 2 of 18 smaller pits
• on the 6 rev/s recordings we used while developing it: 0.24 mm, against 1.16 mm for the previous version

What's left is mostly the worn edge around the pit: the ball feels it, the microscope doesn't always count it.

The whole story, with a 3D film and every recording to explore: https://bearing.lorenzopirini.com

#mechanicalengineering #machinelearning #conditionmonitoring #predictivemaintenance #bearings

## Italiano

Quanto è lungo il danno dentro un cuscinetto a sfere, senza aprire la macchina?

Con Sirio Trentin ho costruito un modello che legge la lunghezza di uno sfaldamento sulla pista esterna di un cuscinetto 6205 solo dalle vibrazioni. Durante l'allenamento non ha mai visto una lunghezza vera: ha imparato solo da 3.000 buche simulate, con un modello fisico del contatto sfera–pista confrontato con Simscape.

Su tre cuscinetti portati a rottura alla UNSW di Sydney:
• esame cieco su 51 registrazioni mai aperte prima: errore medio di 0,259 mm. La soglia fissata prima era 0,25 mm, quindi non è passato, per 9 µm. Abbiamo scritto anche questo.
• tutte le buche oltre 3,5 mm segnalate (33 su 33); falsi allarmi: 2 su 18 tra le più piccole
• sulle registrazioni a 6 giri/s, usate mentre lo sviluppavamo: 0,24 mm, contro 1,16 mm della versione precedente

Quello che resta viene soprattutto dal bordo consumato attorno alla buca: la sfera lo sente, il microscopio non sempre lo conta.

Tutta la storia, con un film in 3D e ogni registrazione da esplorare: https://bearing.lorenzopirini.com

#ingegneriameccanica #machinelearning #manutenzionepredittiva #cuscinetti #conditionmonitoring
