function G = griglia_dataset(gruppo)
%GRIGLIA_DATASET  Definizione UNICA dei gruppi del dataset (D35, D50, D51, D57).
%
%   G     = griglia_dataset(gruppo)     % struct con griglia e cartelle del gruppo
%   nomi  = griglia_dataset('elenco')   % cell con i nomi di tutti i gruppi
%
% A COSA SERVE
%   Livelli di severita', velocita', numero di run, carico e cartelle di ogni gruppo
%   stanno SOLO qui. Li usano genera_dataset.m (cosa simulare),
%   costruisci_tabella_feature.m (dove leggere e scrivere), esporta_ml_ready.m
%   (controllo della griglia attesa) e verifica_regressione_feature.m.
%   Prima dell'11/11/2026 la stessa griglia era riscritta a mano in tre script.
%
% INGRESSO
%   gruppo  'principale'         allenamento (D35 + D50), 150 N
%           'test_severita'      severita' mai viste (D50), 150 N
%           'test_velocita'      velocita' mai viste (D51), 150 N
%           'test_carico_740N'   carico mai visto, 0,05*C (D57)
%           'test_carico_1480N'  carico mai visto, 0,1*C  (D57)
%
% USCITA: struct G con i campi
%   nome           nome del gruppo
%   severita       livelli di guasto, in ordine crescente [-] (s = larghezza / 0,533 mm, D29)
%   rpm            velocita' [giri/min]
%   n_run_guasto   ripetizioni per ogni (severita', velocita')            = 5
%   n_run_sano     rumori diversi per l'unica simulazione sana per velocita' = 15
%   sano           true se il gruppo contiene anche le prove sane
%   carico_N       carico radiale per cuscinetto [N]; [] = quello dei parametri (150 N, D10)
%   scarto_seed    numero sommato al seed (D57: i gruppi a carico diverso non riusano
%                  i numeri casuali del gruppo principale)
%   n_prove        numero di file attesi nel gruppo
%   dir_dati       cartella delle prove (.mat)
%   dir_feature    cartella della tabella delle feature
%   dir_ml_ready   cartella delle tabelle per il ML
%   con_partizioni true solo per il gruppo di allenamento (fold per velocita')
%
% Regola dei seed (D35, invariata): seed = 100000*round(100*s) + rpm + run + scarto_seed;
% seed del rumore = seed + 500000. Nessun livello dista 0,05 da un altro, quindi il seme
% del rumore di una prova non coincide mai con il seme dei colpi di un'altra (D50).

    nomi = {'principale','test_severita','test_velocita','test_carico_740N','test_carico_1480N'};
    if nargin < 1, error('griglia_dataset:argomento', 'Indicare il gruppo oppure ''elenco''.'); end
    gruppo = char(gruppo);
    if strcmp(gruppo, 'elenco'), G = nomi; return, end

    % --- livelli e velocita' (decisioni nel registro: D35, D50, D51)
    sev_D35  = [0.20 0.33 0.50 0.67 0.83 1.00];   % griglia iniziale (0,33 / 0,67 / 1 = difetti CWRU)
    sev_D50  = [0.10 0.40 0.60 0.75 0.90];        % livelli di allenamento aggiunti (D50)
    sev_test = [0.27 0.79];                       % livelli di verifica, mai in allenamento (D50)
    rpm_all  = [1500 1800 2000 3000];             % velocita' di allenamento (D35)
    rpm_test = [2500 4000];                       % velocita' di verifica, mai in allenamento (D51)

    G = struct('nome',gruppo, 'severita',[], 'rpm',[], 'n_run_guasto',5, 'n_run_sano',15, ...
               'sano',true, 'carico_N',[], 'scarto_seed',0);
    switch gruppo
        case 'principale'
            G.severita = sort([sev_D35 sev_D50]);           G.rpm = rpm_all;
            cart = 'dataset';                               sub = '';
        case 'test_severita'
            G.severita = sev_test;                          G.rpm = rpm_all;   G.sano = false;
            cart = 'dataset_test_severita';                 sub = gruppo;
        case 'test_velocita'
            G.severita = sort([sev_D35 sev_D50 sev_test]);  G.rpm = rpm_test;
            cart = 'dataset_test_velocita';                 sub = gruppo;
        case 'test_carico_740N'      % 0,05*C, C = 14,8 kN (limite classe "leggero", catalogo SKF p. 148)
            G.severita = sort([sev_D35 sev_D50 sev_test]);  G.rpm = rpm_all;
            G.carico_N = 740;   G.scarto_seed = 10000;
            cart = 'dataset_test_carico_740N';              sub = gruppo;
        case 'test_carico_1480N'     % 0,1*C (limite classe "normale")
            G.severita = sort([sev_D35 sev_D50 sev_test]);  G.rpm = rpm_all;
            G.carico_N = 1480;  G.scarto_seed = 20000;
            cart = 'dataset_test_carico_1480N';             sub = gruppo;
        otherwise
            error('griglia_dataset:gruppo', 'Gruppo sconosciuto: %s (validi: %s)', gruppo, strjoin(nomi, ', '));
    end

    root = fileparts(fileparts(mfilename('fullpath')));
    G.n_prove        = numel(G.severita)*numel(G.rpm)*G.n_run_guasto + G.sano*G.n_run_sano*numel(G.rpm);
    G.dir_dati       = fullfile(root, 'dati', cart);
    G.dir_feature    = fullfile(root, 'dati', 'dataset_features', sub);
    if isempty(sub), G.dir_ml_ready = fullfile(root, 'dati', 'dataset_features', 'ml_ready');
    else,            G.dir_ml_ready = fullfile(root, 'dati', 'dataset_features', 'ml_ready', sub);
    end
    G.con_partizioni = strcmp(gruppo, 'principale');
end
