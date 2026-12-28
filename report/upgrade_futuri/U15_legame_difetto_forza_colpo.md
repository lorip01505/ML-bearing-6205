# U15 — Legame più realistico fra larghezza del difetto e forza del colpo

*Valutato il 17/11/2026 e rimandato. Nasce dalla verifica sul CWRU (note tecniche Fase 4 §8–§9, D60; `report/limiti_del_modello.md` §L12).*

## Cosa

Oggi l'ampiezza del colpo è s·Q_max (D31): proporzionale alla larghezza del difetto. Di conseguenza nel modello l'rms cresce da 5,5 a 20 m/s² passando da s = 0,33 a s = 1 (1800 rpm), e la rete allenata sul modello lega la severità soprattutto all'ampiezza. Sul banco CWRU questo legame non c'è (rms 6,5 / 1,0 / 5,7 m/s² per 0,18 / 0,36 / 0,53 mm), e i difetti grandi vengono sottostimati. L'upgrade sostituirebbe D31 con una legge fra **geometria del difetto** e forza del colpo presa da una fonte.

## Perché è rimandato

- **Manca una fonte** per una legge diversa; inventarla violerebbe la regola "nessun numero inventato".
- **Non si può tarare sul CWRU**: tre difetti, ampiezze non in ordine di grandezza, e due registrazioni dello stesso difetto molto diverse fra loro (0,18 mm: rms 6,5 e 12,2 m/s²).
- **Costo alto**: si rigenerano tutti i dataset (principale, test, carichi) e si rifanno feature, verifiche e modelli.
- Anche con una legge migliore resterebbe la variabilità fra registrazioni (L12, causa 2), che limita la stima della severità sul reale indipendentemente dal modello.

## Come si farebbe

1. Cercare in letteratura modelli dinamici del difetto localizzato che legano la forza del colpo alla geometria (larghezza, profondità, raggio della sfera), per esempio attraverso la profondità a cui la sfera "cade" nel difetto. Per un difetto più stretto della sfera, la geometria dà una profondità di caduta h = r − √(r² − (w/2)²) ≈ w²/(8r) (freccia dell'arco), che cresce con il quadrato della larghezza e si ferma alla profondità del difetto: va verificato su una fonte come questa grandezza entri nella forza.
2. Sostituire D31 in `modello/params_guasto.m` e `script/storico/genera_impulsi_guasto.m`, registrando la nuova decisione con fonte.
3. Rigenerare i dataset e rifare la catena (`verifica_regressione_feature` non basta, perché i dati cambiano).

## Come si verifica

- Sul simulato: stesso protocollo della Fase 4.
- Sul reale: test cieco CWRU a 1–3 hp (A09), confrontando la sottostima dei difetti grandi prima e dopo. Meglio ancora un dataset con la dimensione del difetto misurata e più livelli (`report/storico/ricerca_dataset_reali.md`).

## Costi e rischi

Giorni di lavoro, più ore di simulazione. Rischio principale: una legge nuova senza dati per verificarla sposta il problema invece di risolverlo. Da fare solo se si trova una fonte affidabile.

## Collegamenti

D29–D31; `report/limiti_del_modello.md` §L12; note tecniche Fase 4 §8.6 e §9; U14.
