# Browser Automation Service

Async browser automation service for gaming platforms. FastAPI receives requests, arq (async Redis queue) manages task distribution, and Playwright drives headless Chromium browsers — one isolated context per task.

## Architecture

```
                                          ┌─────────────────────────────────┐
                                          │        Docker Compose           │
┌──────────┐     ┌───────────┐            │                                 │
│  Client   │────▶│  FastAPI   │──enqueue──▶│  Redis (arq broker + results)  │
│  (HTTP)   │◀────│  (api)     │            │                                 │
└──────────┘     └───────────┘            │         ┌───────────────┐       │
                   │                       │    ┌───▶│ worker-gameroom│ max_jobs=1
                   │                       │    │    └───────────────┘       │
                   ▼                       │    │    ┌───────────────┐       │
              ┌─────────┐                 │    ├───▶│ worker-vblink  │ max_jobs=1
              │  MySQL   │                 │    │    └───────────────┘       │
              │  (db)    │                 │    │    ┌────────────────┐      │
              └─────────┘                 │    ├───▶│worker-ultrapanda│ max_jobs=1
                                          │    │    └────────────────┘      │
                                          │    │    ┌─────────────────┐     │
                                          │    ├───▶│worker-orionstars│ max_jobs=3
                                          │    │    └─────────────────┘     │
                                          │    │    ┌──────────────┐        │
                                          │    ├───▶│ worker-juwa   │ max_jobs=3
                                          │    │    └──────────────┘        │
                                          │    │          ...               │
                                          │    │    (one worker per backend)│
                                          └────┴───────────────────────────┘
```

### Request Flow

1. Client POSTs to an action endpoint (e.g. `POST /recharge`)
2. FastAPI validates input, enqueues an arq job to the backend's dedicated Redis queue
3. Client receives a `task_id` immediately
4. The arq worker for that backend picks up the job natively (async)
5. Worker dispatches to the backend module → Playwright opens a browser context → runs the action
6. Result is stored in Redis (1 hour TTL), retrievable via `GET /task/{task_id}`

### Concurrency Model

Each backend has its own Redis queue and its own Docker container. Concurrency is controlled per-backend:

| Worker Type | Backends | max_jobs | Behavior |
|---|---|---|---|
| Sequential | gameroom, vblink, ultrapanda | 1 | One task at a time — prevents race conditions on single-session platforms |
| Concurrent | orionstars, juwa, milkyway, river, firekirin, gamevault, pandamaster | 3 | Up to 3 parallel browser contexts per backend |

### Browser Architecture

- One shared Chromium instance per worker process (singleton `BrowserManager` in `app/core/browser.py`)
- Each task gets an isolated `BrowserContext` with its own cookies, localStorage, and session
- Storage state is persisted to `./storage_states/{backend_name}.json` after login
- On subsequent tasks, storage state is restored to skip the login flow

## Project Structure

```
app/
├── main.py                    # FastAPI entry point + arq pool lifecycle
├── api/
│   ├── routes.py              # 5 action endpoints + task status endpoint
│   ├── schemas.py             # Pydantic request/response models
│   └── dependencies.py        # Backend name validation
├── core/
│   ├── config.py              # Pydantic Settings (env-based)
│   ├── worker.py              # arq WorkerSettings (Sequential + Concurrent)
│   └── browser.py             # BrowserManager singleton + storage state I/O
├── tasks/
│   ├── create.py              # async create_task(ctx, backend_name, ...)
│   ├── recharge.py            # async recharge_task(ctx, backend_name, ...)
│   ├── withdraw.py            # async withdraw_task(ctx, backend_name, ...)
│   ├── reset_password.py      # async reset_password_task(ctx, backend_name, ...)
│   └── freeplay.py            # async freeplay_task(ctx, backend_name, ...)
├── db/
│   ├── session.py             # SQLAlchemy async engine + session factory
│   └── repository.py          # Placeholder DB operations (models/migrations TBD)
└── backends/
    ├── registry.py            # Dynamic module loader: get_backend_automation(name)
    ├── orionstars/            # Each backend has the same 6-file structure:
    │   ├── config.py          #   URLs, credentials, CSS selectors
    │   ├── automation.py      #   Orchestrator (login → action → result)
    │   ├── login.py           #   Login detection + execution
    │   ├── actions.py         #   5 action implementations
    │   ├── storage.py         #   Session state save/restore
    │   └── utils.py           #   Site-specific helpers
    ├── gameroom/
    ├── vblink/
    ├── ultrapanda/
    ├── juwa/
    ├── milkyway/
    ├── river/
    ├── firekirin/
    ├── gamevault/
    └── pandamaster/
```

