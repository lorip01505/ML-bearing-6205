function R = simula_prova_v3(P, difetto, seed)
%SIMULA_PROVA_V3  Una simulazione di modello_v3.slx (risimulazione, D78-D86).
%
%   R = simula_prova_v3(P, difetto, seed)
%
% INGRESSI
%   P        parametri della macchina (parametri_v3, gia' con i valori sorteggiati)
%   difetto  struttura: .L lunghezza dello sfaldamento [m] (0 = sano), .D profondita' [m]
%   seed     seme dei passaggi della sfera (profilo_difetto)
%
% USCITA R (segnali PULITI, senza fondo: il fondo si aggiunge dopo, D27/D72)
%   R.Fs        100 kHz (D74)
%   R.acc_x, R.acc_y   accelerazioni del supporto A [m/s^2], single, 2 s
%   R.u_rel     y_perno - y_supporto [m] (single), R.Q_loss carico perso dalla sfera [N] (single)
%   R.pas       passaggi della sfera (profilo_difetto)
%   R.t_calc    tempo di calcolo [s];  R.ok  true se tutti i valori sono finiti
%
% CATENA: profilo h(t) -> sim (ode4, 5 us, uscita a 200 kHz) -> scarto di 0,2 s ->
% filtro anti-aliasing e passaggio a 100 kHz (resample, FIR) -> R.

    [h_tab, pas] = profilo_difetto(P, difetto.L, difetto.D, seed);

    mdl = 'modello_v3';
    load_system(mdl);
    in = Simulink.SimulationInput(mdl);
    in = in.setVariable('P', P).setVariable('h_tab', h_tab);
    tic;  out = sim(in);  t_calc = toc;

    n0  = round(P.T_trans/P.Ts_out) + 1;               % primo campione dopo l'avvio
    N   = round(P.T_rec/P.Ts_out);                      % 2 s a 200 kHz
    sel = n0:(n0+N-1);
    pick = @(v) double(v(sel));
    ax = pick(out.acc_x);  ay = pick(out.acc_y);
    ur = pick(out.u_rel);  ql = pick(out.Q_loss);

    Fs_sol = round(1/P.Ts_out);                         % 200 kHz
    Fs     = 100e3;
    [p, q] = rat(Fs/Fs_sol);
    dec = @(x) single(resample(x, p, q));               % FIR anti-aliasing di resample

    R.Fs = Fs;
    R.acc_x = dec(ax);  R.acc_y = dec(ay);
    R.u_rel = dec(ur);  R.Q_loss = dec(ql);
    R.pas = pas;  R.t_calc = t_calc;
    R.ok = all(isfinite(ay)) && all(isfinite(ax));
    % verifica: con il difetto la sfera non puo' perdere piu' del suo carico (+5 % di dinamica)
    R.Q_loss_max = max(ql);  R.Q_loss_min = min(ql);
end
