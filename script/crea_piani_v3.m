%% crea_piani_v3.m
% Scrive i piani del dataset v3 (D69): una riga per simulazione, parametri gia' sorteggiati.
%   pilota      2 per fascia (14 prove): prova della catena completa (codice), NON entra nel dataset
%   principale  1000 per fascia (7000 prove): allenamento e validazione
%   test        150 per fascia (1050 prove): verifica finale, mai usato per scegliere nulla
% Semi diversi per gruppo -> macchine diverse. Si lancia UNA volta: i piani non vanno riscritti
% dopo l'inizio delle simulazioni (le prove gia' fatte non corrisponderebbero piu').
root = fileparts(fileparts(mfilename('fullpath')));
dird = fullfile(root,'dati','dataset_v3');  if ~exist(dird,'dir'), mkdir(dird); end
gruppi = {'pilota', 2, 2026120301; 'principale', 1000, 2026120302; 'test', 150, 2026120303};
for g = 1:size(gruppi,1)
    f = fullfile(dird, sprintf('piano_%s.csv', gruppi{g,1}));
    if exist(f,'file'), fprintf('%s esiste gia'': non lo riscrivo\n', f); continue, end
    T = piano_dataset_v3(gruppi{g,2}, gruppi{g,1}, gruppi{g,3});
    writetable(T, f);
    fprintf('%s: %d prove\n', f, height(T));
end