## Running (Docker)

Everything runs via Docker Compose — API, workers, Redis, and MySQL in one command.

```bash
# Build and start all services
docker compose up --build

# Auto-rebuild on code changes during development
docker compose watch
```

This starts:
- **api** — FastAPI on port 8000
- **redis** — Redis 7 on port 6379
- **mysql** — MySQL 8.0 on port 3306
- **10 workers** — one per backend (3 sequential + 7 concurrent)

### Environment Variables

Copy `.env.example` to `.env` and configure:

```env
REDIS_URL=redis://localhost:6379/0
DATABASE_URL=mysql+aiomysql://bas_user:bas_pass@localhost:3306/browser_automation
BROWSER_HEADLESS=true
STORAGE_STATE_DIR=./storage_states
ANTICAPTCHA_API_KEY=your_key_here
```

In Docker, `REDIS_URL` and `DATABASE_URL` are overridden in `docker-compose.yml` to point to the container hostnames (`redis`, `mysql`).

## API Endpoints

### Action Endpoints

All action endpoints accept a JSON body, enqueue a job, and return a `task_id` immediately.

| Method | Path | Body Fields | Description |
|---|---|---|---|
| POST | `/create` | `backend_name`, `number_of_accounts` (int, >=1) | Create player accounts |
| POST | `/recharge` | `backend_name`, `username`, `amount` (float, >0) | Add balance to an account |
| POST | `/withdraw` | `backend_name`, `username`, `amount` (float, >0) | Withdraw from an account |
| POST | `/reset-password` | `backend_name`, `username` | Reset account password |
| POST | `/freeplay` | `backend_name`, `username`, `amount` (float, >0) | Grant freeplay credits |

**Supported `backend_name` values:** `gameroom`, `orionstars`, `juwa`, `milkyway`, `ultrapanda`, `vblink`, `river`, `firekirin`, `gamevault`, `pandamaster`

### Task Status

| Method | Path | Description |
|---|---|---|
| GET | `/task/{task_id}` | Poll for job status and result |
| GET | `/health` | Service health check |

### Response Formats

**Enqueue response** (returned immediately):
```json
{"task_id": "abc-123-def", "status": "queued"}
```

**Task result** (poll until `status` is `complete`):
```json
{
  "task_id": "abc-123-def",
  "status": "complete",
  "result": {"action": "recharge", "username": "player1", "amount": 50.0, "status": "success"}
}
```

**Status values:** `queued`, `in_progress`, `complete`, `not_found`

### Example Usage

```bash
# Enqueue a recharge
curl -X POST http://localhost:8000/recharge \
  -H "Content-Type: application/json" \
  -d '{"backend_name": "orionstars", "username": "player1", "amount": 50.0}'

# Poll for result
curl http://localhost:8000/task/abc-123-def
```

## Task Queue (arq)

