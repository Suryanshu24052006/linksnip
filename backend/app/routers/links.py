"""Link management routes: shorten, list, per-link analytics, delete.

`shorten` demonstrates the write path: insert -> get the new id -> base62-encode
it into a code -> cache it. It is guarded by the sliding-window rate limiter.
`stats` demonstrates the analytics aggregation (group clicks by day / referrer /
browser).
"""
from collections import Counter
from datetime import datetime, timezone
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .. import base62, cache, models, schemas
from ..config import settings
from ..database import get_db
from ..deps import get_current_user


def _utcnow() -> datetime:
    """Naive UTC timestamp (datetime.utcnow() is deprecated since Python 3.12)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)

router = APIRouter(prefix="/api", tags=["links"])

RESERVED = {"api", "auth", "docs", "openapi.json", "redoc", "static", "health"}


def _short_url(code: str) -> str:
    return f"{settings.BASE_URL.rstrip('/')}/{code}"


def _to_out(link: models.Link, db: Session) -> schemas.LinkOut:
    count = db.query(models.Click).filter(models.Click.link_id == link.id).count()
    return schemas.LinkOut(
        code=link.code,
        target_url=link.target_url,
        short_url=_short_url(link.code),
        is_custom=link.is_custom,
        click_count=count,
        created_at=link.created_at,
    )


@router.post("/shorten", response_model=schemas.LinkOut, status_code=201)
def shorten(
    payload: schemas.ShortenRequest,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    # Sliding-window rate limit, keyed per user.
    if not cache.rate_limit_ok(f"user:{user.id}"):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Rate limit exceeded ({settings.RATE_LIMIT_MAX} per {settings.RATE_LIMIT_WINDOW}s).",
        )

    target = str(payload.url)

    # Custom alias path: user picks the code (must be free and not reserved).
    if payload.custom_alias:
        alias = payload.custom_alias
        if alias in RESERVED or db.query(models.Link).filter(models.Link.code == alias).first():
            raise HTTPException(status_code=409, detail="Alias already in use")
        link = models.Link(code=alias, target_url=target, is_custom=True, user_id=user.id)
        db.add(link)
        db.commit()
        db.refresh(link)
        cache.cache_set_target(link.code, target)
        return _to_out(link, db)

    # Auto path: insert first to get the id, then derive the code from it.
    link = models.Link(code="", target_url=target, user_id=user.id)
    db.add(link)
    db.commit()
    db.refresh(link)
    link.code = base62.encode(link.id + settings.CODE_OFFSET)
    db.commit()
    db.refresh(link)

    cache.cache_set_target(link.code, target)
    return _to_out(link, db)


@router.get("/links", response_model=List[schemas.LinkOut])
def list_links(db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    links = (
        db.query(models.Link)
        .filter(models.Link.user_id == user.id)
        .order_by(models.Link.created_at.desc())
        .all()
    )
    return [_to_out(l, db) for l in links]


@router.get("/links/{code}/stats", response_model=schemas.LinkStats)
def link_stats(code: str, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    link = (
        db.query(models.Link)
        .filter(models.Link.code == code, models.Link.user_id == user.id)
        .first()
    )
    if not link:
        raise HTTPException(status_code=404, detail="Link not found")

    clicks = db.query(models.Click).filter(models.Click.link_id == link.id).all()

    # Aggregate in Python for portability across SQLite/Postgres.
    by_day = Counter()
    by_ref = Counter()
    by_browser = Counter()
    for c in clicks:
        day = (c.timestamp or _utcnow()).strftime("%Y-%m-%d")
        by_day[day] += 1
        by_ref[c.referrer or "direct"] += 1
        by_browser[c.browser or "unknown"] += 1

    over_time = [schemas.TimePoint(date=d, clicks=n) for d, n in sorted(by_day.items())]
    top_ref = [schemas.Bucket(label=k, clicks=v) for k, v in by_ref.most_common(6)]
    browsers = [schemas.Bucket(label=k, clicks=v) for k, v in by_browser.most_common(6)]

    return schemas.LinkStats(
        code=link.code,
        target_url=link.target_url,
        short_url=_short_url(link.code),
        total_clicks=len(clicks),
        clicks_over_time=over_time,
        top_referrers=top_ref,
        browsers=browsers,
    )


@router.delete("/links/{code}", status_code=204)
def delete_link(code: str, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    link = (
        db.query(models.Link)
        .filter(models.Link.code == code, models.Link.user_id == user.id)
        .first()
    )
    if not link:
        raise HTTPException(status_code=404, detail="Link not found")
    db.delete(link)
    db.commit()
    cache.cache_invalidate(code)  # keep cache consistent with the DB
    return None
