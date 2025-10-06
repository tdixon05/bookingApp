# Serene Spa Backend

FastAPI + SQLAlchemy API powering appointment booking and reminders.

## Local Development

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
cp ../.env.example .env
uvicorn app.main:app --reload
```
