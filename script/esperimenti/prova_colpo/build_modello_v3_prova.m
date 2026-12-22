%% build_modello_v3_prova.m
% COPIA DI PROVA di build_modello_v3.m (prova del colpo, note tecniche Fase 6 §8.13, 17/12/2026).
% Unica differenza: Q_loss puo' essere limitato a Q_max (variante A) con P.clip_Q = 1
% (quinto ingresso del blocco Hertz). Con P.clip_Q = 0 il modello e' identico a modello_v3.
% Il modello ufficiale modello_v3.slx NON viene toccato.
%
% --- intestazione originale ---
% Genera da zero modello_v3.slx (risimulazione, decisioni D78-D86).
%
% STRUTTURA MECCANICA: identica a modello_sano.slx (Fase 1), ma ogni parametro e' un campo
% della struttura P (parametri_v3.m), passata con setVariable('P', P):
%
%   World --RT_housA--> Montaggio A (Cartesian Joint: k_p, c_p in x,y,z) --> SUPPORTO A (m_h)
%                                  --> Bushing A (cuscinetto, k_rad, c_rad) --RT_jA--> ALBERO
%   (lato B uguale e simmetrico; motore su Rz del Bushing A; carico F_ext verso -y al centro;
%    massa di sbilanciamento; gravita')
%
% DIFETTO (D81): non piu' una forza imposta (D28) ma il CARICO DI HERTZ della sfera che
% attraversa lo sfaldamento, calcolato a ogni passo dalla posizione vera del perno rispetto
% al supporto:
%     delta  = delta_b0 + (u - u_stat)        avvicinamento elastico della sfera a ore 6 [m]
%              u = y_supporto - y_perno         (compressione del cuscinetto, dal sensore)
%     Q_lin  = Q_max*(1 + 1.5*(delta - delta_b0)/delta_b0)   parte di quella sfera gia' contenuta
%              nel Bushing lineare (tangente di Hertz in delta_b0; k_sfera = 1,5*Q_max/delta_b0)
%     phi    = 1 - ( max(delta - h,0)/delta )^1.5             frazione di carico persa (Hertz)
%     Q_loss = Q_lin*phi                                       carico che la sfera perde [N]
%   Cosi' Q_loss non supera mai la parte di quella sfera presente nel cuscinetto lineare e, con la
%   sfera del tutto scarica, il cuscinetto resta con la rigidezza delle altre sfere
%   (k_rad - k_sfera, positiva: k_sfera/k_rad = Q_max/F_load = 0,486). La prima versione
%   (Q_loss = Kn*(delta^1.5 - max(delta-h,0)^1.5)) toglieva la forza NON lineare della sfera a
%   un avvicinamento maggiore e arrivava a 3,4*Q_max: scartata il 03/12 (note tecniche Fase 6 §2).
%   h(t) = "vuoto" che lo sfaldamento lascia sotto la sfera in quell'istante (profilo
%   geometrico calcolato prima da script/comuni/profilo_difetto.m e letto da From Workspace h_tab).
%   Q_loss e' una forza INTERNA al cuscinetto: +Q_loss (verso l'alto) sul supporto A, perche'
%   la sfera smette di spingerlo in basso; -Q_loss sul perno A, che resta meno sostenuto.
%   Entrata (scarico), eventuale appoggio sul fondo e uscita (ricarico, urto contro il bordo)
%   nascono dalla geometria e dalla dinamica del sistema, non da una forma scelta a mano.
%
% USCITE (To Workspace, al passo del solutore P.Ts_out = 5 us, D74): acc_x, acc_y del supporto
% A (accelerometro), u_rel (= y_perno - y_supporto), Q_loss (verifica).
%
% Uso in copia: setup_progetto; addpath('script/esperimenti/prova_colpo'); build_modello_v3_prova

P   = parametri_v3;                                   %#ok<NASGU> serve solo per aprire il modello
h_tab = [0 0; 1 0];                                   %#ok<NASGU> nessun difetto (default)
mdl     = 'modello_v3_prova';
dir_mod = fileparts(mfilename('fullpath'));
f_slx   = fullfile(dir_mod, [mdl '.slx']);

if bdIsLoaded(mdl), close_system(mdl,0); end
if exist(f_slx,'file'), delete(f_slx); end
new_system(mdl);
load_system('sm_lib'); load_system('nesl_utility');

