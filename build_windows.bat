@echo off
setlocal
cd /d "%~dp0"

echo [1/4] Creating build environment...
py -3 -m venv .venv
if errorlevel 1 goto :error

echo [2/4] Installing dependencies...
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
if errorlevel 1 goto :error
pip install -r requirements.txt
if errorlevel 1 goto :error

echo [3/4] Building standalone executable...
pyinstaller --noconfirm --clean --onefile --windowed ^
  --name RobrunESP ^
  --collect-all PySide6 ^
  --collect-all cv2 ^
  main.py
if errorlevel 1 goto :error

echo [4/4] Build complete.
echo Your executable is: dist\RobrunESP.exe
echo.
echo Note: this is a normal desktop overlay, not an anti-cheat bypass.
pause
exit /b 0

:error
echo.
echo Build failed. Check the error messages above.
pause
exit /b 1
