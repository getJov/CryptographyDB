# CryptographyDB

CryptographyDB is a Flask and MySQL demo project for practicing password hashing, salting, and peppering.

## Local Environment

Copy `.env.example` to `.env` and replace every placeholder before running the app.

```bash
cp .env.example .env
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Generate new secret values with:

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

Use one generated value for `SECRET_KEY` and another for `PEPPER`. Never commit `.env`.
