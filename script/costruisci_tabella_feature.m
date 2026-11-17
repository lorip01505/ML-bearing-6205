function T = costruisci_tabella_feature(gruppo)
%COSTRUISCI_TABELLA_FEATURE  Fase 3: dalle prove di un gruppo alla tabella delle feature.
%
%   T = costruisci_tabella_feature                    % gruppo 'principale'
%   T = costruisci_tabella_feature('test_severita')   % o un altro gruppo
%
% INGRESSO
%   gruppo  nome del gruppo (vedi script/griglia_dataset.m, che definisce anche le cartelle):
%           'principale', 'test_severita', 'test_velocita' (D50, D51),
%           'test_carico_740N', 'test_carico_1480N' (D57)
%
% USCITA
%   T  tabella, una riga per prova: 5 etichette (file, classe, severity [-], rpm
%      [giri/min], run) + 19 feature (estrai_feature.m; unita' nell'intestazione di
%      quella funzione). Canale usato: acc_y_mis (con rumore), in m/s^2.
%
% File scritti nella cartella delle feature del gruppo (dati/dataset_features/[<gruppo>/]):
%   feature_tabella.mat (T, PF), feature_tabella.csv, feature_log.txt
% Durata: 0,05-0,1 s per prova.
% (20/10/2026: da script a funzione con il gruppo come argomento; calcoli invariati.
%  11/11/2026: cartelle prese da griglia_dataset.m, controllo sul numero di prove;
%  calcoli e tabelle invariati, verificato con verifica_regressione_feature.m.)

    if nargin < 1, gruppo = 'principale'; end
    G = griglia_dataset(gruppo);                       % cartelle e numero di prove attese
    etichette = {'file','classe','severity','rpm','run'};

    %% Parametri e lista dei file
    params_feature;                                    % crea la struttura PF
    L = dir(fullfile(G.dir_dati,'*_sev*_*rpm_run*.mat'));   % solo le prove (non l'indice .csv)
    assert(~isempty(L), 'Nessuna prova in %s', G.dir_dati);
    if numel(L) ~= G.n_prove
        warning('costruisci_tabella_feature:numero_prove', ...
            'Gruppo %s: trovate %d prove, attese %d (griglia_dataset.m).', gruppo, numel(L), G.n_prove);
    end
    if ~exist(G.dir_feature,'dir'), mkdir(G.dir_feature); end

    %% Ciclo sulle prove: una riga per file
    righe = cell(numel(L),1);
    tic;
    for i = 1:numel(L)
        % Carico solo cio' che serve: segnale con rumore, Fs e info.
        S = load(fullfile(L(i).folder, L(i).name), 'acc_y_mis', 'Fs', 'info');
        % Le feature vedono SOLO il segnale, Fs e la velocita' ...
        F = estrai_feature(S.acc_y_mis, S.Fs, S.info.rpm, PF);
        F = rmfield(F, 'rpm');                       % rpm entra con le etichette
        % ... le etichette (da info) si attaccano DOPO, in colonne separate.
        E = struct('file', string(L(i).name), 'classe', string(S.info.classe), ...
                   'severity', S.info.severity, 'rpm', S.info.rpm, 'run', S.info.run);
        % riga = [etichette | feature]
        righe{i} = [struct2table(E), struct2table(F)];
    end
    T = vertcat(righe{:});                           % una riga per prova, 24 colonne
    % classe come categorica con ordine fisso sano < lieve < grave
    T.classe = categorical(T.classe, {'sano','lieve','grave'});
    T = sortrows(T, {'classe','severity','rpm','run'});
    nomi_feature = setdiff(T.Properties.VariableNames, etichette, 'stable');

    %% Controlli minimi nel log
    flog = fullfile(G.dir_feature,'feature_log.txt');
    fid = fopen(flog,'w');
    assert(fid > 0, 'Impossibile scrivere il log %s', flog);
    chiudi = onCleanup(@() fclose(fid));             % il file si chiude anche in caso di errore
    fprintf(fid,'Estrazione feature - gruppo %s - %s - %d file\n', gruppo, string(datetime('now')), numel(L));
    fprintf(fid,'Tempo totale: %.1f s\n', toc);
    fprintf(fid,'Righe: %d, colonne: %d (di cui feature: %d)\n', height(T), width(T), numel(nomi_feature));
    fprintf(fid,'Classi (sano / lieve / grave): %s\n', strjoin(string(countcats(T.classe))', ' / '));
    fprintf(fid,'NaN presenti: %d\n', nnz(ismissing(T(:,nomi_feature))));        % atteso 0
    clear chiudi

    %% Salvataggio: .mat per MATLAB (con i parametri usati), .csv per Python
    save(fullfile(G.dir_feature,'feature_tabella.mat'), 'T', 'PF');
    writetable(T, fullfile(G.dir_feature,'feature_tabella.csv'));
    fprintf('Tabella feature (%s) salvata: %d x %d\n', gruppo, height(T), width(T));
end
