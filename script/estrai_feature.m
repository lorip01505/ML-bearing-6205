function [F, extra] = estrai_feature(x, Fs, rpm, PF)
%ESTRAI_FEATURE  Feature di UNA prova (Fase 3, decisioni D40-D44).
%
%   [F, extra] = estrai_feature(x, Fs, rpm, PF)
%
%   INGRESSI
%   x   : accelerazione misurata [m/s^2]. Per il dataset: acc_y_mis (con
%         rumore), MAI acc_y (senza rumore il problema diventa banale).
%   Fs  : frequenza di campionamento [Hz] (20000 per il dataset; CWRU: 12000 i guasti, 48000 i sani 97-100)
%   rpm : velocita' dell'albero [giri/min]
%   PF  : parametri, creati da modello/params_feature.m
%
%   USCITE
%   F    : struttura con una feature per campo = UNA riga della tabella
%   extra: grandezze intermedie (inviluppo, posizione dei picchi...) usate
%          solo da verifica_feature.m e per le figure, NON vanno in tabella
%
%   IDEA DI FONDO
%   Il difetto sull'anello esterno da' un colpo ogni volta che ci passa sopra
%   una sfera, cioe' BPFO volte al secondo. Ogni colpo fa "suonare" i modi
%   del supporto (2-3,4 kHz) come un martello su una campana. Le feature
%   cercano di misurare tre cose:
%     - QUANTO vibra la macchina          -> statistiche nel tempo (gruppo 1)
%     - DOVE sta l'energia nello spettro  -> energia in bande      (gruppo 2)
%     - SE i colpi arrivano al ritmo BPFO e QUANTO sono forti
%                                         -> inviluppo             (gruppo 3)
%     - COME sono fatti e QUANTO sono regolari i colpi
%                                         -> picchi dell'inviluppo (gruppo 4)
%
%   La funzione usa SOLO il segnale e la velocita': nessuna etichetta del
%   file (severity, classe, istanti dei colpi). Cosi' non puo' "barare" e si
%   applica identica ai dati CWRU e a dati futuri.

%% 0) Preparazione
% Tolgo il valor medio: un offset costante non e' vibrazione e falserebbe
% rms, picco-picco e lo spettro a 0 Hz. x(:) forza un vettore colonna.
x  = x(:) - mean(x);
N  = numel(x);                 % numero di campioni (40000 = 2 s a 20 kHz)
t  = (0:N-1)'/Fs;              % asse dei tempi [s], parte da 0
fr = rpm/60;                   % frequenza di rotazione dell'albero [Hz] (1x)
% BPFO = frequenza dei colpi sul difetto dell'anello esterno.
% k_BPFO = 3,5848 viene dalla geometria del 6205 (n. sfere, diametri), non
% dal file: per esempio a 1800 rpm fr = 30 Hz e BPFO = 107,5 Hz.
f_bpfo = PF.k_BPFO*fr;

%% 1) Feature classiche nel tempo (segnale grezzo, tutta la banda)
% rms: "intensita'" media della vibrazione, sqrt(media(x^2)).
F.rms         = rms(x);
% kurtosis: quanto il segnale e' fatto di picchi isolati. Rumore gaussiano
% = 3; un segnale a colpi ha code pesanti -> 9-23 nel nostro dataset.
% Attenzione: dipende molto dalla velocita' (piu' colpi al secondo =
% segnale meno "a picchi isolati"), quindi niente soglie fisse.
F.kurtosis    = kurtosis(x);
% skewness: asimmetria fra semionde positive e negative (0 se simmetrico).
F.skewness    = skewness(x);
% fattore di cresta: picco massimo diviso rms. Grande se ci sono colpi
% forti rispetto alla vibrazione media.
F.crest       = max(abs(x))/F.rms;
% picco-picco: escursione totale del segnale [m/s^2].
F.picco_picco = max(x) - min(x);

