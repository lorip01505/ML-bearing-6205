function T = costruisci_sequenze()
%COSTRUISCI_SEQUENZE  Genera traiettorie sintetiche di degrado e relativi target RUL.
%
%   T = costruisci_sequenze()
%
% Ogni traiettoria e' UNA simulazione continua del modello_guasto.slx:
% la severita' cresce col tempo e viene aggiornata a ogni passaggio della
% sfera sul difetto. Il segnale misurato viene diviso in finestre, sulle
% quali si calcolano le stesse feature della Fase 3.
%
% ATTENZIONE: la legge di crescita e' imposta e non calibrata su un test
% run-to-failure. Il RUL risultante e' quindi un target sintetico, espresso
% in secondi simulati, e non una previsione della vita reale del cuscinetto.
%
% Prima dell'uso:
%   >> setup_progetto
%   >> T = costruisci_sequenze
%
% Configurazione principale (modificabile qui):
%   durata_vita_s       durata della degradazione, escluso il transitorio
%   durata_finestra_s   durata di ogni finestra per l'estrazione feature
%   legge_crescita      'lineare' oppure 'accelerata' (quadratica)
%   severity_iniziale   severita' all'inizio della traiettoria
%   severity_fine_vita  soglia di fine vita, raggiunta alla fine
%   velocita_rpm        velocita' simulate
%   run                 identificativi delle traiettorie indipendenti
%
% Per addestrare un regressore usare le colonne delle feature e, se noto,
% rpm. NON usare trajectory_id, time_s, severity o RUL_s come ingressi:
% sono identificativi/etichette e darebbero leakage del target.
%
% Output in dati/sequenze_rul/:
%   sequenze_rul.csv    una riga per finestra
%   sequenze_rul.mat    tabella, configurazione e segnali simulati

root = fileparts(fileparts(mfilename('fullpath')));
params_guasto;
params_feature;

%% Configurazione dell'esperimento sintetico
durata_vita_s = 5.0;
durata_finestra_s = 0.5;
legge_crescita = 'lineare';     % 'lineare' oppure 'accelerata' (quadratica)
severity_iniziale = 0.10;
severity_fine_vita = 0.80;      % soglia RUL, raggiunta al termine della vita
velocita_rpm = 1800;
run_ids = 1:3;
seed_base = 120000;

assert(durata_vita_s > 0, 'La durata della traiettoria deve essere positiva.');
assert(durata_finestra_s > 0 && durata_finestra_s <= durata_vita_s, ...
    'La finestra deve essere positiva e non superiore alla durata della traiettoria.');
assert(abs(durata_vita_s/durata_finestra_s - round(durata_vita_s/durata_finestra_s)) < 1e-10, ...
    'La durata deve essere un multiplo esatto della finestra.');
assert(severity_iniziale >= 0 && severity_iniziale < severity_fine_vita && severity_fine_vita <= 1, ...
    'Richieste severita'' iniziale < soglia finale, entrambe in [0,1].');
assert(all(velocita_rpm > 0) && all(run_ids >= 1), ...
    'Velocita'' e identificativi run devono essere positivi.');
assert(any(strcmp(legge_crescita, {'lineare','accelerata'})), ...
    'legge_crescita deve essere ''lineare'' o ''accelerata''.');

n_finestre = round(durata_vita_s/durata_finestra_s);
T_sim_traiettoria = T_trans + durata_vita_s;
dir_out = fullfile(root,'dati','sequenze_rul');
if ~exist(dir_out,'dir'), mkdir(dir_out); end

%% Simulazione continua di ogni traiettoria
mdl = 'modello_guasto';
load_system(mdl);
righe = cell(numel(velocita_rpm)*numel(run_ids)*n_finestre,1);
segnali = struct('trajectory_id',{},'rpm',{},'run',{},'t',{}, ...
    'acc_y',{},'acc_y_mis',{},'severity',{},'seed_impulsi',{},'seed_rumore',{});
indice_riga = 0;
indice_traiettoria = 0;

