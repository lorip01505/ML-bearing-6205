%% params_feature.m
% Parametri dell'ESTRAZIONE DELLE FEATURE (Fase 3). Crea la struttura PF che
% si passa a script/estrai_feature.m. Decisioni: report/registro_decisioni.md,
% D40-D44. Per cambiare un parametro si cambia QUI, non dentro la funzione.
%
% Le frequenze caratteristiche NON si leggono da info del file (che contiene
% anche etichette): si ricalcolano qui dalla geometria del 6205 (D09), cosi'
% l'estrazione usa solo il segnale e la velocita' (nessuna fuga di etichette).

% Carico i parametri del guasto: servono n_b (numero di sfere), d_b
% (diametro sfera), D_p (diametro primitivo) e k_BPFO. params_guasto chiama
% a sua volta params_modello_sano.
params_guasto;

PF = struct();

%% Frequenze caratteristiche divise per fr (formule cinematiche, angolo di contatto 0)
% Si moltiplicano per fr = rpm/60 per avere la frequenza in Hz.
% BPFO = (n_b/2)*(1 - d_b/D_p)*fr : colpi sul difetto dell'anello ESTERNO
PF.k_BPFO = k_BPFO;                                   % 3,5848
% BPFI = (n_b/2)*(1 + d_b/D_p)*fr : difetto sull'anello INTERNO
PF.k_BPFI = n_b*0.5*(1 + d_b/D_p);                    % 5,4152 (solo per le verifiche)
% BSF = D_p/(2 d_b)*(1 - (d_b/D_p)^2)*fr : difetto su una SFERA
PF.k_BSF  = D_p/(2*d_b)*(1 - (d_b/D_p)^2);            % 2,3567 (solo per le verifiche)
% BPFI e BSF non vanno nella tabella: nel modello quei difetti non ci sono,
% quindi darebbero solo rumore. Servono come CONTROLLO: se la catena desse un
% picco anche li', il picco a BPFO non sarebbe credibile.

%% Inviluppo (D41): passa-banda fisso 1-5,5 kHz
% Contiene i quattro modi del supporto misurati in Fase 1 (2060, 2408, 3255,
% 3404 Hz) con margine, ed esclude 1x, BPFO e le loro armoniche basse.
% Il limite alto deve stare sotto Fs/2: 10 kHz per il dataset, 6 kHz per il
% CWRU (12 kHz) -> 5,5 kHz va bene per entrambi.
% Butterworth: butter(4, ...) = prototipo del 4 ordine -> 8 poli nel
% passa-banda; filtfilt annulla lo sfasamento (nessuno spostamento dei picchi).
% L'ordine e' una scelta di progetto (valore comune), non viene da una fonte.
% Alternativa migliore valutata e rimandata: banda scelta con il
% kurtogramma prova per prova (upgrade U04).
PF.banda_inv  = [1000 5500];           % [Hz]
PF.ordine_bw  = 4;                     % argomento n di butter

%% Armoniche di BPFO nello spettro d'inviluppo (D42)
% L'inviluppo di un treno di colpi non e' una sinusoide pura: ha righe a
% BPFO, 2*BPFO, 3*BPFO... Il loro rapporto dipende dalla forma del colpo.
PF.armoniche  = [1 2 3];

%% Bande di energia (D43): suddivisione della banda dell'inviluppo
% Passo di 1 kHz (scelta di progetto); l'ultima arriva a 5,5 kHz.
PF.bande = [1000 2000; 2000 3000; 3000 4000; 4000 5500];   % [Hz]
PF.nomi_bande = {'frac_1_2k', 'frac_2_3k', 'frac_3_4k', 'frac_4_5k5'};
% feature = potenza nella banda / potenza in 1-5,5 kHz (somma = 1)

%% Picchi dell'inviluppo (D44)
% distanza minima fra due picchi = meta' del periodo di BPFO: separa colpi
% consecutivi (distano 1/BPFO +- 1 %) senza contare due volte lo stesso colpo.
% Si tengono i K picchi piu' prominenti, K = numero di periodi di BPFO nel segnale.
PF.dist_min_picchi = 0.5;              % [periodi di BPFO]
