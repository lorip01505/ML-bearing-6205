function verifica_bande_v32()
% Stesso filtro di estrai_feature_v3, scelto sul misto, applicato ai singoli contributi.
    root=fileparts(fileparts(fileparts(mfilename('fullpath'))));
    d=fullfile(root,'dati','verifica_v32','coppie');
    S=load(fullfile(d,'segnali_12k.mat')); Fs=S.Fs;
    P=readtable(fullfile(d,'feature_coppie.csv'),'TextType','string');
    V=readtable(fullfile(d,'verifica_fisica.csv'),'TextType','string');
    assert(isequal(V.id,S.id_coppie));
    righe=cell(height(V),1);
    for i=1:height(V)
        F=P(P.tipo=="hust" & P.id==V.id(i),:);
        assert(height(F)==2 && range(F.lo_Hz)==0 && range(F.hi_Hz)==0);
        lo=F.lo_Hz(1); hi=F.hi_Hz(1);
        [z,p,k]=butter(4,[lo hi]/(Fs/2),'bandpass'); [sos,g]=zp2sos(z,p,k);
        Y=S.segnali(:,:,i); r=Y(:,4); delta=Y(:,2)-Y(:,1);
        b=filtfilt(sos,g,r-mean(r)); q=filtfilt(sos,g,delta-mean(delta));
        env=abs(hilbert(b)); se=env.^2-mean(env.^2);
        N=numel(r); f=(0:N-1)'*Fs/N; A=abs(fft(se)).^2/N;
        [~,k0]=min(abs(f-V.BPFO_Hz(i))); lin=k0+(-5:5);
        assert(f(k0)==V.centro_SES_Hz(i));
        [~,m]=max(A(lin)); kmax=lin(m);
        [~,ka]=min(abs(f-V.ordine_vicino(i)*V.rotazione_HUST_Hz(i)));
        ref=f>0.5*V.BPFO_Hz(i) & f<max(1.5*V.BPFO_Hz(i),min(10*V.BPFO_Hz(i),0.8*(hi-lo)));
        ref(lin)=false;
        ses=10*log10(mean(A(lin))/max(median(A(ref)),eps));
        H=P(P.tipo=="hust_incremento" & P.guasto==0 & P.id==V.id(i),:);
        assert(H.lo_Hz==lo && H.hi_Hz==hi && abs(ses-H.ses_bpfo_db)<1e-6);
        U=struct('id',V.id(i),'lo_Hz',lo,'hi_Hz',hi,'delta_hust_dB',V.delta_hust_dB(i),...
           'delta_hust_in_banda_dB',20*log10(rms(q)/rms(b)),'SES_solo_fondo_dB',ses,...
           'picco_locale_fondo_Hz',f(kmax),'ordine_HUST_bin_Hz',f(ka),...
           'coincide',kmax==ka,'quota_picco',A(kmax)/sum(A(lin)));
        righe{i}=U;
    end
    T=struct2table(vertcat(righe{:})); disp(T)
    writetable(T,fullfile(d,'bande.csv'))
end
