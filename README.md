# Maqsad Academy

Maqsad Academy is a Django-based edtech platform for DTM preparation, including diagnostic tests, study plans, and an AI mentor.

## Project setup

1. Create a virtual environment:

```powershell
python -m venv .venv
```

2. Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

3. Install dependencies:

```powershell
pip install -r requirements.txt
```

4. Create a `.env` file with the following variables:

```text
GEMINI_API_KEY=AQ.Ab8RN6Jzx9srl-AcnlzhIYHHi4MtpEQEbkRN98W66qXMqoB8Gw
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
SECRET_KEY=your-secret-key
```

5. Run the server:

```powershell
python manage.py runserver
```

## Important

- Do not commit `.env` to GitHub.
- The repository already ignores `.env`, `.venv/`, `env/`, `.claude/`, and `db.sqlite3`.
- AI Mentor now uses Google Gemini via `GEMINI_API_KEY`.

## Notes

- If you push to GitHub, the SQL database file `db.sqlite3` will remain local and will not be included.
- Use the local `.env` file for credentials and API keys.
