# NetPulse

A small FastAPI device-monitoring API using in-memory storage.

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

Device and alert state is held in memory and resets whenever the server process restarts.
