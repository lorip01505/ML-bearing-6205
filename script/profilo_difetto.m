function [h_tab, pas] = profilo_difetto(P, L, D, seed, opz)
%PROFILO_DIFETTO  "Vuoto" lasciato dallo sfaldamento sotto la sfera, nel tempo (D81).
%
%   [h_tab, pas] = profilo_difetto(P, L, D, seed)
%   [h_tab, pas] = profilo_difetto(P, L, D, seed, opz)
%
% INGRESSI
%   P     parametri (parametri_v3): servono rpm (-> v_contatto, BPFO), R_eff, T_sim
%   L     lunghezza dello sfaldamento nel senso di rotolamento [m] (D66); L = 0 -> nessun difetto
%   D     profondita' efficace del fondo [m] (D82)
%   seed  seme (istanti dei passaggi e variabilita' da passaggio a passaggio)
%   opz   facoltativo: .jitter_std (default 0,01, D32), .var_std (default 0,137, D33)
%
% USCITE
%   h_tab  [t h] per il blocco From Workspace 'h(t)' di modello_v3.slx (h in metri, >= 0)
%   pas    struttura: istanti di entrata t_k, fattori c_k, durata del passaggio, h massimo
%
% GEOMETRIA (sfaldamento piano lungo L, profondo D, spigoli vivi)
% Una sfera che entra nello sfaldamento si appoggia allo spigolo d'entrata e scende seguendo la
% sua curvatura; vicino all'uscita e' lo spigolo d'uscita a limitarla; non puo' scendere piu'
% del fondo. Con x = posizione del punto piu' basso della sfera dallo spigolo d'entrata:
%     h(x) = min( D,  R - sqrt(R^2 - x^2),  R - sqrt(R^2 - (L-x)^2) ),   0 <= x <= L
% con R = R_eff = 1/(2/d_b - 1/r_pista) (sfera convessa in pista concava nel senso di
% rotolamento). E' il percorso della sfera "di dimensione finita" dei modelli di Moazen Ahmadi
% et al. (MSSP 52-53, 2015; JSV 366, 2016) e di Sawalhi & Randall (MSSP 25, 2011).
% Il carico che la sfera perde dipende da h e dal suo avvicinamento elastico (Hertz): lo calcola
% il modello durante la simulazione. Se h supera l'avvicinamento la sfera si scarica del tutto;
% se il fondo e' meno profondo (D piccolo, carico alto) la sfera si riappoggia al fondo, come
% osservato su UNSW (tesi di H. Zhang 2021, §4: "restressed in the middle of the spall zone").
%
% TEMPI: x = v*(t - t_k), v = velocita' del contatto sulla pista esterna (D30 = eq. 5 di
% Zhang et al. 2022). Un passaggio ogni 1/BPFO con jitter dell'1 % (D32); primo passaggio con
% fase casuale. Variabilita' da passaggio a passaggio: h del passaggio k moltiplicato per
% c_k = 1 + var_std*z_k, z_k gaussiana troncata a +-3 (rugosita' del fondo e degli spigoli,
% stessa dispersione misurata su CWRU 130 in D33: scelta dichiarata, D82).

    if nargin < 5, opz = struct(); end
    if ~isfield(opz,'jitter_std'), opz.jitter_std = 0.01;  end
    if ~isfield(opz,'var_std'),    opz.var_std    = 0.137; end

    pas = struct('L',L,'D',D,'seed',seed,'n',0,'t_k',[],'c_k',[],'durata',0,'h_max',0);
    if L <= 0
        h_tab = [0 0; P.T_sim 0];
        return
    end
    assert(L < P.passo_sfere, 'profilo_difetto: L = %.2f mm >= passo fra le sfere (%.1f mm)', 1e3*L, 1e3*P.passo_sfere);

    rs = RandStream('mt19937ar','Seed',seed);
    T  = 1/P.BPFO;
    v  = P.v_contatto;
    dur = L/v;                                       % durata del passaggio [s]

    % istanti di entrata
    t = T*rand(rs);  t_k = [];
    while t + dur < P.T_sim
        t_k(end+1,1) = t; %#ok<AGROW>
        t = t + T*(1 + opz.jitter_std*randn(rs));
    end
    n = numel(t_k);
    z = randn(rs, n, 1);
    while any(abs(z) > 3), k = abs(z) > 3; z(k) = randn(rs, nnz(k), 1); end
    c_k = 1 + opz.var_std*z;

    % profilo di un passaggio, campionato abbastanza fitto da seguire le curvature
    R  = P.R_eff;
    np = max(201, ceil(L/2e-6) + 1);                 % passo <= 2 um lungo la pista
    np = min(np, 4001);
    x  = linspace(0, L, np)';
    hl = R - sqrt(max(R^2 - x.^2, 0));       hl(x > R) = R;
    ht = R - sqrt(max(R^2 - (L-x).^2, 0));   ht((L-x) > R) = R;
    h1 = min([D*ones(np,1), hl, ht], [], 2);
    h1([1 end]) = 0;

    tau  = x/v;
    Tall = t_k' + tau;                               % np x n
    Hall = h1 .* c_k';
    h_tab = [Tall(:) Hall(:)];
    if h_tab(1,1) > 0, h_tab = [0 0; h_tab]; end
    h_tab = [h_tab; P.T_sim 0];

    pas.n = n;  pas.t_k = t_k;  pas.c_k = c_k;  pas.durata = dur;  pas.h_max = max(h1);
    pas.v = v;  pas.R_eff = R;
end
