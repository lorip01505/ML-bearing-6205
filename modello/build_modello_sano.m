%% build_modello_sano.m
% Genera da zero modello_sano.slx (Fase 1 - sistema rotante sano).
%
% Topologia (asse albero = z):
%
%   World --RT_housA--> Montaggio A (Cartesian Joint: molla k_p + smorz. c_p in x,y,z) --> SUPPORTO A (massa m_h)
%                                  --> Bushing A (cuscinetto, lato motore DE) --RT_jA--> ALBERO
%   (lato B uguale e simmetrico)
%                          Bushing A: Rz con velocita' imposta (= motore)
%                          ALBERO: +--RT_unb--> massa di sbilanciamento
%                                  +--> Carico radiale (F_ext costante, -y)
%   Transform Sensor: World -> SUPPORTO A  (acc. radiali x'', y'' = accelerometro sulla carcassa)
%
% - I due Bushing Joint hanno rigidezza/smorzamento radiale (Px, Py) e assiale (Pz);
%   le rotazioni Rx, Ry sono libere (il ribaltamento e' contrastato dalle molle
%   radiali dei due supporti), Rz e' la rotazione dell'albero.
% - I supporti possono solo traslare (Cartesian Joint: niente rotazioni), come
%   un supporto imbullonato: massa m_h su molle k_p (decisioni D16-D18).
% - Motore: moto imposto su Rz del Bushing A (angolo = omega*t), coppia calcolata.
% - Il cuscinetto A e' quello su cui in Fase 2 si applichera' il guasto (come il
%   drive-end del dataset CWRU), quindi il sensore e' su A.
%
% Uso:  >> setup_progetto          (una volta per sessione MATLAB)
%       >> build_modello_sano      (crea e salva modello/modello_sano.slx)

params_modello_sano;
mdl     = 'modello_sano';
dir_mod = fileparts(mfilename('fullpath'));      % cartella modello/
f_slx   = fullfile(dir_mod, [mdl '.slx']);

if bdIsLoaded(mdl), close_system(mdl,0); end
if exist(f_slx,'file'), delete(f_slx); end
new_system(mdl);
load_system('sm_lib'); load_system('nesl_utility');

%% Helper
blk  = @(name) [mdl '/' name];
addb = @(src,name,pos) add_block(src, blk(name), 'Position', pos);
ph   = @(name) get_param(blk(name),'PortHandles');

%% --- Blocchi infrastruttura -------------------------------------------------
addb('sm_lib/Frames and Transforms/World Frame',      'World',        [ 40 300  80 340]);
addb('nesl_utility/Solver Configuration',             'Solver Config',[ 40 400 100 440]);
addb('sm_lib/Utilities/Mechanism Configuration',      'Mech Config',  [ 40 200 100 240]);
set_param(blk('Mech Config'),'UniformGravity','Constant','GravityVector','g_vec');

%% --- Supporti (housing) con massa, montati su molle verso il telaio ----------
addb('sm_lib/Frames and Transforms/Rigid Transform','RT_housA',[160 150 200 190]);
addb('sm_lib/Frames and Transforms/Rigid Transform','RT_housB',[160 450 200 490]);
set_param(blk('RT_housA'),'TranslationMethod','Cartesian','TranslationCartesianOffset','[0 0 -L_span/2]');
set_param(blk('RT_housB'),'TranslationMethod','Cartesian','TranslationCartesianOffset','[0 0  L_span/2]');
for lato = {'A','B'}
    J = ['Montaggio ' lato{1}];  H = ['Supporto ' lato{1}];
    addb('sm_lib/Joints/Cartesian Joint', J, [200 150 250 200]);
    for ax = {'Px','Py','Pz'}
        set_param(blk(J),[ax{1} 'SpringStiffness'],'k_p',[ax{1} 'DampingCoefficient'],'c_p');
    end
    addb('sm_lib/Body Elements/Brick Solid', H, [240 250 290 300]);
    set_param(blk(H),'BrickDimensions','L_hous','InertiaType','CalculateFromGeometry', ...
        'BasedOnType','Mass','Mass','m_h','GraphicDiffuseColor','[0.35 0.45 0.6]');
end

%% --- Cuscinetti: Bushing Joint ---------------------------------------------
addb('sm_lib/Joints/Bushing Joint','Bushing A (DE)',[280 140 340 200]);
addb('sm_lib/Joints/Bushing Joint','Bushing B',     [280 440 340 500]);
for b = {'Bushing A (DE)','Bushing B'}
    B = blk(b{1});
    for ax = {'Px','Py'}
        set_param(B,[ax{1} 'SpringStiffness'],'k_rad',[ax{1} 'DampingCoefficient'],'c_rad');
    end
    set_param(B,'PzSpringStiffness','k_ax','PzDampingCoefficient','c_ax');
