function [F, extra] = estrai_feature_v3(x, Fs, rpm)
%ESTRAI_FEATURE_V3  Feature del dataset v3 (D86): solo grandezze ADIMENSIONALI o in MILLIMETRI.
%
%   [F, extra] = estrai_feature_v3(x, Fs, rpm)
%
%   x    segnale DOPO acquisizione.m (stessa catena per simulato e reale), 12 kHz per v3 (D79)
%   Fs   frequenza di campionamento [Hz];   rpm  velocita' dell'albero [giri/min]
%
% PERCHE' NIENTE AMPIEZZE ASSOLUTE (D86): il modello vibra circa 7 volte piu' del banco UNSW
% (confronto_unsw_modello.m) e ogni banco ha la sua scala (massa, montaggio, sensore). Un'ampiezza
% in m/s^2 non si trasferisce; una forma (rapporto) o una lunghezza in mm si'.
%
% GRUPPO 1 - c'e' un difetto? (forma del segnale e ritmo dei colpi a BPFO)
%   kurtosis, crest, skewness              segnale intero
%   sk_max                                 kurtosi spettrale massima (kurtogramma, livello 4):
%                                          quanto e' "a colpi" la banda piu' impulsiva
%   env_bpfo_rel_1x/2x/3x                  inviluppo nella banda scelta dal kurtogramma, ampiezza a
%                                          1/2/3*BPFO divisa per l'rms del segnale filtrato (D41-D42,
%                                          ma con banda adattiva: U04)
%   ses_bpfo_db                            spettro dell'inviluppo al quadrato: energia di 5 righe
%                                          attorno a BPFO (Zhang et al. 2022 §4.1) contro il livello
%                                          mediano dello stesso spettro, in dB
%   cv_intervallo                          dispersione robusta degli intervalli fra i colpi (D44)
% GRUPPO 2 - quanto e' grande? (lunghezze in mm, velocita' del contatto nota dalla geometria)
%   L_spost_mm, L_spost_iqr_mm, frac_cali  durata del calo di spostamento a ogni passaggio
%                                          (lunghezza_da_spostamento.m, Zhang 2022 §4.2)
%   burst_mm                               larghezza dell'evento medio dell'inviluppo (finestre di
%                                          evento allineate sul colpo, Smith et al. 2015), in mm
%   dist_eventi_mm, rapporto_eventi        distanza e rapporto fra i due eventi piu' forti
%                                          dell'evento medio (entrata/uscita, Sawalhi & Randall 2011)
% GRUPPO 3 - contesto
%   rpm                                    velocita' (nota: encoder o tacho)

    x  = double(x(:)) - mean(x);
    N  = numel(x);
    P  = parametri_v3('rpm', rpm);                       % solo geometria del 6205 e cinematica
    fr = rpm/60;  bpfo = P.k_BPFO*fr;  T = 1/bpfo;
    v  = P.v_contatto;                                   % [m/s] = pi*fr*(Dp^2-d^2)/(2Dp)

    %% Gruppo 1
    F.kurtosis = kurtosis(x);
    F.crest    = max(abs(x))/rms(x);
    F.skewness = skewness(x);
    [kg, ~, ~, fc, ~, BW] = kurtogram(x, Fs, 4);
    F.sk_max = max(kg(:));
    lo = max(fc - BW/2, 200);  hi = min(fc + BW/2, 0.48*Fs);
    if hi - lo < 200
        lo = max(200, hi - 400);
        if hi - lo < 200, hi = min(0.48*Fs, lo + 400); end
    end
    [z, p, k] = butter(4, [lo hi]/(Fs/2), 'bandpass');  [sos, g] = zp2sos(z, p, k);
    yb  = filtfilt(sos, g, x);
    env = abs(hilbert(yb));
    t   = (0:N-1)'/Fs;
    n_per = floor(N*bpfo/Fs);  M = round(n_per*Fs/bpfo);
    e0  = env(1:M) - mean(env(1:M));  tt = t(1:M);
    ampl = @(f) 2*abs(mean(e0.*exp(-1i*2*pi*f*tt)));
    for h = 1:3
        F.(sprintf('env_bpfo_rel_%dx', h)) = ampl(h*bpfo)/rms(yb);
    end
    % SES: righe attorno a BPFO; D97: riferimento limitato dentro la banda passante (evita lo stopband)
    se  = env.^2 - mean(env.^2);
    S   = abs(fft(se)).^2/N;  fS = (0:N-1)'*Fs/N;
    [~, i0] = min(abs(fS - bpfo));
    lin = max(2, i0-5):min(N, i0+5);
    f_hi_ref = max(1.5*bpfo, min(10*bpfo, 0.8*(hi - lo)));
    m_ref = (fS > 0.5*bpfo) & (fS < f_hi_ref);
    m_ref(lin) = false;
    if any(m_ref)
        ref = max(median(S(m_ref)), eps);
    else
        ref = max(median(S(fS > 0.5*bpfo & fS < 10*bpfo)), eps);
    end
    F.ses_bpfo_db = 10*log10(sum(S(lin))/(numel(lin)*ref));
    % intervalli fra i colpi (picchi dell'inviluppo con interpolazione parabolica sub-campione, D97)
    dmin = max(1, round(0.5*T*Fs));
    [~, loc] = findpeaks(env, 'MinPeakDistance', dmin, 'SortStr', 'descend', 'NPeaks', n_per);
    loc = sort(loc);
    loc_f = double(loc);
    for k_p = 1:numel(loc)
        j = loc(k_p);
        if j > 1 && j < N
            den = env(j-1) - 2*env(j) + env(j+1);
            if abs(den) > 0
                loc_f(k_p) = j + 0.5*(env(j-1) - env(j+1))/den;
            end
        end
    end
    dT = diff(loc_f)/Fs*bpfo;
    F.cv_intervallo = 1.4826*median(abs(dT - median(dT)))/median(dT);

    %% Gruppo 2a: lunghezza dal calo di spostamento
    [Ls, Is] = lunghezza_da_spostamento(x, Fs, fr, P);
    F.L_spost_mm     = Ls;
    F.L_spost_iqr_mm = Is.L_mm_iqr;
    F.frac_cali      = Is.n_cali/max(1, floor(N/(T*Fs)));

    %% Gruppo 2b: evento medio dell'inviluppo, asse in mm lungo la pista
    % finestre da -0,7 a +0,3 periodi attorno a ogni colpo (il colpo d'uscita e' il piu' forte; l'entrata
    % viene prima di lui di al massimo L/v)
    w0 = round(0.7*T*Fs);  w1 = round(0.3*T*Fs);
    loc = loc(loc > w0 & loc <= N - w1);
    W = zeros(w0 + w1 + 1, numel(loc));
    for i = 1:numel(loc), W(:,i) = env(loc(i)-w0 : loc(i)+w1).^2; end
    pm  = mean(W, 2);
    xmm = 1e3*v*((-w0:w1)'/Fs);                           % posizione rispetto al colpo [mm]
    pm  = smoothdata(pm, 'gaussian', max(3, round(0.2e-3/v*Fs)));   % ~0,2 mm
    base = median(pm);  top = max(pm);
    sopra = pm > base + 0.25*(top - base);
    [~, im] = max(pm);
    a = find(~sopra(1:im), 1, 'last');  if isempty(a), a = 0; end
    b = find(~sopra(im:end), 1, 'first'); if isempty(b), b = numel(pm) - im + 2; end
    F.burst_mm = (b - 1 + im - a - 1)*1e3*v/Fs;
    [pk, lp] = findpeaks(pm, 'MinPeakProminence', 0.2*(top - base), 'SortStr', 'descend', 'NPeaks', 2);
    if numel(pk) == 2
        F.dist_eventi_mm  = abs(xmm(lp(1)) - xmm(lp(2)));
        F.rapporto_eventi = pk(2)/pk(1);
    else
        F.dist_eventi_mm = 0;  F.rapporto_eventi = 0;
    end

    %% Gruppo 3
    F.rpm = rpm;

    extra = struct('banda', [lo hi], 'evento_medio', pm, 'x_mm', xmm, 'spostamento', Is.d);
end
