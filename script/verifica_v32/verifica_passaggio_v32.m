function verifica_passaggio_v32()
% Analisi separata dei segnali grezzi. Nessun aggiornamento dello SLX.
root=fileparts(fileparts(fileparts(mfilename('fullpath'))));
d=fullfile(root,'dati','verifica_v32','passaggio');
if ~isfolder(d),mkdir(d);end
cache=fullfile(root,'_cache','passaggio_v32');
Simulink.fileGenControl('set','CacheFolder',cache,'CodeGenFolder',cache,'createDir',true);
mdl='modello_v3'; load_system(mdl);
disp(get_param([mdl '/Hertz'],'Expr'))
U=readtable(fullfile(root,'dati','unsw','riepilogo_test1.csv'));
base=parametri_v3('cfg',1,'F_load',10500,'rpm',60*U.fr(1));
Lmm=[0.021*25.4 1 2 3.5 5.4 6.9];
for j=1:2
    P=base; P.h=base.h/j; P.Ts_out=P.h;
    P.T_rec=ceil(6/P.BPFO/P.h)*P.h; P.T_sim=P.T_trans+P.T_rec;
    for i=1:numel(Lmm)
        file=fullfile(d,sprintf('passo%d_L%d.mat',j,i));
        if isfile(file),continue;end
        L=Lmm(i)*1e-3; D=50e-6;
        [h_tab,pas]=profilo_difetto(P,L,D,101,struct('jitter_std',0,'var_std',0));
        in=Simulink.SimulationInput(mdl);
        in=in.setVariable('P',P).setVariable('h_tab',h_tab);
        out=sim(in);
        t=(0:numel(out.acc_y)-1)'*P.h; ay=double(out.acc_y(:));
        u=-double(out.u_rel(:)); q=double(out.Q_loss(:));
        assert(all(isfinite([u;q;ay])) && abs(t(end)-P.T_sim)<P.h);
        h=interp1(h_tab(:,1),h_tab(:,2),min(t,P.T_sim));
        delta=P.delta_b0+u-P.u_stat;
        lin=max(0,P.Q_max*(1+1.5*(delta-P.delta_b0)/P.delta_b0));
        pred=lin.*(1-(max(delta-h,0)./max(delta,eps)).^1.5);
        err=max(abs(pred-q))/P.Q_max;
        assert(min(q)>=-1e-8 && all(q<=lin+1e-6));
        save(file,'P','pas','L','D','t','ay','u','q','h','delta','lin','err','-v7');
        fprintf('L=%.4f mm dt=%.1f us err=%g max Q/Q0=%.3f\n',1e3*L,P.h*1e6,err,max(q)/P.Q_max);
    end
end
end
