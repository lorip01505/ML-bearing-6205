% VALUTA_TEST_CARICO  Verifica della ridge di riferimento su carichi mai visti (D57).
%
% Stesso modello di ML/storico/classification.ipynb e di script/verifiche/verifica_notebook_ridge.m (Ridge alpha = 1
% per la severità, RidgeClassifier bilanciato per la classe, train = gruppo principale con i sani dei
% run 01-05, D52-D53), allenato su tutte e 4 le velocità a 150 N e provato sui gruppi
% test_carico_740N e test_carico_1480N (0,05*C e 0,1*C). Fascia lieve/grave D55 con delta ricavato
% dalla validazione per velocità, come nel notebook.
% Stampa anche la separazione sani/guasti con env_bpfo_1x_rel (come le verifiche della Fase 3).
% I calcoli della ridge stanno in script/storico/ridge_riferimento.m, in comune con
% verifica_notebook_ridge.m (11/11/2026: prima erano copiati qui; numeri stampati identici).
%
% Uso: setup_progetto; valuta_test_carico

root = radice_progetto(mfilename('fullpath'));
R = ridge_riferimento();                                                      % funzioni del modello di riferimento
cartella = fullfile(root, 'dati', 'dataset_features');
P  = readtable(fullfile(cartella, 'feature_tabella.csv'));                    % 280 prove, 150 N
Q  = P(P.severity > 0 | P.run <= 5, :);                                       % D52: 240 prove

% --- delta della fascia dalla validazione per velocità (come nel notebook) ---
pv = []; yv = [];
for v = [1500 1800 2000 3000]
    mr = R.allena(Q(Q.rpm ~= v, :), true);  Te = P(P.rpm == v, :);
    pv = [pv; R.stima(Te, mr)];  yv = [yv; Te.severity]; %#ok<AGROW>
end
delta = R.percentile_numpy(abs(pv(yv > 0) - yv(yv > 0)), 95);
fprintf('delta della fascia (validazione a 150 N): %.4f\n', delta);

% --- modello finale e verifica sui carichi nuovi ---
[mr, mc] = R.allena(Q, true);
for nome = {'test_carico_740N', 'test_carico_1480N'}
    T = readtable(fullfile(cartella, nome{1}, 'feature_tabella.csv'));
    p = R.stima(T, mr);  y = T.severity;  g = y > 0;  vera = R.codice_classe(T.classe);  pc = R.classe(T, mc);
    fprintf('\n%s (%d prove): MAE %.4f  RMSE %.4f  RMSE guasti %.4f  R2 %.4f  accuracy %.4f (%d errori)\n', ...
        nome{1}, height(T), mean(abs(p - y)), rms(p - y), rms(p(g) - y(g)), R.r2(p, y), mean(pc == vera), sum(pc ~= vera));
    M = zeros(3);  for i = 1:numel(vera), M(vera(i) + 1, pc(i) + 1) = M(vera(i) + 1, pc(i) + 1) + 1; end
    fprintf('   matrice di confusione (righe vere sano/lieve/grave): %s\n', mat2str(M));
    al_limite = abs(p - 0.5) < delta | ((pc == 2) ~= (p > 0.5));
    fprintf('   fascia: decise %d (sbagliate %d), al limite %d\n', sum(~al_limite), sum(~al_limite & pc ~= vera), sum(al_limite));
    fprintf('   RMSE per velocità: ');
    for v = [1500 1800 2000 3000], m = T.rpm == v; fprintf('%d rpm %.3f  ', v, rms(p(m) - y(m))); end
    fprintf('\n   stima media dei sani %.3f (max %.3f)\n', mean(p(~g)), max(p(~g)));
    livelli = unique(y(g));
    for i = 1:numel(livelli)
        m = abs(y - livelli(i)) < 1e-9;
        fprintf('   s = %.2f: stima media %.3f, spostamento %+.3f, errore medio %.3f\n', ...
            livelli(i), mean(p(m)), mean(p(m) - y(m)), mean(abs(p(m) - y(m))));
    end
    r = T.env_bpfo_1x_rel;
    fprintf('   env_bpfo_1x_rel: sani max %.4f, guasti min %.4f (rapporto %.1f)\n', max(r(~g)), min(r(g)), min(r(g)) / max(r(~g)));
end

