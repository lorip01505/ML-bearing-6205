%% run_baseline_tutte_velocita.m
% Baseline sana a tutte le velocita' del progetto (1500, 1800, 2000, 3000 rpm)
% e verifica che il modello scali correttamente con la velocita'.
%
% Verifica attesa: lo sbilanciamento e' una massa fissa, quindi la forza vale
% U*omega^2 e l'accelerazione U*omega^4/(2 k_p): raddoppiando la velocita'
% l'ampiezza a 1X deve crescere di 2^4 = 16 volte.
%
% Output: un .mat e un .png per velocita' (da run_baseline_sano) +
%         dati/baseline_riepilogo.mat e report/figure/baseline_riepilogo_velocita.png

root = fileparts(fileparts(mfilename('fullpath')));
rpm_list = [1500 1800 2000 3000];
R = table('Size',[numel(rpm_list) 6], 'VariableTypes',repmat({'double'},1,6), ...
          'VariableNames',{'rpm','fr_Hz','BPFO_Hz','a1X_teorico','a1X_simulato','errore_pct'});

% solo_riepilogo = true  -> non risimula, rilegge i file dati/baseline_sano_<rpm>rpm.mat
if ~exist('solo_riepilogo','var'), solo_riepilogo = false; end
for kk_rpm = 1:numel(rpm_list)
    if solo_riepilogo
        S = load(fullfile(root,'dati',sprintf('baseline_sano_%drpm.mat', rpm_list(kk_rpm))));
        I = S.info;
        R(kk_rpm,:) = {I.rpm, I.fr, I.BPFO, I.a1X_teorico, I.a1X_simulato, 100*(I.a1X_simulato-I.a1X_teorico)/I.a1X_teorico};
    else
        rpm_run = rpm_list(kk_rpm);
        run_baseline_sano;  close(gcf);
        R(kk_rpm,:) = {rpm, fr, BPFO, a1X_teo, a1X_sim, 100*(a1X_sim-a1X_teo)/a1X_teo};
    end
end
clear rpm_run solo_riepilogo

disp(R);
% legge di scala: pendenza in scala log-log (attesa 4)
p = polyfit(log(R.rpm), log(R.a1X_simulato), 1);
fprintf('Pendenza log(a1X) vs log(rpm): %.3f (attesa 4)\n', p(1));

fig = figure('Color','w','Position',[100 100 750 430]);
loglog(R.rpm, R.a1X_teorico, 'k-', 'LineWidth', 1.2); hold on; grid on;
loglog(R.rpm, R.a1X_simulato, 'bo', 'MarkerFaceColor','b');
xticks(rpm_list); xlabel('Velocità [giri/min]'); ylabel('Ampiezza a 1X sul supporto A [m/s^2]');
legend('teoria: U·\omega^4/(2k_p)','simulazione','Location','northwest');
title(sprintf('Baseline sana: ampiezza a 1X vs velocità (pendenza %.2f, attesa 4)', p(1)));
exportgraphics(fig, fullfile(root,'report','figure','baseline_riepilogo_velocita.png'), 'Resolution', 150);
close(fig);
save(fullfile(root,'dati','baseline_riepilogo.mat'), 'R', 'p');
fprintf('Salvati dati/baseline_riepilogo.mat e report/figure/baseline_riepilogo_velocita.png\n');
