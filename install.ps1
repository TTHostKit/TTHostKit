<#
.SYNOPSIS
  Installs TikTok Watch for the current user (no admin needed).

.DESCRIPTION
  1. Finds Python 3.11+ (installs Python 3.12 with winget if none is found).
  2. Creates .venv next to this script and installs requirements.txt.
  3. Finds ffmpeg (installs it with winget if missing) - needed for recording.
  4. Creates Start Menu and Desktop shortcuts, registers notifications and start-with-Windows.
  5. Runs the unit tests and starts the app.

.PARAMETER Uninstall   Remove shortcuts, the Run key and the notification registration (data is kept).
.PARAMETER NoLaunch    Do not start the app at the end.
.PARAMETER NoDesktop   Do not create a Desktop shortcut.
.PARAMETER NoAutostart Do not start with Windows.
.PARAMETER SkipTests   Skip the unit tests.
#>
param([switch]$Uninstall, [switch]$NoLaunch, [switch]$NoDesktop, [switch]$NoAutostart, [switch]$SkipTests)
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$Root = $PSScriptRoot
$Venv = Join-Path $Root '.venv'
$Py = Join-Path $Venv 'Scripts\python.exe'
$PyW = Join-Path $Venv 'Scripts\pythonw.exe'
$Launcher = Join-Path $Root 'launch.pyw'
$Icon = Join-Path $Root 'assets\tiktokwatch.ico'
if (-not (Test-Path $Icon)) { $Icon = Join-Path $Root 'assets\app.ico' }
$StartLnk = Join-Path ([Environment]::GetFolderPath('Programs')) 'TikTok Watch.lnk'
$DeskLnk = Join-Path ([Environment]::GetFolderPath('Desktop')) 'TikTok Watch.lnk'
$RunKey = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Run'
$Aumid = 'Local.TikTokWatch.App'
$AumidKey = "HKCU:\Software\Classes\AppUserModelId\$Aumid"

function Step($msg) { Write-Host "  > $msg" -ForegroundColor Cyan }
function Warn($msg) { Write-Host "  ! $msg" -ForegroundColor Yellow }

function Stop-App {
    Get-CimInstance Win32_Process -Filter "Name='pythonw.exe' OR Name='python.exe'" |
        Where-Object { $_.CommandLine -like "*$Root*launch.pyw*" -or $_.CommandLine -like '*-m tiktokwatch*' } |
        ForEach-Object { Stop-Process -Id $_.ProcessId -Force -Confirm:$false -ErrorAction SilentlyContinue }
}

if ($Uninstall) {
    Step 'Stopping TikTok Watch'
    Stop-App
    Step 'Removing shortcuts, Run key and notification registration'
    foreach ($l in @($StartLnk, $DeskLnk)) { if (Test-Path $l) { Remove-Item $l -Force -Confirm:$false } }
    Remove-ItemProperty -Path $RunKey -Name 'TikTokWatch' -ErrorAction SilentlyContinue
    if (Test-Path $AumidKey) { Remove-Item $AumidKey -Recurse -Force -Confirm:$false }
    Write-Host 'Uninstalled. Your data and settings (%APPDATA%\TikTokWatch) were kept.' -ForegroundColor Green
    return
}

Write-Host ''
Write-Host 'Installing TikTok Watch' -ForegroundColor White

