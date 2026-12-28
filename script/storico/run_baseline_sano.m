%% run_baseline_sano.m
% Simula modello_sano.slx a velocita' costante, verifica la fisica del
% segnale e salva la baseline (sano) per il confronto con la Fase 2.
%
% Velocita': di default 1800 rpm. Per un'altra velocita' definire PRIMA la
% variabile rpm_run, ad esempio:
%   >> rpm_run = 1500; run_baseline_sano
% (oppure usare script/storico/run_baseline_tutte_velocita.m)
%
% Il segnale e' l'accelerazione radiale del SUPPORTO A (carcassa), come un
% accelerometro reale.
%
% Output:
%   dati/baseline_sano_<rpm>rpm.mat           -> formato dati standard (vedi script/storico/salva_prova.m): 2 s di regime
%   report/figure/baseline_sano_<rpm>rpm.png  -> segnale nel tempo + spettro con fr, BPFO e risonanze

params_modello_sano;                       % parametri (calcolati a 1800 rpm)
if exist('rpm_run','var') && ~isempty(rpm_run)
    rpm = rpm_run;                         % nuova velocita': lo sbilanciamento (massa m_unb) resta lo stesso
    omega = rpm*2*pi/60;  fr = rpm/60;
    F_unb = U_res*omega^2;                 % la forza cresce con omega^2
end
mdl  = 'modello_sano';
root = radice_progetto(mfilename('fullpath'));   % cartella del progetto
if ~exist(fullfile(root,'modello',[mdl '.slx']),'file'), build_modello_sano; end
load_system(mdl);

%% Simulazione (le variabili passate qui hanno la precedenza sul workspace)
in  = Simulink.SimulationInput(mdl);
in  = in.setVariable('rpm',rpm).setVariable('omega',omega);
out = sim(in);

t_all  = out.acc_x.Time;
ax_all = squeeze(out.acc_x.Data);
ay_all = squeeze(out.acc_y.Data);

% scarta il transitorio iniziale (assestamento per peso e carico + avvio)
keep  = t_all >= T_trans;
t     = t_all(keep) - T_trans;
acc_x = ax_all(keep);
acc_y = ay_all(keep);

%% Spettro (ampiezza a singolo lato)
N  = numel(acc_y);
f  = (0:floor(N/2))'*Fs/N;
Ay = abs(fft(acc_y - mean(acc_y)))/N;  Ay = 2*Ay(1:numel(f));

% frequenze caratteristiche (stesse formule di bearing_params.m)
n_b = 9; d_b = 0.3126*25.4e-3; D_p = 1.537*25.4e-3;   % geometria CWRU (7.94 / 39.04 mm)
BPFO = n_b/2*fr*(1 - d_b/D_p);
BPFI = n_b/2*fr*(1 + d_b/D_p);

%% Verifiche fisiche
% 1X sul supporto: la forza rotante F_unb si divide sui due cuscinetti e arriva
% al supporto; 30-50 Hz sono molto sotto le risonanze, quindi e' quasi statico:
% x_supporto = (F_unb/2)/k_p   ->   a = omega^2 * x
% Ampiezza a 1X misurata ALLA FREQUENZA ESATTA su un numero intero di giri
% (proiezione sul seno a fr). Il picco della FFT invece sottostima l'ampiezza
% quando fr cade tra due righe dello spettro (leakage): es. 2000 rpm -> 33,33 Hz
% con risoluzione 1 Hz -> picco FFT piu' basso del 17 %.
n_giri   = floor((t(end)-t(1))*fr);
idx1X    = t < n_giri/fr;
a1X_sim  = 2*abs(mean(acc_y(idx1X).*exp(-1i*2*pi*fr*t(idx1X))));
[~,i1] = min(abs(f - fr));
a1X_fft  = max(Ay(max(i1-2,1):i1+2));        % solo per confronto
a1X_teo  = omega^2 * (F_unb/2)/k_p;
fprintf('\n=== Baseline sano @ %d rpm (fr = %.1f Hz) - accelerometro sul supporto A ===\n', rpm, fr);
fprintf('Ampiezza 1X simulata: %.4e m/s^2\n', a1X_sim);
fprintf('Picco 1X  teorico  : %.4e m/s^2  (errore %.2f %%)\n', a1X_teo, 100*(a1X_sim-a1X_teo)/a1X_teo);
fprintf('(picco FFT: %.4e m/s^2, influenzato dal leakage se fr non cade su una riga)\n', a1X_fft);
fprintf('RMS acc_y          : %.3e m/s^2\n', rms(acc_y));
fprintf('BPFO = %.1f Hz, BPFI = %.1f Hz  (nessun picco atteso: cuscinetto sano)\n', BPFO, BPFI);

