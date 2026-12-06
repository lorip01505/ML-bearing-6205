function lancia_notte_v3(gruppo, n_worker, ore)
%LANCIA_NOTTE_V3  Avvia n_worker processi MATLAB in background che simulano il piano di un gruppo.
%
%   lancia_notte_v3({'principale','test'}, 4, 7.5)    % comando di ogni notte (planning/piano_risimulazione.md)
%   lancia_notte_v3('principale', 4)                  % senza limite di tempo
%
% gruppo: un gruppo o un elenco (eseguiti in ordine); ore: dopo queste ore i processi non iniziano
% prove nuove e si chiudono (facoltativo, default senza limite).
%
% Ogni processo gira minimizzato ("v3 worker <N>") e si chiude da solo alla fine. Si puo'
% chiudere questo MATLAB e lasciare il PC acceso: i processi continuano. Se vengono interrotti, si
% rilanciano con lo stesso comando e ripartono dalle prove mancanti.
% Avanzamento: stato_dataset_v3(gruppo).
% MEMORIA (misurata il 03/12 dopo il blocco del PC con 10 processi): ~3 GB per processo; con 4
% processi la RAM libera resta sopra 6,5 GB (su 31,4). Non usarne piu' di 4-5 su questo PC.
% I processi partono a 20 s di distanza (la prima prova di ognuno compila il modello).
    if nargin < 2, n_worker = 4; end
    if nargin < 3, ore = Inf; end
    gruppi = cellstr(gruppo);
    lista = sprintf('''%s'',', gruppi{:});  lista = ['{' lista(1:end-1) '}'];
    if isinf(ore), s_ore = 'Inf'; else, s_ore = sprintf('%g', ore); end
    root = fileparts(fileparts(mfilename('fullpath')));
    exe  = fullfile(matlabroot, 'bin', 'matlab.exe');
    for w = 1:n_worker
        cmd = sprintf('start "v3 worker %d" /min "%s" -batch "cd(''%s''); setup_progetto; genera_dataset_v3(%d,%d,%s,%s)"', ...
            w, exe, root, w, n_worker, lista, s_ore);
        system(cmd);
        pause(20);
    end
    fprintf('Avviati %d processi per %s, limite %s ore (%s)\n', n_worker, lista, s_ore, char(datetime('now')));
end
