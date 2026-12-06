function stato_dataset_v3(gruppo, n_worker)
%STATO_DATASET_V3  Avanzamento di un gruppo del dataset v3: prove fatte, errori, tempo medio, ore mancanti.
%   stato_dataset_v3('principale')
%   stato_dataset_v3({'principale','test'}, 4)    % n_worker: per stimare le ore che mancano
    if nargin < 2, n_worker = 4; end
    if iscell(gruppo) || isstring(gruppo)
        for g = cellstr(gruppo), stato_dataset_v3(g{1}, n_worker); end
        return
    end
    root = fileparts(fileparts(mfilename('fullpath')));
    dird = fullfile(root,'dati','dataset_v3');
    T = readtable(fullfile(dird, sprintf('piano_%s.csv', gruppo)), 'TextType','char');
    fatti = numel(dir(fullfile(dird, gruppo, '*.mat')));
    L = dir(fullfile(dird, sprintf('log_%s_worker*.txt', gruppo)));
    n_err = 0;  tt = [];
    for i = 1:numel(L)
        s = fileread(fullfile(L(i).folder, L(i).name));
        n_err = n_err + numel(strfind(s, 'ERRORE'));
        t = regexp(s, ': (\d+) s, rms', 'tokens');
        tt = [tt; cellfun(@(c) str2double(c{1}), t)']; %#ok<AGROW>
    end
    tm = mean(tt);  if isempty(tt), tm = NaN; end
    fprintf('Gruppo %s: %d / %d prove fatte (%.1f %%), errori nei log: %d, tempo medio per prova %.0f s, ', ...
        gruppo, fatti, height(T), 100*fatti/height(T), n_err, tm);
    fprintf('mancano ~%.1f ore con %d processi\n', (height(T) - fatti)*tm/n_worker/3600, n_worker);
    tmp = dir(fullfile(dird, gruppo, '*_tmp.mat'));
    if ~isempty(tmp), fprintf('  (%d file temporanei di prove interrotte: si possono cancellare)\n', numel(tmp)); end
end
