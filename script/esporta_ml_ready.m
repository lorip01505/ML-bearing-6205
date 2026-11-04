function esporta_ml_ready(gruppo)
%% esporta_ml_ready.m
% Dalla tabella canonica delle feature alle tabelle per il ML (guida
% report/guida_preparazione_dati_ml.md). Non ricalcola le feature.
%
%   esporta_ml_ready                    % gruppo 'principale' (allenamento)
%   esporta_ml_ready('test_severita')   % oppure 'test_velocita'
%
% Uscite:
%   'principale'     dati/dataset_features/ml_ready/                input, target, metadata, split
%   'test_severita'  dati/dataset_features/ml_ready/test_severita/  input, target, metadata
%   'test_velocita'  dati/dataset_features/ml_ready/test_velocita/  input, target, metadata
%   'test_carico_740N', 'test_carico_1480N' (D57)
%                    dati/dataset_features/ml_ready/test_carico_<N>/ input, target, metadata
% I gruppi di test NON hanno partizioni: si usano solo per la verifica finale,
% con un modello allenato su tutto il gruppo principale (D50, D51).
% (20/10/2026: da script a funzione con il gruppo come argomento; controlli
%  adattati alla griglia D35 + D50 / D51; tabelle e colonne invariate.)

if nargin < 1, gruppo = 'principale'; end
root = fileparts(fileparts(mfilename('fullpath')));
dirF = fullfile(root,'dati','dataset_features');

% griglia attesa di ogni gruppo (deve coincidere con genera_dataset.m)
sev_D35  = [0.20 0.33 0.50 0.67 0.83 1.00];
sev_D50  = [0.10 0.40 0.60 0.75 0.90];
sev_test = [0.27 0.79];
switch gruppo
    case 'principale'
        dir_tab = dirF;                          out = fullfile(dirF,'ml_ready');
        sev_att = sort([sev_D35 sev_D50]);       rpm_att = [1500 1800 2000 3000];  sano = true;
    case 'test_severita'
        dir_tab = fullfile(dirF,'test_severita'); out = fullfile(dirF,'ml_ready','test_severita');
        sev_att = sev_test;                      rpm_att = [1500 1800 2000 3000];  sano = false;
    case 'test_velocita'
        dir_tab = fullfile(dirF,'test_velocita'); out = fullfile(dirF,'ml_ready','test_velocita');
        sev_att = sort([sev_D35 sev_D50 sev_test]); rpm_att = [2500 4000];         sano = true;
    case {'test_carico_740N','test_carico_1480N'}
        dir_tab = fullfile(dirF,gruppo);         out = fullfile(dirF,'ml_ready',gruppo);
        sev_att = sort([sev_D35 sev_D50 sev_test]); rpm_att = [1500 1800 2000 3000];  sano = true;
    otherwise
        error('Gruppo sconosciuto: %s', gruppo);
end
load(fullfile(dir_tab,'feature_tabella.mat'), 'T');

featureVars = {'rms','kurtosis','skewness','crest','picco_picco', ...
    'rms_banda_inv','frac_1_2k','frac_2_3k','frac_3_4k','frac_4_5k5', ...
    'env_bpfo_1x','env_bpfo_1x_rel','env_bpfo_2x','env_bpfo_2x_rel', ...
    'env_bpfo_3x','env_bpfo_3x_rel','dur_picco_ms','intervallo_rel', ...
    'cv_intervallo'};

sample_id = string(T.file);
classe    = string(T.classe);

%% Controlli sulla tabella canonica (si ferma se qualcosa non torna)
n_att = numel(sev_att)*numel(rpm_att)*5 + sano*15*numel(rpm_att);
A = T{:, featureVars};
assert(height(T) == n_att, 'Attese %d prove, trovate %d', n_att, height(T));
assert(numel(unique(sample_id)) == height(T), 'sample_id non univoci');
assert(all(isfinite(A(:))), 'NaN o Inf nelle feature');
assert(all(std(A) > 0), 'Feature costanti');
assert(all(abs(sum(T{:,{'frac_1_2k','frac_2_3k','frac_3_4k','frac_4_5k5'}},2) - 1) < 1e-6), ...
       'Frazioni di banda che non sommano a 1');
assert(isequal(unique(T.rpm)', rpm_att), 'Velocita'' diverse da quelle attese');
assert(isequal(round(100*unique(T.severity(T.severity > 0)))', round(100*sev_att)), ...
       'Livelli di severita'' diversi da quelli attesi');
G = groupcounts(T(T.severity > 0,:), {'severity','rpm'});
assert(all(G.GroupCount == 5), 'Severita'' non bilanciate per velocita''');
if sano
    G = groupcounts(T(T.severity == 0,:), 'rpm');
    assert(all(G.GroupCount == 15), 'Sani non bilanciati per velocita''');
else
    assert(~any(T.severity == 0), 'Sani inattesi');
end
% classe coerente con la severita' (D34)
cl_att = repmat("lieve", height(T), 1);  cl_att(T.severity == 0) = "sano";  cl_att(T.severity > 0.5) = "grave";
assert(isequal(classe, cl_att), 'Classe incoerente con la severita''');

%% Tabelle
X = [table(sample_id), T(:, featureVars)];
X_rpm = [X, table(T.rpm, 'VariableNames', {'rpm'})];

Y_classe   = table(sample_id, classe, 'VariableNames', {'sample_id','classe'});
Y_severita = table(sample_id, T.severity, 'VariableNames', {'sample_id','severity'});
Metadata   = table(sample_id, string(T.file), classe, T.severity, T.rpm, T.run, ...
    'VariableNames', {'sample_id','file','classe','severity','rpm','run'});

%% Salvataggio
sub = {'input','target','metadata'};
if strcmp(gruppo,'principale'), sub{end+1} = 'split'; end
for k = 1:numel(sub), if ~exist(fullfile(out,sub{k}),'dir'), mkdir(fullfile(out,sub{k})); end, end
writetable(X,          fullfile(out,'input','X_features.csv'));
writetable(X_rpm,      fullfile(out,'input','X_features_con_rpm.csv'));
writetable(Y_classe,   fullfile(out,'target','y_classe.csv'));
writetable(Y_severita, fullfile(out,'target','y_severita.csv'));
writetable(Metadata,   fullfile(out,'metadata','prove.csv'));

if strcmp(gruppo,'principale')
    % Partizioni leave-one-speed-out: fold = velocita' tenuta fuori come test
    vel  = [1500 1800 2000 3000];
    fold = zeros(height(T),1);
    for k = 1:numel(vel), fold(T.rpm == vel(k)) = k; end
    Split = table(sample_id, T.rpm, fold, 'VariableNames', {'sample_id','rpm','fold'});
    writetable(Split, fullfile(out,'split','fold_velocita.csv'));
end
fprintf('ml_ready (%s) esportato in %s (%d prove, %d feature)\n', gruppo, out, height(X), numel(featureVars));
end
