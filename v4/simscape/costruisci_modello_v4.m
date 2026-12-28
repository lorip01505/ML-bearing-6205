function costruisci_modello_v4()
%COSTRUISCI_MODELLO_V4  Copia modello_v3.slx e cambia solo la legge del contatto sul difetto.
%
%   La macchina (supporto, biella di carico, albero, cuscinetti) resta quella della v3.
%   Prima  h(t) = "vuoto" sotto la sfera, difetto largo quanto tutta l'impronta (D81)
%   Ora    quota di carico persa letta dalla tabella di contatto, che conosce anche la LARGHEZZA:
%            quota = tabella(distanza della sfera dal centro del difetto, schiacciamento)
%            Q_loss = Q_max*(1 + 1,5*(delta - delta_b0)/delta_b0) * quota * altezza_passaggio
%
%   Uscita: v4/simscape/modello_v4.slx. Il file modello/modello_v3.slx non viene toccato.

    qui    = fileparts(mfilename('fullpath'));
    radice = fileparts(fileparts(qui));
    nuovo  = fullfile(qui, 'modello_v4.slx');
    assert(~isfile(nuovo), 'modello_v4.slx esiste gia''. Spostarlo in _archivio prima di ricostruirlo.');
    copyfile(fullfile(radice, 'modello', 'modello_v3.slx'), nuovo);

    mdl = 'modello_v4';
    load_system(nuovo);
    chiudi = onCleanup(@() close_system(mdl, 0));
    blocco = @(nome) [mdl '/' nome];
    collega = @(da, a) add_line(mdl, da, a, 'autorouting', 'smart');

    % 1) dove si trova la sfera: distanza dal centro del difetto [mm]
    delete_line(mdl, 'h(t)/1', 'Mux difetto/2');
    set_param(blocco('h(t)'), 'VariableName', 'pos_tab', 'Name', 'posizione sfera mm');

    % 2) quanta parte del carico perde in quel punto
    add_block('simulink/Lookup Tables/n-D Lookup Table', blocco('quota persa'), ...
        'NumberOfTableDimensions', '2', ...
        'BreakpointsForDimension1', 'tab.posizione', ...
        'BreakpointsForDimension2', 'tab.schiacciamento', ...
        'Table', 'tab.quota', 'ExtrapMethod', 'Clip', 'Position', [660 740 760 800]);

    % 3) differenze da un passaggio all'altro (D33)
    add_block('simulink/Sources/From Workspace', blocco('altezza passaggio'), ...
        'VariableName', 'alt_tab', 'Interpolate', 'off', 'SampleTime', '0', ...
        'OutputAfterFinalValue', 'Holding final value', 'Position', [540 830 640 860]);
    add_block('simulink/Math Operations/Product', blocco('quota del passaggio'), 'Position', [800 760 830 830]);

    collega('posizione sfera mm/1', 'quota persa/1');
    collega('delta/1', 'quota persa/2');
    collega('quota persa/1', 'quota del passaggio/1');
    collega('altezza passaggio/1', 'quota del passaggio/2');
    collega('quota del passaggio/1', 'Mux difetto/2');

    % 4) u(1) = delta, u(2) = quota persa, u(3) = Q_max, u(4) = delta_b0
    set_param(blocco('Hertz'), 'Expr', '((1+1.5*(u(1)-u(4))/u(4))>0)*(1+1.5*(u(1)-u(4))/u(4))*u(3)*u(2)');

    save_system(mdl, nuovo);
    fprintf('Creato %s\n', nuovo);
end
