%% costruisci_tabella_feature.m
% Fase 3: dalle 180 prove di dati/dataset/ alla tabella delle feature.
% Una riga per prova; colonne = feature (estrai_feature.m) + etichette
% (classe, severity, rpm, run, file). Canale usato: acc_y_mis (con rumore).
% Output: dati/feature/feature_tabella.mat (T, PF) e .csv, feature_log.txt
% Durata: ~10-15 s in tutto (0,05-0,1 s per prova).
% Se superasse ~60 s in una chiamata MCP, lanciarlo in un processo separato
% (vedi STATO_PROGETTO.md).

%% Percorsi, costruiti dalla root del progetto
% mfilename('fullpath') = .../script/costruisci_tabella_feature
% due fileparts risalgono a .../progetto diagnostica+AI
root = fileparts(fileparts(mfilename('fullpath')));
dir_in  = fullfile(root,'dati',['dataset']);
dir_out = fullfile(root,'dati','dataset_features');  if ~exist(dir_out,'dir'), mkdir(dir_out); end
flog = fullfile(dir_out,'feature_log.txt');

%% Parametri e lista dei file
params_feature;                         % crea la struttura PF
L = dir(fullfile(dir_in,'*.mat'));       % le 180 prove (dataset_indice.csv non e' .mat)
fid = fopen(flog,'w');
fprintf(fid,'Estrazione feature - %s - %d file\n', string(datetime('now')), numel(L));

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
T = vertcat(righe{:});                           % 180 righe x 24 colonne
% classe come categorica con ordine fisso sano < lieve < grave
T.classe = categorical(T.classe, {'sano','lieve','grave'});
T = sortrows(T, {'classe','severity','rpm','run'});

%% Controlli minimi nel log
fprintf(fid,'Tempo totale: %.1f s\n', toc);
fprintf(fid,'Righe: %d, colonne: %d (di cui feature: %d)\n', height(T), width(T), width(T)-5);
fprintf(fid,'Classi: %s\n', strjoin(string(countcats(T.classe))', ' / '));   % atteso 60 / 60 / 60
fprintf(fid,'NaN presenti: %d\n', nnz(ismissing(T(:,6:end))));               % atteso 0
fclose(fid);

%% Salvataggio: .mat per MATLAB (con i parametri usati), .csv per Python
save(fullfile(dir_out,'feature_tabella.mat'), 'T', 'PF');
writetable(T, fullfile(dir_out,'feature_tabella.csv'));
fprintf('Tabella feature salvata: %d x %d\n', height(T), width(T));
