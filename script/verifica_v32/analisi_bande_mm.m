function analisi_bande_mm()
% Confronti diagnostici su UNSW gia' osservato, nessuna modifica alla v3.2.
    root=fileparts(fileparts(fileparts(mfilename('fullpath'))));
    out=fullfile(root,'dati','verifica_v32','bande_mm');
    if ~isfolder(out), mkdir(out); end
    rows={}; Fs=12000; N=2*Fs;
    for test=1:3
        d=fullfile(root,'dati','unsw','estratti',sprintf('Test %d',test),'6Hz');
        L=dir(fullfile(d,'vib_*_06.mat'));
        for i=1:numel(L)
            S=load(fullfile(d,L(i).name),'accH','tacho','Fs','loadCell');
            giri=sscanf(L(i).name,'vib_%d_');
            xt=S.tacho-mean(S.tacho); kk=find(diff(xt>0.5*max(xt))==1); fr=S.Fs/mean(diff(kk));
            a=100*S.accH(:); y=acquisizione(a,S.Fs,Fs);
            ln=lunghezza_da_spostamento(a,S.Fs,fr);
            lr=lunghezza_da_spostamento(y,Fs,fr);
            lc=lunghezza_da_spostamento(S.loadCell,S.Fs,fr,[],'carico');
            for k=1:floor(numel(y)/N)
                seg=y((k-1)*N+(1:N)); native=a((k-1)*2*S.Fs+(1:2*S.Fs));
                [orig,ex]=estrai_feature_v3(seg,Fs,60*fr);
                l2=lunghezza_da_spostamento(native,S.Fs,fr);
                nomi=["attuale","bassa","media","alta","larga","oltre_6k"];
                bande=[ex.banda;200 2000;2000 4000;4000 5760;200 5760;6000 10000];
                for j=1:numel(nomi)
                    x=seg; fs=Fs;
                    if j==6, x=native; fs=S.Fs; end
                    B=bande(j,:);
                    F=variante(x,fs,60*fr,orig.sk_max,B,orig);
                    if j==1
                        assert(max(abs(cell2mat(struct2cell(F))-cell2mat(struct2cell(orig))))<1e-8);
                    end
                    F.test=test; F.giri=giri; F.finestra=k; F.banda=nomi(j);
                    F.lo=B(1); F.hi=B(2); F.Fs=fs; F.L_nativa_2s=l2;
                    F.L_nativa=ln; F.L_intera=lr; F.L_cella=lc;
                    rows{end+1}=F; %#ok<AGROW>
                end
            end
        end
        fprintf('Test %d, righe cumulative %d\n',test,numel(rows));
    end
    T=struct2table(vertcat(rows{:}));
    writetable(T,fullfile(out,'bande_unsw.csv'));
end

function F=variante(x,Fs,rpm,sk,banda,orig)
% Copia della logica D97, con banda imposta e ingressi non legati alla banda invariati.
    x  = double(x(:)) - mean(x);
    N  = numel(x);
    P  = parametri_v3('rpm', rpm);                       % solo geometria del 6205 e cinematica
    fr = rpm/60;  bpfo = P.k_BPFO*fr;  T = 1/bpfo;
    v  = P.v_contatto;                                   % [m/s] = pi*fr*(Dp^2-d^2)/(2Dp)

    %% Gruppo 1
    F.kurtosis=orig.kurtosis; F.crest=orig.crest; F.skewness=orig.skewness;
    F.sk_max = sk;
    lo=banda(1); hi=banda(2);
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
    F.L_spost_mm = orig.L_spost_mm;
    F.L_spost_iqr_mm = orig.L_spost_iqr_mm;
    F.frac_cali = orig.frac_cali;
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


end
