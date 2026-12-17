function P = parametri_v3(varargin)
%PARAMETRI_V3  Parametri del modello v3 (risimulazione, D78) come STRUTTURA.
%
%   P = parametri_v3                       % valori nominali (macchina di riferimento)
%   P = parametri_v3('F_load',5000, ...)   % cambia uno o piu' parametri primari
%   P = parametri_v3(P0)                   % ricalcola le grandezze derivate di P0
%
% PERCHE' UNA FUNZIONE (D78)
%   Fino a dati-v2 i parametri erano script (params_*.m) che creavano variabili sciolte
%   nello spazio di lavoro (Fs, rpm, ...): il 17/11 una di queste ha sovrascritto la Fs
%   giusta senza nessun errore. Qui ogni grandezza sta in un campo di P e le grandezze
%   DERIVATE (k_rad, c_rad, c_p, Q_max, ...) sono SEMPRE ricalcolate dai primari: cambiando
%   k_p o il carico non si puo' dimenticare di aggiornare lo smorzamento o la rigidezza.
%   Il modello modello_v3.slx legge solo campi di P (setVariable('P', P)).
%
% PARAMETRI PRIMARI (si possono cambiare)        nominale   fonte / decisione
%   rpm        velocita' dell'albero [giri/min]     1800     D35 (riferimento)
%   F_load     carico radiale per cuscinetto [N]     150     D10 (0,01*C); range D80
%   c_coef     smorzamento del cuscinetto / k [s]  9.1e-6    Friswell 2010: (0,25-2,5)e-5 s (D12, N3);
%                                                            nominale = 500/5,48e7 (valore di D12)
%   m_h        massa del supporto [kg]              1.45     D16 (SNL 505); range D80
%   k_p        rigidezza del montaggio [N/m]         5e8     D17; range D80 (copertura delle risonanze)
%   zeta_p     smorzamento del montaggio [-]        0.03     D18 (2-5 %)
%   G_iso      grado di equilibratura [mm/s]         2.5     D07 (ISO 21940-11)
%   cfg        configurazione di carico (D85)          0     0 = carico sull'albero, supporto A fisso
%                                                            al telaio (come CWRU e dati-v2);
%                                                            1 = supporto A flottante caricato da una
%                                                            biella, albero tenuto da due cuscinetti
%                                                            di sostegno B e C (come UNSW, PRONOSTIA)
%   k_carico   rigidezza del sistema di carico [N/m]  3.9e7  solo cfg 1: misurata su UNSW (3,2-4,3e7,
%                                                            script/rigidezza_carico_unsw.m)
%   k_sup      rigidezza dei cuscinetti di sostegno   5e8    solo cfg 1: ordine di grandezza (D85)
%              B e C [N/m]
%
% COSTANTI (geometria e materiale: non si sorteggiano)
%   albero D13, geometria interna del 6205 D09, costante di contatto Kn (Hertz, D11),
%   solutore D37, campionamento interno D74.

    P = nominali();
    if nargin == 1 && isstruct(varargin{1})
        Q = varargin{1};  f = fieldnames(Q);
        for i = 1:numel(f), P.(f{i}) = Q.(f{i}); end
    else
        assert(mod(numel(varargin),2) == 0, 'parametri_v3: coppie nome/valore');
        for i = 1:2:numel(varargin)
            assert(isfield(P, varargin{i}), 'parametri_v3: parametro sconosciuto %s', varargin{i});
            P.(varargin{i}) = varargin{i+1};
        end
    end
    P = derivati(P);
end

function P = nominali()
    %% Condizione operativa e struttura (primari)
    P.rpm    = 1800;
    P.F_load = 150;
    P.c_coef = 500/5.4805e7;      % = 9,12e-6 s: riproduce c_rad = 500 N*s/m a 150 N (D12)
    P.m_h    = 1.45;
    P.k_p    = 5e8;
    P.zeta_p = 0.03;
    P.G_iso  = 2.5;
    P.cfg      = 0;
    P.k_carico = 3.9e7;
    P.k_sup    = 5e8;

    %% Albero (D13) e montaggio
    P.D_shaft = 25e-3;  P.L_shaft = 0.14;  P.rho_shaft = 7850;  P.L_span = 0.10;
    P.k_ax = 1e7;  P.c_ax = 200;               % assiali: ininfluenti (D38)
    P.r_unb = 10e-3;                           % raggio della massa di sbilanciamento [m]
    P.L_hous = [0.07 0.06 0.03];               % solo grafica [m]
    P.g_vec = [0 -9.81 0];

    %% Cuscinetto SKF 6205, geometria CWRU = Nachi 6205 di UNSW (D09)
    P.n_b = 9;                                 % sfere
    P.d_b = 0.3126*25.4e-3;                    % diametro sfera [m] (7,94 mm)
    P.D_p = 1.537*25.4e-3;                     % diametro primitivo [m] (39,04 mm)
    P.Kn  = 8.757e9;                           % costante di contatto [N/m^1.5] (rigidezza_hertz_6205.m)
    P.Jr  = 0.2288;                            % integrale di Sjovall, gioco nullo (D11)

    %% Solutore e campionamento interno (D37, D74)
    P.h     = 5e-6;                            % passo fisso ode4 [s]
    P.Ts_out = 5e-6;                           % uscita del modello al passo del solutore (D74)
    P.T_trans = 0.2;                           % avvio scartato [s]
    P.T_rec   = 2.0;                           % durata registrata [s]
