%% prova_modello_v3.m
% Prima verifica del modello v3 (D81): tre casi, figura di un passaggio della sfera.
% Non scrive nel dataset. Figura: report/figure/v3_passaggio_<caso>.png; numeri nel log.
%   A  150 N, 1800 rpm, L = 1 mm,    D = 0,10 mm  (riferimento del progetto)
%   B  10,5 kN, 360 rpm, L = 3 mm,   D = 0,05 mm  (condizioni UNSW: Test 1, 6 Hz)
%   C  150 N, 1800 rpm, L = 0,18 mm, D = 0,28 mm  (difetto CWRU 0,007")
root = fileparts(fileparts(mfilename('fullpath')));
casi = struct('nome',{'A','B','C'}, 'F',{150,10500,150}, 'rpm',{1800,360,1800}, ...
              'L',{1e-3,3e-3,0.18e-3}, 'D',{0.1e-3,0.05e-3,0.28e-3});
flog = fullfile(root,'dati','prova_modello_v3_log.txt');  fid = fopen(flog,'w');
for i = 1:numel(casi)
    cc = casi(i);
    P = parametri_v3('F_load',cc.F,'rpm',cc.rpm);
    R = simula_prova_v3(P, struct('L',cc.L,'D',cc.D), 7);
    t = (0:numel(R.acc_y)-1)'/R.Fs;
    ay = double(R.acc_y) - mean(R.acc_y);
    % passaggio da mostrare: il primo che entra dopo 0,5 s del tratto registrato
    tk = R.pas.t_k - P.T_trans;  k = find(tk > 0.5, 1);
    w  = t >= tk(k) - 0.3*R.pas.durata - 0.5e-3 & t <= tk(k) + 1.3*R.pas.durata + 2e-3;
    % h del passaggio ricostruito con la stessa geometria
    [h_tab] = profilo_difetto(P, cc.L, cc.D, 7);
    hh = interp1(h_tab(:,1) - P.T_trans, h_tab(:,2), t(w), 'linear', 0);
    f = figure('Visible','off','Color','w','Position',[100 100 900 800]);
    tt = 1e3*(t(w) - tk(k));
    subplot(4,1,1); plot(tt, 1e6*hh); ylabel('h [\mum]'); grid on;
    title(sprintf('Caso %s: %g N, %d rpm, L = %.2f mm, D = %.2f mm (\\delta_{b0} = %.1f \\mum)', ...
        cc.nome, cc.F, cc.rpm, 1e3*cc.L, 1e3*cc.D, 1e6*P.delta_b0));
    subplot(4,1,2); plot(tt, R.Q_loss(w)); ylabel('Q_{loss} [N]'); grid on; yline(P.Q_max,'r--','Q_{max}');
    subplot(4,1,3); plot(tt, 1e6*(double(R.u_rel(w)) - mean(R.u_rel))); ylabel('u_{rel} - media [\mum]'); grid on;
    subplot(4,1,4); plot(tt, ay(w)); ylabel('acc_y [m/s^2]'); xlabel('tempo dall''entrata [ms]'); grid on;
    exportgraphics(f, fullfile(root,'report','figure',sprintf('v3_passaggio_%s.png',cc.nome)), 'Resolution', 110);
    close(f);
    fprintf(fid, ['%s: t_calc %.1f s, ok %d, passaggi %d, durata %.3f ms, h_max %.2f um, Q_loss max %.1f N (Q_max %.1f), ' ...
        'min %.2f, rms acc_y %.3f m/s^2, kurtosis %.1f\n'], cc.nome, R.t_calc, R.ok, R.pas.n, 1e3*R.pas.durata, ...
        1e6*R.pas.h_max, R.Q_loss_max, P.Q_max, R.Q_loss_min, rms(ay), kurtosis(ay));
    save(fullfile(tempdir, sprintf('v3_caso_%s.mat', cc.nome)), 'R', 'P', 'cc');
end
fclose(fid);  type(flog)
