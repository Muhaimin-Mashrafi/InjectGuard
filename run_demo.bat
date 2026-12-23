@echo off
cd /d "%~dp0"
set PYTHONUTF8=1
set PYTHONUNBUFFERED=1
set PY=python
if exist "%LOCALAPPDATA%\Programs\Python\Python313\python.exe" set PY="%LOCALAPPDATA%\Programs\Python\Python313\python.exe"
if not exist results mkdir results
if not exist .venv %PY% -m venv .venv || goto :fail
call .venv\Scripts\activate.bat
pip install -q -r requirements-demo.txt || goto :fail
if not exist results\baseline.joblib (
  echo Training the small model once. This downloads data and takes a while.
  python -m cvshield.baseline || echo Training failed: the demo will use the simple keyword list.
)
python cvshield_app.py
goto :eof
:fail
echo Setup failed. Check that Python is installed and the internet is on.
pause
