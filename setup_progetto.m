%% setup_progetto.m
% Da lanciare UNA VOLTA all'inizio di ogni sessione MATLAB, dalla cartella
% principale del progetto:   >> setup_progetto
%
% - aggiunge al path le cartelle con modelli e script
% - manda i file di cache/compilazione di Simulink (slprj, .slxc) in _cache/
%   invece di sporcare la cartella del progetto

root = fileparts(mfilename('fullpath'));
verifica_file_v3(root);
addpath(fullfile(root,'modello'), fullfile(root,'script'));

cache = fullfile(root,'_cache');
if ~exist(cache,'dir'), mkdir(cache); end
Simulink.fileGenControl('set','CacheFolder',cache,'CodeGenFolder',cache, ...
                        'createDir',true,'keepPreviousPath',true);

cd(root);
verifica_percorsi(root);
fprintf('Progetto diagnostica+AI pronto (root: %s)\n', root);

function verifica_file_v3(root)
    % Anche la replica ridotta di strumenti/verifica_v32.py usa questi file.
    file = ["modello/parametri_v3.m", "script/radice_progetto.m", "script/costruisci_tabella_v3.m", ...
            "script/acquisizione.m", "script/estrai_feature_v3.m", ...
            "script/lunghezza_da_spostamento.m", "script/fondo_reale_v3.m"];
    for nome = file
        atteso = fullfile(root, nome);
        assert(isfile(atteso), 'diagnostica:FileMancante', ...
            'File necessario per la v3 assente da questa copia: %s', atteso);
    end
end

function verifica_percorsi(root)
    % La cartella corrente e la cache possono nascondere i file del progetto.
    for cartella = ["modello", "script"]
        file = dir(fullfile(root, cartella, '*.m'));
        for k = 1:numel(file)
            [~, nome] = fileparts(file(k).name);
            atteso = fullfile(file(k).folder, file(k).name);
            trovato = which(nome);
            assert(strcmp(trovato, atteso), 'diagnostica:PercorsoErrato', ...
                'MATLAB risolve %s in "%s". File atteso: %s', nome, trovato, atteso);
        end
    end
end
