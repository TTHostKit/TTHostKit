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

Write-Host 'TT HostKit - web installer' -ForegroundColor White
$headers = @{ 'User-Agent' = 'TTHostKit-get'; 'Accept' = 'application/vnd.github+json' }
try {
    $rel = Invoke-RestMethod "https://api.github.com/repos/$Repo/releases/latest" -Headers $headers
    $zipUrl = ($rel.assets | Where-Object { $_.name -like 'TTHostKit*.zip' } | Select-Object -First 1).browser_download_url
    if (-not $zipUrl) { $zipUrl = $rel.zipball_url }
    Write-Host "  > Latest release: $($rel.tag_name)" -ForegroundColor Cyan
} catch {
    Write-Host '  > No release found - using the main branch' -ForegroundColor Yellow
    $zipUrl = "https://github.com/$Repo/archive/refs/heads/main.zip"
}

$tmp = Join-Path $env:TEMP ("tthostkit-" + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Force -Path $tmp | Out-Null
$zip = Join-Path $tmp 'tw.zip'
Write-Host '  > Downloading' -ForegroundColor Cyan
Invoke-WebRequest $zipUrl -OutFile $zip -Headers @{ 'User-Agent' = 'TTHostKit-get' }
Expand-Archive $zip -DestinationPath (Join-Path $tmp 'x') -Force
$src = Get-ChildItem (Join-Path $tmp 'x') -Recurse -Filter '__init__.py' |
    Where-Object { $_.Directory.Name -eq 'tiktokwatch' } | Select-Object -First 1
if (-not $src) { throw 'Downloaded archive does not contain TT HostKit.' }
$srcRoot = $src.Directory.Parent.FullName

Write-Host "  > Installing to $Dir" -ForegroundColor Cyan
New-Item -ItemType Directory -Force -Path $Dir | Out-Null
Get-ChildItem $srcRoot -Force | ForEach-Object {
    Copy-Item $_.FullName -Destination $Dir -Recurse -Force
}
Remove-Item $tmp -Recurse -Force -Confirm:$false -ErrorAction SilentlyContinue

# -RemoveOld: the program files of TikTok Watch (the name before 2.0.0) go; its data and settings stay
& (Join-Path $Dir 'install.ps1') -RemoveOld
