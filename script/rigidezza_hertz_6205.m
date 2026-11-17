%% rigidezza_hertz_6205.m
% Rigidezza radiale del cuscinetto SKF 6205 dalla teoria del contatto di Hertz,
% in funzione del carico radiale, e confronto con il valore usato nel modello.
%
% Metodo (Harris & Kotzalas, "Rolling Bearing Analysis"; Hamrock & Brewe per
% le formule approssimate del contatto ellittico):
%  1) contatto sfera-pista interna e sfera-pista esterna: delta = c * Q^(2/3)
%  2) le due deformazioni si sommano -> costante del cuscinetto Kn [N/m^1.5]
%  3) distribuzione del carico sulle sfere (gioco nullo, integrale di
%     Sjovall Jr(0.5) = 0.2288):  Fr = Z * Kn * Jr * delta_r^1.5
%  4) rigidezza tangente k_r = dFr/d(delta_r) = 1.5 * Fr / delta_r
%
% Ipotesi: gioco radiale nullo, sfere e anelli in acciaio, conformita' delle
% gole f_i = 0.52 e f_o = 0.53 (valori tipici, non forniti da SKF).

clear; clc;
root = fileparts(fileparts(mfilename('fullpath')));
% Carico di esercizio, massa dell'albero e costante Kn adottati nel modello: letti dal file
% dei parametri (prima dell'11/11/2026 il carico 150 N e la massa 0,539 kg erano riscritti qui).
run(fullfile(root,'modello','params_modello_sano.m'));   % F_load, m_shaft, Kn_6205

%% Geometria (CWRU, drive-end 6205-2RS JEM SKF)
Z   = 9;                % numero di sfere
Dw  = 0.3126*25.4e-3;   % diametro sfera [m]      = 7.94 mm
dm  = 1.537*25.4e-3;    % diametro primitivo [m]  = 39.04 mm
fi  = 0.52;  fo = 0.53; % conformita' gola interna / esterna (r_gola / Dw)

%% Materiale
E = 208e9; nu = 0.3;
Ep = 2/((1-nu^2)/E + (1-nu^2)/E);     % modulo equivalente (Hamrock)

%% Costante di deformazione di un contatto: delta = c * Q^(2/3)
c_contatto = @(Rx,Ry) contatto(Rx,Ry,Ep);
c_i = c_contatto(1/(2/Dw + 2/(dm-Dw)), 1/(2/Dw - 1/(fi*Dw)));   % pista interna
c_o = c_contatto(1/(2/Dw - 2/(dm+Dw)), 1/(2/Dw - 1/(fo*Dw)));   % pista esterna
Kn  = (c_i + c_o)^(-3/2);                                        % [N/m^1.5]
Jr  = 0.2288;

%% Rigidezza in funzione del carico radiale
Fr      = logspace(0, 4, 200);                 % 1 N ... 10 kN
delta_r = (Fr./(Z*Kn*Jr)).^(2/3);              % spostamento radiale [m]
k_r     = 1.5*Fr./delta_r;                     % rigidezza tangente [N/m]

F_scelto = F_load;                             % carico di esercizio adottato [N] (150 N, regola SKF 0,01*C, D10)
k_mod   = interp1(Fr, k_r, F_scelto);          % rigidezza adottata nel modello
k_old   = 5e7;                                 % valore iniziale (senza fonte)
Fr_eq   = interp1(k_r, Fr, k_old);             % carico a cui corrispondeva
Fr_peso = m_shaft*9.81/2;                      % solo peso albero (140 mm, 0,539 kg), per cuscinetto

fprintf('Kn (costante del cuscinetto)    = %.3e N/m^1.5\n', Kn);
fprintf('   valore scritto in params_modello_sano.m: %.3e (differenza %+.3f %%)\n', Kn_6205, 100*(Kn_6205/Kn - 1));
fprintf('k_r con solo peso albero (%.1f N) = %.2e N/m\n', Fr_peso, interp1(Fr,k_r,Fr_peso));
fprintf('Valore adottato: Fr = %d N -> k_r = %.3e N/m\n', F_scelto, k_mod);
fprintf('Valore iniziale %.0e N/m  <=>  Fr = %.0f N, delta_r = %.2f um\n', k_old, Fr_eq, interp1(Fr,delta_r,Fr_eq)*1e6);
for F = [100 500 1000 2000]
    fprintf('  Fr = %5d N -> k_r = %.2e N/m, delta_r = %5.2f um\n', F, interp1(Fr,k_r,F), interp1(Fr,delta_r,F)*1e6);
end

%% Smorzamento: stima di letteratura c = (0.25...2.5)e-5 s * k  (Friswell et al. 2010)
fprintf('\nSmorzamento stimato per k = %.3g N/m: %.0f ... %.0f N*s/m (modello: 500)\n', ...
        k_mod, 0.25e-5*k_mod, 2.5e-5*k_mod);

%% Grafico
fig = figure('Color','w','Position',[100 100 800 450]);
loglog(Fr, k_r, 'b', 'LineWidth', 1.5); hold on; grid on;
yline(k_mod, 'r--', sprintf('valore adottato: %.2f·10^7 N/m (%d N)', k_mod/1e7, F_scelto), 'LabelHorizontalAlignment','left');
xline(Fr_peso, 'k:', 'solo peso albero', 'LabelVerticalAlignment','bottom');
plot(F_scelto, k_mod, 'ro', 'MarkerFaceColor','r');
xline(F_scelto, 'r:', sprintf('carico di esercizio %d N (0,01·C)', F_scelto), 'LabelVerticalAlignment','top');
xlabel('Carico radiale sul cuscinetto F_r [N]'); ylabel('Rigidezza radiale k_r [N/m]');
title('SKF 6205: rigidezza radiale di Hertz in funzione del carico (gioco nullo)');
exportgraphics(fig, fullfile(root,'report','figure','rigidezza_hertz_6205.png'), 'Resolution', 150);
fprintf('Figura salvata in report/figure/rigidezza_hertz_6205.png\n');

%% Funzione locale: contatto ellittico (Hamrock & Brewe), delta = c * Q^(2/3)
function c = contatto(Rx, Ry, Ep)
    R  = 1/(1/Rx + 1/Ry);
    k  = 1.0339*(Ry/Rx)^0.636;          % rapporto degli assi dell'ellisse
    xi = 1.0003 + 0.5968*Rx/Ry;         % integrale ellittico di 2a specie (approx.)
    F  = 1.5277 + 0.6023*log(Ry/Rx);    % integrale ellittico di 1a specie (approx.)
    c  = F*((9/(2*xi*R))*(1/(pi*k*Ep))^2)^(1/3);
end
