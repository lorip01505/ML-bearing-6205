# Rilevatore v3.2

Il rilevatore che dice se il cuscinetto è **sano** o ha un **difetto**, in Python. Per questo compito è ancora il riferimento. La parte sulla lunghezza del difetto è storica: l'ha sostituita la [v4](../../v4/README.md).

| Prova | Risultato |
|---|---|
| Prove simulate mai viste | Accuratezza bilanciata 96,9 % su 1.050 prove |
| CWRU, da 0 a 3 hp | 4/4 sani e 16/16 difetti da 0,007″ e 0,021″ riconosciuti |
| UNSW | 326/326 registrazioni con difetto riconosciute |

## Da leggere

- [LEGGIMI.md](LEGGIMI.md): la guida completa, con ingressi, modelli, uso e note di trasparenza.
- [verifica/PROTOCOLLO.md](verifica/PROTOCOLLO.md): il protocollo delle verifiche separate (D101).

## File

| File o cartella | Che cosa contiene |
|---|---|
| `esegui_v3.py` | Allena e valuta i modelli |
| `test_cieco_cwru.py` | Il test cieco sui record CWRU da 1 a 3 hp |
| `dati.py`, `percorsi_v32.py`, `ingressi_v32.sha256` | Lettura delle tabelle, percorsi e impronte delle 8 tabelle d'ingresso |
| `risultati/` | Metriche, tabelle e modello allenato (`modello_finale.joblib`) |
| `verifica/` | Le verifiche separate: precarico, contatto, lunghezza, rumore |

I comandi sono in [report/riprodurre.md](../../report/riprodurre.md#2-rilevatore-v32). Le tabelle d'ingresso sono nella release `dati-v3.2`: vedi [dati/README.md](../../dati/README.md).