The service uses [arq](https://github.com/python-arq/arq) — an async-native Redis task queue. Tasks are plain `async def` functions that run directly on the worker's event loop alongside Playwright, with no sync/async bridging.

### How Queue Routing Works

1. Each backend name maps to a Redis queue of the same name (e.g. queue `orionstars`)
2. When FastAPI enqueues a job, it specifies `_queue_name=backend_name`
3. Each worker container sets `ARQ_QUEUE=<backend_name>` and only consumes from that queue
4. This guarantees complete isolation — a gameroom task can never end up in an orionstars worker

### Worker Settings

Defined in `app/core/worker.py`:

- **`SequentialWorkerSettings`** — `max_jobs=1`, used by gameroom, vblink, ultrapanda
- **`ConcurrentWorkerSettings`** — `max_jobs=3`, used by all other backends

Both share the same task function list and a 5-minute job timeout.

## Database Layer

The database layer is scaffolded but models/migrations are not yet implemented.

- **Engine**: SQLAlchemy async with `aiomysql` (`app/db/session.py`)
- **Connection pool**: `pool_size=5`, `max_overflow=10`, `pool_pre_ping=True`, `pool_recycle=1800`
- **Repository** (`app/db/repository.py`): placeholder methods for:
  - `log_api_request()` — audit incoming requests
  - `store_task_result()` / `get_task_result()` — persist task outcomes
  - `log_backend_session()` — track browser session lifecycle
  - `update_backend_health()` / `get_backend_health()` — backend health monitoring
  - `store_account()` — record created accounts
  - `log_transaction()` — record recharge/withdraw/freeplay operations

## Docker

### Dockerfile

Uses Microsoft's official Playwright image which includes Chromium and all system dependencies:

```dockerfile
FROM mcr.microsoft.com/playwright/python:v1.52.0-noble
```

### docker-compose.yml

Uses YAML anchors (`x-common-env`, `x-worker-base`) to avoid repetition across 10+ worker services. Each worker overrides `command` and `ARQ_QUEUE`.

**Services:**

| Service | Image | Role |
|---|---|---|
| `redis` | redis:7-alpine | Task broker + result store |
| `mysql` | mysql:8.0 | Application database |
| `api` | (built) | FastAPI server on port 8000 |
| `worker-gameroom` | (built) | Sequential worker (max_jobs=1) |
| `worker-vblink` | (built) | Sequential worker (max_jobs=1) |
| `worker-ultrapanda` | (built) | Sequential worker (max_jobs=1) |
| `worker-orionstars` | (built) | Concurrent worker (max_jobs=3) |
| `worker-juwa` | (built) | Concurrent worker (max_jobs=3) |
| `worker-milkyway` | (built) | Concurrent worker (max_jobs=3) |
| `worker-river` | (built) | Concurrent worker (max_jobs=3) |
| `worker-firekirin` | (built) | Concurrent worker (max_jobs=3) |
| `worker-gamevault` | (built) | Concurrent worker (max_jobs=3) |
| `worker-pandamaster` | (built) | Concurrent worker (max_jobs=3) |

## Adding a New Backend

1. Create `app/backends/<name>/` — copy from any existing backend (e.g. `orionstars/`)
2. Update these files:
   - `config.py` — real URLs, admin credentials, CSS selectors
   - `login.py` — login detection and execution for the platform
   - `actions.py` — implement the 5 action methods
   - `storage.py` — update `BACKEND_NAME` constant
   - `automation.py` — update imports (logic is usually identical)
   - `utils.py` — add site-specific helpers
3. Add the backend name to `supported_backends` in `app/core/config.py`
4. Add a worker service in `docker-compose.yml`:
   ```yaml
   worker-newbackend:
     <<: *worker-base
     command: arq app.core.worker.ConcurrentWorkerSettings  # or SequentialWorkerSettings
     environment:
       <<: *common-env
       ARQ_QUEUE: newbackend
   ```
5. The registry auto-discovers backends by module path — no other wiring needed.

## Tech Stack

| Component | Technology | Purpose |
|---|---|---|
| HTTP API | FastAPI 0.115 | Request handling, validation, docs |
| Task Queue | arq 0.26 + Redis | Async job distribution and results |
| Browser Engine | Playwright 1.47 | Headless Chromium automation |
| Database | MySQL 8.0 + SQLAlchemy 2.0 + aiomysql | Persistent storage (skeleton) |
| Validation | Pydantic 2.9 | Request/response schemas, settings |
| Container | Docker + Compose | Production deployment |
| Base Image | mcr.microsoft.com/playwright/python | Pre-built Playwright + Chromium deps |
