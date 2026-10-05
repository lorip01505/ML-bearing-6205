%% build_modello_guasto.m
% Genera modello_guasto.slx (Fase 2) a partire da modello_sano.slx, SENZA
% modificare il modello sano. Aggiunge il difetto sull'anello esterno del
% cuscinetto A come coppia di forze impulsive (decisione D28):
%
%   From Workspace (F_guasto_tab = [t F], modulo della forza, >= 0)
%     |-- x(-1) --> S-PS --> External Force (World, y) sul SUPPORTO A  : -F (verso il basso)
%     |-----------> S-PS --> External Force (World, y) sul PERNO A     : +F (verso l'alto)
%     |-----------> Integratore --> impulso_cum  (verifica: area degli impulsi)
%
% Fisica: il difetto e' a ore 6 (zona di carico). Quando la sfera esce dal
% difetto urta il bordo: il contatto spinge l'anello esterno (supporto) verso il
% basso e la sfera, quindi il perno dell'albero, verso l'alto. E' una forza
% INTERNA al cuscinetto: azione e reazione, somma nulla.
%
% Il treno di impulsi e' calcolato prima, in MATLAB (script/genera_impulsi_guasto.m),
% e passato con setVariable('F_guasto_tab', ...) (script/simula_prova_guasto.m).
%
% Uso:  >> setup_progetto
%       >> build_modello_guasto

dir_mod = fileparts(mfilename('fullpath'));
f_sano  = fullfile(dir_mod, 'modello_sano.slx');
mdl     = 'modello_guasto';
f_slx   = fullfile(dir_mod, [mdl '.slx']);

if ~exist(f_sano,'file'), build_modello_sano; end
if bdIsLoaded(mdl), close_system(mdl,0); end
if exist(f_slx,'file'), delete(f_slx); end
if bdIsLoaded('modello_sano'), close_system('modello_sano',0); end

params_guasto;
load_system(f_sano);
save_system('modello_sano', f_slx);      % copia: il modello in memoria diventa modello_guasto
load_system('sm_lib'); load_system('nesl_utility');

blk  = @(name) [mdl '/' name];
addb = @(src,name,pos) add_block(src, blk(name), 'Position', pos);
ph   = @(name) get_param(blk(name),'PortHandles');
c    = @(p1,p2) add_line(mdl,p1,p2,'autorouting','smart');

%% --- Sorgente: forza del difetto ------------------------------------------
addb('simulink/Sources/From Workspace','Forza guasto F(t)',[40 560 140 590]);
set_param(blk('Forza guasto F(t)'),'VariableName','F_guasto_tab','Interpolate','on', ...
    'OutputAfterFinalValue','Setting to zero','SampleTime','0');
addb('simulink/Math Operations/Gain','-1 (supporto)',[200 540 230 570]);
set_param(blk('-1 (supporto)'),'Gain','-1');

addb('nesl_utility/Simulink-PS Converter','S-PS guasto supporto',[260 540 290 570]);
addb('nesl_utility/Simulink-PS Converter','S-PS guasto perno',   [260 600 290 630]);
set_param(blk('S-PS guasto supporto'),'Unit','N');
set_param(blk('S-PS guasto perno'),'Unit','N');

addb('sm_lib/Forces and Torques/External Force and Torque','Colpo su supporto A',[340 530 400 580]);
addb('sm_lib/Forces and Torques/External Force and Torque','Colpo su perno A',   [340 600 400 650]);
for b = {'Colpo su supporto A','Colpo su perno A'}
    set_param(blk(b{1}),'EnableForceY','on','ForceResolutionFrame','World');
end

%% --- Verifica: integrale della forza (impulso trasmesso) --------------------
addb('simulink/Continuous/Integrator','Integrale F',[200 660 230 690]);
addb('simulink/Sinks/To Workspace','impulso_cum',[280 660 340 690]);
set_param(blk('impulso_cum'),'VariableName','impulso_cum','SaveFormat','Timeseries','SampleTime','Ts');

%% --- Collegamenti ------------------------------------------------------------
FW = ph('Forza guasto F(t)');
add_line(mdl, FW.Outport(1), ph('-1 (supporto)').Inport(1), 'autorouting','smart');
add_line(mdl, ph('-1 (supporto)').Outport(1), ph('S-PS guasto supporto').Inport(1), 'autorouting','smart');
add_line(mdl, FW.Outport(1), ph('S-PS guasto perno').Inport(1), 'autorouting','smart');
add_line(mdl, FW.Outport(1), ph('Integrale F').Inport(1), 'autorouting','smart');
add_line(mdl, ph('Integrale F').Outport(1), ph('impulso_cum').Inport(1), 'autorouting','smart');

c(ph('S-PS guasto supporto').RConn(1), ph('Colpo su supporto A').LConn(1));
c(ph('S-PS guasto perno').RConn(1),    ph('Colpo su perno A').LConn(1));
c(ph('Colpo su supporto A').RConn(1),  ph('Montaggio A').RConn(1));   % frame del supporto A
c(ph('Colpo su perno A').RConn(1),     ph('RT_jA').RConn(1));         % frame del perno A (cuscinetto A)

%% --- Solutore e parametri -----------------------------------------------------
set_param(mdl, 'SolverType','Fixed-step', 'Solver','ode4', 'FixedStep','h_g');   % D37
set_param(mdl, 'PreLoadFcn', ...
    'run(fullfile(fileparts(get_param(bdroot,''FileName'')),''params_guasto.m''));');

save_system(mdl, f_slx);
fprintf('Creato %s\n', f_slx);
