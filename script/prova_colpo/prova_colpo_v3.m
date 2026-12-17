%% prova_colpo_v3.m
% Prova piccola sul modello del colpo (note tecniche Fase 6 §8.13, 17/12/2026).
% Condizioni del Test 1 UNSW (10,5 kN, velocita' misurata, cfg 1, D = 50 um), lunghezze misurate
% 1,0 / 2,0 / 3,5 / 5,4 / 6,9 mm come nel cancello 1 (confronto_unsw_modello.m). Solo il Test 1:
% Test 2 e 3 restano per la verifica.
%
% Varianti:  0  modello attuale (Q_loss non limitato, spigoli vivi)
%            A  Q_loss limitato a Q_max
%            B  A + spigoli arrotondati, r_e = 0,5 / 1 / 2 mm (scelta di prova senza fonte)
%
% CRITERIO FISSATO PRIMA (scritto nelle note tecniche Fase 6 §8.13 prima di eseguire): una variante e' promettente se
%   (1) rms(6,9 mm)/rms(1,0 mm) >= 2 (UNSW Test 1: 2,96)  e
%   (2) kurtosis a 12 kHz in [4 ; 10] per tutte e 5 le lunghezze.
% Le metriche si calcolano sul segnale pulito a 12 kHz (stessa acquisizione del reale, senza fondo)
% e, per confronto con il cancello 1, a piena banda.
%
% Uscite: dati/prova_colpo/risultati.txt, dati/prova_colpo/risultati.csv
root = fileparts(fileparts(fileparts(mfilename('fullpath'))));
addpath(fullfile(root,'script','prova_colpo'));
out_dir = fullfile(root,'dati','prova_colpo');  if ~exist(out_dir,'dir'), mkdir(out_dir); end
fid = fopen(fullfile(out_dir,'risultati.txt'),'w');
scrivi = @(varargin) [fprintf(fid, varargin{:}), fprintf(varargin{:})];
Fs12 = 12000;

%% 1) modello di prova
build_modello_v3_prova;
mdl = 'modello_v3_prova';  load_system(mdl);

%% 2) reale: UNSW Test 1 alle 5 misure
d1 = fullfile(root,'dati','unsw','estratti','Test 1','6Hz');
L_mis = [1.0 2.0 3.5 5.4 6.9];  giri_mis = [2700 230000 260000 320000 360000];
Lf = dir(fullfile(d1,'vib_*_06.mat'));  g = arrayfun(@(x) sscanf(x.name,'vib_%d_'), Lf);
fr_r = nan(1,5); rms_r = fr_r; ku_r = fr_r; rms12_r = fr_r; ku12_r = fr_r;
for i = 1:5
    [~, j] = min(abs(g - giri_mis(i)));
    S = load(fullfile(Lf(j).folder, Lf(j).name));
    x = S.tacho - mean(S.tacho); k = find(diff(x > 0.5*max(x)) == 1); fr_r(i) = S.Fs/mean(diff(k));
    a = 100*S.accH;  a = a - mean(a);
    rms_r(i) = rms(a);  ku_r(i) = kurtosis(a);
    y = acquisizione(a, S.Fs, Fs12);  rms12_r(i) = rms(y);  ku12_r(i) = kurtosis(y);
end
scrivi('REALE UNSW Test 1 (accH)\n');
for i = 1:5
    scrivi('  L %.1f mm: fr %.2f Hz | piena banda rms %.2f kurt %.1f | 12 kHz rms %.2f kurt %.1f\n', ...
        L_mis(i), fr_r(i), rms_r(i), ku_r(i), rms12_r(i), ku12_r(i));
end
scrivi('  rapporto rms 6,9/1,0: piena banda %.2f, 12 kHz %.2f\n\n', rms_r(5)/rms_r(1), rms12_r(5)/rms12_r(1));

