%% params_guasto.m
% Parametri del GUASTO sull'anello esterno (Fase 2) + tutti i parametri del
% modello sano. Eseguito all'apertura di modello_guasto.slx (PreLoadFcn) e
% dagli script della Fase 2.
%
% Per cambiare prova (severita', velocita', seed) NON modificare questo file:
% usare script/simula_prova_guasto.m, che genera il treno di impulsi e lo passa
% al modello con Simulink.SimulationInput + setVariable.
%
% Decisioni: report/registro_decisioni.md, D28-D37.

params_modello_sano;          % tutti i parametri del sistema sano (Fase 1)

%% Geometria interna del 6205 (CWRU, D09) -> cinematica del difetto
n_b    = 9;                   % numero di sfere
d_b    = 0.3126*25.4e-3;      % diametro sfera [m]      (7,94 mm)
D_p    = 1.537*25.4e-3;       % diametro primitivo [m]  (39,04 mm)
r_pista_est = (D_p + d_b)/2;  % raggio della pista esterna (fondo gola) [m] = 23,49 mm
k_FTF  = 0.5*(1 - d_b/D_p);   % frequenza della gabbia / fr  (= 0,3983)
k_BPFO = n_b*k_FTF;           % BPFO / fr                    (= 3,5848)

%% Severita' = larghezza del difetto (D29)
% severity = w / w_max,  w_max = 0,021" = 0,533 mm (difetto piu' grande del CWRU)
% CWRU: 0,007" -> s = 0,33 ; 0,014" -> s = 0,67 ; 0,021" -> s = 1
w_max = 0.021*25.4e-3;        % [m]

%% Ampiezza del colpo (D31): F = s * Q_max
% Q_max = carico sulla sfera piu' caricata (Stribeck, gioco nullo, stessa
% ipotesi della rigidezza di Hertz D11): Q_max = F_load/(Z*Jr) = 4,37*F_load/Z
Q_max = F_load/(Z_sfere*Jr_0);        % [N]  (~72,8 N)

%% Variabilita' da colpo a colpo
% Jitter dell'intervallo tra i colpi (D32): 1 % (Randall & Antoni 2011: 1-2 %)
% (verifica: sul file CWRU 130.mat, OR007@6, l'intervallo varia dell'1,4 %)
jitter_std = 0.01;
% Variazione casuale dell'ampiezza di ogni colpo (D33), MISURATA sul file CWRU
% 130.mat (OR007@6, 1796 rpm): deviazione standard dei picchi d'inviluppo
% dopo aver tolto la modulazione periodica a 1x -> 13,7 %.
% Distribuzione gaussiana, troncata a +-3 sigma.
amp_std    = 0.137;
amp_tronca = 3;
% Modulazione periodica a 1x misurata sul CWRU (21,7 %): NON inclusa.
% Decisione A02 chiusa il 06/10/2026 con D39: nel modello manca la causa
% fisica (lo sbilanciamento G2.5 fa variare il carico solo dello 0,2 %) e il
% difetto sull'anello esterno con carico stazionario non e' modulato a 1x.
% Parametro previsto ma spento: per la prova di robustezza della Fase 5
% (upgrade U03) si pone m_1x = 0.217 su prove extra, senza toccare il dataset.
m_1x = 0;

%% Forma dell'impulso (D28): semi-sinusoide, durata = w / v (D30)
% v = velocita' del punto di contatto sulla pista esterna = 2*pi*FTF*r_pista_est
dt_tab = 2e-6;                % passo con cui si descrive ogni semi-sinusoide nella tabella [s]

%% Solutore del modello con guasto (D37)
% Passo FISSO, Runge-Kutta esplicito del 4 ordine (ode4), h = 5 us.
% Con il passo variabile (daessc, AbsTol 1e-12) il controllo dell'errore
% stringe i passi attorno a ogni colpo: ~10 min per prova. Con ode4 a 5 us:
% 25-30 s per prova (50-70 s la prima di un processo, per la compilazione),
% stesso risultato (rms entro 0,01 %, impulso entro 0,01 %).
% Stabilita': modo piu' alto 3,4 kHz -> omega*h = 0,11 (limite RK4 ~2,8).
% Impulso piu' corto della griglia D35 (s = 0,2 a 3000 rpm, 36 us): 7 passi.
% Impulso piu' corto in assoluto (D50/D51: s = 0,1 a 4000 rpm, 13,6 us): 2,7 passi;
% verificato contro un passo di 1 us, feature entro 0,08 %
% (script/verifica_passo_colpi_corti.m, note tecniche Fase 3, par. 11).
solver_g = 'ode4';
h_g      = 5e-6;              % passo fisso [s] (Ts = 50 us = 10 passi)

%% Rumore di misura (D36), aggiunto DOPO la simulazione (D27)
% rms del segnale drive-end del CWRU con cuscinetto SANO (97-100.mat, 0-3 hp):
% 0,0664 g (0,0631-0,0727) -> 0,652 m/s^2, dati trattati in g come in letteratura.
% Kurtosis del fondo 2,76-2,96 (gaussiano = 3): rumore bianco gaussiano.
% Nota sui decimali: il valore usato qui e' 0,0664*9,81 = 0,6514 m/s^2 (media
% arrotondata a 0,0664 g). Nei documenti compare 0,652: e' la media non
% arrotondata (0,06642 g = 0,6516 m/s^2). Differenza 0,03 %, ininfluente; il
% valore esatto di ogni prova e' salvato in info.sigma_rumore.
sigma_rumore = 0.0664*9.81;   % [m/s^2]

%% Classi (D34)
soglia_lieve_grave = 0.5;     % sano: s = 0 ; lieve: 0 < s <= 0,5 ; grave: s > 0,5

%% Tabella di forza di default (nessun guasto) per aprire il modello
F_guasto_tab = [0 0; T_sim 0];
