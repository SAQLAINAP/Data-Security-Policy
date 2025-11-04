# p9 — app

Files
- `app.py` — main app file.
- `dsp/` — a local virtualenv inside this folder (ignored by `.gitignore`).

How to run

1. Create and activate a venv or use the provided local `dsp/` environment (not recommended to commit).
2. Install requirements (if the app uses external libs such as pandas, numpy, plotly, install them):

   pip install -r requirements.txt

3. Run the app:

   python app.py

Notes
- If you want I can add a `requirements.txt` or containerized run instructions.
