from __future__ import annotations

from datetime import datetime, time
from zoneinfo import ZoneInfo

from app.core.config import settings


def get_timezone() -> ZoneInfo:
    return ZoneInfo(settings.office_timezone)


def now_local() -> datetime:
    return datetime.now(get_timezone())


def parse_hhmm(value: str) -> time:
    hour, minute = value.split(':', 1)
    return time(hour=int(hour), minute=int(minute), tzinfo=get_timezone())


def iso(dt: datetime | None) -> str | None:
    if dt is None:
        return None
    return dt.isoformat()
