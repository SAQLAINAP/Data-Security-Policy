# P8 — RSA sign/verify demo

Files
- `private_key.pem` — RSA private key (sensitive)
- `public_key.pem` — RSA public key
- `sign_verify.py` — script demonstrating how to sign and verify messages/files.

Security notes

- Keep `private_key.pem` secret. Do not publish private keys in public repositories.
- Use secure key storage (HSM, OS key store, or environment-managed secrets) for real applications.

How to run

1. Create and activate a virtual environment.
2. Install `cryptography` if required:

   pip install cryptography

3. Run the script:

   python P8/sign_verify.py

If you want, I can add a script to rotate keys, or a small test harness that shows sign/verify with sample data.
