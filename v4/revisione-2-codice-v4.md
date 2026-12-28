# Seconda revisione del codice della v4

*Testo dell'altra AI, incollato da Lorenzo il 28/12/2026. Il link al file era un percorso del suo PC: l'ho sostituito con il percorso nella cartella `v4`.*

Ho trovato un errore bloccante. Il risultato numerico dell’esame è confermato.

- Errore vero: `fisica/tabella_contatto.py`, riga 155. La chiamata Windows SetPriorityClass usa ctypes senza dichiarare i tipi dell’handle. Riproduzione: python -B v4/ml/controlli.py. Dopo il primo controllo compare WinError 0xc0000008, seguito da BrokenProcessPool. Dichiarando i tipi corretti solo in memoria, la chiamata riesce.
- Test eseguiti: passano i controlli 1, 3 e 6; anche 2 e 4 passano eseguiti separatamente con thread. Il controllo 5 resta non verificato. Il comando ufficiale non termina con «Tutti e sei a posto».
- Ricalcolo indipendente: interpolando le misure di dimensioni_corrette.csv e confrontandole con le stime delle righe voto, ottengo 0,259213 mm su 51 registrazioni. Confermati 33/33 allarmi, 2/18 falsi allarmi e copertura 42/51.
- Documentazione: i numeri del LEGGIMI presenti nei due JSON coincidono, agli arrotondamenti dichiarati. Confermati anche risultati per velocità e cuscinetto. Gli altri numeri del LEGGIMI non sono tutti verificabili attraverso questi due riepiloghi. L’impronta del codice coincide con quella dell’esame.

Dubbi e limiti: il secondo revisore non ha trovato altri errori nelle correzioni V17, V18, V19, V21 e V22. Questo non certifica il superamento dei criteri scientifici: l’esame resta correttamente dichiarato non passato, perché supera 0,25 mm.

Nessun file modificato; NOVIC+ e KAIST non aperti; --apri non eseguito. Occorre risolvere il blocco Windows e completare il comando ufficiale.

fermarsi

## Che cosa ne è stato fatto

Errore confermato e corretto: V23 in [SCELTE.md](SCELTE.md).