%% 2) Energia in bande (D43)
% bandpower(x,Fs,[f1 f2]) = potenza media del segnale fra f1 e f2 [(m/s^2)^2]
% (in pratica: l'area dello spettro di potenza in quella banda).
% Prima la potenza in tutta la banda dell'inviluppo, 1-5,5 kHz ...
P_tot = bandpower(x, Fs, PF.banda_inv);
% ... che riporto come rms in banda (radice della potenza, in m/s^2).
F.rms_banda_inv = sqrt(P_tot);
% Poi la FRAZIONE di quella potenza che cade in ciascuna sottobanda
% (1-2, 2-3, 3-4, 4-5,5 kHz). Le quattro frazioni sommano a 1.
% Perche' frazioni e non potenze assolute: cosi' descrivono la FORMA dello
% spettro, indipendentemente da quanto e' forte il segnale. E la forma
% cambia con la severita': un difetto largo a bassa velocita' da' un colpo
% lungo (fino a 363 us) che eccita poco i modi alti (3,3 kHz), quindi
% l'energia si sposta verso il basso (frac_3_4k scende da 0,68 a 0,36 a
% 1500 rpm passando da s = 0,33 a s = 1).
% Le frazioni si calcolano da UN SOLO spettro di potenza (periodogramma con
% finestra di Hamming, la stessa che usa bandpower) e con bande che NON si
% sovrappongono: ogni riga dello spettro sta in una sola banda, [f1, f2)
% aperta a destra, l'ultima chiusa a 5,5 kHz. Cosi' le frazioni sommano
% esattamente a 1. (Fino al 13/10/2026 si usava bandpower banda per banda:
% le righe a 2, 3 e 4 kHz erano contate due volte e la somma arrivava a
% 1,0007 in media, 1,0038 al massimo. Trovato dal controllo di
% esporta_ml_ready.m.)
[pxx, fp] = periodogram(x, hamming(N), N, Fs);
in_tot = fp >= PF.banda_inv(1) & fp <= PF.banda_inv(2);
for b = 1:size(PF.bande,1)
    if b < size(PF.bande,1)
        in_b = fp >= PF.bande(b,1) & fp <  PF.bande(b,2);
    else
        in_b = fp >= PF.bande(b,1) & fp <= PF.bande(b,2);
    end
    F.(PF.nomi_bande{b}) = sum(pxx(in_b))/sum(pxx(in_tot));
end

%% 3) Inviluppo (D41): passa-banda -> Hilbert -> modulo
% Perche' l'inviluppo: lo spettro del segnale grezzo NON ha una riga a BPFO
% (107 Hz), perche' l'energia di ogni colpo sta a 2-3,4 kHz, dove suonano i
% modi. Ma l'AMPIEZZA di quel suono si accende e si spegne BPFO volte al
% secondo. L'inviluppo e' proprio la curva che segue quell'ampiezza: e' lui
% che pulsa a BPFO.
%
% a) Filtro passa-banda 1-5,5 kHz: tengo solo la zona dei modi (2060-3404
%    Hz) e butto via le basse frequenze (1x, armoniche) e il rumore fuori
%    banda. butter(4,...) in passa-banda = 8 poli. La forma zpk -> sos
%    (cascata di sezioni del 2 ordine) evita gli errori numerici della forma
%    [b,a] con ordini alti.
[z,p,k] = butter(PF.ordine_bw, PF.banda_inv/(Fs/2), 'bandpass');
[sos,g] = zp2sos(z,p,k);
% b) filtfilt filtra avanti e poi indietro: sfasamento nullo, quindi i
%    picchi restano nello stesso istante (serve per misurare gli intervalli
%    fra i colpi al gruppo 4).
y   = filtfilt(sos, g, x);
% c) hilbert(y) costruisce il "segnale analitico" y + j*H{y}; il suo modulo
%    e' l'inviluppo: la curva che passa sulle creste delle oscillazioni.
env = abs(hilbert(y));
% rms del segnale filtrato: serve per normalizzare le ampiezze sotto.
rms_y = rms(y);

% d) Ampiezza dell'inviluppo a 1x, 2x, 3x BPFO (D42, metodo D20).
%    NON cerco il massimo della FFT: se BPFO cade fra due righe della FFT
%    (leakage) l'altezza misurata dipende da dove cade, non dal guasto.
%    Invece misuro DIRETTAMENTE alla frequenza esatta: correlo l'inviluppo
%    con un'onda complessa exp(-j*2*pi*f*t) a quella frequenza. E' come la
%    formula di un singolo coefficiente di Fourier, ma calcolato a f
%    qualsiasi. Il risultato, moltiplicato per 2, e' l'ampiezza della
%    sinusoide a frequenza f contenuta nell'inviluppo.
%    Per non avere errori di bordo uso un numero INTERO di periodi di BPFO
%    (sono interi anche per 2x e 3x BPFO):
n_per = floor(N*f_bpfo/Fs);          % periodi di BPFO interi nel segnale (215 a 1800 rpm)
M     = round(n_per*Fs/f_bpfo);      % campioni che corrispondono a n_per periodi
e0    = env(1:M) - mean(env(1:M));   % inviluppo senza la sua media (componente a 0 Hz)
tt    = t(1:M);
ampl  = @(f) 2*abs(mean(e0.*exp(-1i*2*pi*f*tt)));   % ampiezza a frequenza f
%    Verifica (verifica_feature.m, prova A): una portante modulata del 50 %
%    a BPFO deve dare 0,5 e da' 0,5000.
for h = PF.armoniche
    A = ampl(h*f_bpfo);
    % versione ASSOLUTA [m/s^2]: quanto sono forti i colpi -> serve per la
    % severita' (a 3000 rpm cresce da 1,5 a 25,8 m/s^2 da s = 0,2 a s = 1)
    F.(sprintf('env_bpfo_%dx', h))     = A;
    % versione RELATIVA (adimensionale, D40): divisa per l'rms del segnale
    % filtrato, misura QUANTA PARTE del segnale in banda pulsa a BPFO.
    % Sani ~0,011, guasti ~0,9 -> dice "c'e' un guasto?", non "quanto e'
    % grave" (vale ~0,9 per tutti i guasti).
    F.(sprintf('env_bpfo_%dx_rel', h)) = A/rms_y;
