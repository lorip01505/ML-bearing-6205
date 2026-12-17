function estrai_coppie_v32()
% Dopo simula_coppie_v32. Nessun nuovo fit e nessuna nuova simulazione.
% Tre condizioni primarie e controlli esplorativi per capire il fondo.
    root=fileparts(fileparts(fileparts(mfilename('fullpath'))));
    d=fullfile(root,'dati','verifica_v32'); out=fullfile(d,'coppie');
    A=readtable(fullfile(d,'risposta_casi.csv'),'TextType','string');
    assert(height(A)==8 && numel(unique(A.id))==8);
    Fs=12000; N=2*Fs; righe={}; verifiche={}; rng_semi=zeros(height(A),1);
    for i=1:height(A)
        S=load(fullfile(root,'dati','dataset_v3','principale',A.id(i)+".mat"),'info');
        rng_semi(i)=S.info.seed_fondo;
    end
    assert(numel(unique(rng_semi))==height(A));
    segnali=zeros(N,4,height(A));
    for i=1:height(A)
        id=A.id(i);
        S=load(fullfile(root,'dati','dataset_v3','principale',id+".mat"));
        H=load(fullfile(out,'sani',"sano_"+id+".mat"));
        I=S.info; P=I.P;
        assert(isequaln(H.info.P,P) && S.Fs==H.Fs && H.info.L_mm==0 && H.info.seed==I.seed ...
            && H.info.seed_fondo==I.seed_fondo && H.info.sigma_fondo==I.sigma_fondo ...
            && H.info.n_passaggi==0 && H.info.Q_loss_max==0 && P.rpm==A.rpm(i));
        rs=RandStream('mt19937ar','Seed',mod(I.seed_fondo+2^31,2^32));
        gain=10^(-rand(rs)); assert(rand(rs)>=0.5);
        rs=RandStream('mt19937ar','Seed',I.seed_fondo);
        nomi=["N500","N502","N504"]; fonte=nomi(randi(rs,3)); assert(fonte==A.fonte(i));
        D=load(fullfile(root,'dati','fondo_reale_hust',fonte+".mat"),'fs');
        h=catena(H,Fs,gain); g=catena(S,Fs,gain);
        assert(numel(h)==N && numel(g)==N);
        rum=@(tipo) acquisizione(zeros(N,1),Fs,Fs,...
            struct('sigma',I.sigma_fondo,'seed',I.seed_fondo,'tipo',tipo));
        b=rum('bianco'); r=rum('hust');
        segnali(:,:,i)=[h g b r];
        delta=g-h;
        % Il confronto va fatto sulla componente indotta dal difetto, non su g da solo.
        residuo=max([norm(((g+b)-(h+b))-delta),norm(((g+r)-(h+r))-delta)])/norm(delta);
        assert(residuo<1e-10);
        % Controlli: stesso RMS effettivo, fondo sostitutivo + incremento da difetto,
        % e fasi casuali con lo stesso modulo FFT. Semi gia' presenti nelle otto prove.
        tipi=["pulito","bianco","hust","bianco_pari_rms","hust_incremento"];
        fondi=[zeros(N,1),b,r,b*rms(r)/rms(b),r];
        Z=fft(r); scarto_fft=0;
        for j=1:numel(rng_semi)
            rs=RandStream('mt19937ar','Seed',rng_semi(j));
            phi=2*pi*rand(rs,N/2-1,1);
            y=real(ifft(Z.*exp(1i*[0;phi;0;-flipud(phi)])));
            scarto_fft=max(scarto_fft,norm(abs(fft(y))-abs(Z))/norm(Z));
            fondi(:,end+1)=y; tipi(end+1)="fase_"+j; %#ok<AGROW>
        end
        assert(scarto_fft<1e-12);
        for j=1:numel(tipi)
            z=fondi(:,j);
            for stato=0:1
                if stato==0, x=h; else, x=g; end
                if tipi(j)=="hust_incremento", x=x-h; end
                [F,ex]=estrai_feature_v3(x+z,Fs,P.rpm);
                E=struct('id',id,'fonte',fonte,'tipo',tipi(j),'guasto',stato,...
                    'L_mm',stato*I.L_mm,'rms_totale',rms(x+z),'lo_Hz',ex.banda(1),'hi_Hz',ex.banda(2));
                righe{end+1,1}=[struct2table(E) struct2table(F)]; %#ok<AGROW>
            end
        end
        % Stesse righe del SES in estrai_feature_v3: indice piu' vicino +/-5.
        centro=round(P.BPFO*N/Fs)*Fs/N;
        [dist,ordine]=min(abs((1:2)*D.fs-centro));
        V=struct('id',id,'fonte',fonte,'rpm',P.rpm,'cfg',P.cfg,'L_mm',I.L_mm,...
            'F_load_N',I.F_load,'seed_fondo',I.seed_fondo,'guadagno',gain,'BPFO_Hz',P.BPFO,...
            'centro_SES_Hz',centro,'rotazione_HUST_Hz',D.fs,'ordine_vicino',ordine,...
            'distanza_Hz',dist,'dentro_SES',dist<=5*Fs/N,...
            'rms_sano',rms(h),'rms_guasto',rms(g),'rms_delta',rms(delta),'rms_bianco',rms(b),...
            'rms_hust',rms(r),'delta_hust_dB',20*log10(rms(delta)/rms(r)),...
            'sano_hust_dB',20*log10(rms(h)/rms(r)),'errore_coppia',residuo,...
            'errore_modulo_fft',scarto_fft,'tempo_s',H.info.t_calc);
        verifiche{end+1,1}=struct2table(V); %#ok<AGROW>
    end
    T=vertcat(righe{:}); V=vertcat(verifiche{:});
    writetable(T,fullfile(out,'feature_coppie.csv')); writetable(V,fullfile(out,'verifica_fisica.csv'));
    id_coppie=A.id; canali=["sano","guasto","fondo_bianco","fondo_hust"]; %#ok<NASGU>
    save(fullfile(out,'segnali_12k.mat'),'segnali','Fs','canali','id_coppie');
    disp(V(:,{'id','rms_sano','rms_delta','delta_hust_dB','dentro_SES'}))
    fprintf('Coppie %d, righe totali con i controlli %d\n',height(V),height(T))
end

function x=catena(S,Fs,gain)
    x=acquisizione(double(S.acc_y),S.Fs,Fs);
    fc=14.6*S.info.P.k_BPFO*S.info.rpm/60;
    N=numel(x); f=(0:N-1)'*Fs/N; f=min(f,Fs-f);
    x=real(ifft(fft(x).*((f<=fc)+gain*(f>fc))));
    x=x-mean(x);
end
