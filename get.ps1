<#
.SYNOPSIS
  One-line web installer for TT HostKit:

    irm https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.ps1 | iex

  Downloads the latest release from GitHub into %LOCALAPPDATA%\Programs\TTHostKit
  (keeping an existing .venv) and runs install.ps1. Re-running it upgrades in place.
#>
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$Repo = 'tthostkit/tthostkit'
$Dir = if ($env:TTHOSTKIT_DIR) { $env:TTHOSTKIT_DIR } else { Join-Path $env:LOCALAPPDATA 'Programs\TTHostKit' }
# For testing this installer only: with TTHOSTKIT_GET_TEST=1 the release is downloaded, checked and set up
# in the folder named by TTHOSTKIT_DIR, and nothing outside that folder is touched: no shortcuts, no
# start-with-Windows, no registry entries, the app is not started and no other copy is stopped or removed.
# It is refused without TTHOSTKIT_DIR, so a trial can never land on the real install. Normal use sets neither.
$Trial = ($env:TTHOSTKIT_GET_TEST -eq '1')
if ($Trial -and -not $env:TTHOSTKIT_DIR) { throw 'TTHOSTKIT_GET_TEST needs TTHOSTKIT_DIR: name an empty folder for the trial install.' }

Write-Host 'TT HostKit - web installer' -ForegroundColor White
# The newest release publishes SHA256SUMS.txt beside its files. It names the zip and gives its checksum, so
# the download can be checked before anything in it is run. Nothing else is ever installed: there is no
# falling back to unreleased code.
$ua = @{ 'User-Agent' = 'TTHostKit-get' }
$latest = "https://github.com/$Repo/releases/latest/download"
try {
    $sumsText = (Invoke-WebRequest "$latest/SHA256SUMS.txt" -Headers $ua -UseBasicParsing).Content
    if ($sumsText -is [byte[]]) { $sumsText = [Text.Encoding]::UTF8.GetString($sumsText) }
} catch {
    throw "Could not read the newest release's checksums from GitHub. Check your internet connection and try again. ($($_.Exception.Message))"
}
$want = $null; $zipName = $null
foreach ($line in ($sumsText -split "`n")) {
    if ($line.Trim() -match '^([0-9a-fA-F]{64})\s+\*?(TTHostKit-[0-9A-Za-z.\-]+\.zip)$') { $want = $Matches[1].ToLower(); $zipName = $Matches[2] }
}
if (-not $zipName) { throw 'The newest release lists no TT HostKit zip in its checksums. Nothing was installed.' }
$zipUrl = "$latest/$zipName"
Write-Host "  > Latest release: $zipName" -ForegroundColor Cyan

$tmp = Join-Path $env:TEMP ("tthostkit-" + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Force -Path $tmp | Out-Null
$zip = Join-Path $tmp 'tw.zip'
Write-Host '  > Downloading' -ForegroundColor Cyan
Invoke-WebRequest $zipUrl -OutFile $zip -Headers $ua -UseBasicParsing
$got = (Get-FileHash $zip -Algorithm SHA256).Hash.ToLower()
if ($got -ne $want) {
    Remove-Item $tmp -Recurse -Force -Confirm:$false -ErrorAction SilentlyContinue
    throw "The download does not match the release's checksum, so it was not installed. Expected $want, got $got. Try again; if it repeats, report it."
}
Write-Host '  > Checksum matches' -ForegroundColor Cyan
Expand-Archive $zip -DestinationPath (Join-Path $tmp 'x') -Force
$src = Get-ChildItem (Join-Path $tmp 'x') -Recurse -Filter '__init__.py' |
    Where-Object { $_.Directory.Name -eq 'tthostkit' } | Select-Object -First 1
if (-not $src) { throw 'Downloaded archive does not contain TT HostKit.' }
$srcRoot = $src.Directory.Parent.FullName

Write-Host "  > Installing to $Dir" -ForegroundColor Cyan
New-Item -ItemType Directory -Force -Path $Dir | Out-Null
Get-ChildItem $srcRoot -Force | ForEach-Object {
    Copy-Item $_.FullName -Destination $Dir -Recurse -Force
}
Remove-Item $tmp -Recurse -Force -Confirm:$false -ErrorAction SilentlyContinue

# -RemoveOld: the program files of TikTok Watch (the name before 2.0.0) go; its data and settings stay
$more = if ($Trial) { @('-NoRegister', '-NoLaunch') } else { @('-RemoveOld') }
# install.ps1 runs in a PowerShell of its own, with the execution policy set aside for that one run (as the
# double-click installer does). A PC left as Windows ships it refuses to run script files, and this
# installer would stop here with everything downloaded and nothing set up.
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $Dir 'install.ps1') @more
if ($LASTEXITCODE -ne 0) { throw "Setting up TT HostKit did not finish (see the lines above). Run the same line again to retry." }