for irpm = 1:numel(velocita_rpm)
    rpm_prova = velocita_rpm(irpm);
    for irun = 1:numel(run_ids)
        run_id = run_ids(irun);
        indice_traiettoria = indice_traiettoria + 1;
        trajectory_id = sprintf('rpm%d_run%02d', rpm_prova, run_id);
        seed_impulsi = seed_base + 10000*run_id + rpm_prova;
        seed_rumore = seed_impulsi + 500000;

        fprintf('Traiettoria %s (%d/%d): costruzione impulsi...\n', ...
            trajectory_id, indice_traiettoria, numel(velocita_rpm)*numel(run_ids));
        [F_tab, imp] = genera_impulsi_progressivi(rpm_prova, seed_impulsi, ...
            T_sim_traiettoria, T_trans, durata_vita_s, severity_iniziale, ...
            severity_fine_vita, legge_crescita, w_max, Q_max, k_BPFO, ...
            k_FTF, r_pista_est, dt_tab, jitter_std, amp_std, amp_tronca, m_1x);

        in = Simulink.SimulationInput(mdl);
        in = in.setVariable('rpm',rpm_prova) ...
               .setVariable('omega',rpm_prova*2*pi/60) ...
               .setVariable('T_sim',T_sim_traiettoria) ...
               .setVariable('F_guasto_tab',F_tab);
        tic;
        out = sim(in);
        tempo_calcolo = toc;

        t_all = out.acc_y.Time(:);
        acc_y_all = squeeze(out.acc_y.Data);
        acc_y_all = acc_y_all(:);
        keep = t_all >= T_trans;
        t = t_all(keep) - T_trans;
        acc_y = acc_y_all(keep);
        assert(numel(t) == numel(acc_y) && numel(t) > 0, ...
            'La simulazione %s non ha restituito campioni utilizzabili.', trajectory_id);

        rs_noise = RandStream('mt19937ar','Seed',seed_rumore);
        acc_y_mis = acc_y + sigma_rumore*randn(rs_noise,size(acc_y));

        % Ogni finestra e' contigua alla successiva e appartiene alla stessa
        % simulazione; non si ricreano condizioni iniziali a ogni step.
        for iw = 1:n_finestre
            t_start = (iw-1)*durata_finestra_s;
            t_end = iw*durata_finestra_s;
            t_centro = (t_start+t_end)/2;
            idx = t >= t_start & t < t_end;
            if iw == n_finestre
                idx = t >= t_start & t <= t_end;
            end
            assert(nnz(idx) >= 100, ...
                'Campioni insufficienti nella finestra %d della traiettoria %s.', iw, trajectory_id);

            F = estrai_feature(acc_y_mis(idx), Fs, rpm_prova, PF);
            if isfield(F,'rpm'), F = rmfield(F,'rpm'); end
            severity_finestra = legge_severita(t_centro, durata_vita_s, ...
                severity_iniziale, severity_fine_vita, legge_crescita);
            rul_s = max(0,durata_vita_s-t_centro);
            meta = table(string(trajectory_id), rpm_prova, run_id, iw, ...
                t_start, t_end, t_centro, severity_finestra, rul_s, ...
                string(legge_crescita), 'VariableNames', ...
                {'trajectory_id','rpm','run','window','time_start_s','time_end_s', ...
                 'time_s','severity','RUL_s','growth_law'});
            indice_riga = indice_riga + 1;
            righe{indice_riga} = [meta struct2table(F)];
        end

        segnali(indice_traiettoria).trajectory_id = trajectory_id;
        segnali(indice_traiettoria).rpm = rpm_prova;
        segnali(indice_traiettoria).run = run_id;
        segnali(indice_traiettoria).t = t;
        segnali(indice_traiettoria).acc_y = acc_y;
        segnali(indice_traiettoria).acc_y_mis = acc_y_mis;
        segnali(indice_traiettoria).severity = legge_severita(t, durata_vita_s, ...
            severity_iniziale, severity_fine_vita, legge_crescita);
        segnali(indice_traiettoria).seed_impulsi = seed_impulsi;
        segnali(indice_traiettoria).seed_rumore = seed_rumore;

        fprintf('  completata in %.1f s: %d colpi, %d finestre, severita'' %.2f -> %.2f\n', ...
            tempo_calcolo, imp.n_colpi, n_finestre, severity_iniziale, severity_fine_vita);
    end
