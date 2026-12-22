function f_mat = salva_prova(cartella, t, acc_x, acc_y, Fs, info)
%SALVA_PROVA  Salva una prova (simulazione) nel FORMATO DATI STANDARD del progetto.
%
%   f_mat = salva_prova(cartella, t, acc_x, acc_y, Fs, info)
%
% Formato deciso il 27/09/2026 (registro decisioni D21-D27):
%   - variabili nel file:
%       t      [s]      vettore tempi (dopo aver scartato l'avvio), N x 1
%       acc_x  [m/s^2]  accelerazione orizzontale del supporto A, N x 1
%       acc_y  [m/s^2]  accelerazione verticale del supporto A (canale per il ML), N x 1
%       acc_y_mis [m/s^2] acc_y + rumore di misura (D36); vuoto solo nelle baseline della
%                       Fase 1, salvate senza rumore. Si passa come campo info.acc_y_mis
%       Fs     [Hz]     frequenza di campionamento (20 kHz)
%       info   struct   etichette + tutti i parametri della prova
%   - campi OBBLIGATORI di info: classe ('sano'|'lieve'|'grave'), severity (0..1),
%     rpm, run (numero ripetizione), seed (seme del treno di impulsi: jitter e
%     ampiezze; NaN nelle baseline). Il seme del rumore sta in info.seed_rumore
%     (= seed + 500000, D36)
%   - unita' in info.unita = 'm/s^2'
%   - nome file: <classe>_sev<SSS>_<rpm>rpm_run<NN>.mat   (SSS = severity in centesimi)
%     es. lieve_sev040_1800rpm_run03.mat
%   - un file per prova; l'indice del dataset (dataset_indice.csv) e' creato
%     dallo script di generazione della Fase 2.
%
% Se info contiene il campo 'nome_file', quello viene usato al posto del nome
% standard (usato per le baseline di riferimento, es. baseline_sano_1800rpm.mat).

    obbl = {'classe','severity','rpm','run','seed'};
    manca = obbl(~isfield(info, obbl));
    assert(isempty(manca), 'salva_prova: mancano i campi di info: %s', strjoin(manca, ', '));
    assert(ismember(info.classe, {'sano','lieve','grave'}), 'salva_prova: classe non valida (%s)', info.classe);
    assert(info.severity >= 0 && info.severity <= 1, 'salva_prova: severity fuori da [0,1]');
    assert(numel(t) == numel(acc_x) && numel(t) == numel(acc_y), 'salva_prova: vettori di lunghezza diversa');

    t = t(:);  acc_x = acc_x(:);  acc_y = acc_y(:);
    if isfield(info,'acc_y_mis'), acc_y_mis = info.acc_y_mis(:); info = rmfield(info,'acc_y_mis');
    else,                         acc_y_mis = [];
    end
    info.unita  = 'm/s^2';
    info.Fs     = Fs;
    info.durata = t(end) - t(1) + 1/Fs;
    info.formato = 'formato dati v1 (27/09/2026, decisioni D21-D27)';

    if isfield(info,'nome_file')
        nome = info.nome_file;
    else
        nome = sprintf('%s_sev%03d_%drpm_run%02d.mat', info.classe, round(100*info.severity), round(info.rpm), info.run);
    end
    if ~exist(cartella,'dir'), mkdir(cartella); end
    f_mat = fullfile(cartella, nome);
    save(f_mat, 't','acc_x','acc_y','acc_y_mis','Fs','info');
end
