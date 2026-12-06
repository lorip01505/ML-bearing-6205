%% risonanze_banchi_reali.m
% Dove stanno le risonanze dei banchi reali (D80): spettri dei SANI CWRU (97-100, 48 kHz) e HUST
% (N500/N502/N504, 51,2 kHz) e della prima registrazione UNSW Test 1 e 3 (difetto ancora piccolo).
% Si usano solo le frequenze dei picchi (nessuna etichetta, nessun guasto): servono a scegliere gli
% intervalli di rigidezza e massa del modello in modo che le macchine simulate coprano quelle vere.
% Uscita: dati/risonanze_banchi_reali.txt, report/figure/risonanze_banchi_reali.png
root = fileparts(fileparts(mfilename('fullpath')));
rec = {};
for id = {'97','98','99','100'}
    D = load(fullfile(root,'dati','cwru',[id{1} '.mat']));  v = sprintf('X%03d_DE_time', str2double(id{1}));
    rec(end+1,:) = {['CWRU ' id{1}], 9.81*D.(v), 48000}; %#ok<SAGROW>
end
for id = {'N500','N502','N504'}
    D = load(fullfile(root,'dati','fondo_reale_hust',[id{1} '.mat']),'data');
    rec(end+1,:) = {['HUST ' id{1}], D.data(:), 51200}; %#ok<SAGROW>
end
for t = [1 3]
    L = dir(fullfile(root,'dati','unsw','estratti',sprintf('Test %d',t),'6Hz','vib_*_06.mat'));
    g = arrayfun(@(x) sscanf(x.name,'vib_%d_'), L); [~, j] = min(g);
    S = load(fullfile(L(j).folder, L(j).name));
    rec(end+1,:) = {sprintf('UNSW T%d (H)',t), 100*S.accH, S.Fs}; %#ok<SAGROW>
end
fid = fopen(fullfile(root,'dati','risonanze_banchi_reali.txt'),'w');
f = figure('Visible','off','Color','w','Position',[100 100 1000 600]); hold on;
for i = 1:size(rec,1)
    x = rec{i,2} - mean(rec{i,2});  Fs = rec{i,3};
    [p, fq] = pwelch(x, hann(4096), 2048, 4096, Fs);
    k = fq >= 500 & fq <= 0.45*Fs;  ps = smoothdata(p(k), 'movmean', 5);  fk = fq(k);
    [pk, lc] = findpeaks(ps, fk, 'SortStr','descend','NPeaks',4,'MinPeakDistance',300);
    % banda che contiene il 50 % dell'energia sopra 500 Hz (mediana spettrale)
    c = cumsum(ps)/sum(ps);  fmed = fk(find(c >= 0.5, 1));
    fprintf(fid, '%-12s picchi principali [Hz]: %s | frequenza mediana sopra 500 Hz: %.0f Hz\n', rec{i,1}, mat2str(round(lc')), fmed);
    plot(fq/1e3, 10*log10(p/max(p)), 'DisplayName', rec{i,1});
end
fclose(fid);
xlim([0 25]); grid on; xlabel('frequenza [kHz]'); ylabel('PSD normalizzata [dB]'); legend('Location','eastoutside');
title('Spettri dei banchi reali (sani CWRU e HUST, prima registrazione UNSW)');
exportgraphics(f, fullfile(root,'report','figure','risonanze_banchi_reali.png'),'Resolution',110); close(f);
type(fullfile(root,'dati','risonanze_banchi_reali.txt'))
