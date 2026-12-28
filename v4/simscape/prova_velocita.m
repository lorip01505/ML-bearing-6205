function prova_velocita()
%PROVA_VELOCITA  Il modello rapido regge anche a 12, 15 e 20 giri al secondo?
%
%   Il modello rapido trascura inerzia e risonanze. Piu' si va veloci, meno e' lecito.
%   Due difetti, tre velocita', stessa macchina del cuscinetto 1. Sono SOLO simulazioni: le registrazioni
%   vere a queste velocita' restano sigillate (v4/CRITERI.md).
%
%   Uscita: _cache/v4/simscape_velocita/caso_N.mat. Il confronto lo fa v4/simscape/confronta.py.

    root = fileparts(fileparts(fileparts(mfilename('fullpath'))));
    uscita = fullfile(root, '_cache', 'v4', 'simscape_velocita');
    if ~isfolder(uscita), mkdir(uscita); end
    Simulink.fileGenControl('set', 'CacheFolder', uscita, 'CodeGenFolder', uscita, 'createDir', true);

    %       L [mm]  W [mm]  giri/s
    casi = [3.5  4.87  12;  3.5  4.87  15;  3.5  4.87  20; ...
            6.0  4.87  12;  6.0  4.87  15;  6.0  4.87  20];
    test = 0;  giri = 0;  F = 10500;                 % 0 = nessuna registrazione vera da confrontare
    for k = 1:size(casi, 1)
        file = fullfile(uscita, sprintf('caso_%d.mat', k));
        if isfile(file), continue; end
        giri_s = casi(k,3);
        P = parametri_v3('cfg', 1, 'F_load', F, 'rpm', 60*giri_s, 'k_carico', 3.7e7, 'k_sup', 5e8, 'k_p', 5e8);
        d = struct('L', casi(k,1), 'W', casi(k,2), 'D', 0.075, 'e', 0.5);
        R = simula_v4(P, d, 200 + k, struct('jitter_std', 0, 'var_std', 0));
        acc_y = R.acc_y;  fs = R.fs;
        save(file, 'acc_y', 'fs', 'test', 'giri', 'giri_s', 'F', 'd');
        fprintf('velocita'' %d: L %.1f mm a %g giri/s, %.0f s\n', k, d.L, giri_s, R.t_calc);
    end
end
