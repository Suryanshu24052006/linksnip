"""Database models.

User 1--* Link 1--* Click.

- Link.code is the base62 short code (unique, indexed — it's the redirect lookup key).
- Click is one row per redirect, written asynchronously so it never blocks the
  redirect itself. Analytics are aggregated from these rows.
"""
from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from .database import Base


def _utcnow() -> datetime:
    """Naive UTC timestamp (datetime.utcnow() is deprecated since Python 3.12)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime, default=_utcnow)

    links = relationship("Link", back_populates="owner", cascade="all, delete-orphan")


class Link(Base):
    __tablename__ = "links"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String, unique=True, index=True, nullable=False)
    target_url = Column(String, nullable=False)
    is_custom = Column(Boolean, default=False)
    created_at = Column(DateTime, default=_utcnow)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    owner = relationship("User", back_populates="links")
    clicks = relationship("Click", back_populates="link", cascade="all, delete-orphan")


class Click(Base):
    __tablename__ = "clicks"

    id = Column(Integer, primary_key=True, index=True)
    link_id = Column(Integer, ForeignKey("links.id"), nullable=False, index=True)
    timestamp = Column(DateTime, default=_utcnow, index=True)
    referrer = Column(String, default="")
    browser = Column(String, default="")

    link = relationship("Link", back_populates="clicks")
