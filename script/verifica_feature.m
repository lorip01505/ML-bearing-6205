%% verifica_feature.m
% Fase 3: verifiche della catena di estrazione delle feature (D40-D44).
%  1) segnali sintetici con risposta nota (A: modulazione d'ampiezza, B: rumore
%     bianco, C: treno di colpi periodico smorzato)
%  2) sani: inviluppo a BPFO al livello del rumore; guasti: molto sopra
%  3) controlli: inviluppo a BPFI e BSF ~ rumore anche sui guasti (il picco a
%     BPFO non e' un artefatto della catena)
%  4) 3000 rpm: ampiezza assoluta a BPFO crescente con la severita'
%  5) cv_intervallo sui guasti = dispersione vera degli intervalli (info.t_colpi)
%  6) stessa catena sui dati reali CWRU (97 sano, 130/197/234 anello esterno)
%  7) figura: report/figure/fase3_scatter_feature.png
% Richiede dati/dataset_features/feature_tabella.mat (costruisci_tabella_feature.m).
% Log: dati/dataset_features/verifica_feature_log.txt

root = fileparts(fileparts(mfilename('fullpath')));
dir_f = fullfile(root,'dati','dataset_features');
flog  = fullfile(dir_f,'verifica_feature_log.txt');
fid = fopen(flog,'w');
pr = @(varargin) fprintf(fid, varargin{:});
pr('Verifica feature - %s\n\n', string(datetime('now')));

params_feature;
load(fullfile(dir_f,'feature_tabella.mat'), 'T');

%% 1) Segnali sintetici
% Fs (20 kHz), durata (T_sim - T_trans = 2 s), rpm (1800), sigma_rumore e jitter_std vengono
% dai file dei parametri (params_feature chiama params_guasto): niente numeri riscritti qui.
N = round((T_sim - T_trans)*Fs);  t = (0:N-1)'/Fs;  fb = PF.k_BPFO*rpm/60;
x = (1 + 0.5*cos(2*pi*fb*t)).*sin(2*pi*3000*t);
F = estrai_feature(x, Fs, rpm, PF);
pr('1A) AM a BPFO, m = 0,5: env_bpfo_1x = %.4f (atteso 0,5000); 2x = %.1e; 3x = %.1e\n', ...
   F.env_bpfo_1x, F.env_bpfo_2x, F.env_bpfo_3x);
rng(1);  sg = sigma_rumore;  x = sg*randn(N,1);
F = estrai_feature(x, Fs, rpm, PF);
pr('1B) rumore bianco sigma %.3f: rms %.4f; rms in 1-5,5 kHz %.4f (atteso sigma*sqrt(4500/10000) = %.4f)\n', ...
   sg, F.rms, F.rms_banda_inv, sg*sqrt(4500/10000));
pr('    frazioni %.3f %.3f %.3f %.3f (attese 0,222 0,222 0,222 0,333); kurtosis %.2f (3); cv_intervallo %.3f\n', ...
   F.frac_1_2k, F.frac_2_3k, F.frac_3_4k, F.frac_4_5k5, F.kurtosis, F.cv_intervallo);
zeta = 0.03;  fm = 3000;
h = exp(-zeta*2*pi*fm*t).*sin(2*pi*fm*t);
x = zeros(N,1);  tk = 0.003:1/fb:t(end)-0.01;  x(round(tk*Fs)+1) = 1;  x = filter(h(1:400), 1, x);
F = estrai_feature(x, Fs, rpm, PF);
pr('1C) colpi periodici, modo %d Hz zeta %.2f: intervallo_rel %.4f (1); cv %.4f (~0);\n', fm, zeta, F.intervallo_rel, F.cv_intervallo);
pr('    dur_picco %.3f ms (decadimento esponenziale: ln2/(zeta*omega) = %.3f ms)\n\n', ...
   F.dur_picco_ms, log(2)/(zeta*2*pi*fm)*1e3);

%% 2) Sani contro guasti: inviluppo a BPFO
san = T.classe == 'sano';
pr('2) env_bpfo_1x_rel: sani max %.4f (media %.4f); guasti min %.3f (media %.3f); rapporto min guasti / max sani = %.0f\n\n', ...
   max(T.env_bpfo_1x_rel(san)), mean(T.env_bpfo_1x_rel(san)), ...
   min(T.env_bpfo_1x_rel(~san)), mean(T.env_bpfo_1x_rel(~san)), ...
   min(T.env_bpfo_1x_rel(~san))/max(T.env_bpfo_1x_rel(san)));

%% 3) e 5) Controlli BPFI/BSF e jitter (rilettura dei file)
nT = height(T);  aI = zeros(nT,1);  aS = zeros(nT,1);  cv_vero = nan(nT,1);
for i = 1:nT
    S = load(fullfile(root,'dati','dataset',T.file(i)), 'acc_y_mis', 'Fs', 'info');
    [~, ex] = estrai_feature(S.acc_y_mis, S.Fs, S.info.rpm, PF);
    fr = S.info.rpm/60;
    aI(i) = ex.ampl(PF.k_BPFI*fr)/ex.rms_y;
    aS(i) = ex.ampl(PF.k_BSF*fr)/ex.rms_y;
    if S.info.severity > 0
        d = diff(S.info.t_colpi);  cv_vero(i) = std(d)/mean(d);
    end
end
for c = {'sano','lieve','grave'}
    k = T.classe == c{1};
    pr('3) %-5s: inviluppo relativo a BPFO %.4f | a BPFI %.4f | a BSF %.4f (medie)\n', ...
       c{1}, mean(T.env_bpfo_1x_rel(k)), mean(aI(k)), mean(aS(k)));
