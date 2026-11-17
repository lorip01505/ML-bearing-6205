%% verifica_albero_rigido.m
% Verifica dell'ipotesi di ALBERO RIGIDO usata in modello_sano.slx (decisione D13).
% (11/11/2026: questa versione, commentata riga per riga, sostituisce quella breve,
%  che aveva lo stesso identico codice ed e' ora in _archivio/refactoring_20261111/.)
%
% =============================================================================
% A COSA SERVE QUESTO SCRIPT
% =============================================================================
% Nel modello Simscape (modello_sano.slx) l'albero e' un CORPO RIGIDO: un blocco
% indeformabile, con una massa e basta. Questa e' una semplificazione.
% Qui si controlla QUANTO SBAGLIAMO facendo questa semplificazione.
%
% Come? Si calcolano le frequenze proprie (le frequenze a cui il sistema vibra
% libero) con due modelli dello STESSO albero appoggiato sugli STESSI cuscinetti
% (i cuscinetti sono molle di rigidezza k_rad):
%
%   1) ALBERO RIGIDO     = quello del Simscape. Non si piega. Ha 2 modi:
%                          - traslazione: l'albero rimbalza su e giu' sulle molle
%                          - beccheggio:  l'albero dondola come un'altalena
%
%   2) ALBERO FLESSIBILE = trave a elementi finiti (FE). L'albero e' diviso in
%                          100 pezzetti che possono piegarsi. E' il modello di
%                          RIFERIMENTO (piu' vicino alla realta', ma non e' la
%                          "verita' assoluta": e' solo un modello piu' completo).
%
% Se le frequenze dei due modelli sono quasi uguali, la flessione dell'albero
% conta poco e il rigido va bene. Criterio: errore < 5 %.
%
% Risultato (27/09/2026): con L = 250 mm e interasse 200 mm l'errore e' 37 %
% (ipotesi NON valida); con L = 140 mm e interasse 100 mm l'errore e' ~4 %,
% quindi si adotta questa configurazione (decisione D13).

%% ===========================================================================
%% PARTE 1 - PREPARAZIONE
%% ===========================================================================

% Cancella tutte le variabili dal workspace (clear) e pulisce la finestra dei
% comandi (clc). Cosi' lo script parte sempre da zero.
clear; clc;

% Trova la cartella principale del progetto, in modo che lo script funzioni
% anche se sposti il progetto altrove.
%   mfilename('fullpath') = percorso completo di QUESTO file, senza ".m"
%                           es: ...\progetto\script\verifica_albero_rigido
%   fileparts(...) = toglie l'ultimo pezzo del percorso
%   la prima volta toglie il nome del file  -> ...\progetto\script
%   la seconda volta toglie "script"        -> ...\progetto   (= root)
root = fileparts(fileparts(mfilename('fullpath')));

% Esegue il file dei parametri. Cosi' nel workspace compaiono le variabili che
% servono qui: k_rad (rigidezza di un cuscinetto, N/m), D_shaft (diametro
% dell'albero, m), rho_shaft (densita' dell'acciaio, kg/m^3).
% fullfile(...) costruisce il percorso mettendo i separatori giusti (\ o /).
run(fullfile(root,'modello','params_modello_sano.m'));   % k_rad, D_shaft, rho_shaft

% Modulo di Young dell'acciaio (E): misura quanto e' "duro" il materiale.
% E' il numero che decide quanto si piega l'albero. Qui e' scritto a mano
% (208 GPa), cioe' vale questo valore e non quello eventuale dei parametri.
E_acc = 208e9;                         % modulo di Young acciaio [Pa]

% Tabella delle 5 configurazioni da provare. Ogni RIGA e' una configurazione,
% con 2 colonne: [lunghezza albero, distanza tra i due cuscinetti], in metri.
% Il punto e virgola ; va a capo di riga nella matrice.
% (Interasse = "span" = distanza tra i centri dei due cuscinetti.)
geom  = [0.250 0.200;                  % [L_shaft L_span] configurazione iniziale
         0.200 0.150;
         0.160 0.120;
         0.140 0.100;                  % <- configurazione adottata
         0.120 0.090];

%% ===========================================================================
%% PARTE 2 - CALCOLO PER OGNI CONFIGURAZIONE E TABELLA DEI RISULTATI
%% ===========================================================================

% Stampa a schermo i dati di partenza: rigidezza del cuscinetto (%.3g = 3 cifre
% significative, formato breve) e diametro in mm (D_shaft*1e3 converte m -> mm).
% \n = vai a capo (due volte = riga vuota).
fprintf('k_rad = %.3g N/m, D = %.0f mm\n\n', k_rad, D_shaft*1e3);

% Stampa l'intestazione della tabella. %8s = una stringa larga 8 caratteri.
% Le colonne sono:
%   L [mm], span          = lunghezza albero e interasse
%   rig. tr., rig. bec.   = frequenze del RIGIDO: traslazione e beccheggio [Hz]
%   FE 1, FE 2            = prime due frequenze della trave FE [Hz]
%   err 1, err 2          = errore sul 1o e sul 2o modo [%]
fprintf('%8s %8s | %9s %9s | %9s %9s | %8s %8s\n','L [mm]','span','rig. tr.','rig. bec.','FE 1','FE 2','err 1','err 2');

% Prepara una matrice vuota (tutti zeri) per salvare i risultati:
% 5 righe (una per configurazione) x 6 colonne. Le colonne saranno:
%   [f_rig_trasl, f_rig_bec, f_FE_1, f_FE_2, errore_1, errore_2]
% Riempirla prima e' solo una buona abitudine in MATLAB (piu' veloce).
R = zeros(size(geom,1),6);

