function prepara_verifica_v32()
% Analisi separata. Non rigenera simulazioni e non scrive nella v3.2.
% Dalla root: setup_progetto; addpath('script/verifica_v32'); prepara_verifica_v32
    root = fileparts(fileparts(fileparts(mfilename('fullpath'))));
    d = fullfile(root,'dati','dataset_v3');
    out = fullfile(root,'dati','verifica_v32');
    if ~isfolder(out), mkdir(out); end
    for gruppo = ["principale","test"]
        nome = "feature_" + gruppo;
        T = readtable(fullfile(d,nome+".csv"),'TextType','string');
        L = readtable(fullfile(d,nome+"_lunghezza.csv"),'TextType','string');
        piano = readtable(fullfile(d,"piano_"+gruppo+".csv"),'TextType','string');
        [ok,ix] = ismember(T.id,piano.id);
        assert(all(ok) && numel(unique(ix))==height(piano) && height(piano)==height(T));
        piano = piano(ix,:);
        n = height(T);
        fonte = repmat("bianco",n,1);
        F_stat = nan(n,1);
        % cfg 0 non usa la biella: si conserva l'indice convenzionale 1.
        rapporto = ones(n,1);
        [esiste,ind] = ismember(T.id,L.id);
        assert(nnz(esiste)==height(L));
        nuovo = cell(n,1);
        nomi = ["N500","N502","N504"]; % ordine di fondo_reale_v3
        for i=1:n
            fp = fullfile(d,gruppo,T.id(i)+".mat");
            S = load(fp,'info'); I = S.info; P = I.P;
            assert(strcmp(I.id,T.id(i)) && P.cfg==T.cfg(i) && I.seed_fondo==piano.seed_fondo(i) ...
                && P.rpm==T.rpm(i) && P.F_load==T.F_load(i) && abs(I.L_mm-T.L_mm(i))<1e-12);
            rs = RandStream('mt19937ar','Seed',mod(I.seed_fondo+2^31,2^32));
            gain=10^(-rand(rs));
            assert(abs(gain-T.guadagno(i))<1e-12 && (rand(rs)<0.5)==(T.fondo(i)=="bianco"));
            if T.fondo(i)=="hust"
                rs=RandStream('mt19937ar','Seed',I.seed_fondo);
                fonte(i)=nomi(randi(rs,numel(nomi)));
            end
            if P.cfg==1
                % Equilibrio statico sano, geometria A-C-B equidistante (D85).
                % Parametri memorizzati nel MAT, NON ricalcolati dopo D97.
                Ws = -(P.m_shaft+P.m_unb)*P.g_vec(2);
                Wh = -P.m_h*P.g_vec(2);
                C = 4/P.k_C + 1/P.k_rad_B + 1/P.k_p + 1/P.k_rad;
                F = (P.F_house-Wh + P.k_carico*(2*Ws/P.k_C-Wh/P.k_p))/(1+P.k_carico*C);
                % Verifica indipendente dei segni e della reazione della biella.
                yC=(2*F-Ws)/P.k_C; yB=-F/P.k_rad_B-(F+Wh)/P.k_p;
                yA=2*yC-yB+F/P.k_rad;
                assert(isfinite(F) && F>0 && abs(P.F_house-Wh-P.k_carico*yA-F)<1e-8);
                F_stat(i)=F;
                rapporto(i)=F/P.F_load;
                if rapporto(i)>=0.85 && I.L_mm>0 && I.L_mm<=8.2
                    if esiste(i)
                        r=L(ind(i),:);
                        assert(r.fondo=="bianco" && r.L_mm==T.L_mm(i));
                    elseif T.fondo(i)=="bianco"
                        r=T(i,:);
                    else
                        % Nuova riga che richiede il segnale con fondo bianco D98.
                        r=bianco(fp,T(i,:),P,I,gain);
                    end
                    r.F_ratio=rapporto(i); nuovo{i}=r;
                end
            end
            if mod(i,1000)==0, fprintf('%s %d/%d\n',gruppo,i,n); end
        end
        W=vertcat(nuovo{~cellfun(@isempty,nuovo)});
        assert(isequal(W.id,T.id(T.cfg==1 & T.L_mm>0 & T.L_mm<=8.2 & rapporto>=0.85)));
        A=table(T.id,fonte,F_stat,T.F_ratio,rapporto,'VariableNames',...
            {'id','fonte','F_stat_N','F_ratio_v32','F_ratio'});
        writetable(A,fullfile(out,"audit_"+gruppo+".csv"));
        writetable(W,fullfile(out,nome+"_lunghezza.csv"));
        fprintf('%s: cfg1=%d, prima=%d, dopo=%d, nuovi=%d, esclusi=%d\n',gruppo,...
            nnz(T.cfg==1),height(L),height(W),nnz(~ismember(W.id,L.id)),nnz(~ismember(L.id,W.id)));
    end
end

function r = bianco(fp,r,P,I,gain)
    % Come costruisci_tabella_v3, ramo lunghezza. Stesso seme e stessa banda.
    S=load(fp,'acc_y','Fs');
    Fs=12000;
    x=acquisizione(double(S.acc_y),S.Fs,Fs);
    fc=14.6*P.k_BPFO*I.rpm/60;
    N=numel(x); f=(0:N-1)'*Fs/N; f=min(f,Fs-f);
    x=real(ifft(fft(x).*((f<=fc)+gain*(f>fc))));
    x=acquisizione(x,Fs,Fs,struct('sigma',I.sigma_fondo,'seed',I.seed_fondo,'tipo','bianco'));
    fe=struct2table(estrai_feature_v3(x,Fs,I.rpm));
    r(:,fe.Properties.VariableNames)=fe;
    r.fondo="bianco";
end
