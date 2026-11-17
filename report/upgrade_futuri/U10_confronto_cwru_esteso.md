# U10 — Confronto più ampio con il CWRU

*Valutato il 13/10/2026 come ampliamento della Fase 3 — rimandato per scelta dell'utente ("per ora no ampliamenti"). Proposta originale: `planning/piano_finale_progetto.md` §5.1.*

*Aggiornamento 17/11/2026: i file dell'anello esterno a ore 6 sono stati scaricati in `dati/cwru_esteso/` (12 kHz: 131–133, 198–200, 235–237; 48 kHz: 135–138, 201–204, 238–241; elenco e regola d'uso nel `LEGGIMI.md` della cartella). **Non** sono stati ancora analizzati: servono come test cieco per la verifica sim-to-real (A09), quindi il confronto descritto qui va fatto solo dopo aver congelato il metodo. Attenzione: i sani 97–100 e i file 135–241 a 48 kHz vanno letti con Fs = 48 kHz, non 12 kHz.*

## Cosa

Applicare la catena delle feature a tutti i file CWRU con difetto sull'anello esterno (tre dimensioni del difetto, quattro carichi, varie posizioni) e confrontarne i valori con quelli del modello.

## Perché è rimandato

Scelta dell'utente del 13/10/2026: la Fase 3 si chiude senza ampliamenti. Motivo per farlo in futuro: Oggi il confronto usa 4 file (97, 130, 197, 234). A parità di difetto l'ampiezza relativa a BPFO del CWRU è ~10 volte più bassa del modello: va misurato su più casi prima di provare il classificatore su dati reali.

## Come si farebbe

Scaricare i file da MATLAB con `websave` (vedi STATO_PROGETTO §6), lanciare `estrai_feature.m` con la frequenza di campionamento di ogni file (12 o 48 kHz), tabella dei valori per difetto e carico.

## Come si verifica

Intervalli delle feature reali contro quelli del modello; eventuale prova del classificatore addestrato sul modello (atteso: inaffidabile, vedi piano finale §2).

## Costi e rischi

Mezza giornata. Da verificare in Smith & Randall 2015 quali file sono diagnosticabili.
