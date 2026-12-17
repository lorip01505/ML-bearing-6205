function controlli_fondi_v32()
% Controlli di sola acquisizione sul principale. Nessuna integrazione dinamica.
    root=fileparts(fileparts(fileparts(mfilename('fullpath'))));
    d=fullfile(root,'dati','verifica_v32'); out=fullfile(d,'coppie');
    A=readtable(fullfile(d,'audit_principale.csv'),'TextType','string');
    A=A(A.fonte~="bianco",:);
    assert(height(A)==3522 && numel(unique(A.id))==height(A));
    Fs=12000; N=2*Fs; f=(0:N-1)'*Fs/N; f=min(f,Fs-f);
    nomi=["N500","N502","N504"]; tipi=["hust","fase","bianco_pari_rms"];
    righe=cell(height(A),3); t=tic;
    for i=1:height(A)
        S=load(fullfile(root,'dati','dataset_v3','principale',A.id(i)+".mat"),'info','acc_y','Fs');
        I=S.info;
        assert(strcmp(I.id,A.id(i)) && strcmp(I.gruppo,'principale'));
        rs=RandStream('mt19937ar','Seed',mod(I.seed_fondo+2^31,2^32));
        gain=10^(-rand(rs)); assert(rand(rs)>=0.5);
        rs=RandStream('mt19937ar','Seed',I.seed_fondo);
        assert(nomi(randi(rs,3))==A.fonte(i));
        x=acquisizione(double(S.acc_y),S.Fs,Fs);
        fc=14.6*I.P.k_BPFO*I.rpm/60;
        x=real(ifft(fft(x).*((f<=fc)+gain*(f>fc))));
        x=x-mean(x);
        rum=@(tipo) acquisizione(zeros(N,1),Fs,Fs,...
            struct('sigma',I.sigma_fondo,'seed',I.seed_fondo,'tipo',tipo));
        b=rum('bianco'); r=rum('hust');
        % Una realizzazione per ID, con il seme della prova, separato da seed_fondo.
        rs=RandStream('mt19937ar','Seed',I.seed);
        phi=2*pi*rand(rs,N/2-1,1);
        Z=fft(r); y=real(ifft(Z.*exp(1i*[0;phi;0;-flipud(phi)])));
        assert(norm(abs(fft(y))-abs(Z))/norm(Z)<1e-12);
        fondi=[r,y,b*rms(r)/rms(b)];
        assert(max(abs(rms(fondi)/rms(r)-1))<1e-12);
        for j=1:3
            F=estrai_feature_v3(x+fondi(:,j),Fs,I.rpm);
            F.id=A.id(i); F.fonte=A.fonte(i); F.tipo=tipi(j); F.L_mm=I.L_mm;
            righe{i,j}=F;
        end
        if mod(i,500)==0 || i==10, fprintf('%d/%d in %.1f s\n',i,height(A),toc(t)); end
    end
    T=struct2table(vertcat(righe{:}));
    writetable(T,fullfile(out,'controlli_principale.csv'));
    fprintf('Righe %d in %.1f s\n',height(T),toc(t))
end
