@echo off
setlocal EnableExtensions DisableDelayedExpansion
chcp 65001 >nul
pushd "%~dp0" || (pause & exit /b 1)
set "PYTHONUTF8=1"
set "PYTHONHOME="
set "PYTHONPATH="
set "PYGAME_HIDE_SUPPORT_PROMPT=1"
set "PY=.venv\Scripts\python.exe"
set "PROBE=import sys, tkinter; sys.exit(sys.version_info[:2] != (3, 12) or sys.maxsize < 2**32)"

echo [1/5] Kiểm tra Python 3.12 và môi trường SketchMotion...
if exist "%PY%" goto check_env
call :find_python
if not errorlevel 1 goto create_env

where.exe winget.exe >nul 2>&1 || goto need_python
echo Không tìm thấy Python 3.12 64-bit có Tk. Đang cài cho tài khoản này bằng WinGet...
winget install --id Python.Python.3.12 --exact --source winget --scope user --architecture x64 --silent
if not "%errorlevel%"=="0" goto need_python
call :find_python
if errorlevel 1 goto need_python

:create_env
echo Đang tạo thư mục .venv...
"%BASE%" %VERSION% -I -X utf8 -m venv .venv
if errorlevel 1 goto bad_env

:check_env
if not exist ".venv\pyvenv.cfg" goto bad_env
if not exist ".venv\Scripts\pythonw.exe" goto bad_env
"%PY%" -I -c "%PROBE%"
if errorlevel 1 goto bad_env
echo Lần đầu cần tải khoảng 3,6 GB dữ liệu mô hình, chưa tính thư viện và PyTorch.
echo Vui lòng giữ cửa sổ này mở. Có thể chạy lại nếu mạng bị ngắt.
"%PY%" -B -u -m tools.setup_windows
if not "%errorlevel%"=="0" goto install_error

echo [5/5] Đã kiểm tra đủ 9 mô hình. Đang tạo lối tắt...
rem Mở thẳng pythonw để Windows không tạo cửa sổ dòng lệnh, kể cả lúc khởi động.
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -NonInteractive -Command ^
  "$ErrorActionPreference = 'Stop';" ^
  "$name = 'Mở SketchMotion.lnk'; $path = Join-Path $PWD.Path $name;" ^
  "if (-not (Test-Path -LiteralPath $path)) { [IO.File]::Create($path).Dispose() };" ^
  "$link = (New-Object -ComObject Shell.Application).Namespace($PWD.Path).ParseName($name).GetLink;" ^
  "$link.Path = Join-Path $PWD.Path '.venv\Scripts\pythonw.exe';" ^
  "$link.WorkingDirectory = $PWD.Path;" ^
  "$link.Arguments = '-E -B -X utf8 main.py';" ^
  "$link.Save()"
if errorlevel 1 echo Không tạo được lối tắt. Bạn vẫn có thể dùng SketchMotion.cmd.
echo Cài đặt hoàn tất. Nhấp đúp SketchMotion.cmd để chạy ứng dụng.
popd
exit /b 0

:find_python
set "BASE=py"
set "VERSION=-3.12"
py -3.12 -I -c "%PROBE%" >nul 2>&1 && exit /b 0
set "VERSION="
set "BASE=%LocalAppData%\Programs\Python\Python312\python.exe"
"%BASE%" -I -c "%PROBE%" >nul 2>&1 && exit /b 0
for %%P in (python.exe) do set "BASE=%%~$PATH:P"
if not defined BASE exit /b 1
if /i "%BASE%"=="%LocalAppData%\Microsoft\WindowsApps\python.exe" exit /b 1
"%BASE%" -I -c "%PROBE%" >nul 2>&1
exit /b %errorlevel%

:need_python
echo Hãy cài Python 3.12 64-bit có Tcl/Tk từ https://www.python.org/downloads/release/python-31210/
echo Sau đó mở lại CaiDat.bat.
goto failed

:bad_env
echo Kiểm tra Python 3.12 64-bit có Tcl/Tk và quyền ghi vào thư mục dự án.
echo Nếu .venv cũ bị lỗi, hãy đổi tên thư mục đó rồi mở lại CaiDat.bat.
goto failed

:install_error
echo Chưa cài đủ SketchMotion. Xem lỗi ở trên, kiểm tra mạng và dung lượng đĩa.
echo Chạy lại CaiDat.bat để tiếp tục. Các mô hình đã kiểm tra sẽ được giữ lại.

:failed
echo Cài đặt chưa hoàn tất. Vui lòng xem thông báo lỗi ở trên.
popd
pause
exit /b 1
