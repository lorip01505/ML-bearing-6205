%% verifica_forza_diretta_sensore.m
% Quanto del segnale acc_y e' la forza del colpo "passata diretta" al supporto A?
% (03/12/2026, analisi in report/storico/analisi_progetto_e_piano_03-12-2026.md, punto N1)
%
% Nel modello la forza del colpo (-F) e' applicata al corpo rigido del supporto A,
% che e' lo stesso corpo su cui si misura l'accelerazione. Quindi una parte del
% segnale e' semplicemente -F(t)/m_h (seconda legge di Newton), senza passare per
% la struttura. Lo script ricostruisce questo termine dai colpi salvati in info
% (istanti, ampiezze, durata) e lo confronta con acc_y (pulito, senza rumore).
% Non simula e non scrive file: legge 4 prove del dataset principale.

root  = radice_progetto(mfilename('fullpath'));
files = {'lieve_sev033_1800rpm_run01.mat', 'grave_sev100_1800rpm_run01.mat', ...
         'lieve_sev010_3000rpm_run01.mat', 'grave_sev100_1500rpm_run01.mat'};
for i = 1:numel(files)
    S = load(fullfile(root, 'dati', 'dataset', files{i}));
    I = S.info;  t = S.t(:);  y = S.acc_y(:) - mean(S.acc_y);
    % forza del colpo agli istanti di campionamento (stessa semi-sinusoide del modello, D28)
    F = zeros(size(t));
    for k = 1:numel(I.t_colpi)
        tau = t - I.t_colpi(k);
        in  = tau >= 0 & tau <= I.dt_impulso;
        F(in) = F(in) + I.A_colpi(k)*sin(pi*tau(in)/I.dt_impulso);
    end
    d = -F/I.m_h;                     % accelerazione del supporto dovuta alla sola forza diretta
    pk_y = zeros(numel(I.t_colpi), 1);  pk_d = pk_y;
    for k = 1:numel(I.t_colpi)
        w = t >= I.t_colpi(k) & t <= I.t_colpi(k) + I.dt_impulso + 1e-3;
        pk_y(k) = max(abs(y(w)));  pk_d(k) = max(abs(d(w)));
    end
    fprintf(['%s: durata colpo %.0f us = %.1f campioni | rms acc_y %.2f, rms termine diretto %.2f | ' ...
             'kurtosis acc_y %.1f, senza termine diretto %.1f | picco medio acc_y %.1f, termine diretto %.1f (%.0f %%)\n'], ...
        files{i}, 1e6*I.dt_impulso, I.dt_impulso*S.Fs, rms(y), rms(d), kurtosis(y), kurtosis(y - d), ...
        mean(pk_y), mean(pk_d), 100*mean(pk_d)/mean(pk_y));
end