end

%% 4) Picchi dell'inviluppo (D44): forma e regolarita' dei colpi
% Ogni colpo e' una "gobba" dell'inviluppo. Mi aspetto UN colpo per periodo
% di BPFO, quindi cerco K = n_per gobbe, le piu' ALTE (findpeaks con
% 'SortStr' ordina per altezza del picco, non per prominenza).
K   = n_per;
% Distanza minima fra due gobbe = mezzo periodo di BPFO: due colpi veri
% distano un periodo (+-1 % di jitter), quindi cosi' non perdo colpi, ma
% evito di contare due volte la stessa gobba (le sue piccole ondulazioni).
dmin = max(1, round(PF.dist_min_picchi*Fs/f_bpfo));
% findpeaks restituisce: pk = altezze, loc = indici dei campioni,
% w = larghezze a meta' altezza (in campioni). 'SortStr','descend' +
% 'NPeaks',K = tieni le K piu' alte.
[pk, loc, w] = findpeaks(env, 'MinPeakDistance', dmin, ...
                         'SortStr', 'descend', 'NPeaks', K, ...
                         'WidthReference', 'halfheight');
% Rimetto le gobbe in ordine di tempo (findpeaks le ha ordinate per altezza).
[loc, ord] = sort(loc);  w = w(ord);  pk = pk(ord); %#ok<ASGLU>
% Posizione del picco con risoluzione SOTTO il campione: passo una parabola
% per i tre campioni attorno al massimo (a = prima, b = massimo, c = dopo) e
% prendo il vertice. Il vertice sta a dl campioni dal massimo, con
% dl = 0,5*(a-c)/(a-2b+c), compreso fra -0,5 e +0,5.
% Perche': a 20 kHz e 1800 rpm un campione vale lo 0,54 % del periodo,
% mezzo jitter da misurare (1 %). Senza la parabola gli intervalli sono
% multipli interi del campione e la dispersione esce "a gradini".
loc = loc(loc > 1 & loc < N);            % servono un campione prima e uno dopo
a = env(loc-1);  b = env(loc);  c = env(loc+1);
den = a - 2*b + c;  dl = zeros(size(loc));  ok = den < 0;   % den < 0 = vero massimo
dl(ok) = 0.5*(a(ok) - c(ok))./den(ok);
tp = (loc - 1 + dl)/Fs;                  % istanti dei picchi [s] (loc parte da 1, t da 0)
% Intervalli fra colpi consecutivi, misurati in PERIODI DI BPFO: un colpo
% per periodo -> intervalli ~1. Cosi' il numero non dipende dalla velocita'.
dT = diff(tp)*f_bpfo;
% Durata del colpo = larghezza media a meta' altezza [ms]. Sani ~0,32 ms
% (gobbe di rumore), guasti ~0,65 ms. Misura soprattutto quanto a lungo
% "suona" il supporto dopo il colpo (smorzamento dei modi), non la durata
% della forza del colpo (0,1-0,3 ms).
F.dur_picco_ms       = mean(w)/Fs*1e3;
% Intervallo medio [periodi di BPFO]: ~1 sia sui sani sia sui guasti,
% perche' prendo un picco per periodo anche quando i picchi sono casuali.
% NON e' informativa; tenuta perche' era nella lista concordata (D40).
F.intervallo_rel     = mean(dT);
% Dispersione relativa degli intervalli, versione ROBUSTA:
% 1,4826*MAD/mediana (MAD = mediana degli scarti dalla mediana). Per dati
% gaussiani vale come std/media, ma non si fa rovinare da pochi intervalli
% anomali (un picco spurio). Sui guasti misura 1,03 % = il jitter dell'1 %
% messo nel modello (D32); sui sani ~0,40 (picchi casuali).
% Con la std semplice: 0,043 invece di ~0 su un treno sintetico perfetto
% (verifica_feature.m, prova C).
F.cv_intervallo      = 1.4826*median(abs(dT - median(dT)))/median(dT);

%% 5) Velocita'
% La velocita' e' nota (si misura con un encoder) e quasi tutte le feature
% ne dipendono: la passo al classificatore come variabile esplicita.
F.rpm = rpm;

%% Grandezze intermedie (solo per verifiche e figure)
extra.f_bpfo = f_bpfo;  extra.env = env;  extra.y = y;  extra.rms_y = rms_y;
extra.M = M;  extra.ampl = ampl;  extra.loc_picchi = loc;
end
