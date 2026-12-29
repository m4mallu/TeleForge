@echo off
setlocal DisableDelayedExpansion
cd /d "%~dp0"
set "BUILD_FLAGS="
:args
if "%~1"=="" goto run
if /i "%~1"=="--installer-only" (
 set "BUILD_FLAGS=%BUILD_FLAGS% -InstallerOnly"
 shift
 goto args
)
if /i "%~1"=="--no-install" (
 set "BUILD_FLAGS=%BUILD_FLAGS% -NoInstall"
 shift
 goto args
)
if /i "%~1"=="--no-open" (
 set "BUILD_FLAGS=%BUILD_FLAGS% -NoOpen"
 shift
 goto args
)
echo Unknown argument: %~1
exit /b 2
:run
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0build-windows.ps1" %BUILD_FLAGS%
set "BUILD_RC=%ERRORLEVEL%"
if not defined CI pause
exit /b %BUILD_RC%
