"""The redirect hot path: GET /{code}.

This runs on every click, so it is optimised:
  1. Look up the target in Redis first (cache-aside). On a miss, read the DB once
     and populate the cache.
  2. Return the 302 redirect immediately.
  3. Record the click *asynchronously* via BackgroundTasks, so writing analytics
     never delays the user's redirect. Analytics are therefore eventually
     consistent — a click may take a moment to appear in stats — which is a fine
     trade for a fast redirect.

Registered last in main.py so specific routes (/api, /auth, /docs) win over this
catch-all.
"""
from fastapi import APIRouter, BackgroundTasks, Depends, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from .. import cache, models
from ..database import SessionLocal, get_db

router = APIRouter(tags=["redirect"])


def _browser_from_ua(ua: str) -> str:
    ua = (ua or "").lower()
    # Order matters: Edge/Chrome UAs both contain "chrome".
    if "edg" in ua:
        return "Edge"
    if "chrome" in ua:
        return "Chrome"
    if "firefox" in ua:
        return "Firefox"
    if "safari" in ua:
        return "Safari"
    return "Other"


def _record_click(code: str, referrer: str, browser: str):
    """Runs in the background after the response is sent."""
    db = SessionLocal()
    try:
        link = db.query(models.Link).filter(models.Link.code == code).first()
        if link:
            db.add(models.Click(link_id=link.id, referrer=referrer, browser=browser))
            db.commit()
    finally:
        db.close()


@router.get("/{code}")
def redirect(code: str, request: Request, background: BackgroundTasks, db: Session = Depends(get_db)):
    # 1. Cache-aside lookup.
    target = cache.cache_get_target(code)
    if target is None:
        link = db.query(models.Link).filter(models.Link.code == code).first()
        if not link:
            return RedirectResponse(url="/", status_code=302)  # unknown code -> home
        target = link.target_url
        cache.cache_set_target(code, target)  # populate cache for next time

    # 2. Queue the click write (does not block the redirect).
    referrer = request.headers.get("referer", "")
    if referrer:
        from urllib.parse import urlparse

        referrer = urlparse(referrer).netloc or referrer
    browser = _browser_from_ua(request.headers.get("user-agent", ""))
    background.add_task(_record_click, code, referrer, browser)

    # 3. Redirect immediately.
    return RedirectResponse(url=target, status_code=302)
