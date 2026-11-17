%% prova_pilota_guasto.m
% Prova pilota del modello con guasto (Fase 2), PRIMA di generare il dataset.
% Da lanciare in un processo MATLAB separato (dura ~5 minuti):
%   start matlab -batch "cd('<root>'); setup_progetto; prova_pilota_guasto"
%
% Prove: (s, rpm) = (0,33, 1800) confronto con CWRU 130.mat (OR007@6, 1796 rpm)
%                   (0,20, 3000) caso piu' difficile: impulso piu' corto (36 us)
%                   (1,00, 1800) difetto piu' grande
%                   (0,    1800) sano con il modello del guasto (verifica 1x)
% Verifiche:  1) impulso trasmesso = area della tabella di forza
%             2) intervallo medio tra i colpi = 1/BPFO
%             3) picco a BPFO (e 2xBPFO) nello spettro d'inviluppo del segnale CON rumore
%             4) rms e kurtosis confrontati con CWRU (130.mat) e con il rumore
%             5) sano: ampiezza a 1x = teoria (come la baseline della Fase 1)
% Output: dati/pilota/*.mat (formato standard), dati/pilota/pilota_riepilogo.mat,
%         dati/pilota/pilota_log.txt, report/figure/pilota_guasto_*.png

root = fileparts(fileparts(mfilename('fullpath')));
dirp = fullfile(root,'dati','pilota');  if ~exist(dirp,'dir'), mkdir(dirp); end
flog = fullfile(dirp,'pilota_log.txt');
fid = fopen(flog,'w'); fprintf(fid,'Prova pilota modello_guasto - %s\n\n', string(datetime('now'))); fclose(fid);

params_guasto;
casi = [0.33 1800; 0.20 3000; 1.00 1800; 0 1800];
R = struct([]);
for k = 1:size(casi,1)
    s = casi(k,1);  rp = casi(k,2);
    [f_mat, ris] = simula_prova_guasto(s, rp, 1, 1, dirp, true);
    fr_k = rp/60;  BPFO_k = k_BPFO*fr_k;

    % 2) intervallo medio tra i colpi
    if ris.n_colpi > 1, T_medio = mean(diff(ris.imp.t_k)); else, T_medio = NaN; end

    % 3) spettro d'inviluppo del segnale con rumore (banda 1,5-5 kHz, dove stanno le risonanze).
    %    Nota: la pilota e' del 27/09, prima della Fase 3. La banda delle FEATURE e' un'altra,
    %    1-5,5 kHz (D41, modello/params_feature.m); qui resta 1,5-5 kHz perche' con questa
    %    sono stati ottenuti i numeri e la figura della pilota riportati nel report.
    [Ev, fe] = spettro_inviluppo(ris.acc_y_mis, Fs, [1500 5000]);
    [p1, q1] = picco_rel(Ev, fe, BPFO_k);  [p2, q2] = picco_rel(Ev, fe, 2*BPFO_k);

    % 5) sano: 1x
    a1X_sim = NaN; a1X_teo = NaN;
    if s == 0
        t = ris.t;  n_g = floor((t(end)-t(1))*fr_k);  i1 = t < n_g/fr_k;
        a1X_sim = 2*abs(mean(ris.acc_y(i1).*exp(-1i*2*pi*fr_k*t(i1))));
        om = rp*2*pi/60;  a1X_teo = om^2*((U_res*om^2)/2)/k_p;
    end

    appendlog(flog, 's = %.2f, %d rpm  (%s)\n', s, rp, f_mat);
    appendlog(flog, '  tempo di calcolo      : %.1f s\n', ris.t_calc);
    appendlog(flog, '  colpi: %d, durata %.1f us, F_nom %.1f N\n', ris.n_colpi, ris.dt_imp*1e6, ris.F_nom);
    appendlog(flog, '  errore impulso        : %+.4f %%\n', ris.err_impulso_pct);
    appendlog(flog, '  intervallo medio      : %.5f s  (1/BPFO = %.5f s, errore %+.2f %%)\n', T_medio, 1/BPFO_k, 100*(T_medio*BPFO_k-1));
    appendlog(flog, '  rms pulito / con rumore: %.4f / %.4f m/s^2  (sigma rumore %.3f)  SNR %.1f dB\n', ris.rms_pulito, ris.rms_mis, sigma_rumore, ris.SNR_dB);
    appendlog(flog, '  kurtosis pulito / con rumore: %.2f / %.2f\n', ris.kurt_pulito, ris.kurt_mis);
    appendlog(flog, '  inviluppo (con rumore): picco a BPFO %.1f Hz = %.1f x fondo; a 2xBPFO = %.1f x fondo\n', q1, p1, p2);
    if s == 0, appendlog(flog, '  1x: simulato %.4e, teorico %.4e m/s^2 (errore %+.2f %%)\n', a1X_sim, a1X_teo, 100*(a1X_sim/a1X_teo-1)); end
    appendlog(flog, '\n');

    R(k).s = s; R(k).rpm = rp; R(k).t_calc = ris.t_calc; R(k).err_imp = ris.err_impulso_pct;
    R(k).T_medio = T_medio; R(k).rms_pulito = ris.rms_pulito; R(k).rms_mis = ris.rms_mis;
    R(k).kurt_pulito = ris.kurt_pulito; R(k).kurt_mis = ris.kurt_mis; R(k).SNR_dB = ris.SNR_dB;
    R(k).inv_BPFO = p1; R(k).inv_2BPFO = p2; R(k).a1X_sim = a1X_sim; R(k).a1X_teo = a1X_teo;
    R(k).dt_imp = ris.dt_imp; R(k).F_nom = ris.F_nom;
    if k == 1, ris033 = ris; end
end

%% Confronto con CWRU 130.mat (OR007@6 = s 0,33, 1796 rpm, 12 kHz, dati in g)
C = load(fullfile(root,'dati','cwru','130.mat'));
xc = (C.X130_DE_time - mean(C.X130_DE_time))*9.81;  Fc = 12000;  rpc = double(C.X130RPM);
[Evc, fec] = spettro_inviluppo(xc, Fc, [1500 5000]);
[pc1, qc1] = picco_rel(Evc, fec, k_BPFO*rpc/60);
appendlog(flog, 'CWRU 130.mat (OR007@6, %d rpm): rms %.3f m/s^2, kurtosis %.2f, inviluppo a BPFO (%.1f Hz) = %.1f x fondo\n', ...
     rpc, rms(xc), kurtosis(xc), qc1, pc1);
appendlog(flog, 'Modello s = 0,33, 1800 rpm   : rms %.3f m/s^2 (con rumore), kurtosis %.2f\n', R(1).rms_mis, R(1).kurt_mis);
save(fullfile(dirp,'pilota_riepilogo.mat'),'R','casi');

%% Figura: s = 0,33 a 1800 rpm contro CWRU 130
fig = figure('Color','w','Position',[80 80 1100 800],'Visible','off');
subplot(3,1,1);
i = ris033.t < 0.05;
plot(ris033.t(i)*1e3, ris033.acc_y_mis(i), 'Color',[0.6 0.6 0.6]); hold on;
plot(ris033.t(i)*1e3, ris033.acc_y(i), 'b'); grid on;
xlabel('Tempo [ms]'); ylabel('a_y [m/s^2]');
legend('con rumore (acc\_y\_mis)','senza rumore (acc\_y)');
title('Modello: difetto 0,18 mm (s = 0,33), 1800 rpm - supporto A');
subplot(3,1,2);
[Ev, fe] = spettro_inviluppo(ris033.acc_y_mis, Fs, [1500 5000]);
plot(fe, Ev, 'b'); xlim([0 600]); grid on; hold on;
for m = 1:5, xline(m*k_BPFO*casi(1,2)/60, 'r--'); end      % casi(1,2) = 1800 rpm -> fr = 30 Hz
xlabel('Frequenza [Hz]'); ylabel('|inviluppo|');
title('Modello (con rumore): spettro d''inviluppo, linee rosse = multipli di BPFO');
subplot(3,1,3);
plot(fec, Evc, 'k'); xlim([0 600]); grid on; hold on;
for m = 1:5, xline(m*k_BPFO*rpc/60, 'r--'); end
xlabel('Frequenza [Hz]'); ylabel('|inviluppo|');
title(sprintf('CWRU 130.mat (difetto 0,18 mm a ore 6, %d rpm): spettro d''inviluppo', rpc));
exportgraphics(fig, fullfile(root,'report','figure','pilota_guasto_sev033_1800rpm.png'), 'Resolution', 150);
appendlog(flog, '\nFigura: report/figure/pilota_guasto_sev033_1800rpm.png\nFINE\n');

%% --- funzioni locali -------------------------------------------------------
function appendlog(f, varargin)
    fid = fopen(f,'a'); fprintf(fid, varargin{:}); fclose(fid);
end

function [E, f] = spettro_inviluppo(x, Fs, banda)
% spettro d'ampiezza dell'inviluppo (Hilbert) del segnale filtrato nella banda
    [b, a] = butter(4, banda/(Fs/2), 'bandpass');
    e = abs(hilbert(filtfilt(b, a, x(:) - mean(x))));
    e = e - mean(e);  N = numel(e);
    E = abs(fft(e))/N;  E = 2*E(1:floor(N/2)+1);  f = (0:floor(N/2))'*Fs/N;
end

function [rapporto, f_picco] = picco_rel(E, f, f0)
% picco dello spettro entro +-3 % di f0, diviso per la mediana del fondo 10-600 Hz
    j = abs(f - f0) <= 0.03*f0;
    [pk, ip] = max(E(j));  ff = f(j);  f_picco = ff(ip);
    fondo = median(E(f > 10 & f < 600));
    rapporto = pk/fondo;
end
