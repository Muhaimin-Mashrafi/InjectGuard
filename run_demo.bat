@echo off
cd /d "%~dp0"
if not exist .venv python -m venv .venv || goto :fail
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
