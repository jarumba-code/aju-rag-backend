# Backend testing guide

The backend currently uses a mixture of standalone Python test scripts and live integration checks. It is **not** a pytest suite; do not run `python -m pytest` and assume these scripts will be discovered or executed.

## Install test dependencies

From `backend/`:

```bash
python -m pip install -r requirements-test.txt
```

## Local/mock tests

Run the standalone tests from the `backend/` directory:

```bash
python test_admin_auth.py
python test_streaming.py
```

These scripts use mocked dependencies and a FastAPI TestClient. They are the safest starting point for local regression checks.

## Database-backed integration tests

The following scripts interact with the configured database and may create/delete test rows:

```bash
python test_persona_visibility.py
python test_retrieval.py
python test_ingest_retraction.py
```

Run them only against a disposable development/test PostgreSQL database with pgvector and the required embedding/LLM configuration. Back up or isolate any data you care about. Do not point these scripts at production data.

## Live admin HTTP smoke test

The live authentication script targets `http://127.0.0.1:8000` by default. It requires a disposable test administrator password supplied through the `ADMIN_TEST_PASSWORD` environment variable:

```bash
# PowerShell
$env:ADMIN_TEST_PASSWORD = "<disposable-test-account-password>"
python test_admin_auth_live.py
```

The script refuses non-local targets unless `ADMIN_TEST_ALLOW_REMOTE=1` is explicitly set. It does not change the administrator password by default.

Password-change lifecycle checks are destructive and are disabled by default. To opt in, configure a disposable staging administrator account and set both `ADMIN_TEST_ALLOW_PASSWORD_CHANGE=1` and `ADMIN_TEST_NEW_PASSWORD`. The script attempts to restore the original password in a cleanup block; still use a disposable account and be prepared to reset it manually if the service becomes unavailable during cleanup.

## Test evidence

Record the exact command, commit SHA, environment and result. Do not label database-backed or live tests as passing unless they were actually executed against the intended test environment.
