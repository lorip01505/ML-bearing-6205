% VERIFICA_NOTEBOOK_RIDGE  Replica in MATLAB del notebook ML/classification.ipynb (Fase 4).
%
% Rifà con gli stessi calcoli di scikit-learn i modelli del notebook del collega e stampa i
% numeri che il notebook deve dare (note tecniche Fase 4 §3.4):
%   - Ridge(alpha=1) per la severità, StandardScaler sul solo train, intercetta non penalizzata;
%   - RidgeClassifier(alpha=1): ridge multi-uscita sulle classi codificate +1/-1, classe = uscita massima;
%     con class_weight="balanced" ogni prova pesa N / (3*N_classe) (D53);
%   - train: gruppo principale con i soli sani dei run 01-05 (D52); nei test tutti i sani;
%   - fascia lieve/grave (D55): metà larghezza = 95° percentile dell'errore assoluto sui guasti nella
%     validazione, con l'interpolazione lineare di numpy.percentile (prctile di MATLAB usa un altro
%     metodo e darebbe 0,0644 invece di 0,0637); prova al limite se |s_stimata - 0,5| < delta oppure
%     se classificatore e severità stimata stanno da parti opposte di 0,5.
% Uscite: validazione con una velocità esclusa (le 4 velocità), fascia, e verifica finale su
% test_velocita e test_severita con il modello allenato su tutte le velocità.
%
% Uso: setup_progetto; verifica_notebook_ridge

root = fileparts(fileparts(mfilename('fullpath')));
cartella = fullfile(root, 'dati', 'dataset_features');
P  = readtable(fullfile(cartella, 'feature_tabella.csv'));                    % 280 prove
TV = readtable(fullfile(cartella, 'test_velocita', 'feature_tabella.csv'));   % 160 prove
TS = readtable(fullfile(cartella, 'test_severita', 'feature_tabella.csv'));   % 40 prove

Q = P(P.severity > 0 | P.run <= 5, :);   % D52: train con 5 sani per velocità (240 prove)

% --- Validazione: una velocità esclusa, test con tutte le sue prove ---
fprintf('Validazione (una velocità esclusa)\n');
fprintf('rpm  | prove | MAE     | RMSE   | RMSE guasti | R2      | errori classe (senza / balanced)\n');
rmse_fold = zeros(1, 4); vel = [1500 1800 2000 3000];
pv = []; yv = []; cv = []; ccv = [];   % stime della validazione, per la fascia
for k = 1:numel(vel)
    v = vel(k);
    Tr = Q(Q.rpm ~= v, :);  Te = P(P.rpm == v, :);
    [mr, mc0] = allena(Tr, false);  [~, mc1] = allena(Tr, true);
    p = stima(Te, mr);  y = Te.severity;  g = y > 0;  vera = codice_classe(Te.classe);
    rmse_fold(k) = rms(p - y);
    fprintf('%d | %5d | %.5f | %.4f | %.4f      | %.5f | %d / %d\n', v, height(Te), mean(abs(p - y)), ...
        rmse_fold(k), rms(p(g) - y(g)), r2(p, y), sum(classe(Te, mc0) ~= vera), sum(classe(Te, mc1) ~= vera));
    pv = [pv; p];  yv = [yv; y];  cv = [cv; vera];  ccv = [ccv; classe(Te, mc1)]; %#ok<AGROW>
end
fprintf('RMSE medio sulle 4 velocità: %.4f\n', mean(rmse_fold));

% --- Fascia lieve/grave (D55) ---
e = sort(abs(pv(yv > 0) - yv(yv > 0)));
h = (numel(e) - 1) * 0.95 + 1;                          % percentile lineare come numpy
delta = e(floor(h)) + (h - floor(h)) * (e(ceil(h)) - e(floor(h)));
fprintf('\nFascia: delta = %.4f (prctile di MATLAB: %.4f), %.3f < s < %.3f\n', delta, prctile(e, 95), 0.5 - delta, 0.5 + delta);
stampa_fascia('validazione', pv, ccv, cv, delta);