blk  = @(name) [mdl '/' name];
addb = @(src,name,pos) add_block(src, blk(name), 'Position', pos);
ph   = @(name) get_param(blk(name),'PortHandles');
c    = @(p1,p2) add_line(mdl,p1,p2,'autorouting','smart');

%% --- Infrastruttura -----------------------------------------------------------
addb('sm_lib/Frames and Transforms/World Frame',      'World',        [ 40 300  80 340]);
addb('nesl_utility/Solver Configuration',             'Solver Config',[ 40 400 100 440]);
addb('sm_lib/Utilities/Mechanism Configuration',      'Mech Config',  [ 40 200 100 240]);
set_param(blk('Mech Config'),'UniformGravity','Constant','GravityVector','P.g_vec');

%% --- Supporti con massa su molle verso il telaio (D16-D18) ---------------------
addb('sm_lib/Frames and Transforms/Rigid Transform','RT_housA',[160 150 200 190]);
addb('sm_lib/Frames and Transforms/Rigid Transform','RT_housB',[160 450 200 490]);
set_param(blk('RT_housA'),'TranslationMethod','Cartesian','TranslationCartesianOffset','[0 0 -P.L_span/2]');
set_param(blk('RT_housB'),'TranslationMethod','Cartesian','TranslationCartesianOffset','[0 0  P.L_span/2]');
for lato = {'A','B'}
    J = ['Montaggio ' lato{1}];  H = ['Supporto ' lato{1}];
    addb('sm_lib/Joints/Cartesian Joint', J, [200 150 250 200]);
    if lato{1} == 'A', kk = 'P.k_pA'; cc = 'P.c_pA'; else, kk = 'P.k_p'; cc = 'P.c_p'; end   % D85
    for ax = {'Px','Py','Pz'}
        set_param(blk(J),[ax{1} 'SpringStiffness'],kk,[ax{1} 'DampingCoefficient'],cc);
    end
    addb('sm_lib/Body Elements/Brick Solid', H, [240 250 290 300]);
    set_param(blk(H),'BrickDimensions','P.L_hous','InertiaType','CalculateFromGeometry', ...
        'BasedOnType','Mass','Mass','P.m_h','GraphicDiffuseColor','[0.35 0.45 0.6]');
end

%% --- Cuscinetti: Bushing Joint (D05, D11, D12) ----------------------------------
addb('sm_lib/Joints/Bushing Joint','Bushing A (DE)',[280 140 340 200]);
addb('sm_lib/Joints/Bushing Joint','Bushing B',     [280 440 340 500]);
for b = {'Bushing A (DE)','Bushing B'}
    B = blk(b{1});
    if b{1}(end) == 'B', kk = 'P.k_rad_B'; cc = 'P.c_rad_B'; else, kk = 'P.k_rad'; cc = 'P.c_rad'; end
    for ax = {'Px','Py'}
        set_param(B,[ax{1} 'SpringStiffness'],kk,[ax{1} 'DampingCoefficient'],cc);
    end
    set_param(B,'PzSpringStiffness','P.k_ax','PzDampingCoefficient','P.c_ax');
end
% Cuscinetto di sostegno C al centro dell'albero, verso il telaio (solo cfg 1, D85; con cfg 0
% k_C = c_C = 0 e il giunto non trasmette forze)
addb('sm_lib/Joints/Bushing Joint','Bushing C (sostegno)',[280 300 340 360]);
for ax = {'Px','Py'}
    set_param(blk('Bushing C (sostegno)'),[ax{1} 'SpringStiffness'],'P.k_C',[ax{1} 'DampingCoefficient'],'P.c_C');
end
% Carico sul supporto A (solo cfg 1): verso +y, spinge l'anello esterno contro l'albero
addb('sm_lib/Forces and Torques/External Force and Torque','Carico sul supporto A',[160 220 220 270]);
set_param(blk('Carico sul supporto A'),'EnableForceY','on','ForceResolutionFrame','World');
addb('simulink/Sources/Constant','F_house',[60 230 100 250]);  set_param(blk('F_house'),'Value','P.F_house');
addb('nesl_utility/Simulink-PS Converter','S-PS carico supporto',[110 225 140 255]);
set_param(blk('S-PS carico supporto'),'Unit','N');
set_param(blk('Bushing A (DE)'),'RzMotionActuationMode','InputMotion','RzTorqueActuationMode','ComputedTorque');

