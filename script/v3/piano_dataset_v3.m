function T = piano_dataset_v3(n_fascia, gruppo, seme_gruppo)
%PIANO_DATASET_V3  Elenco delle simulazioni del dataset v3, con tutti i parametri sorteggiati (D69, D80).
%
%   T = piano_dataset_v3(n_fascia, gruppo, seme_gruppo)
%
% INGRESSI
%   n_fascia     prove per ogni fascia di lunghezza (e prove sane, D69)
%   gruppo       nome del gruppo ('principale', 'test', 'pilota'): finisce nell'identificativo
%   seme_gruppo  seme del sorteggio del gruppo (gruppi diversi -> semi diversi -> macchine diverse)
%
% USCITA: tabella, una riga per simulazione. Il piano si salva una volta (dati/dataset_v3/
% piano_<gruppo>.csv) e il generatore lo legge: cosi' le prove sono riproducibili e si possono
% dividere fra processi e notti senza ricalcolare nulla.
%
% SORTEGGI (D69, D80, D82, D85). Fasce di L [mm]: 0,05-0,5 | 0,5-1 | 1-2 | 2-4 | 4-6 | 6-9, piu' i
% sani (L = 0). Dentro ogni fascia (sani compresi) un ipercubo latino su tre variabili:
%   L     uniforme nella fascia
%   rpm   log-uniforme 300-3200 giri/min (UNSW ~345 rpm a 6 Hz nominali; CWRU 1730-1797; dati-v2 fino a 4000)
%   F     log-uniforme 150-10 500 N (0,01*C = minimo SKF, D10; 0,75*C = UNSW Test 1 e 3)
% Gli altri parametri, indipendenti e uniformi (o log-uniformi dove la scala e' moltiplicativa):
%   cfg      0/1 con probabilita' 1/2 (carico sull'albero / supporto flottante caricato, D85)
%   f_h      log-unif. 500-9000 Hz: frequenza del supporto da solo, copre le risonanze misurate sui
%            banchi reali (551-8414 Hz, risonanze_banchi_reali.m); k_p = (2*pi*f_h)^2*m_h
%   m_h      unif. 0,3-1,5 kg: supporti SKF per cuscinetti da 52 mm (SYK 25 TF 0,31 kg ... SNL 505 1,45 kg)
%   zeta_p   unif. 0,02-0,05 (D18)
%   c_coef   log-unif. 0,25e-5 - 2,5e-5 s (Friswell 2010, D12): c_rad = c_coef*k_rad
%   k_carico log-unif. 1,3e7-1,2e8 N/m (cfg 1): misura UNSW 3,9e7 (3,2-4,3e7) per un fattore 3
%   k_sup    log-unif. 2e8-1e9 N/m (cfg 1): ordine di grandezza dei cuscinetti di sostegno
%   G_iso    unif. 0-2,5 mm/s (fino al limite ISO G2.5, D07)
%   D        log-unif. 0,05-0,30 mm: profondita' efficace (UNSW naturale ~0,05 mm, tesi Zhang §3.4.1;
%            EDM UNSW 0,1 mm, Zhang 2022; tacca 0,15 mm, tesi §4.3; EDM CWRU 0,28 mm)
%   seed     seme dei passaggi della sfera; seed_fondo seme del fondo di misura (D72)
%   sigma    log-unif. 0,3-3 m/s^2: livello del fondo (CWRU sani 0,62-0,71, D36; UNSW Test 1 prima
%            registrazione 0,74 con difetto da 1 mm: margine di un fattore ~2-4 per altri banchi)

    fasce = [0 0; 0.05 0.5; 0.5 1; 1 2; 2 4; 4 6; 6 9];        % [mm]; la prima riga = sani
    nomi  = {'sano','f1','f2','f3','f4','f5','f6'};
    rs = RandStream('mt19937ar','Seed',seme_gruppo);
    righe = {};
    for b = 1:size(fasce,1)
        n = n_fascia;
        U = lhs(rs, n, 3);                                       % ipercubo latino su L, rpm, F
        if b == 1, L = zeros(n,1); else, L = fasce(b,1) + U(:,1)*(fasce(b,2)-fasce(b,1)); end
        rpm = round(logu(U(:,2), 300, 3200));
        F   = round(logu(U(:,3), 150, 10500));
        cfg    = double(rand(rs,n,1) < 0.5);
        f_h    = logu(rand(rs,n,1), 500, 9000);
        m_h    = 0.3 + 1.2*rand(rs,n,1);
        zeta_p = 0.02 + 0.03*rand(rs,n,1);
        c_coef = logu(rand(rs,n,1), 0.25e-5, 2.5e-5);
        k_car  = logu(rand(rs,n,1), 1.3e7, 1.2e8);
        k_sup  = logu(rand(rs,n,1), 2e8, 1e9);
        G_iso  = 2.5*rand(rs,n,1);
        Dp     = logu(rand(rs,n,1), 0.05, 0.30);
        sigma  = logu(rand(rs,n,1), 0.3, 3);
        seed   = randi(rs, 2^31-1, n, 1);
        seed_f = randi(rs, 2^31-1, n, 1);
        for i = 1:n
            id = sprintf('%s_%s_%04d', gruppo, nomi{b}, i);
            righe(end+1,:) = {id, gruppo, nomi{b}, L(i), Dp(i), rpm(i), F(i), cfg(i), f_h(i), m_h(i), ...
                (2*pi*f_h(i))^2*m_h(i), zeta_p(i), c_coef(i), k_car(i), k_sup(i), G_iso(i), sigma(i), seed(i), seed_f(i)}; %#ok<AGROW>
        end
    end
    T = cell2table(righe, 'VariableNames', {'id','gruppo','fascia','L_mm','D_mm','rpm','F_load', ...
        'cfg','f_h','m_h','k_p','zeta_p','c_coef','k_carico','k_sup','G_iso','sigma_fondo','seed','seed_fondo'});
end

function x = logu(u, a, b)
    x = exp(log(a) + u.*(log(b) - log(a)));
end

function U = lhs(rs, n, d)
% ipercubo latino: per ogni variabile, una prova in ciascuno degli n intervalli uguali di [0,1]
    U = zeros(n, d);
    for j = 1:d
        U(:,j) = (randperm(rs, n)' - 1 + rand(rs, n, 1))/n;
    end
end
