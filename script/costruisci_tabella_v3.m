function T = costruisci_tabella_v3(gruppo)
%COSTRUISCI_TABELLA_V3  Feature v3 di tutte le prove simulate di un gruppo (D79, D86).
%
%   T = costruisci_tabella_v3('principale')     % anche 'test', 'pilota'
%
% Per ogni prova di dati/dataset_v3/<gruppo>/: acc_y (pulito, 100 kHz) -> acquisizione a 12 kHz
% con il fondo HUST al livello e con il seme della prova (info.sigma_fondo, info.seed_fondo) ->
% estrai_feature_v3. Etichette: id, fascia, L_mm, classe, e (solo per l'analisi, MAI come
% ingresso della rete) carico, configurazione, profondita', frequenza del supporto.
%
% ATTENUAZIONE (D90): prima del fondo il segnale simulato si moltiplica per un guadagno g
% log-uniforme in [0,1 ; 1], sorteggiato dal seme del fondo (riproducibile). Motivo: il modello vibra
% ~7 volte piu' forte del banco UNSW nelle stesse condizioni (cancello 1, confronto_unsw_modello.m);
% non sapendo quanto sbagli su altri banchi, si copre da "giusto" (g = 1) a "10 volte troppo forte"
% (g = 0,1). Le feature sono adimensionali: g cambia solo il rapporto segnale/fondo. Si applica dopo
% la simulazione: cambiarlo NON richiede di risimulare.
%
% FONDO MISTO (D92, 06/12, dopo la prima esecuzione): meta' delle prove con il fondo HUST, meta' con
% rumore bianco gaussiano allo stesso livello; sorteggio dallo stesso flusso di g, dopo g (g invariato).
% Motivo: il fondo HUST e' impulsivo (sk_max 6-12), i sani reali CWRU no (0,5-0,8). Colonna 'fondo'.
% Tabelle della prima esecuzione (solo HUST): _archivio/v3_prima_correzione_20261206/.
%
% ATTENUAZIONE SOLO SOPRA LA BANDA DEL CALO (D94, 06/12): g si applica solo sopra 14,6*BPFO. Il calo
% di spostamento del modello e' gia' realistico (0,9-2 volte UNSW), mentre l'eccesso di vibrazione
% (rms 9-29 volte) sta nei colpi ad alta frequenza (note tecniche Fase 6 par. 8.7).
% Tabelle con D92 e g su tutto: _archivio/v3_correzione_D92_D93_20261206/.
%
% Uscita: dati/dataset_v3/feature_<gruppo>.csv (una riga per prova). Durata: ~0,3 s per prova.
    root = fileparts(fileparts(mfilename('fullpath')));
    d = fullfile(root, 'dati', 'dataset_v3', gruppo);
    L = dir(fullfile(d, '*.mat'));
    assert(~isempty(L), 'Nessuna prova in %s', d);
    Fs_feat = 12000;
    righe = cell(numel(L), 1);
    for i = 1:numel(L)
        S = load(fullfile(L(i).folder, L(i).name), 'acc_y', 'Fs', 'info');
        I = S.info;
        rs = RandStream('mt19937ar', 'Seed', mod(I.seed_fondo + 2^31, 2^32));   % flusso diverso dal fondo
        g = 10^(-rand(rs));                                                     % log-uniforme 0,1-1 (D90)
        if rand(rs) < 0.5, tipo = 'bianco'; else, tipo = 'hust'; end           % fondo misto 50/50 (D92), dopo g
        % D94: g solo sopra 14,6*BPFO (sotto c'e' il calo di spostamento, gia' realistico nel modello)
        x  = acquisizione(double(S.acc_y), S.Fs, Fs_feat);                      % 12 kHz, senza fondo
        fc = 14.6*I.P.k_BPFO*I.rpm/60;
        N  = numel(x);  f = (0:N-1)'*Fs_feat/N;  f = min(f, Fs_feat - f);       % |frequenza| di ogni riga della FFT
        x  = real(ifft(fft(x).*((f <= fc) + g*(f > fc))));
        x  = acquisizione(x, Fs_feat, Fs_feat, struct('sigma', I.sigma_fondo, 'seed', I.seed_fondo, 'tipo', tipo));
        Fe = estrai_feature_v3(x, Fs_feat, I.rpm);
        E = struct('id', string(I.id), 'fascia', string(I.fascia), 'L_mm', I.L_mm, 'classe', string(I.classe), ...
            'F_load', I.F_load, 'cfg', I.cfg, 'D_mm', I.D_mm, 'f_h', I.P.f_h, 'sigma_fondo', I.sigma_fondo, 'guadagno', g, 'fondo', string(tipo));
        righe{i} = [struct2table(E), struct2table(Fe)];
        if mod(i, 500) == 0, fprintf('  %d / %d\n', i, numel(L)); end
    end
    T = vertcat(righe{:});
    writetable(T, fullfile(root, 'dati', 'dataset_v3', sprintf('feature_%s.csv', gruppo)));
    fprintf('feature_%s.csv: %d prove\n', gruppo, height(T));
end
