# micro_blog_api

FastAPI backend for MicroBlogging app. Uses SQLModel and PostgreSQL in production.

Run locally (SQLite default):

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
