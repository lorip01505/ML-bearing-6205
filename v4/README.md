# v4 · Quanto è lungo il difetto?

La versione finale del progetto. Il machine learning impara **solo da difetti simulati**, poi misura quelli **veri** del banco UNSW.

**Esame finale, su registrazioni mai viste: errore medio 0,259 mm. La soglia era 0,25 mm, quindi non è passato.** Allarmi riconosciuti 33 su 33, falsi allarmi 2 su 18.

![Esame finale della v4: ogni stima accanto alla misura al microscopio](risultati/esame_finale.png)

## Da leggere

| Documento | Che cosa contiene |
|---|---|
| [LEGGIMI.md](LEGGIMI.md) | La guida completa: risultati, come funziona, controlli, limiti e comandi |
| [CRITERI.md](CRITERI.md) | Obiettivi e regole dell'esame cieco, scritti prima di aprire i dati |
| [SCELTE.md](SCELTE.md) | Ogni scelta del metodo, da V1 a V23, con fonti e alternative scartate |
| [Prima revisione del codice](revisione-codice-v4.md) · [seconda revisione](revisione-2-codice-v4.md) | Le due revisioni del codice. Le correzioni sono in SCELTE.md |

## Cartelle

| Cartella | Contenuto |
|---|---|
| `riferimento/` | Il righello: le misure al microscopio abbinate ai fermi del banco, e il profilo della buca vera |
| `fisica/` | Contatto sfera–pista che tiene conto della larghezza del difetto, modello rapido e controlli |
| `misure/` | Dal segnale alle due misure del calo, uguale per simulato e banco |
| `ml/` | Prove simulate, allenamento, verifica, robustezza, controlli, figure ed esame finale |
| `simscape/` | Il modello Simscape della v4 e il confronto con il modello rapido |
| `risultati/` | Tabelle e figure |
| `prova_buche_vere/` | Prova separata con buche copiate dalle foto, non adottata |

## Impronta del codice

L'impronta `3c0d0eb590b07129` comprende tutti i file `.py` di questa cartella, la tabella di contatto (`fisica/tabella_contatto.npz`) e il righello (`riferimento/dimensioni_corrette.csv`). È registrata nella [replica dell'esame](risultati/replica_esame.json): se cambia anche uno solo di questi file, la replica va rifatta.

I comandi sono nella [guida, «Rifare tutto»](LEGGIMI.md#rifare-tutto) e in [report/riprodurre.md](../report/riprodurre.md).
