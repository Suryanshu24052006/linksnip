"""FastAPI entrypoint: wires CORS and the auth/links/redirect routers.

Router order matters: auth and /api are registered before the catch-all redirect
router so that specific paths win over the /{code} pattern.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import cache, models  # noqa: F401  (import ensures models are registered)
from .config import settings
from .database import Base, engine
from .routers import auth as auth_router
from .routers import links as links_router
from .routers import redirect as redirect_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="LinkSnip API",
    description="A URL shortener with click analytics — Redis caching, rate limiting, async logging.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["health"])
def health():
    return {"status": "ok", "cache_backend": cache.BACKEND}


app.include_router(auth_router.router)
app.include_router(links_router.router)
app.include_router(redirect_router.router)  # catch-all /{code} — must be last
