function costruisci_feature_cwru_cieco_v3()
%COSTRUISCI_FEATURE_CWRU_CIECO_V3  Feature v3 dei record CWRU a 1-3 hp: TEST CIECO (D73).
%
% DA LANCIARE UNA SOLA VOLTA, ALLA FINE, quando il sistema e' congelato (modello finale salvato da
% ML/v3/esegui_v3.py in ML/v3/risultati/principale_test/modello_finale.joblib). Subito dopo:
%     py ML/v3/test_cieco_cwru.py
% Finche' non si lancia, i record a 1-3 hp di dati/cwru_esteso/ restano mai guardati.
%
% Record (dati/cwru_esteso/LEGGIMI.md): anello esterno, difetto a ore 6
%   12 kHz: 131-133 (0,007"), 198-200 (0,014"), 235-237 (0,021")       a 1 / 2 / 3 hp
%   48 kHz: 136-138 (0,007"), 202-204 (0,014"), 239-241 (0,021")       a 1 / 2 / 3 hp
%   sani di riferimento alla stessa coppia: 98 / 99 / 100 (dati/cwru/, gia' usati in
%   costruisci_feature_reali_v3: per i sani il test NON e' cieco).
% Stessa catena del resto (D79): finestre da 2 s, acquisizione a 12 kHz, estrai_feature_v3.
% Uscita: dati/cwru_esteso/feature_v3_cwru_cieco.csv (una riga per finestra).
    root = fileparts(fileparts(mfilename('fullpath')));
    f_out = fullfile(root, 'dati', 'cwru_esteso', 'feature_v3_cwru_cieco.csv');
    assert(~exist(f_out, 'file'), ['Il test cieco e'' gia'' stato estratto (%s): ', ...
        'non si rifa'' (D73). Se serve davvero, spostare il file in _archivio/ e dichiararlo.'], f_out);
    Fs_feat = 12000;  Tw = 2;
    L_in = 25.4*[0.007 0.014 0.021];                       % [mm] da pollici (D97: corretto 0.0254 -> 25.4)
    rpm_hp = [1772 1750 1730];                              % CWRU, sito: 1, 2, 3 hp (se manca il campo RPM)
    rec = {};
    for hp = 1:3
        rec(end+1,:) = {sprintf('%d', 97+hp), 0, 48000, rpm_hp(hp), 'cwru', hp}; %#ok<AGROW>
        for d = 1:3
            n12 = [130 197 234];  n48 = [135 201 238];
            rec(end+1,:) = {sprintf('%d', n12(d)+hp), L_in(d), 12000, rpm_hp(hp), 'cwru_esteso', hp}; %#ok<AGROW>
            rec(end+1,:) = {sprintf('%d', n48(d)+hp), L_in(d), 48000, rpm_hp(hp), 'cwru_esteso', hp}; %#ok<AGROW>
        end
    end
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
            E = struct('record', string(id), 'hp', rec{r,6}, 'finestra', k, 'L_mm', rec{r,2}, 'Fs_orig', rec{r,3});
            righe{end+1,1} = [struct2table(E), struct2table(Fe)]; %#ok<AGROW>
        end
    end
    writetable(vertcat(righe{:}), f_out);
    fprintf('Test cieco: %d record, feature in %s\n', size(rec,1), f_out);
end
