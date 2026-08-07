"""Redis layer — the infrastructure core of LinkSnip.

Two responsibilities, both backed by Redis:

1. Cache-aside for the redirect hot path.
   The redirect (GET /{code}) runs on every click. Hitting Postgres each time is
   the bottleneck, so we keep `code -> target_url` in Redis. Lookups check Redis
   first (fast, in-memory); on a miss we read the DB once and populate the cache
   so the next hit is fast. Deleting/editing a link invalidates its cache entry.

2. Sliding-window rate limiter for POST /api/shorten.
   We store each request's timestamp in a Redis sorted set keyed by user. On each
   request we drop timestamps older than the window, add the current one, and
   count what remains. If the count exceeds the limit we reject with 429. Unlike a
   fixed window (which resets on a clock boundary and allows a burst across the
   boundary), the window slides continuously with "now".

If no REDIS_URL is configured, we fall back to fakeredis — an in-process, in-memory
Redis emulator — so the app (and the test suite) run with zero external services.
It exercises the exact same code paths; only persistence and cross-process sharing
differ. In production (docker-compose) a real Redis is used.
"""
import time
import uuid

from .config import settings


def _make_client():
    if settings.REDIS_URL:
        import redis

        try:
            client = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)
            client.ping()
            return client, "redis"
        except Exception as exc:  # pragma: no cover - depends on environment
            print(f"[cache] Redis unavailable ({exc}); falling back to in-process cache.")

    import fakeredis

    return fakeredis.FakeStrictRedis(decode_responses=True), "fakeredis"


_client, BACKEND = _make_client()


def client():
    return _client


# ---------- Cache-aside ----------
def cache_get_target(code: str):
    return _client.get(f"link:{code}")


def cache_set_target(code: str, target_url: str):
    _client.setex(f"link:{code}", settings.CACHE_TTL, target_url)


def cache_invalidate(code: str):
    _client.delete(f"link:{code}")


# ---------- Sliding-window rate limiter ----------
def rate_limit_ok(identity: str) -> bool:
    """Return True if this identity is under the limit, False if it should be rejected."""
    key = f"ratelimit:{identity}"
    now = time.time()
    window = settings.RATE_LIMIT_WINDOW
    cutoff = now - window

    pipe = _client.pipeline()
    pipe.zremrangebyscore(key, 0, cutoff)          # drop timestamps outside the window
    pipe.zadd(key, {f"{now}:{uuid.uuid4()}": now})  # record this request (unique member)
    pipe.zcard(key)                                 # how many in the window now
    pipe.expire(key, window + 1)                    # let idle keys expire on their own
    _, _, count, _ = pipe.execute()

    return count <= settings.RATE_LIMIT_MAX
