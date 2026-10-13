disp(mfilename('fullpath'))
disp(pwd)
root = fileparts(fileparts(mfilename('fullpath')));
dataDir = fullfile(root, '..', 'dati', 'dataset');
files = dir(fullfile(dataDir, '*_sev*_*rpm_run*.mat'));
R = struct( ...
    'file', {}, 'classe', {}, 'target', {}, 'rpm', {}, 'run', {}, ...
    'rms', {}, 'kurtosis', {}, 'skewness', {}, 'crest_factor', {}, ...
    'peak_to_peak', {}, 'amp_1x', {}, ...
    'env_bpfo_1x_rel', {}, 'env_bpfo_2x_rel', {}, 'env_bpfo_3x_rel', {}, ...
    'env_bpfo_4x_rel', {}, 'env_bpfo_5x_rel', {} );

for k = 1:numel(files)
    path = fullfile(dataDir, files(k).name);
    S = load(path, 'acc_y_mis', 'acc_y', 'Fs', 'info');

    % Usa il segnale con rumore; ripiega su acc_y se non disponibile.
    if isfield(S, 'acc_y_mis') && ~isempty(S.acc_y_mis)
        x = double(S.acc_y_mis(:));
    else
        x = double(S.acc_y(:));
    end

    Fs = double(S.Fs);
    I = S.info;
    x = x - mean(x);

    % Feature nel dominio del tempo.
    rmsValue = rms(x);
    r = struct();
    r.file = string(files(k).name);
    r.classe = string(I.classe);
    r.target = double(I.severity); % cambiato in regression per maggior precisione
    r.rpm = double(I.rpm);
    r.run = double(I.run);
    r.rms = rmsValue;
    r.kurtosis = kurtosis(x);
    r.skewness = skewness(x);
    r.crest_factor = max(abs(x)) / max(rmsValue, eps);
    r.peak_to_peak = max(x) - min(x);

    % Ampiezza alla frequenza di rotazione nello spettro grezzo.
    [fRaw, aRaw] = spettroAmpiezza(x, Fs);
    [~, i1x] = min(abs(fRaw - double(I.rpm)/60));
    r.amp_1x = aRaw(i1x);

    % Feature d'inviluppo: banda di risonanza già usata nel pilot.
    [b, a] = butter(4, [1500 5000] / (Fs/2), 'bandpass');
    envelope = abs(hilbert(filtfilt(b, a, x)));
    envelope = envelope - mean(envelope);
    [fEnv, aEnv] = spettroAmpiezza(envelope, Fs);

    % Rapporto tra picco vicino a BPFO e livello mediano di fondo.
    for m = 1:5
        nome = sprintf('env_bpfo_%dx_rel', m);
        r.(nome) = rapportoPicco(aEnv, fEnv, m * double(I.BPFO));
    end

    R(k, 1) = r;
end

T = struct2table(R);
outputDir = fullfile(root, '..', 'dati', 'dataset_features');
writetable(T, fullfile(outputDir, 'dataset_feature.csv'));
save(fullfile(outputDir, 'dataset_feature.mat'), 'T');

fprintf('Feature estratte da %d prove.\\n', height(T));

function [f, A] = spettroAmpiezza(x, Fs)
    N = numel(x);
    w = hann(N, 'periodic');
    X = fft(x(:) .* w);

    A = abs(X(1:floor(N/2)+1)) / sum(w);
    if rem(N, 2) == 0
        A(2:end-1) = 2 * A(2:end-1);
    else
        A(2:end) = 2 * A(2:end);
    end
    f = (0:floor(N/2))' * Fs / N;
end

function rapporto = rapportoPicco(A, f, f0)
    banda = abs(f - f0) <= max(1, 0.03*f0);
    fondo = A(f > 10 & f < 600);

    if ~any(banda) || isempty(fondo)
        rapporto = NaN;
    else
        rapporto = max(A(banda)) / max(median(fondo), eps);
    end
end