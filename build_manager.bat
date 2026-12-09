@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" py -3 -m venv .venv
call ".venv\Scripts\activate.bat"
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install "pyinstaller>=6.8,<7.0"
pyinstaller --noconfirm --clean --onefile --windowed --name ARN-Manager manager_app.py
echo.
echo Executable created at dist\ARN-Manager.exe
pause