%% --- Albero, sbilanciamento, carico ----------------------------------------------
addb('sm_lib/Frames and Transforms/Rigid Transform','RT_jA',[420 150 460 190]);
addb('sm_lib/Frames and Transforms/Rigid Transform','RT_jB',[420 450 460 490]);
set_param(blk('RT_jA'),'TranslationMethod','Cartesian','TranslationCartesianOffset','[0 0 -P.L_span/2]');
set_param(blk('RT_jB'),'TranslationMethod','Cartesian','TranslationCartesianOffset','[0 0  P.L_span/2]');
addb('sm_lib/Body Elements/Cylindrical Solid','Albero',[560 290 620 350]);
set_param(blk('Albero'),'CylinderRadius','P.D_shaft/2','CylinderLength','P.L_shaft', ...
    'InertiaType','CalculateFromGeometry','BasedOnType','Density','Density','P.rho_shaft');
addb('sm_lib/Frames and Transforms/Rigid Transform','RT_unb',[560 400 600 440]);
set_param(blk('RT_unb'),'TranslationMethod','Cartesian','TranslationCartesianOffset','[P.r_unb 0 0]');
addb('sm_lib/Body Elements/Inertia','Massa sbilanciamento',[660 395 720 445]);
set_param(blk('Massa sbilanciamento'),'InertiaType','PointMass','Mass','P.m_unb');
addb('sm_lib/Forces and Torques/External Force and Torque','Carico radiale',[660 300 720 360]);
set_param(blk('Carico radiale'),'EnableForceY','on','ForceResolutionFrame','World');
addb('simulink/Sources/Constant','-F_ext',[480 230 530 250]);
set_param(blk('-F_ext'),'Value','-P.F_ext');
addb('nesl_utility/Simulink-PS Converter','S-PS carico',[560 225 590 255]);
set_param(blk('S-PS carico'),'Unit','N');

%% --- Motore: angolo = omega*t ----------------------------------------------------
addb('simulink/Sources/Ramp',     'theta = omega*t',[ 60  40 100  70]);
addb('simulink/Sources/Constant', 'omega',          [ 60  85 100 105]);
addb('simulink/Sources/Constant', 'alpha = 0',      [ 60 120 100 140]);
set_param(blk('theta = omega*t'),'Slope','P.omega','Start','0','InitialOutput','0');
set_param(blk('omega'),'Value','P.omega');
set_param(blk('alpha = 0'),'Value','0');
addb('nesl_utility/Simulink-PS Converter','S-PS motore',[160 60 200 120]);
set_param(blk('S-PS motore'),'Unit','rad','FilteringAndDerivatives','provide','UdotUserProvided','2');

%% --- Accelerometro sul supporto A (D19) ------------------------------------------
addb('sm_lib/Frames and Transforms/Transform Sensor','Accelerometro A',[420 40 480 110]);
set_param(blk('Accelerometro A'),'MeasurementFrame','World','SenseXDDot','on','SenseYDDot','on');
addb('nesl_utility/PS-Simulink Converter','PS-S ax',[540 40 570 60]);
addb('nesl_utility/PS-Simulink Converter','PS-S ay',[540 80 570 100]);
set_param(blk('PS-S ax'),'Unit','m/s^2');  set_param(blk('PS-S ay'),'Unit','m/s^2');

%% --- Sensore di posizione relativa perno A - supporto A (per il difetto) -----------
addb('sm_lib/Frames and Transforms/Transform Sensor','Posizione perno A',[420 560 480 620]);
set_param(blk('Posizione perno A'),'MeasurementFrame','World','SenseY','on');
addb('nesl_utility/PS-Simulink Converter','PS-S u_rel',[540 580 570 600]);
set_param(blk('PS-S u_rel'),'Unit','m');

%% --- Difetto: carico di Hertz perso dalla sfera nello sfaldamento (D81) -------------
addb('simulink/Sources/From Workspace','h(t)',[540 640 620 670]);
set_param(blk('h(t)'),'VariableName','h_tab','Interpolate','on', ...
    'OutputAfterFinalValue','Setting to zero','SampleTime','0');