end
% Motore: velocita' imposta sulla rotazione Rz del cuscinetto A
set_param(blk('Bushing A (DE)'),'RzMotionActuationMode','InputMotion', ...
                                'RzTorqueActuationMode','ComputedTorque');

%% --- Albero -----------------------------------------------------------------
addb('sm_lib/Frames and Transforms/Rigid Transform','RT_jA',[420 150 460 190]);
addb('sm_lib/Frames and Transforms/Rigid Transform','RT_jB',[420 450 460 490]);
set_param(blk('RT_jA'),'TranslationMethod','Cartesian','TranslationCartesianOffset','[0 0 -L_span/2]');
set_param(blk('RT_jB'),'TranslationMethod','Cartesian','TranslationCartesianOffset','[0 0  L_span/2]');

addb('sm_lib/Body Elements/Cylindrical Solid','Albero',[560 290 620 350]);
set_param(blk('Albero'),'CylinderRadius','D_shaft/2','CylinderLength','L_shaft', ...
    'InertiaType','CalculateFromGeometry','BasedOnType','Density','Density','rho_shaft', ...
    'GraphicDiffuseColor','[0.6 0.6 0.65]');

%% --- Sbilanciamento residuo -------------------------------------------------
addb('sm_lib/Frames and Transforms/Rigid Transform','RT_unb',[560 400 600 440]);
set_param(blk('RT_unb'),'TranslationMethod','Cartesian','TranslationCartesianOffset','[r_unb 0 0]');
addb('sm_lib/Body Elements/Inertia','Massa sbilanciamento',[660 395 720 445]);
set_param(blk('Massa sbilanciamento'),'InertiaType','PointMass','Mass','m_unb');

%% --- Carico radiale di esercizio (costante, verso -y, nel frame World) ------
% Rappresenta il carico di esercizio (giunto, rotore, ecc.): insieme al peso
% dell'albero da' F_load = 150 N su ciascun cuscinetto (scelta documentata in
% report/documentazione/cuscinetto_SKF6205.md, par. 2.4).
addb('sm_lib/Forces and Torques/External Force and Torque','Carico radiale',[660 300 720 360]);
set_param(blk('Carico radiale'),'EnableForceY','on','ForceResolutionFrame','World');
addb('simulink/Sources/Constant','-F_ext',[480 230 530 250]);
set_param(blk('-F_ext'),'Value','-F_ext');
addb('nesl_utility/Simulink-PS Converter','S-PS carico',[560 225 590 255]);
set_param(blk('S-PS carico'),'Unit','N');

%% --- Motore: angolo = omega*t, con derivate fornite esplicitamente ----------
addb('simulink/Sources/Ramp',     'theta = omega*t',[ 60  40 100  70]);
addb('simulink/Sources/Constant', 'omega',          [ 60  85 100 105]);
addb('simulink/Sources/Constant', 'alpha = 0',      [ 60 120 100 140]);
set_param(blk('theta = omega*t'),'Slope','omega','Start','0','InitialOutput','0');
set_param(blk('omega'),'Value','omega');
set_param(blk('alpha = 0'),'Value','0');
addb('nesl_utility/Simulink-PS Converter','S-PS motore',[160 60 200 120]);
set_param(blk('S-PS motore'),'Unit','rad','FilteringAndDerivatives','provide','UdotUserProvided','2');

%% --- Sensore: accelerazione radiale del supporto A (carcassa) --------------
addb('sm_lib/Frames and Transforms/Transform Sensor','Accelerometro A',[420 40 480 110]);
set_param(blk('Accelerometro A'),'MeasurementFrame','World','SenseXDDot','on','SenseYDDot','on');
addb('nesl_utility/PS-Simulink Converter','PS-S ax',[540 40 570 60]);
addb('nesl_utility/PS-Simulink Converter','PS-S ay',[540 80 570 100]);
set_param(blk('PS-S ax'),'Unit','m/s^2'); set_param(blk('PS-S ay'),'Unit','m/s^2');
addb('simulink/Sinks/To Workspace','acc_x',[640 35 700 65]);
addb('simulink/Sinks/To Workspace','acc_y',[640 75 700 105]);
for v = {'acc_x','acc_y'}
    set_param(blk(v{1}),'VariableName',v{1},'SaveFormat','Timeseries','SampleTime','Ts');
