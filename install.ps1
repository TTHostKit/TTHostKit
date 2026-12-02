<#
.SYNOPSIS
  Installs TT HostKit for the current user (no admin needed).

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
.PARAMETER RemoveOld   Also remove the program files of TikTok Watch, the app's name before 2.0.0 (its data and settings are kept).
.PARAMETER NoRegister  A test install: no shortcuts, no start-with-Windows, no notification or uninstall entry.
#>
param([switch]$Uninstall, [switch]$NoLaunch, [switch]$NoDesktop, [switch]$NoAutostart, [switch]$SkipTests, [switch]$RemoveOld, [switch]$NoRegister)
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$Root = $PSScriptRoot
$Venv = Join-Path $Root '.venv'
$Py = Join-Path $Venv 'Scripts\python.exe'
$PyW = Join-Path $Venv 'Scripts\pythonw.exe'
$Launcher = Join-Path $Root 'launch.pyw'
$Icon = Join-Path $Root 'assets\tthostkit.ico'
if (-not (Test-Path $Icon)) { $Icon = Join-Path $Root 'assets\app.ico' }
$StartLnk = Join-Path ([Environment]::GetFolderPath('Programs')) 'TT HostKit.lnk'
$Desktop = [Environment]::GetFolderPath('Desktop')
$DeskLnk = Join-Path $Desktop 'TT HostKit.lnk'
# A Desktop that OneDrive keeps the same on several PCs is shared: a "TT HostKit" shortcut made on another PC
# points at that PC's files and does nothing here. This PC then gets a shortcut carrying its own name.
$DeskLnkThisPC = Join-Path $Desktop "TT HostKit ($env:COMPUTERNAME).lnk"
# what a version from before the rename (TikTok Watch) may have left behind
$OldLnks = @((Join-Path ([Environment]::GetFolderPath('Programs')) 'TikTok Watch.lnk'), (Join-Path ([Environment]::GetFolderPath('Desktop')) 'TikTok Watch.lnk'))
$OldAumidKey = 'HKCU:\Software\Classes\AppUserModelId\Local.TikTokWatch.App'
function Remove-OldShortcut($path) {
    # only a shortcut that starts this copy of the app is removed
    if (-not (Test-Path $path)) { return }
    $l = (New-Object -ComObject WScript.Shell).CreateShortcut($path)
    if (($l.Arguments + ' ' + $l.TargetPath) -like "*$([WildcardPattern]::Escape($Launcher))*") { Remove-Item $path -Force -Confirm:$false }
}
function Test-OurShortcut($path) {
    # true when the shortcut starts this copy of the app
    if (-not (Test-Path $path)) { return $false }
    $l = (New-Object -ComObject WScript.Shell).CreateShortcut($path)
    return (($l.Arguments + ' ' + $l.TargetPath) -like "*$([WildcardPattern]::Escape($Launcher))*")
}
function Test-SharedDesktop {
    foreach ($r in @($env:OneDrive, $env:OneDriveConsumer, $env:OneDriveCommercial)) {
        if ($r -and $Desktop.StartsWith($r, [StringComparison]::OrdinalIgnoreCase)) { return $true }
    }
    return ($Desktop -like '*OneDrive*')
}
function Get-DesktopShortcutPath {
    # another PC's shortcut on a shared Desktop is left alone; anything else is replaced as before
    if ((Test-Path $DeskLnk) -and -not (Test-OurShortcut $DeskLnk) -and (Test-SharedDesktop)) { return $DeskLnkThisPC }
    return $DeskLnk
}
$RunKey = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Run'
$Aumid = 'Local.TTHostKit.App'
$AumidKey = "HKCU:\Software\Classes\AppUserModelId\$Aumid"
$UninstKey = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\TTHostKit'  # Windows Settings > Apps
$Setup = Join-Path $Root 'TTHostKit-Setup.exe'  # there when the double-click installer was used

function Step($msg) { Write-Host "  > $msg" -ForegroundColor Cyan }
function Warn($msg) { Write-Host "  ! $msg" -ForegroundColor Yellow }

function Stop-App {
    Get-CimInstance Win32_Process -Filter "Name='pythonw.exe' OR Name='python.exe'" |
        Where-Object { $_.CommandLine -like "*$([WildcardPattern]::Escape($Root))*launch.pyw*" -or $_.CommandLine -like '*-m tthostkit*' } |
        ForEach-Object { Stop-Process -Id $_.ProcessId -Force -Confirm:$false -ErrorAction SilentlyContinue }
}

if ($Uninstall) {
    Step 'Stopping TT HostKit'
    Stop-App
    Step 'Removing shortcuts, Run key and notification registration'
    if (Test-Path $StartLnk) { Remove-Item $StartLnk -Force -Confirm:$false }
    # on the Desktop only this copy's own shortcuts go: a shared Desktop may hold another PC's
    foreach ($l in @($DeskLnk, $DeskLnkThisPC)) { Remove-OldShortcut $l }
    foreach ($l in $OldLnks) { Remove-OldShortcut $l }
    foreach ($n in @('TTHostKit', 'TikTokWatch')) { Remove-ItemProperty -Path $RunKey -Name $n -ErrorAction SilentlyContinue }
    foreach ($k in @($AumidKey, $OldAumidKey, $UninstKey)) { if (Test-Path $k) { Remove-Item $k -Recurse -Force -Confirm:$false } }
    Write-Host 'Uninstalled. Your data and settings (%APPDATA%\TTHostKit) were kept.' -ForegroundColor Green
    return
}