addb('simulink/Math Operations/Gain','-1 (compressione)',[620 580 650 600]);
set_param(blk('-1 (compressione)'),'Gain','-1');                       % u = y_supporto - y_perno
addb('simulink/Math Operations/Bias','delta',[680 580 710 600]);
set_param(blk('delta'),'Bias','P.delta_b0 - P.u_stat');                % delta = delta_b0 + (u - u_stat)
addb('simulink/Sources/Constant','Q_max',[680 650 710 670]);       set_param(blk('Q_max'),'Value','P.Q_max');
addb('simulink/Sources/Constant','delta_b0',[680 690 710 710]);    set_param(blk('delta_b0'),'Value','P.delta_b0');
addb('simulink/Signal Routing/Mux','Mux difetto',[740 575 745 720]);  set_param(blk('Mux difetto'),'Inputs','5');
addb('simulink/Sources/Constant','clip_Q',[680 730 710 750]);    set_param(blk('clip_Q'),'Value','P.clip_Q');
addb('simulink/User-Defined Functions/Fcn','Hertz',[780 610 880 640]);
% u(1) = delta, u(2) = h, u(3) = Q_max, u(4) = delta_b0  ->  Q_loss = Q_lin*phi  [N]
E_ = '((1+1.5*(u(1)-u(4))/u(4))>0)*(1+1.5*(u(1)-u(4))/u(4))*u(3)*(1 - (((u(1)-u(2))>0)*(u(1)-u(2))/(u(1)+(u(1)<=0)))^1.5)';
% variante A: Q_loss = min(E, Q_max) se u(5) = 1  ->  E - u(5)*(E > Q_max)*(E - Q_max)
set_param(blk('Hertz'),'Expr', ['(' E_ ') - u(5)*((' E_ ')>u(3))*((' E_ ') - u(3))']);
addb('simulink/Math Operations/Gain','Kn',[900 610 930 640]);
set_param(blk('Kn'),'Gain','1');                                        % (nome storico del blocco) -> Q_loss [N]
addb('simulink/Math Operations/Gain','-1 (perno)',[950 660 980 690]);  set_param(blk('-1 (perno)'),'Gain','-1');
addb('nesl_utility/Simulink-PS Converter','S-PS difetto supporto',[1000 600 1030 630]);
addb('nesl_utility/Simulink-PS Converter','S-PS difetto perno',   [1000 660 1030 690]);
set_param(blk('S-PS difetto supporto'),'Unit','N');  set_param(blk('S-PS difetto perno'),'Unit','N');
addb('sm_lib/Forces and Torques/External Force and Torque','Difetto su supporto A',[1060 590 1120 640]);
addb('sm_lib/Forces and Torques/External Force and Torque','Difetto su perno A',   [1060 650 1120 700]);
for b = {'Difetto su supporto A','Difetto su perno A'}
    set_param(blk(b{1}),'EnableForceY','on','ForceResolutionFrame','World');
end

%% --- Uscite (al passo del solutore, D74) ---------------------------------------------
uscite = {'acc_x','acc_y','u_rel','Q_loss'};
for k = 1:numel(uscite)
    addb('simulink/Sinks/To Workspace', uscite{k}, [1150 40+60*k 1210 70+60*k]);
    set_param(blk(uscite{k}),'VariableName',uscite{k},'SaveFormat','Array','SampleTime','P.Ts_out');
end

%% --- Collegamenti meccanici ---------------------------------------------------------
W = ph('World');
c(W.RConn(1), ph('Solver Config').RConn(1));
c(W.RConn(1), ph('Mech Config').RConn(1));
c(W.RConn(1), ph('RT_housA').LConn(1));
c(W.RConn(1), ph('RT_housB').LConn(1));
c(W.RConn(1), ph('Accelerometro A').LConn(1));
BA = ph('Bushing A (DE)'); BB = ph('Bushing B');
for lato = {'A','B'}
    MJ = ph(['Montaggio ' lato{1}]);
    c(ph(['RT_hous' lato{1}]).RConn(1), MJ.LConn(1));
    c(MJ.RConn(1), ph(['Supporto ' lato{1}]).RConn(1));
