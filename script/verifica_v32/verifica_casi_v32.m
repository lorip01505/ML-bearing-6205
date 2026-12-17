function verifica_casi_v32()
% Stesse macchine, stesso rilevatore per coppia. Cambia solo il fondo.
    root=fileparts(fileparts(fileparts(mfilename('fullpath'))));
    out=fullfile(root,'dati','verifica_v32');
    A=readtable(fullfile(out,'esiti_periodicita.csv'),'TextType','string');
    A=A(A.L_mm>3.5 & (A.riferimento==0 | A.aggiunta==0),:);
    righe={}; Fs=12000;
    for i=1:height(A)
        S=load(fullfile(root,'dati','dataset_v3','principale',A.id(i)+".mat"),'info','acc_y','Fs');
        I=S.info;
        assert(strcmp(I.gruppo,'principale'));
        rs=RandStream('mt19937ar','Seed',mod(I.seed_fondo+2^31,2^32));
        gain=10^(-rand(rs));
        assert(rand(rs)>=0.5);
        x=acquisizione(double(S.acc_y),S.Fs,Fs);
        N=numel(x); f=(0:N-1)'*Fs/N; f=min(f,Fs-f);
        fc=14.6*I.P.BPFO;
        x=real(ifft(fft(x).*((f<=fc)+gain*(f>fc))));
        x=x-mean(x);
        y=acquisizione(x,Fs,Fs,struct('sigma',I.sigma_fondo,'seed',I.seed_fondo,'tipo','hust'));
        b=acquisizione(x,Fs,Fs,struct('sigma',I.sigma_fondo,'seed',I.seed_fondo,'tipo','bianco'));
        segnali={y,b,x,y-x};
        tipi=["hust","bianco","pulito","solo_fondo"];
        for j=1:numel(tipi)
            z=segnali{j};
            E=struct('id',A.id(i),'fonte',A.fonte(i),'tipo',tipi(j),'L_mm',I.L_mm,...
                'rapporto_dB',20*log10(rms(x)/rms(y-x)));
            righe{end+1,1}=[struct2table(E) struct2table(estrai_feature_v3(z,Fs,I.rpm))]; %#ok<AGROW>
        end
    end
    writetable(vertcat(righe{:}),fullfile(out,'casi_principale.csv'));
end
