from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo
from typing import Optional

ISO_INPUT_FORMATS = (
    "%Y-%m-%d %H:%M:%S",
    "%Y-%m-%dT%H:%M:%SZ",
    "%Y-%m-%dT%H:%M:%S",
)


def parse_datetime(value: str, tz: str = 'UTC') -> Optional[datetime]:
    value = value.strip()
    if not value:
        return None
    for fmt in ISO_INPUT_FORMATS:
        try:
            dt = datetime.strptime(value[:len(fmt)], fmt)
            return dt.replace(tzinfo=ZoneInfo('UTC')).astimezone(ZoneInfo(tz))
        except ValueError:
            continue
    try:
        return datetime.fromisoformat(value.replace('Z', '+00:00')).astimezone(ZoneInfo(tz))
    except ValueError:
        return None


def to_iso(dt: Optional[datetime]) -> Optional[str]:
    if not dt:
        return None
    return dt.astimezone(ZoneInfo('UTC')).isoformat().replace('+00:00', 'Z')
