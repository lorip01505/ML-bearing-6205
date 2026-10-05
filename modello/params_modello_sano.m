%% params_modello_sano.m
% Parametri del modello Simscape Multibody "sano" (Fase 1).
% Viene eseguito automaticamente all'apertura di modello_sano.slx
% (callback PreLoadFcn) e dagli script build/run.
%
% Per cambiare condizione operativa in Fase 2 NON modificare questo file:
% usare Simulink.SimulationInput + setVariable (es. 'rpm', 'omega').
%
% Convenzione assi: z = asse dell'albero, y = verticale (gravita' lungo -y),
% x = orizzontale radiale.

%% Condizione operativa
rpm   = 1800;                 % velocita' albero [giri/min]
omega = rpm*2*pi/60;          % velocita' angolare [rad/s]  (1800 rpm -> 188.5 rad/s)
fr    = rpm/60;               % frequenza di rotazione [Hz]

%% Albero (acciaio, diametro = foro del SKF 6205)
% Geometria scelta perche' l'albero sia VERAMENTE rigido nella banda di
% interesse: con L = 140 mm e interasse 100 mm il primo modo della trave
% flessibile (FE) differisce di ~4 % da quello del modello rigido
% (script/verifica_albero_rigido.m). Con la geometria iniziale 250/200 mm
% l'errore era 37 % e l'ipotesi non era valida.
D_shaft   = 25e-3;            % diametro [m]
L_shaft   = 0.14;             % lunghezza [m]
rho_shaft = 7850;             % densita' acciaio [kg/m^3]
m_shaft   = rho_shaft*pi*(D_shaft/2)^2*L_shaft;   % ~0.54 kg (calcolata anche da Simscape)

%% Cuscinetti (SKF 6205) modellati come Bushing Joint
L_span = 0.10;                % distanza tra i due cuscinetti [m] (simmetrici rispetto al centro)

% Carico radiale di esercizio per cuscinetto (scelta documentata in
% report/documentazione/cuscinetto_SKF6205.md, par. 2.4):
% regola SKF "carico minimo 0,01 C" (catalogo 17000, p. 106): 0,01*14,8 kN = 148 N
F_load = 150;                 % carico radiale per cuscinetto [N]
F_ext  = 2*F_load - m_shaft*9.81;   % forza esterna costante sull'albero (verso -y) [N]
                                    % = carico totale meno il peso dell'albero

% Rigidezza radiale dalla teoria di Hertz (script/rigidezza_hertz_6205.m):
%   Fr = Z*Kn*Jr*delta^1.5   ->   k_rad = dFr/d(delta) = 1.5*(Z*Kn*Jr)^(2/3)*Fr^(1/3)
Kn_6205 = 8.757e9;            % costante di contatto del 6205 [N/m^1.5] (calcolata)
Z_sfere = 9;  Jr_0 = 0.2288;  % numero di sfere, integrale di carico (gioco nullo)
k_rad  = 1.5*(Z_sfere*Kn_6205*Jr_0)^(2/3)*F_load^(1/3);   % ~5.5e7 N/m
c_rad  = 500;                 % smorzamento radiale [N*s/m]: dentro (0,25-2,5)e-5*k (Friswell 2010)
k_ax   = 1e7;                 % rigidezza assiale [N/m]
c_ax   = 200;                 % smorzamento assiale [N*s/m]

%% Supporti dei cuscinetti (housing) con massa  -- decisione D16-D18
% Ogni cuscinetto sta in un supporto con massa, collegato al telaio da una
% molla + smorzatore (bulloni + telaio). L'accelerometro e' sul supporto A,
% come nella realta' (nel banco CWRU gli accelerometri sono sulla carcassa).
m_h    = 1.45;                % massa supporto [kg]: SKF SNL 505, sede per cuscinetti D = 52 mm
k_p    = 5e8;                 % rigidezza del montaggio (x, y, z) [N/m]: risonanza del supporto ~3 kHz
                              % (verifica: 2 bulloni M12, grip 30 mm -> ~1.2e9 N/m, telaio in serie)
zeta_p = 0.03;                % smorzamento del montaggio: giunti bullonati acciaio 3 % (US NRC)
c_p    = 2*zeta_p*sqrt(k_p*m_h);   % ~1600 N*s/m
L_hous = [0.07 0.06 0.03];    % dimensioni del blocco del supporto (solo grafica) [m]

%% Sbilanciamento residuo (albero "sano" ma reale)
% Grado di equilibratura ISO 21940-11: G2.5 (tipico per rotori di motori elettrici)
G_iso   = 2.5;                        % [mm/s]
e_per   = (G_iso*1e-3)/omega;         % eccentricita' ammessa [m]
U_res   = m_shaft*e_per;              % sbilanciamento residuo [kg*m]
r_unb   = 10e-3;                      % raggio a cui si pone la massa di sbilanciamento [m]
m_unb   = U_res/r_unb;                % massa puntiforme equivalente [kg]
F_unb   = U_res*omega^2;              % forza rotante attesa [N]

%% Gravita'
g_vec = [0 -9.81 0];          % [m/s^2]

%% Simulazione e acquisizione
Fs      = 20000;              % frequenza di campionamento del "sensore" [Hz] (CWRU: 12 kHz / 48 kHz) (D23)
Ts      = 1/Fs;
T_sim   = 2.2;                % durata simulazione [s]: 0,2 s di avvio scartati + 2 s salvati (D23)
T_trans = 0.2;                % transitorio iniziale da scartare [s]

%% Grandezze di controllo (solo informative)
k_tot  = 2*k_rad;
fn_rad = sqrt(k_tot/m_shaft)/(2*pi);          % frequenza naturale radiale (modo traslatorio) [Hz]
zeta   = (2*c_rad)/(2*sqrt(k_tot*m_shaft));   % smorzamento adimensionale
x_st   = 2*F_load/k_tot;                      % abbassamento statico nei cuscinetti (peso + carico esterno) [m]
x_st_h = F_load/k_p;                          % abbassamento statico del supporto [m]
f_bec  = sqrt(2*k_rad*(L_span/2)^2/(m_shaft*(L_shaft^2/12+D_shaft^2/16)))/(2*pi); % beccheggio, supporti rigidi [Hz]
% Modi con i supporti con massa (modello a 2 gdl per ciascuna famiglia di modi):
J_shaft = m_shaft*(L_shaft^2/12+D_shaft^2/16);  a_b = L_span/2;
f_sim  = sqrt(eig([2*k_rad -2*k_rad; -2*k_rad 2*k_rad+2*k_p], diag([m_shaft 2*m_h])))/(2*pi);            % traslazione (in fase)
f_anti = sqrt(eig([2*k_rad*a_b^2 -2*k_rad*a_b; -2*k_rad*a_b 2*k_rad+2*k_p], diag([J_shaft 2*m_h])))/(2*pi); % beccheggio
f_h    = sqrt(k_p/m_h)/(2*pi);                  % supporto da solo [Hz]
