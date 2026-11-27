# NetPulse

A small FastAPI device-monitoring API with in-memory or MySQL storage.

## Run

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` and `http://127.0.0.1:8000/openapi.json`.

## Test

```bash
python -m pytest -q
```

By default, device and alert state is held in memory and resets when the server restarts.

## MySQL setup

Install and start MySQL, and create a database and user with permission to manage its tables. Copy `.env.example` to `.env` and update the connection settings. `DATABASE_URL`, when set, takes precedence over the individual `MYSQL_*` settings; update it as well or remove it to use those settings. URL-encode special characters in credentials when using `DATABASE_URL`.

With the virtual environment activated, apply the included migrations before starting the API:

```bash
alembic upgrade head
alembic current
uvicorn app.main:app --reload
```

The example selects MySQL with `NETPULSE_STORAGE=mysql`. Set it to `memory` to use the in-memory repository. MySQL data survives application restarts; the database must be available to use MySQL storage.

The initial migration creates the device and alert tables. A second migration adds an optional `location` column without changing the API contract. To exercise schema evolution:

```bash
alembic downgrade -1
alembic upgrade head
alembic history
```

For later model changes, generate and review a new migration with `alembic revision --autogenerate -m "describe change"`, then apply it with `alembic upgrade head`. The included revisions are already provided and should not be regenerated.

## Verify the API

In `/docs`, register a device using the example request body, then patch its status to `offline` twice. `GET /alerts` should show one alert for that device; registering the same ID again returns 409. Registering a device initially offline does not create an alert. `GET /health` returns `{"status":"ok"}`.

FastAPI generates `/openapi.json` from the routes and Pydantic models, including request examples and documented 404 and 409 responses.

## Architecture

Routes translate HTTP requests and errors. The service enforces device rules and calls the event hook for online-to-offline transitions. Repositories handle storage, allowing the same service to work with in-memory or MySQL data. Alembic tracks and applies database schema changes. The test suite uses isolated in-memory repositories and temporary SQLite databases; run the MySQL migration and persistence checks against a real MySQL server as well.
