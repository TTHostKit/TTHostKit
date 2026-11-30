<#
.SYNOPSIS
  Runs TikTok Watch from the project folder.

.EXAMPLE
  .\run.ps1                 # start normally (no console window)
  .\run.ps1 -Console        # start with a console showing the log
  .\run.ps1 -Tests          # run the unit tests
  .\run.ps1 -E2E <handle>    # live end-to-end check against a public account
  .\run.ps1 -Screenshots    # render every page to docs\screenshots, then exit
#>
param([switch]$Console, [switch]$Tests, [string]$E2E, [switch]$Screenshots, [switch]$LiveTest, [int]$Wait = 40)
$ErrorActionPreference = 'Stop'
$Root = $PSScriptRoot
$Py = Join-Path $Root '.venv\Scripts\python.exe'
$PyW = Join-Path $Root '.venv\Scripts\pythonw.exe'
Set-Location $Root

if ($LiveTest) { & $Py -X utf8 scripts\live_test.py; exit $LASTEXITCODE }
if ($Tests) { & $Py -X utf8 -m pytest -q tests; exit $LASTEXITCODE }
if ($E2E) { & $Py -X utf8 scripts\e2e_check.py $E2E; exit $LASTEXITCODE }
if ($Screenshots) {
    & $Py -X utf8 -m tiktokwatch --screenshots (Join-Path $Root 'docs\screenshots') --wait $Wait
    exit $LASTEXITCODE
}
if ($Console) { & $Py -X utf8 -m tiktokwatch; exit $LASTEXITCODE }
Start-Process -FilePath $PyW -ArgumentList @('-X', 'utf8', "`"$(Join-Path $Root 'launch.pyw')`"") -WorkingDirectory $Root
