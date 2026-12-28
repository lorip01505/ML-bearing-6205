function test_setup_progetto()
% Da una sessione dedicata: matlab -batch "setup_progetto; addpath('strumenti'); test_setup_progetto"
% La sessione originale resta sul path per riprodurre la presenza di un'altra copia.
    origine = fileparts(fileparts(mfilename('fullpath')));
    sorgenti = dir(fullfile(origine, 'script', '**', '*.m'));
    n = 0;
    for k = 1:numel(sorgenti)
        p = fullfile(sorgenti(k).folder, sorgenti(k).name);
        if strcmp(sorgenti(k).name, 'radice_progetto.m'), continue; end
        testo = fileread(p);
        assert(~contains(testo, "fileparts(fileparts(mfilename('fullpath'))"), p);
        if contains(testo, "radice_progetto(mfilename('fullpath'))")
            assert(strcmp(radice_progetto(p), origine), p);
            n = n + 1;
        end
    end
    fprintf('Percorsi MATLAB verificati su %d file.\n', n);
    precedente = pwd;
    ripristina = onCleanup(@() cd(precedente));
    copia = [tempname(fullfile(origine, '_cache')) ' prova percorsi'];
    mkdir(copia);
    mkdir(fullfile(copia, 'script'));
    mkdir(fullfile(copia, 'modello'));
    copyfile(fullfile(origine, 'setup_progetto.m'), copia);
    copyfile(fullfile(origine, 'modello', 'parametri_v3.m'), fullfile(copia, 'modello'));
    for cartella = ["comuni", "v3", "storico"]
        mkdir(fullfile(copia, 'script', cartella));
    end
    for nome = ["radice_progetto.m", "v3/costruisci_tabella_v3.m", "v3/estrai_feature_v3.m", ...
                "storico/fondo_reale.m", "v3/fondo_reale_v3.m", "comuni/lunghezza_da_spostamento.m"]
        copyfile(fullfile(origine, 'script', nome), fullfile(copia, 'script', nome));
    end
    cd(copia);
    rehash;
    assert(strcmp(which('setup_progetto'), fullfile(copia, 'setup_progetto.m')));
    assert(strcmp(which('acquisizione'), fullfile(origine, 'script', 'comuni', 'acquisizione.m')));
    atteso_errore('diagnostica:FileMancante');
    file = fullfile(origine, 'script', 'comuni', 'acquisizione.m');
    copyfile(file, fullfile(copia, 'script', 'comuni'));
    rehash;
    setup_progetto;
    assert(strcmp(which('acquisizione'), fullfile(copia, 'script', 'comuni', 'acquisizione.m')));
    % Una prova spostata di due livelli deve continuare a leggere il piano della copia.
    sotto = fullfile(copia, 'script', 'prove storiche', 'v3');
    mkdir(sotto);
    copyfile(fullfile(origine, 'script', 'v3', 'stato_dataset_v3.m'), sotto);
    piani = fullfile(copia, 'dati', 'dataset_v3');
    mkdir(piani);
    writelines(["id"; "uno"; "due"], fullfile(piani, 'piano_fittizio.csv'));
    addpath(sotto);
    assert(strcmp(which('stato_dataset_v3'), fullfile(sotto,'stato_dataset_v3.m')));
    risultato = evalc("stato_dataset_v3('fittizio')");
    assert(contains(risultato, '0 / 2 prove'));
    try
        radice_progetto(fullfile(origine,'script','v3','stato_dataset_v3'));
        error('Accettato uno script di un’altra copia');
    catch err
        if ~strcmp(err.identifier, 'diagnostica:CopiaDiversa'), rethrow(err); end
    end
    prova_cache(copia, origine);
    copyfile(file, copia);
    rehash;
    atteso_errore('diagnostica:PercorsoErrato');
    disp('OK: file assente, copia valida, script spostato, copia diversa e omonimo.');
end

function prova_cache(copia, origine)
    fondi = fullfile(copia, 'dati', 'fondo_reale_hust');
    mkdir(fondi);
    data = sin((1:20000)' / 10);
    for nome = ["N500.mat", "N502.mat", "N504.mat"]
        save(fullfile(fondi, nome), 'data');
    end
    carica = {@() fondo_reale(10, 1), @() fondo_reale_v3(10, 1, 20000)};
    for k = 1:2, carica{k}(); end
    cd(origine);
    ripristina = onCleanup(@() cd(copia));
    for k = 1:2
        try
            carica{k}();
            error('Riutilizzato il fondo di una copia diversa');
        catch err
            if ~strcmp(err.identifier, 'diagnostica:CopiaDiversa'), rethrow(err); end
        end
    end
    disp('Controllate anche le due cache dei fondi.');
end

function atteso_errore(id)
    try
        setup_progetto;
    catch err
        if ~strcmp(err.identifier, id), rethrow(err); end
        return
    end
    error('Setup completato senza segnalare %s', id);
end
