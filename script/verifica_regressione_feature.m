function R = verifica_regressione_feature(gruppi, tolleranza)
%VERIFICA_REGRESSIONE_FEATURE  Controlla che il codice delle feature dia ancora le tabelle salvate.
%
%   R = verifica_regressione_feature              % tutti i gruppi presenti in dati/
%   R = verifica_regressione_feature(gruppi)      % es. {'principale','test_severita'}
%   R = verifica_regressione_feature(gruppi, tolleranza)
%
% A COSA SERVE
%   Prova di non regressione: dopo una modifica a estrai_feature.m, params_feature.m
%   o agli script che li usano, ricalcola le feature di ogni prova IN MEMORIA e le
%   confronta con la tabella gia' salvata (feature_tabella.mat). Non scrive e non
%   modifica nessun file di dati. Se il risultato e' "identiche", la modifica non ha
%   cambiato i risultati consegnati.
%
% INGRESSI
%   gruppi      char o cell di char: nomi dei gruppi (vedi griglia_dataset.m).
%               Default: tutti i gruppi di griglia_dataset.
%   tolleranza  differenza relativa massima ammessa [-] (default 0 = identiche bit per bit)
%
% USCITA
%   R  tabella, una riga per gruppo: gruppo, n_prove, n_feature, diff_ass_max
%      [unita' della feature], diff_rel_max [-], feature_peggiore, ok (logico)
%
% Uso tipico:  setup_progetto; R = verifica_regressione_feature
% Durata: circa 0,05-0,1 s per prova (1 000 prove: 1-2 minuti).

    if nargin < 1 || isempty(gruppi), gruppi = griglia_dataset('elenco'); end
    if nargin < 2, tolleranza = 0; end
    if ischar(gruppi) || isstring(gruppi), gruppi = cellstr(gruppi); end

    params_feature;                                    % crea PF (parametri attuali)
    etichette = {'file','classe','severity','rpm','run'};
    R = table('Size',[numel(gruppi) 7], ...
        'VariableTypes',{'string','double','double','double','double','string','logical'}, ...
        'VariableNames',{'gruppo','n_prove','n_feature','diff_ass_max','diff_rel_max','feature_peggiore','ok'});

    for g = 1:numel(gruppi)
        G = griglia_dataset(gruppi{g});
        f_tab = fullfile(G.dir_feature, 'feature_tabella.mat');
        assert(exist(f_tab,'file') == 2, 'Tabella salvata non trovata: %s', f_tab);
        S = load(f_tab, 'T');  T = S.T;
        nomi = setdiff(T.Properties.VariableNames, etichette, 'stable');   % le feature, per nome

        diff_ass = zeros(height(T), numel(nomi));
        diff_rel = zeros(height(T), numel(nomi));
        for i = 1:height(T)
            f_prova = fullfile(G.dir_dati, T.file(i));
            assert(exist(f_prova,'file') == 2, 'Prova non trovata: %s', f_prova);
            P = load(f_prova, 'acc_y_mis', 'Fs', 'info');
            F = estrai_feature(P.acc_y_mis, P.Fs, P.info.rpm, PF);
            nuovo   = cellfun(@(n) F.(n), nomi);
            salvato = T{i, nomi};
            diff_ass(i,:) = abs(nuovo - salvato);
            diff_rel(i,:) = diff_ass(i,:) ./ max(abs(salvato), realmin);
        end
        [peggiore_rel, k] = max(max(diff_rel, [], 1));
        R(g,:) = {string(gruppi{g}), height(T), numel(nomi), max(diff_ass(:)), peggiore_rel, ...
                  string(nomi{k}), peggiore_rel <= tolleranza};
        fprintf('%-18s %4d prove x %2d feature: diff. relativa max %.3g (%s) -> %s\n', ...
            gruppi{g}, height(T), numel(nomi), peggiore_rel, nomi{k}, esito(R.ok(g)));
    end
    if all(R.ok)
        fprintf('Esito: le feature ricalcolate coincidono con le tabelle salvate (tolleranza %.3g).\n', tolleranza);
    else
        warning('verifica_regressione_feature:diverse', ...
            'Le feature ricalcolate NON coincidono con le tabelle salvate in %d gruppi.', nnz(~R.ok));
    end
end

function s = esito(ok)
    if ok, s = 'identiche'; else, s = 'DIVERSE'; end
end
