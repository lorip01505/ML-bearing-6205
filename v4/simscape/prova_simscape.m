function prova_simscape()
%PROVA_SIMSCAPE  Nove difetti veri rifatti in Simscape: stessa macchina, stessa lunghezza.
%
%   Lunghezza presa dal microscopio, larghezza dalla legge delle fonti (rapporto 1,5 e tetto a meta'),
%   profondita' e rigidezze a meta' dei loro intervalli. Nessuna irregolarita' e nessun rumore: qui si
%   controlla la fisica, non il ML. Il confronto lo fa v4/simscape/confronta.py.
%
%   Uscita: _cache/v4/simscape/caso_N.mat (fuori da Git). I casi gia' presenti vengono saltati.

    root = fileparts(fileparts(fileparts(mfilename('fullpath'))));
    uscita = fullfile(root, '_cache', 'v4', 'simscape');
    if ~isfolder(uscita), mkdir(uscita); end
    Simulink.fileGenControl('set', 'CacheFolder', uscita, 'CodeGenFolder', uscita, 'createDir', true);

    %       cuscinetto  L [mm]  giri della registrazione
    casi = [1  3.4   253300;  1  4.9   294611;  1  6.7   356575; ...
            2  2.5  1579391;  2  3.9  1731855;  2  6.0  1986125; ...
            3  3.1   427480;  3  5.1   519818;  3  7.8   612089];
    carichi = [10500 7000 10500];
    banco = readtable(fullfile(root, 'v4', 'risultati', 'misure_unsw_6hz.csv'));

    for k = 1:size(casi, 1)
        file = fullfile(uscita, sprintf('caso_%d.mat', k));
        if isfile(file), continue; end
        test = casi(k,1);  giri = casi(k,3);  F = carichi(test);
        giri_s = banco.giri_s(banco.test == test & banco.giri == giri);
        P = parametri_v3('cfg', 1, 'F_load', F, 'rpm', 60*giri_s, 'k_carico', 3.7e7, 'k_sup', 5e8, 'k_p', 5e8);
        impronta = 3.73*(F/10500)^(1/3);
        d = struct('L', casi(k,2), 'W', min(1.5*casi(k,2), impronta + 0.5*(6 - impronta)), 'D', 0.075, 'e', 0.5);
        R = simula_v4(P, d, 100 + k, struct('jitter_std', 0, 'var_std', 0));
        acc_y = R.acc_y;  fs = R.fs;
        save(file, 'acc_y', 'fs', 'test', 'giri', 'giri_s', 'F', 'd');
        fprintf('caso %d: cuscinetto %d, L %.1f mm, W %.2f mm, carico perso %.0f N, schiacciamento %.1f-%.1f um, %.0f s\n', ...
            k, test, d.L, d.W, R.Q_loss_max, 1e3*R.schiacciamento, R.t_calc);
    end
end
