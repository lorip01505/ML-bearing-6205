function T = crea_indice_dataset(cartella)
%CREA_INDICE_DATASET  Scrive dataset_indice.csv: una riga per ogni prova (D26).
%
%   T = crea_indice_dataset            % usa dati/dataset/
%   T = crea_indice_dataset(cartella)
%
% Le etichette sono lette DENTRO i file (info), non dal nome (D24).
% Stampa il numero di prove per classe e l'errore massimo sull'impulso trasmesso.
% NON controlla che la griglia sia completa: quel controllo (livelli, velocita',
% numero di run) lo fa esporta_ml_ready.m sulla tabella delle feature.
%
% INGRESSO  cartella  cartella con le prove (default dati/dataset/)
% USCITA    T         tabella dell'indice: file, classe, severity [-], rpm [giri/min],
%                     run, seed, seed_rumore, sigma_rumore [m/s^2], n_colpi,
%                     w_difetto_mm [mm], F_nom_N [N], dt_impulso_us [us],
%                     rms_mis [m/s^2], kurt_mis [-], err_impulso_pct [%]

    if nargin < 1
        root = fileparts(fileparts(mfilename('fullpath')));
        cartella = fullfile(root,'dati','dataset');
    end
    F = dir(fullfile(cartella,'*_sev*_*rpm_run*.mat'));
    n = numel(F);
    assert(n > 0, 'crea_indice_dataset: nessuna prova in %s', cartella);
    file = strings(n,1); classe = strings(n,1);
    [severity, rpm, run, seed, seed_rumore, sigma_rumore, n_colpi, w_difetto_mm, F_nom_N, ...
     dt_impulso_us, rms_mis, kurt_mis, err_impulso_pct] = deal(nan(n,1));
    for k = 1:n
        S = load(fullfile(cartella, F(k).name), 'info', 'acc_y_mis');
        I = S.info;
        file(k) = F(k).name;  classe(k) = I.classe;  severity(k) = I.severity;  rpm(k) = I.rpm;
        run(k) = I.run;  seed(k) = I.seed;  seed_rumore(k) = I.seed_rumore;  sigma_rumore(k) = I.sigma_rumore;
        n_colpi(k) = I.n_colpi;  w_difetto_mm(k) = 1e3*I.w_difetto;  F_nom_N(k) = I.F_nom;
        dt_impulso_us(k) = 1e6*I.dt_impulso;  err_impulso_pct(k) = I.err_impulso_pct;
        y = S.acc_y_mis;  rms_mis(k) = rms(y - mean(y));  kurt_mis(k) = kurtosis(y);
    end
    T = table(file, classe, severity, rpm, run, seed, seed_rumore, sigma_rumore, n_colpi, ...
              w_difetto_mm, F_nom_N, dt_impulso_us, rms_mis, kurt_mis, err_impulso_pct);
    T = sortrows(T, {'classe','severity','rpm','run'});
    writetable(T, fullfile(cartella,'dataset_indice.csv'));

    fprintf('Prove nell''indice: %d\n', n);
    [g, cl] = findgroups(T.classe);  cnt = splitapply(@numel, T.file, g);
    for k = 1:numel(cl), fprintf('  %-6s %3d\n', cl(k), cnt(k)); end
    fprintf('Errore massimo sull''impulso: %.4f %%\n', max(abs(T.err_impulso_pct)));
end
