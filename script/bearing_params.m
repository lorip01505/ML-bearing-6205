
%% bearing_params.m
% Parametri geometrici del cuscinetto SKF 6205 e calcolo delle frequenze
% caratteristiche di guasto (BPFO, BPFI, BSF, FTF) in funzione della
% velocita' di rotazione dell'albero.
%
% Cuscinetto: SKF 6205 (stesso usato nel CWRU Bearing Dataset)
% Verifica: BPFO/fr deve valere 3.5848 (valore ufficiale CWRU)
% Guasto di riferimento per il progetto: anello esterno (BPFO)

clear; clc;

%% Parametri geometrici del cuscinetto (SKF 6205)
n    = 9;          % numero di sfere (rolling elements)
% Geometria interna dichiarata dal CWRU Bearing Data Center (in pollici):
% ball diameter 0.3126", pitch diameter 1.537"  -> vedi report/documentazione/
d    = 0.3126*25.4e-3;  % diametro sfere [m]     = 7.94 mm  (Bd)
D    = 1.537*25.4e-3;   % diametro primitivo [m] = 39.04 mm (Pd)
beta = 0;            % angolo di contatto [rad] (0 per cuscinetto radiale standard)

%% Velocita' di rotazione da simulare [rpm]
rpm_list = [1500, 1800, 2000, 3000];

%% Calcolo delle frequenze caratteristiche per ogni velocita'
fprintf('%-10s %-12s %-12s %-12s %-12s\n', 'RPM', 'fr [Hz]', 'BPFO [Hz]', 'BPFI [Hz]', 'BSF [Hz]');

results = table();

for i = 1:length(rpm_list)
    rpm = rpm_list(i);
    [fr, BPFO, BPFI, BSF, FTF] = bearing_fault_frequencies(rpm, n, d, D, beta);

    fprintf('%-10.0f %-12.2f %-12.2f %-12.2f %-12.2f\n', rpm, fr, BPFO, BPFI, BSF);

    results = [results; table(rpm, fr, BPFO, BPFI, BSF, FTF)];
end

disp(results);

% Salva i risultati per uso nelle fasi successive (es. Fase 2: forza
% impulsiva a frequenza BPFO da applicare nel modello Simscape)
root = fileparts(fileparts(mfilename('fullpath')));   % cartella del progetto
save(fullfile(root,'dati','bearing_fault_freqs.mat'), 'results', 'n', 'd', 'D', 'beta');


%% Funzione locale: calcolo delle frequenze caratteristiche di guasto
function [fr, BPFO, BPFI, BSF, FTF] = bearing_fault_frequencies(rpm, n, d, D, beta)
    % rpm  : velocita' di rotazione dell'albero [giri/min]
    % n    : numero di sfere
    % d    : diametro sfere [m]
    % D    : diametro di passo [m]
    % beta : angolo di contatto [rad]
    %
    % Ritorna le frequenze in Hz:
    %   fr   : frequenza di rotazione dell'albero
    %   BPFO : Ball Pass Frequency, Outer race (difetto anello esterno)
    %   BPFI : Ball Pass Frequency, Inner race (difetto anello interno)
    %   BSF  : Ball Spin Frequency (difetto su una sfera; l'impatto reale
    %          nello spettro compare tipicamente a 2*BSF)
    %   FTF  : Fundamental Train Frequency (frequenza della gabbia)

    fr = rpm / 60;  % da rpm a Hz

    ratio = (d / D) * cos(beta);

    BPFO = (n / 2) * fr * (1 - ratio);
    BPFI = (n / 2) * fr * (1 + ratio);
    BSF  = (D / (2 * d)) * fr * (1 - ratio^2);
    FTF  = (fr / 2) * (1 - ratio);
end