end
pr('\n');

%% 4) 3000 rpm: ampiezza assoluta a BPFO contro severita'
k = T.rpm == 3000;
G = groupsummary(T(k,:), 'severity', 'mean', 'env_bpfo_1x');
pr('4) 3000 rpm, env_bpfo_1x medio [m/s^2]:');
pr(' s=%.2f: %.2f;', [G.severity G.mean_env_bpfo_1x]');
pr('  monotona: %d\n', all(diff(G.mean_env_bpfo_1x) > 0));
for r = [1500 1800 2000]
    G = groupsummary(T(T.rpm == r,:), 'severity', 'mean', 'env_bpfo_1x');
    pr('   %d rpm: monotona %d (', r, all(diff(G.mean_env_bpfo_1x) > 0));
    pr('%.1f ', G.mean_env_bpfo_1x);  pr(')\n');
end
pr('\n5) cv_intervallo sui guasti: misurato %.4f, vero (t_colpi) %.4f, jitter imposto (D32) %.4f\n\n', ...
   mean(T.cv_intervallo(~san)), mean(cv_vero(~san)), jitter_std);

%% 6) Dati reali CWRU (in g -> m/s^2)
% Il sano 97 e' campionato a 48 kHz, i guasti a 12 kHz (verificato il 17/11/2026
% dalla riga a 1x; fino ad allora anche il 97 era letto a 12 kHz, note tecniche Fase 3 §4.3).
casi = {'97','X097','sano',48000; '130','X130','OR 0,007"',12000; '197','X197','OR 0,014"',12000; '234','X234','OR 0,021"',12000};
pr('6) CWRU (canale DE; sano 48 kHz, guasti 12 kHz):\n');
pr('   %-10s %6s %8s %8s %10s %10s %10s %8s %8s\n', 'file', 'rpm', 'rms', 'kurt', 'env1x_rel', 'env2x_rel', 'cv_int', 'dur_ms', 'frac3_4k');
for i = 1:size(casi,1)
    D = load(fullfile(root,'dati','cwru',[casi{i,1} '.mat']));
    x = D.([casi{i,2} '_DE_time'])*9.81;
    if isfield(D, [casi{i,2} 'RPM']), r = double(D.([casi{i,2} 'RPM'])); else, r = 1797; end
    F = estrai_feature(x, casi{i,4}, r, PF);
    pr('   %-10s %6.0f %8.3f %8.2f %10.4f %10.4f %10.4f %8.3f %8.3f   (%s)\n', [casi{i,1} '.mat'], r, F.rms, F.kurtosis, ...
       F.env_bpfo_1x_rel, F.env_bpfo_2x_rel, F.cv_intervallo, F.dur_picco_ms, F.frac_3_4k, casi{i,3});
end
k = T.classe ~= 'sano' & T.rpm == 1800 & ismember(T.severity, [0.33 0.67 1]);
G = groupsummary(T(k,:), 'severity', 'mean', {'rms','kurtosis','env_bpfo_1x_rel','env_bpfo_2x_rel','cv_intervallo','dur_picco_ms','frac_3_4k'});
pr('   modello a 1800 rpm, s = 0,33 / 0,67 / 1 (medie su 5 run):\n');
for i = 1:height(G)
    pr('   %-10s %6d %8.3f %8.2f %10.4f %10.4f %10.4f %8.3f %8.3f\n', sprintf('s=%.2f', G.severity(i)), 1800, ...
       G.mean_rms(i), G.mean_kurtosis(i), G.mean_env_bpfo_1x_rel(i), G.mean_env_bpfo_2x_rel(i), ...
       G.mean_cv_intervallo(i), G.mean_dur_picco_ms(i), G.mean_frac_3_4k(i));
end
fclose(fid);

%% 7) Figura
col = [0.165 0.471 0.839; 0.922 0.408 0.204; 0.106 0.686 0.478];   % blu, arancio, acqua
mk  = {'o','s','^'};  cls = {'sano','lieve','grave'};
fig = figure('Color','w','Position',[100 100 1100 440],'Visible','off');
subplot(1,2,1); hold on;
for c = 1:3
    k = T.classe == cls{c};
    scatter(T.kurtosis(k), T.env_bpfo_1x_rel(k), 36, col(c,:), mk{c}, 'filled', 'MarkerFaceAlpha', 0.75);
end
set(gca,'YScale','log','Box','off','TickDir','out'); grid on; ax = gca; ax.GridAlpha = 0.12;
xlabel('kurtosis'); ylabel('inviluppo a BPFO / rms filtrato');
title('Sano contro guasto','FontWeight','normal'); legend(cls,'Location','southeast','Box','off');
subplot(1,2,2); hold on;
for c = 2:3
    k = T.classe == cls{c};
    scatter(T.frac_3_4k(k), T.env_bpfo_1x(k), 36, col(c,:), mk{c}, 'filled', 'MarkerFaceAlpha', 0.75);
end
set(gca,'Box','off','TickDir','out'); grid on; ax = gca; ax.GridAlpha = 0.12;
xlabel('frazione di energia in 3-4 kHz'); ylabel('inviluppo a BPFO [m/s^2]');
title('Lieve contro grave (tutte le velocità)','FontWeight','normal'); legend(cls(2:3),'Location','northwest','Box','off');
exportgraphics(fig, fullfile(root,'report','figure','fase3_scatter_feature.png'), 'Resolution', 150);
close(fig);
fprintf('Verifica completata: %s\n', flog);
