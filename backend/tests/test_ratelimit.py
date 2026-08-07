"""Sliding-window rate limiter tests."""
from app import cache
from app.config import settings


def test_rate_limit_blocks_after_max(client, auth_headers, monkeypatch):
    # Tighten the limit so the test is fast and deterministic.
    monkeypatch.setattr(settings, "RATE_LIMIT_MAX", 3)
    monkeypatch.setattr(settings, "RATE_LIMIT_WINDOW", 60)

    ok = 0
    limited = 0
    for _ in range(5):
        r = client.post("/api/shorten", json={"url": "https://example.com"}, headers=auth_headers)
        if r.status_code == 201:
            ok += 1
        elif r.status_code == 429:
            limited += 1

    assert ok == 3
    assert limited == 2


def test_rate_limit_is_per_identity():
    # Two different identities have independent windows.
    for _ in range(settings.RATE_LIMIT_MAX):
        assert cache.rate_limit_ok("user:1") is True
    assert cache.rate_limit_ok("user:1") is False   # user 1 now over
    assert cache.rate_limit_ok("user:2") is True     # user 2 unaffected