Write-Host ''
Write-Host 'Installing TT HostKit' -ForegroundColor White
# version 2.0.0 kept its code in a folder called 'tiktokwatch'; it is 'tthostkit' now, so the old folder would only be dead weight
$Stale = Join-Path $Root 'tiktokwatch'
if ((Test-Path (Join-Path $Root 'tthostkit')) -and (Test-Path $Stale)) { Remove-Item $Stale -Recurse -Force -Confirm:$false -ErrorAction SilentlyContinue }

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
$ff = & $Py -X utf8 -c "import sys; sys.path.insert(0, sys.argv[1]); from tthostkit.paths import find_ffmpeg; print(find_ffmpeg())" $Root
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
    $lnk.Description = "The live host's toolkit"
    $lnk.Save()
}
if (-not $NoRegister) {
Step 'Creating Start Menu shortcut'
New-Shortcut $StartLnk
if (-not $NoDesktop) {
    $desk = Get-DesktopShortcutPath
    if ($desk -eq $DeskLnkThisPC) {
        Step "Creating Desktop shortcut 'TT HostKit ($env:COMPUTERNAME)'"
        Warn "Your Desktop is shared between PCs by OneDrive, and the 'TT HostKit' shortcut on it belongs to another PC. It was left alone."
    } else {
        Step 'Creating Desktop shortcut'
        if (Test-OurShortcut $DeskLnkThisPC) { Remove-Item $DeskLnkThisPC -Force -Confirm:$false }  # no need for two
    }
    New-Shortcut $desk
}
foreach ($l in $OldLnks) { Remove-OldShortcut $l }  # the old name's shortcuts to this app

Step 'Registering Windows notifications'
New-Item -Path $AumidKey -Force | Out-Null
Set-ItemProperty -Path $AumidKey -Name 'DisplayName' -Value 'TT HostKit'
Set-ItemProperty -Path $AumidKey -Name 'IconUri' -Value (Join-Path $Root 'assets\app.png')

if (-not $NoAutostart) {
    Step 'Starting with Windows (change in Settings > General)'
    Remove-ItemProperty -Path $RunKey -Name 'TikTokWatch' -ErrorAction SilentlyContinue
    Set-ItemProperty -Path $RunKey -Name 'TTHostKit' -Value "`"$PyW`" -X utf8 `"$Launcher`" --minimized"
}

Step 'Adding the uninstall entry (Windows Settings > Apps)'
$ver = (& $Py -X utf8 -c "import sys; sys.path.insert(0, sys.argv[1]); import tthostkit; print(tthostkit.__version__)" $Root)
New-Item -Path $UninstKey -Force | Out-Null
$un = if (Test-Path $Setup) { "`"$Setup`" /uninstall" } else { "powershell.exe -NoProfile -ExecutionPolicy Bypass -File `"$(Join-Path $Root 'install.ps1')`" -Uninstall" }
foreach ($kv in @(@('DisplayName', 'TT HostKit'), @('DisplayVersion', "$ver"), @('Publisher', 'KIT'), @('InstallLocation', $Root),
                  @('DisplayIcon', $Icon), @('UninstallString', $un), @('URLInfoAbout', 'https://github.com/tthostkit/tthostkit'))) {
    Set-ItemProperty -Path $UninstKey -Name $kv[0] -Value $kv[1]
}
Set-ItemProperty -Path $UninstKey -Name 'NoModify' -Value 1 -Type DWord
Set-ItemProperty -Path $UninstKey -Name 'NoRepair' -Value 1 -Type DWord
}  # -NoRegister

# --- the old name's program files ---------------------------------------------
if ($RemoveOld) {
    $OldDir = Join-Path $env:LOCALAPPDATA 'Programs\TikTokWatch'
    # only a folder that really holds the old app, and never this one
    if ((Test-Path (Join-Path $OldDir 'launch.pyw')) -and (Test-Path (Join-Path $OldDir 'tiktokwatch')) -and ($OldDir -ne $Root)) {
        Step 'Removing the old TikTok Watch program (data and settings are kept)'
        Get-CimInstance Win32_Process -Filter "Name='pythonw.exe' OR Name='python.exe'" |
            Where-Object { $_.CommandLine -like "*$OldDir*launch.pyw*" } |
            ForEach-Object { Stop-Process -Id $_.ProcessId -Force -Confirm:$false -ErrorAction SilentlyContinue }
        Start-Sleep -Milliseconds 800
        try { Remove-Item $OldDir -Recurse -Force -Confirm:$false } catch { Warn "The old folder could not be removed: $OldDir" }
        foreach ($l in $OldLnks) {
            if (Test-Path $l) {
                $t = (New-Object -ComObject WScript.Shell).CreateShortcut($l)
                if (($t.Arguments + ' ' + $t.TargetPath) -like "*$OldDir*") { Remove-Item $l -Force -Confirm:$false }
            }
        }
        if (Test-Path $OldAumidKey) { Remove-Item $OldAumidKey -Recurse -Force -Confirm:$false }
    }
}

if (-not $SkipTests) {
    Step 'Running self-tests'
    # Windows PowerShell turns any line a program writes to its error output into an error, and with 'Stop'
    # that ended the whole install at the first warning the tests printed. The tests only report here.
    $ErrorActionPreference = 'Continue'
    & $Py -X utf8 -m pytest -q (Join-Path $Root 'tests') 2>&1 | Where-Object { $_ -isnot [Management.Automation.ErrorRecord] } | Select-Object -Last 1
    $ErrorActionPreference = 'Stop'
}

if (-not $NoLaunch) {
    Step 'Starting TT HostKit'
    Stop-App
    Start-Process -FilePath $PyW -ArgumentList @('-X', 'utf8', "`"$Launcher`"") -WorkingDirectory $Root
}
Write-Host ''
Write-Host 'Done. Open "TT HostKit" from the Desktop or Start Menu - it lives in the tray.' -ForegroundColor Green