% --- Verifica finale: modello allenato su tutte le velocità ---
[mr, mc] = allena(Q, true);
gruppi = {'test_velocita', TV; 'test_severita', TS};
for k = 1:2
    T = gruppi{k, 2};  p = stima(T, mr);  y = T.severity;  g = y > 0;
    vera = codice_classe(T.classe);  pc = classe(T, mc);
    fprintf('\n%s: MAE %.5f  MSE %.5f  RMSE %.4f  RMSE guasti %.4f  R2 %.5f  accuracy %.4f (%d errori su %d)\n', ...
        gruppi{k, 1}, mean(abs(p - y)), mean((p - y).^2), rms(p - y), rms(p(g) - y(g)), r2(p, y), ...
        mean(pc == vera), sum(pc ~= vera), height(T));
    for q = find(pc ~= vera)'
        fprintf('   classe sbagliata: %s (severità stimata %.3f)\n', T.file{q}, p(q));
    end
    stampa_fascia(gruppi{k, 1}, p, pc, vera, delta);
    % errore per livello di severità
    livelli = unique(y);
    for i = 1:numel(livelli)
        m = abs(y - livelli(i)) < 1e-9;
        fprintf('   s = %.2f: %2d prove, stima media %.3f, errore medio %.3f\n', ...
            livelli(i), sum(m), mean(p(m)), mean(abs(p(m) - y(m))));
    end
end

% ---------------------------------------------------------------------------------------------
function stampa_fascia(nome, p, pc, vera, delta)
    % Conteggi con la fascia (D55): prove decise giuste / sbagliate e prove al limite (lieve/grave)
    al_limite = abs(p - 0.5) < delta | ((pc == 2) ~= (p > 0.5));
    giuste = pc == vera;
    fprintf('   fascia %s: decise %d (giuste %d, sbagliate %d), al limite %d (di cui errori del classificatore %d)\n', ...
        nome, sum(~al_limite), sum(~al_limite & giuste), sum(~al_limite & ~giuste), sum(al_limite), sum(al_limite & ~giuste));
end

function c = codice_classe(nomi)
    % 0 sano, 1 lieve, 2 grave (come dizio nel notebook)
    c = zeros(numel(nomi), 1);
    c(strcmp(nomi, 'lieve')) = 1;
    c(strcmp(nomi, 'grave')) = 2;
end

function X = feature(T)
    X = T{:, 6:end};   % le 19 feature: dopo file, classe, severity, rpm, run
end

function v = r2(p, y)
    v = 1 - sum((y - p).^2) / sum((y - mean(y)).^2);
end

function p = stima(T, mr)
    p = ((feature(T) - mr.mu) ./ mr.sd) * mr.b + mr.c;
end

function c = classe(T, mc)
    [~, c] = max(((feature(T) - mc.mu) ./ mc.sd) * mc.B + mc.c, [], 2);
    c = c - 1;
end

function [mr, mc] = allena(T, bilanciato)
    % Standardizzazione come StandardScaler (deviazione standard con 1/N)
    X = feature(T);  mu = mean(X);  sd = std(X, 1);  Z = (X - mu) ./ sd;
    I = eye(size(Z, 2));   % alpha = 1

    % Regressione della severità: ridge senza pesi, intercetta non penalizzata
    zr = mean(Z);  Zr = Z - zr;  y = T.severity;
    b = (Zr' * Zr + I) \ (Zr' * (y - mean(y)));
    mr = struct('mu', mu, 'sd', sd, 'b', b, 'c', mean(y) - zr * b);

    % Classificatore: ridge sulle tre colonne +1/-1, eventualmente con pesi per classe (D53)
    cl = codice_classe(T.classe);  w = ones(numel(cl), 1);
    if bilanciato
        n = histcounts(cl, -0.5:1:2.5)';
        w = numel(cl) ./ (3 * n(cl + 1));
    end
    Y = -ones(numel(cl), 3);  Y(sub2ind(size(Y), (1:numel(cl))', cl + 1)) = 1;
    W = diag(w);  zm = (w' * Z) / sum(w);  Zc = Z - zm;  Ym = (w' * Y) / sum(w);
    B = (Zc' * W * Zc + I) \ (Zc' * W * (Y - Ym));
    mc = struct('mu', mu, 'sd', sd, 'B', B, 'c', Ym - zm * B);
end
