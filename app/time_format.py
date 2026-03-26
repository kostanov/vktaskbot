"""
Отображение дат/времени в часовом поясе Москвы (Europe/Moscow, UTC+3).

В базе хранится ISO-UTC; при выводе конвертируем в МСК и формат ДД.ММ.ГГГГ ЧЧ:ММ:СС.
"""

from datetime import datetime, timezone
from zoneinfo import ZoneInfo

MSK = ZoneInfo("Europe/Moscow")


def format_created_at_msk(iso_str: str) -> str:
    """
    Строка created_at из SQLite (ISO 8601, обычно с UTC) → ДД.ММ.ГГГГ ЧЧ:ММ:СС по Москве.

    Старые записи без суффикса часового пояса считаем UTC.
    """
    s = iso_str.strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    dt = datetime.fromisoformat(s)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(MSK).strftime("%d.%m.%Y %H:%M:%S")
