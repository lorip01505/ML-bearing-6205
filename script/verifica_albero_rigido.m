%% verifica_albero_rigido.m
% Verifica dell'ipotesi di ALBERO RIGIDO usata in modello_sano.slx.
%
% Idea: si confrontano le frequenze proprie di due modelli dello stesso albero
% appoggiato sui due cuscinetti (molle radiali k_rad):
%   1) albero RIGIDO (come nel modello Simscape): 2 modi, traslazione e beccheggio
%   2) albero FLESSIBILE: trave di Eulero-Bernoulli a elementi finiti (100 elementi,
%      matrici di massa consistenti) con le stesse molle nei punti dei cuscinetti
% Se le prime frequenze coincidono entro pochi %, l'albero si comporta da rigido
% nella banda che interessa e l'ipotesi e' giustificata.
%
% Criterio adottato: errore del modello rigido < 5 % sui primi due modi.
% Risultato (27/09/2026): con L = 250 mm, interasse 200 mm l'errore e' 37 %
% (ipotesi NON valida); con L = 140 mm, interasse 100 mm l'errore e' ~4 % -> adottato.

clear; clc;
root = fileparts(fileparts(mfilename('fullpath')));
run(fullfile(root,'modello','params_modello_sano.m'));   % k_rad, D_shaft, rho_shaft, E

E_acc = 208e9;                         % modulo di Young acciaio [Pa]
geom  = [0.250 0.200;                  % [L_shaft L_span] configurazione iniziale
         0.200 0.150;
         0.160 0.120;
         0.140 0.100;                  % <- configurazione adottata
         0.120 0.090];

fprintf('k_rad = %.3g N/m, D = %.0f mm\n\n', k_rad, D_shaft*1e3);
fprintf('%8s %8s | %9s %9s | %9s %9s | %8s %8s\n','L [mm]','span','rig. tr.','rig. bec.','FE 1','FE 2','err 1','err 2');
R = zeros(size(geom,1),6);
for g = 1:size(geom,1)
    L = geom(g,1); s = geom(g,2);
    [f_r, f_fe] = modi(L, s, D_shaft, rho_shaft, E_acc, k_rad);
    e1 = (f_fe(1)-f_r(1))/f_r(1)*100;  e2 = (f_fe(2)-f_r(2))/f_r(2)*100;
    R(g,:) = [f_r f_fe(1:2)' e1 e2];
    fprintf('%8.0f %8.0f | %9.0f %9.0f | %9.0f %9.0f | %7.1f%% %7.1f%%\n', L*1e3, s*1e3, f_r, f_fe(1:2), e1, e2);
end

%% Grafico: errore del modello rigido sul primo modo
fig = figure('Color','w','Position',[100 100 750 420]);
bar(categorical(compose('%.0f / %.0f mm', geom*1e3)), abs(R(:,5))); hold on; grid on;
yline(5,'r--','soglia 5 %');
ylabel('Errore del modello rigido sul 1° modo [%]'); xlabel('Lunghezza albero / interasse cuscinetti');
title('Validità dell''ipotesi di albero rigido (trave FE su molle vs corpo rigido)');
exportgraphics(fig, fullfile(root,'report','figure','verifica_albero_rigido.png'), 'Resolution', 150);
save(fullfile(root,'dati','verifica_albero_rigido.mat'), 'geom', 'R', 'k_rad', 'D_shaft');
fprintf('\nSalvati report/figure/verifica_albero_rigido.png e dati/verifica_albero_rigido.mat\n');

%% ---------------------------------------------------------------------------
function [f_rig, f_fe] = modi(L, span, D, rho, E, k)
    A = pi*D^2/4;  I = pi*D^4/64;  m = rho*A*L;
    % --- albero rigido: traslazione e beccheggio
    J = m*(L^2/12 + D^2/16);
    f_rig = [sqrt(2*k/m), sqrt(2*k*(span/2)^2/J)]/(2*pi);
    % --- albero flessibile: trave FE (2 gdl per nodo: spostamento, rotazione)
    n = 100; le = L/n; x = linspace(-L/2, L/2, n+1); N = 2*(n+1);
    ke = E*I/le^3*[12 6*le -12 6*le; 6*le 4*le^2 -6*le 2*le^2; -12 -6*le 12 -6*le; 6*le 2*le^2 -6*le 4*le^2];
    me = rho*A*le/420*[156 22*le 54 -13*le; 22*le 4*le^2 13*le -3*le^2; 54 13*le 156 -22*le; -13*le -3*le^2 -22*le 4*le^2];
    K = zeros(N); M = zeros(N);
    for e = 1:n
        id = 2*e-1:2*e+2;
        K(id,id) = K(id,id) + ke;  M(id,id) = M(id,id) + me;
    end
    for xb = [-span/2 span/2]                       % molle dei cuscinetti
        [~,i] = min(abs(x - xb));  K(2*i-1,2*i-1) = K(2*i-1,2*i-1) + k;
    end
    f_fe = sort(sqrt(abs(eig(K, M))))/(2*pi);
end
