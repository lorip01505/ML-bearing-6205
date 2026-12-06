function costruisci_feature_reali_v3()
%COSTRUISCI_FEATURE_REALI_V3  Feature v3 dei dati reali, con la STESSA catena del simulato (D73, D79).
%
% Finestre da 2 s, acquisizione a 12 kHz (acquisizione.m, senza fondo aggiunto: il fondo vero c'e' gia').
%   CWRU (rilevamento e difetti piccoli, D73): sani 97-100 (48 kHz), 130/197/234 (12 kHz),
%        135/201/238 (48 kHz); L = 0,1778 / 0,3556 / 0,5334 mm (0,007/0,014/0,021"). I record a 1-3 hp
%        di dati/cwru_esteso (test cieco, A09 -> D73) NON vengono letti.
%   UNSW Test 1-3, registrazioni a 6 Hz (canale orizzontale, direzione del carico, D73), velocita'
%        dal tacho; la lunghezza vera si aggiunge dopo (D77), qui solo i giri.
% Uscite: dati/cwru/feature_v3_cwru.csv, dati/unsw/feature_v3_unsw.csv (una riga per finestra).
    root = fileparts(fileparts(mfilename('fullpath')));
    Fs_feat = 12000;  Tw = 2;

    %% CWRU
    rec = {'97',0,48000,1797,'cwru'; '98',0,48000,1772,'cwru'; '99',0,48000,1750,'cwru'; '100',0,48000,1730,'cwru'; ...
           '130',0.1778,12000,NaN,'cwru'; '197',0.3556,12000,NaN,'cwru'; '234',0.5334,12000,NaN,'cwru'; ...
           '135',0.1778,48000,NaN,'cwru_esteso'; '201',0.3556,48000,NaN,'cwru_esteso'; '238',0.5334,48000,NaN,'cwru_esteso'};
    righe = {};
    for r = 1:size(rec,1)
        id = rec{r,1};  pre = sprintf('X%03d', str2double(id));
        D = load(fullfile(root, 'dati', rec{r,5}, [id '.mat']));
        x = 9.81*double(D.([pre '_DE_time']));
        if isfield(D, [pre 'RPM']), rpm = double(D.([pre 'RPM'])); else, rpm = rec{r,4}; end
        y = acquisizione(x, rec{r,3}, Fs_feat);
        nw = floor(numel(y)/(Tw*Fs_feat));
        for k = 1:nw
            seg = y((k-1)*Tw*Fs_feat + (1:Tw*Fs_feat));
            Fe = estrai_feature_v3(seg, Fs_feat, rpm);
            E = struct('record', string(id), 'finestra', k, 'L_mm', rec{r,2}, 'Fs_orig', rec{r,3});
            righe{end+1,1} = [struct2table(E), struct2table(Fe)]; %#ok<AGROW>
        end
    end
    writetable(vertcat(righe{:}), fullfile(root, 'dati', 'cwru', 'feature_v3_cwru.csv'));

    %% UNSW
    righe = {};
    for test = 1:3
        d = fullfile(root, 'dati', 'unsw', 'estratti', sprintf('Test %d', test), '6Hz');
        L = dir(fullfile(d, 'vib_*_06.mat'));
        if isempty(L), warning('UNSW Test %d non estratto: saltato', test); continue, end
        for i = 1:numel(L)
            S = load(fullfile(L(i).folder, L(i).name), 'accH', 'tacho', 'Fs', 'loadCell');
            giri = sscanf(L(i).name, 'vib_%d_');
            xt = S.tacho - mean(S.tacho);  kk = find(diff(xt > 0.5*max(xt)) == 1);  fr = S.Fs/mean(diff(kk));
            y = acquisizione(100*S.accH, S.Fs, Fs_feat);
            nw = floor(numel(y)/(Tw*Fs_feat));
            for k = 1:nw
                seg = y((k-1)*Tw*Fs_feat + (1:Tw*Fs_feat));
                Fe = estrai_feature_v3(seg, Fs_feat, 60*fr);
                E = struct('test', test, 'giri', giri, 'finestra', k, 'carico_kN', -2.8*mean(S.loadCell));
                righe{end+1,1} = [struct2table(E), struct2table(Fe)]; %#ok<AGROW>
            end
        end
    end
    writetable(vertcat(righe{:}), fullfile(root, 'dati', 'unsw', 'feature_v3_unsw.csv'));
    fprintf('Feature reali v3 scritte.\n');
end
