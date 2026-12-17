function verifica_periodicita_v32()
% Prova esplorativa SOLO sul gruppo principale, senza toccare le feature ufficiali.
% D41-D42: armoniche h=1,2,3 alla BPFO. D97: misura su picco +/-5 righe.
% Due spettri a banda intera (segnale e inviluppo quadratico), riferimento
% locale fra i punti medi con gli ordini adiacenti, escluso il picco.
    root = fileparts(fileparts(fileparts(mfilename('fullpath'))));
    d = fullfile(root,'dati','dataset_v3');
    T = readtable(fullfile(d,'feature_principale.csv'),'TextType','string');
    out = fullfile(root,'dati','verifica_v32','periodicita_principale.csv');
    Fs=12000;
    A=zeros(height(T),6);
    for i=1:height(T)
        S=load(fullfile(d,'principale',T.id(i)+".mat"),'info','acc_y','Fs');
        I=S.info;
        assert(strcmp(I.id,T.id(i)) && strcmp(I.gruppo,'principale'));
        bpfo=I.P.BPFO;
        % Stesso segnale di costruisci_tabella_v3, compreso fondo e D94.
        x=acquisizione(double(S.acc_y),S.Fs,Fs);
        N=numel(x); f=(0:N-1)'*Fs/N; f=min(f,Fs-f);
        fc=14.6*bpfo;
        rs=RandStream('mt19937ar','Seed',mod(I.seed_fondo+2^31,2^32));
        gain=10^(-rand(rs));
        x=real(ifft(fft(x).*((f<=fc)+gain*(f>fc))));
        x=acquisizione(x,Fs,Fs,struct('sigma',I.sigma_fondo,'seed',I.seed_fondo,'tipo',char(T.fondo(i))));
        x=x-mean(x);
        % Controllo contro la kurtosis della prova originaria prima del confronto.
        assert(abs(kurtosis(x)-T.kurtosis(i))<1e-8,'Segnale diverso per %s',I.id);
        A(i,:)=misura(x,bpfo,Fs);
        if mod(i,1000)==0, fprintf('%d/%d\n',i,height(T)); end
    end
    assert(all(isfinite(A),'all'));
    P=array2table(A,'VariableNames',{'raw1','raw2','raw3','ses1','ses2','ses3'});
    P.id=T.id;
    writetable(P,out);
    disp(out);
end

function a=misura(x,bpfo,Fs)
    N=numel(x);
    S=abs(fft([x abs(hilbert(x)).^2])).^2/N;
    a=zeros(3,2);
    for h=1:3
        j=round(h*bpfo*N/Fs);
        picco=j+(-5:5);
        banda=ceil((h-0.5)*bpfo*N/Fs):floor((h+0.5)*bpfo*N/Fs);
        rif=banda(abs(banda-j)>5);
        a(h,:)=10*log10(max(mean(S(picco+1,:),1),eps)./max(median(S(rif+1,:),1),eps));
    end
    a=a(:)';
end
