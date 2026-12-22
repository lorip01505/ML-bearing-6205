# Compatibilita con il percorso gia usato dalla pianificazione locale.
param([int]$Processi = 4, [double]$Ore = 0, [switch]$Prova)
& (Join-Path $PSScriptRoot 'v3\notte_v3.ps1') @PSBoundParameters
