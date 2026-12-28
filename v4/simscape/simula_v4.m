function R = simula_v4(P, difetto, seme, opz)
%SIMULA_V4  Una prova con modello_v4.slx: segnale pulito dell'accelerometro sul supporto.
%
%   R = simula_v4(P, difetto, seme, opz)
%
% INGRESSI
%   P        parametri della macchina (parametri_v3, con cfg = 1)
%   difetto  .L lunghezza, .W larghezza, .D profondita' [mm], .e estremita' (0 tonde, 1 dritte)
%   seme     seme di partenza e irregolarita' dei passaggi
%   opz      facoltativo: .jitter_std (0,01 come D32), .var_std (0,137 come D33)
%
% USCITA R
%   R.fs, R.acc_y    12 kHz, [m/s^2], parte utile di P.T_rec secondi
%   R.Q_loss_max     carico massimo perso dalla sfera [N]
%   R.schiacciamento valori minimo e massimo [mm], da confrontare con i limiti della tabella
%   R.t_calc         tempo di calcolo [s]

    if nargin < 4, opz = struct(); end
    if ~isfield(opz, 'jitter_std'), opz.jitter_std = 0.01;  end
    if ~isfield(opz, 'var_std'),    opz.var_std    = 0.137; end
    assert(P.cfg == 1, 'simula_v4: la v4 vale per il supporto flottante (cfg = 1)');

    [tab, raggio] = tabella_del_difetto(difetto);
    [pos_tab, alt_tab] = passaggi(P, raggio, seme, opz);

    mdl = 'modello_v4';
    load_system(mdl);
    in = Simulink.SimulationInput(mdl);
    in = in.setVariable('P', P).setVariable('tab', tab);
    in = in.setVariable('pos_tab', pos_tab).setVariable('alt_tab', alt_tab);
    cronometro = tic;
    out = sim(in);
    R.t_calc = toc(cronometro);

    primo = round(P.T_trans/P.Ts_out) + 1;
    utili = primo:(primo + round(P.T_rec/P.Ts_out) - 1);
    R.fs = 12000;
    [p, q] = rat(R.fs*P.Ts_out);
    R.acc_y = resample(double(out.acc_y(utili)), p, q);
    R.Q_loss_max = max(out.Q_loss(utili));
    delta = P.delta_b0 - double(out.u_rel(utili)) - P.u_stat;
    R.schiacciamento = 1e3*[min(delta) max(delta)];
    assert(all(isfinite(R.acc_y)), 'simula_v4: valori non finiti');
end

function [tab, raggio] = tabella_del_difetto(d)
% Taglia la tabella generale alla lunghezza, larghezza, profondita' e forma richieste.
    persistent T
    if isempty(T)
        T = load(fullfile(fileparts(fileparts(mfilename('fullpath'))), 'fisica', 'tabella_contatto.mat'));
    end
    assi = {T.lunghezza(:), T.larghezza(:), T.profondita(:), T.schiacciamento(:), T.posizione(:)};
    entro = @(v, asse) min(max(v, asse(1)), asse(end));
    punto = {entro(d.L, assi{1}), entro(d.W, assi{2}), entro(d.D, assi{3}), assi{4}, assi{5}};
    peso = [1 - d.e, d.e];
    quota = 0;
    for k = 1:2
        F = griddedInterpolant(assi, squeeze(T.persa(k,:,:,:,:,:)), 'linear');
        quota = quota + peso(k)*squeeze(F(punto));
    end
    raggio = max(d.L, assi{1}(1))/2 + T.scia;        % [mm] oltre questa distanza la sfera non sente il difetto
    tab.posizione = assi{5}*raggio;                  % [mm]
    tab.schiacciamento = assi{4}*1e-3;               % [m], come il segnale delta del modello
    tab.quota = min(max(quota.', 0), 1);
end

function [pos_tab, alt_tab] = passaggi(P, raggio, seme, opz)
% Una sfera ogni 1/BPFO: la distanza dal centro scende da raggio a zero e risale.
    caso = RandStream('mt19937ar', 'Seed', seme);
    mezzo = 1e-3*raggio/P.v_contatto;                % [s] per percorrere il raggio
    assert(2*mezzo < 0.95/P.BPFO, 'simula_v4: il difetto occupa tutto il passo fra due sfere');
    centro = mezzo + rand(caso)/P.BPFO;
    tempi = 0;  distanze = raggio;  inizi = 0;  altezze = 1;
    while centro + mezzo < P.T_sim
        tempi = [tempi; centro - mezzo; centro; centro + mezzo]; %#ok<AGROW>
        distanze = [distanze; raggio; 0; raggio]; %#ok<AGROW>
        inizi = [inizi; centro - mezzo]; %#ok<AGROW>
        altezze = [altezze; 1 + opz.var_std*max(-3, min(3, randn(caso)))]; %#ok<AGROW>
        centro = centro + (1 + opz.jitter_std*randn(caso))/P.BPFO;
    end
    pos_tab = [tempi distanze; P.T_sim raggio];
    [~, primi] = unique(pos_tab(:,1), 'stable');
    pos_tab = pos_tab(primi, :);
    alt_tab = [inizi altezze];
    if alt_tab(2,1) <= 0, alt_tab(1,:) = []; end
end
