@echo off
setlocal
set "INPUT=%~f1"
pushd "%~dp0" || exit /b 1
set "PYTHONUTF8=1"
set "PYGAME_HIDE_SUPPORT_PROMPT=1"
set "PYTHON=python"
if exist ".venv\Scripts\python.exe" set "PYTHON=.venv\Scripts\python.exe"
if not defined INPUT (
    "%PYTHON%" main.py
) else (
    "%PYTHON%" main.py --image "%INPUT%"
)
set "RESULT=%ERRORLEVEL%"
popd
if not "%RESULT%"=="0" pause
exit /b %RESULT%
