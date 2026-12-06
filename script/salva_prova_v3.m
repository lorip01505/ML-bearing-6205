function salva_prova_v3(f_mat, R, P, riga)
%SALVA_PROVA_V3  Salva una prova del dataset v3 nel FORMATO DATI v2 (D78; sostituisce D21-D27 per v3).
%
%   salva_prova_v3(f_mat, R, P, riga)
%
% Variabili nel file:
%   acc_y, acc_x  [m/s^2] single, accelerazioni del supporto A, PULITE (senza fondo: il fondo si
%                 aggiunge al momento delle feature, D72), 2 s
%   Fs            100000 Hz (D74)
%   info          etichette e parametri:
%     .id .gruppo .fascia     identificativo e fascia del piano (D69)
%     .L_mm                   ETICHETTA: lunghezza dello sfaldamento [mm] (D66); 0 = sano
%     .usura_pct              L/6 mm*100 (D66), solo per comodita'
%     .classe                 'sano' | 'iniziale' | 'in crescita' | 'avanzato' (D68)
%     .D_mm .rpm .F_load .cfg  difetto e condizione operativa
%     .P                      TUTTI i parametri della macchina (struttura di parametri_v3)
%     .seed .seed_fondo .sigma_fondo   semi e livello del fondo (D72)
%     .n_passaggi .t_k        istanti di entrata della sfera nello sfaldamento [s, dal tratto salvato]
%     .Q_loss_max .t_calc     verifiche
%     .formato                'v2 (03/12/2026, D78)'
    L = riga.L_mm;
    if L == 0,       classe = 'sano';
    elseif L < 1.5,  classe = 'iniziale';
    elseif L <= 3.5, classe = 'in crescita';
    else,            classe = 'avanzato';
    end
    info = struct('id', riga.id{1}, 'gruppo', riga.gruppo{1}, 'fascia', riga.fascia{1}, ...
        'L_mm', L, 'usura_pct', 100*L/6, 'classe', classe, 'D_mm', riga.D_mm, 'rpm', riga.rpm, ...
        'F_load', riga.F_load, 'cfg', riga.cfg, 'P', P, 'seed', riga.seed, 'seed_fondo', riga.seed_fondo, ...
        'sigma_fondo', riga.sigma_fondo, 'n_passaggi', R.pas.n, 't_k', R.pas.t_k - P.T_trans, ...
        'Q_loss_max', R.Q_loss_max, 't_calc', R.t_calc, 'unita', 'm/s^2', ...
        'formato', 'v2 (03/12/2026, D78)', 'creato', char(datetime('now')));
    acc_y = R.acc_y;  acc_x = R.acc_x;  Fs = R.Fs; %#ok<NASGU>
    save(f_mat, 'acc_y', 'acc_x', 'Fs', 'info');
end
