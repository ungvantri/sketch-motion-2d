@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "PYTHON=%~dp0.venv\Scripts\pythonw.exe"
if not exist "%PYTHON%" goto not_installed
set "PYGAME_HIDE_SUPPORT_PROMPT=1"
if "%~1"=="" (
    start "" /D "%~dp0." "%PYTHON%" -E -B -X utf8 main.py
) else (
    start "" /D "%~dp0." "%PYTHON%" -E -B -X utf8 main.py "%~f1"
)
exit /b %errorlevel%

:not_installed
chcp 65001 >nul
start "" "%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -NonInteractive -WindowStyle Hidden -Command ^
  "Add-Type -AssemblyName System.Windows.Forms; [Windows.Forms.MessageBox]::Show('Hãy chạy CaiDat.bat để cài đặt trước khi mở SketchMotion.', 'SketchMotion')"
exit /b 1
