@echo off
rem Builds dist\Taura\Taura.exe on this PC. Needs Python 3.12.
python -m pip install -r requirements.txt pyinstaller
pyinstaller --noconfirm --clean taura.spec
echo.
echo Done. The app is in dist\Taura\Taura.exe
pause
