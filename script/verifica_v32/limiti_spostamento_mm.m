function limiti_spostamento_mm()
% Sensibilita' del solo calcolo di durata. Nessun addestramento.
    root=fileparts(fileparts(fileparts(mfilename('fullpath'))));
    out=fullfile(root,'dati','verifica_v32','bande_mm');
    M=readtable(fullfile(root,'ML','v3','risultati','principale_test','unsw_confronto_misure.csv'));
    Fs=12000; N=2*Fs; righe={};
    B=[0.73 14.6;0.73 7.3;0.73 29.2;0.365 14.6];
    for test=1:3
        d=fullfile(root,'dati','unsw','estratti',sprintf('Test %d',test),'6Hz');
        L=dir(fullfile(d,'vib_*_06.mat'));
        g=arrayfun(@(r)sscanf(r.name,'vib_%d_'),L);
        for i=find(M.test==test)'
            [dist,j]=min(abs(g-M.giri(i))); assert(dist<=15000);
            S=load(fullfile(d,L(j).name),'accH','tacho','Fs');
            xt=S.tacho-mean(S.tacho); kk=find(diff(xt>0.5*max(xt))==1); fr=S.Fs/mean(diff(kk));
            y=acquisizione(100*S.accH,S.Fs,Fs);
            for k=1:floor(numel(y)/N)
                seg=y((k-1)*N+(1:N));
                z=struct('test',test,'giri',g(j),'vero',M.L_misurata(i),'finestra',k);
                for b=1:size(B,1)
                    z.("L"+b)=durata(seg,Fs,fr,parametri_v3,'acc',B(b,:));
                end
                assert(abs(z.L1-lunghezza_da_spostamento(seg,Fs,fr))<1e-10);
                righe{end+1}=z; %#ok<AGROW>
            end
        end
    end
    writetable(struct2table(vertcat(righe{:})),fullfile(out,'limiti.csv'));
    % Calo ideale rettangolare, periodico, privo di disturbi. Fase centrale.
    fr=6; P=parametri_v3('rpm',fr*60); v=P.v_contatto*1000;
    t=(0:N-1)'/Fs; x=abs(mod(t*P.BPFO,1)-0.5)*v/P.BPFO;
    livelli=unique([0.007*25.4;0.014*25.4;0.021*25.4;M.L_misurata]);
    R=zeros(numel(livelli),5);
    for i=1:numel(livelli)
        R(i,1)=livelli(i);
        for b=1:size(B,1)
            R(i,1+b)=durata(-double(x<livelli(i)/2),Fs,fr,P,'carico',B(b,:));
        end
    end
    writetable(array2table(R,'VariableNames',{'vero','L1','L2','L3','L4'}),fullfile(out,'ideale.csv'));
end

function L_mm=durata(acc,Fs,fr,P,tipo,fattori)
% Copia D84 per variare soltanto i limiti.
    acc = double(acc(:)) - mean(acc);
    N   = numel(acc);
    bpfo = P.k_BPFO*fr;
    v    = pi*fr*(P.D_p^2 - P.d_b^2)/(2*P.D_p);          % velocita' del contatto [m/s]
    band = fattori*bpfo;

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