end
c(ph('Montaggio A').RConn(1), BA.LConn(1));
c(W.RConn(1), ph('Bushing C (sostegno)').LConn(1));                 % base di C = telaio (centro dell'albero)
add_line(mdl, ph('F_house').Outport(1), ph('S-PS carico supporto').Inport(1),'autorouting','smart');
c(ph('S-PS carico supporto').RConn(1), ph('Carico sul supporto A').LConn(1));
c(ph('Carico sul supporto A').RConn(1), ph('Montaggio A').RConn(1));
c(ph('Montaggio B').RConn(1), BB.LConn(1));
c(BA.RConn(1), ph('RT_jA').RConn(1));
c(BB.RConn(1), ph('RT_jB').RConn(1));
S = ph('Albero');
c(ph('RT_jA').LConn(1), S.RConn(1));
c(ph('RT_jB').LConn(1), S.RConn(1));
c(ph('RT_unb').LConn(1), S.RConn(1));
c(ph('Bushing C (sostegno)').RConn(1), S.RConn(1));                 % follower di C = centro dell'albero
c(ph('RT_unb').RConn(1), ph('Massa sbilanciamento').RConn(1));
c(ph('Carico radiale').RConn(1), S.RConn(1));
c(ph('S-PS carico').RConn(1), ph('Carico radiale').LConn(1));
add_line(mdl, ph('-F_ext').Outport(1), ph('S-PS carico').Inport(1),'autorouting','smart');
c(ph('Accelerometro A').RConn(1), ph('Montaggio A').RConn(1));
c(ph('S-PS motore').RConn(1), BA.LConn(2));
SP = ph('S-PS motore');
add_line(mdl, ph('theta = omega*t').Outport(1), SP.Inport(1),'autorouting','smart');
add_line(mdl, ph('omega').Outport(1),           SP.Inport(2),'autorouting','smart');
add_line(mdl, ph('alpha = 0').Outport(1),       SP.Inport(3),'autorouting','smart');

% sensore di posizione: base = supporto A, follower = perno A (frame del cuscinetto A)
PS_ = ph('Posizione perno A');
c(PS_.LConn(1), ph('Montaggio A').RConn(1));
c(PS_.RConn(1), ph('RT_jA').RConn(1));
c(PS_.RConn(2), ph('PS-S u_rel').LConn(1));

% catena del difetto
add_line(mdl, ph('PS-S u_rel').Outport(1), ph('-1 (compressione)').Inport(1),'autorouting','smart');
add_line(mdl, ph('-1 (compressione)').Outport(1), ph('delta').Inport(1),'autorouting','smart');
add_line(mdl, ph('delta').Outport(1), ph('Mux difetto').Inport(1),'autorouting','smart');
add_line(mdl, ph('h(t)').Outport(1),  ph('Mux difetto').Inport(2),'autorouting','smart');
add_line(mdl, ph('Q_max').Outport(1),    ph('Mux difetto').Inport(3),'autorouting','smart');
add_line(mdl, ph('delta_b0').Outport(1), ph('Mux difetto').Inport(4),'autorouting','smart');
add_line(mdl, ph('clip_Q').Outport(1),   ph('Mux difetto').Inport(5),'autorouting','smart');
add_line(mdl, ph('Mux difetto').Outport(1), ph('Hertz').Inport(1),'autorouting','smart');
add_line(mdl, ph('Hertz').Outport(1), ph('Kn').Inport(1),'autorouting','smart');
add_line(mdl, ph('Kn').Outport(1), ph('S-PS difetto supporto').Inport(1),'autorouting','smart');
add_line(mdl, ph('Kn').Outport(1), ph('-1 (perno)').Inport(1),'autorouting','smart');
add_line(mdl, ph('-1 (perno)').Outport(1), ph('S-PS difetto perno').Inport(1),'autorouting','smart');
c(ph('S-PS difetto supporto').RConn(1), ph('Difetto su supporto A').LConn(1));
c(ph('S-PS difetto perno').RConn(1),    ph('Difetto su perno A').LConn(1));
c(ph('Difetto su supporto A').RConn(1), ph('Montaggio A').RConn(1));
c(ph('Difetto su perno A').RConn(1),    ph('RT_jA').RConn(1));

% uscite
TS = ph('Accelerometro A');
c(TS.RConn(2), ph('PS-S ax').LConn(1));
c(TS.RConn(3), ph('PS-S ay').LConn(1));
add_line(mdl, ph('PS-S ax').Outport(1), ph('acc_x').Inport(1),'autorouting','smart');
add_line(mdl, ph('PS-S ay').Outport(1), ph('acc_y').Inport(1),'autorouting','smart');
add_line(mdl, ph('PS-S u_rel').Outport(1), ph('u_rel').Inport(1),'autorouting','smart');
add_line(mdl, ph('Kn').Outport(1), ph('Q_loss').Inport(1),'autorouting','smart');

%% --- Solutore (D37) e salvataggio ---------------------------------------------------
set_param(mdl, 'StopTime','P.T_sim', 'SolverType','Fixed-step', 'Solver','ode4', 'FixedStep','P.h');
set_param(mdl, 'ReturnWorkspaceOutputs','on');
save_system(mdl, f_slx);
close_system(mdl, 0);
fprintf('Creato %s\n', f_slx);
