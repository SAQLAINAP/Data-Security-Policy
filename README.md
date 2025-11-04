# DSP lab — Project overview

This workspace contains a collection of small example/python scripts and lightweight projects used for learning and demos (digital signal processing, security examples, utilities). The repo is not a single application; instead it contains several independent example folders. This README points you to the main folders and how to run the contained examples.

Folders and important files

- `p1/` — small example(s) and a `dsp/` virtualenv (local). See `p1/README.md`.
- `p2/`, `p3/`, `p4/` — small one-file examples. See each subfolder README.
- `p5/` — example with a phishing dataset CSV. See `p5/README.md`.
- `P6/` — simple TLS chat demo (server + GUI client). Contains `server.py`, `client.py`, `key.pem`, `cert.pem`. See `P6/README.md` for security notes and run instructions.
- `P8/` — public/private key and a sign/verify script. See `P8/README.md`.
- `p8b/` — app and client GUI; short notes in `p8b/README.md`.
- `p9/` — another small app plus a `dsp/` virtualenv. See `p9/README.md`.
- `abc.txt`, `sample_vulnerable_code.py`, `URL_dataset[1].csv` — small files at repo root.

Notes and recommendations

- Sensitive files: some folders include private keys and certificates (for local demos). Do not commit real private keys to any public repository. The repository `.gitignore` has been updated to help avoid accidentally committing `*.pem` files and virtualenv artifacts.
- Virtual environments: several `dsp/` folders are local virtualenvs. They are ignored by `.gitignore`; create your own venv when running code.
- Use a dedicated virtual environment and install dependencies per-folder when trying scripts.

If you want a specific example expanded (tests, packaging, or running instructions turned into scripts), tell me which one and I will add more details or a small run harness.
