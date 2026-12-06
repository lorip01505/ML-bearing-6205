function T = analisi_unsw(test)
%ANALISI_UNSW  Panoramica delle registrazioni UNSW a 6 Hz di un test (D73, D77, D80).
%
%   T = analisi_unsw(1)     % Test 1 (anello esterno, 10,5 kN, difetto iniziale 1 mm)
%
% Per ogni file vib_<giri>_06.mat di dati/unsw/estratti/Test N/6Hz/: giri, velocita' misurata dal
% tacho, carico medio dalla cella di carico, rms e kurtosis delle accelerazioni orizzontale e
% verticale. Unita' (Read me del dataset): accelerometri 10 mV/(m/s^2) -> x100 per m/s^2; cella
% di carico 2,8 kN/V. Il canale per il confronto con acc_y del modello e' accH (direzione del
% carico, D73).
% Uscite: tabella T e dati/unsw/riepilogo_test<N>.csv; figura report/figure/unsw_test<N>_panoramica.png
% (rms nel tempo e spettro della prima registrazione, per le risonanze del banco: D80).

    root = fileparts(fileparts(mfilename('fullpath')));
    d = fullfile(root, 'dati', 'unsw', 'estratti', sprintf('Test %d', test), '6Hz');
    L = dir(fullfile(d, 'vib_*_06.mat'));
    assert(~isempty(L), 'Nessun file in %s', d);
    n = numel(L);
    giri = zeros(n,1); fr = giri; carico = giri; rmsH = giri; rmsV = giri; kH = giri; kV = giri;
    for i = 1:n
        S = load(fullfile(L(i).folder, L(i).name));
        giri(i) = sscanf(L(i).name, 'vib_%d_');
        fr(i) = velocita_tacho(S.tacho, S.Fs);
        carico(i) = -mean(S.loadCell)*2.8;                  % [kN] (segno: compressione negativa nel file)
        aH = 100*(S.accH - mean(S.accH));  aV = 100*(S.accV - mean(S.accV));
        rmsH(i) = rms(aH);  rmsV(i) = rms(aV);  kH(i) = kurtosis(aH);  kV(i) = kurtosis(aV);
        if i == 1, S1 = S; end
    end
    T = table(giri, fr, carico, rmsH, rmsV, kH, kV);
    T = sortrows(T, 'giri');
    writetable(T, fullfile(root, 'dati', 'unsw', sprintf('riepilogo_test%d.csv', test)));

    % figura: andamento e spettro della prima registrazione (difetto ancora piccolo)
    f = figure('Visible','off','Color','w','Position',[100 100 1000 700]);
    subplot(2,1,1);
    plot(T.giri/1e3, T.rmsH, 'o-', T.giri/1e3, T.rmsV, 's-'); grid on;
    xlabel('giri [migliaia]'); ylabel('rms [m/s^2]'); legend('orizzontale (carico)','verticale','Location','northwest');
    title(sprintf('UNSW Test %d, registrazioni a 6 Hz', test));
    subplot(2,1,2);
    a = 100*(S1.accH - mean(S1.accH));
    [p, fq] = pwelch(a, hann(8192), 4096, 8192, S1.Fs);
    semilogy(fq/1e3, p); grid on; xlim([0 25]);
    xlabel('frequenza [kHz]'); ylabel('PSD [(m/s^2)^2/Hz]');
    title(sprintf('Spettro di accH, prima registrazione (%d giri)', T.giri(1)));
    exportgraphics(f, fullfile(root, 'report', 'figure', sprintf('unsw_test%d_panoramica.png', test)), 'Resolution', 110);
    close(f);
end

function fr = velocita_tacho(tacho, Fs)
% frequenza di rotazione [Hz] dal segnale del tacho (1 impulso/giro): fronti di salita
    x  = tacho - mean(tacho);
    s  = x > 0.5*max(x);
    k  = find(diff(s) == 1);
    fr = Fs/mean(diff(k));
end
