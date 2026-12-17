@echo off
setlocal
cd /d "%~dp0"
set "runtime=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
if not exist "%runtime%" set "runtime=python"
if /i "%~1"=="terminal" (
    "%runtime%" -B preview.py
    exit /b
)
start "" "%~dp0index.html"
