function simula_coppie_v32()
% Solo le otto controparti sane richieste. Ripresa senza duplicare i MAT.
% setup_progetto; addpath('script/verifica_v32'); simula_coppie_v32
    root=fileparts(fileparts(fileparts(mfilename('fullpath'))));
    d=fullfile(root,'dati','verifica_v32');
    out=fullfile(d,'coppie','sani');
    if ~isfolder(out), mkdir(out); end
    A=readtable(fullfile(d,'risposta_casi.csv'),'TextType','string');
    assert(height(A)==8 && numel(unique(A.id))==8 && all(A.L_mm>3.5));
    piano=readtable(fullfile(root,'dati','dataset_v3','piano_principale.csv'),'TextType','char');
    Simulink.fileGenControl('set','CacheFolder',fullfile(root,'_cache','coppie_v32'), ...
        'CodeGenFolder',fullfile(root,'_cache','coppie_v32'),'createDir',true);
    for i=1:height(A)
        id=A.id(i);
        r=piano(strcmp(piano.id,id),:);
        assert(height(r)==1);
        S=load(fullfile(root,'dati','dataset_v3','principale',id+".mat"),'info','Fs');
        I=S.info;
        assert(strcmp(I.id,id) && strcmp(I.gruppo,'principale') && I.rpm==A.rpm(i) ...
            && abs(I.L_mm-A.L_mm(i))<1e-10 && I.seed_fondo==r.seed_fondo && I.seed==r.seed);
        % Nessuna chiamata a parametri_v3(P): manterremo il precarico originale.
        r.id={char("sano_"+id)}; r.gruppo={'coppie_v32'}; r.fascia={'sano'};
        r.L_mm=0; r.D_mm=I.D_mm; r.sigma_fondo=I.sigma_fondo;
        fp=fullfile(out,"sano_"+id+".mat");
        if ~isfile(fp)
            fprintf('AVVIO %d/8 %s, %d rpm, cfg=%d\n',i,id,I.rpm,I.cfg);
            R=simula_prova_v3(I.P,struct('L',0,'D',I.D_mm*1e-3),I.seed);
            assert(R.ok && R.pas.n==0 && all(isfinite(R.u_rel)) && all(R.Q_loss==0) ...
                && R.Q_loss_min==0 && R.Q_loss_max==0 && all(isfinite([R.acc_y(:);R.acc_x(:)])));
            temp=string(tempname(out))+".mat";
            salva_prova_v3(temp,R,I.P,r);
            movefile(temp,fp);
        end
        H=load(fp);
        assert(isequaln(H.info.P,I.P) && H.info.L_mm==0 && H.info.n_passaggi==0 ...
            && H.info.Q_loss_max==0 && H.Fs==S.Fs && H.info.seed_fondo==I.seed_fondo ...
            && H.info.sigma_fondo==I.sigma_fondo && H.info.seed==I.seed ...
            && numel(H.acc_y)==round(I.P.T_rec*H.Fs) && all(isfinite(H.acc_y)));
        fprintf('OK %d/8 %s, %.1f s, rms_y=%.8g m/s^2\n',i,id,H.info.t_calc,rms(double(H.acc_y)));
    end
end
