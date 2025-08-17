# To‑Do (Flask)

A tiny but production‑minded Flask to‑do app to learn CRUD, data modeling, testing, and deployment.

## Quickstart

```bash
# 1) Create & activate a virtual env
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# 2) Install deps
pip install -r requirements.txt

# 3) Run
flask --app app run --debug
# visit http://127.0.0.1:5000
```

## Test, Lint, Type‑check
```bash
pytest -q
ruff check .
black --check .
mypy --ignore-missing-imports .
```

## Deploy (Render/Railway/Heroku‑like)
Use `gunicorn app:app` as the start command. Add `SECRET_KEY` as an env var.
