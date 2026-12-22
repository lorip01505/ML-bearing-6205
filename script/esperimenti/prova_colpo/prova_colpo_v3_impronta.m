%% prova_colpo_v3_impronta.m
% Variante C della prova del colpo (note tecniche Fase 6 §8.17, 17/12/2026): la sfera non e' un
% punto rigido ma tocca la pista su un'impronta di Hertz lunga 2b nel senso di rotolamento.
% Modello del cuscinetto invariato (modello_v3_prova con clip_Q = 0, identico a modello_v3);
% cambia solo il profilo h(t) (profilo_difetto_arrotondato con r_e = 0 e opz.b_impronta = b).
% Condizioni, semi e criterio: come prova_colpo_v3.m (Test 1 UNSW, 5 lunghezze):
%   (1) rms(6,9)/rms(1,0) a 12 kHz >= 2   (2) kurtosis a 12 kHz in [3,5 ; 11,5] per tutte.
% Uscita: dati/prova_colpo/risultati_impronta.csv
root = radice_progetto(mfilename('fullpath'));
addpath(fullfile(root,'script','esperimenti','prova_colpo'));
cache_w = fullfile(root,'_cache','prova_colpo_impronta');  if ~exist(cache_w,'dir'), mkdir(cache_w); end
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

% controllo: con b = 0 e r_e = 0 il profilo e' quello ufficiale
P = parametri_v3('F_load',10500,'rpm',60*fr_r(1),'cfg',1);
h0 = profilo_difetto(P, 1e-3, 50e-6, 101);
h1 = profilo_difetto_arrotondato(P, 1e-3, 50e-6, 101, 0, struct('b_impronta', 0));
fprintf('CONTROLLO profilo b = 0 uguale a profilo_difetto: %d\n', isequal(h0, h1));

T = table();
for i = 1:5
    P = parametri_v3('F_load',10500,'rpm',60*fr_r(i),'cfg',1);
    P.clip_Q = 0;
    b = semi_impronta(P.Q_max, P.d_b, P.D_p);
    [h_tab, pas] = profilo_difetto_arrotondato(P, L_mis(i)*1e-3, 50e-6, 100+i, 0, struct('b_impronta', b));
    in = Simulink.SimulationInput(mdl);
    in = in.setVariable('P', P).setVariable('h_tab', h_tab);
    tic;  out = sim(in);  t_calc = toc;
    n0 = round(P.T_trans/P.Ts_out) + 1;  N = round(P.T_rec/P.Ts_out);  sel = n0:(n0+N-1);
    [p, q] = rat(100e3/round(1/P.Ts_out));
    ay = resample(double(out.acc_y(sel)), p, q);  ql = resample(double(out.Q_loss(sel)), p, q);
    y = acquisizione(ay, 100e3, Fs12);
    r = table("C_impronta", L_mis(i), 2e3*b, rms(ay), kurtosis(ay), rms(y), kurtosis(y), ...
        max(ql)/P.Q_max, 1e6*pas.h_max, lunghezza_da_spostamento(ay, 100e3, P.fr, P), t_calc, ...
        'VariableNames', {'variante','L_mm','impronta_2b_mm','rms','kurt','rms12','kurt12','Qloss_su_Qmax','h_max_um','L_spost_mm','t_calc'});
    T = [T; r]; %#ok<AGROW>
    fprintf('  C L %.1f fatto (%.0f s): 2b %.2f mm, h_max %.1f um, rms12 %.2f, kurt12 %.1f\n', ...
        L_mis(i), t_calc, 2e3*b, 1e6*pas.h_max, rms(y), kurtosis(y));
end
writetable(T, fullfile(out_dir,'risultati_impronta.csv'));
fprintf('rapporto rms 6,9/1,0 (12 kHz) %.2f; kurtosis 12 kHz %.1f-%.1f\n', T.rms12(5)/T.rms12(1), min(T.kurt12), max(T.kurt12));
close_system(mdl, 0);

function b = semi_impronta(Q, Dw, dm)
% Semiasse dell'ellisse di contatto sfera-pista ESTERNA nel senso di rotolamento [m]
% (Hamrock & Brewe, formule approssimate; stessi dati di script/esperimenti/rigidezza_hertz_6205.m:
%  acciaio E = 208 GPa, nu = 0,3, conformita' f_o = 0,53).
    E = 208e9;  nu = 0.3;  Ep = E/(1 - nu^2);  fo = 0.53;
    Rx = 1/(2/Dw - 2/(dm + Dw));  Ry = 1/(2/Dw - 1/(fo*Dw));  R = 1/(1/Rx + 1/Ry);
    k  = 1.0339*(Ry/Rx)^0.636;    xi = 1.0003 + 0.5968*Rx/Ry;
    b  = (6*xi*Q*R/(pi*k*Ep))^(1/3);
end