end

T = vertcat(righe{1:indice_riga});
T = sortrows(T, {'trajectory_id','window'});
feature_mat = T{:,11:end};
if any(~isfinite(feature_mat(:)))
    error(['Feature non finite nel dataset sequenziale. Aumentare ' ...
        'durata_finestra_s o verificare il segnale simulato.']);
end
config = struct('durata_vita_s',durata_vita_s, ...
    'durata_finestra_s',durata_finestra_s,'legge_crescita',legge_crescita, ...
    'severity_iniziale',severity_iniziale,'severity_fine_vita',severity_fine_vita, ...
    'velocita_rpm',velocita_rpm,'run',run_ids,'seed_base',seed_base, ...
    'T_trans',T_trans,'Fs',Fs,'sigma_rumore',sigma_rumore, ...
    'nota','RUL sintetico in secondi simulati; legge imposta, non calibrata su run-to-failure.');

save(fullfile(dir_out,'sequenze_rul.mat'),'T','config','segnali','-v7.3');
writetable(T,fullfile(dir_out,'sequenze_rul.csv'));
fprintf('Dataset sequenze salvato: %d righe x %d colonne in %s\n', ...
    height(T),width(T),dir_out);
end

function [F_tab, imp] = genera_impulsi_progressivi(rpm, seed, T_end, T_trans, ...
        durata_vita, s0, s_end, legge, w_max, Q_max, k_BPFO, k_FTF, ...
        r_pista_est, dt_tab, jitter_std, amp_std, amp_tronca, m_1x)
% Costruisce un treno di colpi con larghezza e ampiezza dipendenti dal tempo.
rs = RandStream('mt19937ar','Seed',seed);
fr = rpm/60;
T_bpfo = 1/(k_BPFO*fr);
v = 2*pi*(k_FTF*fr)*r_pista_est;
t_k = zeros(ceil(1.2*T_end/T_bpfo)+10,1);
t_imp = T_bpfo*rand(rs);
n = 0;
while t_imp + s_end*w_max/v < T_end
    n = n + 1;
    t_k(n) = t_imp;
    t_imp = t_imp + T_bpfo*(1+jitter_std*randn(rs));
end
t_k = t_k(1:n);

z = randn(rs,n,1);
fuori = abs(z) > amp_tronca;
while any(fuori)
    z(fuori) = randn(rs,nnz(fuori),1);
    fuori = abs(z) > amp_tronca;
end

F_tab = [0 0];
for k = 1:n
    t_rel = min(max(t_k(k)-T_trans,0),durata_vita);
    s = legge_severita(t_rel,durata_vita,s0,s_end,legge);
    if s <= 0, continue; end
    dt_imp = s*w_max/v;
    A_k = s*Q_max*(1+amp_std*z(k))*(1+m_1x*cos(2*pi*fr*t_k(k)));
    np = max(ceil(dt_imp/dt_tab),16)+1;
    tau = linspace(0,dt_imp,np)';
    forza = A_k*sin(pi*tau/dt_imp);
    forza([1 end]) = 0;
    F_tab = [F_tab; t_k(k)+tau, forza]; %#ok<AGROW>
end
F_tab = sortrows(F_tab,1);
if F_tab(end,1) < T_end
    F_tab = [F_tab; T_end 0];
elseif F_tab(end,1) == T_end
    F_tab(end,2) = 0;
else
    error('Il treno di impulsi supera la durata della simulazione.');
end
imp.n_colpi = n;
end

function s = legge_severita(t, durata_vita, s0, s_end, legge)
u = min(max(t/durata_vita,0),1);
switch legge
    case 'lineare'
        q = u;
    case 'accelerata'
        q = u.^2;
    otherwise
        error('Legge di crescita non riconosciuta: %s', legge);
end
s = s0+(s_end-s0).*q;
end