@echo off
rem Starts IoT API Data Logger in its own window (no console window stays open).
cd /d "%~dp0"
where pyw >nul 2>nul && (start "" pyw -3 main.py & exit /b)
where pythonw >nul 2>nul && (start "" pythonw main.py & exit /b)
echo Python was not found. Install Python 3.10 or newer from python.org, then run: pip install -r requirements.txt
pause
