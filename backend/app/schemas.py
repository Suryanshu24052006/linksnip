"""Request/response schemas."""
from datetime import datetime
from typing import List, Optional

from pydantic import ConfigDict, BaseModel, EmailStr, Field, HttpUrl


# ---------- Auth ----------
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)


class UserOut(BaseModel):
    id: int
    email: EmailStr

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- Links ----------
class ShortenRequest(BaseModel):
    url: HttpUrl
    custom_alias: Optional[str] = Field(
        default=None, min_length=3, max_length=32,
        pattern=r"^[0-9a-zA-Z_-]+$",
        description="Optional custom code (letters, digits, _ and - only).",
    )


class LinkOut(BaseModel):
    code: str
    target_url: str
    short_url: str
    is_custom: bool
    click_count: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ---------- Analytics ----------
class TimePoint(BaseModel):
    date: str          # YYYY-MM-DD
    clicks: int


class Bucket(BaseModel):
    label: str
    clicks: int


class LinkStats(BaseModel):
    code: str
    target_url: str
    short_url: str
    total_clicks: int
    clicks_over_time: List[TimePoint]
    top_referrers: List[Bucket]
    browsers: List[Bucket]
