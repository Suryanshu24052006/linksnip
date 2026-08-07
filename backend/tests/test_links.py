"""Tests for shortening, redirecting, caching, analytics, and privacy."""


def test_health_reports_cache_backend(client):
    body = client.get("/health").json()
    assert body["status"] == "ok"
    assert body["cache_backend"] in {"redis", "fakeredis"}


def test_shorten_requires_auth(client):
    r = client.post("/api/shorten", json={"url": "https://example.com"})
    assert r.status_code == 401


def test_shorten_and_redirect(client, auth_headers):
    r = client.post("/api/shorten", json={"url": "https://example.com/page"}, headers=auth_headers)
    assert r.status_code == 201, r.text
    code = r.json()["code"]
    assert code and r.json()["short_url"].endswith(code)

    # Redirect should 302 to the target (do not auto-follow).
    r = client.get(f"/{code}", follow_redirects=False)
    assert r.status_code == 302
    assert r.headers["location"] == "https://example.com/page"


def test_redirect_populates_cache(client, auth_headers):
    from app import cache

    code = client.post(
        "/api/shorten", json={"url": "https://example.com"}, headers=auth_headers
    ).json()["code"]

    assert cache.cache_get_target(code) is not None  # set on creation
    cache.cache_invalidate(code)
    assert cache.cache_get_target(code) is None

    client.get(f"/{code}", follow_redirects=False)      # miss -> repopulate
    assert cache.cache_get_target(code) == "https://example.com/"


def test_custom_alias(client, auth_headers):
    r = client.post(
        "/api/shorten",
        json={"url": "https://example.com", "custom_alias": "my-link"},
        headers=auth_headers,
    )
    assert r.status_code == 201
    assert r.json()["code"] == "my-link"
    assert r.json()["is_custom"] is True

    # Taken alias -> 409
    r2 = client.post(
        "/api/shorten",
        json={"url": "https://other.com", "custom_alias": "my-link"},
        headers=auth_headers,
    )
    assert r2.status_code == 409


def test_reserved_alias_rejected(client, auth_headers):
    r = client.post(
        "/api/shorten",
        json={"url": "https://example.com", "custom_alias": "api"},
        headers=auth_headers,
    )
    assert r.status_code == 409


def test_unknown_code_redirects_home(client):
    r = client.get("/doesnotexist", follow_redirects=False)
    assert r.status_code == 302
    assert r.headers["location"] == "/"


def test_analytics_aggregation(client, auth_headers):
    code = client.post(
        "/api/shorten", json={"url": "https://example.com"}, headers=auth_headers
    ).json()["code"]

    # Three clicks, two carrying a referer header.
    client.get(f"/{code}", follow_redirects=False)
    client.get(f"/{code}", headers={"referer": "https://twitter.com/x"}, follow_redirects=False)
    client.get(f"/{code}", headers={"referer": "https://twitter.com/y"}, follow_redirects=False)

    stats = client.get(f"/api/links/{code}/stats", headers=auth_headers).json()
    assert stats["total_clicks"] == 3
    assert sum(p["clicks"] for p in stats["clicks_over_time"]) == 3
    refs = {b["label"]: b["clicks"] for b in stats["top_referrers"]}
    assert refs.get("twitter.com") == 2
    assert refs.get("direct") == 1


def test_list_and_delete(client, auth_headers):
    code = client.post(
        "/api/shorten", json={"url": "https://example.com"}, headers=auth_headers
    ).json()["code"]

    assert len(client.get("/api/links", headers=auth_headers).json()) == 1

    assert client.delete(f"/api/links/{code}", headers=auth_headers).status_code == 204
    assert client.get("/api/links", headers=auth_headers).json() == []

    # After deletion the code no longer resolves.
    r = client.get(f"/{code}", follow_redirects=False)
    assert r.headers["location"] == "/"


def test_user_cannot_see_others_links(client):
    # Alice
    client.post("/auth/signup", json={"email": "alice@example.com", "password": "secret123"})
    a = client.post("/auth/login", data={"username": "alice@example.com", "password": "secret123"}).json()["access_token"]
    ah = {"Authorization": f"Bearer {a}"}
    code = client.post("/api/shorten", json={"url": "https://a.com"}, headers=ah).json()["code"]

    # Bob
    client.post("/auth/signup", json={"email": "bob@example.com", "password": "secret123"})
    b = client.post("/auth/login", data={"username": "bob@example.com", "password": "secret123"}).json()["access_token"]
    bh = {"Authorization": f"Bearer {b}"}

    assert client.get("/api/links", headers=bh).json() == []
    assert client.get(f"/api/links/{code}/stats", headers=bh).status_code == 404
    assert client.delete(f"/api/links/{code}", headers=bh).status_code == 404
