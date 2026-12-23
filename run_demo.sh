#!/bin/sh
cd "$(dirname "$0")" || exit 1
[ -d .venv ] || python3 -m venv .venv || exit 1
. .venv/bin/activate
pip install -q -r requirements-demo.txt || exit 1
if [ ! -f results/baseline.joblib ]; then
  echo "Training the small model once. This downloads data and takes a while."
  python -m cvshield.baseline || echo "Training failed: the demo will use the simple keyword list."
fi
python cvshield_app.py
