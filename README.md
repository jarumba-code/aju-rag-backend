# AJU Knowledge Management Platform

A persona-aware Retrieval-Augmented Generation (RAG) application for searching university knowledge, answering questions with source context, and managing the knowledge base.

> This repository is an active development project. Do not treat it as production-ready until deployment configuration, authentication, data access controls, operational monitoring and independent security review have been completed.

## What is in the repository

- **Backend:** FastAPI, asynchronous SQLAlchemy, PostgreSQL with pgvector, Redis integration and OpenRouter-compatible LLM access.
- **Frontend:** Next.js 14, React and TypeScript.
- **Knowledge workflows:** document ingestion, chunking, embeddings, retrieval, source-aware answers and persona/visibility handling.
- **Administration:** login, document management, audit events, unanswered-query analytics and suggested questions.
- **Tests:** backend test modules under `backend/test_*.py`.

## Repository layout

```text
.
├── backend/
│   ├── docker-compose.yml
│   ├── requirements.txt
│   ├── src/
│   │   ├── api/
│   │   ├── services/
│   │   ├── auth.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models.py
│   │   └── rag.py
│   └── test_*.py
├── frontend/
│   ├── package.json
│   └── src/
└── .env.example
```

## Prerequisites

- Python 3.10+
- Node.js compatible with the Next.js 14 toolchain
- Docker Compose
- An OpenRouter API key for live LLM requests

## Local setup

### 1. Configure environment

From the repository root:

```bash
cp .env.example backend/.env
```

On Windows PowerShell:

```powershell
Copy-Item .env.example backend/.env
```

Edit `backend/.env`. Set a strong database password, an OpenRouter API key, and a unique JWT signing secret. Generate the JWT secret locally:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Never commit `backend/.env`, real credentials, or production secrets.

### 2. Start PostgreSQL and Redis

```bash
cd backend
docker compose up -d
```

The Compose file starts PostgreSQL with pgvector and Redis. Check container health before starting the API.

### 3. Start the backend

In a second terminal, from the repository root:

```bash
cd backend
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# macOS / Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn src.main:app --reload --host 127.0.0.1 --port 8000
```

API documentation is available at `http://127.0.0.1:8000/docs`.

### 4. Start the frontend

In another terminal:

```bash
cd frontend
npm ci
npm run dev
```

The frontend uses Next.js. Configure any public API URL required by the frontend in its local environment file; do not put server-side secrets in variables prefixed with `NEXT_PUBLIC_`.

## Environment variables

The backend reads its settings from `backend/.env`. Important values include:

| Variable | Purpose |
|---|---|
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`, `POSTGRES_HOST`, `POSTGRES_PORT` | PostgreSQL connection |
| `DATABASE_URL` | Optional complete database URL |
| `REDIS_URL` | Redis connection |
| `OPENROUTER_API_KEY` | LLM provider credential |
| `LLM_MODEL` | OpenRouter model identifier |
| `SECRET_KEY` | JWT signing secret; must be a unique random value of at least 32 characters |
| `ADMIN_PASSWORD_HASH` | Bcrypt hash for the initial administrator password |
| `ADMIN_API_KEY` | Optional administrative API key; keep private |
| `CORS_ORIGINS` | Comma-separated list of trusted frontend origins |

The JWT secret is intentionally unset in the example configuration. The backend rejects missing or weak signing secrets rather than silently using a public default.

## Testing

The backend currently uses standalone test scripts and integration checks rather than a pytest-discovered suite. Install the separate test dependencies and follow [backend/TESTING.md](backend/TESTING.md):

```bash
cd backend
python -m pip install -r requirements-test.txt
python test_admin_auth.py
python test_streaming.py
```

Database-backed retrieval, ingestion and persona-visibility scripts require a disposable PostgreSQL/pgvector environment. The live admin HTTP smoke test requires an explicitly supplied test-account password and does not change passwords unless that behavior is separately enabled. Do not run integration tests against production data.

## Security and deployment

- Use unique secrets for every environment and rotate any credential previously committed to Git.
- Keep secrets in your deployment provider's secret manager.
- Use HTTPS and exact CORS origin allowlists in deployed environments.
- Review database migrations, backups, rate limiting, admin access controls and privacy obligations before handling real student data.
- Do not describe the system as production-ready until deployment and security checks have been independently verified.

## License

MIT
