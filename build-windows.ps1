# Windows PowerShell 5.1 compatible. ExecutionPolicy override is process-local.
param([switch]$InstallerOnly, [switch]$NoInstall, [switch]$NoOpen)
# Also accept the existing BAT command-line spelling.
foreach ($arg in $args) {
    switch ($arg) {
        '--installer-only' { $InstallerOnly = $true }
        '--no-install' { $NoInstall = $true }
        '--no-open' { $NoOpen = $true }
        default { throw "Unknown argument: $arg" }
    }
}
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$logDir = Join-Path $PSScriptRoot 'build-logs'
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
$log = Join-Path $logDir ('build-' + (Get-Date -Format 'yyyyMMdd-HHmmss-fff') + '.log')
function Invoke-Checked([string]$Exe, [string[]]$Arguments) {
    Write-Host "Running: $Exe $($Arguments -join ' ')"
    & $Exe @Arguments | Out-Host
    if ($LASTEXITCODE -ne 0) { throw "Command failed (exit $LASTEXITCODE): $Exe" }
}
function Find-Python {
    $candidates = @()
    if ($env:TELEFORGE_PYTHON) { $candidates += $env:TELEFORGE_PYTHON }
    $launcher = Get-Command py.exe -ErrorAction SilentlyContinue
    if ($launcher) {
        try {
            $p = & $launcher.Source -3.12 -c 'import sys; print(sys.executable)' 2>$null
            if ($LASTEXITCODE -eq 0) { $candidates += $p }
        } catch { Write-Verbose 'Python launcher did not resolve Python 3.12.' }
    }
    foreach ($key in @('HKCU:\Software\Python\PythonCore\3.12\InstallPath','HKLM:\Software\Python\PythonCore\3.12\InstallPath','HKLM:\Software\WOW6432Node\Python\PythonCore\3.12\InstallPath')) {
        if (Test-Path $key) {
            $reg = Get-Item $key
            $exePath = $reg.GetValue('ExecutablePath')
            if ($exePath) { $candidates += $exePath }
            $installPath = $reg.GetValue('')
            if ($installPath) { $candidates += Join-Path $installPath 'python.exe' }
        }
    }
    foreach ($base in @($env:ProgramFiles, $env:ProgramW6432, $env:SystemDrive, "$env:LOCALAPPDATA\Programs\Python")) {
        if ($base) { $candidates += Join-Path $base 'Python312\python.exe' }
    }
    foreach ($name in @('python.exe','python3.12.exe')) {
        foreach ($cmd in @(Get-Command $name -All -ErrorAction SilentlyContinue)) {
            if ($cmd.Source -and $cmd.Source -notlike '*\WindowsApps\*') { $candidates += $cmd.Source }
        }
    }
    # Avoid embedded double quotes in native -c arguments: Windows PowerShell 5.1
    # can strip them. sys.maxsize distinguishes 32-bit and 64-bit Python.
    $probe = 'import sys; print(sys.executable); print(sys.version); sys.exit(0 if sys.version_info[:2]==(3,12) and sys.maxsize>2**32 else 1)'
    foreach ($candidate in @($candidates | Where-Object { $_ } | Select-Object -Unique)) {
        $p = ([string]$candidate).Trim().Trim([char]34)
        if (Test-Path -LiteralPath $p -PathType Leaf) {
            Write-Host "Checking Python candidate: $p"
            try {
                $result = & $p -c $probe 2>&1
                $probeExit = $LASTEXITCODE
                $result | Out-Host
                if ($probeExit -eq 0) { return (Get-Item -LiteralPath $p).FullName }
                Write-Host "Python candidate rejected (exit $probeExit)." -ForegroundColor Yellow
            } catch { Write-Host "Python candidate failed: $_" -ForegroundColor Yellow }
        }
    }
    return $null
}
function Find-Inno {
    $candidates = @()
    if ($env:ISCC) { $candidates += $env:ISCC }
    $cmd = Get-Command ISCC.exe -ErrorAction SilentlyContinue
    if ($cmd) { $candidates += $cmd.Source }
    foreach ($base in @($env:ProgramFiles, ${env:ProgramFiles(x86)}, $env:ProgramW6432, "$env:LOCALAPPDATA\Programs", $env:LOCALAPPDATA)) {
        if ($base) { foreach ($v in @(7,6)) { $candidates += Join-Path $base "Inno Setup $v\ISCC.exe" } }
    }
    foreach ($root in @('HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall','HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall','HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall')) {
        foreach ($item in (Get-ItemProperty "$root\*" -ErrorAction SilentlyContinue)) {
            if ($item.DisplayName -like 'Inno Setup*' -and $item.InstallLocation) { $candidates += Join-Path $item.InstallLocation 'ISCC.exe' }
        }
    }
    foreach ($p in $candidates) {
        if ($p -and (Test-Path -LiteralPath $p -PathType Leaf)) {
            # ISCC file-version metadata can differ from the installed product version.
            # Accept the discovered compiler; its actual compilation exit code is authoritative.
            return (Get-Item -LiteralPath $p).FullName
        }
    }
    return $null
}
function Test-Administrator {
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($identity)
    return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}
