function b = fondo_reale(n, seed)
%FONDO_REALE  Fondo di misura registrato su cuscinetti 6205 sani (D63), al posto del rumore bianco.
%
%   b = fondo_reale(n, seed)
%
% INGRESSO
%   n     numero di campioni (a 20 kHz, la Fs del dataset)
%   seed  seme: sceglie la registrazione e il tratto (si usa info.seed_rumore della prova)
%
% USCITA
%   b     vettore colonna n x 1, tratto di una registrazione con rms 1 (per registrazione).
%         Si moltiplica per sigma_rumore (D36) prima di sommarlo ad acc_y.
%
% FONTE
%   HUST bearing dataset (Mendeley Data, doi 10.17632/cbv7jyx4p9, licenza CC BY 4.0;
%   Thuan & Hong, BMC Research Notes 16:138, 2023): cuscinetti 6205 sani N500, N502, N504
%   (carico del freno 0 / 200 / 400 W), accelerometro sul supporto in verticale, 51,2 kHz, 10 s.
%   File in dati/fondo_reale_hust/. L'unita' dei file non e' dichiarata: non serve, perche'
%   ogni registrazione si normalizza a rms 1 e il livello resta quello di D36.

    persistent F
    if isempty(F)
        root = fileparts(fileparts(mfilename('fullpath')));
        nomi = {'N500', 'N502', 'N504'};
        F = cell(1, numel(nomi));
        for k = 1:numel(nomi)
            D = load(fullfile(root, 'dati', 'fondo_reale_hust', [nomi{k} '.mat']), 'data');
            x = D.data(:) - mean(D.data);
            x = resample(x, 25, 64);              % 51,2 kHz -> 20 kHz (filtro anti-aliasing di resample)
            x = x(2001:end-2000);                 % 0,1 s tolti a ogni estremo (transitorio del filtro)
            F{k} = x / rms(x);
        end
    end

    rs = RandStream('mt19937ar', 'Seed', seed);
    x  = F{randi(rs, numel(F))};
    assert(numel(x) >= n, 'Registrazione piu'' corta della prova (%d < %d campioni).', numel(x), n);
    i0 = randi(rs, numel(x) - n + 1);
    b  = x(i0:i0+n-1);
end
