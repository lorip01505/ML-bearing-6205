%% rigidezza_carico_unsw.m
% Rigidezza del sistema di carico idraulico del banco UNSW, misurata sui dati (D85):
% a ogni passaggio della sfera nello sfaldamento il supporto flottante si sposta (doppia
% integrazione di accH) e la forza nella biella di carico cala (cella di carico, 2,8 kN/V):
%     k_carico = calo di forza / calo di spostamento     (mediana sui passaggi)
% Stessa banda per i due segnali ([0,73; 14,6]*BPFO, lunghezza_da_spostamento.m).
% Uscita: dati/unsw/rigidezza_carico.txt
root = fileparts(fileparts(mfilename('fullpath')));
fid = fopen(fullfile(root,'dati','unsw','rigidezza_carico.txt'),'w');
for test = [1 3]
    L = dir(fullfile(root,'dati','unsw','estratti',sprintf('Test %d',test),'6Hz','vib_*_06.mat'));
    g = arrayfun(@(x) sscanf(x.name,'vib_%d_'), L);  [g, o] = sort(g);  L = L(o);
    sel = round(linspace(round(0.6*numel(L)), numel(L), 8));      % seconda parte della vita (sfaldamento grande)
    for j = sel
        S = load(fullfile(L(j).folder, L(j).name));
        x = S.tacho - mean(S.tacho); k = find(diff(x > 0.5*max(x)) == 1); fr = S.Fs/mean(diff(k));
        [~, Ia] = lunghezza_da_spostamento(100*S.accH, S.Fs, fr);
        [~, Ic] = lunghezza_da_spostamento(S.loadCell*2.8e3, S.Fs, fr, [], 'carico');
        kc = median(Ic.prom)/median(Ia.prom);
        fprintf(fid, 'Test %d, %7d giri: calo di spostamento %.2f um, calo di forza %.0f N -> k = %.2e N/m\n', ...
            test, g(j), 1e6*median(Ia.prom), median(Ic.prom), kc);
    end
end
fclose(fid); type(fullfile(root,'dati','unsw','rigidezza_carico.txt'))
