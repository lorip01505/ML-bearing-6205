function genera_dataset(worker, n_worker, gruppi)
%GENERA_DATASET  Genera le prove del dataset (griglie D35, D50, D51) in dati/.
%
%   genera_dataset(worker, n_worker)            % gruppo 'principale'
%   genera_dataset(worker, n_worker, gruppi)    % gruppi: char o cell, vedi sotto
%
% La griglia e' divisa tra n_worker processi MATLAB indipendenti (niente
% Parallel Toolbox): il processo 'worker' (1..n_worker) esegue le simulazioni
% j con mod(j-1, n_worker) == worker-1. Una prova gia' salvata viene saltata,
% quindi si puo' rilanciare dopo un'interruzione (e le 180 prove della
% griglia D35 gia' presenti in dati/dataset/ non vengono rifatte).
%
% Gruppi (ognuno nella sua cartella, cosi' le prove di test non si mescolano
% mai con quelle di allenamento):
%   'principale'     dati/dataset/                 allenamento
%                    s = D35 {0,2 0,33 0,5 0,67 0,83 1} + D50 {0,1 0,4 0,6 0,75 0,9}
%                    x rpm {1500 1800 2000 3000} x run 1-5, + sano run 1-15
%   'test_severita'  dati/dataset_test_severita/   severita' mai viste (D50)
%                    s = {0,27 0,79} x rpm {1500 1800 2000 3000} x run 1-5
%   'test_velocita'  dati/dataset_test_velocita/   velocita' mai viste (D51)
%                    s = tutti i livelli sopra {0,1 ... 1, 0,27, 0,79}
%                    x rpm {2500 4000} x run 1-5, + sano run 1-15
%   'test_carico_740N'   dati/dataset_test_carico_740N/    carico mai visto (D57)
%   'test_carico_1480N'  dati/dataset_test_carico_1480N/   carico mai visto (D57)
%                    F_load = 0,05*C e 0,1*C (C = 14,8 kN; limiti delle classi di
%                    carico SKF, catalogo p. 148) al posto di 150 N;
%                    s = tutti i 13 livelli x rpm {1500 1800 2000 3000} x run 1-5,
%                    + sano run 1-15. Semi con scarto 10000 (740 N) / 20000 (1480 N)
%                    per non riusare i numeri casuali del gruppo principale
%
% Lancio di 4 processi in background (da MATLAB, cartella del progetto):
%   g = '{''principale'',''test_severita'',''test_velocita''}';
%   for w = 1:4
%       system(sprintf('start "dataset %d" /min matlab -batch "cd(''%s''); setup_progetto; genera_dataset(%d,4,%s)"', w, pwd, w, g));
%   end
% Alla fine, per ogni cartella:  crea_indice_dataset(cartella)
%
% Seed (riproducibile, invariato da D35): seed = 100000*round(100*s) + rpm + run ;
% rumore: seed + 500000. Nessun livello dista 0,05 da un altro, quindi il seme
% del rumore di una prova non coincide mai con il seme dei colpi di un'altra.

    if nargin < 2, worker = 1; n_worker = 1; end
    if nargin < 3, gruppi = {'principale'}; end
    if ischar(gruppi) || isstring(gruppi), gruppi = cellstr(gruppi); end
    root = fileparts(fileparts(mfilename('fullpath')));

    sev_D35  = [0.20 0.33 0.50 0.67 0.83 1.00];
    sev_D50  = [0.10 0.40 0.60 0.75 0.90];          % nuovi livelli di allenamento (D50)
    sev_test = [0.27 0.79];                          % livelli di verifica, mai in allenamento (D50)
    rpm_all  = [1500 1800 2000 3000];                % velocita' di allenamento (D35)
    rpm_test = [2500 4000];                          % velocita' di verifica, mai in allenamento (D51)
    n_run_guasto = 5;  n_run_sano = 15;

    % elenco dei lavori: {severity, rpm, vettore run, cartella, carico [N] ([] = 150 N), scarto del seed}
    J = {};
    for g = 1:numel(gruppi)
        carico = [];  off = 0;
        switch gruppi{g}
            case 'principale'
                sev = sort([sev_D35 sev_D50]);  rpms = rpm_all;   sano = true;   cart = 'dataset';
            case 'test_severita'
                sev = sev_test;                 rpms = rpm_all;   sano = false;  cart = 'dataset_test_severita';
            case 'test_velocita'
                sev = sort([sev_D35 sev_D50 sev_test]);  rpms = rpm_test;  sano = true;  cart = 'dataset_test_velocita';
            case 'test_carico_740N'
                sev = sort([sev_D35 sev_D50 sev_test]);  rpms = rpm_all;   sano = true;  cart = 'dataset_test_carico_740N';
                carico = 740;   off = 10000;
            case 'test_carico_1480N'
                sev = sort([sev_D35 sev_D50 sev_test]);  rpms = rpm_all;   sano = true;  cart = 'dataset_test_carico_1480N';
                carico = 1480;  off = 20000;
            otherwise
                error('Gruppo sconosciuto: %s', gruppi{g});
        end
        dird = fullfile(root,'dati',cart);  if ~exist(dird,'dir'), mkdir(dird); end
        if sano, for rp = rpms, J(end+1,:) = {0, rp, 1:n_run_sano, dird, carico, off}; end, end %#ok<AGROW>
        for s = sev, for rp = rpms, for r = 1:n_run_guasto, J(end+1,:) = {s, rp, r, dird, carico, off}; end, end, end %#ok<AGROW>
    end
    flog = fullfile(root,'dati', sprintf('log_genera_dataset_worker%d.txt', worker));

    % cache di Simulink separata per ogni processo (evita conflitti tra processi paralleli)
    cache_w = fullfile(root,'_cache',sprintf('worker%d',worker));  if ~exist(cache_w,'dir'), mkdir(cache_w); end
    Simulink.fileGenControl('set','CacheFolder',cache_w,'CodeGenFolder',cache_w,'createDir',true);

    params_guasto;
    load_system('modello_guasto');
    scrivi(flog, 'worker %d/%d avviato %s, gruppi %s, lavori totali %d\n', worker, n_worker, ...
        string(datetime('now')), strjoin(gruppi, ','), size(J,1));
    for j = worker:n_worker:size(J,1)
        [s, rp, runs, dird, carico, off] = J{j,:};
        if s == 0, classe = 'sano'; elseif s <= soglia_lieve_grave, classe = 'lieve'; else, classe = 'grave'; end
        nomi = arrayfun(@(r) fullfile(dird, sprintf('%s_sev%03d_%drpm_run%02d.mat', classe, round(100*s), rp, r)), runs, 'UniformOutput', false);
        [~, nome_cart] = fileparts(dird);
        if all(cellfun(@(f) exist(f,'file') == 2, nomi))
            scrivi(flog, '  [%3d] %s s=%.2f %d rpm run %s: gia'' presente\n', j, nome_cart, s, rp, mat2str(runs));  continue
        end
        seeds = 100000*round(100*s) + rp + runs + off;
        try
            [~, ris] = simula_prova_guasto(s, rp, runs, seeds, dird, true, carico);
            scrivi(flog, '  [%3d] %s s=%.2f %d rpm run %s: %.0f s, err impulso %+.4f %%, rms %.3f, kurt %.2f\n', ...
                j, nome_cart, s, rp, mat2str(runs), ris(1).t_calc, ris(1).err_impulso_pct, ris(1).rms_mis, ris(1).kurt_mis);
        catch e
            scrivi(flog, '  [%3d] %s s=%.2f %d rpm run %s: ERRORE %s\n', j, nome_cart, s, rp, mat2str(runs), e.message);
        end
    end
    scrivi(flog, 'worker %d FINE %s\n', worker, string(datetime('now')));
end

function scrivi(f, varargin)
    fid = fopen(f,'a'); fprintf(fid, varargin{:}); fclose(fid);
end