# --- Python -------------------------------------------------------------------
function Find-Python {
    foreach ($v in @('3.12', '3.13', '3.11')) {
        try { $p = & py "-$v" -c 'import sys;print(sys.executable)' 2>$null; if ($LASTEXITCODE -eq 0 -and $p) { return $p.Trim() } } catch {}
    }
    foreach ($c in @('python', 'python3')) {
        $cmd = Get-Command $c -ErrorAction SilentlyContinue
        if ($cmd -and $cmd.Source -notlike '*WindowsApps*') {
            $ok = & $cmd.Source -c 'import sys;print(int(sys.version_info>=(3,11)))' 2>$null
            if ($ok -eq '1') { return $cmd.Source }
        }
    }
    return $null
}
if (-not (Test-Path $Py)) {
    $base = Find-Python
    if (-not $base) {
        Step 'Python 3.11+ not found - installing Python 3.12 with winget'
        winget install --id Python.Python.3.12 -e --scope user --silent --accept-package-agreements --accept-source-agreements | Out-Null
        $env:Path = [Environment]::GetEnvironmentVariable('Path', 'User') + ';' + [Environment]::GetEnvironmentVariable('Path', 'Machine')
        $base = Find-Python
        if (-not $base) { throw 'Python could not be installed. Install Python 3.12 from python.org and run this again.' }
    }
    Step "Creating virtual environment with $base"
    & $base -m venv $Venv
}
Step 'Installing Python packages (first run takes a few minutes)'
& $Py -m pip install --disable-pip-version-check -q --upgrade pip | Out-Null
& $Py -m pip install --disable-pip-version-check -q -r (Join-Path $Root 'requirements.txt')
if ($LASTEXITCODE -ne 0) { throw 'pip install failed - check your internet / VPN connection and run again.' }

if (-not (Test-Path $Icon)) {
    Step 'Generating app icon'
    & $Py -X utf8 (Join-Path $Root 'scripts\make_icon.py') | Out-Null
}

# --- ffmpeg -------------------------------------------------------------------
$ff = & $Py -X utf8 -c "import sys; sys.path.insert(0, r'$Root'); from tiktokwatch.paths import find_ffmpeg; print(find_ffmpeg())"
if (-not (Test-Path $ff)) {
    Step 'ffmpeg not found - installing it with winget (needed for recording)'
    try {
        winget install --id Gyan.FFmpeg -e --silent --accept-package-agreements --accept-source-agreements | Out-Null
    } catch { Warn 'winget could not install ffmpeg. Recording stays off until you install ffmpeg.' }
} else { Step "ffmpeg found: $ff" }

# --- shortcuts & registration --------------------------------------------------
function New-Shortcut($path) {
    $ws = New-Object -ComObject WScript.Shell
    $lnk = $ws.CreateShortcut($path)
    $lnk.TargetPath = $PyW
    $lnk.Arguments = "-X utf8 `"$Launcher`""
    $lnk.WorkingDirectory = $Root
    $lnk.IconLocation = "$Icon,0"
    $lnk.Description = 'Watch public TikTok accounts from the tray'
    $lnk.Save()
}
Step 'Creating Start Menu shortcut'
New-Shortcut $StartLnk
if (-not $NoDesktop) { Step 'Creating Desktop shortcut'; New-Shortcut $DeskLnk }

Step 'Registering Windows notifications'
New-Item -Path $AumidKey -Force | Out-Null
Set-ItemProperty -Path $AumidKey -Name 'DisplayName' -Value 'TikTok Watch'
Set-ItemProperty -Path $AumidKey -Name 'IconUri' -Value (Join-Path $Root 'assets\app.png')

if (-not $NoAutostart) {
    Step 'Starting with Windows (change in Settings > General)'
    Set-ItemProperty -Path $RunKey -Name 'TikTokWatch' -Value "`"$PyW`" -X utf8 `"$Launcher`" --minimized"
}

if (-not $SkipTests) {
    Step 'Running self-tests'
    & $Py -X utf8 -m pytest -q (Join-Path $Root 'tests') 2>&1 | Select-Object -Last 1
}

if (-not $NoLaunch) {
    Step 'Starting TikTok Watch'
    Stop-App
    Start-Process -FilePath $PyW -ArgumentList @('-X', 'utf8', "`"$Launcher`"") -WorkingDirectory $Root
}
Write-Host ''
Write-Host 'Done. Open "TikTok Watch" from the Desktop or Start Menu - it lives in the tray.' -ForegroundColor Green
