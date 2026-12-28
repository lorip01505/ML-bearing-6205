function [h_tab, pas] = profilo_difetto_arrotondato(P, L, D, seed, r_e, opz)
%PROFILO_DIFETTO_ARROTONDATO  Come profilo_difetto (D81), ma con gli spigoli dello sfaldamento
% arrotondati con raggio r_e (prova del colpo, note tecniche Fase 6 §8.13, 17/12/2026).
%
%   [h_tab, pas] = profilo_difetto_arrotondato(P, L, D, seed, r_e)
%
% r_e [m] raggio di arrotondamento degli spigoli: SCELTA DI PROVA SENZA FONTE (l'arrotondamento
% con l'uso e' documentato, il suo raggio no). Con r_e = 0 il risultato e' identico a
% profilo_difetto (verificato in prova_colpo_v3).
%
% GEOMETRIA. Superficie della pista dentro lo sfaldamento, profondita' s(xi) >= 0, 0 <= xi <= L:
%   s(xi) = min( D, r_e - sqrt(r_e^2 - xi^2), r_e - sqrt(r_e^2 - (L - xi)^2) )
% (spigolo arrotondato = arco di raggio r_e che scende dalla pista al fondo). La sfera (raggio
% equivalente R = R_eff nel senso di rotolamento) con il punto piu' basso in x scende finche' non
% tocca la superficie in un punto qualsiasi:
%   h(x) = min over xi in [0, L] of ( s(xi) + R - sqrt(R^2 - (xi - x)^2) )
% Con spigoli vivi (r_e = 0, s = D all'interno e 0 ai bordi) si ritrova
%   h(x) = min(D, R - sqrt(R^2 - x^2), R - sqrt(R^2 - (L-x)^2)) di profilo_difetto.
% Tempi, jitter e variabilita' da passaggio a passaggio: identici a profilo_difetto (stesso seme).
%
% IMPRONTA DI CONTATTO (opz.b_impronta = b, 17/12/2026): la sfera carica tocca la pista su una zona
% lunga 2b nel senso di rotolamento (Hertz, Hamrock & Brewe). Approssimazione: il profilo della
% sfera e' piatto su |xi - x| <= b e circolare (raggio R) fuori; una sfera piu' larga del vuoto
% resta appoggiata ai due bordi. b si calcola dal carico Q_max (prova_colpo_v3_impronta.m).

    if nargin < 6, opz = struct(); end
    if ~isfield(opz,'jitter_std'), opz.jitter_std = 0.01;  end
    if ~isfield(opz,'var_std'),    opz.var_std    = 0.137; end
    if ~isfield(opz,'b_impronta'), opz.b_impronta = 0;     end   % semi-larghezza dell'impronta di Hertz [m]
    b = opz.b_impronta;

    pas = struct('L',L,'D',D,'seed',seed,'n',0,'t_k',[],'c_k',[],'durata',0,'h_max',0,'r_e',r_e);
    if L <= 0
        h_tab = [0 0; P.T_sim 0];
        return
    end
    assert(L < P.passo_sfere, 'L = %.2f mm >= passo fra le sfere', 1e3*L);

    % --- istanti e fattori: stessa sequenza casuale di profilo_difetto ---
    rs = RandStream('mt19937ar','Seed',seed);
    T  = 1/P.BPFO;
    v  = P.v_contatto;
    dur = L/v;
    t = T*rand(rs);  t_k = [];
    while t + dur < P.T_sim
        t_k(end+1,1) = t; %#ok<AGROW>
        t = t + T*(1 + opz.jitter_std*randn(rs));
    end
    n = numel(t_k);
    z = randn(rs, n, 1);
    while any(abs(z) > 3), k = abs(z) > 3; z(k) = randn(rs, nnz(k), 1); end
    c_k = 1 + opz.var_std*z;

    % --- profilo di un passaggio ---
    R  = P.R_eff;
    np = max(201, ceil(L/2e-6) + 1);
    np = min(np, 4001);
    x  = linspace(0, L, np)';
    if r_e <= 0 && b <= 0
        hl = R - sqrt(max(R^2 - x.^2, 0));       hl(x > R) = R;
        ht = R - sqrt(max(R^2 - (L-x).^2, 0));   ht((L-x) > R) = R;
        h1 = min([D*ones(np,1), hl, ht], [], 2);
    else
        xi = x;                                              % stessa griglia per la superficie
        if r_e > 0
            sl = r_e - sqrt(max(r_e^2 - xi.^2, 0));       sl(xi > r_e) = r_e;
            sr = r_e - sqrt(max(r_e^2 - (L-xi).^2, 0));   sr((L-xi) > r_e) = r_e;
            s  = min([D*ones(np,1), sl, sr], [], 2);
        else
            s  = D*ones(np,1);  s([1 end]) = 0;              % spigoli vivi
        end
        h1 = zeros(np,1);
        blocco = 400;
        for i0 = 1:blocco:np
            ii = i0:min(np, i0+blocco-1);
            d  = xi' - x(ii);                                % righe: x, colonne: xi
            dd = max(abs(d) - b, 0);                         % impronta piatta larga 2b (b = 0: sfera rigida)
            c  = R - sqrt(max(R^2 - dd.^2, 0));  c(dd >= R) = Inf;
            h1(ii) = min(s' + c, [], 2);
        end
    end
    h1([1 end]) = 0;

    tau  = x/v;
    Tall = t_k' + tau;
    Hall = h1 .* c_k';
    h_tab = [Tall(:) Hall(:)];
    if h_tab(1,1) > 0, h_tab = [0 0; h_tab]; end
    h_tab = [h_tab; P.T_sim 0];

    pas.n = n;  pas.t_k = t_k;  pas.c_k = c_k;  pas.durata = dur;  pas.h_max = max(h1);
    pas.v = v;  pas.R_eff = R;
end