% Ciclo: g vale 1, 2, 3, 4, 5 (una volta per ogni riga di geom).
% size(geom,1) = numero di righe di geom = 5.
for g = 1:size(geom,1)

    % Prende dalla riga g la lunghezza dell'albero (colonna 1) e l'interasse
    % (colonna 2).
    L = geom(g,1); s = geom(g,2);

    % Chiama la funzione modi (definita in fondo al file) che fa tutto il
    % lavoro. Restituisce:
    %   f_r  = [f_traslazione  f_beccheggio] del modello RIGIDO [Hz]
    %   f_fe = tutte le frequenze della trave FE, in ordine crescente [Hz]
    [f_r, f_fe] = modi(L, s, D_shaft, rho_shaft, E_acc, k_rad);

    % ERRORE percentuale del modello rigido rispetto alla trave FE:
    %   (f_FE - f_rigido) / f_rigido * 100
    % e1 = sul 1o modo (traslazione), e2 = sul 2o modo (beccheggio).
    % E' negativo perche' la trave, piegandosi, e' piu' "morbida" e vibra a
    % frequenza piu' bassa del rigido. Nel grafico si usa il valore assoluto.
    e1 = (f_fe(1)-f_r(1))/f_r(1)*100;  e2 = (f_fe(2)-f_r(2))/f_r(2)*100;

    % Salva la riga g dei risultati. f_fe(1:2)' prende solo le prime due
    % frequenze FE; l'apice ' le trasforma da colonna a riga, cosi' si possono
    % mettere in fila con f_r in una riga sola.
    R(g,:) = [f_r f_fe(1:2)' e1 e2];

    % Stampa la riga della tabella. %9.0f = numero con 0 decimali in 9 spazi.
    % %7.1f%% = numero con 1 decimale, seguito dal simbolo % (si scrive %%).
    % L*1e3 e s*1e3 convertono metri in millimetri.
    fprintf('%8.0f %8.0f | %9.0f %9.0f | %9.0f %9.0f | %7.1f%% %7.1f%%\n', L*1e3, s*1e3, f_r, f_fe(1:2), e1, e2);
end

%% ===========================================================================
%% PARTE 3 - GRAFICO E SALVATAGGIO
%% ===========================================================================

% Crea una finestra grafica bianca ('Color','w') di 750 x 420 pixel.
fig = figure('Color','w','Position',[100 100 750 420]);

% Disegna le barre.
%   compose('%.0f / %.0f mm', geom*1e3) crea per ogni configurazione
%     un'etichetta del tipo "140 / 100 mm" (lunghezza / interasse, in mm).
%   categorical(...) dice a MATLAB che sono categorie (nomi), non numeri. Le
%     mette in ordine alfabetico: per questo nel grafico le barre appaiono dalla
%     piu' corta alla piu' lunga anche se in geom l'ordine e' opposto.
%   abs(R(:,5)) = valore assoluto della colonna 5 (errore sul 1o modo).
%     R(:,5) significa "tutte le righe, colonna 5".
% hold on = i disegni successivi si aggiungono a questo grafico.
% grid on = mostra la griglia.
bar(categorical(compose('%.0f / %.0f mm', geom*1e3)), abs(R(:,5))); hold on; grid on;

% Riga rossa tratteggiata orizzontale a 5 con la scritta "soglia 5 %".
yline(5,'r--','soglia 5 %');

% Titoli degli assi e del grafico. L'apice dentro una stringa si scrive
% doppio ('') altrimenti MATLAB crede che la stringa sia finita.
ylabel('Errore del modello rigido sul 1° modo [%]'); xlabel('Lunghezza albero / interasse cuscinetti');
title('Validità dell''ipotesi di albero rigido (trave FE su molle vs corpo rigido)');

% Salva il grafico come immagine PNG nella cartella report/figure, a 150 dpi.
exportgraphics(fig, fullfile(root,'report','figure','verifica_albero_rigido.png'), 'Resolution', 150);

% Salva i numeri (geometrie, tabella dei risultati R, k_rad, D_shaft) in un
% file .mat, cosi' si possono rileggere senza rifare i calcoli.
save(fullfile(root,'dati','verifica_albero_rigido.mat'), 'geom', 'R', 'k_rad', 'D_shaft');

% Messaggio finale a schermo.
fprintf('\nSalvati report/figure/verifica_albero_rigido.png e dati/verifica_albero_rigido.mat\n');

%% ---------------------------------------------------------------------------
%% PARTE 4 - LA FUNZIONE "modi" (il cuore dello script)
%% ---------------------------------------------------------------------------
% Una funzione scritta in fondo allo script. Riceve:
%   L    = lunghezza albero [m]        span = interasse cuscinetti [m]
%   D    = diametro [m]                rho  = densita' [kg/m^3]
%   E    = modulo di Young [Pa]        k    = rigidezza di UN cuscinetto [N/m]
% e restituisce:
%   f_rig = frequenze del modello RIGIDO   [traslazione  beccheggio] [Hz]
%   f_fe  = frequenze della trave FE (tutte, in ordine crescente)    [Hz]
function [f_rig, f_fe] = modi(L, span, D, rho, E, k)

    % ---- Grandezze geometriche dell'albero (cilindro pieno) ----
    % A = area della sezione = pi*D^2/4
    % I = momento d'inerzia della SEZIONE = pi*D^4/64. Misura quanto la sezione
    %     resiste a piegarsi (non e' la stessa cosa del J piu' sotto).
    % m = massa dell'albero = densita' x area x lunghezza
    A = pi*D^2/4;  I = pi*D^4/64;  m = rho*A*L;

    % =======================================================================
    % MODELLO 1: ALBERO RIGIDO (un solo blocco, NESSUNA divisione in pezzi)
    % =======================================================================
    % J = momento d'inerzia di MASSA rispetto a un asse perpendicolare
    % all'albero e passante per il centro. Misura quanto e' "difficile far
    % dondolare" l'albero. Per un cilindro: m*(L^2/12 + R^2/4), con R = D/2,
    % cioe' m*(L^2/12 + D^2/16).
    J = m*(L^2/12 + D^2/16);

    % Le due frequenze del rigido (formula del sistema massa-molla,
    % f = (1/2pi)*sqrt(rigidezza/massa), in Hz):
    %
    %  1) TRASLAZIONE: l'albero sale e scende tutto insieme. Le due molle sono
    %     in parallelo, quindi la rigidezza totale e' 2k e la massa e' m:
    %         f1 = sqrt(2k/m) / (2pi)
    %
    %  2) BECCHEGGIO: l'albero ruota di un piccolo angolo theta. Ogni molla e'
    %     a distanza span/2 dal centro, quindi si comprime di (span/2)*theta e
    %     spinge con forza k*(span/2)*theta; con il braccio span/2 fa una
    %     coppia k*(span/2)^2*theta. Le due molle insieme: 2k*(span/2)^2*theta.
    %     Questa e' una "rigidezza torsionale", e al posto della massa c'e' J:
    %         f2 = sqrt(2k*(span/2)^2 / J) / (2pi)
    %
    % Il risultato e' un vettore riga [f1 f2].
    f_rig = [sqrt(2*k/m), sqrt(2*k*(span/2)^2/J)]/(2*pi);

    % =======================================================================
    % MODELLO 2: ALBERO FLESSIBILE (trave a elementi finiti)
    % =======================================================================
    % Trave a 2 gradi di liberta' (gdl) per nodo: spostamento verticale e
    % rotazione della sezione. Si considera solo la flessione verticale.

    % n  = numero di pezzi (elementi) in cui si divide l'albero.
    % le = lunghezza di ogni pezzo (L/100; per L = 140 mm viene 1,4 mm).
    % x  = posizioni dei nodi lungo l'albero: n+1 punti equidistanti da -L/2
    %      a +L/2 (il centro dell'albero e' in x = 0). 100 pezzi = 101 nodi.
    % N  = numero totale di gdl = 2 per nodo x (n+1) nodi = 202.
    %      I gdl sono ordinati cosi': [spost_nodo1, rot_nodo1, spost_nodo2, ...]
    n = 100; le = L/n; x = linspace(-L/2, L/2, n+1); N = 2*(n+1);

    % ke = matrice di RIGIDEZZA di UN pezzo di trave (4x4). Lega i 4 gdl del
    % pezzo (spostamento e rotazione dei suoi due estremi) alle forze e
    % momenti ai suoi estremi. E' la formula standard della trave di
    % Eulero-Bernoulli con funzioni di forma cubiche. Il fattore E*I/le^3 dice
    % che piu' l'albero e' duro (E), grossa la sezione (I) e corto il pezzo
    % (le), piu' e' rigido. Gli ; vanno a capo di riga.
    ke = E*I/le^3*[12 6*le -12 6*le; 6*le 4*le^2 -6*le 2*le^2; -12 -6*le 12 -6*le; 6*le 2*le^2 -6*le 4*le^2];

    % me = matrice di MASSA "consistente" di UN pezzo (4x4). Dice come la massa
    % del pezzo e' distribuita sui 4 gdl. Il fattore rho*A*le/420 e' la massa
    % del pezzo divisa per 420 (numeri standard della trave: 156, 22, 54...).
    % "Consistente" vuol dire che usa le stesse funzioni di forma di ke
    % (piu' precisa di mettere la massa a pezzetti sui nodi).
    me = rho*A*le/420*[156 22*le 54 -13*le; 22*le 4*le^2 13*le -3*le^2; 54 13*le 156 -22*le; -13*le -3*le^2 -22*le 4*le^2];

    % K e M = matrici GLOBALI (202 x 202) di rigidezza e massa dell'intero
    % albero. All'inizio sono tutte zeri; si riempiono nel ciclo qui sotto.
    K = zeros(N); M = zeros(N);

    % ASSEMBLAGGIO: si mettono i pezzi uno dopo l'altro.
    % Il pezzo e usa i gdl da 2e-1 a 2e+2 (4 gdl): spostamento e rotazione del
    % nodo e, spostamento e rotazione del nodo e+1. Esempio: pezzo 1 -> gdl
    % 1,2,3,4 ; pezzo 2 -> gdl 3,4,5,6. Si vede che i gdl 3 e 4 (il nodo
    % condiviso) sono usati da entrambi: e' cosi' che pezzi vicini si
    % "tengono per mano". K(id,id) + ke SOMMA il pezzo al valore gia' presente.
    for e = 1:n
        id = 2*e-1:2*e+2;
        K(id,id) = K(id,id) + ke;  M(id,id) = M(id,id) + me;
    end

    % MOLLE DEI CUSCINETTI: due molle, una a -span/2 e una a +span/2.
    % Ciclo su queste due posizioni xb.
    %   min(abs(x - xb)) trova il nodo la cui posizione x e' piu' vicina a xb.
    %   [~,i] = ...   "~" ignora il valore minimo, tiene solo l'indice i del nodo.
    %   Lo spostamento verticale del nodo i e' il gdl numero 2*i-1 (il 2*i e'
    %   la rotazione). Aggiungere k a K(2i-1,2i-1) equivale ad attaccare una
    %   molla di rigidezza k tra quel nodo e il suolo.
    for xb = [-span/2 span/2]                       % molle dei cuscinetti
        [~,i] = min(abs(x - xb));  K(2*i-1,2*i-1) = K(2*i-1,2*i-1) + k;
    end

    % CALCOLO DELLE FREQUENZE PROPRIE.
    % Le vibrazioni libere soddisfano  K*u = w^2 * M*u  (w = pulsazione, rad/s).
    % Questo e' un problema agli AUTOVALORI generalizzato:
    %   eig(K,M)  restituisce gli autovalori, cioe' i valori w^2.
    %   abs(...)  evita che piccoli errori numerici diano un valore appena
    %             negativo (la radice darebbe un numero immaginario).
    %   sqrt(...) = w in rad/s.
    %   sort(...) li mette in ordine crescente (il piu' basso = 1o modo).
    %   /(2*pi)   converte rad/s in Hz.
    % L'albero e' libero (nessun vincolo), tenuto SOLO dalle due molle: quindi
    % i primi due modi sono "albero che rimbalza" e "albero che dondola", gli
    % stessi due del modello rigido, e il confronto 1-contro-1 ha senso. I modi
    % successivi sono le vere flessioni dell'albero e qui non servono.
    f_fe = sort(sqrt(abs(eig(K, M))))/(2*pi);
end
