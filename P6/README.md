# P6 — TLS chat demo (server + GUI client)

This folder contains a simple TLS server and a GUI client that demonstrate an encrypted chat (server simply relays encrypted bytes). Files in this folder:

- `server.py` — TLS server using Python's `ssl` + `socket`. Binds to `127.0.0.1:12345` in the provided script.
- `client.py` — GUI client that uses `tkinter` and `cryptography.Fernet` for end-to-end encryption (derives a Fernet key from a passphrase).
- `key.pem`, `cert.pem` — demo private key and self-signed certificate (included only for local testing). **These are sensitive and should not be committed to public repos.**

Security notes

- The included `key.pem` is a private RSA key. Do NOT publish this in a public repository. Remove it from git history if you already committed it. Prefer generating ephemeral/test keys locally.
- The server accepts TLS connections using the provided cert. The server does not perform client authentication — it simply relays received bytes to other clients. This is a demo and not secure for production use.
- The client additionally performs application-layer E2EE using a shared passphrase-derived Fernet key. The demo uses a hard-coded passphrase (`secretpass`) — change that for real testing.

Dependencies

- Python 3.8+
- `cryptography` package for Fernet (install with `pip install cryptography`)
- `tkinter` (usually comes with CPython; on some systems you may need to install OS-level packages)

How to run (local testing)

1. Create and activate a virtual environment:

   pwsh
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1

2. Install requirements:

   pip install cryptography

3. Start the server (in one terminal):

   python P6/server.py

4. Start the client GUI (in another terminal or run twice to get two clients):

   python P6/client.py

You can start two GUI windows to simulate two clients (the sample `client.py` creates two client panels if run as-is). Messages are encrypted with Fernet before being sent. The server relays encrypted bytes and cannot decrypt them without the passphrase.

Optional: regenerate a self-signed certificate (recommended for local testing)

Use OpenSSL to generate a new key/cert pair:

```powershell
openssl req -x509 -newkey rsa:2048 -nodes -keyout key.pem -out cert.pem -days 365 -subj "/CN=localhost"
```

Then restart the server.

If you want, I can: remove the included keys from git history, add a small requirements.txt, or add a safer example that uses per-client auth. Tell me which.