% risonanze viste nel transitorio iniziale (primi 50 ms, risposta libera al carico)
% il carico e' simmetrico, quindi si eccitano i due modi "in fase" (f_sim)
tr = t_all < 0.05;
Ntr = nnz(tr); ftr = (0:floor(Ntr/2))'*Fs/Ntr;
Atr = abs(fft(ay_all(tr) - mean(ay_all(tr)))); Atr = Atr(1:numel(ftr));
sel = ftr > 500;  [pk, lc] = findpeaks(Atr(sel), ftr(sel), 'SortStr','descend', 'NPeaks', 2);
lc = sort(lc);
fprintf('Risonanze nel transitorio: %s Hz (attese %s Hz)\n', mat2str(round(lc')), mat2str(round(f_sim')));

%% Grafico
fig = figure('Name','Baseline sano','Color','w','Position',[100 100 1000 650]);
subplot(2,1,1);
plot(t, acc_y*1e3, 'b'); hold on; plot(t, acc_x*1e3, 'Color',[0.85 0.4 0.1]);
xlim([0 min(0.2, 6/fr)]); grid on;
xlabel('Tempo [s]'); ylabel('Accelerazione [mm/s^2]');
legend('radiale y (verticale)','radiale x (orizzontale)','Location','northeast');
title(sprintf('Supporto A (DE), sano, %d rpm - regime', rpm));

subplot(2,1,2);
semilogy(f, Ay, 'b'); hold on; grid on;
xlim([0 min(5000, Fs/2)]);
ylim([max(min(Ay(f>1)),1e-15) 1e-3]);
xline(fr,  'k--', '1X (fr)', 'LabelVerticalAlignment','bottom');
xline(BPFO,'r--', 'BPFO',    'LabelVerticalAlignment','bottom');
xline(BPFI,'m--', 'BPFI',    'LabelVerticalAlignment','bottom');
for k = 1:numel(f_sim)
    xline(f_sim(k),'g--', sprintf('modo %d', k), 'LabelVerticalAlignment','bottom');
end
xlabel('Frequenza [Hz]'); ylabel('|A_y| [m/s^2]');
title('Spettro: solo la componente 1X da sbilanciamento residuo, nessun picco a BPFO');

tag   = sprintf('baseline_sano_%drpm', rpm);
f_png = fullfile(root,'report','figure',[tag '.png']);
exportgraphics(fig, f_png, 'Resolution', 150);

%% Salvataggio nel formato dati standard (script/storico/salva_prova.m, decisioni D21-D27)
info = struct('classe','sano','severity',0,'rpm',rpm,'run',1,'seed',NaN, ...
              'nome_file',[tag '.mat'], ...
              'fr',fr,'BPFO',BPFO,'BPFI',BPFI, ...
              'k_rad',k_rad,'c_rad',c_rad,'k_ax',k_ax,'c_ax',c_ax,'F_load',F_load, ...
              'm_h',m_h,'k_p',k_p,'c_p',c_p, ...
              'D_shaft',D_shaft,'L_shaft',L_shaft,'L_span',L_span,'m_shaft',m_shaft, ...
              'G_iso',G_iso,'U_res',U_res,'F_unb',F_unb, ...
              'f_modi_in_fase',f_sim','f_modi_beccheggio',f_anti', ...
              'a1X_teorico',a1X_teo,'a1X_simulato',a1X_sim, ...
              'T_trans_scartato',T_trans,'rumore','nessuno (livello da definire in Fase 2)', ...
              'modello','modello_sano.slx','sensore','acc. radiale del supporto A (carcassa), frame World', ...
              'creato',string(datetime('now')));
f_mat = salva_prova(fullfile(root,'dati'), t, acc_x, acc_y, Fs, info);
fprintf('Salvati:\n  %s\n  %s\n', f_mat, f_png);
