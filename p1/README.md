# p1 — small example

Files
- `1.py` — small example script (inspect the file for details).
- `dsp/` — local virtualenv placed inside this folder (do not commit).

How to run
1. Create and activate a venv at the workspace root or inside this folder:

   pwsh
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1

2. Install any dependencies shown in the script (if any). Then run:

   python 1.py

Notes
- The `dsp/` subfolder appears to be a local virtual environment; it is ignored by `.gitignore` to avoid accidental commits.
