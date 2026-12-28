# notte_v3.ps1 - notte di simulazione del dataset v3 (planning/piano_risimulazione.md, par. 4bis)
#
# Lo avvia l'attivita' pianificata "Simulazioni v3" alle 23:00 (anche risvegliando il PC dalla
# sospensione, se e' collegato alla corrente). Cosa fa:
#   1. se il PC va a batteria non parte (le simulazioni scaricherebbero la batteria);
#   2. se tutte le prove di principale e test sono gia' fatte, non parte;
#   3. tiene sveglio il PC (SetThreadExecutionState) finche' lavorano i processi MATLAB;
#   4. lancia lancia_notte_v3({'principale','test'}, Processi, Ore) e aspetta che i processi finiscano;
#   5. scrive l'avanzamento (stato_dataset_v3) nel log e lascia il PC libero di tornare in sospensione.
# Log: dati/dataset_v3/log_notte.txt
#
# Prova senza simulare:  powershell -ExecutionPolicy Bypass -File script\v3\notte_v3.ps1 -Prova
#
# MEMORIA: il 03/12 dieci processi hanno esaurito la RAM (31,4 GB) e bloccato il PC. Misurato dopo:
# ~3 GB per processo. Default 4; e in ogni caso non piu' di quanti ne stanno nella RAM libera
# al momento del lancio (3,2 GB ciascuno, lasciando 4 GB al sistema).
#
# ORE: dal 04/12 (scelta dell'utente) il default e' 0 = nessun limite: i processi vanno avanti finche'
# tutte le prove sono fatte. Con -Ore 7.5 si torna al limite di tempo (si fermano dopo 7,5 ore).
param([int]$Processi = 4, [double]$Ore = 0, [switch]$Prova)

$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$dird = Join-Path $root 'dati\dataset_v3'
$log  = Join-Path $dird 'log_notte.txt'
$exe  = 'C:\Program Files\MATLAB\R2025b\bin\matlab.exe'
$rootm = $root -replace '\\', '/'

function Scrivi([string]$m) {
    Add-Content -Path $log -Value ('{0}  {1}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $m)
}

# --- PC sveglio finche' questo script gira (nessuna impostazione di sistema cambiata)
Add-Type -Namespace Win32 -Name Pwr -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint esFlags);'
$ES_CONTINUOUS = [uint32]2147483648
$ES_SYSTEM_REQUIRED = [uint32]1
function Sveglio { [void][Win32.Pwr]::SetThreadExecutionState($ES_CONTINUOUS -bor $ES_SYSTEM_REQUIRED) }
function Libero  { [void][Win32.Pwr]::SetThreadExecutionState($ES_CONTINUOUS) }

function Lavoratori {
    @(Get-CimInstance Win32_Process -Filter "Name='MATLAB.exe' OR Name='matlab.exe'" |
      Where-Object { $_.CommandLine -like '*genera_dataset_v3*' })
}

function Mancanti {
    $n = 0
    foreach ($g in 'principale', 'test') {
        $righe = (Get-Content (Join-Path $dird "piano_$g.csv")).Count - 1
        $cart = Join-Path $dird $g
        $fatti = 0
        if (Test-Path $cart) { $fatti = @(Get-ChildItem $cart -Filter '*.mat' | Where-Object { $_.Name -notlike '*_tmp.mat' }).Count }
        $n += $righe - $fatti
    }
    return $n
}

Scrivi ('--- avvio (Processi {0}, Ore {1}, Prova {2})' -f $Processi, $Ore, $Prova.IsPresent)

$batt = Get-CimInstance Win32_Battery
if ($batt -and $batt.BatteryStatus -ne 2) {
    Scrivi 'PC a batteria: non parto (collegare la corrente)'
    exit
}
$m = Mancanti
if ($m -le 0) { Scrivi 'tutte le prove sono gia fatte: niente da simulare'; exit }
Scrivi "prove mancanti: $m"

$libera = (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB    # GB
$max_ram = [Math]::Floor(($libera - 4) / 3.2)
if ($max_ram -lt $Processi) { $Processi = [int]$max_ram }
Scrivi ('RAM libera {0:N1} GB -> processi {1}' -f $libera, $Processi)
if ($Processi -lt 1) { Scrivi 'RAM libera insufficiente: non parto (chiudere altri programmi)'; exit }

if (@(Lavoratori).Count -gt 0) { Scrivi 'ci sono gia processi di simulazione attivi: non ne lancio altri'; exit }

Sveglio
$t0 = Get-Date
if ($Ore -gt 0) { $scadenza = $t0.AddHours($Ore + 0.75) } else { $scadenza = [datetime]::MaxValue }

if ($Prova) {
    Scrivi 'PROVA: nessuna simulazione, PC tenuto sveglio 60 s'
    Start-Sleep -Seconds 60
} else {
    if ($Ore -gt 0) { $ore_txt = $Ore.ToString([System.Globalization.CultureInfo]::InvariantCulture) }   # 7.5, non 7,5
    else { $ore_txt = 'Inf' }                                                                            # senza limite
    $cmd = "cd('$rootm'); setup_progetto; lancia_notte_v3({'principale','test'}, $Processi, $ore_txt)"
    Start-Process -FilePath $exe -ArgumentList @('-batch', "`"$cmd`"") -WindowStyle Minimized -Wait
    # Start-Process -Wait aspetta anche i processi figli: si arriva qui quando le simulazioni sono finite
    Scrivi 'lancio e simulazioni terminati'
    Start-Sleep -Seconds 120
    # aspetta finche' lavorano (e comunque non oltre la scadenza)
    while ((Get-Date) -lt $scadenza) {
        Sveglio
        $n = @(Lavoratori).Count
        if ($n -eq 0) { break }
        Start-Sleep -Seconds 60
    }
    Scrivi ('processi finiti dopo {0:N1} ore' -f ((Get-Date) - $t0).TotalHours)
    $stato = & $exe -batch "cd('$rootm'); setup_progetto; stato_dataset_v3({'principale','test'}, $Processi)" 2>&1
    $stato | Where-Object { $_ -match 'Gruppo|temporanei' } | ForEach-Object { Scrivi ([string]$_).Trim() }
}

Libero
Scrivi '--- fine: il PC puo tornare in sospensione'
