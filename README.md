# LinkSnip

A URL shortener with click analytics — built to show the backend-systems patterns behind the classic "design a URL shortener" interview question: **base62 code generation, Redis cache-aside on the redirect hot path, a sliding-window rate limiter, asynchronous click logging, and analytics aggregation.**

**Stack:** React (Vite) · FastAPI · SQLAlchemy · PostgreSQL · Redis · JWT · Docker Compose

---

## What it does

- Shorten any URL into a compact code, or pick a custom alias
- Fast redirects backed by a Redis cache
- Per-link analytics: clicks over time, top referrers, browser breakdown
- Per-user accounts (JWT); every link and its stats are private to its owner
- Rate-limited creation endpoint to protect the service

## Why it's interesting (the systems parts)

### base62 codes — collision-free by construction
A short code is the row's primary key re-expressed in base62 (`0-9a-zA-Z`). Since each id is unique and base62 is a lossless radix conversion, **codes never collide and never need a "is this taken?" check** — unlike random-string generation. An offset is applied so the first code isn't a single character. See `app/base62.py`.

### Cache-aside on the redirect hot path
The redirect runs on every click; URL creation is rare. So the redirect checks **Redis first** (`code → url`), and only falls back to Postgres on a miss — then populates the cache for next time. Editing/deleting a link invalidates its cache entry to stay consistent. See `app/cache.py` and `app/routers/redirect.py`.

### Async click logging — don't block the critical path
Recording a click (timestamp, referrer, browser) is analytics work the user doesn't wait for. The redirect returns **immediately** and the click is written in a background task. Analytics are therefore *eventually consistent* — a fine trade for a fast redirect.

### Sliding-window rate limiting
`POST /api/shorten` is guarded by a limiter that stores request timestamps in a **Redis sorted set** per user; each request drops timestamps outside the window and counts the rest. Unlike a fixed window, it can't be gamed by bursting across a clock boundary. See `rate_limit_ok` in `app/cache.py`.

> **Runs with zero external services.** If no `REDIS_URL` is set, LinkSnip falls back to an in-process Redis emulator (`fakeredis`) that exercises the exact same code paths — so `uvicorn` and the test suite work out of the box. Docker Compose wires in real Redis + Postgres.

## Architecture

```
                       ┌─────────── Redis ───────────┐
                       │  cache: code→url            │
                       │  ratelimit: sorted sets     │
                       └──────▲───────────────▲──────┘
                              │ cache-aside   │ rate limit
   ┌──────────────┐   HTTP    │               │        ┌──────────────┐
   │  React (Vite)│ ────────► │   FastAPI     │ ─────► │  PostgreSQL  │
   │  dashboard   │ ◄──────── │   backend     │ ◄───── │  links/clicks│
   └──────────────┘           └──────┬────────┘        └──────────────┘
                                     │ background task
                                     └──► async click write
```

## Project structure

```
linksnip/
├── docker-compose.yml         # backend + frontend + redis + postgres
├── backend/
│   ├── Dockerfile
│   ├── app/
│   │   ├── main.py            # app wiring; redirect router mounted last
│   │   ├── config.py         # env-driven settings
│   │   ├── base62.py         # short-code encode/decode
│   │   ├── cache.py          # Redis cache-aside + sliding-window limiter
│   │   ├── models.py         # User, Link, Click
│   │   ├── schemas.py
│   │   ├── auth.py / deps.py  # JWT
│   │   └── routers/
│   │       ├── auth.py       # signup / login
│   │       ├── links.py      # shorten / list / stats / delete
│   │       └── redirect.py   # GET /{code} hot path
│   └── tests/                # base62, links, cache, rate limit, privacy (17 tests)
└── frontend/
    ├── Dockerfile / nginx.conf
    └── src/
        ├── pages/            # Login, Signup, Dashboard, Analytics
        ├── components/       # CreateLink, LinkRow, Navbar, LineChart, BarChart
        └── api.js
```

## Getting started

### Option A — Docker Compose (real Redis + Postgres)

```bash
docker compose up --build
```
- Frontend: `http://localhost:8080`
- API + docs: `http://localhost:8000/docs`

### Option B — run locally (SQLite + in-process cache)

```bash
# backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload      # http://localhost:8000

# frontend (second terminal)
cd frontend
npm install
npm run dev                         # http://localhost:5173
```

### Run the tests

```bash
cd backend
pytest        # 17 tests: base62, shorten/redirect, cache, rate limit, analytics, privacy
```

## API reference

| Method | Endpoint                   | Auth | Description                          |
|--------|----------------------------|------|--------------------------------------|
| POST   | `/auth/signup`             | No   | Create an account                    |
| POST   | `/auth/login`              | No   | Log in, returns a JWT                |
| POST   | `/api/shorten`             | Yes  | Shorten a URL (rate-limited)         |
| GET    | `/api/links`               | Yes  | List your links                      |
| GET    | `/api/links/{code}/stats`  | Yes  | Analytics for one link               |
| DELETE | `/api/links/{code}`        | Yes  | Delete a link                        |
| GET    | `/{code}`                  | No   | Redirect (cache-aside + async log)   |
| GET    | `/health`                  | No   | Health + active cache backend        |

## Design notes / talking points

- **Two-tier read path:** hot reads from Redis, cold reads from Postgres, write-through on miss.
- **Eventual consistency by design:** click writes are deferred so redirects stay fast.
- **Rate limiting at the edge of writes,** not reads — protects the scarce resource (DB inserts / id space).
- **Scaling story:** stateless API behind a load balancer; Redis shared across instances; Postgres read replicas for analytics; the redirect path stays O(1) on a cache hit.

## Author

Built by **Suryanshu GC** — [github.com/Suryanshu24052006](https://github.com/Suryanshu24052006)

## License

MIT © 2026 Suryanshu GC
