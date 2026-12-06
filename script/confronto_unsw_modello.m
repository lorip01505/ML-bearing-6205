%% confronto_unsw_modello.m
% Cancello 1 (piano di risimulazione): il modello v3 riproduce cio' che si vede su UNSW?
%  (a) la stima fisica della lunghezza dallo spostamento (lunghezza_da_spostamento.m) applicata ai
%      dati veri del Test 1 alle dimensioni misurate (articolo Zhang 2022, Fig. 7: 1 mm a 2 700 giri,
%      2 mm a 230 000, 3,5 mm a 260 000, 5,4 mm a 320 000, 6,9 mm a 360 000);
%  (b) la stessa stima e l'rms sul modello v3 nelle stesse condizioni (10,5 kN, velocita' misurata,
%      profondita' efficace 50 um, tesi Zhang §3.4.1).
% Uscita: dati/confronto_unsw_modello.txt e report/figure/confronto_unsw_modello.png
root = fileparts(fileparts(mfilename('fullpath')));
d1 = fullfile(root,'dati','unsw','estratti','Test 1','6Hz');
L_mis = [1.0 2.0 3.5 5.4 6.9];  giri_mis = [2700 230000 260000 320000 360000];
Lf = dir(fullfile(d1,'vib_*_06.mat'));  g = arrayfun(@(x) sscanf(x.name,'vib_%d_'), Lf);
P0 = parametri_v3;
fid = fopen(fullfile(root,'dati','confronto_unsw_modello.txt'),'w');
fprintf(fid,'REALE UNSW Test 1 (accH, cella di carico)\n');
Lr_acc = nan(size(L_mis)); Lr_car = Lr_acc; rms_r = Lr_acc; fr_r = Lr_acc;
for i = 1:numel(L_mis)
    [~, j] = min(abs(g - giri_mis(i)));
    S = load(fullfile(Lf(j).folder, Lf(j).name));
    x = S.tacho - mean(S.tacho); k = find(diff(x > 0.5*max(x)) == 1); fr = S.Fs/mean(diff(k));
    a = 100*S.accH;
    Lr_acc(i) = lunghezza_da_spostamento(a, S.Fs, fr, P0);
    Lr_car(i) = lunghezza_da_spostamento(S.loadCell, S.Fs, fr, P0, 'carico');
    rms_r(i) = rms(a - mean(a));  fr_r(i) = fr;
    fprintf(fid,'  %6d giri (misurata %.1f mm): fr %.2f Hz, L da acc %.2f mm, L da carico %.2f mm, rms accH %.2f m/s^2\n', ...
        g(j), L_mis(i), fr, Lr_acc(i), Lr_car(i), rms_r(i));
end
fprintf(fid,'MODELLO v3 (10,5 kN, D = 50 um, stessa velocita'')\n');
Ls_acc = nan(size(L_mis)); rms_s = Ls_acc;
for i = 1:numel(L_mis)
    P = parametri_v3('F_load',10500,'rpm',60*fr_r(i),'cfg',1);        % supporto flottante come UNSW (D85)
    R = simula_prova_v3(P, struct('L',L_mis(i)*1e-3,'D',50e-6), 100+i);
    Ls_acc(i) = lunghezza_da_spostamento(R.acc_y, R.Fs, P.fr, P);
    rms_s(i) = rms(double(R.acc_y) - mean(R.acc_y));
    fprintf(fid,'  L %.1f mm: L da acc %.2f mm, rms %.2f m/s^2, kurtosis %.1f, t_calc %.0f s\n', ...
        L_mis(i), Ls_acc(i), rms_s(i), kurtosis(double(R.acc_y)), R.t_calc);
end
fclose(fid);
f = figure('Visible','off','Color','w','Position',[100 100 900 380]);
subplot(1,2,1); plot(L_mis, Lr_acc,'o-', L_mis, Lr_car,'s-', L_mis, Ls_acc,'^-', [0 8],[0 8],'k:'); grid on;
xlabel('lunghezza misurata [mm]'); ylabel('lunghezza stimata [mm]'); legend('UNSW da acc','UNSW da carico','modello v3 da acc','Location','northwest');
subplot(1,2,2); yyaxis left; plot(L_mis, rms_r,'o-'); ylabel('rms UNSW [m/s^2]');
yyaxis right; plot(L_mis, rms_s,'^-'); ylabel('rms modello [m/s^2]'); grid on; xlabel('lunghezza [mm]');
exportgraphics(f, fullfile(root,'report','figure','confronto_unsw_modello.png'),'Resolution',110); close(f);
type(fullfile(root,'dati','confronto_unsw_modello.txt'))