% --- Prova esplorativa: solo feature di "forma" (senza le 6 ampiezze assolute) ---
% Le ampiezze assolute crescono sia con la larghezza del difetto sia con il carico (Q_max ∝ F_load,
% D31); le feature di forma (rapporti, frazioni, statistiche adimensionali, picchi) no, o meno.
ampiezze = {'rms','picco_picco','rms_banda_inv','env_bpfo_1x','env_bpfo_2x','env_bpfo_3x'};
togli = @(T) T(:, ~ismember(T.Properties.VariableNames, ampiezze));
P2 = togli(P);  Q2 = togli(Q);
fprintf('\n=== Solo feature di forma (%d feature) ===\n', width(P2) - 5);
pv = []; yv = []; cv = []; ccv = [];
for v = [1500 1800 2000 3000]
    [mr2, mc2] = R.allena(Q2(Q2.rpm ~= v, :), true);  Te = P2(P2.rpm == v, :);
    p = R.stima(Te, mr2);  pv = [pv; p];  yv = [yv; Te.severity]; %#ok<AGROW>
    cv = [cv; R.codice_classe(Te.classe)];  ccv = [ccv; R.classe(Te, mc2)]; %#ok<AGROW>
    fprintf('validazione %d rpm (150 N): RMSE %.4f\n', v, rms(p - Te.severity));
end
fprintf('validazione: RMSE complessivo %.4f, errori di classe %d su %d\n', rms(pv - yv), sum(ccv ~= cv), numel(cv));
[mr2, mc2] = R.allena(Q2, true);
for nome = {'test_velocita', 'test_severita', 'test_carico_740N', 'test_carico_1480N'}
    T = togli(readtable(fullfile(cartella, nome{1}, 'feature_tabella.csv')));
    p = R.stima(T, mr2);  y = T.severity;  g = y > 0;  vera = R.codice_classe(T.classe);  pc = R.classe(T, mc2);
    fprintf('%s: RMSE %.4f  RMSE guasti %.4f  accuracy %.4f (%d errori)', nome{1}, rms(p - y), rms(p(g) - y(g)), mean(pc == vera), sum(pc ~= vera));
    s1 = abs(y - 1) < 1e-9;  s01 = abs(y - 0.1) < 1e-9;
    if any(s01) && any(s1)      % test_severita non ha questi livelli (prima usciva NaN)
        fprintf('  | s=0,1 stimato %.3f, s=1 stimato %.3f\n', mean(p(s01)), mean(p(s1)));
    else
        fprintf('  | (livelli s = 0,1 e s = 1 non presenti nel gruppo)\n');
    end
end

% --- Prova esplorativa: "non so" con la distanza di Mahalanobis dai dati di allenamento ---
% Soglia ricavata SOLO dalla validazione per velocità: per ogni velocità esclusa si misura la
% distanza delle sue prove dalla distribuzione delle feature (standardizzate) del train del fold;
% soglia = valore massimo osservato. Poi si applica al modello finale sui gruppi di verifica.
% Covarianza regolarizzata (+ 1e-3*I) perché molte feature sono quasi collineari.
dv = [];
for v = [1500 1800 2000 3000]
    Tr = Q(Q.rpm ~= v, :);  Te = P(P.rpm == v, :);
    dv = [dv; mahal_feat(Te, Tr)]; %#ok<AGROW>
end
soglia = max(dv);
fprintf('\n=== "Non so": distanza di Mahalanobis, soglia = massimo della validazione = %.1f ===\n', soglia);
for nome = {'test_velocita', 'test_severita', 'test_carico_740N', 'test_carico_1480N'}
    T = readtable(fullfile(cartella, nome{1}, 'feature_tabella.csv'));
    d = mahal_feat(T, Q);  pc = R.classe(T, mc);  vera = R.codice_classe(T.classe);
    fuori = d > soglia;
    fprintf('%s: segnalate "non so" %d su %d (%.0f %%); errori di classe fra le non segnalate %d\n', ...
        nome{1}, sum(fuori), height(T), 100*mean(fuori), sum(~fuori & pc ~= vera));
end

% ---------------------------------------------------------------------------------------------
function d = mahal_feat(T, Tr)
    % distanza di Mahalanobis delle prove di T dalla distribuzione delle feature di Tr
    R = ridge_riferimento();
    X = R.feature(Tr);  mu = mean(X);  sd = std(X, 1);
    Z = (X - mu) ./ sd;  S = cov(Z) + 1e-3*eye(size(Z, 2));
    Zt = (R.feature(T) - mu) ./ sd;
    d = sqrt(sum((Zt / S) .* Zt, 2));
end
