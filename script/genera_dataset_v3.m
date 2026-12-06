function genera_dataset_v3(worker, n_worker, gruppo, ore)
%GENERA_DATASET_V3  Esegue le simulazioni di un piano del dataset v3 (D64, D78, D83).
%
%   genera_dataset_v3(worker, n_worker, gruppo)
%   genera_dataset_v3(worker, n_worker, {'principale','test'}, 7.5)
%
%   worker, n_worker  il piano e' diviso fra n_worker processi MATLAB indipendenti: il processo
%                     'worker' (1..n_worker) esegue le righe worker, worker+n_worker, ...
%   gruppo            'principale' | 'test' | 'pilota' (legge dati/dataset_v3/piano_<gruppo>.csv),
%                     oppure un elenco di gruppi, eseguiti uno dopo l'altro
%   ore               (facoltativo) dopo queste ore dall'avvio non si iniziano prove nuove: il
%                     processo finisce la prova in corso (al massimo ~1-2 minuti) e si chiude
%
% Ogni prova gia' salvata si salta: si puo' interrompere e rilanciare (anche in notti diverse).
% Il file si scrive prima con un nome temporaneo e poi si rinomina: se il processo viene chiuso a
% meta' del salvataggio, non resta un .mat incompleto che verrebbe saltato.
% Un errore viene scritto nel log e si passa alla prova successiva.
% Log: dati/dataset_v3/log_<gruppo>_worker<N>.txt
% File di una prova: dati/dataset_v3/<gruppo>/<id>.mat (formato v2, salva_prova_v3.m)
% Lancio: script/lancia_notte_v3.m

    if nargin < 4 || isempty(ore), ore = Inf; end
    if iscell(gruppo) || isstring(gruppo)
        t0 = tic;
        for g = cellstr(gruppo)
            resto = ore - toc(t0)/3600;
            if resto <= 0, break, end
            genera_dataset_v3(worker, n_worker, g{1}, resto);
        end
        return
    end
    t_avvio = tic;
    root = fileparts(fileparts(mfilename('fullpath')));
    dird = fullfile(root, 'dati', 'dataset_v3');
    T = readtable(fullfile(dird, sprintf('piano_%s.csv', gruppo)), 'TextType', 'char');
    dir_out = fullfile(dird, gruppo);  if ~exist(dir_out, 'dir'), mkdir(dir_out); end
    flog = fullfile(dird, sprintf('log_%s_worker%d.txt', gruppo, worker));

    % cache di Simulink separata per processo (niente conflitti fra processi paralleli)
    cache_w = fullfile(root, '_cache', sprintf('v3_worker%d', worker));  if ~exist(cache_w,'dir'), mkdir(cache_w); end
    Simulink.fileGenControl('set', 'CacheFolder', cache_w, 'CodeGenFolder', cache_w, 'createDir', true);
    load_system('modello_v3');

    scrivi(flog, 'worker %d/%d avviato %s, gruppo %s, righe %d\n', worker, n_worker, string(datetime('now')), gruppo, height(T));
    n_err = 0;  n_ok = 0;
    for j = worker:n_worker:height(T)
        if toc(t_avvio)/3600 >= ore
            scrivi(flog, 'worker %d: limite di %.2f ore raggiunto, mi fermo\n', worker, ore);
            break
        end
        r = T(j,:);
        f_mat = fullfile(dir_out, [r.id{1} '.mat']);
        if exist(f_mat, 'file') == 2, continue, end
        % protezione della memoria (03/12: 10 processi hanno esaurito la RAM e bloccato il PC).
        % Una simulazione occupa ~3 GB: se la RAM libera e' sotto RAM_MIN si aspetta; se resta
        % bassa per 10 minuti questo processo si chiude (gli altri continuano).
        if ~memoria_ok(flog, worker)
            scrivi(flog, 'worker %d: RAM libera sotto %.1f GB per 10 minuti, mi fermo\n', worker, RAM_MIN/1e9);
            break
        end
        try
            P = parametri_da_riga(r);
            R = simula_prova_v3(P, struct('L', r.L_mm*1e-3, 'D', r.D_mm*1e-3), r.seed);
            assert(R.ok, 'valori non finiti nella simulazione');
            f_tmp = [f_mat(1:end-4) '_tmp.mat'];
            salva_prova_v3(f_tmp, R, P, r);
            movefile(f_tmp, f_mat, 'f');
            n_ok = n_ok + 1;
            scrivi(flog, '  [%5d] %s L=%.3f mm rpm=%d F=%d cfg=%d f_h=%.0f: %.0f s, rms %.3f\n', j, r.id{1}, ...
                r.L_mm, r.rpm, r.F_load, r.cfg, r.f_h, R.t_calc, rms(double(R.acc_y) - mean(R.acc_y)));
        catch e
            n_err = n_err + 1;
            scrivi(flog, '  [%5d] %s ERRORE %s\n', j, r.id{1}, e.message);
        end
    end
    scrivi(flog, 'worker %d FINE %s, nuove %d, errori %d\n', worker, string(datetime('now')), n_ok, n_err);
end

function b = RAM_MIN
% RAM libera minima per iniziare una prova [byte]: una simulazione ~3 GB, piu' margine per il sistema
    b = 4e9;
end

function ok = memoria_ok(flog, worker)
    ok = true;
    for k = 1:10
        [~, s] = memory;
        if s.PhysicalMemory.Available >= RAM_MIN, return, end
        if k == 1
            scrivi(flog, 'worker %d: RAM libera %.1f GB, aspetto\n', worker, s.PhysicalMemory.Available/1e9);
        end
        pause(60);
    end
    ok = false;
end

function P = parametri_da_riga(r)
% riga del piano -> struttura dei parametri (le grandezze derivate le ricalcola parametri_v3)
    P = parametri_v3('rpm', r.rpm, 'F_load', r.F_load, 'cfg', r.cfg, 'm_h', r.m_h, 'k_p', r.k_p, ...
        'zeta_p', r.zeta_p, 'c_coef', r.c_coef, 'k_carico', r.k_carico, 'k_sup', r.k_sup, 'G_iso', r.G_iso);
end

function scrivi(f, varargin)
    fid = fopen(f, 'a');
    if fid < 0, return, end
    fprintf(fid, varargin{:});  fclose(fid);
end
