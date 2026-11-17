function T = costruisci_feature_cwru()
%% COSTRUISCI_FEATURE_CWRU  Estrae le feature dai record CWRU disponibili.
%
% Uso, dalla root del progetto: addpath('script'); addpath('modello');
%   T = costruisci_feature_cwru
% Output: dati/cwru/feature_tabella_cwru.csv
%
% I record non si suddividono fra train e test: questo file è una verifica
% esterna della rete allenata solo sul simulato. Le finestre dello stesso
% record restano identificate da record_id e vanno aggregate nei risultati.

root = fileparts(fileparts(mfilename('fullpath')));
dir_cwru = fullfile(root, 'dati', 'cwru');
files = {'97','98','99','100','130','197','234'};
classi = {'sano','sano','sano','sano','lieve','grave','grave'};
severity = [0, 0, 0, 0, 0.33, 0.67, 1.00];
Fs = 12000;
N_window = 2*Fs;
params_feature;

righe = {};
for i = 1:numel(files)
    id = files{i};
    prefisso = ['X' sprintf('%03d', str2double(id))];
    D = load(fullfile(dir_cwru, [id '.mat']));
    campo = [prefisso '_DE_time'];
    assert(isfield(D, campo), 'Nel file %s manca la variabile %s.', id, campo);
    raw = D.(campo);
    x = double(raw(:))*9.81;

    campo_rpm = [prefisso 'RPM'];
    if isfield(D, campo_rpm)
        rpm = double(D.(campo_rpm));
    else
        rpm = 1797;
    end
    n_window = floor(numel(x)/N_window);
    assert(n_window > 0, 'Il file %s non contiene una finestra completa di 2 s.', id);

    for k = 1:n_window
        idx = (k-1)*N_window + (1:N_window);
        F = estrai_feature(x(idx), Fs, rpm, PF);
        F = rmfield(F, 'rpm');
        E = struct('file', string([id '.mat']), 'record_id', string(id), ...
            'segmento', k, 'classe', string(classi{i}), ...
            'severity', severity(i), 'rpm', rpm, 'run', k);
        righe{end+1,1} = [struct2table(E), struct2table(F)]; %#ok<AGROW>
    end
end

T = vertcat(righe{:});
T.classe = categorical(T.classe, {'sano','lieve','grave'});
out = fullfile(dir_cwru, 'feature_tabella_cwru.csv');
writetable(T, out);
fprintf('Feature CWRU: %d finestre, %d record; salvate in %s\n', ...
    height(T), numel(files), out);
end