function Install-Prerequisite([string]$Name,[string]$Id,[string]$Url) {
    Write-Host "$Name is missing. Manual download: $Url"
    if ($NoInstall -or $env:CI) { throw 'Automatic installation disabled; provision prerequisites and retry.' }
    $winget = Get-Command winget.exe -CommandType Application -ErrorAction SilentlyContinue
    if (-not $winget) { throw 'Windows Package Manager (winget) not found. Use the manual download above and retry.' }
    $answer = Read-Host "Install $Name for all users using winget now (administrator approval may be required)? [y/N]"
    if ($answer -notmatch '^(y|yes)$') { throw 'Installation declined. No further build steps performed.' }
    # Elevate only the approved prerequisite installation, not the build script.
    # All arguments are fixed package IDs/options; no project data enters the elevated command.
    $installArgs = @('install','--id',$Id,'--exact','--source','winget','--scope','machine','--accept-package-agreements','--accept-source-agreements','--disable-interactivity')
    if ($Id -eq 'Python.Python.3.12') { $installArgs += @('--architecture','x64') }
    Write-Host "Running: $($winget.Source) $($installArgs -join ' ')"
    if (Test-Administrator) {
        Write-Host 'Administrator privileges already available.'
        & $winget.Source @installArgs | Out-Host
        $installExit = $LASTEXITCODE
    } else {
        Write-Host 'Requesting Windows administrator approval for this prerequisite only.' -ForegroundColor Yellow
        try {
            $process = Start-Process -FilePath $winget.Source -ArgumentList $installArgs -Verb RunAs -Wait -PassThru -ErrorAction Stop
            $installExit = $process.ExitCode
        } catch {
            throw "Elevated prerequisite installation could not start (UAC declined or launch failed): $_. Use $Url to install manually and retry."
        }
        Write-Host "Elevated winget process exited with code $installExit. Its console output is not captured in this build transcript."
    }
    if ($installExit -ne 0) {
        Write-Warning "Winget returned $installExit. Checking whether the prerequisite is available before deciding whether to fail."
    }
    # Refresh PATH for packages installed during this PowerShell session.
    $env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User') + ';' + $env:Path
}
$rc = 1
Start-Transcript -Path $log | Out-Null
try {
    if ($InstallerOnly -and -not (Test-Path 'dist\TeleForge\TeleForge.exe' -PathType Leaf)) { throw 'Compiled application missing. Run a full build first.' }
    # Preflight is read-only: discover both dependencies before any installation.
    $python = Find-Python
    $iscc = Find-Inno
    Write-Host '=== TeleForge prerequisite check ==='
    if ($python) { Write-Host "[OK] Python 3.12 x64: $python" -ForegroundColor Green }
    elseif ($InstallerOnly) { Write-Host '[SKIP] Python 3.12 x64 not found; not required for installer-only.' }
    else { Write-Host '[MISSING] Python 3.12 x64' -ForegroundColor Yellow }
    if ($iscc) { Write-Host "[OK] Inno Setup: $iscc" -ForegroundColor Green }
    else { Write-Host '[MISSING] Inno Setup compiler' -ForegroundColor Yellow }
    if ($iscc -and ($python -or $InstallerOnly)) {
        Write-Host 'All required build prerequisites detected. Skipping prerequisite installation.'
    } else {
        if ($NoInstall -or $env:CI) { throw 'Required prerequisites missing; automatic installation disabled.' }
        if (-not $InstallerOnly -and -not $python) {
            Install-Prerequisite 'Python 3.12 (64-bit)' 'Python.Python.3.12' 'https://www.python.org/downloads/windows/'
        }
        # Recheck after any installation, before asking to install another package.
        $python = Find-Python
        $iscc = Find-Inno
        if (-not $InstallerOnly -and -not $python) { throw 'Python 3.12 x64 not detected. Reopen CMD or set TELEFORGE_PYTHON to python.exe.' }
        if (-not $iscc) {
            Install-Prerequisite 'Inno Setup 6 or 7' 'JRSoftware.InnoSetup' 'https://jrsoftware.org/isdl.php'
        }
    }
    Write-Host '=== Final prerequisite verification ==='
    $python = Find-Python
    $iscc = Find-Inno
    if (-not $iscc) { throw 'Inno Setup compiler not detected. Set ISCC to the full compiler path and retry.' }
    Write-Host "[OK] Inno Setup: $iscc"
    if ($python) { Write-Host "[OK] Python: $python" }
    elseif (-not $InstallerOnly) { throw 'Python 3.12 x64 not detected. Set TELEFORGE_PYTHON to python.exe and retry.' }
    else { Write-Host '[SKIP] Python not required for installer-only.' }
    if (-not $InstallerOnly) {
        Invoke-Checked $python @('-m','venv','--clear','.venv')
        $venv = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
        Invoke-Checked $venv @('-m','pip','install','-r','requirements.txt')
        Invoke-Checked $venv @('-m','unittest','discover','-s','tests','-v')
        Invoke-Checked $venv @('-m','PyInstaller','--noconfirm','--clean','--windowed','--name','TeleForge','--icon','teleforge\assets\teleforge.ico','--add-data','teleforge\assets\teleforge.ico;assets','--add-data','teleforge\assets\teleforge.png;assets','--add-data','teleforge\help;help','--add-data','teleforge\runtime.py;.','--add-data','teleforge\quiz_engine.py;.','teleforge\main.py')
    }
    if (-not (Test-Path 'dist\TeleForge\TeleForge.exe' -PathType Leaf)) { throw 'Compiled application missing.' }
    if (-not (Test-Path 'dist\TeleForge\_internal\help\getting-started.pdf' -PathType Leaf) -and -not (Test-Path 'dist\TeleForge\help\getting-started.pdf' -PathType Leaf)) { throw 'Bundled help missing from compiled application. Run a full build, not installer-only.' }
    if (Test-Path 'release\TeleForge-Setup.exe') { Remove-Item 'release\TeleForge-Setup.exe' -Force }
    Invoke-Checked $iscc @('installer\TeleForge.iss')
    if (-not (Test-Path 'release\TeleForge-Setup.exe' -PathType Leaf)) { throw 'Installer output missing.' }
    Write-Host "Installer: $PSScriptRoot\release\TeleForge-Setup.exe"
    $rc = 0
    if (-not $NoOpen -and -not $env:CI) { Start-Process explorer.exe -ArgumentList ('"' + (Join-Path $PSScriptRoot 'release') + '"') -ErrorAction SilentlyContinue }
} catch {
    Write-Host "Build failed: $_" -ForegroundColor Red
} finally {
    Write-Host "Build log: $log"
    Stop-Transcript | Out-Null
}
exit $rc