end

function P = derivati(P)
    %% Grandezze derivate: SEMPRE ricalcolate dai primari
    P.omega  = P.rpm*2*pi/60;
    P.fr     = P.rpm/60;
    P.T_sim  = P.T_trans + P.T_rec;
    P.m_shaft = P.rho_shaft*pi*(P.D_shaft/2)^2*P.L_shaft;
    if P.cfg == 0
        P.F_ext  = 2*P.F_load - P.m_shaft*9.81;                     % forza sull'albero (-y)
    else
        P.F_ext  = 0;                                               % il carico va sul supporto A
    end
    % Hertz + Stribeck, gioco nullo (D11, D31): rigidezza radiale tangente e sfera piu' caricata
    P.k_rad  = 1.5*(P.n_b*P.Kn*P.Jr)^(2/3)*P.F_load^(1/3);
    P.c_rad  = P.c_coef*P.k_rad;                                    % Friswell: c proporzionale a k (N3)
    P.Q_max  = P.F_load/(P.n_b*P.Jr);                               % carico della sfera a ore 6 [N]
    P.delta_b0 = (P.Q_max/P.Kn)^(2/3);                              % suo avvicinamento elastico [m]
    P.u_stat = P.F_load/P.k_rad;                                    % abbassamento statico nel Bushing (lineare) [m]
    % montaggio
    P.c_p    = 2*P.zeta_p*sqrt(P.k_p*P.m_h);
    P.f_h    = sqrt(P.k_p/P.m_h)/(2*pi);                            % supporto da solo [Hz]
    % configurazione di carico (D85)
    if P.cfg == 0
        P.k_pA = P.k_p;  P.c_pA = P.c_p;                            % supporto A fissato come B
        P.k_rad_B = P.k_rad;  P.c_rad_B = P.c_rad;                  % B uguale ad A
        P.k_C = 0;  P.c_C = 0;                                      % nessun terzo cuscinetto
        P.F_house = 0;
    else
        P.k_pA = P.k_carico;  P.c_pA = 2*P.zeta_p*sqrt(P.k_carico*P.m_h);   % biella di carico
        P.k_rad_B = P.k_sup;  P.c_rad_B = P.c_coef*P.k_sup;         % sostegno B (estremo)
        P.k_C = P.k_sup;      P.c_C = P.c_coef*P.k_sup;             % sostegno C (centro dell'albero)
        % forza sul supporto A: carico + precarico della biella alla posizione di equilibrio
        % (la biella idraulica non porta carico statico: reagisce solo alle variazioni).
        % Albero rigido su C (z = 0) e B (z = +L/2), carico F in A (z = -L/2), verso +y:
        % reazioni R_B = F, R_C = -2F -> y_perno_A = 4F/k_C + F*(1/k_rad_B + 1/k_p); supporto A piu' in alto di u_stat
        % D97 (09/12/2026): aggiunta 1/k_p (Montaggio B in serie con Bushing B, prima omessa)
        y_A0 = 4*P.F_load/P.k_C + P.F_load/P.k_rad_B + P.F_load/P.k_p;
        P.y_hA0 = y_A0 + P.u_stat;
        P.F_house = P.F_load + P.k_carico*P.y_hA0 + P.m_h*9.81;
    end
    % sbilanciamento (D07)
    e_per    = (P.G_iso*1e-3)/P.omega;
    P.m_unb  = P.m_shaft*e_per/P.r_unb;
    % cinematica del 6205 (D09, D30)
    P.k_FTF  = 0.5*(1 - P.d_b/P.D_p);
    P.k_BPFO = P.n_b*P.k_FTF;
    P.BPFO   = P.k_BPFO*P.fr;
    P.r_pista = (P.D_p + P.d_b)/2;                                  % raggio della pista esterna [m]
    P.v_contatto = 2*pi*P.k_FTF*P.fr*P.r_pista;                     % = pi*fr*(Dp^2-d^2)/(2Dp) [m/s]
    P.passo_sfere = 2*pi*P.r_pista/P.n_b;                           % distanza fra due sfere sulla pista [m]
    % raggio efficace sfera-pista nel senso di rotolamento (sfera convessa in pista concava)
    P.R_eff  = 1/(2/P.d_b - 1/P.r_pista);
end
