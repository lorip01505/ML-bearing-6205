function esporta_ml_ready(gruppo)
%ESPORTA_ML_READY  Dalla tabella canonica delle feature alle tabelle per il ML.
%
%   esporta_ml_ready                    % gruppo 'principale' (allenamento)
%   esporta_ml_ready('test_severita')   % o un altro gruppo
%
% Non ricalcola le feature: legge feature_tabella.mat del gruppo, la CONTROLLA (si ferma
% con un errore se qualcosa non torna) e scrive le tabelle descritte nella guida
% report/guide/guida_preparazione_dati_ml.md.
%
% INGRESSO
%   gruppo  nome del gruppo (vedi script/storico/griglia_dataset.m): 'principale',
%           'test_severita', 'test_velocita', 'test_carico_740N', 'test_carico_1480N'
%
% FILE SCRITTI in dati/dataset_features/ml_ready/[<gruppo>/]
%   input/X_features.csv           sample_id + 19 feature (unita' in estrai_feature.m)
%   input/X_features_con_rpm.csv   le stesse + rpm [giri/min]
%   target/y_classe.csv            sample_id, classe (sano / lieve / grave)
%   target/y_severita.csv          sample_id, severity [-]
%   metadata/prove.csv             sample_id, file, classe, severity, rpm, run
%   split/fold_velocita.csv        SOLO per 'principale': fold = velocita' tenuta fuori
% I gruppi di test NON hanno partizioni: si usano solo per la verifica finale, con un
% modello allenato su tutto il gruppo principale (D50, D51).
% (20/10/2026: da script a funzione con il gruppo come argomento.
%  11/11/2026: griglia attesa presa da griglia_dataset.m e soglia delle classi da
%  params_guasto.m invece che riscritte qui; tabelle e colonne invariate, verificato
%  confrontando i file prodotti byte per byte.)

    if nargin < 1, gruppo = 'principale'; end
    params_guasto;                                   % solo per soglia_lieve_grave (D34)
    G = griglia_dataset(gruppo);                     % griglia attesa e cartelle
    f_tab = fullfile(G.dir_feature,'feature_tabella.mat');
    assert(exist(f_tab,'file') == 2, 'Tabella non trovata: %s (lanciare prima costruisci_tabella_feature)', f_tab);
    S = load(f_tab, 'T');  T = S.T;

    featureVars = {'rms','kurtosis','skewness','crest','picco_picco', ...
        'rms_banda_inv','frac_1_2k','frac_2_3k','frac_3_4k','frac_4_5k5', ...
        'env_bpfo_1x','env_bpfo_1x_rel','env_bpfo_2x','env_bpfo_2x_rel', ...
        'env_bpfo_3x','env_bpfo_3x_rel','dur_picco_ms','intervallo_rel', ...
        'cv_intervallo'};
    manca = setdiff(featureVars, T.Properties.VariableNames);
    assert(isempty(manca), 'Feature mancanti nella tabella: %s', strjoin(manca, ', '));

    sample_id = string(T.file);
    classe    = string(T.classe);

    %% Controlli sulla tabella canonica (si ferma se qualcosa non torna)
    A = T{:, featureVars};
    assert(height(T) == G.n_prove, 'Attese %d prove, trovate %d', G.n_prove, height(T));
    assert(numel(unique(sample_id)) == height(T), 'sample_id non univoci');
    assert(all(isfinite(A(:))), 'NaN o Inf nelle feature');
    assert(all(std(A) > 0), 'Feature costanti');
    assert(all(abs(sum(T{:,{'frac_1_2k','frac_2_3k','frac_3_4k','frac_4_5k5'}},2) - 1) < 1e-6), ...
           'Frazioni di banda che non sommano a 1');
    assert(isequal(unique(T.rpm)', G.rpm), 'Velocita'' diverse da quelle attese');
    assert(isequal(round(100*unique(T.severity(T.severity > 0)))', round(100*G.severita)), ...
           'Livelli di severita'' diversi da quelli attesi');
    C = groupcounts(T(T.severity > 0,:), {'severity','rpm'});
    assert(all(C.GroupCount == G.n_run_guasto), 'Severita'' non bilanciate per velocita''');
    if G.sano
        C = groupcounts(T(T.severity == 0,:), 'rpm');
        assert(all(C.GroupCount == G.n_run_sano), 'Sani non bilanciati per velocita''');
    else
        assert(~any(T.severity == 0), 'Sani inattesi');
    end
    % classe coerente con la severita' (D34)
    cl_att = repmat("lieve", height(T), 1);
    cl_att(T.severity == 0) = "sano";
    cl_att(T.severity > soglia_lieve_grave) = "grave";
    assert(isequal(classe, cl_att), 'Classe incoerente con la severita''');

    %% Tabelle
    X = [table(sample_id), T(:, featureVars)];
    X_rpm = [X, table(T.rpm, 'VariableNames', {'rpm'})];

    Y_classe   = table(sample_id, classe, 'VariableNames', {'sample_id','classe'});
    Y_severita = table(sample_id, T.severity, 'VariableNames', {'sample_id','severity'});
    Metadata   = table(sample_id, string(T.file), classe, T.severity, T.rpm, T.run, ...
        'VariableNames', {'sample_id','file','classe','severity','rpm','run'});

    %% Salvataggio
    out = G.dir_ml_ready;
    sub = {'input','target','metadata'};
    if G.con_partizioni, sub{end+1} = 'split'; end
    for k = 1:numel(sub), if ~exist(fullfile(out,sub{k}),'dir'), mkdir(fullfile(out,sub{k})); end, end
    writetable(X,          fullfile(out,'input','X_features.csv'));
    writetable(X_rpm,      fullfile(out,'input','X_features_con_rpm.csv'));
    writetable(Y_classe,   fullfile(out,'target','y_classe.csv'));
    writetable(Y_severita, fullfile(out,'target','y_severita.csv'));
    writetable(Metadata,   fullfile(out,'metadata','prove.csv'));

    if G.con_partizioni
        % Partizioni leave-one-speed-out: fold = velocita' tenuta fuori come test
        fold = zeros(height(T),1);
        for k = 1:numel(G.rpm), fold(T.rpm == G.rpm(k)) = k; end
        Split = table(sample_id, T.rpm, fold, 'VariableNames', {'sample_id','rpm','fold'});
        writetable(Split, fullfile(out,'split','fold_velocita.csv'));
    end
    fprintf('ml_ready (%s) esportato in %s (%d prove, %d feature)\n', gruppo, out, height(X), numel(featureVars));
end
