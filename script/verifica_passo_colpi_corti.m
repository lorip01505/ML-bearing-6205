%% verifica_passo_colpi_corti.m
% Verifica del passo del solutore (D37: ode4, 5 us) per i colpi piu' corti
% introdotti da D50/D51 (s = 0,1 e velocita' fino a 4000 rpm).
% Ogni caso si simula con il passo normale (5 us) e con un passo 5 volte piu'
% fine (1 us) come riferimento; si confrontano errore sull'impulso, rms e
% alcune feature sul segnale pulito (acc_y, senza rumore). Non salva prove.
% Risultato del 20/10/2026: note tecniche Fase 3 §11. Durata ~15 min.

root = fileparts(fileparts(mfilename('fullpath')));
params_guasto; params_feature;
casi  = [0.10 4000; 0.10 3000; 0.20 4000];    % [severity rpm], colpi da 13,6 / 18,1 / 27,2 us
passi = [5e-6 1e-6];
fout  = fullfile(root,'dati','verifica_passo_colpi_corti.txt');
fid = fopen(fout,'w');
fprintf(fid, 's\trpm\th_us\tdt_imp_us\tpassi_per_colpo\terr_imp_pct\trms_y\tenv1x\tenv1x_rel\tfrac34\tt_calc_s\n');
mdl = 'modello_guasto'; load_system(mdl);
R = struct();
for c = 1:size(casi,1)
    s = casi(c,1); rp = casi(c,2);
    seed = 100000*round(100*s) + rp + 1;          % stessa regola del dataset (run 1)
    [F_tab, imp] = genera_impulsi_guasto(s, rp, seed);
    for ih = 1:numel(passi)
        h = passi(ih);
        in = Simulink.SimulationInput(mdl);
        in = in.setVariable('rpm',rp).setVariable('omega',rp*2*pi/60) ...
               .setVariable('F_guasto_tab',F_tab).setVariable('h_g',h);
        tic; out = sim(in); tc = toc;
        t_all = out.acc_y.Time; keep = t_all >= T_trans;
        ay = squeeze(out.acc_y.Data); ay = ay(keep);
        imp_sim = out.impulso_cum.Data(end); imp_tab = trapz(F_tab(:,1), F_tab(:,2));
        err = 100*(imp_sim - imp_tab)/imp_tab;
        F = estrai_feature(ay, Fs, rp, PF);
        fprintf(fid, '%.2f\t%d\t%.0f\t%.1f\t%.1f\t%+.3f\t%.4f\t%.4f\t%.4f\t%.4f\t%.0f\n', ...
            s, rp, h*1e6, imp.dt_imp*1e6, imp.dt_imp/h, err, rms(ay-mean(ay)), ...
            F.env_bpfo_1x, F.env_bpfo_1x_rel, F.frac_3_4k, tc);
        R(c,ih).ay = ay;
    end
    d = R(c,1).ay - R(c,2).ay;
    fprintf(fid, '   -> differenza 5us vs 1us: rms(diff)/rms(rif) = %.3f %%\n', ...
        100*rms(d)/rms(R(c,2).ay - mean(R(c,2).ay)));
end
fclose(fid);
type(fout)
