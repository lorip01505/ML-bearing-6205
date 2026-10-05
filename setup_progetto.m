%% setup_progetto.m
% Da lanciare UNA VOLTA all'inizio di ogni sessione MATLAB, dalla cartella
% principale del progetto:   >> setup_progetto
%
% - aggiunge al path le cartelle con modelli e script
% - manda i file di cache/compilazione di Simulink (slprj, .slxc) in _cache/
%   invece di sporcare la cartella del progetto

root = fileparts(mfilename('fullpath'));
addpath(fullfile(root,'modello'), fullfile(root,'script'));

cache = fullfile(root,'_cache');
if ~exist(cache,'dir'), mkdir(cache); end
Simulink.fileGenControl('set','CacheFolder',cache,'CodeGenFolder',cache, ...
                        'createDir',true,'keepPreviousPath',true);

cd(root);
fprintf('Progetto diagnostica+AI pronto (root: %s)\n', root);
