# Browser Automation Service

## Architecture Overview

```
┌──────────┐     ┌───────────┐     ┌────────────────┐     ┌───────────────────┐
│  Client   │────▶│  FastAPI   │────▶│  Celery Tasks   │────▶│ Backend Modules   │
│           │◀────│  (routes)  │     │  (Redis broker) │     │ (Playwright)      │
└──────────┘     └───────────┘     └────────────────┘     └───────────────────┘
  HTTP POST        returns            async execution        one module per
  + params         task_id            one task per           gaming platform
                   immediately        endpoint
```

**Request flow:**
1. Client POSTs to an endpoint (e.g. `/recharge`)
2. FastAPI validates input and enqueues a Celery task
3. Client gets back a `task_id` immediately
4. Celery worker picks up the task and dispatches to the correct backend module
5. Backend module gets a browser context, handles login/session, runs the action
6. Result is stored in Redis, retrievable via `GET /task/{task_id}`

**Browser architecture:**
- One shared Chromium instance (singleton `BrowserManager`)
- Each task gets an isolated `BrowserContext`
- Storage state (cookies/localStorage) is saved per-backend as JSON
- On subsequent runs, storage state is restored to skip login

## Running

```bash
# Install deps
pip install -r requirements.txt
playwright install chromium

# Start Redis
redis-server

# Start FastAPI
uvicorn app.main:app --reload --port 8000

# Start Celery worker (in another terminal)
celery -A app.core.celery_app worker --loglevel=info --pool=solo
```

## API Usage

```bash
# Create accounts
curl -X POST http://localhost:8000/create \
  -H "Content-Type: application/json" \
  -d '{"backend_name": "orionstars", "number_of_accounts": 5}'
# → {"task_id": "abc-123", "status": "queued"}

# Check result
curl http://localhost:8000/task/abc-123
# → {"task_id": "abc-123", "status": "SUCCESS", "result": {...}}
```

## Adding a New Backend

1. Create a new folder: `app/backends/<name>/`
2. Copy the structure from any existing backend (e.g. `orionstars/`)
3. Update these files:
   - `config.py` – Set real URLs, credentials, and CSS selectors
   - `login.py` – Implement login detection and execution for the site
   - `actions.py` – Implement the 5 action methods (create, recharge, withdraw, reset_password, freeplay)
   - `storage.py` – Usually no changes needed (just update `BACKEND_NAME`)
   - `automation.py` – Usually no changes needed (update imports)
   - `utils.py` – Add any site-specific helpers
4. Add the backend name to `supported_backends` in `app/core/config.py`
5. That's it – the registry auto-discovers backends by module path.
