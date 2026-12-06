function [L_mm, info] = lunghezza_da_spostamento(acc, Fs, fr, P, tipo)
%LUNGHEZZA_DA_SPOSTAMENTO  Stima fisica della lunghezza dello sfaldamento dallo spostamento (D84).
%
%   [L_mm, info] = lunghezza_da_spostamento(acc, Fs, fr)
%   [L_mm, info] = lunghezza_da_spostamento(acc, Fs, fr, P)   % P: geometria (default parametri_v3)
%   [L_mm, info] = lunghezza_da_spostamento(x, Fs, fr, P, 'carico')   % x = cella di carico: solo filtro
%
% IDEA (Zhang et al., MSSP 166, 2022, §4.2): quando una sfera attraversa lo sfaldamento si scarica,
% il cuscinetto cede e il supporto si sposta; la DURATA di questo calo e' il tempo che il contatto
% impiega ad attraversare il difetto. Zhang la misura sulla cella di carico o sullo spostamento
% ottenuto integrando due volte l'accelerazione, filtrato 15-300 Hz (a 6 Hz di albero), e la
% converte in mm con l = pi*fr*(Dp^2-d^2)/(2*Dp) * t  (= velocita' del contatto D30 * t).
%
% PASSI
%   1) spostamento = doppia integrazione nel dominio della frequenza, nella banda
%      [0,73 ; 14,6]*BPFO (a 6 Hz di albero coincide con i 15-300 Hz di Zhang; la banda scala
%      con la velocita', cosi' il metodo vale a qualsiasi velocita')
%   2) un calo per ogni passaggio: minimi distanti almeno 0,7 periodi di BPFO (findpeaks su -d)
%   3) larghezza di ogni calo a meta' prominenza -> tempo -> mm; si tiene la mediana sui passaggi
% Limite: la banda arriva a 14,6*BPFO, quindi durate sotto circa 1/(2*14,6*BPFO) (cioe'
% lunghezze sotto passo_sfere/29, circa 0,55 mm) non si risolvono: per i difetti piccoli servono
% le altre feature.
%
% USCITE
%   L_mm  lunghezza stimata [mm] (mediana sui passaggi);  info: spostamento, larghezze, prominenze

    if nargin < 4 || isempty(P), P = parametri_v3; end
    if nargin < 5, tipo = 'acc'; end
    acc = double(acc(:)) - mean(acc);
    N   = numel(acc);
    bpfo = P.k_BPFO*fr;
    v    = pi*fr*(P.D_p^2 - P.d_b^2)/(2*P.D_p);          % velocita' del contatto [m/s]
    band = [0.73 14.6]*bpfo;

    % doppia integrazione in frequenza: D(f) = -A(f)/(2*pi*f)^2 nella banda, zero fuori
    nf  = 2^nextpow2(N);
    A   = fft(acc .* tukeywin(N, 0.02), nf);
    f   = (0:nf-1)'*Fs/nf;  f(f > Fs/2) = f(f > Fs/2) - Fs;
    af  = abs(f);
    G   = zeros(nf,1);
    in  = af >= band(1) & af <= band(2);
    if strcmp(tipo, 'carico')
        G(in) = 1;                                        % la cella di carico e' gia' uno spostamento
    else
        G(in) = -1./(2*pi*af(in)).^2;
    end
    d   = real(ifft(A.*G));  d = d(1:N);
    % verso: i cali sono impulsi da una parte sola; la coda piu' lunga indica il loro segno
    % (l'orientamento del sensore cambia da banco a banco)
    if skewness(d) > 0, d = -d; end

    T   = 1/bpfo;
    dmin = max(1, round(0.7*T*Fs));
    [pk, loc, w, prom] = findpeaks(-d, 'MinPeakDistance', dmin, 'WidthReference', 'halfprom');
    % tengo i cali "veri": prominenza almeno meta' della mediana delle piu' alte (uno per passaggio)
    n_att = floor(N/(T*Fs));
    if numel(prom) > n_att
        [~, ord] = sort(prom, 'descend');  keep = sort(ord(1:n_att));
        pk = pk(keep); loc = loc(keep); w = w(keep); prom = prom(keep); %#ok<ASGLU>
    end
    ok = prom > 0.5*median(prom);
    t_w  = w(ok)/Fs;                                      % durate [s]
    L_mm = 1e3*v*median(t_w);
    info = struct('d', d, 'loc', loc(ok), 'w_s', t_w, 'prom', prom(ok), 'band', band, 'v', v, ...
                  'n_cali', nnz(ok), 'L_mm_iqr', 1e3*v*iqr(t_w));
end
