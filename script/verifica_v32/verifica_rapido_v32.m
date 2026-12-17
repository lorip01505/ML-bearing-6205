function verifica_rapido_v32()
% Stesso evento del MAT originale, medesima sequenza casuale, passo dimezzato.
root=fileparts(fileparts(fileparts(mfilename('fullpath'))));
d=fullfile(root,'dati','verifica_v32','passaggio');
A=readtable(fullfile(d,'audit_passaggi.csv'),'TextType','string');
[~,j]=min(A.campioni_evento);
S=load(fullfile(root,'dati','dataset_v3','principale',A.id(j)+".mat"));
I=S.info; P0=I.P;
[h_tab,pas]=profilo_difetto(P0,I.L_mm*1e-3,I.D_mm*1e-3,I.seed);
assert(isequal(pas.t_k-P0.T_trans,I.t_k));
mdl='modello_v3';cache=fullfile(root,'_cache','rapido_v32');
Simulink.fileGenControl('set','CacheFolder',cache,'CodeGenFolder',cache,'createDir',true);
load_system(mdl);
for j=1:4
    file=fullfile(d,sprintf('rapido%d.mat',j));
    if isfile(file),continue;end
    P=P0; P.h=P0.h/2^(j-1); P.Ts_out=P.h;
    P.T_rec=ceil(6/P0.BPFO/P0.h)*P0.h; P.T_sim=P.T_trans+P.T_rec;
    in=Simulink.SimulationInput(mdl);
    in=in.setVariable('P',P).setVariable('h_tab',h_tab);
    out=sim(in);
    ay=double(out.acc_y(:)); q=double(out.Q_loss(:)); t=(0:numel(ay)-1)'*P.h;
    assert(abs(t(end)-P.T_sim)<P.h && all(isfinite([ay;q])));
    if j==1
        x=single(resample(ay(round(P.T_trans/P.h)+1:end),1,2));
        % Evitare l'estremo del ricampionamento, tenere i primi cinque periodi.
        k=1:floor(5*S.Fs/P.BPFO);
        fprintf('Scarto dal MAT originale %g\n',norm(double(x(k))-double(S.acc_y(k)))/norm(double(S.acc_y(k))));
    end
    save(file,'P','pas','t','ay','q','-v7');
    fprintf('dt=%.3f us, max Q=%g\n',P.h*1e6,max(q(t>P.T_trans)));
end
end
