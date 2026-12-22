function y = acquisizione(x, Fs_in, Fs_out, fondo)
%ACQUISIZIONE  Catena di acquisizione UNICA per simulato e reale (D74, D79).
%
%   y = acquisizione(x, Fs_in, Fs_out)               % solo ricampionamento (dati reali)
%   y = acquisizione(x, Fs_in, Fs_out, fondo)        % + fondo di misura (simulato, D72)
%
% INGRESSI
%   x       segnale [m/s^2] (vettore)
%   Fs_in   frequenza di campionamento di x [Hz] (100 kHz per il simulato; 12/48/51,2 kHz reali)
%   Fs_out  frequenza dopo l'acquisizione (12 kHz per tutte le feature v3, D79)
%   fondo   struttura facoltativa: .sigma [m/s^2] livello, .seed seme (registrazione e tratto),
%           .tipo 'hust' (default, D72) oppure 'bianco' (rumore bianco gaussiano, D92)
%
% PASSI: media tolta; ricampionamento con resample (filtro FIR anti-aliasing, lo stesso per tutti i
% dati); poi, solo se richiesto, fondo scalato a sigma: registrato su cuscinetti sani HUST
% (fondo_reale_v3) oppure bianco gaussiano a rms 1 dallo stesso seme (D92). Simulato e reale passano
% quindi dallo STESSO filtro prima di arrivare alle feature.
    x = double(x(:));  x = x - mean(x);
    if abs(Fs_in - Fs_out) > 1e-6
        [p, q] = rat(Fs_out/Fs_in, 1e-9);
        y = resample(x, p, q);
    else
        y = x;
    end
    if nargin >= 4 && ~isempty(fondo)
        if isfield(fondo, 'tipo') && strcmp(fondo.tipo, 'bianco')
            b = randn(RandStream('mt19937ar', 'Seed', fondo.seed), numel(y), 1);
            y = y + fondo.sigma*b/rms(b);
        else
            y = y + fondo.sigma*fondo_reale_v3(numel(y), fondo.seed, Fs_out);
        end
    end
end
