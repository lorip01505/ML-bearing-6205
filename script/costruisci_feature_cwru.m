function T = costruisci_feature_cwru(gruppo)
%% COSTRUISCI_FEATURE_CWRU  Estrae le feature dai record CWRU disponibili.
%
% Uso, dalla root del progetto: addpath('script'); addpath('modello');
%   T = costruisci_feature_cwru             % i 7 record di dati/cwru (gruppo 'base')
%   T = costruisci_feature_cwru('hp0_48k')  % 135, 201, 238 di dati/cwru_esteso (D60)
% Output: dati/cwru/feature_tabella_cwru.csv (base)
%         dati/cwru/feature_tabella_cwru_hp0_48k.csv (hp0_48k)
%
% I record non si suddividono fra train e test: questo file è una verifica
% esterna della rete allenata solo sul simulato. Le finestre dello stesso
% record restano identificate da record_id e vanno aggregate nei risultati.
%
% Gruppo 'hp0_48k': gli stessi tre difetti di 130/197/234 (0 hp), registrati
% a 48 kHz. Fanno parte dei dati di messa a punto (A09, D60). I record a
% 1-3 hp di dati/cwru_esteso sono il test cieco: questo script NON li legge.

% params_feature va chiamato PRIMA di definire le variabili dello script:
% richiama params_modello_sano, che crea anche Fs = 20000 e rpm = 1800.
% Fino al 17/11/2026 era chiamato dopo Fs = 12000 e lo sovrascriveva: tutte
% le feature CWRU erano calcolate con Fs = 20000 (note tecniche Fase 4 §8).
params_feature;

if nargin < 1, gruppo = 'base'; end
root = fileparts(fileparts(mfilename('fullpath')));

switch gruppo
    case 'base'
        dir_cwru = fullfile(root, 'dati', 'cwru');
        files = {'97','98','99','100','130','197','234'};
        classi = {'sano','sano','sano','sano','lieve','grave','grave'};
        severity = [0, 0, 0, 0, 0.33, 0.67, 1.00];
        % I sani CWRU (97-100) sono campionati a 48 kHz, i guasti a 12 kHz:
        % verificato il 17/11/2026 dalla riga a 1x dello spettro (29,91 Hz per il
        % 97 a 1796 rpm solo con 48 kHz) e dalla durata (~10 s come gli altri record).
        Fs_file = [48000, 48000, 48000, 48000, 12000, 12000, 12000];
        % Velocità dalla tabella del sito CWRU (0/1/2/3 hp -> 1797/1772/1750/1730 rpm),
        % usata solo se nel file manca il campo RPM (succede per 98 e 99).
        rpm_sito = [1797, 1772, 1750, 1730, 1797, 1797, 1797];
        nome_out = 'feature_tabella_cwru.csv';
    case 'hp0_48k'
        dir_cwru = fullfile(root, 'dati', 'cwru_esteso');
        files = {'135','201','238'};               % 0,007" / 0,014" / 0,021" a ore 6, 0 hp
        classi = {'lieve','grave','grave'};
        severity = [0.33, 0.67, 1.00];
        Fs_file = [48000, 48000, 48000];           % pagina "48k drive end" del sito CWRU
        rpm_sito = [1797, 1797, 1797];             % tutti hanno il campo RPM (1796)
        nome_out = 'feature_tabella_cwru_hp0_48k.csv';
    otherwise
        error('Gruppo CWRU sconosciuto: %s (validi: base, hp0_48k).', gruppo);
end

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
        rpm = rpm_sito(i);
    end
    Fs = Fs_file(i);
    N_window = 2*Fs;                    % finestre da 2 s, come le prove simulate
    n_window = floor(numel(x)/N_window);
    assert(n_window > 0, 'Il file %s non contiene una finestra completa di 2 s.', id);

    for k = 1:n_window
        idx = (k-1)*N_window + (1:N_window);
        F = estrai_feature(x(idx), Fs, rpm, PF);
        F = rmfield(F, 'rpm');
        E = struct('file', string([id '.mat']), 'record_id', string(id), ...
            'segmento', k, 'classe', string(classi{i}), ...
            'severity', severity(i), 'rpm', rpm, 'run', k, 'Fs', Fs);
        righe{end+1,1} = [struct2table(E), struct2table(F)]; %#ok<AGROW>
    end
end

T = vertcat(righe{:});
T.classe = categorical(T.classe, {'sano','lieve','grave'});
out = fullfile(root, 'dati', 'cwru', nome_out);
writetable(T, out);
fprintf('Feature CWRU (%s): %d finestre, %d record; salvate in %s\n', ...
    gruppo, height(T), numel(files), out);
end
