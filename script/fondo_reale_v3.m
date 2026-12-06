function b = fondo_reale_v3(n, seed, Fs)
%FONDO_REALE_V3  Tratto di fondo di misura reale (cuscinetti 6205 sani HUST), a rms 1 (D63, D72).
%
%   b = fondo_reale_v3(n, seed, Fs)
%
% Come fondo_reale.m (D63), ma alla frequenza Fs richiesta (fondo_reale.m lavora solo a 20 kHz).
% Fonte: HUST bearing dataset, Mendeley Data 10.17632/cbv7jyx4p9, CC BY 4.0 (Thuan & Hong, BMC
% Research Notes 16:138, 2023): N500, N502, N504 (6205 sani, 0/200/400 W), 51,2 kHz, 10 s.
% Ogni registrazione: media tolta, ricampionata a Fs (resample), 0,1 s tolti a ogni estremo,
% normalizzata a rms 1. Il seme sceglie registrazione e punto di partenza.
    persistent cache
    if isempty(cache), cache = containers.Map('KeyType','double','ValueType','any'); end
    if ~isKey(cache, Fs)
        root = fileparts(fileparts(mfilename('fullpath')));
        nomi = {'N500','N502','N504'};  F = cell(1, numel(nomi));
        for k = 1:numel(nomi)
            D = load(fullfile(root,'dati','fondo_reale_hust',[nomi{k} '.mat']), 'data');
            x = D.data(:) - mean(D.data);
            [p, q] = rat(Fs/51200, 1e-9);
            x = resample(x, p, q);
            m = round(0.1*Fs);  x = x(m+1:end-m);
            F{k} = x/rms(x);
        end
        cache(Fs) = F;
    end
    F  = cache(Fs);
    rs = RandStream('mt19937ar','Seed',seed);
    x  = F{randi(rs, numel(F))};
    assert(numel(x) >= n, 'fondo_reale_v3: registrazione piu'' corta della prova (%d < %d)', numel(x), n);
    i0 = randi(rs, numel(x) - n + 1);
    b  = x(i0:i0+n-1);
end
