function J = genera_dataset(worker, n_worker, gruppi, solo_elenco)
%GENERA_DATASET  Genera le prove del dataset (griglie D35, D50, D51, D57) in dati/.
%
%   genera_dataset(worker, n_worker)              % gruppo 'principale'
%   genera_dataset(worker, n_worker, gruppi)      % gruppi: char o cell (vedi griglia_dataset.m)
%   J = genera_dataset(1, 1, gruppi, true)        % "prova a secco": solo l'elenco dei lavori
%
% INGRESSI
%   worker, n_worker  la griglia e' divisa tra n_worker processi MATLAB indipendenti
%                     (niente Parallel Toolbox): il processo 'worker' (1..n_worker) esegue
%                     i lavori j = worker, worker + n_worker, ...
%   gruppi            nomi dei gruppi da generare. Livelli, velocita', carico e cartelle di
%                     ogni gruppo sono definiti SOLO in script/storico/griglia_dataset.m:
%                       'principale'         dati/dataset/                    allenamento
%                       'test_severita'      dati/dataset_test_severita/      severita' mai viste (D50)
%                       'test_velocita'      dati/dataset_test_velocita/      velocita' mai viste (D51)
%                       'test_carico_740N'   dati/dataset_test_carico_740N/   carico mai visto (D57)
%                       'test_carico_1480N'  dati/dataset_test_carico_1480N/  carico mai visto (D57)
%   solo_elenco       true = non simula e non crea cartelle: restituisce solo J (default false)
%
% USCITA
%   J  cell N x 6, una riga per simulazione:
%      {severity [-], rpm [giri/min], vettore dei run, cartella, carico [N] ([] = 150 N), scarto del seed}
%      Per il sano una riga vale 15 file (una simulazione, 15 rumori diversi, D35).
%
% Una prova gia' salvata viene saltata, quindi si puo' rilanciare dopo un'interruzione.
% Un errore in una simulazione viene scritto nel log e il processo passa alla successiva.
% Log: dati/log_genera_dataset_worker<N>.txt
%
% Lancio di 4 processi in background (da MATLAB, cartella del progetto):
%   g = '{''principale'',''test_severita'',''test_velocita''}';
%   for w = 1:4
%       system(sprintf('start "dataset %d" /min matlab -batch "cd(''%s''); setup_progetto; genera_dataset(%d,4,%s)"', w, pwd, w, g));
%   end
% Alla fine, per ogni cartella:  crea_indice_dataset(cartella)
%
% Seed (riproducibile, invariato da D35): seed = 100000*round(100*s) + rpm + run + scarto ;
% rumore: seed + 500000 (vedi griglia_dataset.m).
% (11/11/2026: la griglia non e' piu' scritta qui ma in griglia_dataset.m; l'elenco dei
%  lavori e' identico a prima, verificato riga per riga.)

    if nargin < 2, worker = 1; n_worker = 1; end
    if nargin < 3 || isempty(gruppi), gruppi = {'principale'}; end
    if nargin < 4, solo_elenco = false; end
    if ischar(gruppi) || isstring(gruppi), gruppi = cellstr(gruppi); end
    assert(isscalar(worker) && isscalar(n_worker) && worker == round(worker) && n_worker == round(n_worker) ...
        && worker >= 1 && worker <= n_worker, 'genera_dataset: serve 1 <= worker <= n_worker (numeri interi)');
    root = radice_progetto(mfilename('fullpath'));

    J = elenco_lavori(gruppi);
    if solo_elenco, return, end

    flog = fullfile(root,'dati', sprintf('log_genera_dataset_worker%d.txt', worker));
    cartelle = unique(J(:,4));
    for k = 1:numel(cartelle), if ~exist(cartelle{k},'dir'), mkdir(cartelle{k}); end, end

    % cache di Simulink separata per ogni processo (evita conflitti tra processi paralleli)
    cache_w = fullfile(root,'_cache',sprintf('worker%d',worker));  if ~exist(cache_w,'dir'), mkdir(cache_w); end
    Simulink.fileGenControl('set','CacheFolder',cache_w,'CodeGenFolder',cache_w,'createDir',true);

    params_guasto;                                   % serve soglia_lieve_grave (D34)
    load_system('modello_guasto');
    scrivi(flog, 'worker %d/%d avviato %s, gruppi %s, lavori totali %d\n', worker, n_worker, ...
        string(datetime('now')), strjoin(gruppi, ','), size(J,1));
    n_errori = 0;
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
            n_errori = n_errori + 1;
            scrivi(flog, '  [%3d] %s s=%.2f %d rpm run %s: ERRORE %s\n', j, nome_cart, s, rp, mat2str(runs), e.message);
        end
    end
    scrivi(flog, 'worker %d FINE %s, errori %d\n', worker, string(datetime('now')), n_errori);
    if nargout == 0, clear J, end
end

function J = elenco_lavori(gruppi)
% Elenco delle simulazioni: per ogni gruppo prima i sani (una riga per velocita'),
% poi i guasti in ordine di severita', velocita', run.
    J = cell(0,6);
    for g = 1:numel(gruppi)
        G = griglia_dataset(gruppi{g});
        if G.sano
            for rp = G.rpm, J(end+1,:) = {0, rp, 1:G.n_run_sano, G.dir_dati, G.carico_N, G.scarto_seed}; end %#ok<AGROW>
        end
        for s = G.severita
            for rp = G.rpm
                for r = 1:G.n_run_guasto, J(end+1,:) = {s, rp, r, G.dir_dati, G.carico_N, G.scarto_seed}; end %#ok<AGROW>
            end
        end
    end
end

function scrivi(f, varargin)
% Aggiunge una riga al log (apre e chiude il file ogni volta: il log resta leggibile
% anche se il processo viene interrotto).
    fid = fopen(f,'a');
    if fid < 0, warning('genera_dataset:log', 'Impossibile scrivere il log %s', f); return, end
    fprintf(fid, varargin{:});
    fclose(fid);
end
