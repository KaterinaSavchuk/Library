# FastAPI Library API (Authors / Books) + simple Token Auth

This project exposes a REST API via FastAPI.
It is not a "site with pages" — you view and test it via Swagger UI.

## 1) Create venv + install dependencies

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

## 2) Run

From the project root (the folder that contains the `DB` package):

```bash
python -m uvicorn DB.main:app --reload
```

## 3) Open Swagger UI

- http://127.0.0.1:8000/docs

## Notes

- SQLite DB (`library.db`) is stored next to `DB/database.py` so it works regardless of your current folder.
- Auth is simplified: user passwords are stored as bcrypt hashes in `users.password`.
- Token is issued via `/token` (OAuth2 password flow) and checked in `/protected`.
