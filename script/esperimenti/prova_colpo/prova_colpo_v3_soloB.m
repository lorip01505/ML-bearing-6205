%% prova_colpo_v3_soloB.m
% Seconda prova in parallelo a prova_colpo_v3.m (note tecniche Fase 6 §8.13, 17/12/2026):
% spigoli arrotondati (r_e = 0,5 / 1 / 2 mm) SENZA la limitazione di Q_loss (clip_Q = 0),
% per separare l'effetto dei bordi da quello della variante A. Stesse condizioni (Test 1 UNSW),
% stessi semi, stesso modello di prova (gia' creato da prova_colpo_v3.m: qui solo caricato).
% Cache di Simulink separata per non entrare in conflitto con l'altro processo.
% Uscita: dati/prova_colpo/risultati_soloB.csv
root = radice_progetto(mfilename('fullpath'));
addpath(fullfile(root,'script','esperimenti','prova_colpo'));
cache_w = fullfile(root,'_cache','prova_colpo_soloB');  if ~exist(cache_w,'dir'), mkdir(cache_w); end
Simulink.fileGenControl('set','CacheFolder',cache_w,'CodeGenFolder',cache_w,'createDir',true);
out_dir = fullfile(root,'dati','prova_colpo');
Fs12 = 12000;
mdl = 'modello_v3_prova';  load_system(fullfile(root,'script','esperimenti','prova_colpo',[mdl '.slx']));

d1 = fullfile(root,'dati','unsw','estratti','Test 1','6Hz');
L_mis = [1.0 2.0 3.5 5.4 6.9];  giri_mis = [2700 230000 260000 320000 360000];
Lf = dir(fullfile(d1,'vib_*_06.mat'));  g = arrayfun(@(x) sscanf(x.name,'vib_%d_'), Lf);
fr_r = nan(1,5);
for i = 1:5
    [~, j] = min(abs(g - giri_mis(i)));
    S = load(fullfile(Lf(j).folder, Lf(j).name), 'tacho', 'Fs');
    x = S.tacho - mean(S.tacho); k = find(diff(x > 0.5*max(x)) == 1); fr_r(i) = S.Fs/mean(diff(k));
end

var = struct('nome', {'Bsolo_0.5mm','Bsolo_1mm','Bsolo_2mm'}, 'r_e', {0.5e-3, 1e-3, 2e-3});
T = table();
for v = 1:numel(var)
    for i = 1:5
        P = parametri_v3('F_load',10500,'rpm',60*fr_r(i),'cfg',1);
        P.clip_Q = 0;
        [h_tab, pas] = profilo_difetto_arrotondato(P, L_mis(i)*1e-3, 50e-6, 100+i, var(v).r_e);
        in = Simulink.SimulationInput(mdl);
        in = in.setVariable('P', P).setVariable('h_tab', h_tab);
        tic;  out = sim(in);  t_calc = toc;
        n0 = round(P.T_trans/P.Ts_out) + 1;  N = round(P.T_rec/P.Ts_out);  sel = n0:(n0+N-1);
        [p, q] = rat(100e3/round(1/P.Ts_out));
        ay = resample(double(out.acc_y(sel)), p, q);  ql = resample(double(out.Q_loss(sel)), p, q);
        y = acquisizione(ay, 100e3, Fs12);
        r = table(string(var(v).nome), L_mis(i), rms(ay), kurtosis(ay), rms(y), kurtosis(y), ...
            max(ql)/P.Q_max, 1e6*pas.h_max, lunghezza_da_spostamento(ay, 100e3, P.fr, P), t_calc, ...
            'VariableNames', {'variante','L_mm','rms','kurt','rms12','kurt12','Qloss_su_Qmax','h_max_um','L_spost_mm','t_calc'});
        T = [T; r]; %#ok<AGROW>
        fprintf('  %s L %.1f fatto (%.0f s)\n', var(v).nome, L_mis(i), t_calc);
    end
end
writetable(T, fullfile(out_dir,'risultati_soloB.csv'));
close_system(mdl, 0);