%% 3) controlli: profilo con r_e = 0 identico, modello di prova con clip 0 identico all'ufficiale
P = parametri_v3('F_load',10500,'rpm',60*fr_r(1),'cfg',1);
h0 = profilo_difetto(P, 1e-3, 50e-6, 101);
h1 = profilo_difetto_arrotondato(P, 1e-3, 50e-6, 101, 0);
scrivi('CONTROLLO profilo r_e = 0 uguale a profilo_difetto: %d (max diff %.3g m)\n', isequal(h0,h1), max(abs(h0(:)-h1(:))));
R0 = simula_prova_v3(P, struct('L',1e-3,'D',50e-6), 101);
P.clip_Q = 0;
Rp = simula_v(mdl, P, h1);
scrivi('CONTROLLO modello di prova (clip 0) uguale all''ufficiale: max diff acc_y %.3g m/s^2 (rms %.2f)\n\n', ...
    max(abs(double(R0.acc_y) - Rp.acc_y)), rms(double(R0.acc_y)));

%% 4) varianti
var = struct('nome', {'0','A','B_0.5mm','B_1mm','B_2mm'}, 'clip', {0,1,1,1,1}, 'r_e', {0,0,0.5e-3,1e-3,2e-3});
T = table();
for v = 1:numel(var)
    for i = 1:5
        P = parametri_v3('F_load',10500,'rpm',60*fr_r(i),'cfg',1);
        P.clip_Q = var(v).clip;
        [h_tab, pas] = profilo_difetto_arrotondato(P, L_mis(i)*1e-3, 50e-6, 100+i, var(v).r_e);
        Rv = simula_v(mdl, P, h_tab);
        y = acquisizione(Rv.acc_y, Rv.Fs, Fs12);
        r = table(string(var(v).nome), L_mis(i), rms(Rv.acc_y), kurtosis(Rv.acc_y), rms(y), kurtosis(y), ...
            max(Rv.Q_loss)/P.Q_max, 1e6*pas.h_max, lunghezza_da_spostamento(Rv.acc_y, Rv.Fs, P.fr, P), Rv.t_calc, ...
            'VariableNames', {'variante','L_mm','rms','kurt','rms12','kurt12','Qloss_su_Qmax','h_max_um','L_spost_mm','t_calc'});
        T = [T; r]; %#ok<AGROW>
        fprintf('  %s L %.1f fatto (%.0f s)\n', var(v).nome, L_mis(i), Rv.t_calc);
    end
end
writetable(T, fullfile(out_dir,'risultati.csv'));

%% 5) esito per variante
scrivi('MODELLO (10,5 kN, D = 50 um, cfg 1, stessa velocita'' del Test 1)\n');
for v = 1:numel(var)
    k = T.variante == string(var(v).nome);  t = T(k,:);
    rap = t.rms12(5)/t.rms12(1);  kmin = min(t.kurt12);  kmax = max(t.kurt12);
    ok = rap >= 2 && kmin >= 4 && kmax <= 10;
    scrivi('Variante %s:\n', var(v).nome);
    for i = 1:5
        scrivi('  L %.1f: 12 kHz rms %.2f (x%.1f del reale) kurt %.1f | piena banda rms %.2f kurt %.1f | Qloss/Qmax %.2f | h_max %.0f um | L_spost %.2f mm\n', ...
            t.L_mm(i), t.rms12(i), t.rms12(i)/rms12_r(i), t.kurt12(i), t.rms(i), t.kurt(i), t.Qloss_su_Qmax(i), t.h_max_um(i), t.L_spost_mm(i));
    end
    scrivi('  rapporto rms 6,9/1,0 (12 kHz) %.2f [reale %.2f]; kurtosis 12 kHz %.1f-%.1f -> CRITERIO %s\n\n', ...
        rap, rms12_r(5)/rms12_r(1), kmin, kmax, string(ok));
end
fclose(fid);
close_system(mdl, 0);

function R = simula_v(mdl, P, h_tab)
% Come simula_prova_v3, ma sul modello di prova e con h_tab gia' calcolato.
    in = Simulink.SimulationInput(mdl);
    in = in.setVariable('P', P).setVariable('h_tab', h_tab);
    tic;  out = sim(in);  R.t_calc = toc;
    n0  = round(P.T_trans/P.Ts_out) + 1;  N = round(P.T_rec/P.Ts_out);  sel = n0:(n0+N-1);
    Fs_sol = round(1/P.Ts_out);  R.Fs = 100e3;  [p, q] = rat(R.Fs/Fs_sol);
    R.acc_y  = resample(double(out.acc_y(sel)), p, q);
    R.Q_loss = resample(double(out.Q_loss(sel)), p, q);
end
