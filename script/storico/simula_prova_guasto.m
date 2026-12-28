function [f_mat, ris] = simula_prova_guasto(severity, rpm_prova, run_id, seed, cartella, salva, F_load_prova)
%SIMULA_PROVA_GUASTO  Una simulazione del modello con guasto (Fase 2) e salvataggio.
%
%   [f_mat, ris] = simula_prova_guasto(severity, rpm, run, seed, cartella, salva)
%   [f_mat, ris] = simula_prova_guasto(..., salva, F_load_prova)
%
%   severity  0..1 (= larghezza difetto / 0,533 mm, D29)
%   rpm       velocita' dell'albero [giri/min]
%   run       numero della ripetizione. Solo per il SANO (severity = 0) puo' essere
%             un vettore: una sola simulazione (il modello sano e' deterministico)
%             e un file per ogni run, con rumori diversi (D35)
%   seed      seme del treno di impulsi (jitter e ampiezze), stesso numero di
%             elementi di run. Il rumore usa seed_rumore = seed + 500000
%   cartella  dove salvare (es. fullfile(root,'dati','dataset'))
%   salva     true (default) = salva con salva_prova.m; false = solo risultati
%   F_load_prova  carico radiale per cuscinetto [N] (facoltativo, default 150 N
%             di params_modello_sano). Ricalcola con le stesse formule dei file
%             dei parametri F_ext, k_rad (Hertz, D11) e Q_max (D31) e li passa al
%             modello con setVariable (gruppo test_carico, D57)
%
% Passi: 1) treno di impulsi (genera_impulsi_guasto)  2) simulazione di
% modello_guasto.slx  3) scarto dei primi 0,2 s  4) rumore di misura (D36)
% 5) verifiche  6) salvataggio nel formato standard (D21-D27).
% f_mat e ris hanno un elemento per ogni run.

    if nargin < 6, salva = true; end
    if nargin < 7, F_load_prova = []; end
    assert(numel(run_id) == numel(seed), 'run e seed devono avere lo stesso numero di elementi');
    assert(numel(run_id) == 1 || severity == 0, 'piu'' run con una sola simulazione: solo per il sano');
    params_guasto;                                  % parametri (rpm = 1800: sovrascritto sotto)
    rpm = rpm_prova;  omega = rpm*2*pi/60;  fr = rpm/60;
    BPFO = k_BPFO*fr;  BPFI = n_b/2*fr*(1 + d_b/D_p);
    if ~isempty(F_load_prova)                       % stesse formule di params_modello_sano / params_guasto
        F_load = F_load_prova;
        F_ext  = 2*F_load - m_shaft*9.81;
        k_rad  = 1.5*(Z_sfere*Kn_6205*Jr_0)^(2/3)*F_load^(1/3);
        Q_max  = F_load/(Z_sfere*Jr_0);
    end

    %% 1) treno di impulsi
    [F_tab, imp] = genera_impulsi_guasto(severity, rpm, seed(1), F_load);

    %% 2) simulazione
    mdl = 'modello_guasto';
    load_system(mdl);
    in = Simulink.SimulationInput(mdl);
    in = in.setVariable('rpm',rpm).setVariable('omega',omega).setVariable('F_guasto_tab',F_tab);
    if ~isempty(F_load_prova)
        in = in.setVariable('F_load',F_load).setVariable('F_ext',F_ext).setVariable('k_rad',k_rad);
    end
    tic;  out = sim(in);  t_calc = toc;

    %% 3) regime
    t_all = out.acc_x.Time;
    keep  = t_all >= T_trans;
    t     = t_all(keep) - T_trans;
    acc_x = squeeze(out.acc_x.Data);  acc_x = acc_x(keep);
    acc_y = squeeze(out.acc_y.Data);  acc_y = acc_y(keep);

    % verifica dell'impulso: integrale della forza calcolato dal solutore vs area della tabella
    imp_sim = out.impulso_cum.Data(end);
    imp_tab = trapz(F_tab(:,1), F_tab(:,2));
    if imp_tab > 0, err_imp = 100*(imp_sim - imp_tab)/imp_tab; else, err_imp = 0; end

    if severity == 0,                        classe = 'sano';
    elseif severity <= soglia_lieve_grave,   classe = 'lieve';
    else,                                    classe = 'grave';
    end
    sel = imp.t_k >= T_trans;

    f_mat = cell(numel(run_id),1);
    for r = 1:numel(run_id)
        %% 4) rumore di misura (aggiunto dopo la simulazione, D27/D36)
        seed_rumore = seed(r) + 500000;
        rs = RandStream('mt19937ar','Seed',seed_rumore);
        acc_y_mis = acc_y + sigma_rumore*randn(rs, size(acc_y));

        %% 5) indicatori
        ay = acc_y - mean(acc_y);
        R = struct('t_calc',t_calc,'err_impulso_pct',err_imp,'impulso_tab',imp_tab, ...
                   'impulso_sim',imp_sim,'rms_pulito',rms(ay),'kurt_pulito',kurtosis(ay), ...
                   'rms_mis',rms(acc_y_mis-mean(acc_y_mis)),'kurt_mis',kurtosis(acc_y_mis), ...
                   'SNR_dB',20*log10(rms(ay)/sigma_rumore),'n_colpi',imp.n_colpi, ...
                   'dt_imp',imp.dt_imp,'F_nom',imp.F_nom,'BPFO',BPFO);
        R.t = t;  R.acc_y = acc_y;  R.acc_y_mis = acc_y_mis;  R.imp = imp;
        ris(r) = R; %#ok<AGROW>

        %% 6) salvataggio
        if salva
            info = struct('classe',classe,'severity',severity,'rpm',rpm,'run',run_id(r),'seed',seed(r), ...
                'seed_rumore',seed_rumore,'sigma_rumore',sigma_rumore, ...
                'rumore','bianco gaussiano, sigma = rms CWRU sano DE (D36)', ...
                'fr',fr,'BPFO',BPFO,'BPFI',BPFI, ...
                'w_difetto',imp.w,'w_max',w_max,'v_contatto',imp.v,'dt_impulso',imp.dt_imp, ...
                'F_nom',imp.F_nom,'Q_max',Q_max,'jitter_std',jitter_std,'amp_std',amp_std,'m_1x',m_1x, ...
                'n_colpi',nnz(sel),'t_colpi',imp.t_k(sel) - T_trans,'A_colpi',imp.A_k(sel), ...
                'err_impulso_pct',err_imp, ...
                'k_rad',k_rad,'c_rad',c_rad,'k_ax',k_ax,'c_ax',c_ax,'F_load',F_load, ...
                'm_h',m_h,'k_p',k_p,'c_p',c_p,'D_shaft',D_shaft,'L_shaft',L_shaft, ...
                'L_span',L_span,'m_shaft',m_shaft,'G_iso',G_iso,'U_res',U_res, ...
                'T_trans_scartato',T_trans,'solutore',sprintf('%s passo fisso %g s',solver_g,h_g), ...
                't_calcolo',t_calc,'modello','modello_guasto.slx', ...
                'sensore','acc. radiale del supporto A (carcassa), frame World', ...
                'creato',string(datetime('now')));
            info.acc_y_mis = acc_y_mis;
            f_mat{r} = salva_prova(cartella, t, acc_x, acc_y, Fs, info);
        end
    end
    if numel(f_mat) == 1, f_mat = f_mat{1}; end
end
