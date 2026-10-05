function genera_dataset(worker, n_worker)
%GENERA_DATASET  Genera il dataset della Fase 2 (griglia D35) in dati/dataset/.
%
%   genera_dataset(worker, n_worker)
%
% La griglia e' divisa tra n_worker processi MATLAB indipendenti (niente
% Parallel Toolbox): il processo 'worker' (1..n_worker) esegue le simulazioni
% j con mod(j-1, n_worker) == worker-1. Una prova gia' salvata viene saltata,
% quindi si puo' rilanciare dopo un'interruzione.
%
% Lancio di 4 processi in background (da MATLAB, cartella del progetto):
%   for w = 1:4
%       system(sprintf('start "dataset %d" /min matlab -batch "cd(''%s''); setup_progetto; genera_dataset(%d,4)"', w, pwd, w));
%   end
% Alla fine:  crea_indice_dataset   (scrive dati/dataset/dataset_indice.csv)
%
% Griglia (D35): s in {0,2 0,33 0,5 0,67 0,83 1} x rpm {1500 1800 2000 3000} x run 1-5
%                + sano: 1 simulazione per velocita', run 1-15 (solo rumori diversi)
% Seed (riproducibile): seed = 100000*round(100*s) + rpm + run ; rumore: seed + 500000

    if nargin < 2, worker = 1; n_worker = 1; end
    root = fileparts(fileparts(mfilename('fullpath')));
    dird = fullfile(root,'dati','dataset');  if ~exist(dird,'dir'), mkdir(dird); end
    flog = fullfile(dird, sprintf('log_worker%d.txt', worker));

    sev  = [0.20 0.33 0.50 0.67 0.83 1.00];
    rpms = [1500 1800 2000 3000];
    n_run_guasto = 5;  n_run_sano = 15;

    % elenco dei lavori: {severity, rpm, vettore run}
    J = {};
    for rp = rpms, J(end+1,:) = {0, rp, 1:n_run_sano}; end %#ok<AGROW>
    for s = sev, for rp = rpms, for r = 1:n_run_guasto, J(end+1,:) = {s, rp, r}; end, end, end %#ok<AGROW>

    % cache di Simulink separata per ogni processo (evita conflitti tra processi paralleli)
    cache_w = fullfile(root,'_cache',sprintf('worker%d',worker));  if ~exist(cache_w,'dir'), mkdir(cache_w); end
    Simulink.fileGenControl('set','CacheFolder',cache_w,'CodeGenFolder',cache_w,'createDir',true);

    params_guasto;
    load_system('modello_guasto');
    scrivi(flog, 'worker %d/%d avviato %s, lavori totali %d\n', worker, n_worker, string(datetime('now')), size(J,1));
    for j = worker:n_worker:size(J,1)
        [s, rp, runs] = J{j,:};
        if s == 0, classe = 'sano'; elseif s <= soglia_lieve_grave, classe = 'lieve'; else, classe = 'grave'; end
        nomi = arrayfun(@(r) fullfile(dird, sprintf('%s_sev%03d_%drpm_run%02d.mat', classe, round(100*s), rp, r)), runs, 'UniformOutput', false);
        if all(cellfun(@(f) exist(f,'file') == 2, nomi))
            scrivi(flog, '  [%3d] s=%.2f %d rpm run %s: gia'' presente\n', j, s, rp, mat2str(runs));  continue
        end
        seeds = 100000*round(100*s) + rp + runs;
        try
            [~, ris] = simula_prova_guasto(s, rp, runs, seeds, dird, true);
            scrivi(flog, '  [%3d] s=%.2f %d rpm run %s: %.0f s, err impulso %+.4f %%, rms %.3f, kurt %.2f\n', ...
                j, s, rp, mat2str(runs), ris(1).t_calc, ris(1).err_impulso_pct, ris(1).rms_mis, ris(1).kurt_mis);
        catch e
            scrivi(flog, '  [%3d] s=%.2f %d rpm run %s: ERRORE %s\n', j, s, rp, mat2str(runs), e.message);
        end
    end
    scrivi(flog, 'worker %d FINE %s\n', worker, string(datetime('now')));
end

function scrivi(f, varargin)
    fid = fopen(f,'a'); fprintf(fid, varargin{:}); fclose(fid);
end
