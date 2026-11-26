% Punto 3: fattibilita' del modello attuale a carichi alti e velocita' basse (26/11/2026)
% Nessun file salvato nel dataset (salva = false). Uscita: tabella nel log.
root = fileparts(fileparts(mfilename('fullpath')));
out = fullfile(root, 'dati', 'prova_carichi_velocita_log.txt');
fid = fopen(out, 'w');
carichi = [150 1480 5000 10500];      % [N]: minimo SKF (D10), 0,1*C (D57), intermedio, UNSW Test 1/3 (75 % di C)
velocita = [360 1800];                % [rpm]: acquisizioni UNSW a 6 Hz; riferimento
s = 1;                                % severita' massima del modello attuale (D31 vale fino a s = 1)
fprintf(fid, 'carico_N rpm t_sim_s rms_y picco1_Hz picco2_Hz picco3_Hz frac_1_5k5 frac_sopra_5k5 frac_sopra_6k max_abs finito\n');
for F = carichi
    for r = velocita
        tic;
        try
            [~, R] = simula_prova_guasto(s, r, 1, 999, '', false, F);
            ts = toc;
            y = R.acc_y(:) - mean(R.acc_y);  Fs = 20000;
            [p, f] = pwelch(y, hann(4096), 2048, 4096, Fs);
            % tre picchi principali sopra 500 Hz (risonanze), separati di almeno 150 Hz
            k = f > 500;  [pk, loc] = findpeaks(p(k), f(k), 'SortStr', 'descend', 'MinPeakDistance', 150);
            loc = [loc; NaN; NaN; NaN];
            ptot = trapz(f, p);
            fb  = trapz(f(f >= 1000 & f <= 5500), p(f >= 1000 & f <= 5500)) / ptot;
            fs5 = trapz(f(f > 5500), p(f > 5500)) / ptot;
            fs6 = trapz(f(f > 6000), p(f > 6000)) / ptot;
            fprintf(fid, '%6d %5d %6.1f %8.3f %7.0f %7.0f %7.0f %6.3f %6.3f %6.3f %9.3g %d\n', F, r, ts, rms(y), ...
                loc(1), loc(2), loc(3), fb, fs5, fs6, max(abs(y)), all(isfinite(y)));
        catch ME
            fprintf(fid, '%6d %5d ERRORE: %s\n', F, r, ME.message);
        end
    end
end
fclose(fid);
type(out)
