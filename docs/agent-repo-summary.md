# URL Shortener System Design — Repository Summary

## Purpose
A learning project (NextWork "URL Shortener System Design") that implements a URL shortener as a small distributed system: a Flask REST API backed by PostgreSQL (source of truth) and Redis (cache-aside redirects + fixed-window rate limiting). Built and tested end-to-end with Docker Compose.

## Architecture
Three services orchestrated by Docker Compose:

| Service | Image | Role |
|---------|-------|------|
| `web` | `python:3.12-slim` + Flask | REST API (`POST /shorten`, `GET /<code>` 302 redirect, `GET /health`) |
| `db` | `postgres:16-alpine` | Persistent storage; auto-increment `id` Base62-encoded into short codes |
| `redis` | `redis:7-alpine` | Cache-aside lookups for redirects; Redis `INCR`+`EXPIRE` counters for rate limiting |

Flow: `POST /shorten` → INSERT into Postgres (returns `id`) → Base62 encode `id` → cache in Redis. `GET /<code>` → check Redis (cache hit) → else query Postgres by decoded `id` → populate cache → 302 redirect.

## Main Components (with file paths)
- **`app/app.py`** — Flask application (all routes, Base62 encode/decode, cache-aside logic, rate limiter, health checks)
- **`app/requirements.txt`** — `flask==3.1.0`, `redis==5.2.1`, `psycopg2-binary==2.9.10`
- **`app/Dockerfile`** — Multi-stage: installs deps, copies source, runs `python app.py`
- **`app/init.sql`** — `CREATE TABLE urls (id SERIAL PRIMARY KEY, long_url TEXT, created_at TIMESTAMP)`
- **`docker-compose.yml`** — Three services with health checks (`pg_isready`, `redis-cli ping`) and `depends_on: service_healthy`
- **`docker-compose.hostnet.yml`** — Optional override for host networking (works around bridge firewall issues)
- **`.env.example`** — Config: `POSTGRES_PASSWORD`, `RATE_LIMIT=10`, `RATE_WINDOW_SECONDS=60`, `BASE_URL`
- **`tests/test_base62.py`** — pytest unit tests (round-trip, known values, URL/code validation)
- **`tests/e2e.sh`** — 11 bash end-to-end checks: health, shorten, 302 redirect, cache hit, flush, DB fallback, cache re-population, 404, 400, 429 rate limit
- **`docs/`** — Evidence logs: `e2e-run.txt`, `unit-tests.txt`, `sample-web-logs.txt`

## How to Run
```bash
docker compose up --build -d
curl http://localhost:5000/health
curl -X POST http://localhost:5000/shorten -H "Content-Type: application/json" -d '{"url": "https://www.google.com"}'
curl -I http://localhost:5000/1          # 302 → https://www.google.com
docker compose logs web --tail 5         # shows CACHE HIT / CACHE MISS
./tests/e2e.sh                           # full end-to-end suite
docker compose down -v                   # clean up (removes DB volume)
```
If container-to-container bridge traffic is blocked:
```bash
docker compose -f docker-compose.yml -f docker-compose.hostnet.yml up --build -d
DC="docker compose -f docker-compose.yml -f docker-compose.hostnet.yml" ./tests/e2e.sh
```

Unit tests (no containers needed):
```bash
pip install flask redis psycopg2-binary pytest && pytest -q tests
```

## How It Is Tested
- **Unit tests** (`tests/test_base62.py`): 3 pytest tests covering Base62 encode/decode round-trips, known values, and input validation (URLs, short codes). Run with `pytest -q tests`.
- **End-to-end tests** (`tests/e2e.sh`): 11 scripted checks against the running Docker stack — health endpoint, shorten → redirect → cache hit, Redis flush → DB fallback → cache re-population, 404 for unknown codes, 400 for bad requests, and rate-limit 429 after exceeding `RATE_LIMIT` (default 10/60s).
- **Evidence**: Recorded runs in `docs/e2e-run.txt` (all 11 passed), `docs/unit-tests.txt` (3 passed), `docs/sample-web-logs.txt` (shows `CACHE HIT` then `CACHE MISS - querying database`).

---

## MCP Tool Calls Made
1. `mcp__filesystem__list_allowed_directories`
2. `mcp__filesystem__directory_tree` (path: `/workspace/nextwork-portfolio/scratch/mcp-demo/repo`)
3. `mcp__filesystem__read_file` (path: `/workspace/nextwork-portfolio/scratch/mcp-demo/repo/README.md`)
4. `mcp__filesystem__read_file` (path: `/workspace/nextwork-portfolio/scratch/mcp-demo/repo/app/app.py`)
5. `mcp__filesystem__read_file` (path: `/workspace/nextwork-portfolio/scratch/mcp-demo/repo/app/requirements.txt`)
6. `mcp__filesystem__read_file` (path: `/workspace/nextwork-portfolio/scratch/mcp-demo/repo/app/Dockerfile`)
7. `mcp__filesystem__read_file` (path: `/workspace/nextwork-portfolio/scratch/mcp-demo/repo/app/init.sql`)
8. `mcp__filesystem__read_file` (path: `/workspace/nextwork-portfolio/scratch/mcp-demo/repo/tests/test_base62.py`)
9. `mcp__filesystem__read_file` (path: `/workspace/nextwork-portfolio/scratch/mcp-demo/repo/tests/e2e.sh`)
10. `mcp__filesystem__read_file` (path: `/workspace/nextwork-portfolio/scratch/mcp-demo/repo/docker-compose.yml`)
11. `mcp__filesystem__read_file` (path: `/workspace/nextwork-portfolio/scratch/mcp-demo/repo/.env.example`)

session_id: local-c054dd2860bdb27fd5271576e59127b610b14b31b3cc05278fbdb65479d2afdf
rc=0
