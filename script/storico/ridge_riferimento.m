function R = ridge_riferimento()
%RIDGE_RIFERIMENTO  Il modello di riferimento della Fase 4 (ridge), replicato in MATLAB.
%
%   R = ridge_riferimento();          % struct di funzioni
%   [mr, mc] = R.allena(Ttrain, true);
%   s_stimata = R.stima(Ttest, mr);
%
% A COSA SERVE
%   Contiene UNA SOLA VOLTA i calcoli con cui MATLAB replica i modelli di
%   ML/storico/classification.ipynb (scikit-learn): Ridge(alpha = 1) per la severita' e
%   RidgeClassifier(alpha = 1) per la classe, con StandardScaler sul solo train.
%   Li usano script/verifiche/verifica_notebook_ridge.m e script/verifiche/valuta_test_carico.m, che prima
%   dell'11/11/2026 avevano ciascuno una copia identica di queste funzioni.
%
% USCITA: struct R con i campi (funzioni)
%   R.etichette                 nomi delle 5 colonne che NON sono feature
%   X  = R.feature(T)           matrice delle feature (tutte le colonne tranne le etichette)
%   c  = R.codice_classe(nomi)  0 sano, 1 lieve, 2 grave (come nel notebook)
%   [mr, mc] = R.allena(T, bilanciato)
%                               mr: regressore della severita'; mc: classificatore.
%                               bilanciato = true -> class_weight="balanced" (D53)
%   p  = R.stima(T, mr)         severita' stimata [-]
%   c  = R.classe(T, mc)        classe stimata (0/1/2)
%   v  = R.r2(p, y)             coefficiente di determinazione
%   d  = R.percentile_numpy(e, q)
%                               percentile q (0-100) con l'interpolazione lineare di
%                               numpy.percentile (prctile di MATLAB usa un altro metodo
%                               e per la fascia D55 darebbe 0,0644 invece di 0,0637)
%
% Le tabelle T sono quelle di feature_tabella.csv: 5 etichette (file, classe, severity,
% rpm, run) + feature. Le feature si prendono PER NOME (tutto cio' che non e' etichetta),
% non per posizione.
% Dettagli dei calcoli: note tecniche Fase 4 §1 e §3.

    R.etichette        = {'file','classe','severity','rpm','run'};
    R.feature          = @feature;
    R.codice_classe    = @codice_classe;
    R.allena           = @allena;
    R.stima            = @stima;
    R.classe           = @classe;
    R.r2               = @r2;
    R.percentile_numpy = @percentile_numpy;
end

function X = feature(T)
    % le feature: tutte le colonne che non sono etichette, nell'ordine della tabella
    etichette = {'file','classe','severity','rpm','run'};
    X = T{:, ~ismember(T.Properties.VariableNames, etichette)};
end

function c = codice_classe(nomi)
    % 0 sano, 1 lieve, 2 grave (come dizio nel notebook)
    nomi = cellstr(string(nomi));
    c = zeros(numel(nomi), 1);
    c(strcmp(nomi, 'lieve')) = 1;
    c(strcmp(nomi, 'grave')) = 2;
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

function d = percentile_numpy(e, q)
    % interpolazione lineare fra i valori ordinati, posizione (n - 1)*q/100 (da 0)
    e = sort(e(:));
    h = (numel(e) - 1) * q/100 + 1;
    d = e(floor(h)) + (h - floor(h)) * (e(ceil(h)) - e(floor(h)));
end

function [mr, mc] = allena(T, bilanciato)
    % Standardizzazione come StandardScaler (deviazione standard con 1/N)
    X = feature(T);  mu = mean(X);  sd = std(X, 1);  Z = (X - mu) ./ sd;
    I = eye(size(Z, 2));   % alpha = 1

    % Regressione della severita': ridge senza pesi, intercetta non penalizzata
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
