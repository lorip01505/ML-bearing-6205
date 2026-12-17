function T = costruisci_tabella_v3(gruppo, modo)
%COSTRUISCI_TABELLA_V3  Feature v3 di tutte le prove simulate di un gruppo (D79, D86, D98).
%
%   T = costruisci_tabella_v3('principale')               % tutte le prove, fondo misto (rilevatore)
%   T = costruisci_tabella_v3('principale', 'lunghezza')  % solo cfg=1, precarico valido, 0-8,2 mm (D99),
%                                                         % fondo bianco (regressore lunghezza, D98)
%
% Per ogni prova di dati/dataset_v3/<gruppo>/: acc_y (pulito, 100 kHz) -> acquisizione a 12 kHz ->
% attenuazione g (D90, D94) -> fondo (D92 misto per 'misto', solo bianco per 'lunghezza') ->
% estrai_feature_v3 (correzioni D97).
%
% Uscita:
%   modo = 'misto' (default): dati/dataset_v3/feature_<gruppo>.csv
%   modo = 'lunghezza' (D98): dati/dataset_v3/feature_<gruppo>_lunghezza.csv
    if nargin < 2 || isempty(modo), modo = 'misto'; end
    assert(ismember(modo, {'misto', 'lunghezza'}), 'modo deve essere ''misto'' o ''lunghezza''');
    root = fileparts(fileparts(mfilename('fullpath')));
    d = fullfile(root, 'dati', 'dataset_v3', gruppo);
    L = dir(fullfile(d, '*.mat'));
    assert(~isempty(L), 'Nessuna prova in %s', d);
    Fs_feat = 12000;
    solo_lung = strcmp(modo, 'lunghezza');
    righe = cell(numel(L), 1);
    keep  = false(numel(L), 1);
    for i = 1:numel(L)
        [righe{i}, keep(i)] = estrai_una_prova(fullfile(L(i).folder, L(i).name), Fs_feat, solo_lung);
        if mod(i, 500) == 0, fprintf('  %d / %d\n', i, numel(L)); end
    end
    T = vertcat(righe{keep});
    suff = '';
    if solo_lung, suff = '_lunghezza'; end
    out_name = sprintf('feature_%s%s.csv', gruppo, suff);
    writetable(T, fullfile(root, 'dati', 'dataset_v3', out_name));
    fprintf('%s: %d prove\n', out_name, height(T));
end

function [riga, ok] = estrai_una_prova(fp, Fs_feat, solo_lung)
    riga = []; ok = false;
    if solo_lung
        % Legge prima solo info per saltare subito le prove fuori dal dominio D98
        S = load(fp, 'info');
        I = S.info;
        if I.cfg ~= 1 || I.L_mm <= 0 || I.L_mm > 8.2, return; end   % D99: tutto (0 ; 8,2] mm (D98 era [1 ; 8,2])
        c_ass = 5 / I.P.k_sup;
        f_ratio = (1 + I.P.k_carico*c_ass) / (1 + I.P.k_carico*(c_ass + 1/I.P.k_p));
        if f_ratio < 0.85, return; end
        S = load(fp, 'acc_y', 'Fs');
    else
        S = load(fp, 'acc_y', 'Fs', 'info');
        I = S.info;
        if I.cfg == 1
            c_ass = 5 / I.P.k_sup;
            f_ratio = (1 + I.P.k_carico*c_ass) / (1 + I.P.k_carico*(c_ass + 1/I.P.k_p));
        else
            f_ratio = 1;
        end
    end
    rs = RandStream('mt19937ar', 'Seed', mod(I.seed_fondo + 2^31, 2^32));   % flusso diverso dal fondo
    g = 10^(-rand(rs));                                                     % log-uniforme 0,1-1 (D90)
    if solo_lung
        tipo = 'bianco';                                                    % D98: no rumore HUST bassa freq
    else
        if rand(rs) < 0.5, tipo = 'bianco'; else, tipo = 'hust'; end        % fondo misto 50/50 (D92)
    end
    % D94: g solo sopra 14,6*BPFO (sotto c'e' il calo di spostamento, gia' realistico nel modello)
    x  = acquisizione(double(S.acc_y), S.Fs, Fs_feat);                      % 12 kHz, senza fondo
    fc = 14.6*I.P.k_BPFO*I.rpm/60;
    N  = numel(x);  f = (0:N-1)'*Fs_feat/N;  f = min(f, Fs_feat - f);       % |frequenza| di ogni riga della FFT
    x  = real(ifft(fft(x).*((f <= fc) + g*(f > fc))));
    x  = acquisizione(x, Fs_feat, Fs_feat, struct('sigma', I.sigma_fondo, 'seed', I.seed_fondo, 'tipo', tipo));
    Fe = estrai_feature_v3(x, Fs_feat, I.rpm);
    E = struct('id', string(I.id), 'fascia', string(I.fascia), 'L_mm', I.L_mm, 'classe', string(I.classe), ...
        'F_load', I.F_load, 'F_ratio', f_ratio, 'cfg', I.cfg, 'D_mm', I.D_mm, 'f_h', I.P.f_h, ...
        'sigma_fondo', I.sigma_fondo, 'guadagno', g, 'fondo', string(tipo));
    riga = [struct2table(E), struct2table(Fe)];
    ok = true;
end