end
addb('simulink/Signal Routing/Mux','Mux',[610 120 615 160]); set_param(blk('Mux'),'Inputs','2');
addb('simulink/Sinks/Scope','Scope accelerazione',[660 125 690 155]);

%% --- Collegamenti fisici ----------------------------------------------------
c = @(p1,p2) add_line(mdl,p1,p2,'autorouting','smart');
W = ph('World');
c(W.RConn(1), ph('Solver Config').RConn(1));
c(W.RConn(1), ph('Mech Config').RConn(1));
c(W.RConn(1), ph('RT_housA').LConn(1));
c(W.RConn(1), ph('RT_housB').LConn(1));
c(W.RConn(1), ph('Accelerometro A').LConn(1));

BA = ph('Bushing A (DE)'); BB = ph('Bushing B');
for lato = {'A','B'}
    MJ = ph(['Montaggio ' lato{1}]);
    c(ph(['RT_hous' lato{1}]).RConn(1), MJ.LConn(1));          % telaio -> molla del montaggio
    c(MJ.RConn(1), ph(['Supporto ' lato{1}]).RConn(1));        % -> corpo del supporto
end
c(ph('Montaggio A').RConn(1), BA.LConn(1));  % base cuscinetto A = supporto A (con massa)
c(ph('Montaggio B').RConn(1), BB.LConn(1));
c(BA.RConn(1), ph('RT_jA').RConn(1));        % follower = perno albero in A
c(BB.RConn(1), ph('RT_jB').RConn(1));

S = ph('Albero');
c(ph('RT_jA').LConn(1), S.RConn(1));         % frame di riferimento albero (centro)
c(ph('RT_jB').LConn(1), S.RConn(1));
c(ph('RT_unb').LConn(1), S.RConn(1));
c(ph('RT_unb').RConn(1), ph('Massa sbilanciamento').RConn(1));
c(ph('Carico radiale').RConn(1), S.RConn(1));          % forza applicata al centro dell'albero
c(ph('S-PS carico').RConn(1), ph('Carico radiale').LConn(1));
add_line(mdl, ph('-F_ext').Outport(1), ph('S-PS carico').Inport(1),'autorouting','smart');

c(ph('Accelerometro A').RConn(1), ph('Montaggio A').RConn(1));   % sensore sul supporto A (carcassa)

% ingresso di moto Rz (porta fisica aggiuntiva del Bushing A)
c(ph('S-PS motore').RConn(1), BA.LConn(2));

% segnali Simulink motore
SP = ph('S-PS motore');
add_line(mdl, ph('theta = omega*t').Outport(1), SP.Inport(1),'autorouting','smart');
add_line(mdl, ph('omega').Outport(1),           SP.Inport(2),'autorouting','smart');
add_line(mdl, ph('alpha = 0').Outport(1),       SP.Inport(3),'autorouting','smart');

% uscite sensore
TS = ph('Accelerometro A');
c(TS.RConn(2), ph('PS-S ax').LConn(1));
c(TS.RConn(3), ph('PS-S ay').LConn(1));
add_line(mdl, ph('PS-S ax').Outport(1), ph('acc_x').Inport(1),'autorouting','smart');
add_line(mdl, ph('PS-S ay').Outport(1), ph('acc_y').Inport(1),'autorouting','smart');
add_line(mdl, ph('PS-S ax').Outport(1), ph('Mux').Inport(1),'autorouting','smart');
add_line(mdl, ph('PS-S ay').Outport(1), ph('Mux').Inport(2),'autorouting','smart');
add_line(mdl, ph('Mux').Outport(1), ph('Scope accelerazione').Inport(1),'autorouting','smart');

%% --- Impostazioni solver ----------------------------------------------------
set_param(mdl, 'StopTime','T_sim', 'SolverType','Variable-step', 'Solver','daessc', ...
    'MaxStep','Ts/2', 'RelTol','1e-6', 'AbsTol','1e-12');
% carica i parametri all'apertura del modello (params_modello_sano.m sta
% nella stessa cartella dell'.slx, quindi funziona anche senza setup_progetto)
set_param(mdl, 'PreLoadFcn', ...
    'run(fullfile(fileparts(get_param(bdroot,''FileName'')),''params_modello_sano.m''));');

Simulink.BlockDiagram.arrangeSystem(mdl);
save_system(mdl, f_slx);
fprintf('Creato %s\n', f_slx);
