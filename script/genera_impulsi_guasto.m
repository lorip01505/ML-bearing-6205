function [F_tab, imp] = genera_impulsi_guasto(severity, rpm_prova, seed, F_load_prova)
%GENERA_IMPULSI_GUASTO  Treno di impulsi di forza del difetto sull'anello esterno.
%
%   [F_tab, imp] = genera_impulsi_guasto(severity, rpm_prova, seed)
%   [F_tab, imp] = genera_impulsi_guasto(severity, rpm_prova, seed, F_load_prova)
%
%   F_load_prova  carico radiale per cuscinetto [N] (facoltativo, default
%                 F_load di params_modello_sano = 150 N). Ricalcola Q_max (D31)
%                 per il gruppo test_carico (D57).
%
% Ogni volta che una sfera passa sul difetto (frequenza BPFO) nasce un colpo
% tra sfera e anello esterno. Il colpo e' modellato come (decisioni D28-D33):
%   - forma      : semi-sinusoide  F(t) = A*sin(pi*(t-t_k)/dt_imp), 0 <= t-t_k <= dt_imp
%   - durata     : dt_imp = w / v   (tempo in cui il contatto attraversa il difetto)
%                  w = severity*w_max (larghezza difetto), v = 2*pi*FTF*r_pista_est
%   - ampiezza   : A_k = severity*Q_max*(1 + amp_std*z_k),  z_k gaussiana troncata a +-3
%   - istanti    : t_{k+1} = t_k + T_BPFO*(1 + jitter_std*n_k)  (slittamento sfere)
%                  primo colpo con fase casuale in [0, T_BPFO)
% F_tab e' una tabella [tempo, forza] (N x 2) con cui il blocco From Workspace
% del modello interpola linearmente la forza: tra un colpo e l'altro vale 0.
% La forza e' il MODULO: nel modello va -y sul supporto A e +y sul perno A.
%
% Stesso seed -> stesso treno di impulsi (riproducibile).
%
% Uscite:
%   F_tab  [s, N]  tabella per il From Workspace
%   imp    struct  istanti t_k, ampiezze A_k, dt_imp, w, v, F_nom, impulso teorico, ...

    params_guasto;                         % parametri (definisce anche rpm = 1800: si sovrascrive sotto)
    rpm = rpm_prova;  fr = rpm/60;
    if nargin >= 4 && ~isempty(F_load_prova)
        F_load = F_load_prova;
        Q_max  = F_load/(Z_sfere*Jr_0);     % stessa formula di params_guasto.m (D31)
    end

    imp = struct('severity',severity,'rpm',rpm,'seed',seed);
    if severity <= 0
        F_tab = [0 0; T_sim 0];
        imp.n_colpi = 0;  imp.t_k = [];  imp.A_k = [];  imp.dt_imp = 0;
        imp.w = 0;  imp.v = NaN;  imp.F_nom = 0;  imp.impulso_teorico = 0;
        return
    end

    rs = RandStream('mt19937ar','Seed',seed);   % generatore locale: non tocca rng globale

    % --- cinematica e forma
    T_bpfo = 1/(k_BPFO*fr);                 % periodo tra i colpi [s]
    w      = severity*w_max;                % larghezza del difetto [m]
    v      = 2*pi*(k_FTF*fr)*r_pista_est;   % velocita' del contatto sulla pista esterna [m/s]
    dt_imp = w/v;                           % durata del colpo [s]
    F_nom  = severity*Q_max;                % ampiezza nominale [N]

    % --- istanti dei colpi (con jitter)
    t_k = zeros(ceil(1.2*T_sim/T_bpfo)+10,1);
    t   = T_bpfo*rand(rs);  n = 0;
    while t + dt_imp < T_sim
        n = n + 1;  t_k(n) = t;
        t = t + T_bpfo*(1 + jitter_std*randn(rs));
    end
    t_k = t_k(1:n);

    % --- ampiezze (gaussiana troncata a +-amp_tronca sigma, eventuale modulazione 1x spenta)
    z = randn(rs, n, 1);
    fuori = abs(z) > amp_tronca;
    while any(fuori)
        z(fuori) = randn(rs, nnz(fuori), 1);
        fuori = abs(z) > amp_tronca;
    end
    A_k = F_nom*(1 + amp_std*z).*(1 + m_1x*cos(2*pi*fr*t_k));

    % --- tabella tempo-forza (semi-sinusoidi, zero tra un colpo e l'altro)
    np  = max(ceil(dt_imp/dt_tab), 16) + 1;          % punti per colpo (almeno 17)
    tau = linspace(0, dt_imp, np)';
    s1  = sin(pi*tau/dt_imp);  s1([1 end]) = 0;
    T_all = t_k' + tau;                               % np x n
    F_all = s1 .* A_k';
    F_tab = [T_all(:) F_all(:)];
    if F_tab(1,1) > 0, F_tab = [0 0; F_tab]; end
    F_tab = [F_tab; T_sim 0];

    imp.n_colpi = n;  imp.t_k = t_k;  imp.A_k = A_k;
    imp.T_bpfo = T_bpfo;  imp.BPFO = 1/T_bpfo;
    imp.w = w;  imp.v = v;  imp.dt_imp = dt_imp;  imp.F_nom = F_nom;  imp.Q_max = Q_max;
    imp.jitter_std = jitter_std;  imp.amp_std = amp_std;  imp.m_1x = m_1x;
    imp.impulso_colpo_nom = 2*F_nom*dt_imp/pi;        % area di una semi-sinusoide [N*s]
    imp.impulso_teorico   = sum(2*A_k*dt_imp/pi);     % area totale [N*s] (per la verifica)
end
