@echo off
cd /d "%~dp0"

echo Creating the program environment...
python -m venv .venv
if errorlevel 1 (
  echo.
  echo Python was not found. Install Python first and tick "Add python.exe to PATH", then run this file again.
  pause
  exit /b 1
)

echo Installing libraries. This can take a few minutes...
".venv\Scripts\python.exe" -m pip install -r requirements.txt --default-timeout=120 --retries 15
if errorlevel 1 (
  echo.
  echo Installing libraries failed. Check the internet connection and run this file again.
  pause
  exit /b 1
)

if not exist .env copy .env.example .env >nul

echo.
echo Done.
echo Next: open the file named .env with Notepad and write the database password. See INSTALL.md.
pause
