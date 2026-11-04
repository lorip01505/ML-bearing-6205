function T = costruisci_tabella_feature(gruppo)
%% costruisci_tabella_feature.m
% Fase 3: dalle prove di un gruppo del dataset alla tabella delle feature.
% Una riga per prova; colonne = feature (estrai_feature.m) + etichette
% (classe, severity, rpm, run, file). Canale usato: acc_y_mis (con rumore).
%
%   costruisci_tabella_feature                    % gruppo 'principale'
%   costruisci_tabella_feature('test_severita')   % oppure 'test_velocita'
%
% Gruppi (D50, D51; vedi genera_dataset.m):
%   'principale'     dati/dataset/                -> dati/dataset_features/
%   'test_severita'  dati/dataset_test_severita/  -> dati/dataset_features/test_severita/
%   'test_velocita'  dati/dataset_test_velocita/  -> dati/dataset_features/test_velocita/
%   'test_carico_740N', 'test_carico_1480N' (D57)
%                    dati/dataset_test_carico_<N>/ -> dati/dataset_features/test_carico_<N>/
% Output in ogni cartella: feature_tabella.mat (T, PF) e .csv, feature_log.txt
% Durata: 0,05-0,1 s per prova.
% (20/10/2026: da script a funzione con il gruppo come argomento; calcoli invariati.)

if nargin < 1, gruppo = 'principale'; end

%% Percorsi, costruiti dalla root del progetto
% mfilename('fullpath') = .../script/costruisci_tabella_feature
% due fileparts risalgono a .../progetto diagnostica+AI
root = fileparts(fileparts(mfilename('fullpath')));
switch gruppo
    case 'principale',    dir_in = fullfile(root,'dati','dataset');                sub = '';
    case 'test_severita', dir_in = fullfile(root,'dati','dataset_test_severita');  sub = 'test_severita';
    case 'test_velocita', dir_in = fullfile(root,'dati','dataset_test_velocita');  sub = 'test_velocita';
    case {'test_carico_740N','test_carico_1480N'}
                          dir_in = fullfile(root,'dati',['dataset_' gruppo]);      sub = gruppo;
    otherwise, error('Gruppo sconosciuto: %s', gruppo);
end
dir_out = fullfile(root,'dati','dataset_features',sub);  if ~exist(dir_out,'dir'), mkdir(dir_out); end
flog = fullfile(dir_out,'feature_log.txt');

%% Parametri e lista dei file
params_feature;                         % crea la struttura PF
L = dir(fullfile(dir_in,'*_sev*_*rpm_run*.mat'));   % solo le prove (non l'indice .csv)
assert(~isempty(L), 'Nessuna prova in %s', dir_in);
fid = fopen(flog,'w');
fprintf(fid,'Estrazione feature - gruppo %s - %s - %d file\n', gruppo, string(datetime('now')), numel(L));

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

%% Controlli minimi nel log
fprintf(fid,'Tempo totale: %.1f s\n', toc);
fprintf(fid,'Righe: %d, colonne: %d (di cui feature: %d)\n', height(T), width(T), width(T)-5);
fprintf(fid,'Classi (sano / lieve / grave): %s\n', strjoin(string(countcats(T.classe))', ' / '));
fprintf(fid,'NaN presenti: %d\n', nnz(ismissing(T(:,6:end))));               % atteso 0
fclose(fid);

%% Salvataggio: .mat per MATLAB (con i parametri usati), .csv per Python
save(fullfile(dir_out,'feature_tabella.mat'), 'T', 'PF');
writetable(T, fullfile(dir_out,'feature_tabella.csv'));
fprintf('Tabella feature (%s) salvata: %d x %d\n', gruppo, height(T), width(T));
end
